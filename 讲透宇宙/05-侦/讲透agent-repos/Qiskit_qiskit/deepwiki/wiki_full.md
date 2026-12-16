# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CONTRIBUTING.md](CONTRIBUTING.md)
- [Makefile](Makefile)
- [README.md](README.md)
- [crates/accelerate/src/lib.rs](crates/accelerate/src/lib.rs)
- [crates/pyext/src/lib.rs](crates/pyext/src/lib.rs)
- [crates/transpiler/src/passes/mod.rs](crates/transpiler/src/passes/mod.rs)
- [qiskit/__init__.py](qiskit/__init__.py)
- [qiskit/circuit/barrier.py](qiskit/circuit/barrier.py)
- [qiskit/circuit/measure.py](qiskit/circuit/measure.py)
- [qiskit/circuit/parameter.py](qiskit/circuit/parameter.py)
- [qiskit/circuit/parameterexpression.py](qiskit/circuit/parameterexpression.py)
- [qiskit/circuit/parametertable.py](qiskit/circuit/parametertable.py)
- [qiskit/circuit/parametervector.py](qiskit/circuit/parametervector.py)
- [qiskit/circuit/quantumcircuit.py](qiskit/circuit/quantumcircuit.py)
- [qiskit/circuit/reset.py](qiskit/circuit/reset.py)
- [qiskit/transpiler/passes/__init__.py](qiskit/transpiler/passes/__init__.py)
- [qiskit/transpiler/passes/optimization/__init__.py](qiskit/transpiler/passes/optimization/__init__.py)
- [test/python/circuit/test_circuit_multi_registers.py](test/python/circuit/test_circuit_multi_registers.py)
- [test/python/circuit/test_circuit_operations.py](test/python/circuit/test_circuit_operations.py)
- [test/python/circuit/test_circuit_properties.py](test/python/circuit/test_circuit_properties.py)
- [test/python/circuit/test_parameters.py](test/python/circuit/test_parameters.py)
- [tox.ini](tox.ini)

</details>



## Purpose and Scope

This document provides an introduction to Qiskit, an open-source SDK for quantum computing. It covers the core user-facing APIs for circuit construction (`QuantumCircuit`), execution (`Sampler` and `Estimator` primitives), and circuit optimization (`transpile` function). For detailed information about the multi-language architecture and system design, see [Architecture](#2). For transpilation internals, see [Transpiler System](#4).

**Sources:** [README.md:12-15]()

## What is Qiskit

Qiskit is a quantum computing SDK that operates at the level of quantum circuits, operators, and execution primitives. The library provides:

| Component | Purpose | Key Classes/Functions |
|-----------|---------|----------------------|
| Circuit Construction | Build quantum circuits with gates and measurements | `QuantumCircuit`, `Instruction`, `Gate` |
| Primitives | Execute circuits on simulators or hardware | `Sampler`, `Estimator`, `BaseSamplerV2`, `BaseEstimatorV2` |
| Transpiler | Optimize and adapt circuits for target hardware | `transpile()`, `PassManager`, `Target` |
| Quantum Information | Represent and manipulate quantum operators | `SparsePauliOp`, `Pauli`, `Clifford`, `Operator` |
| Visualization | Display circuits and results | `circuit_drawer()`, visualization backends |

The codebase uses a hybrid Python-Rust architecture where Python provides the user-facing API while Rust implements performance-critical algorithms. Performance-critical modules are exposed via the `qiskit._accelerate` extension.

**Sources:** [README.md:12-16](), [qiskit/__init__.py:48-122]()

## Installation

Qiskit is distributed via PyPI and can be installed with pip:

```bash
pip install qiskit
```

This installs the compiled Python extension modules including `qiskit._accelerate`, which contains Rust-implemented performance-critical functions like `sabre`, `vf2_layout`, and `circuit`. For building from source, a Rust compiler (minimum version 1.87) is required.

**Sources:** [README.md:30-34](), [README.md:8-9](), [qiskit/__init__.py:48-122]()

## Main User-Facing APIs

### QuantumCircuit - Circuit Construction

`QuantumCircuit` is the primary class for building quantum programs. It provides methods for applying gates, adding measurements, and managing quantum and classical registers.

```python
from qiskit import QuantumCircuit
import numpy as np

# Create a 3-qubit circuit
qc = QuantumCircuit(3)
qc.h(0)              # Hadamard gate on qubit 0
qc.p(np.pi/2, 0)     # Phase gate
qc.cx(0, 1)          # CNOT gate: control=0, target=1
qc.cx(0, 2)          # CNOT gate: control=0, target=2
```

The circuit stores instructions as a linear sequence internally represented by `CircuitData`, a Python-space handle to a Rust-level data structure.

- **Gate Application**: `h()`, `x()`, `cx()`, `rz()`, etc. [qiskit/circuit/quantumcircuit.py:132-135]()
- **Measurement**: `measure()`, `measure_all()` [qiskit/circuit/quantumcircuit.py:85-92]()
- **Control Flow**: `IfElseOp`, `WhileLoopOp`, `ForLoopOp`, `SwitchCaseOp` [qiskit/circuit/quantumcircuit.py:58-66]()
- **Parameters**: `Parameter` and `ParameterExpression` for symbolic circuits [qiskit/circuit/quantumcircuit.py:44-68]()
- **Data Management**: Access to underlying instructions via `qc.data` [qiskit/circuit/quantumcircuit.py:173-175]()

**Sources:** [README.md:66-76](), [qiskit/circuit/quantumcircuit.py:111-180]()

### Diagram: Circuit Construction Workflow

```mermaid
flowchart LR
    User["User Code"] --> QC["QuantumCircuit (Python)"]
    QC --> Gates["Gate Methods:<br/>h(), cx(), rz()"]
    QC --> Measure["Measurement:<br/>measure(), measure_all()"]
    QC --> CF["Control Flow:<br/>IfElseOp, WhileLoopOp"]
    QC --> Params["Parameters:<br/>Parameter, ParameterExpression"]
    
    QC -- "holds" --> CircuitData["CircuitData (Rust-backed)<br/>qiskit._accelerate.circuit"]
    CircuitData -- "contains" --> PackedInst["PackedInstruction"]
    
    CircuitData --> DAG["DAGCircuit<br/>(graph representation)"]
    CircuitData --> QASM["QASM Export<br/>qasm2, qasm3"]
    CircuitData --> QPY["QPY Serialization<br/>(qiskit._accelerate.qpy)"]
```

**Sources:** [qiskit/circuit/quantumcircuit.py:36-73](), [qiskit/__init__.py:59-105]()

### Primitives - Sampler and Estimator

Primitives provide the execution interface for quantum circuits.

#### Sampler - Measurement Outcomes

The `Sampler` primitive samples measurement outcomes. It returns probability distributions or raw bit strings.

```python
from qiskit.primitives import StatevectorSampler
sampler = StatevectorSampler()
job = sampler.run([qc_measured], shots=1000)
result = job.result()
```

**Sources:** [README.md:88-92]()

#### Estimator - Expectation Values

The `Estimator` primitive computes expectation values of observables. It uses Rust-accelerated routines for performance.

```python
from qiskit.primitives import StatevectorEstimator
from qiskit.quantum_info import SparsePauliOp
operator = SparsePauliOp.from_list([("XXY", 1), ("XYX", 1)])
estimator = StatevectorEstimator()
job = estimator.run([(qc, operator)])
```

**Sources:** [README.md:103-107]()

### Diagram: Primitive Execution Model

```mermaid
flowchart TB
    subgraph "Python API Space"
        QC["QuantumCircuit"]
        Obs["SparsePauliOp"]
        Sampler["StatevectorSampler"]
        Estimator["StatevectorEstimator"]
    end
    
    subgraph "Rust Acceleration Space (_accelerate)"
        PauliExp["pauli_expval"]
        SampledExp["sampled_exp_val"]
        SparseObs["sparse_observable"]
    end
    
    Estimator -- "calls" --> PauliExp
    Estimator -- "uses" --> SparseObs
    Sampler -- "calls" --> SampledExp
    
    PauliExp -- "returns" --> Result["PubResult"]
```

**Sources:** [qiskit/__init__.py:82-95](), [README.md:103-107]()

### transpile() - Circuit Optimization

The `transpile()` function adapts quantum circuits for target hardware connectivity and basis gates.

```python
from qiskit import transpile
qc_transpiled = transpile(qc, target=target, optimization_level=2)
```

The transpilation pipeline is composed of passes organized into stages:

| Stage | Purpose | Key Rust-Accelerated Passes |
|-------|---------|-----------|
| Layout | Virtual to physical mapping | `VF2Layout`, `DenseLayout` |
| Routing | Connectivity satisfaction | `SabreSwap` |
| Optimization | Gate reduction | `Optimize1qGates`, `CommutativeCancellation` |
| Scheduling | Timing analysis | `ALAPScheduleAnalysis`, `ASAPScheduleAnalysis` |

**Sources:** [README.md:123-129](), [qiskit/transpiler/passes/__init__.py:20-212](), [qiskit/__init__.py:55-110]()

### Quantum Information Tools

The `qiskit.quantum_info` module provides classes for representing quantum operators:
- **`SparsePauliOp`**: Weighted sums of Pauli operators, accelerated by `qiskit._accelerate.sparse_pauli_op`.
- **`Pauli`**: Single Pauli operator (I, X, Y, Z).
- **`Clifford`**: Clifford operators using stabilizer representation.

**Sources:** [README.md:99-100](), [qiskit/__init__.py:88-95]()

## Typical Workflow

The standard workflow for quantum programs in Qiskit follows these steps:

```mermaid
flowchart TD
    Build["Build Circuit<br/>QuantumCircuit"] --> Output["Define Output<br/>(Measurement or Observable)"]
    Output --> Transpile["Optimize<br/>transpile()"]
    Transpile --> Execute["Execute Primitives<br/>(Sampler or Estimator)"]
    Execute --> Results["Analyze Results"]
```

**Sources:** [README.md:59-63]()

## Architecture Overview

Qiskit uses a multi-language architecture:

| Layer | Language | Purpose | Key Entities |
|-------|----------|---------|-------------|
| User API | Python | Primary interface | `QuantumCircuit`, `Sampler`, `Estimator` |
| Performance | Rust | Computational kernels | `_accelerate.sabre`, `_accelerate.circuit` |
| Interop | C | Direct data access | `libqiskit.so`, `capi` |

The Python-Rust bridge is managed via PyO3. The C API provides direct access to the internal Rust data model for standalone use or high-performance extensions.

**Sources:** [README.md:17-19](), [qiskit/__init__.py:48-58](), [crates/pyext/src/lib.rs:39-115]()

## Version Support

Qiskit requires:
- **Python**: 3.10, 3.11, 3.12, or 3.13.
- **Rust**: 1.87 or later for source builds.

**Sources:** [tox.ini:3](), [README.md:8]()

---

# Page: Architecture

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

# Page: Python-Rust Hybrid Architecture

# Python-Rust Hybrid Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.mergify.yml](.mergify.yml)
- [Cargo.lock](Cargo.lock)
- [Cargo.toml](Cargo.toml)
- [crates/README.md](crates/README.md)
- [crates/accelerate/Cargo.toml](crates/accelerate/Cargo.toml)
- [crates/accelerate/src/lib.rs](crates/accelerate/src/lib.rs)
- [crates/bindgen-cli/Cargo.toml](crates/bindgen-cli/Cargo.toml)
- [crates/bindgen-cli/README.md](crates/bindgen-cli/README.md)
- [crates/bindgen-cli/src/abi.rs](crates/bindgen-cli/src/abi.rs)
- [crates/bindgen-cli/src/lint.rs](crates/bindgen-cli/src/lint.rs)
- [crates/bindgen-cli/src/main.rs](crates/bindgen-cli/src/main.rs)
- [crates/bindgen/Cargo.toml](crates/bindgen/Cargo.toml)
- [crates/bindgen/README.md](crates/bindgen/README.md)
- [crates/bindgen/include/qiskit/version.h](crates/bindgen/include/qiskit/version.h)
- [crates/bindgen/pyo3-ffi/.cargo/config.toml](crates/bindgen/pyo3-ffi/.cargo/config.toml)
- [crates/bindgen/pyo3-ffi/Cargo.lock](crates/bindgen/pyo3-ffi/Cargo.lock)
- [crates/bindgen/pyo3-ffi/Cargo.toml](crates/bindgen/pyo3-ffi/Cargo.toml)
- [crates/bindgen/src/lib.rs](crates/bindgen/src/lib.rs)
- [crates/bindgen/src/render/ctypes.rs](crates/bindgen/src/render/ctypes.rs)
- [crates/bindgen/src/render/mod.rs](crates/bindgen/src/render/mod.rs)
- [crates/bindgen/src/render/rust.rs](crates/bindgen/src/render/rust.rs)
- [crates/bindgen/src/simple_ir.rs](crates/bindgen/src/simple_ir.rs)
- [crates/cext/README.md](crates/cext/README.md)
- [crates/pyext/Cargo.toml](crates/pyext/Cargo.toml)
- [crates/pyext/build.rs](crates/pyext/build.rs)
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
- [qiskit/capi/__init__.py](qiskit/capi/__init__.py)
- [qiskit/transpiler/passes/__init__.py](qiskit/transpiler/passes/__init__.py)
- [qiskit/transpiler/passes/optimization/__init__.py](qiskit/transpiler/passes/optimization/__init__.py)
- [requirements.txt](requirements.txt)
- [setup.py](setup.py)
- [tools/check_slots.bash](tools/check_slots.bash)

</details>



## Purpose and Scope

This document details the integration between Python and Rust components in Qiskit, explaining how the two languages interoperate to provide both a user-friendly Python interface and high-performance compiled implementations. This covers the build system, PyO3 bridge layer, module registration, and workspace organization. For information about specific Python modules and their organization, see Module Organization (Section 2.2).

## Overview

Qiskit uses a three-layer hybrid architecture where Python provides the user-facing API, PyO3 enables seamless interoperation between Python and Rust, and Rust implements performance-critical operations. An optional C API layer provides a stable ABI for compiled language integration. The Rust code is organized into multiple crates within a Cargo workspace [Cargo.toml:1-3](), all compiled into a single Python extension module `qiskit._accelerate`.

### Three-Layer Architecture

The following diagram maps high-level system components to their corresponding code entities across the language boundary.

**System Architecture and Code Entity Mapping**

```mermaid
graph TB
    subgraph "Layer 1: Python User API (qiskit/)"
        QC["QuantumCircuit<br/>(qiskit.circuit)"]
        Transpile["transpile()<br/>(qiskit.compiler)"]
        Primitives["Sampler / Estimator<br/>(qiskit.primitives)"]
    end
    
    subgraph "Layer 2: PyO3 Bridge (qiskit._accelerate)"
        PyO3["PyO3 FFI Bindings<br/>(crates/pyext/src/lib.rs)"]
        CAPI_MOD["capi_mod<br/>(crates/pyext/src/capi.rs)"]
    end
    
    subgraph "Layer 3: Rust Core Implementation (crates/)"
        CircuitData["CircuitData<br/>(qiskit_circuit::circuit)"]
        Sabre["SabreSwap<br/>(qiskit_transpiler::passes::sabre)"]
        QASM["qasm2 / qasm3<br/>(qiskit_qasm2 / qiskit_qasm3)"]
        Synthesis["TwoQubitDecompose<br/>(qiskit_synthesis)"]
    end
    
    subgraph "Layer 4: C API (qiskit/capi/)"
        CHeaders["qiskit.capi<br/>(generated by cbindgen)"]
    end
    
    QC --> PyO3
    Transpile --> PyO3
    Primitives --> PyO3
    
    PyO3 --> CircuitData
    PyO3 --> Sabre
    PyO3 --> QASM
    PyO3 --> Synthesis
    
    PyO3 --> CAPI_MOD
    CAPI_MOD --> CHeaders
```

**Sources:** [Cargo.toml:1-82](), [setup.py:62-74](), [crates/pyext/src/lib.rs:39-115](), [qiskit/__init__.py:48-130]()

## Build System Integration

### RustExtension Configuration

The build system uses `setuptools-rust` to integrate Rust compilation into the Python package build process. The entry point is `setup.py`, which defines a `RustExtension` pointing to the `qiskit-pyext` crate [setup.py:63-74]().

**Build Configuration Flow**

```mermaid
graph TB
    SetupPy["setup.py<br/>RustExtension()"]
    EnvVars["Environment Variables<br/>(QISKIT_BUILD_PROFILE)"]
    PyExtCargo["crates/pyext/Cargo.toml"]
    SetuptoolsRust["setuptools-rust"]
    CargoRustc["cargo rustc"]
    Output["_accelerate.so / _accelerate.pyd"]
    
    SetupPy -->|"target: 'qiskit._accelerate'"| PyExtCargo
    SetupPy -->|"binding: Binding.PyO3"| SetuptoolsRust
    
    EnvVars -->|"QISKIT_BUILD_PROFILE"| SetupPy
    
    SetuptoolsRust --> CargoRustc
    PyExtCargo --> CargoRustc
    CargoRustc --> Output
```

The `RustExtension` configuration [setup.py:64-73]():
- **Target module**: `"qiskit._accelerate"` - The Python import path for the compiled extension.
- **Cargo manifest**: `"crates/pyext/Cargo.toml"` - The entry point for the Rust workspace.
- **Binding**: `Binding.PyO3` - Uses the PyO3 FFI framework.
- **Features**: Configures features like `cache_pygates` and `mimalloc` based on environment variables [setup.py:53-60]().
- **ABI**: `py_limited_api = "cp310"` enables a stable ABI for Python 3.10+.

**Sources:** [setup.py:33-74](), [Cargo.toml:54](), [crates/pyext/Cargo.toml:1-20]()

### Build Profiles

Qiskit supports different build profiles optimized for development vs runtime performance [setup.py:33-47]():

| Build Mode | Trigger | Optimization | Use Case |
|------------|---------|--------------|----------|
| **Debug** | `QISKIT_BUILD_PROFILE=debug` | Low | Faster compilation during development. |
| **Release** | `QISKIT_BUILD_PROFILE=release` | High (LTO) | Production use and performance benchmarking. |

Release builds utilize Link Time Optimization (LTO) and single codegen units for maximum performance [Cargo.toml:89-92]().

**Sources:** [setup.py:33-47](), [Cargo.toml:89-92]()

## PyO3 Bridge Layer

### Memory Management and Types

PyO3 is the primary framework for interoperation [Cargo.toml:54](). It allows Rust code to handle Python objects via `Bound<'py, T>` or `Py<T>` types.

- **`#[pyclass]`**: Used to expose Rust structs to Python (e.g., `CircuitData`).
- **`#[pymodule]`**: Defines the entry point for the extension module `_accelerate` [crates/pyext/src/lib.rs:39-40]().
- **`mimalloc`**: An optional high-performance memory allocator that can be enabled for the Rust components [crates/pyext/src/lib.rs:18-23](), [setup.py:58-60]().

**Sources:** [Cargo.toml:54](), [crates/pyext/src/lib.rs:18-40](), [setup.py:58-60]()

## Module Registration System

### The qiskit-pyext Entry Point

The `qiskit-pyext` crate serves as the single entry point. It registers numerous submodules that map to different Rust crates in the workspace.

**Registration Logic (crates/pyext/src/lib.rs)**

```mermaid
graph LR
    M["#[pymodule] _accelerate"]
    Sub["add_submodule()"]
    
    M -->|"capi"| CAPI["capi::capi_mod"]
    M -->|"circuit"| CIRC["qiskit_circuit::circuit"]
    M -->|"transpiler passes"| TRANS["qiskit_transpiler::passes::*"]
    M -->|"synthesis"| SYNTH["qiskit_synthesis::synthesis"]
    M -->|"qasm2"| Q2["qiskit_qasm2::qasm2"]
    
    subgraph "Submodule Providers"
        CIRC
        TRANS
        SYNTH
        Q2
    end
```

The `add_submodule` helper [crates/pyext/src/lib.rs:27-34]() is used to nest Rust-defined modules within the top-level `_accelerate` module.

**Sources:** [crates/pyext/src/lib.rs:27-115]()

### Python-Side Namespace Setup

Because PyO3 generates a single shared library, the standard Python import mechanism cannot automatically find nested submodules like `qiskit._accelerate.circuit`. Qiskit manually populates `sys.modules` during the initialization of the `qiskit` package [qiskit/__init__.py:55-130]().

```python
# Example from qiskit/__init__.py
sys.modules["qiskit._accelerate.circuit"] = _accelerate.circuit
sys.modules["qiskit._accelerate.sabre"] = _accelerate.sabre
```

This enables users and other Qiskit modules to use standard import syntax: `from qiskit._accelerate import circuit`.

**Sources:** [qiskit/__init__.py:48-130]()

## Cargo Workspace Structure

The Rust codebase is a workspace containing specialized crates [Cargo.toml:1-3]().

| Crate Name | Path | Primary Responsibility |
|------------|------|------------------------|
| `qiskit-circuit` | `crates/circuit` | Core circuit and DAG data structures. |
| `qiskit-transpiler` | `crates/transpiler` | Optimization passes, routing, and layout algorithms. |
| `qiskit-synthesis` | `crates/synthesis` | Unitary and gate synthesis algorithms. |
| `qiskit-accelerate` | `crates/accelerate` | General numerical and utility acceleration. |
| `qiskit-qasm2` / `qasm3` | `crates/qasm*` | High-performance OpenQASM parsers. |
| `qiskit-cext` | `crates/cext` | The C API implementation layer. |

**Sources:** [Cargo.toml:57-70](), [crates/accelerate/Cargo.toml:1-10]()

## C API Integration

Qiskit provides a C API to allow other compiled languages to interact with Qiskit's core data structures without going through Python.

1.  **Definition**: Functions are defined in Rust within the `qiskit-cext` crate.
2.  **Generation**: `qiskit-bindgen` (and the `cbindgen` tool [Cargo.toml:45]()) automatically generates C headers from the Rust source.
3.  **Export**: The `_accelerate.capi` submodule exposes these entry points [crates/pyext/src/lib.rs:41]().
4.  **Distribution**: Generated files are included in the Python package under `qiskit.capi` [setup.py:70]().

**Sources:** [Cargo.toml:45-60](), [setup.py:70](), [crates/pyext/src/lib.rs:41](), [qiskit/__init__.py:58]()

---

# Page: Module Organization

# Module Organization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.mergify.yml](.mergify.yml)
- [Cargo.lock](Cargo.lock)
- [Cargo.toml](Cargo.toml)
- [crates/accelerate/Cargo.toml](crates/accelerate/Cargo.toml)
- [crates/accelerate/src/lib.rs](crates/accelerate/src/lib.rs)
- [crates/bindgen/include/qiskit/version.h](crates/bindgen/include/qiskit/version.h)
- [crates/pyext/src/lib.rs](crates/pyext/src/lib.rs)
- [crates/qasm2/Cargo.toml](crates/qasm2/Cargo.toml)
- [crates/qasm3/Cargo.toml](crates/qasm3/Cargo.toml)
- [crates/qasm3/src/build.rs](crates/qasm3/src/build.rs)
- [crates/qasm3/src/expr.rs](crates/qasm3/src/expr.rs)
- [crates/transpiler/src/passes/mod.rs](crates/transpiler/src/passes/mod.rs)
- [docs/apidoc/index.rst](docs/apidoc/index.rst)
- [docs/apidoc/qiskit.circuit.QuantumCircuit.rst](docs/apidoc/qiskit.circuit.QuantumCircuit.rst)
- [docs/apidoc/qiskit.synthesis.unitary.aqc.rst](docs/apidoc/qiskit.synthesis.unitary.aqc.rst)
- [docs/apidoc/root.rst](docs/apidoc/root.rst)
- [docs/conf.py](docs/conf.py)
- [docs/index.rst](docs/index.rst)
- [docs/release_notes.rst](docs/release_notes.rst)
- [qiskit/VERSION.txt](qiskit/VERSION.txt)
- [qiskit/__init__.py](qiskit/__init__.py)
- [qiskit/circuit/__init__.py](qiskit/circuit/__init__.py)
- [qiskit/circuit/controlflow/__init__.py](qiskit/circuit/controlflow/__init__.py)
- [qiskit/quantum_info/__init__.py](qiskit/quantum_info/__init__.py)
- [qiskit/quantum_info/operators/__init__.py](qiskit/quantum_info/operators/__init__.py)
- [qiskit/quantum_info/operators/random.py](qiskit/quantum_info/operators/random.py)
- [qiskit/quantum_info/operators/symplectic/__init__.py](qiskit/quantum_info/operators/symplectic/__init__.py)
- [qiskit/quantum_info/operators/symplectic/pauli_utils.py](qiskit/quantum_info/operators/symplectic/pauli_utils.py)
- [qiskit/quantum_info/operators/symplectic/random.py](qiskit/quantum_info/operators/symplectic/random.py)
- [qiskit/quantum_info/random.py](qiskit/quantum_info/random.py)
- [qiskit/quantum_info/states/random.py](qiskit/quantum_info/states/random.py)
- [qiskit/transpiler/passes/__init__.py](qiskit/transpiler/passes/__init__.py)
- [qiskit/transpiler/passes/optimization/__init__.py](qiskit/transpiler/passes/optimization/__init__.py)
- [requirements.txt](requirements.txt)
- [setup.py](setup.py)
- [test/__init__.py](test/__init__.py)
- [test/python/quantum_info/operators/test_random.py](test/python/quantum_info/operators/test_random.py)

</details>



This page documents the organization of Qiskit's codebase into Python modules and Rust crates. It describes the directory structure, naming conventions, and the responsibilities of each major module. For information about how Python and Rust components interact at the technical level, see [Python-Rust Hybrid Architecture](#2.1).

## Overview

Qiskit's codebase is organized into two distinct but interconnected layers:

1. **Python modules** under `qiskit/` - User-facing API and high-level functionality.
2. **Rust crates** under `crates/` - Performance-critical implementations.
3. **Bridge layer** (`qiskit._accelerate`) - Python extension module that exposes Rust functionality via PyO3.

The Python layer provides the public API that users interact with, while the Rust layer implements core data structures and performance-critical algorithms. The bridge layer makes Rust implementations transparently accessible to Python code.

**Sources:** [qiskit/__init__.py:17-48](), [crates/pyext/src/lib.rs:38-40](), [setup.py:62-74]()

## Python Module Structure

### Top-Level Organization

The `qiskit` package is organized into several primary modules. The root `__init__.py` handles versioning checks and initializes the Rust acceleration layer.

```mermaid
graph TD
    qiskit["qiskit/"]
    
    circuit["qiskit.circuit<br/>Circuit construction"]
    transpiler["qiskit.transpiler<br/>Circuit transformation"]
    quantum_info["qiskit.quantum_info<br/>Operators & states"]
    synthesis["qiskit.synthesis<br/>Gate synthesis"]
    visualization["qiskit.visualization<br/>Circuit & result display"]
    primitives["qiskit.primitives<br/>Sampler & Estimator"]
    providers["qiskit.providers<br/>Backend abstraction"]
    qasm2["qiskit.qasm2<br/>QASM 2 I/O"]
    qasm3["qiskit.qasm3<br/>QASM 3 I/O"]
    qpy["qiskit.qpy<br/>QPY binary format"]
    accelerate["qiskit._accelerate<br/>Rust extension"]
    
    qiskit --> circuit
    qiskit --> transpiler
    qiskit --> quantum_info
    qiskit --> synthesis
    qiskit --> visualization
    qiskit --> primitives
    qiskit --> providers
    qiskit --> qasm2
    qiskit --> qasm3
    qiskit --> qpy
    qiskit --> accelerate
```

**Sources:** [qiskit/__init__.py:48-125](), [qiskit/transpiler/passes/__init__.py:193-202]()

### Core Modules

| Module | Location | Responsibilities |
|--------|----------|------------------|
| `qiskit.circuit` | `qiskit/circuit/` | `QuantumCircuit`, gates, instructions, and registers [qiskit/circuit/__init__.py]() |
| `qiskit.transpiler` | `qiskit/transpiler/` | Pass managers and transpilation logic [qiskit/transpiler/passes/__init__.py]() |
| `qiskit.quantum_info` | `qiskit/quantum_info/` | Operators, states, and random objects [qiskit/quantum_info/__init__.py]() |
| `qiskit.synthesis` | `qiskit/synthesis/` | Unitary and high-level synthesis routines |
| `qiskit.qasm2` | `qiskit/qasm2/` | OpenQASM 2 parsing/exporting |
| `qiskit.qasm3` | `qiskit/qasm3/` | OpenQASM 3 parsing/exporting |

**Sources:** [qiskit/transpiler/passes/__init__.py:193-202](), [qiskit/quantum_info/__init__.py:1-20]()

## Rust Crate Structure

### Workspace Organization

The Rust code is organized as a Cargo workspace [Cargo.toml:1-3](). This allows for shared dependencies and optimized builds across different functional units.

```mermaid
graph TD
    workspace["Cargo workspace<br/>crates/"]
    
    pyext["qiskit-pyext<br/>Python extension bridge"]
    circuit["qiskit-circuit<br/>Circuit data structures"]
    transpiler["qiskit-transpiler<br/>Transpiler passes"]
    accelerate["qiskit-accelerate<br/>Numerical algorithms"]
    synthesis["qiskit-synthesis<br/>Gate synthesis"]
    quantum_info["qiskit-quantum-info<br/>Quantum operators"]
    circuit_library["qiskit-circuit-library<br/>Standard circuits"]
    qasm2["qiskit-qasm2<br/>QASM 2 parser"]
    qasm3["qiskit-qasm3<br/>QASM 3 parser"]
    cext["qiskit-cext<br/>C API"]
    providers["qiskit-providers<br/>Provider utilities"]
    qpy["qiskit-qpy<br/>QPY serialization"]
    util["qiskit-util<br/>Common utilities"]
    
    workspace --> pyext
    workspace --> circuit
    workspace --> transpiler
    workspace --> accelerate
    workspace --> synthesis
    workspace --> quantum_info
    workspace --> circuit_library
    workspace --> qasm2
    workspace --> qasm3
    workspace --> cext
    workspace --> providers
    workspace --> qpy
    workspace --> util
```

**Sources:** [Cargo.toml:56-70](), [crates/pyext/src/lib.rs:41-112]()

### Rust Crate Responsibilities

| Crate | Location | Responsibilities |
|-------|----------|------------------|
| `qiskit-pyext` | `crates/pyext/` | PyO3 entry point; builds `_accelerate` extension [crates/pyext/src/lib.rs:40]() |
| `qiskit-circuit` | `crates/circuit/` | `CircuitData`, `DAGCircuit`, and standard gates [crates/pyext/src/lib.rs:101]() |
| `qiskit-transpiler` | `crates/transpiler/` | SABRE routing, layout passes, and scheduling [crates/transpiler/src/passes/mod.rs]() |
| `qiskit-accelerate` | `crates/accelerate/` | Numerical routines: Pauli expectation values, results processing [crates/accelerate/Cargo.toml:1-9]() |
| `qiskit-synthesis` | `crates/synthesis/` | Unitary decomposition (Euler, 2-qubit) and QFT synthesis [crates/pyext/src/lib.rs:92-120]() |
| `qiskit-quantum-info` | `crates/quantum-info/` | `SparsePauliOp` and sparse observables [crates/pyext/src/lib.rs:87-88]() |
| `qiskit-qasm2` / `qasm3` | `crates/qasm2/` / `qasm3/` | High-performance OpenQASM parsers [crates/qasm2/Cargo.toml](), [crates/qasm3/Cargo.toml]() |

**Sources:** [Cargo.toml:56-70](), [crates/pyext/src/lib.rs:41-120](), [crates/transpiler/src/passes/mod.rs:1-95]()

## Bridge Layer: qiskit._accelerate

The `qiskit._accelerate` module is a single Python extension built from the `qiskit-pyext` crate. It exposes Rust functionality as Python-importable submodules.

### Submodule Registration

The registration occurs in `crates/pyext/src/lib.rs` using the `add_submodule` helper [crates/pyext/src/lib.rs:27-34](). This creates a hierarchy of modules within the single shared library.

```mermaid
graph LR
    pyext["#[pymodule]<br/>_accelerate"]
    
    sub_circuit["_accelerate.circuit"]
    sub_sabre["_accelerate.sabre"]
    sub_synthesis["_accelerate.synthesis"]
    sub_qasm2["_accelerate.qasm2"]
    
    pyext --> sub_circuit
    pyext --> sub_sabre
    pyext --> sub_synthesis
    pyext --> sub_qasm2
    
    sub_circuit -.-> circuit_rs["crates/circuit"]
    sub_sabre -.-> transpiler_rs["crates/transpiler"]
    sub_synthesis -.-> synthesis_rs["crates/synthesis"]
    sub_qasm2 -.-> qasm2_rs["crates/qasm2"]
```

**Sources:** [crates/pyext/src/lib.rs:41-120](), [qiskit/__init__.py:55-125]()

### Python Module Injection

Because PyO3 generates a single shared library, the standard Python import mechanism would not find nested submodules like `qiskit._accelerate.circuit`. Qiskit solves this by manually injecting these submodules into `sys.modules` during the initialization of `qiskit/__init__.py`.

Example of injection logic:
```python
# qiskit/__init__.py
from . import _accelerate
sys.modules["qiskit._accelerate.circuit"] = _accelerate.circuit
sys.modules["qiskit._accelerate.sabre"] = _accelerate.sabre
```

This ensures that `import qiskit._accelerate.sabre` works correctly for the user and other internal modules.

**Sources:** [qiskit/__init__.py:50-59]()

## Python-to-Rust Mapping

The following diagram illustrates how specific Python entities map to their Rust implementations through the bridge layer.

```mermaid
graph LR
    subgraph "Python Entity Space"
        py_circuit["qiskit.circuit.QuantumCircuit"]
        py_sabre["qiskit.transpiler.passes.SabreSwap"]
        py_pauli["qiskit.quantum_info.SparsePauliOp"]
    end

    subgraph "Bridge (qiskit._accelerate)"
        accel_circuit["_accelerate.circuit"]
        accel_sabre["_accelerate.sabre"]
        accel_qinfo["_accelerate.sparse_pauli_op"]
    end

    subgraph "Rust Entity Space"
        rs_circuit["qiskit_circuit::circuit::CircuitData"]
        rs_sabre["qiskit_transpiler::passes::sabre::sabre"]
        rs_qinfo["qiskit_quantum_info::sparse_pauli_op"]
    end

    py_circuit --> accel_circuit --> rs_circuit
    py_sabre --> accel_sabre --> rs_sabre
    py_pauli --> accel_qinfo --> rs_qinfo
```

**Sources:** [qiskit/__init__.py:59-95](), [crates/pyext/src/lib.rs:85-101](), [crates/transpiler/src/passes/mod.rs:1-95]()

## Build System Integration

Qiskit uses `setuptools-rust` to manage the multi-language build process.

*   **`setup.py`**: Defines the `RustExtension` for `qiskit._accelerate`, pointing to the `crates/pyext/Cargo.toml` manifest [setup.py:63-74]().
*   **Features**: Build-time features like `cache_pygates` or `mimalloc` are passed from environment variables to the Rust compiler [setup.py:48-60]().
*   **C API**: The `qiskit.capi` module is generated during the build process to provide a stable C interface for the extension [setup.py:70]().

**Sources:** [setup.py:1-74](), [Cargo.toml:49-54]()

---

# Page: Core Circuit Representation

# Core Circuit Representation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/accelerate/src/twirling.rs](crates/accelerate/src/twirling.rs)
- [crates/circuit/src/circuit_data.rs](crates/circuit/src/circuit_data.rs)
- [crates/circuit/src/circuit_instruction.rs](crates/circuit/src/circuit_instruction.rs)
- [crates/circuit/src/converters.rs](crates/circuit/src/converters.rs)
- [crates/circuit/src/dag_circuit.rs](crates/circuit/src/dag_circuit.rs)
- [crates/circuit/src/dag_node.rs](crates/circuit/src/dag_node.rs)
- [crates/circuit/src/gate_matrix.rs](crates/circuit/src/gate_matrix.rs)
- [crates/circuit/src/imports.rs](crates/circuit/src/imports.rs)
- [crates/circuit/src/operations.rs](crates/circuit/src/operations.rs)
- [crates/circuit/src/packed_instruction.rs](crates/circuit/src/packed_instruction.rs)
- [crates/transpiler/src/passes/high_level_synthesis.rs](crates/transpiler/src/passes/high_level_synthesis.rs)
- [qiskit/circuit/barrier.py](qiskit/circuit/barrier.py)
- [qiskit/circuit/measure.py](qiskit/circuit/measure.py)
- [qiskit/circuit/parameter.py](qiskit/circuit/parameter.py)
- [qiskit/circuit/parameterexpression.py](qiskit/circuit/parameterexpression.py)
- [qiskit/circuit/parametertable.py](qiskit/circuit/parametertable.py)
- [qiskit/circuit/parametervector.py](qiskit/circuit/parametervector.py)
- [qiskit/circuit/quantumcircuit.py](qiskit/circuit/quantumcircuit.py)
- [qiskit/circuit/reset.py](qiskit/circuit/reset.py)
- [test/python/circuit/library/test_pauli_product_rotation.py](test/python/circuit/library/test_pauli_product_rotation.py)
- [test/python/circuit/test_circuit_multi_registers.py](test/python/circuit/test_circuit_multi_registers.py)
- [test/python/circuit/test_circuit_operations.py](test/python/circuit/test_circuit_operations.py)
- [test/python/circuit/test_circuit_properties.py](test/python/circuit/test_circuit_properties.py)
- [test/python/circuit/test_parameters.py](test/python/circuit/test_parameters.py)
- [test/python/circuit/test_rust_equivalence.py](test/python/circuit/test_rust_equivalence.py)

</details>



This page describes the foundational data structures for representing quantum circuits in Qiskit. It covers the primary classes and their relationships that form the core representation of quantum circuits, including the central `QuantumCircuit` class, instructions and gates, and the parameter system. For details about circuit transformations through the transpiler, see [Transpiler System](#4).

This is a PARENT page. Do not go into deep technical detail — that belongs in the child pages. Instead, this page provides a high-level overview and links to each child page for details.

## 1. Overview of Core Components

The core representation of quantum circuits in Qiskit consists of three main components:

1.  **QuantumCircuit**: The primary user interface for defining and manipulating quantum circuits. For details, see [QuantumCircuit and Instructions](#3.1).
2.  **Instruction/Gate**: The building blocks of circuits that represent quantum operations. For details, see [QuantumCircuit and Instructions](#3.1) and [Circuit Library and Standard Gates](#3.5).
3.  **Parameter/ParameterExpression**: Symbolic variables for parameterized circuits. For details, see [Parameter System and Symbolic Computation](#3.2).

These components interact to create a flexible and expressive system for defining quantum algorithms.

### Diagram: Core Entity Mapping
The following diagram maps high-level concepts to the specific code entities that implement them across the Python and Rust layers.

```mermaid
graph TD
    subgraph "Python User Space"
        QC_PY["QuantumCircuit (qiskit/circuit/quantumcircuit.py)"]
        PARAM_PY["Parameter (qiskit/circuit/parameter.py)"]
        INSTR_PY["Instruction (qiskit/circuit/instruction.py)"]
    end

    subgraph "Rust Accelerated Core"
        CD_RS["CircuitData (crates/circuit/src/circuit_data.rs)"]
        PI_RS["PackedInstruction (crates/circuit/src/packed_instruction.rs)"]
        PO_RS["PackedOperation (crates/circuit/src/packed_instruction.rs)"]
        PE_RS["ParameterExpression (crates/circuit/src/parameter/parameter_expression.rs)"]
    end

    QC_PY -- "owns _data handle to" --> CD_RS
    INSTR_PY -- "maps to" --> PO_RS
    PARAM_PY -- "maps to" --> PE_RS
    CD_RS -- "contains list of" --> PI_RS
    PI_RS -- "contains" --> PO_RS
```
Sources: [qiskit/circuit/quantumcircuit.py:36-39](), [qiskit/circuit/quantumcircuit.py:175](), [crates/circuit/src/circuit_data.rs:162-166](), [crates/circuit/src/packed_instruction.rs:149-165]()

## 2. Circuit Structure and Data Model

A `QuantumCircuit` in Qiskit is constructed from quantum bits (qubits), classical bits (clbits), and operations applied to these bits.

### 2.1 Bits and Registers
The circuit data model distinguishes between bits and registers:
- **Bits**: Individual units (`Qubit`, `Clbit`). [qiskit/circuit/quantumcircuit.py:49-54]()
- **Registers**: Collections of bits (`QuantumRegister`, `ClassicalRegister`). [qiskit/circuit/quantumcircuit.py:48-55]()

### 2.2 Circuit Data Representation
The core data structure in a `QuantumCircuit` is the `data` attribute. In the Python layer, this appears as a list of `CircuitInstruction` objects. [qiskit/circuit/quantumcircuit.py:173](). Internally, this is backed by Rust's `CircuitData`. [qiskit/circuit/quantumcircuit.py:36]().

Each `CircuitInstruction` (Python) or `PackedInstruction` (Rust) links an operation to its operands:
1. **operation**: The quantum operation (e.g., `StandardGate`). [crates/circuit/src/circuit_instruction.rs:81]()
2. **qubits**: The quantum bits the operation acts on. [crates/circuit/src/circuit_instruction.rs:83-84]()
3. **clbits**: The classical bits for measurement or control. [crates/circuit/src/circuit_instruction.rs:86-87]()

For details, see [QuantumCircuit and Instructions](#3.1).

## 3. Instructions and Gates

Instructions form the building blocks of quantum circuits. Qiskit uses a hierarchy to distinguish between general operations and unitary gates.

### 3.1 Instruction Hierarchy
- **Operation**: The base interface for anything that can be added to a circuit. [qiskit/circuit/operation.py:22]()
- **Instruction**: An operation that may include non-unitary components (e.g., `Measure`). [qiskit/circuit/instruction.py:52]()
- **Gate**: A unitary instruction that supports methods like `inverse()` and `control()`. [qiskit/circuit/gate.py:25]()

### 3.2 Standard Gates
Qiskit includes a library of `StandardGate` definitions (e.g., `HGate`, `CXGate`) which are optimized in Rust for performance. [crates/circuit/src/operations.rs:51]().

For details, see [Circuit Library and Standard Gates](#3.5).

## 4. Parameter System

The parameter system enables symbolic quantum circuits where gate angles or other properties are variables rather than fixed values.

### 4.1 Parameter Classes
- **Parameter**: A named symbolic variable. [qiskit/circuit/parameter.py:27]()
- **ParameterExpression**: A symbolic formula (e.g., `theta * 2`). [qiskit/circuit/parameterexpression.py:23]()
- **ParameterVector**: A collection of parameters, often used for machine learning models. [qiskit/circuit/parametervector.py:27]()

For details, see [Parameter System and Symbolic Computation](#3.2).

### 4.2 Binding and Symbolic Replay
When a circuit is bound to concrete values, the `ParameterExpression` is evaluated. Qiskit uses a `_qpy_replay` mechanism to rebuild expressions from Rust-stored opcodes. [qiskit/circuit/parameterexpression.py:85-93]().

```mermaid
graph LR
    subgraph "Symbolic Representation"
        P["Parameter('theta')"] --> PE["ParameterExpression"]
        PE -- "contains" --> REPLAY["_qpy_replay (OpCodes)"]
    end

    subgraph "Evaluation"
        VALS["{theta: 3.14}"] --> EVAL["evaluate()"]
        REPLAY --> EVAL
        EVAL --> RES["float (3.14)"]
    end
```
Sources: [qiskit/circuit/parameterexpression.py:85-156](), [crates/circuit/src/operations.rs:54-58]()

## 5. Circuit Manipulation

`QuantumCircuit` provides several methods for building and combining circuits:
- **append()**: Adds an instruction to the end of the circuit. [qiskit/circuit/quantumcircuit.py:467]()
- **compose()**: Merges another circuit into the current one, with optional qubit mapping. [qiskit/circuit/quantumcircuit.py:1000]()
- **to_gate() / to_instruction()**: Packages a circuit as a single block for use in larger circuits. [qiskit/circuit/quantumcircuit.py:1070-1081]()

## 6. Relationship to Other Representations

The in-memory representation (`CircuitData`) is often converted to other formats for specific tasks:

| Target Representation | Use Case | Code Entity |
| :--- | :--- | :--- |
| **DAG** | Transpiler passes and optimizations | `DAGCircuit` [crates/circuit/src/dag_circuit.rs:26]() |
| **OpenQASM** | Hardware execution / Export | `qasm2`, `qasm3` |
| **QPY** | Binary serialization | `qpy` |

For details on graph-based analysis, see [DAG Circuit Representation](#3.3). For performance details, see [Rust Circuit Implementation](#3.4).

Sources: [qiskit/circuit/quantumcircuit.py:36-39](), [crates/circuit/src/circuit_data.rs:162-170](), [crates/circuit/src/dag_circuit.rs:25-30]()

---

# Page: QuantumCircuit and Instructions

# QuantumCircuit and Instructions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [qiskit/circuit/barrier.py](qiskit/circuit/barrier.py)
- [qiskit/circuit/controlflow/_builder_utils.py](qiskit/circuit/controlflow/_builder_utils.py)
- [qiskit/circuit/controlflow/break_loop.py](qiskit/circuit/controlflow/break_loop.py)
- [qiskit/circuit/controlflow/builder.py](qiskit/circuit/controlflow/builder.py)
- [qiskit/circuit/controlflow/continue_loop.py](qiskit/circuit/controlflow/continue_loop.py)
- [qiskit/circuit/controlflow/control_flow.py](qiskit/circuit/controlflow/control_flow.py)
- [qiskit/circuit/controlflow/for_loop.py](qiskit/circuit/controlflow/for_loop.py)
- [qiskit/circuit/controlflow/if_else.py](qiskit/circuit/controlflow/if_else.py)
- [qiskit/circuit/controlflow/switch_case.py](qiskit/circuit/controlflow/switch_case.py)
- [qiskit/circuit/controlflow/while_loop.py](qiskit/circuit/controlflow/while_loop.py)
- [qiskit/circuit/controlledgate.py](qiskit/circuit/controlledgate.py)
- [qiskit/circuit/gate.py](qiskit/circuit/gate.py)
- [qiskit/circuit/instruction.py](qiskit/circuit/instruction.py)
- [qiskit/circuit/instructionset.py](qiskit/circuit/instructionset.py)
- [qiskit/circuit/measure.py](qiskit/circuit/measure.py)
- [qiskit/circuit/parameter.py](qiskit/circuit/parameter.py)
- [qiskit/circuit/parameterexpression.py](qiskit/circuit/parameterexpression.py)
- [qiskit/circuit/parametertable.py](qiskit/circuit/parametertable.py)
- [qiskit/circuit/parametervector.py](qiskit/circuit/parametervector.py)
- [qiskit/circuit/quantumcircuit.py](qiskit/circuit/quantumcircuit.py)
- [qiskit/circuit/reset.py](qiskit/circuit/reset.py)
- [qiskit/qasm/libs/qelib1.inc](qiskit/qasm/libs/qelib1.inc)
- [qiskit/transpiler/passes/optimization/optimize_1q_gates.py](qiskit/transpiler/passes/optimization/optimize_1q_gates.py)
- [test/python/circuit/test_circuit_multi_registers.py](test/python/circuit/test_circuit_multi_registers.py)
- [test/python/circuit/test_circuit_operations.py](test/python/circuit/test_circuit_operations.py)
- [test/python/circuit/test_circuit_properties.py](test/python/circuit/test_circuit_properties.py)
- [test/python/circuit/test_control_flow.py](test/python/circuit/test_control_flow.py)
- [test/python/circuit/test_control_flow_builders.py](test/python/circuit/test_control_flow_builders.py)
- [test/python/circuit/test_controlled_gate.py](test/python/circuit/test_controlled_gate.py)
- [test/python/circuit/test_gate_power.py](test/python/circuit/test_gate_power.py)
- [test/python/circuit/test_instructions.py](test/python/circuit/test_instructions.py)
- [test/python/circuit/test_parameters.py](test/python/circuit/test_parameters.py)
- [test/python/circuit/test_registerless_circuit.py](test/python/circuit/test_registerless_circuit.py)
- [test/python/transpiler/test_optimize_1q_gates.py](test/python/transpiler/test_optimize_1q_gates.py)

</details>



This page documents the core Python classes for representing quantum circuits and operations in Qiskit: the `QuantumCircuit` class, the `Operation` interface, and the `Instruction` class hierarchy. These classes form the primary user-facing API for constructing and manipulating quantum circuits.

---

## Overview: Circuit Representation Components

The circuit representation system in Qiskit consists of several interconnected components that work together to store and manipulate quantum operations:

```mermaid
graph TB
    subgraph "User-Facing Classes"
        QC["QuantumCircuit<br/>Main container class"]
        Op["Operation<br/>Interface/protocol"]
        Inst["Instruction<br/>Base implementation"]
    end
    
    subgraph "Storage Layer"
        CD["CircuitData<br/>(Rust: qiskit._accelerate.circuit)"]
        CI["CircuitInstruction<br/>Single operation + context"]
        PI["PackedInstruction<br/>(Rust representation)"]
    end
    
    subgraph "Instruction Types"
        Gate["Gate<br/>Unitary operations"]
        Meas["Measure<br/>Measurement"]
        Bar["Barrier<br/>Compiler directive"]
        Reset["Reset<br/>Qubit reset"]
        CF["ControlFlowOp<br/>If/While/For/Switch"]
        Anno["AnnotatedOperation<br/>Control/Power modifiers"]
    end
    
    subgraph "Bit Resources"
        Qubit["Qubit<br/>Quantum bit handle"]
        Clbit["Clbit<br/>Classical bit handle"]
    end
    
    QC --> CD
    CD --> CI
    CI --> PI
    CI --> Inst
    
    Op --> Inst
    Inst --> Gate
    Inst --> Meas
    Inst --> Bar
    Inst --> Reset
    Op --> CF
    Op --> Anno
    
    CI --> Qubit
    CI --> Clbit
```

**Sources:** [qiskit/circuit/quantumcircuit.py:111-303](), [qiskit/circuit/instruction.py:51-102](), [qiskit/circuit/operation.py:1-50]()

---

## The QuantumCircuit Class

`QuantumCircuit` is the primary class for constructing and representing quantum circuits. It maintains a list of quantum and classical bits, registers, and a sequence of instructions that operate on those bits.

### Core Structure

```mermaid
classDiagram
    class QuantumCircuit {
        -CircuitData _data
        -List~Qubit~ _qubits
        -List~Clbit~ _clbits
        -List~QuantumRegister~ _qregs
        -List~ClassicalRegister~ _cregs
        -ParameterExpression _global_phase
        -str _name
        -dict _metadata
        +append(operation, qargs, cargs) InstructionSet
        +_append(operation, qargs, cargs) CircuitInstruction
        +compose(other, qubits, clbits, inplace) QuantumCircuit
        +to_instruction() Instruction
        +to_gate() Gate
        +assign_parameters(parameters, inplace) QuantumCircuit
        +data QuantumCircuitData
        +parameters ParameterView
        +num_qubits int
        +num_clbits int
    }
```

The `QuantumCircuit` class is defined in [qiskit/circuit/quantumcircuit.py:111-150](). Key attributes include:

| Attribute | Type | Description |
|-----------|------|-------------|
| `_data` | `CircuitData` | Rust-backed storage for circuit instructions [qiskit/circuit/quantumcircuit.py:36-36]() |
| `_qubits` | `list[Qubit]` | List of quantum bits in the circuit [qiskit/circuit/quantumcircuit.py:186-186]() |
| `_clbits` | `list[Clbit]` | List of classical bits in the circuit [qiskit/circuit/quantumcircuit.py:172-172]() |
| `_qregs` | `list[QuantumRegister]` | Quantum registers (groups of qubits) [qiskit/circuit/quantumcircuit.py:190-190]() |
| `_cregs` | `list[ClassicalRegister]` | Classical registers (groups of clbits) [qiskit/circuit/quantumcircuit.py:170-170]() |
| `global_phase` | `ParameterExpression \| float` | Global phase of the circuit [qiskit/circuit/quantumcircuit.py:160-160]() |
| `name` | `str` | Optional name for the circuit [qiskit/circuit/quantumcircuit.py:163-163]() |
| `metadata` | `dict` | User-provided metadata [qiskit/circuit/quantumcircuit.py:161-162]() |

**Sources:** [qiskit/circuit/quantumcircuit.py:111-303]()

---

## The Operation Interface

The `Operation` interface defines the protocol that all quantum operations must implement. It is an abstract base class that specifies the minimal required properties and methods.

```mermaid
classDiagram
    class Operation {
        <<interface>>
        +name str
        +num_qubits int
        +num_clbits int
        +params list
    }
    
    class Instruction {
        +definition QuantumCircuit
        +is_parameterized() bool
        +inverse(annotated) Operation
        +copy(name) Instruction
    }
    
    class Gate {
        +to_matrix() ndarray
        +control(...) ControlledGate
        +power(exponent) Gate
    }
    
    Operation <|-- Instruction
    Instruction <|-- Gate
```

The key properties defined by `Operation` are:
- **`name`**: String identifier for the operation type.
- **`num_qubits`**: Number of quantum bits the operation acts on.
- **`num_clbits`**: Number of classical bits the operation acts on.
- **`params`**: List of parameters (numeric values or `ParameterExpression` objects).

**Sources:** [qiskit/circuit/operation.py:1-50](), [qiskit/circuit/instruction.py:51-102]()

---

## The Instruction Class

`Instruction` is the base implementation of the `Operation` interface. It represents a generic quantum instruction that may be implementable on hardware or in simulation.

### Instruction Structure

```mermaid
graph TB
    subgraph "Instruction Attributes"
        Name["_name: str<br/>Operation identifier"]
        Qubits["_num_qubits: int<br/>Qubit width"]
        Clbits["_num_clbits: int<br/>Classical bit width"]
        Params["_params: list<br/>Numeric or symbolic parameters"]
        Label["_label: str<br/>Optional user label"]
        Def["_definition: QuantumCircuit<br/>Decomposition into simpler ops"]
    end
    
    Name --> Inst["Instruction instance"]
    Qubits --> Inst
    Clbits --> Inst
    Params --> Inst
    Label --> Inst
    Def --> Inst
```

Key implementation details from [qiskit/circuit/instruction.py:51-133]():

- **`__init__(name, num_qubits, num_clbits, params, label=None)`**: Constructor [qiskit/circuit/instruction.py:59-101]().
- **`base_class` property**: Returns the base class for compatibility checks [qiskit/circuit/instruction.py:103-133]().
- **`params`**: Two instructions are considered equal if they have the same name, dimensions, and params [qiskit/circuit/instruction.py:154-173]().
- **`soft_compare`**: A comparison method that is insensitive to parameters [test/python/circuit/test_instructions.py:93-132]().

### The Definition Property

The `definition` property provides a decomposition of a complex instruction into simpler operations. If the `_definition` attribute is `None`, the instruction is considered opaque or fundamental [qiskit/circuit/instruction.py:98-99]().

**Sources:** [qiskit/circuit/instruction.py:51-133](), [test/python/circuit/test_instructions.py:14-100]()

---

## Instruction Type Hierarchy

### Gates (Unitary Operations)

The `Gate` class represents unitary operations. Gates are fundamental quantum operations that preserve the norm of quantum states.

```mermaid
classDiagram
    class Gate {
        +to_matrix() ndarray
        +control(num_ctrl_qubits, label, ctrl_state, annotated) ControlledGate
        +power(exponent, annotated) Gate
    }
    
    class ControlledGate {
        +num_ctrl_qubits int
        +ctrl_state int
        +base_gate Gate
    }
    
    Instruction <|-- Gate
    Gate <|-- ControlledGate
```

- **`to_matrix()`**: Returns a NumPy array for the gate's unitary matrix [qiskit/circuit/gate.py:49-61]().
- **`control()`**: Returns a controlled version of the gate, either as a `ControlledGate` or an `AnnotatedOperation` [qiskit/circuit/gate.py:120-164]().
- **`power()`**: Raises the gate to a power [qiskit/circuit/gate.py:63-94]().

**Sources:** [qiskit/circuit/gate.py:26-164](), [qiskit/circuit/controlledgate.py:31-112]()

### Special Instructions

| Class | Purpose |
|-------|---------|
| `Measure` | Quantum measurement in computational basis [test/python/circuit/test_circuit_operations.py:50-60]() |
| `Barrier` | Compiler directive to prevent optimization across boundaries [test/python/circuit/test_circuit_operations.py:24-24]() |
| `Reset` | Incoherent reset to $|0\rangle$ state [qiskit/circuit/reset.py:21-38]() |
| `Delay` | Wait for specified duration [qiskit/circuit/quantumcircuit.py:74-74]() |

**Sources:** [qiskit/circuit/quantumcircuit.py:74-75](), [test/python/circuit/test_circuit_operations.py:24-60]()

### Control Flow Operations

Control flow operations inherit from `ControlFlowOp` and contain sub-circuits (blocks) [qiskit/circuit/quantumcircuit.py:58-66]():
- **`IfElseOp`**: Conditional execution [qiskit/circuit/controlflow/if_else.py]().
- **`WhileLoopOp`**: Repeated execution while a condition is met [qiskit/circuit/controlflow/while_loop.py]().
- **`ForLoopOp`**: Iteration over a set [qiskit/circuit/controlflow/for_loop.py]().
- **`SwitchCaseOp`**: Multi-way branching [qiskit/circuit/controlflow/switch_case.py]().

**Sources:** [qiskit/circuit/quantumcircuit.py:58-66]()

---

## CircuitData and CircuitInstruction

### CircuitData (Rust-backed storage)

`CircuitData` is the high-performance Rust implementation for circuit storage. It is accessed via `QuantumCircuit._data` [qiskit/circuit/quantumcircuit.py:36-36]().

### CircuitInstruction

`CircuitInstruction` bundles an `Operation` with its qubit and clbit arguments.

```mermaid
classDiagram
    class CircuitInstruction {
        +operation Operation
        +qubits tuple~Qubit~
        +clbits tuple~Clbit~
    }
```

This structure is used in the `QuantumCircuit.data` view [qiskit/circuit/quantumcircuitdata.py:73-73]().

**Sources:** [qiskit/circuit/quantumcircuit.py:36-38](), [qiskit/circuit/quantumcircuitdata.py:73-73]()

---

## Adding Operations to Circuits

### The append() Method

The `append()` method is the primary way to add operations to a circuit. It resolves qubit and clbit specifiers (integers, slices, or bits) to the internal bit representation [test/python/circuit/test_circuit_operations.py:50-93]().

- **Resolving Integers**: `qc.append(Measure(), [0], [0])` [test/python/circuit/test_circuit_operations.py:50-60]().
- **Resolving Slices**: `qc.append(Measure(), slice(0, 2), slice(0, 2))` [test/python/circuit/test_circuit_operations.py:82-93]().
- **Validation**: `append` rejects out-of-range indices and duplicate bits in a single instruction [test/python/circuit/test_circuit_operations.py:105-138]().

**Sources:** [test/python/circuit/test_circuit_operations.py:50-150]()

---

## Parameter Integration

Instructions can contain `Parameter` or `ParameterExpression` objects for symbolic computation [qiskit/circuit/parameterexpression.py:22-23]().

```mermaid
graph LR
    subgraph "Parametric Circuit"
        Param["Parameter('θ')"]
        Expr["θ * 2"]
    end
    
    subgraph "Circuit Instructions"
        RZ1["RZGate(θ)"]
        RZ2["RZGate(θ * 2)"]
    end
    
    Param --> RZ1
    Expr --> RZ2
```

The `QuantumCircuit` tracks these parameters in a parameter table [test/python/circuit/test_parameters.py:39-64]().

**Sources:** [qiskit/circuit/parameterexpression.py:22-23](), [test/python/circuit/test_parameters.py:39-64]()

---

# Page: Parameter System and Symbolic Computation

# Parameter System and Symbolic Computation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/circuit/src/parameter/parameter_expression.rs](crates/circuit/src/parameter/parameter_expression.rs)
- [crates/circuit/src/parameter/symbol_expr.rs](crates/circuit/src/parameter/symbol_expr.rs)
- [crates/qasm3/src/circuit.rs](crates/qasm3/src/circuit.rs)
- [crates/qasm3/src/lib.rs](crates/qasm3/src/lib.rs)
- [crates/quantum_info/src/unitary_compose.rs](crates/quantum_info/src/unitary_compose.rs)
- [qiskit/circuit/barrier.py](qiskit/circuit/barrier.py)
- [qiskit/circuit/measure.py](qiskit/circuit/measure.py)
- [qiskit/circuit/parameter.py](qiskit/circuit/parameter.py)
- [qiskit/circuit/parameterexpression.py](qiskit/circuit/parameterexpression.py)
- [qiskit/circuit/parametertable.py](qiskit/circuit/parametertable.py)
- [qiskit/circuit/parametervector.py](qiskit/circuit/parametervector.py)
- [qiskit/circuit/quantumcircuit.py](qiskit/circuit/quantumcircuit.py)
- [qiskit/circuit/reset.py](qiskit/circuit/reset.py)
- [releasenotes/notes/use-optimize-in-sparsepauliop-simplify-7f16809a26253377.yaml](releasenotes/notes/use-optimize-in-sparsepauliop-simplify-7f16809a26253377.yaml)
- [test/python/circuit/test_circuit_multi_registers.py](test/python/circuit/test_circuit_multi_registers.py)
- [test/python/circuit/test_circuit_operations.py](test/python/circuit/test_circuit_operations.py)
- [test/python/circuit/test_circuit_properties.py](test/python/circuit/test_circuit_properties.py)
- [test/python/circuit/test_parameter_expression.py](test/python/circuit/test_parameter_expression.py)
- [test/python/circuit/test_parameters.py](test/python/circuit/test_parameters.py)

</details>



## Purpose and Scope

This document describes Qiskit's parameter system that enables **symbolic quantum circuits** where gate parameters can be symbolic expressions rather than concrete numeric values. This system allows circuits to be constructed with free parameters that can be bound to specific values later, which is essential for variational quantum algorithms like VQE and QAOA.

For information about real-time typed classical variables and expressions, see [Circuit Real-time Classical Data](#circuit-real-time-methods). This page focuses specifically on compile-time parametrization using the `Parameter`, `ParameterExpression`, and `ParameterVector` classes.

**Sources:** [qiskit/circuit/quantumcircuit.py:43-44](), [qiskit/circuit/quantumcircuit.py:67-70]()

## System Architecture Overview

The parameter system is a hybrid Python-Rust implementation. The core symbolic logic, expression evaluation, and tracking tables reside in Rust for performance, while Python provides the user-facing API.

```mermaid
graph TB
    subgraph "Python API Layer"
        ParameterPy["Parameter<br/>(qiskit.circuit.parameter)"]
        ParamVec["ParameterVector<br/>(qiskit.circuit.parametervector)"]
        ParamExprPy["ParameterExpression<br/>(qiskit.circuit.parameterexpression)"]
    end
    
    subgraph "Rust Core - qiskit._accelerate.circuit"
        ParamEnum["Param enum<br/>(Internal representation)"]
        Float["Param::Float(f64)"]
        PExpr["Param::ParameterExpression<br/>(Arc&lt;ParameterExpression&gt;)"]
        
        Symbol["Symbol<br/>(parameter/symbol_expr.rs)<br/>UUID-based identity"]
        SymExpr["SymbolExpr<br/>Expression tree nodes"]
        Value["Value<br/>Int/Real/Complex"]
        OpCodeSeq["OpCode sequence<br/>Fast evaluation"]
    end
    
    subgraph "Parameter Tracking"
        ParamTable["ParameterTable<br/>(Rust-side CircuitData field)<br/>UUID → instruction locations"]
        ParamView["ParameterView<br/>(qiskit.circuit.parametertable)<br/>Read-only parameter set"]
    end
    
    subgraph "Circuit Integration"
        CircuitData["CircuitData<br/>(Rust-backed storage)"]
        PackedInst["PackedInstruction<br/>params: SmallVec&lt;Param&gt;"]
        GlobalPhase["global_phase: Param"]
    end
    
    ParameterPy --> ParamEnum
    ParamVec --> ParameterPy
    ParamExprPy --> ParamEnum
    
    ParamEnum --> Float
    ParamEnum --> PExpr
    
    PExpr --> SymExpr
    SymExpr --> Symbol
    SymExpr --> Value
    PExpr --> OpCodeSeq
    
    Symbol --> ParamTable
    ParamTable --> CircuitData
    CircuitData --> PackedInst
    CircuitData --> GlobalPhase
    PackedInst -.contains.-> ParamEnum
    GlobalPhase -.is a.-> ParamEnum
    
    CircuitData --> ParamView
    ParamView -.queries.-> ParamTable
```

**Sources:** [qiskit/circuit/parameter.py:18-19](), [qiskit/circuit/parameterexpression.py:22-24](), [qiskit/circuit/parametervector.py:18-19](), [crates/circuit/src/parameter/parameter_expression.rs:87-98](), [qiskit/circuit/quantumcircuit.py:36-39]()

## Core Data Structures

### Parameter and Symbol Identity

A `Parameter` represents a symbolic variable. Each parameter is uniquely identified by a **UUID**, allowing the system to distinguish between parameters even if they share the same name (though name uniqueness is enforced within a single circuit).

```mermaid
graph LR
    subgraph "Parameter Entity"
        PClass["Parameter class<br/>qiskit._accelerate.circuit.Parameter"]
        Symbol["Symbol struct<br/>crates/circuit/src/parameter/symbol_expr.rs"]
        UUID["UUID (128-bit)<br/>Unique identifier"]
    end
    
    subgraph "Circuit Usage"
        ParamTable["ParameterTable<br/>(Inside CircuitData)"]
        Usage["usage: (instr_index, param_index)"]
    end
    
    PClass --> Symbol
    Symbol --> UUID
    UUID --> ParamTable
    ParamTable --> Usage
```

**Key characteristics:**
- **Equality:** Parameters are equal if and only if their UUIDs match [test/python/circuit/test_parameters.py:120-130]().
- **Uniqueness:** Adding a second parameter with the same name to a circuit raises a `CircuitError` [test/python/circuit/test_parameters.py:149-155]().
- **Immutability:** Parameters are immutable handles; their meaning is defined by how they are bound in a circuit.

**Sources:** [qiskit/circuit/parameter.py:18-19](), [test/python/circuit/test_parameters.py:120-130](), [test/python/circuit/test_parameters.py:149-155]()

### ParameterExpression and Symbolic Trees

`ParameterExpression` allows for mathematical operations on parameters. It is backed by a symbolic expression engine in Rust that supports:
- **Arithmetic:** Addition, subtraction, multiplication, division, and power [qiskit/circuit/parameterexpression.py:27-49]().
- **Trigonometry:** `sin`, `cos`, `tan`, `arcsin`, `arccos`, `arctan` [qiskit/circuit/parameterexpression.py:33-45]().
- **Evaluation:** Expressions can be evaluated numerically if all constituent parameters are bound [crates/circuit/src/parameter/parameter_expression.rs:131-133]().

The internal representation uses a **QPY replay** mechanism to reconstruct expressions for interoperability with libraries like SymPy [qiskit/circuit/parameterexpression.py:85-156]().

**Sources:** [qiskit/circuit/parameterexpression.py:23-24](), [qiskit/circuit/parameterexpression.py:85-156](), [crates/circuit/src/parameter/parameter_expression.rs:141-180]()

### ParameterVector

`ParameterVector` is a convenience class for managing lists of parameters. It allows for indexed access (e.g., `vec[0]`) and provides a structured way to handle large numbers of parameters in variational circuits.

**Sources:** [qiskit/circuit/parametervector.py:18-19](), [test/python/circuit/test_parameter_expression.py:35-38]()

## Parameter Tracking and Management

### ParameterTable

The `ParameterTable` (implemented within the Rust `CircuitData` structure) maintains a mapping from each `Parameter` to the specific instructions and parameter indices where it is used.

**Tracking Invariants:**
- Every `ParameterExpression` in a circuit must have its constituent parameters tracked in the table [test/python/circuit/test_parameters.py:48-57]().
- Global phase parameters are tracked with a `None` instruction index [test/python/circuit/test_parameters.py:70-75]().
- If a parameter is bound and no longer appears in any expression, it is removed from the table.

**Sources:** [test/python/circuit/test_parameters.py:39-64](), [test/python/circuit/test_parameters.py:70-75](), [qiskit/circuit/quantumcircuit.py:36-38]()

### ParameterView

The `ParameterView` provides a read-only, set-like interface to the parameters currently in a circuit. It supports standard set operations but maintains a deterministic order (usually lexicographical by name or vector index).

**Sources:** [qiskit/circuit/parametertable.py:19-32](), [qiskit/circuit/parametertable.py:78-89]()

## Binding and Evaluation Flow

The process of replacing symbolic parameters with concrete values is known as **binding**.

```mermaid
sequenceDiagram
    participant User as User (Python)
    participant QC as QuantumCircuit
    participant PT as ParameterTable (Rust)
    participant PE as ParameterExpression (Rust)

    User->>QC: assign_parameters({p1: 0.5})
    QC->>PT: Lookup p1 locations
    PT-->>QC: [(instr_idx, param_idx), ...]
    loop for each location
        QC->>PE: bind({p1: 0.5})
        PE->>PE: Symbolic substitution
        alt all parameters bound
            PE-->>QC: float value
        else partial binding
            PE-->>QC: simplified ParameterExpression
        end
    end
    QC->>PT: Update/Remove p1
```

**Key Functions:**
- `assign_parameters()`: The primary entry point for binding values to a circuit [qiskit/circuit/quantumcircuit.py:2967-2970]().
- `bind()`: Substitutes specific values into a `ParameterExpression` [test/python/circuit/test_parameter_expression.py:90-92]().
- `numeric()`: Forces evaluation of an expression to a concrete float/complex value, raising an error if unbound parameters remain [crates/circuit/src/parameter/parameter_expression.rs:56-57]().

**Sources:** [qiskit/circuit/quantumcircuit.py:2967-2970](), [test/python/circuit/test_parameter_expression.py:90-92](), [crates/circuit/src/parameter/parameter_expression.rs:43-57]()

## Symbolic Logic and Interoperability

Qiskit provides interoperability with the **SymPy** library for advanced symbolic manipulation. The `sympify()` function converts a Qiskit `ParameterExpression` into a SymPy object [qiskit/circuit/parameterexpression.py:58-74]().

**OpCode Mapping:**
Internal Rust operations are mapped to Python/SymPy methods via `_OP_CODE_MAP`:
- `ADD` -> `__add__`
- `MUL` -> `__mul__`
- `SIN` -> `sin`
- `RSUB` -> `__rsub__` (Reverse subtraction)

**Sources:** [qiskit/circuit/parameterexpression.py:27-54](), [qiskit/circuit/parameterexpression.py:58-74]()

## Summary of Key Files

| Class/Entity | File Path | Role |
| :--- | :--- | :--- |
| `Parameter` | [qiskit/circuit/parameter.py]() | User handle for a symbolic variable. |
| `ParameterExpression` | [qiskit/circuit/parameterexpression.py]() | Represents math on parameters. |
| `ParameterVector` | [qiskit/circuit/parametervector.py]() | Group of ordered parameters. |
| `ParameterTable` | [crates/circuit/src/parameter/]() | Rust implementation of parameter tracking. |
| `SymbolExpr` | [crates/circuit/src/parameter/symbol_expr.rs]() | Core Rust symbolic tree representation. |
| `ParameterView` | [qiskit/circuit/parametertable.py]() | Python view for `QuantumCircuit.parameters`. |

**Sources:** [qiskit/circuit/parameter.py:18-19](), [qiskit/circuit/parameterexpression.py:22-24](), [qiskit/circuit/parametervector.py:18-19](), [qiskit/circuit/parametertable.py:19-24]()

---

# Page: DAG Circuit Representation

# DAG Circuit Representation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/accelerate/src/twirling.rs](crates/accelerate/src/twirling.rs)
- [crates/circuit/src/circuit_data.rs](crates/circuit/src/circuit_data.rs)
- [crates/circuit/src/circuit_instruction.rs](crates/circuit/src/circuit_instruction.rs)
- [crates/circuit/src/converters.rs](crates/circuit/src/converters.rs)
- [crates/circuit/src/dag_circuit.rs](crates/circuit/src/dag_circuit.rs)
- [crates/circuit/src/dag_node.rs](crates/circuit/src/dag_node.rs)
- [crates/circuit/src/gate_matrix.rs](crates/circuit/src/gate_matrix.rs)
- [crates/circuit/src/imports.rs](crates/circuit/src/imports.rs)
- [crates/circuit/src/operations.rs](crates/circuit/src/operations.rs)
- [crates/circuit/src/packed_instruction.rs](crates/circuit/src/packed_instruction.rs)
- [crates/transpiler/src/passes/high_level_synthesis.rs](crates/transpiler/src/passes/high_level_synthesis.rs)
- [qiskit/circuit/_classical_resource_map.py](qiskit/circuit/_classical_resource_map.py)
- [qiskit/circuit/library/generalized_gates/linear_function.py](qiskit/circuit/library/generalized_gates/linear_function.py)
- [qiskit/converters/circuit_to_dag.py](qiskit/converters/circuit_to_dag.py)
- [qiskit/converters/circuit_to_dagdependency.py](qiskit/converters/circuit_to_dagdependency.py)
- [qiskit/converters/dag_to_circuit.py](qiskit/converters/dag_to_circuit.py)
- [qiskit/converters/dag_to_dagdependency.py](qiskit/converters/dag_to_dagdependency.py)
- [qiskit/converters/dagdependency_to_circuit.py](qiskit/converters/dagdependency_to_circuit.py)
- [qiskit/converters/dagdependency_to_dag.py](qiskit/converters/dagdependency_to_dag.py)
- [qiskit/dagcircuit/collect_blocks.py](qiskit/dagcircuit/collect_blocks.py)
- [qiskit/dagcircuit/dagcircuit.py](qiskit/dagcircuit/dagcircuit.py)
- [qiskit/dagcircuit/dagdependency.py](qiskit/dagcircuit/dagdependency.py)
- [qiskit/dagcircuit/dagnode.py](qiskit/dagcircuit/dagnode.py)
- [qiskit/exceptions.py](qiskit/exceptions.py)
- [qiskit/qpy/exceptions.py](qiskit/qpy/exceptions.py)
- [qiskit/synthesis/linear/linear_circuits_utils.py](qiskit/synthesis/linear/linear_circuits_utils.py)
- [qiskit/transpiler/passes/basis/translate_parameterized.py](qiskit/transpiler/passes/basis/translate_parameterized.py)
- [qiskit/transpiler/passes/optimization/collect_and_collapse.py](qiskit/transpiler/passes/optimization/collect_and_collapse.py)
- [qiskit/transpiler/passes/optimization/collect_cliffords.py](qiskit/transpiler/passes/optimization/collect_cliffords.py)
- [qiskit/transpiler/passes/optimization/collect_linear_functions.py](qiskit/transpiler/passes/optimization/collect_linear_functions.py)
- [qiskit/transpiler/passes/scheduling/padding/context_aware_dynamical_decoupling.py](qiskit/transpiler/passes/scheduling/padding/context_aware_dynamical_decoupling.py)
- [qiskit/transpiler/passes/synthesis/linear_functions_synthesis.py](qiskit/transpiler/passes/synthesis/linear_functions_synthesis.py)
- [qiskit/transpiler/passes/utils/remove_final_measurements.py](qiskit/transpiler/passes/utils/remove_final_measurements.py)
- [test/python/circuit/library/test_linear_function.py](test/python/circuit/library/test_linear_function.py)
- [test/python/circuit/library/test_pauli_product_rotation.py](test/python/circuit/library/test_pauli_product_rotation.py)
- [test/python/circuit/test_compose.py](test/python/circuit/test_compose.py)
- [test/python/circuit/test_rust_equivalence.py](test/python/circuit/test_rust_equivalence.py)
- [test/python/converters/test_circuit_to_dag.py](test/python/converters/test_circuit_to_dag.py)
- [test/python/converters/test_circuit_to_dagdependency.py](test/python/converters/test_circuit_to_dagdependency.py)
- [test/python/converters/test_dag_to_dagdependency.py](test/python/converters/test_dag_to_dagdependency.py)
- [test/python/dagcircuit/__init__.py](test/python/dagcircuit/__init__.py)
- [test/python/dagcircuit/test_collect_blocks.py](test/python/dagcircuit/test_collect_blocks.py)
- [test/python/dagcircuit/test_compose.py](test/python/dagcircuit/test_compose.py)
- [test/python/dagcircuit/test_dagcircuit.py](test/python/dagcircuit/test_dagcircuit.py)
- [test/python/dagcircuit/test_dagdependency.py](test/python/dagcircuit/test_dagdependency.py)
- [test/python/transpiler/test_clifford_passes.py](test/python/transpiler/test_clifford_passes.py)
- [test/python/transpiler/test_linear_functions_passes.py](test/python/transpiler/test_linear_functions_passes.py)

</details>



The DAG (Directed Acyclic Graph) circuit representation provides a graph-based view of quantum circuits where operations are nodes and qubits/clbits are directed edges. This representation enables structural analysis, topological transformations, and efficient circuit rewriting operations that are central to the transpiler system.

For information about the sequential circuit representation, see [QuantumCircuit and Instructions](#3.1). For details on how circuits are stored in memory, see [Rust Circuit Implementation](#3.4).

**Sources**: [qiskit/dagcircuit/dagcircuit.py:13-22](), [crates/circuit/src/dag_circuit.rs:177-247]()

## Core Data Structure

The `DAGCircuit` class maintains a directed acyclic graph using `rustworkx_core::petgraph::stable_graph::StableDiGraph` as the underlying graph data structure. The DAG provides an alternative representation to the sequential `QuantumCircuit` that enables topological analysis and transformation.

```mermaid
graph TB
    subgraph "DAGCircuit Structure"
        DAG["DAGCircuit<br/>(Rust: dag_circuit.rs)"]
        Graph["StableDiGraph&lt;NodeType, Wire&gt;<br/>from rustworkx_core"]
        Nodes["Node Storage"]
        Edges["Edge Storage"]
    end
    
    subgraph "Supporting Data"
        QRegs["qregs: RegisterData"]
        CRegs["cregs: RegisterData"]
        Qubits["qubits: ObjectRegistry&lt;Qubit&gt;"]
        Clbits["clbits: ObjectRegistry&lt;Clbit&gt;"]
        Vars["vars: ObjectRegistry&lt;Var&gt;"]
        QArgsInt["qargs_interner: Interner"]
        CArgsInt["cargs_interner: Interner"]
    end
    
    subgraph "I/O Maps"
        QubitIO["qubit_io_map: Vec&lt;[NodeIndex; 2]&gt;"]
        ClbitIO["clbit_io_map: Vec&lt;[NodeIndex; 2]&gt;"]
        VarIO["var_io_map: Vec&lt;[NodeIndex; 2]&gt;"]
    end
    
    subgraph "Metadata"
        OpNames["op_names: IndexMap&lt;String, usize&gt;"]
        IdInfo["identifier_info: IndexMap"]
        GlobalPhase["global_phase: Param"]
    end
    
    DAG --> Graph
    Graph --> Nodes
    Graph --> Edges
    DAG --> QRegs
    DAG --> CRegs
    DAG --> Qubits
    DAG --> Clbits
    DAG --> Vars
    DAG --> QArgsInt
    DAG --> CArgsInt
    DAG --> QubitIO
    DAG --> ClbitIO
    DAG --> VarIO
    DAG --> OpNames
    DAG --> IdInfo
    DAG --> GlobalPhase
```

**Key Fields**:
- `dag`: The underlying `StableDiGraph<NodeType, Wire>` graph structure [crates/circuit/src/dag_circuit.rs:182]()
- `qubits` / `clbits` / `vars`: Registries tracking all bits and variables [crates/circuit/src/dag_circuit.rs:202-204]()
- `qargs_interner` / `cargs_interner`: Intern qubit/clbit arrays to avoid duplication [crates/circuit/src/dag_circuit.rs:199-200]()
- `qubit_io_map` / `clbit_io_map` / `var_io_map`: Map each wire to its input/output node indices [crates/circuit/src/dag_circuit.rs:226-228]()
- `op_names`: Counter tracking how many of each operation type exist in the DAG [crates/circuit/src/dag_circuit.rs:234]()

**Sources**: [crates/circuit/src/dag_circuit.rs:182-247]()

## Node Types

The DAG contains three categories of nodes: input nodes (sources), output nodes (sinks), and operation nodes. Each wire (qubit, clbit, or variable) has exactly one input and one output node.

```mermaid
graph LR
    subgraph "NodeType Enum"
        NT["NodeType<br/>(Rust enum)"]
        QubitIn["QubitIn(Qubit)"]
        QubitOut["QubitOut(Qubit)"]
        ClbitIn["ClbitIn(Clbit)"]
        ClbitOut["ClbitOut(Clbit)"]
        VarIn["VarIn(Var)"]
        VarOut["VarOut(Var)"]
        Operation["Operation(PackedInstruction)"]
    end
    
    subgraph "Python Wrappers"
        DAGInNode["DAGInNode"]
        DAGOutNode["DAGOutNode"]
        DAGOpNode["DAGOpNode"]
    end
    
    NT --> QubitIn
    NT --> QubitOut
    NT --> ClbitIn
    NT --> ClbitOut
    NT --> VarIn
    NT --> VarOut
    NT --> Operation
    
    QubitIn -.wraps.-> DAGInNode
    ClbitIn -.wraps.-> DAGInNode
    VarIn -.wraps.-> DAGInNode
    QubitOut -.wraps.-> DAGOutNode
    ClbitOut -.wraps.-> DAGOutNode
    VarOut -.wraps.-> DAGOutNode
    Operation -.wraps.-> DAGOpNode
```

**Node Type Details**:

| NodeType Variant | Purpose | Contains |
|-----------------|---------|----------|
| `QubitIn(Qubit)` | Source node for a qubit wire | Qubit index |
| `QubitOut(Qubit)` | Sink node for a qubit wire | Qubit index |
| `ClbitIn(Clbit)` | Source node for a clbit wire | Clbit index |
| `ClbitOut(Clbit)` | Sink node for a clbit wire | Clbit index |
| `VarIn(Var)` | Source node for a variable | Variable index |
| `VarOut(Var)` | Sink node for a variable | Variable index |
| `Operation(PackedInstruction)` | Operation node | Full instruction with operation, qargs, cargs, params |

**Sources**: [crates/circuit/src/dag_circuit.rs:89-128](), [crates/circuit/src/dag_node.rs:36-274](), [qiskit/dagcircuit/dagnode.py:19-22]()

## Wire (Edge) Representation

Edges in the DAG represent wires carrying quantum or classical information between operations. Each edge is labeled with a `Wire` enum indicating which bit or variable it represents.

```mermaid
graph TB
    subgraph "Wire Enum"
        Wire["Wire<br/>(Rust enum)"]
        WQubit["Qubit(Qubit)<br/>Quantum wire"]
        WClbit["Clbit(Clbit)<br/>Classical wire"]
        WVar["Var(Var)<br/>Variable wire"]
    end
    
    Wire --> WQubit
    Wire --> WClbit
    Wire --> WVar
    
    subgraph "Wire Flow Example"
        QIn["QubitIn(0)"]
        Op1["Operation<br/>H gate"]
        Op2["Operation<br/>CX gate"]
        QOut["QubitOut(0)"]
        
        QIn -->|"Qubit(0)"| Op1
        Op1 -->|"Qubit(0)"| Op2
        Op2 -->|"Qubit(0)"| QOut
    end
```

**Wire Semantics**:
- A wire represents the propagation of a qubit, clbit, or variable through the circuit [crates/circuit/src/dag_circuit.rs:130-175]()
- Each wire has exactly one input node and one output node
- Operations that use a wire have edges both in (from predecessor) and out (to successor)
- The wire label remains constant along the entire path from input to output node
- Multiple wires can connect the same pair of operation nodes (e.g., a two-qubit gate)

**Sources**: [crates/circuit/src/dag_circuit.rs:130-175]()

## Graph Structure and Topology

The DAG maintains strict topological properties that enable efficient circuit analysis and transformation. Every wire forms a linear path from its input node through zero or more operations to its output node.

```mermaid
graph TB
    subgraph "Example DAG Structure"
        Q0In["QubitIn(q0)"]
        Q1In["QubitIn(q1)"]
        C0In["ClbitIn(c0)"]
        
        HGate["Operation<br/>H on q0"]
        CXGate["Operation<br/>CX on q0,q1"]
        Measure["Operation<br/>Measure q0→c0"]
        
        Q0Out["QubitOut(q0)"]
        Q1Out["QubitOut(q1)"]
        C0Out["ClbitOut(c0)"]
        
        Q0In -->|"Qubit(0)"| HGate
        Q1In -->|"Qubit(1)"| CXGate
        HGate -->|"Qubit(0)"| CXGate
        CXGate -->|"Qubit(0)"| Measure
        CXGate -->|"Qubit(1)"| Q1Out
        C0In -->|"Clbit(0)"| Measure
        Measure -->|"Qubit(0)"| Q0Out
        Measure -->|"Clbit(0)"| C0Out
    end
```

**Topological Properties**:
- The graph is acyclic (no loops)
- Input nodes have no predecessors
- Output nodes have no successors
- Operations are ordered by data dependencies
- Each wire maintains a single thread from input to output
- Operations are topologically ordered when traversed

**Key Invariants** (validated by [test/python/dagcircuit/test_dagcircuit.py:67-148]()):
1. Every node is either an input, output, or operation node [test/python/dagcircuit/test_dagcircuit.py:82-90]()
2. Every wire has exactly one input and one output node [test/python/dagcircuit/test_dagcircuit.py:108-116]()
3. Each wire is propagated by exactly one edge between consecutive operations [test/python/dagcircuit/test_dagcircuit.py:118-129]()
4. Operation nodes have equal numbers of input and output edges for each wire [test/python/dagcircuit/test_dagcircuit.py:133-136]()
5. The `op_names` counter matches the actual count of operations in the graph [test/python/dagcircuit/test_dagcircuit.py:138-139]()

**Sources**: [crates/circuit/src/dag_circuit.rs:1-87](), [test/python/dagcircuit/test_dagcircuit.py:67-148]()

## Conversion: QuantumCircuit ↔ DAGCircuit

The converters provide bidirectional transformation between the sequential `QuantumCircuit` representation and the graph-based `DAGCircuit` representation.

```mermaid
graph LR
    subgraph "Sequential Representation"
        QC["QuantumCircuit"]
        CircuitData["CircuitData<br/>(Vec of PackedInstruction)"]
    end
    
    subgraph "Graph Representation"
        DAG["DAGCircuit"]
        Graph["StableDiGraph<br/>(Nodes and Edges)"]
    end
    
    subgraph "Converters"
        C2D["circuit_to_dag()<br/>qiskit.converters"]
        D2C["dag_to_circuit()<br/>qiskit.converters"]
        C2DRust["circuit_to_dag_rs<br/>crates/circuit/src/converters.rs"]
        D2CRust["dag_to_circuit_rs<br/>crates/circuit/src/converters.rs"]
    end
    
    QC --> CircuitData
    DAG --> Graph
    
    QC -->|"convert"| C2D
    C2D --> C2DRust
    C2DRust --> DAG
    
    DAG -->|"convert"| D2C
    D2C --> D2CRust
    D2CRust --> QC
```

**Conversion Process: `circuit_to_dag()`**:

1. Create empty `DAGCircuit` with same qubits, clbits, and registers [qiskit/converters/circuit_to_dag.py:30-34]()
2. Add input nodes for all wires [qiskit/converters/circuit_to_dag.py:35-37]()
3. Iterate through `CircuitData` instructions sequentially [qiskit/converters/circuit_to_dag.py:40]()
4. For each instruction, call `apply_operation_back()` to:
   - Create an operation node
   - Connect incoming wire edges from predecessors
   - Update wire tracking to point to new operation [qiskit/converters/circuit_to_dag.py:41-46]()
5. Add output nodes for all wires [qiskit/converters/circuit_to_dag.py:47-49]()

**Conversion Process: `dag_to_circuit()`**:

1. Create empty `QuantumCircuit` with same structure [qiskit/converters/dag_to_circuit.py:30-34]()
2. Traverse DAG in topological order using `topological_op_nodes()` [qiskit/converters/dag_to_circuit.py:36]()
3. For each operation node, extract the `PackedInstruction` [qiskit/converters/dag_to_circuit.py:37-38]()
4. Append instruction to circuit's `CircuitData` [qiskit/converters/dag_to_circuit.py:39]()
5. Copy metadata and global phase [qiskit/converters/dag_to_circuit.py:41-42]()

**Sources**: [qiskit/converters/circuit_to_dag.py:19-81](), [qiskit/converters/dag_to_circuit.py:19-74](), [crates/circuit/src/converters.rs:50-172]()

## DAGCircuit Operations

The `DAGCircuit` provides numerous methods for manipulating and querying the graph structure. These operations are fundamental to transpiler passes.

### Adding Operations

```mermaid
graph TB
    subgraph "Adding Operations"
        AOB["apply_operation_back()<br/>Add to end of wire paths"]
        AOF["apply_operation_front()<br/>Add to start of wire paths"]
        
        GetPred["Get predecessors on each wire"]
        CreateNode["Create operation node"]
        ConnectEdges["Connect input/output edges"]
        UpdateTracking["Update wire tracking"]
    end
    
    AOB --> GetPred
    AOF --> GetPred
    GetPred --> CreateNode
    CreateNode --> ConnectEdges
    ConnectEdges --> UpdateTracking
```

**Key Methods**:

| Method | Purpose | Common Usage |
|--------|---------|--------------|
| `apply_operation_back(op, qargs, cargs)` | Add operation at end of wires | Building circuits, appending operations |
| `apply_operation_front(op, qargs, cargs)` | Add operation at start of wires | Prepending initialization operations |
| `compose(other_dag, qubits, clbits, ...)` | Merge another DAG | Combining circuit fragments |

**Sources**: [crates/circuit/src/dag_circuit.rs:1634-1838]()

### Traversal and Analysis

The DAG provides multiple traversal methods optimized for different analysis patterns.

```mermaid
graph TB
    subgraph "Traversal Methods"
        Topo["topological_nodes()<br/>All nodes in topological order"]
        TopoOp["topological_op_nodes()<br/>Only operation nodes"]
        Layers["layers()<br/>Parallel execution layers"]
        SerialLayers["serial_layers()<br/>Groups by commutation"]
        
        Front["front_layer()<br/>Operations with no predecessors"]
        Ancestors["ancestors(node)<br/>All nodes before target"]
        Descendants["descendants(node)<br/>All nodes after target"]
        
        BFS["bfs_successors(node)<br/>Breadth-first traversal"]
        NodeOps["nodes_on_wire(wire)<br/>Operations on specific wire"]
    end
    
    Topo -.used by.-> TopoOp
    Layers -.groups.-> TopoOp
```

**Traversal Characteristics**:

| Method | Order | Returns | Primary Use |
|--------|-------|---------|-------------|
| `topological_nodes()` | Topological | All nodes (input/output/op) | Full circuit traversal |
| `topological_op_nodes()` | Topological | Operation nodes only | Applying passes |
| `layers()` | Topological | Vec of parallel layers | Scheduling, depth analysis |
| `front_layer()` | Arbitrary | Operations with no dependencies | Greedy algorithms |
| `ancestors(node)` | Reverse topological | All predecessor nodes | Dependency analysis |
| `bfs_successors(node)` | Breadth-first | Tree of successors | Local analysis |

**Sources**: [crates/circuit/src/dag_circuit.rs:3589-3893]()

## Internal Representation Details

### Interning and Memory Efficiency

The DAG uses interning to avoid duplicating qubit and clbit arrays when multiple instructions use the same qargs/cargs patterns.

```mermaid
graph TB
    subgraph "Interner System"
        QArgsInt["qargs_interner: Interner&lt;[Qubit]&gt;"]
        CArgsInt["cargs_interner: Interner&lt;[Clbit]&gt;"]
        
        PackedInst["PackedInstruction"]
        Qargs["qargs: Interned&lt;[Qubit]&gt;<br/>(cheap to copy)"]
        Cargs["cargs: Interned&lt;[Clbit]&gt;<br/>(cheap to copy)"]
        
        SharedStorage["Shared storage in interner"]
    end
    
    QArgsInt --> SharedStorage
    CArgsInt --> SharedStorage
    PackedInst --> Qargs
    PackedInst --> Cargs
    Qargs -.references.-> QArgsInt
    Cargs -.references.-> CArgsInt
```

**Interning Benefits**:
- Multiple instructions using the same qubits share one allocation
- `Interned<[Qubit]>` is a small handle (pointer-sized)
- Copying instructions becomes cheaper
- Common patterns (e.g., `[q0, q1]`) are stored once

**Sources**: [crates/circuit/src/dag_circuit.rs:199-201](), [crates/circuit/src/interner.rs:29-33]()

### I/O Node Mapping

Each wire maintains direct pointers to its input and output nodes for O(1) access.

```mermaid
graph LR
    subgraph "I/O Node Maps"
        QubitIOMap["qubit_io_map: Vec&lt;[NodeIndex; 2]&gt;"]
        ClbitIOMap["clbit_io_map: Vec&lt;[NodeIndex; 2]&gt;"]
        VarIOMap["var_io_map: Vec&lt;[NodeIndex; 2]&gt;"]
        
        QubitIdx["Qubit index"]
        InNode["[0]: Input NodeIndex"]
        OutNode["[1]: Output NodeIndex"]
    end
    
    QubitIdx -->|"index into"| QubitIOMap
    QubitIOMap --> InNode
    QubitIOMap --> OutNode
```

**Access Pattern**:
```rust
// Accessing I/O nodes in Rust
let qubit = Qubit(0);
let [in_node, out_node] = dag.qubit_io_map[qubit.index()];
```

**Sources**: [crates/circuit/src/dag_circuit.rs:226-233]()

---

# Page: Rust Circuit Implementation

# Rust Circuit Implementation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/accelerate/src/twirling.rs](crates/accelerate/src/twirling.rs)
- [crates/cext-vtable/src/lib.rs](crates/cext-vtable/src/lib.rs)
- [crates/cext/Cargo.toml](crates/cext/Cargo.toml)
- [crates/cext/src/circuit.rs](crates/cext/src/circuit.rs)
- [crates/cext/src/circuit_library/quantum_volume.rs](crates/cext/src/circuit_library/quantum_volume.rs)
- [crates/cext/src/dag.rs](crates/cext/src/dag.rs)
- [crates/cext/src/exit_codes.rs](crates/cext/src/exit_codes.rs)
- [crates/cext/src/lib.rs](crates/cext/src/lib.rs)
- [crates/cext/src/transpiler/mod.rs](crates/cext/src/transpiler/mod.rs)
- [crates/cext/src/transpiler/neighbors.rs](crates/cext/src/transpiler/neighbors.rs)
- [crates/circuit/Cargo.toml](crates/circuit/Cargo.toml)
- [crates/circuit/src/circuit_data.rs](crates/circuit/src/circuit_data.rs)
- [crates/circuit/src/circuit_drawer.rs](crates/circuit/src/circuit_drawer.rs)
- [crates/circuit/src/circuit_instruction.rs](crates/circuit/src/circuit_instruction.rs)
- [crates/circuit/src/converters.rs](crates/circuit/src/converters.rs)
- [crates/circuit/src/dag_circuit.rs](crates/circuit/src/dag_circuit.rs)
- [crates/circuit/src/dag_node.rs](crates/circuit/src/dag_node.rs)
- [crates/circuit/src/gate_matrix.rs](crates/circuit/src/gate_matrix.rs)
- [crates/circuit/src/imports.rs](crates/circuit/src/imports.rs)
- [crates/circuit/src/lib.rs](crates/circuit/src/lib.rs)
- [crates/circuit/src/object_registry.rs](crates/circuit/src/object_registry.rs)
- [crates/circuit/src/operations.rs](crates/circuit/src/operations.rs)
- [crates/circuit/src/packed_instruction.rs](crates/circuit/src/packed_instruction.rs)
- [crates/circuit/src/register_data.rs](crates/circuit/src/register_data.rs)
- [crates/quantum_info/Cargo.toml](crates/quantum_info/Cargo.toml)
- [crates/quantum_info/src/lib.rs](crates/quantum_info/src/lib.rs)
- [crates/quantum_info/src/pauli_lindblad_map/mod.rs](crates/quantum_info/src/pauli_lindblad_map/mod.rs)
- [crates/quantum_info/src/pauli_lindblad_map/pauli_lindblad_map_class.rs](crates/quantum_info/src/pauli_lindblad_map/pauli_lindblad_map_class.rs)
- [crates/quantum_info/src/pauli_lindblad_map/phased_qubit_sparse_pauli.rs](crates/quantum_info/src/pauli_lindblad_map/phased_qubit_sparse_pauli.rs)
- [crates/quantum_info/src/pauli_lindblad_map/qubit_sparse_pauli.rs](crates/quantum_info/src/pauli_lindblad_map/qubit_sparse_pauli.rs)
- [crates/quantum_info/src/sparse_observable/mod.rs](crates/quantum_info/src/sparse_observable/mod.rs)
- [crates/quantum_info/src/sparse_pauli_op.rs](crates/quantum_info/src/sparse_pauli_op.rs)
- [crates/synthesis/src/matrix/mod.rs](crates/synthesis/src/matrix/mod.rs)
- [crates/synthesis/src/matrix/sim.rs](crates/synthesis/src/matrix/sim.rs)
- [crates/transpiler/src/gate_metrics.rs](crates/transpiler/src/gate_metrics.rs)
- [crates/transpiler/src/passes/high_level_synthesis.rs](crates/transpiler/src/passes/high_level_synthesis.rs)
- [docs/cdoc/index.h](docs/cdoc/index.h)
- [docs/cdoc/index.rst](docs/cdoc/index.rst)
- [qiskit/circuit/quantumcircuitdata.py](qiskit/circuit/quantumcircuitdata.py)
- [test/c/common.c](test/c/common.c)
- [test/c/test_circuit.c](test/c/test_circuit.c)
- [test/c/test_dag.c](test/c/test_dag.c)
- [test/python/circuit/library/test_pauli_product_rotation.py](test/python/circuit/library/test_pauli_product_rotation.py)
- [test/python/circuit/test_circuit_data.py](test/python/circuit/test_circuit_data.py)
- [test/python/circuit/test_rust_equivalence.py](test/python/circuit/test_rust_equivalence.py)
- [test/python/quantum_info/test_pauli_lindblad_map.py](test/python/quantum_info/test_pauli_lindblad_map.py)
- [test/python/quantum_info/test_phased_qubit_sparse_pauli.py](test/python/quantum_info/test_phased_qubit_sparse_pauli.py)
- [test/python/quantum_info/test_qubit_sparse_pauli.py](test/python/quantum_info/test_qubit_sparse_pauli.py)
- [test/python/quantum_info/test_sparse_observable.py](test/python/quantum_info/test_sparse_observable.py)

</details>



This page documents the Rust-level circuit data structures in Qiskit, including `CircuitData`, `PackedInstruction`, `PackedOperation`, and the C API. These provide the memory-efficient internal representation that backs Python's `QuantumCircuit` and enables high-performance circuit manipulation.

## Overview

The Rust circuit implementation provides the core data structures for representing quantum circuits at the native code level. The primary structure is `CircuitData`, which stores instructions using a compact packed format with various optimization techniques to minimize memory usage while maintaining fast access.

**Rust Circuit Data Structure Hierarchy:**

```mermaid
flowchart TB
    subgraph Python["Python Layer"]
        QC["QuantumCircuit"]
    end
    
    subgraph Rust["Rust Layer"]
        CD["CircuitData"]
        PI["Vec<PackedInstruction>"]
        PO["PackedOperation"]
        QI["qargs_interner: Interner<[Qubit]>"]
        CI["cargs_interner: Interner<[Clbit]>"]
        QB["qubits: ObjectRegistry<ShareableQubit>"]
        CB["clbits: ObjectRegistry<ShareableClbit>"]
    end
    
    subgraph C["C API Layer"]
        CAPI["qk_circuit_* functions"]
        QCIRC["QkCircuit (opaque pointer)"]
    end
    
    QC --> CD
    CD --> PI
    PI --> PO
    CD --> QI
    CD --> CI
    CD --> QB
    CD --> CB
    
    CAPI --> CD
    QCIRC -.represents.-> CD
```

Sources:
- [crates/circuit/src/circuit_data.rs:216-259]()
- [crates/cext/src/circuit.rs:1-75]()

Key benefits of this design:
- **Reduced memory**: 5-10x less memory than Python objects.
- **Cache efficiency**: Contiguous storage improves CPU cache utilization.
- **Zero-copy interning**: Duplicate qubit/clbit sequences stored once.
- **Inline gates**: Standard gates require no heap allocation.

## CircuitData Structure

`CircuitData` is the main Rust struct that stores circuit instructions and associated metadata. It is defined in `crates/circuit/src/circuit_data.rs` and exposed to Python as a sequence-like container through PyO3.

**CircuitData Field Organization:**

```mermaid
classDiagram
    class CircuitData {
        +data: Vec~PackedInstruction~
        +qargs_interner: Interner~[Qubit]~
        +cargs_interner: Interner~[Clbit]~
        +qubits: ObjectRegistry~Qubit, ShareableQubit~
        +clbits: ObjectRegistry~Clbit, ShareableClbit~
        +blocks: ControlFlowBlocks~CircuitData~
        +qregs: RegisterData~QuantumRegister~
        +cregs: RegisterData~ClassicalRegister~
        +qubit_indices: BitLocator~ShareableQubit~
        +clbit_indices: BitLocator~ShareableClbit~
        +vars: ObjectRegistry~Var, expr::Var~
        +stretches: ObjectRegistry~Stretch, expr::Stretch~
        +identifier_info: IndexMap~String, CircuitIdentifierInfo~
        +param_table: ParameterTable
        +global_phase: Param
    }
    
    class PackedInstruction {
        +op: PackedOperation
        +qubits: Interned~[Qubit]~
        +clbits: Interned~[Clbit]~
        +params: Option~Parameters~
        +label: Option~Box~String~~
    }
    
    CircuitData "1" *-- "*" PackedInstruction
```

Sources:
- [crates/circuit/src/circuit_data.rs:216-259]()

The key fields are:

| Field | Type | Purpose |
|-------|------|---------|
| `data` | `Vec<PackedInstruction>` | Main instruction storage. |
| `qargs_interner` | `Interner<[Qubit]>` | Deduplicates qubit argument lists. |
| `cargs_interner` | `Interner<[Clbit]>` | Deduplicates clbit argument lists. |
| `qubits` | `ObjectRegistry` | Maps `Qubit` indices to Python objects. |
| `clbits` | `ObjectRegistry` | Maps `Clbit` indices to Python objects. |
| `param_table` | `ParameterTable` | Tracks parameter usage locations. |

Sources:
- [crates/circuit/src/circuit_data.rs:117-156]()

### Python Interface

From Python, `CircuitData` behaves like a mutable sequence. It supports standard indexing and slice operations, and can be converted to/from Python `QuantumCircuit` data.

Sources:
- [crates/circuit/src/circuit_data.rs:289-344]()

## PackedInstruction

`PackedInstruction` is the storage format for a single circuit instruction. It contains the operation, qubit/clbit arguments, parameters, and an optional label.

**PackedInstruction Layout:**

```mermaid
classDiagram
    class PackedInstruction {
        +op: PackedOperation
        +qubits: Interned~[Qubit]~
        +clbits: Interned~[Clbit]~
        +params: Option~Parameters~
        +label: Option~Box~String~~
        +py_op: OnceLock~Py~PyAny~~
    }
    
    class Interned~T~ {
        <<reference>>
        +index: u32
        +len: u32
    }
    
    PackedInstruction --> Interned
```

Sources:
- [crates/circuit/src/circuit_instruction.rs:71-92]()
- [crates/circuit/src/packed_instruction.rs:1-32]()

### Field Details

**`op: PackedOperation`**
- Stores the operation in a bit-packed `u64`.
- No pointer dereference needed for standard gates.

**`qubits: Interned<[Qubit]>`**  
**`clbits: Interned<[Clbit]>`**
- Lightweight references into the interner.
- Multiple instructions can share the same qubit/clbit list.

**`params: Option<Parameters<CircuitData>>`**
- Stores parameters for the instruction.
- Uses `SmallVec` for inline storage of small parameter counts.

**`label: Option<Box<String>>`**
- Optional gate label.
- Boxed to keep struct size small.

**`py_op: OnceLock<Py<PyAny>>`** (with `cache_pygates` feature)
- Caches the Python operation object.
- Populated lazily on first access from Python.

Sources:
- [crates/circuit/src/circuit_instruction.rs:81-92]()
- [crates/circuit/src/operations.rs:54-75]()

## PackedOperation

`PackedOperation` is a bit-packed enumeration stored in a single `u64`. It encodes different operation types using the low 3 bits as a discriminant, with the remaining bits storing type-specific data.

**Bit Layout by Type:**

```
StandardGate (discriminant 0b000):
0b_xxxxxxxx_xxxxxxxx_xxxxxxxx_xxxxxxxx_xxxxxxxx_xxxxxxxx_xxxxxSSS_SSSSS000
                                                              |-------||-|
                                                                 |     discriminant
                                                    StandardGate enum value (u8)

StandardInstruction (discriminant 0b001):
0b_DDDDDDDD_DDDDDDDD_DDDDDDDD_DDDDDDDD_xxxxxxxx_xxxxxxxx_SSSSSSSS_xxxxx001
   |---------------------------------|                   |------|      |-|
              optional data                           type (u8)    discriminant
```

Sources:
- [crates/circuit/src/packed_instruction.rs:38-60]()
- [crates/circuit/src/packed_instruction.rs:177-193]()

### Operation Types

The discriminant determines which variant is stored:

| Discriminant | Type | Storage |
|--------------|------|---------|
| `0b000` | `StandardGate` | Inline enum (52 gate types) |
| `0b001` | `StandardInstruction` | Inline enum + optional 32-bit data |
| `0b010` | `PyInstruction` | Pointer to `Box<PyInstruction>` |
| `0b011` | `UnitaryGate` | Pointer to `Box<UnitaryGate>` |
| `0b100` | `PauliBased` | Pointer to `Box<PauliBased>` |
| `0b101` | `ControlFlow` | Pointer to `Box<ControlFlowInstruction>` |
| `0b110` | `Custom` | Pointer to `Box<dyn CustomOperation>` |

Sources:
- [crates/circuit/src/packed_instruction.rs:39-52]()

## Interner System

The interner system deduplicates qubit and clbit argument lists across instructions, storing each unique sequence only once.

**Interner Operation:**

```mermaid
flowchart LR
    subgraph "Instructions"
        I1["CX(q0, q1)"]
        I2["CX(q0, q1)"]
        I3["CX(q0, q1)"]
        I4["H(q0)"]
    end
    
    subgraph "Interner~[Qubit]~"
        S1["[q0, q1]"]
        S2["[q0]"]
    end
    
    subgraph "Interned References"
        R1["Interned { index: 0, len: 2 }"]
        R2["Interned { index: 0, len: 2 }"]
        R3["Interned { index: 0, len: 2 }"]
        R4["Interned { index: 2, len: 1 }"]
    end
    
    I1 --> R1
    I2 --> R2
    I3 --> R3
    I4 --> R4
    
    R1 -.-> S1
    R2 -.-> S1
    R3 -.-> S1
    R4 -.-> S2
```

Sources:
- [crates/circuit/src/interner.rs:31-50]()

### Interner<T> Implementation

The `Interner<T>` stores unique sequences and returns lightweight `Interned<T>` handles. It uses a `HashMap` to track existing sequences and a `Vec` for contiguous storage.

Sources:
- [crates/circuit/src/interner.rs:31-121]()

## C API

The Rust circuit implementation exposes a C API, allowing other languages to interact with `CircuitData` and `DAGCircuit` structures. This is primarily defined in `crates/cext`.

**C API Functions:**

| Function | Purpose |
|----------|---------|
| `qk_circuit_new` | Construct a new circuit with given qubits/clbits. |
| `qk_quantum_register_new` | Construct a new owning quantum register. |
| `qk_circuit_add_quantum_register` | Add a register to an existing circuit. |
| `qk_circuit_gate` | Apply a standard gate to specified qubits. |
| `qk_circuit_measure` | Add a measurement operation. |
| `qk_dag_new` | Construct a new empty `DAGCircuit`. |

Sources:
- [crates/cext/src/circuit.rs:56-78]()
- [crates/cext/src/circuit.rs:100-113]()
- [crates/cext/src/dag.rs:45-48]()
- [crates/cext-vtable/src/lib.rs:52-136]()

**Example C Usage:**

```c
#include <qiskit.h>

int main() {
    // Create a circuit with 2 qubits and 2 clbits
    QkCircuit *qc = qk_circuit_new(2, 2);
    
    // Apply Hadamard to qubit 0
    uint32_t q0[] = {0};
    qk_circuit_gate(qc, QkGate_H, q0, NULL);

    // Measure qubit 0 into clbit 0
    qk_circuit_measure(qc, 0, 0);
    
    qk_circuit_free(qc);
    return 0;
}
```

Sources:
- [test/c/test_circuit.c:27-56]()
- [crates/cext/src/circuit.rs:56-78]()

## DAGCircuit Integration

`DAGCircuit` is the graph-based representation of the circuit, used for transpilation and analysis. It is implemented in Rust using `rustworkx-core`'s `StableDiGraph`.

**DAG Node Types:**

- `DAGInNode`: Represents a wire start (qubit, clbit, or variable).
- `DAGOutNode`: Represents a wire end.
- `DAGOpNode`: Represents an operation (gate, measurement, etc.).

Sources:
- [crates/circuit/src/dag_circuit.rs:103-161]()
- [crates/circuit/src/dag_node.rs:24-40]()

### Conversion between Representations

Qiskit provides high-performance converters to move between `CircuitData` (linear) and `DAGCircuit` (graph).

| Function | Source | Destination |
|----------|--------|-------------|
| `circuit_to_dag` | `CircuitData` | `DAGCircuit` |
| `dag_to_circuit` | `DAGCircuit` | `CircuitData` |

Sources:
- [crates/circuit/src/converters.rs:20-40]()
- [crates/circuit/src/imports.rs:79-82]()

---

# Page: Circuit Library and Standard Gates

# Circuit Library and Standard Gates

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/synthesis/src/qft/qft_decompose_lnn.rs](crates/synthesis/src/qft/qft_decompose_lnn.rs)
- [qiskit/circuit/controlledgate.py](qiskit/circuit/controlledgate.py)
- [qiskit/circuit/gate.py](qiskit/circuit/gate.py)
- [qiskit/circuit/instruction.py](qiskit/circuit/instruction.py)
- [qiskit/circuit/instructionset.py](qiskit/circuit/instructionset.py)
- [qiskit/circuit/library/__init__.py](qiskit/circuit/library/__init__.py)
- [qiskit/circuit/library/arithmetic/functional_pauli_rotations.py](qiskit/circuit/library/arithmetic/functional_pauli_rotations.py)
- [qiskit/circuit/library/arithmetic/integer_comparator.py](qiskit/circuit/library/arithmetic/integer_comparator.py)
- [qiskit/circuit/library/arithmetic/linear_pauli_rotations.py](qiskit/circuit/library/arithmetic/linear_pauli_rotations.py)
- [qiskit/circuit/library/arithmetic/piecewise_chebyshev.py](qiskit/circuit/library/arithmetic/piecewise_chebyshev.py)
- [qiskit/circuit/library/arithmetic/piecewise_linear_pauli_rotations.py](qiskit/circuit/library/arithmetic/piecewise_linear_pauli_rotations.py)
- [qiskit/circuit/library/arithmetic/piecewise_polynomial_pauli_rotations.py](qiskit/circuit/library/arithmetic/piecewise_polynomial_pauli_rotations.py)
- [qiskit/circuit/library/arithmetic/polynomial_pauli_rotations.py](qiskit/circuit/library/arithmetic/polynomial_pauli_rotations.py)
- [qiskit/circuit/library/arithmetic/quadratic_form.py](qiskit/circuit/library/arithmetic/quadratic_form.py)
- [qiskit/circuit/library/arithmetic/weighted_adder.py](qiskit/circuit/library/arithmetic/weighted_adder.py)
- [qiskit/circuit/library/basis_change/__init__.py](qiskit/circuit/library/basis_change/__init__.py)
- [qiskit/circuit/library/basis_change/qft.py](qiskit/circuit/library/basis_change/qft.py)
- [qiskit/circuit/library/blueprintcircuit.py](qiskit/circuit/library/blueprintcircuit.py)
- [qiskit/circuit/library/data_preparation/_z_feature_map.py](qiskit/circuit/library/data_preparation/_z_feature_map.py)
- [qiskit/circuit/library/data_preparation/_zz_feature_map.py](qiskit/circuit/library/data_preparation/_zz_feature_map.py)
- [qiskit/circuit/library/data_preparation/pauli_feature_map.py](qiskit/circuit/library/data_preparation/pauli_feature_map.py)
- [qiskit/circuit/library/fourier_checking.py](qiskit/circuit/library/fourier_checking.py)
- [qiskit/circuit/library/generalized_gates/__init__.py](qiskit/circuit/library/generalized_gates/__init__.py)
- [qiskit/circuit/library/generalized_gates/diagonal.py](qiskit/circuit/library/generalized_gates/diagonal.py)
- [qiskit/circuit/library/generalized_gates/gms.py](qiskit/circuit/library/generalized_gates/gms.py)
- [qiskit/circuit/library/generalized_gates/isometry.py](qiskit/circuit/library/generalized_gates/isometry.py)
- [qiskit/circuit/library/generalized_gates/mcmt.py](qiskit/circuit/library/generalized_gates/mcmt.py)
- [qiskit/circuit/library/generalized_gates/rv.py](qiskit/circuit/library/generalized_gates/rv.py)
- [qiskit/circuit/library/graph_state.py](qiskit/circuit/library/graph_state.py)
- [qiskit/circuit/library/hidden_linear_function.py](qiskit/circuit/library/hidden_linear_function.py)
- [qiskit/circuit/library/n_local/efficient_su2.py](qiskit/circuit/library/n_local/efficient_su2.py)
- [qiskit/circuit/library/n_local/excitation_preserving.py](qiskit/circuit/library/n_local/excitation_preserving.py)
- [qiskit/circuit/library/n_local/n_local.py](qiskit/circuit/library/n_local/n_local.py)
- [qiskit/circuit/library/n_local/pauli_two_design.py](qiskit/circuit/library/n_local/pauli_two_design.py)
- [qiskit/circuit/library/n_local/real_amplitudes.py](qiskit/circuit/library/n_local/real_amplitudes.py)
- [qiskit/circuit/library/n_local/two_local.py](qiskit/circuit/library/n_local/two_local.py)
- [qiskit/circuit/library/overlap.py](qiskit/circuit/library/overlap.py)
- [qiskit/circuit/library/phase_estimation.py](qiskit/circuit/library/phase_estimation.py)
- [qiskit/circuit/library/quantum_volume.py](qiskit/circuit/library/quantum_volume.py)
- [qiskit/circuit/library/standard_gates/__init__.py](qiskit/circuit/library/standard_gates/__init__.py)
- [qiskit/circuit/library/standard_gates/dcx.py](qiskit/circuit/library/standard_gates/dcx.py)
- [qiskit/circuit/library/standard_gates/ecr.py](qiskit/circuit/library/standard_gates/ecr.py)
- [qiskit/circuit/library/standard_gates/equivalence_library.py](qiskit/circuit/library/standard_gates/equivalence_library.py)
- [qiskit/circuit/library/standard_gates/h.py](qiskit/circuit/library/standard_gates/h.py)
- [qiskit/circuit/library/standard_gates/i.py](qiskit/circuit/library/standard_gates/i.py)
- [qiskit/circuit/library/standard_gates/iswap.py](qiskit/circuit/library/standard_gates/iswap.py)
- [qiskit/circuit/library/standard_gates/p.py](qiskit/circuit/library/standard_gates/p.py)
- [qiskit/circuit/library/standard_gates/r.py](qiskit/circuit/library/standard_gates/r.py)
- [qiskit/circuit/library/standard_gates/rx.py](qiskit/circuit/library/standard_gates/rx.py)
- [qiskit/circuit/library/standard_gates/rxx.py](qiskit/circuit/library/standard_gates/rxx.py)
- [qiskit/circuit/library/standard_gates/ry.py](qiskit/circuit/library/standard_gates/ry.py)
- [qiskit/circuit/library/standard_gates/ryy.py](qiskit/circuit/library/standard_gates/ryy.py)
- [qiskit/circuit/library/standard_gates/rz.py](qiskit/circuit/library/standard_gates/rz.py)
- [qiskit/circuit/library/standard_gates/rzx.py](qiskit/circuit/library/standard_gates/rzx.py)
- [qiskit/circuit/library/standard_gates/rzz.py](qiskit/circuit/library/standard_gates/rzz.py)
- [qiskit/circuit/library/standard_gates/s.py](qiskit/circuit/library/standard_gates/s.py)
- [qiskit/circuit/library/standard_gates/swap.py](qiskit/circuit/library/standard_gates/swap.py)
- [qiskit/circuit/library/standard_gates/sx.py](qiskit/circuit/library/standard_gates/sx.py)
- [qiskit/circuit/library/standard_gates/t.py](qiskit/circuit/library/standard_gates/t.py)
- [qiskit/circuit/library/standard_gates/u.py](qiskit/circuit/library/standard_gates/u.py)
- [qiskit/circuit/library/standard_gates/u1.py](qiskit/circuit/library/standard_gates/u1.py)
- [qiskit/circuit/library/standard_gates/u2.py](qiskit/circuit/library/standard_gates/u2.py)
- [qiskit/circuit/library/standard_gates/u3.py](qiskit/circuit/library/standard_gates/u3.py)
- [qiskit/circuit/library/standard_gates/x.py](qiskit/circuit/library/standard_gates/x.py)
- [qiskit/circuit/library/standard_gates/xx_minus_yy.py](qiskit/circuit/library/standard_gates/xx_minus_yy.py)
- [qiskit/circuit/library/standard_gates/xx_plus_yy.py](qiskit/circuit/library/standard_gates/xx_plus_yy.py)
- [qiskit/circuit/library/standard_gates/y.py](qiskit/circuit/library/standard_gates/y.py)
- [qiskit/circuit/library/standard_gates/z.py](qiskit/circuit/library/standard_gates/z.py)
- [qiskit/qasm/libs/qelib1.inc](qiskit/qasm/libs/qelib1.inc)
- [qiskit/synthesis/multi_controlled/mcmt_vchain.py](qiskit/synthesis/multi_controlled/mcmt_vchain.py)
- [qiskit/synthesis/multi_controlled/mcmt_xgate.py](qiskit/synthesis/multi_controlled/mcmt_xgate.py)
- [qiskit/synthesis/qft/__init__.py](qiskit/synthesis/qft/__init__.py)
- [qiskit/synthesis/qft/qft_decompose_full.py](qiskit/synthesis/qft/qft_decompose_full.py)
- [qiskit/synthesis/qft/qft_decompose_lnn.py](qiskit/synthesis/qft/qft_decompose_lnn.py)
- [qiskit/transpiler/passes/basis/basis_translator.py](qiskit/transpiler/passes/basis/basis_translator.py)
- [qiskit/transpiler/passes/optimization/optimize_1q_gates.py](qiskit/transpiler/passes/optimization/optimize_1q_gates.py)
- [test/python/circuit/library/test_blueprintcircuit.py](test/python/circuit/library/test_blueprintcircuit.py)
- [test/python/circuit/library/test_fourier_checking.py](test/python/circuit/library/test_fourier_checking.py)
- [test/python/circuit/library/test_graph_state.py](test/python/circuit/library/test_graph_state.py)
- [test/python/circuit/library/test_hidden_linear_function.py](test/python/circuit/library/test_hidden_linear_function.py)
- [test/python/circuit/library/test_mcmt.py](test/python/circuit/library/test_mcmt.py)
- [test/python/circuit/library/test_nlocal.py](test/python/circuit/library/test_nlocal.py)
- [test/python/circuit/library/test_overlap.py](test/python/circuit/library/test_overlap.py)
- [test/python/circuit/library/test_pauli_feature_map.py](test/python/circuit/library/test_pauli_feature_map.py)
- [test/python/circuit/library/test_phase_estimation.py](test/python/circuit/library/test_phase_estimation.py)
- [test/python/circuit/library/test_qft.py](test/python/circuit/library/test_qft.py)
- [test/python/circuit/library/test_quantum_volume.py](test/python/circuit/library/test_quantum_volume.py)
- [test/python/circuit/library/test_random_pauli.py](test/python/circuit/library/test_random_pauli.py)
- [test/python/circuit/test_controlled_gate.py](test/python/circuit/test_controlled_gate.py)
- [test/python/circuit/test_extensions_standard.py](test/python/circuit/test_extensions_standard.py)
- [test/python/circuit/test_gate_definitions.py](test/python/circuit/test_gate_definitions.py)
- [test/python/circuit/test_gate_power.py](test/python/circuit/test_gate_power.py)
- [test/python/circuit/test_instructions.py](test/python/circuit/test_instructions.py)
- [test/python/circuit/test_registerless_circuit.py](test/python/circuit/test_registerless_circuit.py)
- [test/python/synthesis/test_qft_synthesis.py](test/python/synthesis/test_qft_synthesis.py)
- [test/python/transpiler/test_basis_translator.py](test/python/transpiler/test_basis_translator.py)
- [test/python/transpiler/test_optimize_1q_gates.py](test/python/transpiler/test_optimize_1q_gates.py)

</details>



This document describes the standard gate library and gate implementation system in Qiskit. It covers the organization of built-in quantum gates, the controlled gate system, multi-controlled gate variants, and the equivalence library used for gate decomposition during transpilation.

For information about how gates are represented in circuit data structures, see [QuantumCircuit and Instructions](#3.1). For gate synthesis and decomposition during transpilation, see [High-Level Synthesis](#4.5) and [Routing and Basis Translation](#4.4).

## Standard Gate Organization

Qiskit provides a comprehensive library of standard quantum gates organized in `qiskit.circuit.library`. The gates are categorized into several groups:

**Single-qubit gates**: `HGate`, `XGate`, `YGate`, `ZGate`, `SGate`, `TGate`, `SXGate`, `PhaseGate`, `RXGate`, `RYGate`, `RZGate`, `UGate`, `RGate`

**Two-qubit gates**: `CXGate`, `CYGate`, `CZGate`, `CHGate`, `SwapGate`, `iSwapGate`, `ECRGate`, `DCXGate`, controlled rotation gates (`CRXGate`, `CRYGate`, `CRZGate`), and parametric two-qubit gates (`RXXGate`, `RYYGate`, `RZZGate`, `RZXGate`, `XXPlusYYGate`, `XXMinusYYGate`)

**Three+ qubit gates**: `CCXGate` (Toffoli), `CSwapGate` (Fredkin), `C3XGate`, `C3SXGate`, `C4XGate`, `RCCXGate`, `RC3XGate`, `CCZGate`

**Generalized gates**: `MCXGate`, `MCPhaseGate`, `MCMTGate`, `MSGate`, `DiagonalGate`, `PermutationGate`, `UnitaryGate`, `PauliGate`, `LinearFunction`

**Global gates**: `GlobalPhaseGate` (acts on the entire state without qubit arguments)

The function `get_standard_gate_name_mapping()` returns a dictionary mapping gate names to singleton instances for quick access.
Sources: [qiskit/circuit/library/__init__.py:1-995](), [qiskit/circuit/library/standard_gates/__init__.py:1-142]()

```mermaid
graph TD
    Library["qiskit.circuit.library"]
    Library --> StandardGates["standard_gates/"]
    Library --> GeneralizedGates["generalized_gates/"]
    Library --> Arithmetic["arithmetic/"]
    Library --> BasisChange["basis_change/"]
    Library --> NLocal["n_local/"]
    
    StandardGates --> SingleQubit["Single-Qubit Gates<br/>HGate, XGate, YGate, ZGate<br/>SGate, TGate, SXGate<br/>RXGate, RYGate, RZGate<br/>UGate, PhaseGate"]
    StandardGates --> TwoQubit["Two-Qubit Gates<br/>CXGate, CYGate, CZGate<br/>SwapGate, iSwapGate<br/>ECRGate, DCXGate<br/>RXXGate, RYYGate, RZZGate"]
    StandardGates --> MultiQubit["Multi-Qubit Gates<br/>CCXGate, C3XGate, C4XGate<br/>CSwapGate, CCZGate<br/>RCCXGate, RC3XGate"]
    StandardGates --> EqLib["StandardEquivalenceLibrary"]
    
    GeneralizedGates --> Variadic["Variadic Gates<br/>MCXGate, MCPhaseGate<br/>MSGate, DiagonalGate<br/>PermutationGate"]
    GeneralizedGates --> MCMT["MCMTGate<br/>Multi-control multi-target"]
    GeneralizedGates --> Special["Special Gates<br/>UnitaryGate, PauliGate<br/>LinearFunction, Isometry"]
    
    StandardGates --> NameMapping["get_standard_gate_name_mapping()"]
```
Sources: [qiskit/circuit/library/__init__.py:14-995](), [qiskit/circuit/library/standard_gates/__init__.py:13-142](), [qiskit/circuit/library/generalized_gates/__init__.py:1-31]()

## Gate Implementation Hierarchy

Gates in Qiskit inherit from the `Gate` base class, which itself inherits from `Instruction`. The system uses several specialized classes for efficient gate representation:

| Class | Purpose | Example |
|-------|---------|---------|
| `Gate` | Base class for unitary gates | Custom gates, composite gates |
| `SingletonGate` | Memory-efficient immutable gates | `XGate()`, `HGate()`, `ZGate()` |
| `ControlledGate` | Gates with control qubits | Custom controlled gates |
| `SingletonControlledGate` | Memory-efficient controlled gates | `CXGate()`, `CCXGate()` |

**Key methods on Gate**:
- `to_matrix()`: Returns the unitary matrix representation [qiskit/circuit/gate.py:49-61]()
- `control(num_ctrl_qubits, ctrl_state, annotated)`: Creates controlled version [qiskit/circuit/gate.py:120-164]()
- `power(exponent, annotated)`: Raises gate to a power [qiskit/circuit/gate.py:63-94]()
- `inverse(annotated)`: Returns the inverse gate (overridden by subclasses) [qiskit/circuit/library/standard_gates/x.py:130-142]()

The `SingletonGate` pattern is used extensively for standard gates to avoid creating duplicate instances. Each singleton gate type maintains a global cache keyed by parameters (if any) and label.
Sources: [qiskit/circuit/gate.py:1-273](), [qiskit/circuit/library/standard_gates/x.py:28-83](), [qiskit/circuit/library/standard_gates/x.py:149-232]()

```mermaid
classDiagram
    class Instruction {
        +name: str
        +num_qubits: int
        +num_clbits: int
        +params: list
        +definition: QuantumCircuit
    }
    
    class Gate {
        +to_matrix() ndarray
        +control() Gate|AnnotatedOperation
        +power(exponent) Gate
        +inverse() Gate
        +broadcast_arguments()
    }
    
    class SingletonGate {
        +_singleton_lookup_key()
        -Global cache by parameters
    }
    
    class ControlledGate {
        +num_ctrl_qubits: int
        +ctrl_state: int
        +base_gate: Gate
    }
    
    class SingletonControlledGate {
        -Efficient controlled singletons
    }
    
    class XGate {
        +_standard_gate = StandardGate.X
        +control() MCXGate
        +inverse() XGate
    }
    
    class CXGate {
        +num_ctrl_qubits = 1
        +base_gate = XGate
        +control() MCXGate
    }
    
    class CCXGate {
        +num_ctrl_qubits = 2
        +base_gate = XGate
        +control() MCXGate
    }
    
    class MCXGate {
        +num_ctrl_qubits: int
        -Flexible multi-control
    }
    
    Instruction <|-- Gate
    Gate <|-- SingletonGate
    Gate <|-- ControlledGate
    SingletonGate <|-- XGate
    ControlledGate <|-- SingletonControlledGate
    SingletonControlledGate <|-- CXGate
    SingletonControlledGate <|-- CCXGate
    ControlledGate <|-- MCXGate
```
Sources: [qiskit/circuit/gate.py:26-273](), [qiskit/circuit/controlledgate.py:27-273](), [qiskit/circuit/library/standard_gates/x.py:28-1053]()

## Gate Matrix Representations

Each gate defines its unitary matrix representation, typically stored as a class-level constant and exposed via the `to_matrix()` method or `__array__` protocol. The `@with_gate_array` decorator efficiently attaches matrix representations to gate classes.

**Examples of gate matrices**:

```python
# X gate (Pauli-X)
_X_ARRAY = [[0, 1], [1, 0]]

# SX gate (Square root of X)
_SX_ARRAY = [[0.5 + 0.5j, 0.5 - 0.5j], [0.5 - 0.5j, 0.5 + 0.5j]]
```

For parameterized gates (e.g., `RXGate(theta)`), the matrix is computed dynamically based on parameter values. The Rust `StandardGate` enum in `qiskit._accelerate.circuit` provides optimized matrix generation for standard gates.
Sources: [qiskit/circuit/library/standard_gates/x.py:23-24](), [qiskit/circuit/library/standard_gates/x.py:74-75](), [qiskit/circuit/gate.py:49-61]()

## Controlled Gate System

The controlled gate system allows any gate to be converted into a controlled variant where the gate operation is conditional on control qubits being in a specified state (default: all `|1⟩`).

### Control Method

The `Gate.control()` method creates controlled versions with these parameters:
- `num_ctrl_qubits`: Number of control qubits to add
- `ctrl_state`: Control state as integer or bitstring (e.g., `"110"`)
- `label`: Optional label for the gate
- `annotated`: If `True`, returns `AnnotatedOperation`; if `False`, returns `ControlledGate`

For many standard gates, calling `.control()` returns optimized specialized classes:

| Base Gate | 1 Control | 2 Controls | 3+ Controls |
|-----------|-----------|------------|-------------|
| `XGate` | `CXGate` | `CCXGate` | `MCXGate(num_ctrl_qubits)` |
| `HGate` | `CHGate` | `ControlledGate` | `ControlledGate` |
| `PhaseGate(θ)` | `CPhaseGate(θ)` | `MCPhaseGate(θ, 2)` | `MCPhaseGate(θ, n)` |

### ControlledGate Class

The `ControlledGate` class encapsulates controlled gate behavior:
- **`num_ctrl_qubits`**: Property tracking the number of control qubits [qiskit/circuit/controlledgate.py:110-112]()
- **`ctrl_state`**: Decimal integer representing the control state (e.g., `7 = 0b111`) [qiskit/circuit/controlledgate.py:125-141]()
- **`base_gate`**: Reference to the uncontrolled gate [qiskit/circuit/controlledgate.py:97-101]()

When `ctrl_state` indicates open controls (conditioning on `|0⟩` for some controls), the `definition` property automatically wraps the closed-control definition with `X` gates to flip control states.
Sources: [qiskit/circuit/gate.py:120-164](), [qiskit/circuit/controlledgate.py:27-273](), [qiskit/circuit/library/standard_gates/x.py:98-128]()

```mermaid
graph TB
    BaseGate["Base Gate<br/>(e.g., XGate)"]
    
    BaseGate -->|".control(1)"| SingleControl["Single Control"]
    BaseGate -->|".control(2)"| DoubleControl["Double Control"]
    BaseGate -->|".control(n≥3)"| MultiControl["Multi Control"]
    
    SingleControl --> CX["CXGate<br/>specialized class<br/>num_ctrl_qubits=1"]
    DoubleControl --> CCX["CCXGate<br/>specialized class<br/>num_ctrl_qubits=2"]
    MultiControl --> MCX["MCXGate<br/>flexible class<br/>num_ctrl_qubits=n"]
    
    CX -->|"Parameters"| CXParams["• base_gate = XGate<br/>• ctrl_state (default: 1)<br/>• Singleton pattern<br/>• Optimized definition"]
    CCX -->|"Parameters"| CCXParams["• base_gate = XGate<br/>• ctrl_state (default: 3)<br/>• Singleton pattern<br/>• Optimized definition"]
    MCX -->|"Parameters"| MCXParams["• base_gate = XGate<br/>• ctrl_state (default: 2^n-1)<br/>• Synthesis during transpilation<br/>• Multiple decomposition modes"]
    
    OpenCtrl["Open Controls<br/>ctrl_state < 2^n-1"]
    OpenCtrl --> Wrapper["Automatic X gate wrapping<br/>in definition property"]
```
Sources: [qiskit/circuit/controlledgate.py:110-141](), [qiskit/circuit/library/standard_gates/x.py:98-128](), [test/python/circuit/test_controlled_gate.py:112-211]()

## Multi-Controlled X Gates

The `MCXGate` class implements multi-controlled X (Toffoli) gates with variable numbers of control qubits. Different decomposition strategies are available depending on available resources:

| Variant | Class | Ancillas Required | Usage |
|---------|-------|-------------------|-------|
| No ancilla | `MCXGate` | 0 | Default; depth O(n²) |
| V-chain | `MCXVChain` | `n-2` | Shallow depth with ancillas |
| Recursive | `MCXRecursive` | 1 (for n>4) | Memory-efficient |
| Gray code | `MCXGrayCode` | 0 | Alternative O(n²) decomposition |

The `MCXGate` constructor returns specialized classes for small control counts (1-4):
- 1 control → `CXGate()`
- 2 controls → `CCXGate()`
- 3 controls → `C3XGate()`
- 4 controls → `C4XGate()`

Sources: [qiskit/circuit/library/standard_gates/x.py:746-1053](), [test/python/circuit/test_controlled_gate.py:73-88]()

## Multi-Controlled Multi-Target Gates (MCMT)

The `MCMTGate` class implements gates that control multiple copies of a target gate on multiple target qubits.

**Initialization**: `MCMTGate(gate, num_ctrl_qubits, num_target_qubits)` [qiskit/circuit/library/generalized_gates/mcmt.py:180-230]()

The gate parameter can be:
- A `Gate` instance (e.g., `XGate()`, `ZGate()`)
- A gate name string (e.g., `"x"`, `"h"`)

The legacy `MCMT` class is a `QuantumCircuit` subclass that wraps `MCMTGate` and provides an easy interface for adding multi-controlled operations to circuits.
Sources: [qiskit/circuit/library/generalized_gates/mcmt.py:1-306](), [test/python/circuit/library/test_mcmt.py:1-334]()

## Equivalence Library

The `EquivalenceLibrary` stores rules for decomposing gates into equivalent circuits composed of other gates. This is used by the `BasisTranslator` pass during transpilation.

**Key operations**:
- `add_equivalence(gate, equivalent_circuit)`: Registers a decomposition rule.
- `StandardEquivalenceLibrary` (accessed via `std_eqlib`): A pre-populated library containing rules for standard gates, implemented in Rust via `get_standard_equivalence_library()`.

The `BasisTranslator` performs a Dijkstra search on the graph of equivalences to find optimal decomposition paths from source gates to target basis gates.
Sources: [qiskit/circuit/library/standard_gates/equivalence_library.py:1-18](), [qiskit/transpiler/passes/basis/basis_translator.py:24-130](), [test/python/transpiler/test_basis_translator.py:112-225]()

```mermaid
graph LR
    EqLib["EquivalenceLibrary"]
    StdLib["StandardEquivalenceLibrary<br/>get_standard_equivalence_library()"]
    
    EqLib --> Store["Store Rules:<br/>Gate → List[QuantumCircuit]"]
    
    StdLib --> RustImpl["Implemented in Rust<br/>qiskit._accelerate.equivalence"]
    
    BasisTranslator["BasisTranslator Pass"]
    BasisTranslator --> Search["Dijkstra Search<br/>Source gates → Target basis"]
    Search --> Path["Find decomposition path<br/>using equivalence rules"]
    Path --> Apply["Apply rules to DAG nodes<br/>Replace gates in-place"]
```
Sources: [qiskit/circuit/library/standard_gates/equivalence_library.py:1-18](), [qiskit/transpiler/passes/basis/basis_translator.py:24-130]()

## Variational and N-Local Circuits

The library includes `n_local` and `BlueprintCircuit` classes for constructing variational algorithms. `n_local` creates circuits with alternating rotation and entanglement layers.

| Component | Description |
|-----------|-------------|
| `rotation_blocks` | Single-qubit gates applied to each qubit (e.g., `ry`) |
| `entanglement_blocks` | Entangling gates (e.g., `cx`) |
| `entanglement` | Strategy for connections: `full`, `linear`, `circular`, `pairwise` |

Sources: [qiskit/circuit/library/n_local/n_local.py:54-143](), [qiskit/circuit/library/blueprintcircuit.py:26-88]()

---

# Page: Transpiler System

# Transpiler System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/accelerate/src/lib.rs](crates/accelerate/src/lib.rs)
- [crates/pyext/src/lib.rs](crates/pyext/src/lib.rs)
- [crates/transpiler/src/passes/mod.rs](crates/transpiler/src/passes/mod.rs)
- [qiskit/__init__.py](qiskit/__init__.py)
- [qiskit/compiler/transpiler.py](qiskit/compiler/transpiler.py)
- [qiskit/transpiler/__init__.py](qiskit/transpiler/__init__.py)
- [qiskit/transpiler/passes/__init__.py](qiskit/transpiler/passes/__init__.py)
- [qiskit/transpiler/passes/optimization/__init__.py](qiskit/transpiler/passes/optimization/__init__.py)
- [qiskit/transpiler/passmanager_config.py](qiskit/transpiler/passmanager_config.py)
- [qiskit/transpiler/preset_passmanagers/__init__.py](qiskit/transpiler/preset_passmanagers/__init__.py)
- [qiskit/transpiler/preset_passmanagers/builtin_plugins.py](qiskit/transpiler/preset_passmanagers/builtin_plugins.py)
- [qiskit/transpiler/preset_passmanagers/common.py](qiskit/transpiler/preset_passmanagers/common.py)
- [qiskit/transpiler/preset_passmanagers/generate_preset_pass_manager.py](qiskit/transpiler/preset_passmanagers/generate_preset_pass_manager.py)
- [qiskit/transpiler/preset_passmanagers/level0.py](qiskit/transpiler/preset_passmanagers/level0.py)
- [qiskit/transpiler/preset_passmanagers/level1.py](qiskit/transpiler/preset_passmanagers/level1.py)
- [qiskit/transpiler/preset_passmanagers/level2.py](qiskit/transpiler/preset_passmanagers/level2.py)
- [qiskit/transpiler/preset_passmanagers/level3.py](qiskit/transpiler/preset_passmanagers/level3.py)
- [qiskit/transpiler/preset_passmanagers/plugin.py](qiskit/transpiler/preset_passmanagers/plugin.py)
- [test/python/compiler/test_transpiler.py](test/python/compiler/test_transpiler.py)
- [test/python/transpiler/test_clifford_t_passmanager.py](test/python/transpiler/test_clifford_t_passmanager.py)
- [test/python/transpiler/test_passmanager_config.py](test/python/transpiler/test_passmanager_config.py)
- [test/python/transpiler/test_passmanager_run.py](test/python/transpiler/test_passmanager_run.py)
- [test/python/transpiler/test_preset_passmanagers.py](test/python/transpiler/test_preset_passmanagers.py)

</details>



The Transpiler System is the compilation pipeline that transforms quantum circuits to be compatible with target hardware. It converts abstract circuit representations into executable programs by performing layout selection, qubit routing, gate translation, optimization, and scheduling. The system operates through a staged pass manager architecture with configurable optimization levels and a plugin interface for extensibility.

For information about individual transpiler stages and passes, see [Transpiler Architecture and Pipeline](#4.1), [Layout Passes](#4.3), [Routing and Basis Translation](#4.4), and [High-Level Synthesis](#4.5). For details on pre-configured levels, see [Preset Pass Managers and Optimization Levels](#4.2). For the plugin interface, see [Plugin System](#4.6).

## System Architecture

The transpiler is accessed through the `transpile()` function, which constructs a `StagedPassManager` containing up to seven execution stages. Each stage runs a `PassManager` containing specific transformation passes.

### Transpiler Flow and Code Entities

The following diagram maps high-level transpilation concepts to the specific code entities that implement them.

```mermaid
graph TB
    subgraph "User Interface"
        transpile["transpile() [qiskit/compiler/transpiler.py]"]
    end
    
    subgraph "Pass Manager Generation"
        generate_preset["generate_preset_pass_manager()"]
        level0["level_0_pass_manager() [qiskit/transpiler/preset_passmanagers/level0.py]"]
        level1["level_1_pass_manager() [qiskit/transpiler/preset_passmanagers/level1.py]"]
        level2["level_2_pass_manager() [qiskit/transpiler/preset_passmanagers/level2.py]"]
        level3["level_3_pass_manager() [qiskit/transpiler/preset_passmanagers/level3.py]"]
    end
    
    subgraph "Configuration"
        PMConfig["PassManagerConfig [qiskit/transpiler/passmanager_config.py]"]
        Target["Target [qiskit/transpiler/target.py]"]
    end
    
    subgraph "Execution Pipeline"
        StagedPM["StagedPassManager [qiskit/transpiler/passmanager.py]"]
        PreInit["pre_init stage"]
        Init["init stage"]
        Layout["layout stage"]
        Routing["routing stage"]
        Translation["translation stage"]
        Optimization["optimization stage"]
        Scheduling["scheduling stage"]
    end
    
    transpile --> generate_preset
    generate_preset --> PMConfig
    Target --> PMConfig
    generate_preset --> level0
    generate_preset --> level1
    generate_preset --> level2
    generate_preset --> level3
    
    level0 --> StagedPM
    level1 --> StagedPM
    level2 --> StagedPM
    level3 --> StagedPM
    
    StagedPM --> PreInit
    PreInit --> Init
    Init --> Layout
    Layout --> Routing
    Routing --> Translation
    Translation --> Optimization
    Optimization --> Scheduling
```

**Sources:**
- [qiskit/compiler/transpiler.py:38-63]()
- [qiskit/transpiler/preset_passmanagers/level0.py:26-50]()
- [qiskit/transpiler/preset_passmanagers/level1.py:26-58]()
- [qiskit/transpiler/preset_passmanagers/level2.py:27-60]()
- [qiskit/transpiler/preset_passmanagers/level3.py:27-61]()

## Entry Point: transpile() Function

The `transpile()` function is the primary user-facing interface. It accepts circuits, target constraints, and transpilation options, then constructs and executes an appropriate pass manager.

```mermaid
graph LR
    subgraph "Input Space"
        circuits["circuits: QuantumCircuit | List[QuantumCircuit]"]
        backend["backend: BackendV2"]
        target["target: Target"]
        opt_level["optimization_level: int (0-3)"]
    end
    
    subgraph "Code Logic: transpile()"
        parse["_parse_coupling_map()"]
        generate["generate_preset_pass_manager()"]
        parallel["Parallel execution logic [qiskit/utils]"]
    end
    
    subgraph "Output Space"
        output["Transpiled QuantumCircuit(s)"]
    end
    
    circuits --> generate
    target --> generate
    opt_level --> generate
    
    generate --> parallel
    parallel --> output
```

**Key Parameters:**
- `circuits`: Input quantum circuit(s) to transpile [qiskit/compiler/transpiler.py:38]()
- `backend`: Target device for compilation. If loose constraints like `basis_gates` are set, they override backend properties [qiskit/compiler/transpiler.py:99-104]()
- `target`: Explicit `Target` object with hardware constraints (takes priority over `backend`) [qiskit/compiler/transpiler.py:56]()
- `optimization_level`: 0 (minimal), 1 (light), 2 (heavy), 3 (heavier) optimization [qiskit/compiler/transpiler.py:51]()
- `initial_layout`: User-specified initial qubit mapping [qiskit/compiler/transpiler.py:43]()
- `layout_method`, `routing_method`, `translation_method`, `scheduling_method`: Strings used to select stage plugins [qiskit/compiler/transpiler.py:44-47]()
- `hls_config`: Configuration for `HighLevelSynthesis` [qiskit/compiler/transpiler.py:57]()
- `seed_transpiler`: Random seed for stochastic passes like `SabreSwap` [qiskit/compiler/transpiler.py:50]()

**Sources:**
- [qiskit/compiler/transpiler.py:38-63]()
- [qiskit/compiler/transpiler.py:97-155]()

## The Seven-Stage Pipeline

The `StagedPassManager` executes up to seven sequential stages. Each stage is a `PassManager` obtained from plugin implementations or built-in generators. For details, see [Transpiler Architecture and Pipeline](#4.1).

### Stage Execution Flow

```mermaid
graph TD
    Input["Input: QuantumCircuit"]
    
    PreInit["pre_init: Control Flow Validation"]
    Init["init: High-Level Optimization & 3q+ Unrolling"]
    Layout["layout: Qubit Mapping"]
    Routing["routing: SWAP Insertion"]
    Translation["translation: Basis Gate Conversion"]
    Optimization["optimization: Circuit Optimization"]
    Scheduling["scheduling: Timing & Delays"]
    
    Output["Output: Transpiled QuantumCircuit"]
    
    Input --> PreInit
    PreInit --> Init
    Init --> Layout
    Layout --> Routing
    Routing --> Translation
    Translation --> Optimization
    Optimization --> Scheduling
    Scheduling --> Output
```

**Sources:**
- [qiskit/transpiler/preset_passmanagers/level1.py:101-108]()
- [qiskit/transpiler/preset_passmanagers/level3.py:102-110]()

### Stage Overviews

*   **pre_init**: Validates that control flow operations in the circuit are supported by the target using `ContainsInstruction`. [qiskit/transpiler/preset_passmanagers/common.py:161]()
*   **init**: Performs high-level optimization and reduces circuits to 1- and 2-qubit operations. Key passes include `UnitarySynthesis`, `HighLevelSynthesis`, and `Unroll3qOrMore`. [qiskit/transpiler/preset_passmanagers/builtin_plugins.py:139-165]()
*   **layout**: Maps virtual qubits to physical qubits. Common passes include `TrivialLayout`, `DenseLayout`, `SabreLayout`, and `VF2Layout`. For details, see [Layout Passes](#4.3).
*   **routing**: Inserts `SwapGate` instructions to satisfy connectivity. Primary pass is `SabreSwap`. For details, see [Routing and Basis Translation](#4.4).
*   **translation**: Converts all gates to the target basis gates using `BasisTranslator`. [qiskit/transpiler/preset_passmanagers/builtin_plugins.py:182-205]()
*   **optimization**: Performs hardware-aware optimizations like `CommutativeCancellation` and `Optimize1qGatesDecomposition`. [qiskit/transpiler/preset_passmanagers/builtin_plugins.py:663-913]()
*   **scheduling**: Inserts `Delay` instructions based on `ALAPScheduleAnalysis` or `ASAPScheduleAnalysis`. [qiskit/transpiler/preset_passmanagers/builtin_plugins.py:916-1023]()

## Optimization Levels

The transpiler supports four optimization levels (0-3). For details on trade-offs, see [Preset Pass Managers and Optimization Levels](#4.2).

| Level | Goal | Key Characteristics |
| :--- | :--- | :--- |
| **0** | Minimal | Maps circuit to hardware with no optimization. [qiskit/transpiler/preset_passmanagers/level0.py:26-30]() |
| **1** | Light | Basic gate collapsing and `SabreSwap` with 5 trials. [qiskit/transpiler/preset_passmanagers/level1.py:27-36]() |
| **2** | Heavy | Noise-adaptive layout selection and `CommutativeCancellation`. [qiskit/transpiler/preset_passmanagers/level2.py:28-39]() |
| **3** | Heavier | Unitary synthesis of two-qubit blocks and `SabreSwap` with 20 trials. [qiskit/transpiler/preset_passmanagers/level3.py:28-40]() |

**Sources:**
- [qiskit/transpiler/preset_passmanagers/level1.py:27-36]()
- [qiskit/transpiler/preset_passmanagers/level3.py:28-40]()
- [qiskit/transpiler/preset_passmanagers/builtin_plugins.py:88-165]()

## Plugin System

The transpiler uses a plugin architecture based on `setuptools` entry points, allowing external packages to provide custom stage implementations. For details, see [Plugin System](#4.6).

**Key Interfaces:**
- `PassManagerStagePlugin`: Base class for defining a custom stage. [qiskit/transpiler/preset_passmanagers/plugin.py:141]()
- `PassManagerStagePluginManager`: Manages discovery and loading of plugins. [qiskit/transpiler/preset_passmanagers/plugin.py:174]()
- `HighLevelSynthesisPlugin`: Interface for custom synthesis methods. [qiskit/transpiler/passes/synthesis/high_level_synthesis.py:19]()

**Sources:**
- [qiskit/transpiler/preset_passmanagers/plugin.py:141-200]()
- [qiskit/transpiler/preset_passmanagers/builtin_plugins.py:85-110]()

## Clifford+T Specialization

For fault-tolerant research, `transpile()` invokes a specialized pipeline when the target basis consists of Clifford+T gates. This flow uses `generate_preset_clifford_t_pass_manager` and includes passes like `OptimizeCliffordT` and `SubstitutePi4Rotations`. [qiskit/transpiler/__init__.py:81-88]()

**Key Passes:**
- `OptimizeCliffordT`: Minimizes T-gate count. [qiskit/transpiler/passes/__init__.py:91]()
- `SubstitutePi4Rotations`: Converts rotation gates to Clifford+T sequences. [qiskit/transpiler/passes/__init__.py:100]()

**Sources:**
- [qiskit/transpiler/__init__.py:81-108]()
- [qiskit/transpiler/preset_passmanagers/builtin_plugins.py:40-41]()

---

# Page: Transpiler Architecture and Pipeline

# Transpiler Architecture and Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [constraints.txt](constraints.txt)
- [qiskit/compiler/transpiler.py](qiskit/compiler/transpiler.py)
- [qiskit/passmanager/__init__.py](qiskit/passmanager/__init__.py)
- [qiskit/passmanager/base_tasks.py](qiskit/passmanager/base_tasks.py)
- [qiskit/passmanager/flow_controllers.py](qiskit/passmanager/flow_controllers.py)
- [qiskit/passmanager/multistage_passmanager.py](qiskit/passmanager/multistage_passmanager.py)
- [qiskit/passmanager/passmanager.py](qiskit/passmanager/passmanager.py)
- [qiskit/transpiler/__init__.py](qiskit/transpiler/__init__.py)
- [qiskit/transpiler/basepasses.py](qiskit/transpiler/basepasses.py)
- [qiskit/transpiler/passmanager.py](qiskit/transpiler/passmanager.py)
- [qiskit/transpiler/passmanager_config.py](qiskit/transpiler/passmanager_config.py)
- [qiskit/transpiler/preset_passmanagers/__init__.py](qiskit/transpiler/preset_passmanagers/__init__.py)
- [qiskit/transpiler/preset_passmanagers/builtin_plugins.py](qiskit/transpiler/preset_passmanagers/builtin_plugins.py)
- [qiskit/transpiler/preset_passmanagers/common.py](qiskit/transpiler/preset_passmanagers/common.py)
- [qiskit/transpiler/preset_passmanagers/generate_preset_pass_manager.py](qiskit/transpiler/preset_passmanagers/generate_preset_pass_manager.py)
- [qiskit/transpiler/preset_passmanagers/level0.py](qiskit/transpiler/preset_passmanagers/level0.py)
- [qiskit/transpiler/preset_passmanagers/level1.py](qiskit/transpiler/preset_passmanagers/level1.py)
- [qiskit/transpiler/preset_passmanagers/level2.py](qiskit/transpiler/preset_passmanagers/level2.py)
- [qiskit/transpiler/preset_passmanagers/level3.py](qiskit/transpiler/preset_passmanagers/level3.py)
- [qiskit/transpiler/preset_passmanagers/plugin.py](qiskit/transpiler/preset_passmanagers/plugin.py)
- [qiskit/visualization/pass_manager_visualization.py](qiskit/visualization/pass_manager_visualization.py)
- [test/python/compiler/test_compiler.py](test/python/compiler/test_compiler.py)
- [test/python/compiler/test_transpiler.py](test/python/compiler/test_transpiler.py)
- [test/python/passmanager/__init__.py](test/python/passmanager/__init__.py)
- [test/python/passmanager/test_generic_pass.py](test/python/passmanager/test_generic_pass.py)
- [test/python/passmanager/test_multi_stage_pm.py](test/python/passmanager/test_multi_stage_pm.py)
- [test/python/passmanager/test_passmanager.py](test/python/passmanager/test_passmanager.py)
- [test/python/transpiler/_dummy_passes.py](test/python/transpiler/_dummy_passes.py)
- [test/python/transpiler/test_clifford_t_passmanager.py](test/python/transpiler/test_clifford_t_passmanager.py)
- [test/python/transpiler/test_generic_pass.py](test/python/transpiler/test_generic_pass.py)
- [test/python/transpiler/test_mappers.py](test/python/transpiler/test_mappers.py)
- [test/python/transpiler/test_pass_call.py](test/python/transpiler/test_pass_call.py)
- [test/python/transpiler/test_pass_scheduler.py](test/python/transpiler/test_pass_scheduler.py)
- [test/python/transpiler/test_passmanager.py](test/python/transpiler/test_passmanager.py)
- [test/python/transpiler/test_passmanager_config.py](test/python/transpiler/test_passmanager_config.py)
- [test/python/transpiler/test_passmanager_run.py](test/python/transpiler/test_passmanager_run.py)
- [test/python/transpiler/test_preset_passmanagers.py](test/python/transpiler/test_preset_passmanagers.py)
- [test/python/transpiler/test_stage_plugin.py](test/python/transpiler/test_stage_plugin.py)
- [test/python/visualization/references/pass_manager_standard.dot](test/python/visualization/references/pass_manager_standard.dot)
- [test/python/visualization/references/pass_manager_style.dot](test/python/visualization/references/pass_manager_style.dot)
- [test/python/visualization/test_pass_manager_drawer.py](test/python/visualization/test_pass_manager_drawer.py)

</details>



This page details the architecture of the Qiskit transpiler system, explaining its components, stages, and how they work together to optimize quantum circuits. The transpiler transforms abstract quantum circuits into optimized circuits that can run on specific quantum hardware.

## Transpilation Process Overview

Transpilation is the process of transforming an abstract quantum circuit into a form that can be executed on a specific quantum device. This involves several transformations to respect hardware constraints (such as qubit connectivity) and optimize circuit performance.

```mermaid
flowchart TD
    subgraph "Input"
        QuantumCircuit["QuantumCircuit\n(User-Defined)"]
    end

    subgraph "Transpilation Process"
        Transpile["transpile() Function"]

        subgraph "Stages"
            PreInit["Pre-Init\n(Control flow checks)"]
            Init["Init\n- High-level optimization\n- Decompose multi-qubit gates"]
            Layout["Layout\n- Initial qubit mapping"]
            Routing["Routing\n- Insert gates for connectivity"]
            Translation["Translation\n- Convert to target basis"]
            Optimization["Optimization\n- Low-level optimization"]
            Scheduling["Scheduling\n- Timing and delays"]
        end

        Transpile --> PreInit
        PreInit --> Init
        Init --> Layout
        Layout --> Routing
        Routing --> Translation
        Translation --> Optimization
        Optimization --> Scheduling
    end

    subgraph "Configuration"
        OptLevel["Optimization Level (0-3)"]
        PMConfig["PassManagerConfig\n- Target hardware specifications\n- Method selections"]
        OptLevel --> Transpile
        PMConfig --> Transpile
    end

    subgraph "Output"
        TranspiledCircuit["Optimized Circuit\n(Hardware-compatible)"]
    end

    QuantumCircuit --> Transpile
    Scheduling --> TranspiledCircuit
```
Sources: [qiskit/compiler/transpiler.py:38-63](), [qiskit/transpiler/__init__.py:123-152]().

The transpilation process begins with the `transpile()` function [qiskit/compiler/transpiler.py:38-63](), which serves as the main entry point. This function takes a user-defined quantum circuit and various configuration parameters (including optimization level and target hardware specifications), generates an appropriate `PassManager`, and returns an optimized circuit that matches the target specifications.

## Pass Managers and Staged Execution

The Qiskit transpiler uses a `PassManager` [qiskit/transpiler/passmanager.py:37-55]() to organize and execute a sequence of transformation and analysis steps called "passes". The `StagedPassManager` [qiskit/transpiler/passmanager.py:299-300]() (derived from `BasePassManager`) divides the transpilation process into distinct stages.

```mermaid
classDiagram
    class PassManager {
        +run(circuits)
        +append(passes)
        -_passmanager_frontend(input_program) DAGCircuit
        -_passmanager_backend(passmanager_ir, in_program) QuantumCircuit
    }

    class StagedPassManager {
        +pre_init: PassManager
        +init: PassManager
        +layout: PassManager
        +routing: PassManager
        +translation: PassManager
        +optimization: PassManager
        +scheduling: PassManager
        +run(circuits)
    }

    class PassManagerConfig {
        +initial_layout
        +basis_gates
        +coupling_map
        +layout_method
        +routing_method
        +translation_method
        +optimization_method
        +scheduling_method
        +target
    }

    PassManager <|-- StagedPassManager
    StagedPassManager --> PassManagerConfig: uses
```
Sources: [qiskit/transpiler/passmanager_config.py:25-50](), [qiskit/transpiler/__init__.py:123-152](), [qiskit/transpiler/passmanager.py:37-55](), [qiskit/transpiler/passmanager.py:299-300]().

The transpilation process is divided into seven main stages, each responsible for a specific aspect of the transformation:

1.  **Pre-Init**: This stage is responsible for initial checks, particularly for control flow operations, to ensure that the chosen transpilation methods support them. It uses `generate_control_flow_options_check` [qiskit/transpiler/preset_passmanagers/common.py:122-160]() to create a pass manager that populates `contains_x` properties for control-flow operations and raises an error if invalid options are used.
2.  **Init**: Initial circuit transformations, including high-level optimizations and decomposing multi-qubit operations into one and two-qubit gates.
3.  **Layout**: Selecting the initial mapping of virtual qubits to physical qubits.
4.  **Routing**: Ensuring the circuit respects hardware connectivity constraints by inserting SWAP gates.
5.  **Translation**: Converting all gates to the target device's native gate set.
6.  **Optimization**: Low-level, hardware-aware optimizations.
7.  **Scheduling**: Adding timing information and handling delays.

Each stage can be customized with different methods or implementations, which can be selected via parameters in the `transpile()` function [qiskit/compiler/transpiler.py:44-59]().

## Optimization Levels

The transpiler supports four optimization levels (0-3), with higher levels applying more aggressive optimizations at the cost of longer compilation time. These levels are configured by functions like `level_0_pass_manager` [qiskit/transpiler/preset_passmanagers/level0.py:26-104](), `level_1_pass_manager` [qiskit/transpiler/preset_passmanagers/level1.py:26-108](), `level_2_pass_manager` [qiskit/transpiler/preset_passmanagers/level2.py:27-109](), and `level_3_pass_manager` [qiskit/transpiler/preset_passmanagers/level3.py:27-110]().

```mermaid
flowchart LR
    subgraph "Level 0"
        L0["Minimal Transformation"]
        L0_Init["Unroll 3q"]
        L0_Layout["Trivial layout"]
        L0_Route["Basic routing"]
        L0_Trans["BasisTranslator"]

        L0 --> L0_Init
        L0_Init --> L0_Layout
        L0_Layout --> L0_Route
        L0_Route --> L0_Trans
    end

    subgraph "Level 1"
        L1["Light Optimization"]
        L1_Init["InverseCancellation"]
        L1_Layout["VF2Layout"]
        L1_Route["SabreSwap"]
        L1_Opt["Optimize1qGatesDecomposition"]

        L1 --> L1_Init
        L1_Init --> L1_Layout
        L1_Layout --> L1_Route
        L1_Route --> L1_Opt
    end

    subgraph "Level 2"
        L2["Medium Optimization"]
        L2_Init["CommutativeCancellation"]
        L2_Layout["DenseLayout"]
        L2_Opt["TwoQubitPeepholeOptimization"]

        L2 --> L2_Init
        L2_Init --> L2_Layout
        L2_Layout --> L2_Opt
    end

    subgraph "Level 3"
        L3["Heavy Optimization"]
        L3_Init["ConsolidateBlocks"]
        L3_Layout["SabreLayout"]
        L3_Opt["UnitarySynthesis"]

        L3 --> L3_Init
        L3_Init --> L3_Layout
        L3_Layout --> L3_Opt
    end
```
Sources: [qiskit/transpiler/preset_passmanagers/level0.py:26-104](), [qiskit/transpiler/preset_passmanagers/level1.py:26-108](), [qiskit/transpiler/preset_passmanagers/level2.py:27-109](), [qiskit/transpiler/preset_passmanagers/level3.py:27-110]().

### Level 0: No Optimization
-   Aims for minimum transformation time [qiskit/transpiler/preset_passmanagers/level0.py:13-16]().
-   Maps qubits using a trivial layout [qiskit/transpiler/preset_passmanagers/level0.py:29-30]().
-   Translates gates to the target basis set using `BasisTranslator`.

### Level 1: Light Optimization
-   Uses a more advanced layout selection algorithm.
-   Includes basic gate cancellations, such as `InverseCancellation` [qiskit/transpiler/preset_passmanagers/builtin_plugins.py:133]().
-   Includes `ContractIdleWiresInControlFlow` [qiskit/transpiler/preset_passmanagers/builtin_plugins.py:134]().

### Level 2: Medium Optimization
-   Uses a noise-aware layout that considers gate fidelities [qiskit/transpiler/preset_passmanagers/level2.py:28-34]().
-   Performs gate cancellations using `CommutativeCancellation` [qiskit/transpiler/preset_passmanagers/level2.py:38-39]().

### Level 3: Heavy Optimization
-   Attempts a comprehensive search for optimal layouts [qiskit/transpiler/preset_passmanagers/level3.py:31-34]().
-   Performs resynthesis of two-qubit unitary blocks [qiskit/transpiler/preset_passmanagers/level3.py:38-39]().
-   Applies aggressive optimization like `ConsolidateBlocks` [qiskit/transpiler/preset_passmanagers/builtin_plugins.py:164]().

## Transpiler Passes

The transpiler uses a system of passes to perform individual transformations. There are two main types defined in `qiskit/transpiler/basepasses.py`:

1.  **AnalysisPass** [qiskit/transpiler/basepasses.py:100-101]() - Collects information about the circuit without modifying it.
2.  **TransformationPass** [qiskit/transpiler/basepasses.py:103-104]() - Modifies the circuit to optimize it or transform it for hardware.

```mermaid
classDiagram
    class BasePass {
        +run(dag)
        +name()
    }

    class AnalysisPass {
        +run(dag)
    }

    class TransformationPass {
        +run(dag)
    }

    BasePass <|-- AnalysisPass
    BasePass <|-- TransformationPass
```
Sources: [qiskit/transpiler/basepasses.py:100-104]().

### Key Built-in Passes
-   **Layout**: `TrivialLayout`, `DenseLayout`, `SabreLayout`, `VF2Layout` [qiskit/transpiler/preset_passmanagers/builtin_plugins.py:28-31]().
-   **Routing**: `BasicSwap`, `LookaheadSwap`, `SabreSwap` [qiskit/transpiler/preset_passmanagers/builtin_plugins.py:23-25]().
-   **Translation**: `BasisTranslator`, `UnitarySynthesis`, `HighLevelSynthesis` [qiskit/transpiler/preset_passmanagers/builtin_plugins.py:19,38,63]().
-   **Optimization**: `Optimize1qGatesDecomposition`, `CommutativeCancellation`, `InverseCancellation` [qiskit/transpiler/preset_passmanagers/builtin_plugins.py:53-56]().

## Pass Manager Generation

The transpiler uses a factory pattern to generate appropriate pass managers based on the optimization level and other parameters.

```mermaid
flowchart TD
    subgraph "Pass Manager Generation"
        TranspileFunction["transpile() Function"]
        GenPresetsFunction["generate_preset_pass_manager()"]

        OptLevel["Optimization Level (0-3)"]
        Config["PassManagerConfig"]

        OptLevel --> GenPresetsFunction
        Config --> GenPresetsFunction

        GenPresetsFunction --> Level0["level_0_pass_manager()"]
        GenPresetsFunction --> Level1["level_1_pass_manager()"]
        GenPresetsFunction --> Level2["level_2_pass_manager()"]
        GenPresetsFunction --> Level3["level_3_pass_manager()"]

        TranspileFunction --> GenPresetsFunction
    end

    subgraph "Stage Construction"
        PluginManager["PassManagerStagePluginManager"]

        Level0 --> PluginManager
        Level1 --> PluginManager
        Level2 --> PluginManager
        Level3 --> PluginManager

        PluginManager --> PreInitStage["pre_init Stage"]
        PluginManager --> InitStage["init Stage"]
        PluginManager --> LayoutStage["layout Stage"]
        PluginManager --> RoutingStage["routing Stage"]
        PluginManager --> TranslationStage["translation Stage"]
        PluginManager --> OptStage["optimization Stage"]
        PluginManager --> SchedStage["scheduling Stage"]
    end

    subgraph "Final PassManager"
        StagedPM["StagedPassManager"]

        PreInitStage --> StagedPM
        InitStage --> StagedPM
        LayoutStage --> StagedPM
        RoutingStage --> StagedPM
        TranslationStage --> StagedPM
        OptStage --> StagedPM
        SchedStage --> StagedPM
    end
```
Sources: [qiskit/transpiler/preset_passmanagers/generate_preset_pass_manager.py:40-266](), [qiskit/compiler/transpiler.py:38-63](), [qiskit/transpiler/preset_passmanagers/level3.py:51-110]().

## Plugin System

The transpiler includes a plugin system that allows external packages to provide custom implementations for the different stages.

-   **Interface**: `PassManagerStagePlugin` [qiskit/transpiler/preset_passmanagers/plugin.py:69-83]().
-   **Manager**: `PassManagerStagePluginManager` [qiskit/transpiler/preset_passmanagers/plugin.py:149-165]().
-   **Entry Points**: Plugins are discovered via setuptools entry points like `qiskit.transpiler.routing` [qiskit/transpiler/preset_passmanagers/plugin.py:160]().

Sources: [qiskit/transpiler/preset_passmanagers/plugin.py:69-165]().

## Intermediate Representation: DAGCircuit

Throughout the pipeline, circuits are converted to a `DAGCircuit` [qiskit/transpiler/passmanager.py:61-66]() for manipulation. The `PassManager` handles the conversion:
-   `_passmanager_frontend` converts `QuantumCircuit` to `DAGCircuit` [qiskit/transpiler/passmanager.py:57-66]().
-   `_passmanager_backend` converts `DAGCircuit` back to `QuantumCircuit` [qiskit/transpiler/passmanager.py:68-74]().

Sources: [qiskit/transpiler/passmanager.py:57-74]().

---

# Page: Preset Pass Managers and Optimization Levels

# Preset Pass Managers and Optimization Levels

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [qiskit/compiler/transpiler.py](qiskit/compiler/transpiler.py)
- [qiskit/providers/fake_provider/generic_backend_v2.py](qiskit/providers/fake_provider/generic_backend_v2.py)
- [qiskit/transpiler/__init__.py](qiskit/transpiler/__init__.py)
- [qiskit/transpiler/instruction_durations.py](qiskit/transpiler/instruction_durations.py)
- [qiskit/transpiler/passes/layout/apply_layout.py](qiskit/transpiler/passes/layout/apply_layout.py)
- [qiskit/transpiler/passes/layout/dense_layout.py](qiskit/transpiler/passes/layout/dense_layout.py)
- [qiskit/transpiler/passes/layout/disjoint_utils.py](qiskit/transpiler/passes/layout/disjoint_utils.py)
- [qiskit/transpiler/passmanager_config.py](qiskit/transpiler/passmanager_config.py)
- [qiskit/transpiler/preset_passmanagers/__init__.py](qiskit/transpiler/preset_passmanagers/__init__.py)
- [qiskit/transpiler/preset_passmanagers/builtin_plugins.py](qiskit/transpiler/preset_passmanagers/builtin_plugins.py)
- [qiskit/transpiler/preset_passmanagers/common.py](qiskit/transpiler/preset_passmanagers/common.py)
- [qiskit/transpiler/preset_passmanagers/generate_preset_pass_manager.py](qiskit/transpiler/preset_passmanagers/generate_preset_pass_manager.py)
- [qiskit/transpiler/preset_passmanagers/level0.py](qiskit/transpiler/preset_passmanagers/level0.py)
- [qiskit/transpiler/preset_passmanagers/level1.py](qiskit/transpiler/preset_passmanagers/level1.py)
- [qiskit/transpiler/preset_passmanagers/level2.py](qiskit/transpiler/preset_passmanagers/level2.py)
- [qiskit/transpiler/preset_passmanagers/level3.py](qiskit/transpiler/preset_passmanagers/level3.py)
- [qiskit/transpiler/preset_passmanagers/plugin.py](qiskit/transpiler/preset_passmanagers/plugin.py)
- [qiskit/transpiler/target.py](qiskit/transpiler/target.py)
- [test/python/circuit/test_scheduled_circuit.py](test/python/circuit/test_scheduled_circuit.py)
- [test/python/compiler/test_transpiler.py](test/python/compiler/test_transpiler.py)
- [test/python/providers/fake_provider/test_generic_backend_v2.py](test/python/providers/fake_provider/test_generic_backend_v2.py)
- [test/python/transpiler/test_1q.py](test/python/transpiler/test_1q.py)
- [test/python/transpiler/test_apply_layout.py](test/python/transpiler/test_apply_layout.py)
- [test/python/transpiler/test_clifford_t_passmanager.py](test/python/transpiler/test_clifford_t_passmanager.py)
- [test/python/transpiler/test_dense_layout.py](test/python/transpiler/test_dense_layout.py)
- [test/python/transpiler/test_instruction_durations.py](test/python/transpiler/test_instruction_durations.py)
- [test/python/transpiler/test_passmanager_config.py](test/python/transpiler/test_passmanager_config.py)
- [test/python/transpiler/test_passmanager_run.py](test/python/transpiler/test_passmanager_run.py)
- [test/python/transpiler/test_preset_passmanagers.py](test/python/transpiler/test_preset_passmanagers.py)
- [test/python/transpiler/test_target.py](test/python/transpiler/test_target.py)
- [test/python/transpiler/test_trivial_layout.py](test/python/transpiler/test_trivial_layout.py)
- [test/python/visualization/references/20_plot_circuit_layout.png](test/python/visualization/references/20_plot_circuit_layout.png)
- [test/python/visualization/references/20bit_quantum_computer.png](test/python/visualization/references/20bit_quantum_computer.png)
- [test/python/visualization/references/5_plot_circuit_layout.png](test/python/visualization/references/5_plot_circuit_layout.png)
- [test/python/visualization/references/5bit_quantum_computer.png](test/python/visualization/references/5bit_quantum_computer.png)
- [test/python/visualization/test_gate_map.py](test/python/visualization/test_gate_map.py)
- [test/randomized/test_synthesis.py](test/randomized/test_synthesis.py)
- [test/randomized/test_transpiler_equivalence.py](test/randomized/test_transpiler_equivalence.py)

</details>



## Purpose and Scope

This document describes the preset pass manager system in Qiskit's transpiler, which provides pre-configured compilation strategies at four optimization levels (0-3). Preset pass managers are `StagedPassManager` instances that orchestrate circuit transformation through seven sequential stages, with each optimization level making different trade-offs between compilation time and output circuit quality.

For information about the overall transpiler architecture and stage pipeline, see [Transpiler Architecture and Pipeline](#4.1). For details on individual passes like layout and routing algorithms, see [Layout Passes](#4.3) and [Routing and Basis Translation](#4.4). For the plugin system that enables customization, see [Plugin System](#4.6).

## Architecture Overview

The preset pass manager system is the default compilation strategy used by the `transpile()` function. It generates a `StagedPassManager` configured for a specific optimization level and target constraints.

### System Flow Diagram
The following diagram illustrates how the `transpile()` function interacts with the preset pass manager generators to produce a compiled circuit.

```mermaid
graph TB
    User["User Code"] --> Transpile["transpile()"]
    Transpile --> GenPreset["generate_preset_pass_manager()"]
    
    GenPreset --> Config["PassManagerConfig"]
    GenPreset --> Level0["level_0_pass_manager()"]
    GenPreset --> Level1["level_1_pass_manager()"]
    GenPreset --> Level2["level_2_pass_manager()"]
    GenPreset --> Level3["level_3_pass_manager()"]
    
    Level0 --> SPM0["StagedPassManager"]
    Level1 --> SPM1["StagedPassManager"]
    Level2 --> SPM2["StagedPassManager"]
    Level3 --> SPM3["StagedPassManager"]
    
    SPM0 --> Stages["7 Stage Pipeline:<br/>pre_init → init → layout<br/>→ routing → translation<br/>→ optimization → scheduling"]
    SPM1 --> Stages
    SPM2 --> Stages
    SPM3 --> Stages
    
    Stages --> PM["PassManager instances"]
    PM --> Passes["Individual Passes"]
    
    Passes --> Output["Transpiled Circuit"]
```
**Sources:** [qiskit/compiler/transpiler.py:38-63](), [qiskit/transpiler/preset_passmanagers/generate_preset_pass_manager.py:40-281]()

### Key Components and Code Entities

| Component | File | Purpose |
|-----------|------|---------|
| `transpile()` | [qiskit/compiler/transpiler.py:38-63]() | Main entry point accepting `optimization_level` parameter. |
| `generate_preset_pass_manager()` | [qiskit/transpiler/preset_passmanagers/generate_preset_pass_manager.py:40-281]() | Factory function that creates configured `StagedPassManager`. |
| `level_0_pass_manager()` | [qiskit/transpiler/preset_passmanagers/level0.py:26-104]() | Level 0 configuration: minimal optimization. |
| `level_1_pass_manager()` | [qiskit/transpiler/preset_passmanagers/level1.py:26-108]() | Level 1 configuration: light optimization. |
| `level_2_pass_manager()` | [qiskit/transpiler/preset_passmanagers/level2.py:27-109]() | Level 2 configuration: medium optimization. |
| `level_3_pass_manager()` | [qiskit/transpiler/preset_passmanagers/level3.py:27-110]() | Level 3 configuration: heavy optimization. |
| `PassManagerConfig` | [qiskit/transpiler/passmanager_config.py:16-154]() | Configuration object holding target constraints. |

**Sources:** [qiskit/transpiler/preset_passmanagers/__init__.py:1-93]()

## Optimization Level Comparison

The four optimization levels provide progressively more aggressive optimization strategies. Higher levels produce more optimized circuits at the cost of longer compilation times.

### Logic to Code Mapping: Optimization Levels
This diagram maps the natural language concept of "Optimization Levels" to the specific preset pass manager functions and their primary algorithmic strategies.

```mermaid
graph LR
    subgraph Levels["Optimization Levels"]
    L0["Level 0"]
    L1["Level 1"]
    L2["Level 2"]
    L3["Level 3"]
    end

    subgraph Functions["Code Entities"]
    F0["level_0_pass_manager()"]
    F1["level_1_pass_manager()"]
    F2["level_2_pass_manager()"]
    F3["level_3_pass_manager()"]
    end

    subgraph Strategies["Primary Passes"]
    S0["TrivialLayout<br/>BasicSwap"]
    S1["VF2Layout<br/>SabreLayout"]
    S2["DenseLayout<br/>CommutativeCancellation"]
    S3["SabreLayout (noise-aware)<br/>UnitarySynthesis"]
    end

    L0 --- F0 --- S0
    L1 --- F1 --- S1
    L2 --- F2 --- S2
    L3 --- F3 --- S3
```
**Sources:** [qiskit/transpiler/preset_passmanagers/level0.py:26-50](), [qiskit/transpiler/preset_passmanagers/level1.py:26-50](), [qiskit/transpiler/preset_passmanagers/level2.py:27-50](), [qiskit/transpiler/preset_passmanagers/level3.py:27-50]()

### Optimization Level Trade-offs

| Level | Time | Circuit Quality | Layout Strategy | Routing Trials | Key Optimizations |
|-------|------|-----------------|-----------------|----------------|-------------------|
| **0** | Fastest | Basic | `TrivialLayout` | 5 | None - only basis translation |
| **1** | Fast | Good | Trivial → `VF2Layout` → `SabreLayout` | 5 | `InverseCancellation` |
| **2** | Medium | Better | `DenseLayout` → `SabreLayout` | 20 | `CommutativeCancellation`, `ConsolidateBlocks` |
| **3** | Slowest | Best | `SabreLayout` (noise-adaptive) | 20 | All level 2 + `UnitarySynthesis` + final cleanup |

**Sources:** [qiskit/transpiler/preset_passmanagers/builtin_plugins.py:85-165](), [qiskit/transpiler/preset_passmanagers/builtin_plugins.py:363-443]()

## Level 0: Minimal Optimization

Level 0 performs only the transformations necessary to make a circuit executable on a backend, with no optimization.

### Level 0 Pipeline
```mermaid
flowchart TD
    Input["Input Circuit"] --> PreInit["pre_init:<br/>ContainsInstruction<br/>Control Flow Checks"]
    PreInit --> Init0["init:<br/>None or Unroll3qOrMore"]
    Init0 --> Layout0["layout:<br/>TrivialLayout<br/>FullAncillaAllocation<br/>EnlargeWithAncilla<br/>ApplyLayout"]
    Layout0 --> Routing0["routing:<br/>BasicSwap or SabreSwap<br/>trials=5, heuristic=basic"]
    Routing0 --> Translation0["translation:<br/>BasisTranslator"]
    Translation0 --> Opt0["optimization:<br/>None"]
    Opt0 --> Sched0["scheduling:<br/>Optional"]
    Sched0 --> Output["Transpiled Circuit"]
```
**Sources:** [qiskit/transpiler/preset_passmanagers/level0.py:63-104](), [qiskit/transpiler/preset_passmanagers/builtin_plugins.py:91-110]()

## Level 1: Light Optimization

Level 1 adds layout selection and simple optimizations while maintaining fast compilation times. It uses a cascading layout approach where `TrivialLayout` is tried first, followed by `VF2Layout` for perfect subgraphs, and finally `SabreLayout`.

**Key Passes:**
- `InverseCancellation`: Cancels adjacent inverse gate pairs. [qiskit/transpiler/preset_passmanagers/builtin_plugins.py:133]()
- `ContractIdleWiresInControlFlow`: Removes unused qubits in control flow blocks. [qiskit/transpiler/preset_passmanagers/builtin_plugins.py:134]()
- `Optimize1qGatesDecomposition`: Optimizes single-qubit gate chains. [qiskit/transpiler/preset_passmanagers/builtin_plugins.py:553]()

**Sources:** [qiskit/transpiler/preset_passmanagers/level1.py:26-108](), [qiskit/transpiler/preset_passmanagers/builtin_plugins.py:111-137]()

## Level 2: Medium Optimization

Level 2 adds noise-adaptive layout selection and commutative gate optimizations. It introduces a fixed-point loop in the optimization stage.

### Level 2 Init Stage Preprocessing
```mermaid
graph TD
    Circuit --> US["UnitarySynthesis<br/>min_qubits=3"]
    US --> HLS["HighLevelSynthesis<br/>min_qubits=3"]
    HLS --> EP["ElidePermutations"]
    EP --> RDGBM["RemoveDiagonalGatesBeforeMeasure"]
    RDGBM --> RIE["RemoveIdentityEquivalent"]
    RIE --> IC["InverseCancellation"]
    IC --> CC["CommutativeCancellation"]
    CC --> CB["ConsolidateBlocks"]
    CB --> S2Q["Split2QUnitaries"]
```
**Sources:** [qiskit/transpiler/preset_passmanagers/builtin_plugins.py:138-165]()

## Level 3: Heavy Optimization

Level 3 applies the most aggressive optimization strategies, including noise-adaptive layout and repeated unitary synthesis.

### Level 3 Optimization Strategy
Level 3 runs the most comprehensive optimization loop until a `FixedPoint` is reached.

```mermaid
graph TD
    subgraph Loop["Optimization Loop (FixedPoint)"]
    C2Q["Collect2qBlocks"] --> CB["ConsolidateBlocks"]
    CB --> US["UnitarySynthesis"]
    US --> O1Q["Optimize1qGatesDecomposition"]
    O1Q --> CC["CommutativeCancellation"]
    CC --> IC["InverseCancellation"]
    end
    
    Loop --> Final["Final Cleanup"]
    Final --> RRZ["RemoveResetInZeroState"]
    RRZ --> OSBM["OptimizeSwapBeforeMeasure"]
    OSBM --> RDGBM["RemoveDiagonalGatesBeforeMeasure"]
```
**Sources:** [qiskit/transpiler/preset_passmanagers/builtin_plugins.py:649-752]()

## Plugin Integration

All stages at all levels use the plugin system for extensibility. The `PassManagerStagePluginManager` is responsible for retrieving the appropriate stage implementation based on the configuration.

### Plugin to Stage Mapping
This diagram maps the internal plugin names to the Python classes that implement the preset logic.

```mermaid
graph TD
    subgraph Plugins["Plugin System Names"]
    P_INIT["'default' (init)"]
    P_LAY["'default' (layout)"]
    P_ROT["'default' (routing)"]
    P_OPT["'default' (optimization)"]
    end

    subgraph Classes["Implementation Classes"]
    C_INIT["DefaultInitPassManager"]
    C_LAY["PassManagerStagePlugin (cascade)"]
    C_ROT["SabreSwapPassManager"]
    C_OPT["OptimizationPassManager"]
    end

    P_INIT --> C_INIT
    P_LAY --> C_LAY
    P_ROT --> C_ROT
    P_OPT --> C_OPT
```
**Sources:** [qiskit/transpiler/preset_passmanagers/builtin_plugins.py:85](), [qiskit/transpiler/preset_passmanagers/builtin_plugins.py:363](), [qiskit/transpiler/preset_passmanagers/builtin_plugins.py:544]()

## Special Optimization Strategies

### Clifford+T Basis
When transpiling to a Clifford+T basis, detected via `get_clifford_gate_names()`, the pipeline switches to `OptimizationMetric.COUNT_T` and adds specialized passes like `OptimizeCliffordT`. [qiskit/transpiler/preset_passmanagers/builtin_plugins.py:68](), [qiskit/transpiler/preset_passmanagers/builtin_plugins.py:40]()

### Control Flow Support
The `pre_init` stage runs `generate_control_flow_options_check` to ensure that the chosen layout and routing methods are compatible with circuits containing `IfElseOp`, `ForLoopOp`, or `WhileLoopOp`. [qiskit/transpiler/preset_passmanagers/common.py:122-161]()

**Sources:** [qiskit/transpiler/preset_passmanagers/common.py:86-91](), [qiskit/transpiler/preset_passmanagers/level3.py:69-77]()

---

# Page: Layout Passes

# Layout Passes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/cext/src/transpiler/passes/vf2.rs](crates/cext/src/transpiler/passes/vf2.rs)
- [crates/circuit/src/vf2.rs](crates/circuit/src/vf2.rs)
- [crates/circuit_library/src/iqp.rs](crates/circuit_library/src/iqp.rs)
- [crates/circuit_library/src/quantum_volume.rs](crates/circuit_library/src/quantum_volume.rs)
- [crates/synthesis/src/clifford/random_clifford.rs](crates/synthesis/src/clifford/random_clifford.rs)
- [crates/synthesis/src/linear/utils.rs](crates/synthesis/src/linear/utils.rs)
- [crates/transpiler/src/passes/sabre/heuristic.rs](crates/transpiler/src/passes/sabre/heuristic.rs)
- [crates/transpiler/src/passes/sabre/layer.rs](crates/transpiler/src/passes/sabre/layer.rs)
- [crates/transpiler/src/passes/sabre/layout.rs](crates/transpiler/src/passes/sabre/layout.rs)
- [crates/transpiler/src/passes/sabre/mod.rs](crates/transpiler/src/passes/sabre/mod.rs)
- [crates/transpiler/src/passes/sabre/route.rs](crates/transpiler/src/passes/sabre/route.rs)
- [crates/transpiler/src/passes/sabre/vec_map.rs](crates/transpiler/src/passes/sabre/vec_map.rs)
- [crates/transpiler/src/passes/vf2/vf2_layout.rs](crates/transpiler/src/passes/vf2/vf2_layout.rs)
- [docs/cdoc/qk-vf2-layout.rst](docs/cdoc/qk-vf2-layout.rst)
- [qiskit/converters/__init__.py](qiskit/converters/__init__.py)
- [qiskit/transpiler/layout.py](qiskit/transpiler/layout.py)
- [qiskit/transpiler/passes/layout/apply_layout.py](qiskit/transpiler/passes/layout/apply_layout.py)
- [qiskit/transpiler/passes/layout/csp_layout.py](qiskit/transpiler/passes/layout/csp_layout.py)
- [qiskit/transpiler/passes/layout/dense_layout.py](qiskit/transpiler/passes/layout/dense_layout.py)
- [qiskit/transpiler/passes/layout/disjoint_utils.py](qiskit/transpiler/passes/layout/disjoint_utils.py)
- [qiskit/transpiler/passes/layout/sabre_layout.py](qiskit/transpiler/passes/layout/sabre_layout.py)
- [qiskit/transpiler/passes/layout/vf2_layout.py](qiskit/transpiler/passes/layout/vf2_layout.py)
- [qiskit/transpiler/passes/layout/vf2_post_layout.py](qiskit/transpiler/passes/layout/vf2_post_layout.py)
- [qiskit/transpiler/passes/layout/vf2_utils.py](qiskit/transpiler/passes/layout/vf2_utils.py)
- [qiskit/transpiler/passes/routing/basic_swap.py](qiskit/transpiler/passes/routing/basic_swap.py)
- [qiskit/transpiler/passes/routing/lookahead_swap.py](qiskit/transpiler/passes/routing/lookahead_swap.py)
- [qiskit/transpiler/passes/routing/sabre_swap.py](qiskit/transpiler/passes/routing/sabre_swap.py)
- [qiskit/transpiler/target.py](qiskit/transpiler/target.py)
- [test/c/test_vf2_layout.c](test/c/test_vf2_layout.c)
- [test/python/transpiler/test_apply_layout.py](test/python/transpiler/test_apply_layout.py)
- [test/python/transpiler/test_csp_layout.py](test/python/transpiler/test_csp_layout.py)
- [test/python/transpiler/test_dense_layout.py](test/python/transpiler/test_dense_layout.py)
- [test/python/transpiler/test_layout.py](test/python/transpiler/test_layout.py)
- [test/python/transpiler/test_lookahead_swap.py](test/python/transpiler/test_lookahead_swap.py)
- [test/python/transpiler/test_sabre_layout.py](test/python/transpiler/test_sabre_layout.py)
- [test/python/transpiler/test_sabre_swap.py](test/python/transpiler/test_sabre_swap.py)
- [test/python/transpiler/test_target.py](test/python/transpiler/test_target.py)
- [test/python/transpiler/test_transpile_layout.py](test/python/transpiler/test_transpile_layout.py)
- [test/python/transpiler/test_trivial_layout.py](test/python/transpiler/test_trivial_layout.py)
- [test/python/transpiler/test_vf2_layout.py](test/python/transpiler/test_vf2_layout.py)
- [test/python/transpiler/test_vf2_post_layout.py](test/python/transpiler/test_vf2_post_layout.py)

</details>



## Purpose and Scope

This document covers the layout selection algorithms in Qiskit's transpiler, which are responsible for mapping virtual qubits in a circuit to physical qubits on a quantum device. Layout selection is a critical optimization problem: a good layout minimizes the number of SWAP gates needed during routing and can significantly impact circuit depth and fidelity. This page details the layout pass implementations, with particular emphasis on `VF2Layout` and `SabreLayout` and their Rust implementations.

## Background: Coupling Maps and the Layout Problem

Physical quantum devices have limited connectivity between qubits, represented by a `CouplingMap` or `Target`. The layout problem is to map virtual qubits (circuit definition) to physical qubits (device) such that two-qubit gates align with the device topology. A perfect layout means all two-qubit operations can execute without inserting SWAP gates.

The Layout Problem
```mermaid
graph TB
    subgraph "Virtual Circuit"
        V0["Virtual q0"]
        V1["Virtual q1"]
        V2["Virtual q2"]
        V0 -- "CX" --> V1
        V1 -- "CX" --> V2
    end
    
    subgraph "Device Topology"
        P0["Physical 0"]
        P1["Physical 1"]
        P2["Physical 2"]
        P3["Physical 3"]
        P0 --- P1
        P1 --- P2
        P2 --- P3
    end
    
    subgraph "Layout Pass"
        LP["TrivialLayout/DenseLayout/\nVF2Layout/SabreLayout"]
    end
    
    V0 --> LP
    V1 --> LP
    V2 --> LP
    LP --> P0
    LP --> P1
    LP --> P2
```
Sources: [qiskit/transpiler/layout.py:13-34](), [qiskit/transpiler/target.py:87-102]()

## Layout Concepts

The `Layout` class establishes a bidirectional mapping between virtual qubits (circuit definition) and physical qubits (device).

Layout Class Structure
```mermaid
graph LR
    subgraph "Virtual Qubits"
        VQ0["Qubit(QuantumRegister(3,'qr'),0)"]
        VQ1["Qubit(QuantumRegister(3,'qr'),1)"]
        VQ2["Qubit(QuantumRegister(3,'qr'),2)"]
    end
    
    subgraph "Layout"
        V2P["_v2p: dict[Qubit,int]"]
        P2V["_p2v: dict[int,Qubit]"]
    end
    
    subgraph "Physical Qubits"
        PQ0["Physical 0"]
        PQ1["Physical 1"]
        PQ2["Physical 2"]
    end
    
    VQ0 --> V2P
    VQ1 --> V2P
    VQ2 --> V2P
    
    V2P --> P2V
    
    P2V --> PQ0
    P2V --> PQ1
    P2V --> PQ2
```
Sources: [qiskit/transpiler/layout.py:35-50](), [qiskit/transpiler/layout.py:88-94]()

The `Layout` class ([qiskit/transpiler/layout.py:35-164]()):
- Maintains `_v2p` and `_p2v` dictionaries for bidirectional lookup.
- Supports population from a dictionary via `from_dict()` [qiskit/transpiler/layout.py:60-87]().
- Handles mapping between `Qubit` objects and integer indices.

## Layout Pass Implementations

Qiskit provides multiple layout selection algorithms. All layout passes set `property_set['layout']` with the selected mapping.

### TrivialLayout
`TrivialLayout` creates an identity mapping where virtual qubit `i` maps to physical qubit `i`. It is an `AnalysisPass` that does not modify the circuit DAG.

### DenseLayout
`DenseLayout` selects a subgraph of the device topology that is densely connected. It aims to minimize the initial distance between interacting qubits by finding the best-fitting subset of physical qubits for the circuit's interaction graph.

### VF2Layout
`VF2Layout` uses the VF2++ subgraph isomorphism algorithm to find a perfect layout where all two-qubit gates correspond to edges in the coupling map, eliminating the need for SWAP gates.

VF2Layout Architecture
```mermaid
graph TB
    subgraph "Python Layer"
        PyVF2["VF2Layout pass\n(qiskit.transpiler.passes.layout.vf2_layout.VF2Layout)"]
        PyConfig["Vf2PassConfiguration\n(crates/transpiler/src/passes/vf2/vf2_layout.rs)"]
        PyStop["VF2LayoutStopReason\n(qiskit.transpiler.passes.layout.vf2_layout.VF2LayoutStopReason)"]
    end
    
    subgraph "Rust Core"
        RustFunc["vf2_layout_pass_average()\n(crates/transpiler/src/passes/vf2/vf2_layout.rs)"]
        RustState["Vf2State\n(crates/circuit/src/vf2.rs)"]
    end
    
    PyVF2 --> RustFunc
    PyConfig --> RustFunc
    RustFunc --> RustState
```
Sources: [qiskit/transpiler/passes/layout/vf2_layout.py:28-30](), [crates/transpiler/src/passes/vf2/vf2_layout.rs:41-60]()

#### Rust Implementation
The core algorithm is implemented in Rust for performance. It utilizes a `Vf2PassConfiguration` to control limits and scoring [crates/transpiler/src/passes/vf2/vf2_layout.rs:41-98]().
- **Scoring**: The pass can score layouts based on average error rates using `ErrorMap` [crates/transpiler/src/passes/vf2/vf2_layout.rs:166-176]().
- **Compatibility**: It checks for semantic and structural compatibility during subgraph matching [crates/circuit/src/vf2.rs:400-600]().

### SabreLayout
`SabreLayout` is a bidirectional search approach that iterates between layout and routing to find an initial mapping that reduces total routing cost.

SabreLayout Trial-Based Search
```mermaid
graph TB
    Input["DAGCircuit"] --> Trials
    
    subgraph "Single Trial"
        Init["Random initial layout"] --> Forward["Forward Routing"]
        Forward --> Backward["Backward Routing"]
        Backward --> Update["Update Layout"]
    end
    
    Trials["SabreLayout::run()\n(qiskit/transpiler/passes/layout/sabre_layout.py)"]
    Trials --> Select["Select best trial\nbased on SWAP count"]
```
Sources: [qiskit/transpiler/passes/layout/sabre_layout.py:38-101](), [qiskit/transpiler/passes/layout/sabre_layout.py:32-33]()

#### Implementation Details
- **Iterative Process**: It starts with a random layout, routes the circuit to find a final layout, and then uses that final layout as the initial layout for a reverse routing pass [qiskit/transpiler/passes/layout/sabre_layout.py:39-49]().
- **Parallel Trials**: It runs multiple trials with different seeds in parallel to find the best layout [qiskit/transpiler/passes/layout/sabre_layout.py:56-62]().
- **Rust Backend**: The heavy lifting is performed by `sabre_layout_and_routing` in the Rust extension [qiskit/transpiler/passes/layout/sabre_layout.py:32-32]().

## ApplyLayout Pass
Once a layout is selected and stored in the `PropertySet`, the `ApplyLayout` pass transforms the circuit DAG to reflect this physical mapping.

ApplyLayout Transformation
```mermaid
graph LR
    InputDAG["DAGCircuit (Virtual)"] --> ApplyPass["ApplyLayout::run()"]
    PropertySet["property_set['layout']"] --> ApplyPass
    ApplyPass --> OutputDAG["DAGCircuit (Physical)"]
```
Sources: [qiskit/transpiler/passes/layout/apply_layout.py:1-50]()

## Comparison of Layout Methods

| Pass | Type | Strategy | Best For |
| :--- | :--- | :--- | :--- |
| **TrivialLayout** | Identity | Virtual $i \to$ Physical $i$ | Pre-aligned circuits |
| **DenseLayout** | Subgraph | Maximize local connectivity | Small/Medium circuits |
| **VF2Layout** | Isomorphism | Find perfect mapping (0 SWAPs) | Circuits fitting device topology |
| **SabreLayout** | Heuristic | Bidirectional routing simulation | Large, complex circuits |

Sources: [qiskit/transpiler/passes/layout/trivial_layout.py:20-30](), [qiskit/transpiler/passes/layout/dense_layout.py:25-40](), [qiskit/transpiler/passes/layout/vf2_layout.py:28-40](), [qiskit/transpiler/passes/layout/sabre_layout.py:38-101]()

---

# Page: Routing and Basis Translation

# Routing and Basis Translation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/cext/src/transpiler/transpile_function.rs](crates/cext/src/transpiler/transpile_function.rs)
- [crates/cext/src/transpiler/transpile_layout.rs](crates/cext/src/transpiler/transpile_layout.rs)
- [crates/circuit/src/nlayout.rs](crates/circuit/src/nlayout.rs)
- [crates/transpiler/src/equivalence.rs](crates/transpiler/src/equivalence.rs)
- [crates/transpiler/src/lib.rs](crates/transpiler/src/lib.rs)
- [crates/transpiler/src/passes/apply_layout.rs](crates/transpiler/src/passes/apply_layout.rs)
- [crates/transpiler/src/passes/basis_translator/basis_search.rs](crates/transpiler/src/passes/basis_translator/basis_search.rs)
- [crates/transpiler/src/passes/basis_translator/compose_transforms.rs](crates/transpiler/src/passes/basis_translator/compose_transforms.rs)
- [crates/transpiler/src/passes/basis_translator/mod.rs](crates/transpiler/src/passes/basis_translator/mod.rs)
- [crates/transpiler/src/passes/commutative_optimization.rs](crates/transpiler/src/passes/commutative_optimization.rs)
- [crates/transpiler/src/passes/disjoint_layout.rs](crates/transpiler/src/passes/disjoint_layout.rs)
- [crates/transpiler/src/passes/elide_permutations.rs](crates/transpiler/src/passes/elide_permutations.rs)
- [crates/transpiler/src/passes/gate_direction.rs](crates/transpiler/src/passes/gate_direction.rs)
- [crates/transpiler/src/passes/remove_identity_equiv.rs](crates/transpiler/src/passes/remove_identity_equiv.rs)
- [crates/transpiler/src/passes/split_2q_unitaries.rs](crates/transpiler/src/passes/split_2q_unitaries.rs)
- [crates/transpiler/src/transpile_layout.rs](crates/transpiler/src/transpile_layout.rs)
- [docs/cdoc/qk-transpiler.rst](docs/cdoc/qk-transpiler.rst)
- [qiskit/circuit/equivalence.py](qiskit/circuit/equivalence.py)
- [qiskit/circuit/library/__init__.py](qiskit/circuit/library/__init__.py)
- [qiskit/circuit/library/generalized_gates/__init__.py](qiskit/circuit/library/generalized_gates/__init__.py)
- [qiskit/circuit/library/generalized_gates/mcmt.py](qiskit/circuit/library/generalized_gates/mcmt.py)
- [qiskit/circuit/library/standard_gates/__init__.py](qiskit/circuit/library/standard_gates/__init__.py)
- [qiskit/circuit/library/standard_gates/equivalence_library.py](qiskit/circuit/library/standard_gates/equivalence_library.py)
- [qiskit/converters/__init__.py](qiskit/converters/__init__.py)
- [qiskit/converters/circuit_to_gate.py](qiskit/converters/circuit_to_gate.py)
- [qiskit/converters/circuit_to_instruction.py](qiskit/converters/circuit_to_instruction.py)
- [qiskit/synthesis/multi_controlled/mcmt_vchain.py](qiskit/synthesis/multi_controlled/mcmt_vchain.py)
- [qiskit/synthesis/multi_controlled/mcmt_xgate.py](qiskit/synthesis/multi_controlled/mcmt_xgate.py)
- [qiskit/transpiler/coupling.py](qiskit/transpiler/coupling.py)
- [qiskit/transpiler/layout.py](qiskit/transpiler/layout.py)
- [qiskit/transpiler/passes/basis/basis_translator.py](qiskit/transpiler/passes/basis/basis_translator.py)
- [qiskit/transpiler/passes/basis/unroll_3q_or_more.py](qiskit/transpiler/passes/basis/unroll_3q_or_more.py)
- [qiskit/transpiler/passes/layout/csp_layout.py](qiskit/transpiler/passes/layout/csp_layout.py)
- [qiskit/transpiler/passes/layout/sabre_layout.py](qiskit/transpiler/passes/layout/sabre_layout.py)
- [qiskit/transpiler/passes/optimization/remove_identity_equiv.py](qiskit/transpiler/passes/optimization/remove_identity_equiv.py)
- [qiskit/transpiler/passes/routing/basic_swap.py](qiskit/transpiler/passes/routing/basic_swap.py)
- [qiskit/transpiler/passes/routing/lookahead_swap.py](qiskit/transpiler/passes/routing/lookahead_swap.py)
- [qiskit/transpiler/passes/routing/sabre_swap.py](qiskit/transpiler/passes/routing/sabre_swap.py)
- [qiskit/transpiler/passes/utils/check_gate_direction.py](qiskit/transpiler/passes/utils/check_gate_direction.py)
- [qiskit/transpiler/passes/utils/check_map.py](qiskit/transpiler/passes/utils/check_map.py)
- [qiskit/transpiler/passes/utils/gate_direction.py](qiskit/transpiler/passes/utils/gate_direction.py)
- [test/c/test_transpiler.c](test/c/test_transpiler.c)
- [test/python/circuit/library/test_mcmt.py](test/python/circuit/library/test_mcmt.py)
- [test/python/circuit/test_equivalence.py](test/python/circuit/test_equivalence.py)
- [test/python/circuit/test_extensions_standard.py](test/python/circuit/test_extensions_standard.py)
- [test/python/circuit/test_gate_definitions.py](test/python/circuit/test_gate_definitions.py)
- [test/python/converters/test_circuit_to_gate.py](test/python/converters/test_circuit_to_gate.py)
- [test/python/converters/test_circuit_to_instruction.py](test/python/converters/test_circuit_to_instruction.py)
- [test/python/transpiler/test_basis_translator.py](test/python/transpiler/test_basis_translator.py)
- [test/python/transpiler/test_check_gate_direction.py](test/python/transpiler/test_check_gate_direction.py)
- [test/python/transpiler/test_check_map.py](test/python/transpiler/test_check_map.py)
- [test/python/transpiler/test_commutative_optimization.py](test/python/transpiler/test_commutative_optimization.py)
- [test/python/transpiler/test_coupling.py](test/python/transpiler/test_coupling.py)
- [test/python/transpiler/test_csp_layout.py](test/python/transpiler/test_csp_layout.py)
- [test/python/transpiler/test_gate_direction.py](test/python/transpiler/test_gate_direction.py)
- [test/python/transpiler/test_layout.py](test/python/transpiler/test_layout.py)
- [test/python/transpiler/test_lookahead_swap.py](test/python/transpiler/test_lookahead_swap.py)
- [test/python/transpiler/test_remove_identity_equivalent.py](test/python/transpiler/test_remove_identity_equivalent.py)
- [test/python/transpiler/test_sabre_layout.py](test/python/transpiler/test_sabre_layout.py)
- [test/python/transpiler/test_sabre_swap.py](test/python/transpiler/test_sabre_swap.py)
- [test/python/transpiler/test_transpile_layout.py](test/python/transpiler/test_transpile_layout.py)
- [test/python/transpiler/test_unroll_3q_or_more.py](test/python/transpiler/test_unroll_3q_or_more.py)
- [test/python/visualization/references/equivalence_library.png](test/python/visualization/references/equivalence_library.png)

</details>



## Purpose and Scope

This page documents the **routing** and **translation** stages of the transpilation pipeline. The routing stage inserts SWAP gates to satisfy hardware connectivity constraints, while the translation stage converts circuit gates to the target device's basis gate set using equivalence rules from the `EquivalenceLibrary`.

For information about the layout stage that precedes routing, see [Layout Passes](#4.3). For high-level synthesis of abstract operations, see [High-Level Synthesis](#4.5).

## Overview

After the layout stage assigns virtual qubits to physical qubits, two critical transformations must occur:

1. **Routing**: Insert SWAP gates so that all two-qubit gates only operate on physically connected qubits according to the `CouplingMap` [qiskit/transpiler/coupling.py:31-38]().
2. **Basis Translation**: Convert all gates to the target backend's basis gate set using equivalence rules from the `EquivalenceLibrary` [qiskit/transpiler/passes/basis/basis_translator.py:24-38]().

These stages transform a circuit that may be logically correct but physically infeasible into one that can execute on real hardware.

**Routing Stage Flow**

```mermaid
graph TB
    Input["Input: Circuit with Layout Applied"]
    Check["CheckMap Pass<br/>Verify Connectivity"]
    NeedRouting{"Routing<br/>Required?"}
    RoutingPass["Routing Pass<br/>(SabreSwap/BasicSwap/LookaheadSwap)"]
    InsertSwaps["Insert SWAP Gates"]
    GateDir["GateDirection Pass<br/>Fix CX Directions"]
    Output["Output: Routed Circuit"]
    
    Input --> Check
    Check --> NeedRouting
    NeedRouting -->|Yes| RoutingPass
    NeedRouting -->|No| Output
    RoutingPass --> InsertSwaps
    InsertSwaps --> GateDir
    GateDir --> Output
```

Sources: `[qiskit/transpiler/passes/routing/sabre_swap.py:33-72]()`, `[qiskit/transpiler/passes/utils/check_map.py:28-35]()`

**Translation Stage Flow**

```mermaid
graph TB
    Input["Input: Routed Circuit"]
    SourceBasis["Determine Source Basis<br/>From DAGCircuit"]
    TargetBasis["Target Basis<br/>From Backend/Target"]
    Search["Dijkstra Search<br/>Find Translation Path"]
    EquivLib["EquivalenceLibrary<br/>Gate Replacement Rules"]
    Apply["Apply Replacement Rules<br/>In-Place Transformation"]
    Output["Output: Circuit in Basis Gates"]
    
    Input --> SourceBasis
    SourceBasis --> Search
    TargetBasis --> Search
    Search --> EquivLib
    EquivLib --> Apply
    Apply --> Output
```

Sources: `[qiskit/transpiler/passes/basis/basis_translator.py:24-85]()`

## Routing Passes

Routing passes solve the **qubit mapping problem**: given a circuit with gates on virtual qubits and a `CouplingMap` [qiskit/transpiler/coupling.py:31-47]() defining which physical qubits can interact, insert SWAP gates to make the circuit executable while minimizing overhead.

### Available Routing Methods

| Method | Class | Algorithm | Use Case |
|--------|-------|-----------|----------|
| `"sabre"` | `SabreSwap` | Heuristic lookahead with decay [qiskit/transpiler/passes/routing/sabre_swap.py:124-136]() | Default for levels 1-3, balances quality and speed |
| `"basic"` | `BasicSwap` | Greedy shortest path | Simple, fast, minimal optimization |
| `"lookahead"` | `LookaheadSwap` | Configurable lookahead depth | More thorough than basic, slower than SABRE |
| `"none"` | None | No routing | For circuits already satisfying connectivity |

Sources: `[qiskit/transpiler/passes/routing/sabre_swap.py:33-136]()`, `[qiskit/transpiler/passes/routing/basic_swap.py:34-40]()`

### SABRE Routing Algorithm

The SABRE (SWAP-based BidirEctional heuristic) algorithm is the default routing method at optimization levels 1-3. It uses a heuristic scoring function to decide which SWAP to insert next.

**SABRE Algorithm Overview**

```mermaid
graph TB
    Start["Start: Circuit DAG with Layout"]
    Front["Build front_layer<br/>Ready-to-Execute Gates"]
    CheckFront{"All Gates<br/>Executable?"}
    Execute["Execute front_layer"]
    Done["Done: Routed Circuit"]
    
    ScoreSwaps["Score candidate_swaps<br/>Based on Heuristic"]
    SelectSwap["Select Best SWAP"]
    InsertSwap["Insert SWAP Gate"]
    UpdateFront["Update front_layer"]
    
    Start --> Front
    Front --> CheckFront
    CheckFront -->|Yes| Execute
    Execute --> Front
    CheckFront -->|No| ScoreSwaps
    ScoreSwaps --> SelectSwap
    SelectSwap --> InsertSwap
    InsertSwap --> UpdateFront
    UpdateFront --> Front
    Front --> Done
```

The `SabreSwap` pass implements this algorithm. It runs multiple trials with different seeds, selecting the output with the fewest inserted SWAPs `[qiskit/transpiler/passes/routing/sabre_swap.py:59-62]()`. The heuristic can be configured as `'basic'`, `'lookahead'`, or `'decay'` `[qiskit/transpiler/passes/routing/sabre_swap.py:102-136]()`.

Sources: `[qiskit/transpiler/passes/routing/sabre_swap.py:33-136]()`

### Basis Translation

Basis translation converts gates in the circuit to the target backend's basis gate set. This is necessary because hardware typically supports only a small set of native gates (e.g., `{rz, sx, cx}`), while circuits may contain gates like `h`, `ccx`, `cry`, etc.

### BasisTranslator Pass

The `BasisTranslator` pass implements basis translation using a Dijkstra search over the space of possible gate equivalences `[qiskit/transpiler/passes/basis/basis_translator.py:31-36]()`.

**BasisTranslator Algorithm**

```mermaid
graph TB
    Input["Input DAGCircuit"]
    SourceBasis["Determine Source Basis<br/>Collect Gate Names"]
    TargetBasis["Target Basis<br/>basis_gates or Target"]
    
    DijkstraSetup["Initialize Dijkstra Search<br/>Start: target_basis<br/>Goal: source_basis"]
    SearchStep["Generate New Gates<br/>Using EquivalenceLibrary"]
    CheckComplete{"Source Basis<br/>Reached?"}
    BuildPath["Build Translation Path<br/>Sequence of Rules"]
    
    ComposeRules["Compose Replacement Rules<br/>Gate -> Subcircuit"]
    ApplyRules["Apply Rules to DAG Nodes<br/>In-Place Replacement"]
    Output["Output: Translated DAGCircuit"]
    
    Input --> SourceBasis
    Input --> TargetBasis
    SourceBasis --> DijkstraSetup
    TargetBasis --> DijkstraSetup
    DijkstraSetup --> SearchStep
    SearchStep --> CheckComplete
    CheckComplete -->|No| SearchStep
    CheckComplete -->|Yes| BuildPath
    BuildPath --> ComposeRules
    ComposeRules --> ApplyRules
    ApplyRules --> Output
```

Sources: `[qiskit/transpiler/passes/basis/basis_translator.py:24-130]()`

**Key Implementation Details**

The core logic for the Dijkstra search and rule application is accelerated in Rust. The Python `BasisTranslator.run()` method calls the Rust function `base_run` `[qiskit/transpiler/passes/basis/basis_translator.py:120-126]()`.

```python
# From BasisTranslator.run()
out = base_run(
    dag,
    self._equiv_lib,
    self._min_qubits,
    self._target,
    None if self._target_basis is None else set(self._target_basis),
)
```

Sources: `[qiskit/transpiler/passes/basis/basis_translator.py:120-126]()`, `[crates/transpiler/src/passes/basis_translator/mod.rs:56-70]()`

### EquivalenceLibrary

The `EquivalenceLibrary` stores gate equivalence rules used by `BasisTranslator`. Each rule maps a gate to an equivalent subcircuit.

**EquivalenceLibrary Structure**

```mermaid
graph TB
    EquivLib["EquivalenceLibrary"]
    
    StandardLib["StandardEquivalenceLibrary<br/>Built-in Rules"]
    CustomLib["User-Added Rules<br/>add_equivalence()"]
    
    Rule1["HGate → {RZ, SX, RZ}"]
    Rule2["CXGate → {RZ, SX, CNOT}"]
    Rule3["ToffoliGate → Multiple Rules"]
    
    EquivLib --> StandardLib
    EquivLib --> CustomLib
    
    StandardLib --> Rule1
    StandardLib --> Rule2
    StandardLib --> Rule3
```

The `StandardEquivalenceLibrary` is loaded from Rust at module initialization `[qiskit/circuit/library/standard_gates/equivalence_library.py:15-17]()`.

Sources: `[qiskit/circuit/library/standard_gates/equivalence_library.py:15-18]()`, `[qiskit/circuit/equivalence.py:34-40]()`

### Non-Global Operations in Target

When the `Target` contains non-global operations (gates defined only on specific qubits), `BasisTranslator` performs a more sophisticated search:

1.  **Single-qubit gates**: Search uses union of global operations and operations on that specific qubit `[qiskit/transpiler/passes/basis/basis_translator.py:45-47]()`.
2.  **Multi-qubit gates**: Search considers global operations, non-global multi-qubit gates sharing the same qubits, and any non-global gates defined on any subset of the qubits used `[qiskit/transpiler/passes/basis/basis_translator.py:47-55]()`.

Sources: `[qiskit/transpiler/passes/basis/basis_translator.py:40-55]()`

## Translation Error Handling

If `BasisTranslator` cannot find a path from the source basis to the target basis, it raises a `TranspilerError`. This typically means either the target basis is not universal or additional equivalence rules are needed in the `EquivalenceLibrary` `[qiskit/transpiler/passes/basis/basis_translator.py:80-84]()`.

Sources: `[qiskit/transpiler/passes/basis/basis_translator.py:68-85]()`

---

# Page: High-Level Synthesis

# High-Level Synthesis

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/accelerate/src/twirling.rs](crates/accelerate/src/twirling.rs)
- [crates/cext/src/transpiler/passes/unitary_synthesis.rs](crates/cext/src/transpiler/passes/unitary_synthesis.rs)
- [crates/circuit/src/circuit_data.rs](crates/circuit/src/circuit_data.rs)
- [crates/circuit/src/circuit_instruction.rs](crates/circuit/src/circuit_instruction.rs)
- [crates/circuit/src/converters.rs](crates/circuit/src/converters.rs)
- [crates/circuit/src/dag_circuit.rs](crates/circuit/src/dag_circuit.rs)
- [crates/circuit/src/dag_node.rs](crates/circuit/src/dag_node.rs)
- [crates/circuit/src/gate_matrix.rs](crates/circuit/src/gate_matrix.rs)
- [crates/circuit/src/imports.rs](crates/circuit/src/imports.rs)
- [crates/circuit/src/operations.rs](crates/circuit/src/operations.rs)
- [crates/circuit/src/packed_instruction.rs](crates/circuit/src/packed_instruction.rs)
- [crates/qpy/src/consts.rs](crates/qpy/src/consts.rs)
- [crates/synthesis/Cargo.toml](crates/synthesis/Cargo.toml)
- [crates/synthesis/src/discrete_basis/basic_approximations.rs](crates/synthesis/src/discrete_basis/basic_approximations.rs)
- [crates/synthesis/src/discrete_basis/mod.rs](crates/synthesis/src/discrete_basis/mod.rs)
- [crates/synthesis/src/discrete_basis/solovay_kitaev.rs](crates/synthesis/src/discrete_basis/solovay_kitaev.rs)
- [crates/synthesis/src/lib.rs](crates/synthesis/src/lib.rs)
- [crates/synthesis/src/linalg/mod.rs](crates/synthesis/src/linalg/mod.rs)
- [crates/synthesis/src/multi_controlled/mod.rs](crates/synthesis/src/multi_controlled/mod.rs)
- [crates/synthesis/src/qsd.rs](crates/synthesis/src/qsd.rs)
- [crates/synthesis/src/two_qubit_decompose/basis_decomposer.rs](crates/synthesis/src/two_qubit_decompose/basis_decomposer.rs)
- [crates/synthesis/src/two_qubit_decompose/common.rs](crates/synthesis/src/two_qubit_decompose/common.rs)
- [crates/synthesis/src/two_qubit_decompose/controlled_u_decomposer.rs](crates/synthesis/src/two_qubit_decompose/controlled_u_decomposer.rs)
- [crates/synthesis/src/two_qubit_decompose/gate_sequence.rs](crates/synthesis/src/two_qubit_decompose/gate_sequence.rs)
- [crates/synthesis/src/two_qubit_decompose/mod.rs](crates/synthesis/src/two_qubit_decompose/mod.rs)
- [crates/synthesis/src/two_qubit_decompose/weyl_decomposition.rs](crates/synthesis/src/two_qubit_decompose/weyl_decomposition.rs)
- [crates/transpiler/Cargo.toml](crates/transpiler/Cargo.toml)
- [crates/transpiler/src/passes/consolidate_blocks.rs](crates/transpiler/src/passes/consolidate_blocks.rs)
- [crates/transpiler/src/passes/high_level_synthesis.rs](crates/transpiler/src/passes/high_level_synthesis.rs)
- [crates/transpiler/src/passes/two_qubit_peephole.rs](crates/transpiler/src/passes/two_qubit_peephole.rs)
- [crates/transpiler/src/passes/unitary_synthesis/decomposers.rs](crates/transpiler/src/passes/unitary_synthesis/decomposers.rs)
- [crates/transpiler/src/passes/unitary_synthesis/mod.rs](crates/transpiler/src/passes/unitary_synthesis/mod.rs)
- [crates/transpiler/src/transpiler.rs](crates/transpiler/src/transpiler.rs)
- [qiskit/circuit/_utils.py](qiskit/circuit/_utils.py)
- [qiskit/circuit/library/generalized_gates/unitary.py](qiskit/circuit/library/generalized_gates/unitary.py)
- [qiskit/circuit/library/hamiltonian_gate.py](qiskit/circuit/library/hamiltonian_gate.py)
- [qiskit/synthesis/__init__.py](qiskit/synthesis/__init__.py)
- [qiskit/synthesis/discrete_basis/__init__.py](qiskit/synthesis/discrete_basis/__init__.py)
- [qiskit/synthesis/discrete_basis/generate_basis_approximations.py](qiskit/synthesis/discrete_basis/generate_basis_approximations.py)
- [qiskit/synthesis/discrete_basis/solovay_kitaev.py](qiskit/synthesis/discrete_basis/solovay_kitaev.py)
- [qiskit/synthesis/multi_controlled/__init__.py](qiskit/synthesis/multi_controlled/__init__.py)
- [qiskit/synthesis/multi_controlled/mcx_synthesis.py](qiskit/synthesis/multi_controlled/mcx_synthesis.py)
- [qiskit/synthesis/multi_controlled/multi_control_rotation_gates.py](qiskit/synthesis/multi_controlled/multi_control_rotation_gates.py)
- [qiskit/synthesis/two_qubit/__init__.py](qiskit/synthesis/two_qubit/__init__.py)
- [qiskit/synthesis/two_qubit/two_qubit_decompose.py](qiskit/synthesis/two_qubit/two_qubit_decompose.py)
- [qiskit/synthesis/unitary/qsd.py](qiskit/synthesis/unitary/qsd.py)
- [qiskit/transpiler/passes/synthesis/aqc_plugin.py](qiskit/transpiler/passes/synthesis/aqc_plugin.py)
- [qiskit/transpiler/passes/synthesis/default_unitary_synth_plugin.py](qiskit/transpiler/passes/synthesis/default_unitary_synth_plugin.py)
- [qiskit/transpiler/passes/synthesis/high_level_synthesis.py](qiskit/transpiler/passes/synthesis/high_level_synthesis.py)
- [qiskit/transpiler/passes/synthesis/hls_plugins.py](qiskit/transpiler/passes/synthesis/hls_plugins.py)
- [qiskit/transpiler/passes/synthesis/plugin.py](qiskit/transpiler/passes/synthesis/plugin.py)
- [qiskit/transpiler/passes/synthesis/solovay_kitaev_synthesis.py](qiskit/transpiler/passes/synthesis/solovay_kitaev_synthesis.py)
- [qiskit/transpiler/passes/synthesis/unitary_synthesis.py](qiskit/transpiler/passes/synthesis/unitary_synthesis.py)
- [releasenotes/notes/0.24/unitary-synthesis-based-on-errors-8041fcc9584f5db2.yaml](releasenotes/notes/0.24/unitary-synthesis-based-on-errors-8041fcc9584f5db2.yaml)
- [test/python/circuit/library/test_pauli_product_rotation.py](test/python/circuit/library/test_pauli_product_rotation.py)
- [test/python/circuit/test_rust_equivalence.py](test/python/circuit/test_rust_equivalence.py)
- [test/python/synthesis/test_multi_controlled_synthesis.py](test/python/synthesis/test_multi_controlled_synthesis.py)
- [test/python/synthesis/test_qsd_synthesis.py](test/python/synthesis/test_qsd_synthesis.py)
- [test/python/synthesis/test_synthesis.py](test/python/synthesis/test_synthesis.py)
- [test/python/transpiler/test_high_level_synthesis.py](test/python/transpiler/test_high_level_synthesis.py)
- [test/python/transpiler/test_solovay_kitaev.py](test/python/transpiler/test_solovay_kitaev.py)
- [test/python/transpiler/test_unitary_synthesis.py](test/python/transpiler/test_unitary_synthesis.py)
- [test/python/transpiler/test_unitary_synthesis_plugin.py](test/python/transpiler/test_unitary_synthesis_plugin.py)

</details>



## Purpose and Scope

High-level synthesis is the process of decomposing abstract mathematical operations and high-level circuit constructs into sequences of lower-level gates that can be executed on quantum hardware. This page documents the `HighLevelSynthesis` transpiler pass and the `HLSConfig` configuration system that controls how different types of high-level objects are synthesized.

For information about the plugin architecture that enables extensible synthesis methods, see [Plugin System](#4.6). For information about basis translation of standard gates, see [Routing and Basis Translation](#4.4).

---

## Overview

The `HighLevelSynthesis` pass [qiskit/transpiler/passes/synthesis/high_level_synthesis.py:129-285]() is a `TransformationPass` that traverses a `DAGCircuit` and synthesizes higher-level objects into circuits composed of lower-level gates. The pass handles three categories of operations:

1.  **Abstract mathematical objects**: `Clifford`, `LinearFunction`, `PermutationGate`, and arithmetic operations.
2.  **Annotated operations**: Operations with control, inverse, or power modifiers.
3.  **Custom gates**: User-defined gates that need to be unrolled based on their definitions.

The synthesis process is plugin-based, allowing multiple algorithms to be available for each operation type, with selection controlled by configuration.

### High-Level Synthesis Pass Architecture

```mermaid
graph TB
    subgraph "Input DAGCircuit"
        InputOps["Operations:<br/>- Clifford<br/>- LinearFunction<br/>- AnnotatedOperation<br/>- MCXGate<br/>- Custom Gates"]
    end
    
    subgraph "HighLevelSynthesis Pass"
        HLS["HighLevelSynthesis<br/>(TransformationPass)"]
        HLSData["HighLevelSynthesisData<br/>- hls_config<br/>- coupling_map<br/>- target<br/>- equivalence_library"]
        PluginMgr["HighLevelSynthesisPluginManager<br/>discovers plugins via<br/>entry points"]
        Tracker["QubitTracker<br/>tracks clean/dirty<br/>ancilla state"]
    end
    
    subgraph "Synthesis Methods"
        Plugins["Synthesis Plugins:<br/>- DefaultSynthesisClifford<br/>- PMHSynthesisLinearFunction<br/>- MCXSynthesisDefault<br/>- ..."]
    end
    
    subgraph "Output DAGCircuit"
        OutputOps["Lower-level gates:<br/>- CX, U, H, S, T<br/>- StandardGate enum<br/>- basis-compatible ops"]
    end
    
    InputOps --> HLS
    HLS --> HLSData
    HLS --> PluginMgr
    HLS --> Tracker
    PluginMgr --> Plugins
    Plugins --> HLS
    HLS --> OutputOps
```

Sources: [qiskit/transpiler/passes/synthesis/high_level_synthesis.py:129-285](), [qiskit/_accelerate/high_level_synthesis.py:81-85]()

---

## HLSConfig

The `HLSConfig` class [qiskit/transpiler/passes/synthesis/high_level_synthesis.py:42-127]() configures which synthesis methods to use for different operation types. Each operation type is identified by its `name` attribute (e.g., `"clifford"`, `"linear_function"`, `"mcx"`).

### Configuration Format

Methods can be specified in four formats:

1.  **Tuple with options**: `("method_name", {"option1": value1, "option2": value2})`
2.  **Plugin instance with options**: `(PluginInstance(), {"option1": value1})`
3.  **Method name only**: `"method_name"`
4.  **Plugin instance only**: `PluginInstance()`

### Configuration Options

```python
HLSConfig(
    use_default_on_unspecified=True,  # Use "default" method for unspecified ops
    plugin_selection="sequential",     # or "all" to try all methods
    plugin_evaluation_fn=None,         # Custom circuit quality metric
    **kwargs                           # operation_name=[methods_list]
)
```

**Parameters**:
- `use_default_on_unspecified`: If `True`, operations without explicit configuration use their "default" synthesis method [qiskit/transpiler/passes/synthesis/high_level_synthesis.py:98-101]().
- `plugin_selection`: [qiskit/transpiler/passes/synthesis/high_level_synthesis.py:101-106]().
    - `"sequential"`: Stop at first successful synthesis.
    - `"all"`: Try all methods and select the best circuit according to `plugin_evaluation_fn`.
- `plugin_evaluation_fn`: Callable that evaluates circuit quality (default: `lambda qc: qc.size()`) [qiskit/transpiler/passes/synthesis/high_level_synthesis.py:106-110]().

Sources: [qiskit/transpiler/passes/synthesis/high_level_synthesis.py:42-127](), [test/python/transpiler/test_high_level_synthesis.py:334-445]()

---

## Synthesis Plugin Discovery

Synthesis plugins are discovered through setuptools entry points defined in `pyproject.toml`. The entry point name format is `<operation_name>.<method_name>`.

### Entry Point Structure

```mermaid
graph TB
    subgraph "pyproject.toml"
        EP["[project.entry-points.'qiskit.synthesis']"]
        Entries["'clifford.default' = 'path.to:DefaultSynthesisClifford'<br/>'clifford.ag' = 'path.to:AGSynthesisClifford'<br/>'linear_function.pmh' = 'path.to:PMHSynthesisLinearFunction'<br/>'mcx.n_clean_m15' = 'path.to:MCXSynthesisNCleanM15'<br/>..."]
    end
    
    subgraph "Runtime Discovery"
        PluginMgr["HighLevelSynthesisPluginManager"]
        Stevedore["stevedore<br/>ExtensionManager"]
    end
    
    subgraph "Plugin Classes"
        PluginBase["HighLevelSynthesisPlugin<br/>(abstract base)"]
        Plugins["Concrete plugins:<br/>- DefaultSynthesisClifford<br/>- PMHSynthesisLinearFunction<br/>- MCXSynthesisDefault"]
    end
    
    EP --> Entries
    Entries --> Stevedore
    Stevedore --> PluginMgr
    PluginMgr --> Plugins
    Plugins --> PluginBase
```

Sources: [qiskit/transpiler/passes/synthesis/plugin.py:46-54]()

---

## Operation Types and Synthesis Methods

The high-level synthesis system supports multiple operation types, each with several synthesis methods.

### Clifford Synthesis

Plugins for synthesizing `Clifford` operations into CX and single-qubit Clifford gates.

| Plugin Name | Connectivity | Description |
|-------------|--------------|-------------|
| `default` | all-to-all | Optimal for n≤3, greedy for n>3 (best CX-count) |
| `ag` | all-to-all | Aaronson-Gottesman method, greedy CX optimization |
| `bm` | all-to-all | Bravyi-Maslov method, optimal for n≤3 only |
| `greedy` | all-to-all | Bravyi-Hu-Maslov-Shaydulin greedy method |
| `layers` | all-to-all | Layer-based synthesis |
| `lnn` | linear | Guarantees CX-depth ≤ 7n+2 |

Sources: [qiskit/transpiler/passes/synthesis/hls_plugins.py:19-62](), [qiskit/synthesis/__init__.py:56-65]()

### LinearFunction Synthesis

Plugins for synthesizing `LinearFunction` (invertible linear transformations) into CX gates.

| Plugin Name | Connectivity | Description |
|-------------|--------------|-------------|
| `default` | all-to-all | Patel-Markov-Hayes method, greedy CX-count optimization |
| `pmh` | all-to-all | Patel-Markov-Hayes with section_size parameter |
| `kms` | linear | Kutin-Moulton-Smithline, guarantees depth ≤ 5n |

Sources: [qiskit/transpiler/passes/synthesis/hls_plugins.py:65-93](), [qiskit/synthesis/__init__.py:35-40]()

### Permutation Synthesis

Plugins for synthesizing `PermutationGate` into SWAP gates.

| Plugin Name | Connectivity | Description |
|-------------|--------------|-------------|
| `default` | all-to-all | Optimal SWAP-count |
| `basic` | all-to-all | Optimal SWAP-count |
| `acg` | all-to-all | Guarantees SWAP-depth ≤ 2 |
| `kms` | linear | Many SWAPs, depth ≤ n |
| `token_swapper` | any | Works with arbitrary coupling maps |

Sources: [qiskit/transpiler/passes/synthesis/hls_plugins.py:96-133](), [qiskit/synthesis/__init__.py:48-55]()

### MCX (Multi-Controlled X) Synthesis

Plugins for synthesizing multi-controlled X gates with various ancilla requirements.

| Plugin Name | Clean Ancillas | Dirty Ancillas | CX Count Bound |
|-------------|----------------|----------------|----------------|
| `default` | any | any | Chooses best based on ancillas |
| `gray_code` | 0 | 0 | Exponential (use for k≤5) |
| `noaux_v24` | 0 | 0 | Quadratic |
| `noaux_hp24` | 0 | 0 | Linear (best for k>5) |
| `n_clean_m15` | k-2 | 0 | ≤ 6k-6 |
| `n_dirty_i15` | 0 | k-2 | ≤ 8k-6 |
| `1_clean_b95` | 1 | 0 | ≤ 16k-8 |
| `1_clean_kg24` | 1 | 0 | ≤ 6k-6 |
| `1_dirty_kg24` | 0 | 1 | ≤ 12k-18 |

Sources: [qiskit/transpiler/passes/synthesis/hls_plugins.py:162-246](), [qiskit/synthesis/__init__.py:128-145]()

### QFT Synthesis

Plugins for synthesizing Quantum Fourier Transform gates.

| Plugin Name | Connectivity | Description |
|-------------|--------------|-------------|
| `default` | all-to-all | Full QFT decomposition |
| `full` | all-to-all | Full QFT decomposition |
| `line` | linear | QFT for linear connectivity |

Sources: [qiskit/transpiler/passes/synthesis/hls_plugins.py:136-159](), [qiskit/synthesis/__init__.py:92-97]()

---

## Ancilla Qubit Management

The high-level synthesis system tracks the state of ancilla qubits to enable synthesis methods that require auxiliary qubits. Ancillas are categorized as either **clean** (initialized to |0⟩) or **dirty** (unknown state).

### QubitTracker

The `QubitTracker` class [crates/transpiler/src/passes/high_level_synthesis.rs:56-65]() maintains the state of all qubits in the circuit:

```mermaid
graph TB
    subgraph "Qubit States"
        Clean["Clean Qubits<br/>state = |0⟩<br/>available as ancillas"]
        Dirty["Dirty Qubits<br/>state = unknown<br/>available as ancillas"]
        Action["Action Qubits<br/>used by operation<br/>not available"]
    end
    
    subgraph "QubitTracker Logic"
        NumClean["py_num_clean(ignored_qubits)<br/>count clean ancillas"]
        NumDirty["py_num_dirty(ignored_qubits)<br/>count dirty ancillas"]
        Borrow["borrow(n, ignored_qubits)<br/>allocate n ancillas"]
    end
    
    Clean --> NumClean
    Dirty --> NumDirty
    
    Action -.-> NumClean
    Action -.-> NumDirty
```

**Key Operations**:
- `set_dirty`: Sets state of given qubits to dirty [crates/transpiler/src/passes/high_level_synthesis.rs:69-73]().
- `set_clean`: Sets state of given qubits to clean [crates/transpiler/src/passes/high_level_synthesis.rs:75-80]().
- `borrow`: Retrieves $n$ enabled qubits, preferring clean ones first [crates/transpiler/src/passes/high_level_synthesis.rs:134-155]().

Sources: [crates/transpiler/src/passes/high_level_synthesis.rs:56-210](), [qiskit/transpiler/passes/synthesis/high_level_synthesis.py:34-37]()

---

## Synthesis Execution Flow

The synthesis process occurs through the interaction of Python and Rust code, with the main traversal logic implemented in Rust for performance.

### Python-Rust Synthesis Pipeline

```mermaid
graph TB
    subgraph "Python Layer"
        HLSPass["HighLevelSynthesis.run(dag)"]
        HLSData["HighLevelSynthesisData"]
        PyPlugin["_synthesize_op_using_plugins()<br/>Callback function"]
        PluginRun["plugin.run(op, **options)"]
    end
    
    subgraph "Rust Layer"
        RunOnDag["run_on_dag(dag, data, qubits_zero)<br/>Entry point"]
        Traverse["Traverse DAGCircuit<br/>identify high-level ops"]
        Callback["Call Python plugin function<br/>via PyO3"]
        Replace["Replace op with<br/>synthesized circuit"]
    end
    
    HLSPass --> HLSData
    HLSPass --> RunOnDag
    RunOnDag --> Traverse
    Traverse --> Callback
    Callback --> PyPlugin
    PyPlugin --> PluginRun
    Replace --> HLSPass
```

### Plugin Selection Logic

The `_synthesize_op_using_plugins()` function [qiskit/transpiler/passes/synthesis/high_level_synthesis.py:300-439]() implements the plugin selection:

1.  **Determine methods to try**: Call `_methods_to_try(data, operation.name)` to get the list of methods.
2.  **For each method**: Parse method specification and call `plugin.run(operation, **options)` with `num_clean_ancillas` and `num_dirty_ancillas` [qiskit/transpiler/passes/synthesis/high_level_synthesis.py:367-398]().
3.  **Plugin selection mode**:
    - **Sequential**: Return first non-None result.
    - **All**: Try all methods, return best according to `plugin_evaluation_fn`.
4.  **Allocate ancillas**: If synthesized circuit needs more qubits, borrow from `QubitTracker` [qiskit/transpiler/passes/synthesis/high_level_synthesis.py:421-427]().

Sources: [qiskit/transpiler/passes/synthesis/high_level_synthesis.py:287-439](), [crates/transpiler/src/passes/high_level_synthesis.rs:27-30]()

---

## Annotated Operation Synthesis

The `AnnotatedOperation` class allows operations to be modified with control, inverse, and power modifiers. The `AnnotatedSynthesisDefault` plugin [qiskit/transpiler/passes/synthesis/hls_plugins.py:2179-2340]() recursively synthesizes these operations.

### Synthesis Process

```mermaid
graph TB
    subgraph "Annotated Operation"
        AnnOp["AnnotatedOperation<br/>base_op + modifiers"]
        BaseOp["Base Operation"]
        Mods["Modifiers:<br/>- ControlModifier<br/>- InverseModifier<br/>- PowerModifier"]
    end
    
    subgraph "Synthesis Steps"
        Step1["1. Synthesize base_op<br/>recursively"]
        Step2["2. Convert to gate"]
        Step3["3. Apply modifiers:<br/>- .inverse()<br/>- .control()<br/>- .power()"]
        Step4["4. Synthesize result<br/>if still high-level"]
    end
    
    AnnOp --> BaseOp
    BaseOp --> Step1
    Step1 --> Step2
    Mods --> Step3
    Step2 --> Step3
    Step3 --> Step4
```

Sources: [qiskit/transpiler/passes/synthesis/hls_plugins.py:2179-2340](), [qiskit/circuit/imports.rs:60-69]()

---

## Usage Examples

### Custom Configuration for Multiple Operation Types

```python
from qiskit.transpiler.passes import HighLevelSynthesis, HLSConfig

# Configure synthesis methods for different operations
hls_config = HLSConfig(
    clifford=[("greedy", {})],                    # Use greedy Clifford synthesis
    linear_function=[("pmh", {"section_size": 2})],  # PMH with section size 2
    permutation=["kms"],                          # KMS for linear connectivity
    mcx=[                                         # Try multiple methods for MCX
        ("n_clean_m15", {}),                     # Try with k-2 clean ancillas first
        ("1_clean_b95", {}),                     # Then try with 1 clean ancilla
        ("gray_code", {})                        # Finally fallback to gray code
    ]
)

# Create pass with configuration
hls = HighLevelSynthesis(
    hls_config=hls_config,
    basis_gates=["cx", "u"],
    qubits_initially_zero=True
)
```

Sources: [test/python/transpiler/test_high_level_synthesis.py:314-595](), [qiskit/transpiler/passes/synthesis/high_level_synthesis.py:42-127]()

---

# Page: Plugin System

# Plugin System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/coverage.yml](.github/workflows/coverage.yml)
- [.github/workflows/ctests.yml](.github/workflows/ctests.yml)
- [.github/workflows/docs_deploy.yml](.github/workflows/docs_deploy.yml)
- [.github/workflows/image-tests.yml](.github/workflows/image-tests.yml)
- [.github/workflows/miri.yml](.github/workflows/miri.yml)
- [.github/workflows/qpy.yml](.github/workflows/qpy.yml)
- [.github/workflows/randomized_tests.yml](.github/workflows/randomized_tests.yml)
- [.github/workflows/rust-tests.yml](.github/workflows/rust-tests.yml)
- [.github/workflows/slow.yml](.github/workflows/slow.yml)
- [.github/workflows/test-linux.yml](.github/workflows/test-linux.yml)
- [.github/workflows/test-mac.yml](.github/workflows/test-mac.yml)
- [.github/workflows/test-windows.yml](.github/workflows/test-windows.yml)
- [.github/workflows/wheels-build.yml](.github/workflows/wheels-build.yml)
- [.github/workflows/wheels.yml](.github/workflows/wheels.yml)
- [crates/synthesis/src/multi_controlled/mod.rs](crates/synthesis/src/multi_controlled/mod.rs)
- [pyproject.toml](pyproject.toml)
- [qiskit/compiler/transpiler.py](qiskit/compiler/transpiler.py)
- [qiskit/synthesis/__init__.py](qiskit/synthesis/__init__.py)
- [qiskit/synthesis/multi_controlled/__init__.py](qiskit/synthesis/multi_controlled/__init__.py)
- [qiskit/synthesis/multi_controlled/mcx_synthesis.py](qiskit/synthesis/multi_controlled/mcx_synthesis.py)
- [qiskit/synthesis/multi_controlled/multi_control_rotation_gates.py](qiskit/synthesis/multi_controlled/multi_control_rotation_gates.py)
- [qiskit/transpiler/__init__.py](qiskit/transpiler/__init__.py)
- [qiskit/transpiler/passes/synthesis/high_level_synthesis.py](qiskit/transpiler/passes/synthesis/high_level_synthesis.py)
- [qiskit/transpiler/passes/synthesis/hls_plugins.py](qiskit/transpiler/passes/synthesis/hls_plugins.py)
- [qiskit/transpiler/passes/synthesis/plugin.py](qiskit/transpiler/passes/synthesis/plugin.py)
- [qiskit/transpiler/passmanager_config.py](qiskit/transpiler/passmanager_config.py)
- [qiskit/transpiler/preset_passmanagers/__init__.py](qiskit/transpiler/preset_passmanagers/__init__.py)
- [qiskit/transpiler/preset_passmanagers/builtin_plugins.py](qiskit/transpiler/preset_passmanagers/builtin_plugins.py)
- [qiskit/transpiler/preset_passmanagers/common.py](qiskit/transpiler/preset_passmanagers/common.py)
- [qiskit/transpiler/preset_passmanagers/generate_preset_pass_manager.py](qiskit/transpiler/preset_passmanagers/generate_preset_pass_manager.py)
- [qiskit/transpiler/preset_passmanagers/level0.py](qiskit/transpiler/preset_passmanagers/level0.py)
- [qiskit/transpiler/preset_passmanagers/level1.py](qiskit/transpiler/preset_passmanagers/level1.py)
- [qiskit/transpiler/preset_passmanagers/level2.py](qiskit/transpiler/preset_passmanagers/level2.py)
- [qiskit/transpiler/preset_passmanagers/level3.py](qiskit/transpiler/preset_passmanagers/level3.py)
- [qiskit/transpiler/preset_passmanagers/plugin.py](qiskit/transpiler/preset_passmanagers/plugin.py)
- [test/python/compiler/test_transpiler.py](test/python/compiler/test_transpiler.py)
- [test/python/synthesis/test_multi_controlled_synthesis.py](test/python/synthesis/test_multi_controlled_synthesis.py)
- [test/python/transpiler/test_clifford_t_passmanager.py](test/python/transpiler/test_clifford_t_passmanager.py)
- [test/python/transpiler/test_high_level_synthesis.py](test/python/transpiler/test_high_level_synthesis.py)
- [test/python/transpiler/test_passmanager_config.py](test/python/transpiler/test_passmanager_config.py)
- [test/python/transpiler/test_passmanager_run.py](test/python/transpiler/test_passmanager_run.py)
- [test/python/transpiler/test_preset_passmanagers.py](test/python/transpiler/test_preset_passmanagers.py)

</details>



## Purpose and Scope

This document describes Qiskit's transpiler plugin system, which enables external packages to provide custom implementations for transpiler stages and synthesis methods. The plugin system uses `setuptools` entry points to discover and load plugins at runtime, allowing seamless integration without modifying Qiskit's core code.

For information about the overall transpiler architecture and pipeline, see [Transpiler Architecture and Pipeline](#4.1). For details on specific synthesis and optimization passes, see [Routing and Basis Translation](#4.4).

## Architecture Overview

Qiskit's plugin system consists of two main categories:

1. **Transpiler Stage Plugins**: Provide complete pass managers for the six transpiler stages (`init`, `layout`, `routing`, `translation`, `optimization`, `scheduling`).
2. **Synthesis Plugins**: Provide algorithms to decompose high-level operations (e.g., `Clifford`, `LinearFunction`, `Permutation`) into lower-level gates.

### Plugin Discovery and Loading Mechanism

The system relies on `stevedore` to manage discovery of `entry_points` defined in `pyproject.toml`.

Title: Plugin Architecture and Data Flow
```mermaid
graph TB
    subgraph "Plugin Discovery"
        EntryPoints["setuptools entry_points<br/>pyproject.toml"]
        Stevedore["stevedore<br/>ExtensionManager"]
    end
    
    subgraph "Plugin Managers"
        PMSPM["PassManagerStagePluginManager"]
        HLSPM["HighLevelSynthesisPluginManager"]
        USPM["UnitarySynthesisPluginManager"]
    end
    
    subgraph "Plugin Interfaces"
        PMSPlugin["PassManagerStagePlugin<br/>.pass_manager()"]
        HLSPlugin["HighLevelSynthesisPlugin<br/>.run()"]
        USPlugin["UnitarySynthesisPlugin<br/>.run()"]
    end
    
    subgraph "Built-in Implementations"
        BuiltinStage["DefaultLayoutPassManager<br/>SabreSwapPassManager<br/>BasisTranslatorPassManager<br/>etc."]
        BuiltinSynth["MCXSynthesisDefault<br/>QFTSynthesisFull<br/>CliffordUnitarySynthesis<br/>etc."]
    end
    
    subgraph "External Plugins"
        ExtStage["Custom Stage Plugin"]
        ExtSynth["Custom Synthesis Plugin"]
    end
    
    subgraph "Usage"
        GenPM["generate_preset_pass_manager()"]
        HLS["HighLevelSynthesis pass"]
        US["UnitarySynthesis pass"]
    end
    
    EntryPoints --> Stevedore
    Stevedore --> PMSPM
    Stevedore --> HLSPM
    Stevedore --> USPM
    
    PMSPM --> PMSPlugin
    HLSPM --> HLSPlugin
    USPM --> USPlugin
    
    PMSPlugin --> BuiltinStage
    PMSPlugin --> ExtStage
    HLSPlugin --> BuiltinSynth
    HLSPlugin --> ExtSynth
    USPlugin --> BuiltinSynth
    USPlugin --> ExtSynth
    
    GenPM --> PMSPM
    HLS --> HLSPM
    US --> USPM
```

**Sources:**
- [qiskit/transpiler/preset_passmanagers/plugin.py:1-250]()
- [qiskit/transpiler/passes/synthesis/plugin.py:1-100]()
- [pyproject.toml:90-175]()

## Transpiler Stage Plugins

### PassManagerStagePlugin Interface

Transpiler stage plugins implement the `PassManagerStagePlugin` abstract base class [qiskit/transpiler/preset_passmanagers/plugin.py:47-48](), which defines a `pass_manager()` method that returns a configured `PassManager` for a specific stage.

Title: Stage Plugin Class Hierarchy
```mermaid
graph TB
    subgraph "Plugin Interface"
        PSP["PassManagerStagePlugin<br/>ABC"]
        PM_Method["pass_manager(pass_manager_config,<br/>optimization_level) -> PassManager"]
    end
    
    subgraph "Six Stage Types"
        Init["qiskit.transpiler.init"]
        Layout["qiskit.transpiler.layout"]
        Routing["qiskit.transpiler.routing"]
        Translation["qiskit.transpiler.translation"]
        Optimization["qiskit.transpiler.optimization"]
        Scheduling["qiskit.transpiler.scheduling"]
    end
    
    subgraph "Built-in Implementations"
        DefaultInit["DefaultInitPassManager"]
        TrivialLayout["TrivialLayoutPassManager"]
        DenseLayout["DenseLayoutPassManager"]
        SabreLayout["SabreLayoutPassManager"]
        
        BasicSwap["BasicSwapPassManager"]
        LookaheadSwap["LookaheadSwapPassManager"]
        SabreSwap["SabreSwapPassManager"]
        
        BasisTranslator["BasisTranslatorPassManager"]
        UnitarySynthesis["UnitarySynthesisPassManager"]
        
        OptPass["OptimizationPassManager"]
        
        AlapSched["AlapSchedulingPassManager"]
        AsapSched["AsapSchedulingPassManager"]
    end
    
    PSP --> PM_Method
    
    Init --> DefaultInit
    Layout --> TrivialLayout
    Layout --> DenseLayout
    Layout --> SabreLayout
    Routing --> BasicSwap
    Routing --> LookaheadSwap
    Routing --> SabreSwap
    Translation --> BasisTranslator
    Translation --> UnitarySynthesis
    Optimization --> OptPass
    Scheduling --> AlapSched
    Scheduling --> AsapSched
```

**Sources:**
- [qiskit/transpiler/preset_passmanagers/plugin.py:47-50]()
- [qiskit/transpiler/preset_passmanagers/builtin_plugins.py:85-88]()
- [qiskit/transpiler/preset_passmanagers/builtin_plugins.py:58-60]()

### Stage Plugin Registration

Stage plugins are registered via `setuptools` entry points in `pyproject.toml`. Each stage has a dedicated entry point group:

| Entry Point Group | Stage | Purpose |
|-------------------|-------|---------|
| `qiskit.transpiler.init` | `init` | High-level circuit preparation and unrolling |
| `qiskit.transpiler.layout` | `layout` | Virtual-to-physical qubit mapping |
| `qiskit.transpiler.routing` | `routing` | SWAP insertion for connectivity |
| `qiskit.transpiler.translation` | `translation` | Gate basis conversion |
| `qiskit.transpiler.optimization` | `optimization` | Circuit optimization |
| `qiskit.transpiler.scheduling` | `scheduling` | Instruction timing |

**Sources:**
- [pyproject.toml:147-175]()
- [qiskit/transpiler/preset_passmanagers/plugin.py:169-171]()

### Plugin Discovery and Loading

The `PassManagerStagePluginManager` uses `stevedore` to discover and instantiate plugins [qiskit/transpiler/preset_passmanagers/plugin.py:164-173]().

The manager is used in preset pass manager construction (Levels 0-3):

```python
# Example usage in level_3_pass_manager
plugin_manager = PassManagerStagePluginManager() # [qiskit/transpiler/preset_passmanagers/level3.py:51-51]()
routing_pm = plugin_manager.get_passmanager_stage(
    "routing", routing_method, pass_manager_config, optimization_level=3
) # [qiskit/transpiler/preset_passmanagers/level3.py:64-66]()
```

**Sources:**
- [qiskit/transpiler/preset_passmanagers/plugin.py:164-250]()
- [qiskit/transpiler/preset_passmanagers/level3.py:51-66]()
- [qiskit/transpiler/preset_passmanagers/level2.py:50-65]()
- [qiskit/transpiler/preset_passmanagers/level1.py:47-62]()
- [qiskit/transpiler/preset_passmanagers/level0.py:45-60]()

### PassManagerConfig

The `PassManagerConfig` object passed to plugins contains all configuration needed to construct a pass manager [qiskit/transpiler/passmanager_config.py:35-36](). Key fields include:

| Field | Purpose |
|-------|---------|
| `target` | Backend constraints and instruction properties [qiskit/transpiler/passmanager_config.py:49-49]() |
| `basis_gates` | Target basis gate set [qiskit/transpiler/passmanager_config.py:50-50]() |
| `coupling_map` | Qubit connectivity constraints [qiskit/transpiler/passmanager_config.py:53-53]() |
| `hls_config` | High-level synthesis configuration [qiskit/transpiler/passmanager_config.py:64-64]() |

**Sources:**
- [qiskit/transpiler/passmanager_config.py:35-70]()

## Synthesis Plugins

### High-Level Synthesis Plugin Interface

High-level synthesis plugins implement the `HighLevelSynthesisPlugin` interface [qiskit/transpiler/passes/synthesis/plugin.py:48-49](). The `run()` method decomposes abstract operations into `QuantumCircuit` objects.

Title: High-Level Synthesis Plugin Registry Mapping
```mermaid
graph TB
    subgraph "qiskit.synthesis Entry Points"
        CliffordDef["clifford.default"]
        CliffordAG["clifford.ag"]
        LinDef["linear_function.default"]
        MCXDef["mcx.default"]
        PermDef["permutation.default"]
    end
    
    subgraph "HLS Plugin Classes"
        DSC["DefaultSynthesisClifford"]
        AGC["AGSynthesisClifford"]
        DSLF["DefaultSynthesisLinearFunction"]
        MSD["MCXSynthesisDefault"]
        BSP["BasicSynthesisPermutation"]
    end
    
    CliffordDef -.-> DSC
    CliffordAG -.-> AGC
    LinDef -.-> DSLF
    MCXDef -.-> MSD
    PermDef -.-> BSP
```

**Sources:**
- [qiskit/transpiler/passes/synthesis/plugin.py:48-150]()
- [qiskit/transpiler/passes/synthesis/hls_plugins.py:13-350]()
- [pyproject.toml:97-145]()

### HLSConfig: Configuring Synthesis Methods

The `HLSConfig` class allows users to specify which synthesis methods to use for each operation type [qiskit/transpiler/passes/synthesis/high_level_synthesis.py:46-47](). It supports different selection modes like `sequential` (first successful) or `all` (choose best by evaluation function) [qiskit/transpiler/passes/synthesis/high_level_synthesis.py:84-88]().

**Sources:**
- [qiskit/transpiler/passes/synthesis/high_level_synthesis.py:46-145]()

### HighLevelSynthesis Pass Execution

The `HighLevelSynthesis` pass uses the `HighLevelSynthesisPluginManager` [qiskit/transpiler/passes/synthesis/plugin.py:200-200]() to synthesize operations. While the high-level logic is in Python, the traversal and node replacement are optimized using Rust-accelerated logic in `qiskit._accelerate.high_level_synthesis` [qiskit/transpiler/passes/synthesis/high_level_synthesis.py:200-400]().

**Sources:**
- [qiskit/transpiler/passes/synthesis/high_level_synthesis.py:200-400]()
- [qiskit/transpiler/passes/synthesis/plugin.py:200-250]()

## Unitary Synthesis Plugins

The `UnitarySynthesisPlugin` interface provides a separate system for decomposing arbitrary unitary matrices [qiskit/transpiler/passes/synthesis/plugin.py:152-153]().

**Entry Point Group:** `qiskit.unitary_synthesis` [pyproject.toml:90-90]()

| Method Name | Implementation Class |
|-------------|----------------------|
| `default` | `DefaultUnitarySynthesis` [pyproject.toml:91-91]() |
| `aqc` | `AQCSynthesisPlugin` [pyproject.toml:92-92]() |
| `sk` | `SolovayKitaevSynthesis` [pyproject.toml:93-93]() |
| `clifford` | `CliffordUnitarySynthesis` [pyproject.toml:95-95]() |

**Sources:**
- [pyproject.toml:90-95]()
- [qiskit/transpiler/passes/synthesis/plugin.py:152-350]()

## Using Plugins in Transpilation

Users specify plugins by name when calling `transpile()` [qiskit/compiler/transpiler.py:38-38]().

```python
# Stage plugins specified by string name
transpile(
    circuit,
    backend=backend,
    layout_method="sabre",      # Maps to SabreLayoutPassManager
    routing_method="lookahead", # Maps to LookaheadSwapPassManager
    optimization_level=3
) # [qiskit/compiler/transpiler.py:140-154]()
```

### Backend-Supplied Defaults

Backends can provide their own preferred plugins. `transpile()` checks for `get_scheduling_stage_plugin` or `get_translation_stage_plugin` methods on the backend object [qiskit/compiler/transpiler.py:256-260]().

**Sources:**
- [qiskit/compiler/transpiler.py:140-260]()
- [test/python/transpiler/test_preset_passmanagers.py:65-94]()

---

# Page: Primitives and Execution

# Primitives and Execution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [qiskit/dagcircuit/dagdependency_v2.py](qiskit/dagcircuit/dagdependency_v2.py)
- [qiskit/passmanager/compilation_status.py](qiskit/passmanager/compilation_status.py)
- [qiskit/primitives/__init__.py](qiskit/primitives/__init__.py)
- [qiskit/primitives/backend_estimator_v2.py](qiskit/primitives/backend_estimator_v2.py)
- [qiskit/primitives/backend_sampler_v2.py](qiskit/primitives/backend_sampler_v2.py)
- [qiskit/primitives/base/__init__.py](qiskit/primitives/base/__init__.py)
- [qiskit/primitives/base/base_estimator.py](qiskit/primitives/base/base_estimator.py)
- [qiskit/primitives/base/base_sampler.py](qiskit/primitives/base/base_sampler.py)
- [qiskit/primitives/containers/__init__.py](qiskit/primitives/containers/__init__.py)
- [qiskit/primitives/containers/estimator_pub.py](qiskit/primitives/containers/estimator_pub.py)
- [qiskit/primitives/containers/sampler_pub.py](qiskit/primitives/containers/sampler_pub.py)
- [qiskit/primitives/statevector_estimator.py](qiskit/primitives/statevector_estimator.py)
- [qiskit/primitives/statevector_sampler.py](qiskit/primitives/statevector_sampler.py)
- [qiskit/primitives/utils.py](qiskit/primitives/utils.py)
- [qiskit/providers/__init__.py](qiskit/providers/__init__.py)
- [qiskit/providers/backend.py](qiskit/providers/backend.py)
- [qiskit/providers/basic_provider/basic_simulator.py](qiskit/providers/basic_provider/basic_simulator.py)
- [qiskit/providers/exceptions.py](qiskit/providers/exceptions.py)
- [qiskit/providers/job.py](qiskit/providers/job.py)
- [qiskit/providers/jobstatus.py](qiskit/providers/jobstatus.py)
- [qiskit/providers/options.py](qiskit/providers/options.py)
- [qiskit/providers/providerutils.py](qiskit/providers/providerutils.py)
- [qiskit/version.py](qiskit/version.py)
- [test/python/primitives/containers/test_estimator_pub.py](test/python/primitives/containers/test_estimator_pub.py)
- [test/python/primitives/containers/test_sampler_pub.py](test/python/primitives/containers/test_sampler_pub.py)
- [test/python/primitives/test_backend_estimator_v2.py](test/python/primitives/test_backend_estimator_v2.py)
- [test/python/primitives/test_backend_sampler_v2.py](test/python/primitives/test_backend_sampler_v2.py)
- [test/python/primitives/test_statevector_estimator.py](test/python/primitives/test_statevector_estimator.py)
- [test/python/primitives/test_statevector_sampler.py](test/python/primitives/test_statevector_sampler.py)
- [test/python/providers/basic_provider/__init__.py](test/python/providers/basic_provider/__init__.py)
- [test/python/providers/basic_provider/test_basic_simulator.py](test/python/providers/basic_provider/test_basic_simulator.py)
- [test/python/providers/test_backend_v2.py](test/python/providers/test_backend_v2.py)
- [test/python/providers/test_options.py](test/python/providers/test_options.py)

</details>



## Purpose and Scope

This document describes Qiskit's execution model for running quantum circuits on quantum hardware or simulators. It covers the high-level **primitive** interfaces (`Sampler` and `Estimator`) used for circuit execution, and explains how they relate to the lower-level `Backend` abstraction. For detailed information about the primitive implementations and their Rust-accelerated computation routines, see [Sampler and Estimator](#5.1). For information about hardware abstraction and provider interfaces, see [Backend Interface](#5.2).

## Execution Model Overview

Qiskit provides two levels of abstraction for executing quantum circuits:

**High-level Primitives** provide task-oriented interfaces:
- **Sampler**: Executes circuits and returns samples of measurement outcomes (bitstrings). The V2 interface is defined by `BaseSamplerV2` [qiskit/primitives/base/base_sampler.py:35-57]().
- **Estimator**: Computes expectation values of observables for given circuits. The V2 interface is defined by `BaseEstimatorV2` [qiskit/primitives/base/base_estimator.py:41-70]().

**Low-level Backend Interface** provides direct hardware access:
- **BackendV2**: Abstract interface implemented by hardware providers for vendor-specific execution [qiskit/providers/backend.py:38-78]().

The primitive approach is recommended because it allows runtime services to apply optimizations (error suppression, error mitigation) transparently. The backend interface offers more control but requires manual handling of these concerns.

Sources: [qiskit/primitives/__init__.py:20-39](), [qiskit/providers/__init__.py:120-145](), [qiskit/primitives/base/base_sampler.py:35-57](), [qiskit/primitives/base/base_estimator.py:41-70]()

## Primitive and Backend Execution Flow

```mermaid
graph TB
    subgraph "User Code Space"
        QC["QuantumCircuit<br/>(qiskit.circuit.QuantumCircuit)"]
        Obs["ObservablesArrayLike<br/>(Pauli, SparsePauliOp, str)"]
        Params["BindingsArrayLike<br/>(parameter values)"]
    end
    
    subgraph "Primitive Interface Space"
        BSV2["BaseSamplerV2<br/>(qiskit.primitives.base.base_sampler)"]
        BEV2["BaseEstimatorV2<br/>(qiskit.primitives.base.base_estimator)"]
        PUB["Primitive Unified Bloc (PUB)<br/>(SamplerPub / EstimatorPub)"]
    end
    
    subgraph "Execution Entities"
        SVS["StatevectorSampler<br/>(qiskit.primitives.statevector_sampler)"]
        SVE["StatevectorEstimator<br/>(qiskit.primitives.statevector_estimator)"]
        BSV2_Impl["BackendSamplerV2<br/>(qiskit.primitives.backend_sampler_v2)"]
    end
    
    subgraph "Hardware Abstraction"
        BV2["BackendV2<br/>(qiskit.providers.backend)"]
        Targ["Target<br/>(qiskit.transpiler.target)"]
        Job["JobV1<br/>(qiskit.providers.job)"]
    end
    
    QC --> PUB
    Obs --> PUB
    Params --> PUB
    
    PUB -- "run(pubs)" --> BSV2
    PUB -- "run(pubs)" --> BEV2
    
    BSV2 -. "implemented by" .-> SVS
    BSV2 -. "implemented by" .-> BSV2_Impl
    BEV2 -. "implemented by" .-> SVE
    
    BSV2_Impl -- "calls .run()" --> BV2
    BV2 -- "returns" --> Job
    BV2 -- "exposes" --> Targ
```

**Figure 1: Execution Model Layers**

This diagram bridges user-level objects to the internal execution entities. Circuits and data are bundled into **Primitive Unified Blocs (PUBs)** [qiskit/primitives/__init__.py:47-58](). These are then processed by implementations of `BaseSamplerV2` or `BaseEstimatorV2`. Reference implementations like `StatevectorSampler` perform local simulation, while `BackendSamplerV2` wraps a `BackendV2` instance to execute on specific hardware or simulators [qiskit/primitives/backend_sampler_v2.py:1-50]().

Sources: [qiskit/primitives/__init__.py:20-71](), [qiskit/primitives/base/base_sampler.py:35-74](), [qiskit/primitives/base/base_estimator.py:41-93](), [qiskit/providers/backend.py:38-78](), [qiskit/primitives/statevector_sampler.py:51-134]()

## Primitive Interfaces and Implementations

### Interface Contracts

The `BaseSamplerV2` and `BaseEstimatorV2` abstract base classes define the contracts for primitive implementations.

| Primitive | Input | Output | Purpose |
|-----------|-------|--------|---------|
| `BaseSamplerV2` | `Iterable[SamplerPubLike]` | `BasePrimitiveJob[PrimitiveResult[SamplerPubResult]]` | Sampling measurement outcomes [qiskit/primitives/base/base_sampler.py:59-74]() |
| `BaseEstimatorV2` | `Iterable[EstimatorPubLike]` | `BasePrimitiveJob[PrimitiveResult[PubResult]]` | Computing observable expectation values [qiskit/primitives/base/base_estimator.py:78-93]() |

Both primitives accept **Pub** objects that package circuits with their parameter bindings and execution options. This allows batching multiple related executions in a single job.

For details, see [Sampler and Estimator](#5.1).

Sources: [qiskit/primitives/base/base_sampler.py:35-74](), [qiskit/primitives/base/base_estimator.py:41-93]()

### Reference Implementations

Qiskit provides statevector-based reference implementations for local simulation:

- **`StatevectorSampler`**: Simulates perfect measurement by computing the statevector and sampling from the resulting probability distribution [qiskit/primitives/statevector_sampler.py:51-134]().
- **`StatevectorEstimator`**: Computes expectation values from the statevector. It can be exact or stochastic (if noise is added via precision) [qiskit/primitives/statevector_estimator.py:31-112]().

Sources: [qiskit/primitives/statevector_sampler.py:51-134](), [qiskit/primitives/statevector_estimator.py:31-112]()

## Expectation Value Computation Pipeline

The `Estimator` primitive computes expectation values of observables. Qiskit provides highly optimized implementations for this computation, utilizing Rust for performance-critical math.

```mermaid
graph TD
    subgraph "Python Orchestration"
        SVE_run["StatevectorEstimator._run_pub()<br/>qiskit.primitives.statevector_estimator"]
        SVC_gen["_statevector_from_circuit()<br/>qiskit.primitives.utils"]
    end
    
    subgraph "Rust Acceleration (qiskit._accelerate)"
        P_EV["pauli_exp_val.rs"]
        EV_NoX["expval_pauli_no_x()<br/>(Diagonal Z/I)"]
        EV_WithX["expval_pauli_with_x()<br/>(Off-diagonal X/Y)"]
    end
    
    subgraph "Low-Level Optimization"
        SIMD["pulp SIMD<br/>(AVX/NEON)"]
        Rayon["Rayon<br/>(Parallel Iteration)"]
    end
    
    SVE_run -- "generates SV" --> SVC_gen
    SVE_run -- "dispatches to Rust" --> P_EV
    P_EV -- "diagonal" --> EV_NoX
    P_EV -- "non-diagonal" --> EV_WithX
    EV_NoX --> SIMD
    EV_WithX --> SIMD
    EV_NoX --> Rayon
    EV_WithX --> Rayon
```

**Figure 2: Expectation Value Computation Path**

The `StatevectorEstimator` uses `_statevector_from_circuit` to evolve a statevector [qiskit/primitives/utils.py:23-40](). The resulting amplitudes are passed to Rust routines in `pauli_exp_val.rs` which use SIMD (via the `pulp` crate) and multi-threading (via `rayon`) to compute `⟨ψ|O|ψ⟩` efficiently [crates/accelerate/src/pauli_exp_val.rs:26-123]().

Sources: [qiskit/primitives/statevector_estimator.py:150-175](), [qiskit/primitives/utils.py:23-40](), [crates/accelerate/src/pauli_exp_val.rs:26-123]()

## Backend Interface

The `BackendV2` class is the primary interface for hardware providers [qiskit/providers/backend.py:38-78](). It provides:

- **Target**: A `Target` object describing the backend's qubits, gates, and their properties (errors, durations) [qiskit/providers/backend.py:149-153]().
- **Run Method**: A `run()` method that accepts `QuantumCircuit` objects and returns a `Job` [qiskit/providers/backend.py:182-200]().
- **Options**: A way to configure runtime parameters like `shots` [qiskit/providers/backend.py:48-52]().

For details, see [Backend Interface](#5.2).

Sources: [qiskit/providers/backend.py:38-200](), [qiskit/providers/__init__.py:120-145]()

## Performance Optimizations

### SIMD and Parallelism
The Rust-based expectation value routines use a `PARALLEL_THRESHOLD` (typically 19 qubits) to decide when to invoke multi-threaded computation via `rayon` [crates/accelerate/src/pauli_exp_val.rs:24](). SIMD acceleration is applied to the summation of probabilities or cross-terms using the `fast_sum_with_simd` helper [crates/accelerate/src/pauli_exp_val.rs:26-34]().

### Circuit Binding
To avoid expensive deep copies during execution, the `bound_circuit_to_instruction` utility is used to wrap a `QuantumCircuit` (with all parameters already bound) into an `Instruction` object [qiskit/primitives/utils.py:43-72]().

Sources: [crates/accelerate/src/pauli_exp_val.rs:24-64](), [qiskit/primitives/utils.py:43-72]()

---

# Page: Sampler and Estimator

# Sampler and Estimator

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [qiskit/primitives/__init__.py](qiskit/primitives/__init__.py)
- [qiskit/primitives/backend_estimator_v2.py](qiskit/primitives/backend_estimator_v2.py)
- [qiskit/primitives/backend_sampler_v2.py](qiskit/primitives/backend_sampler_v2.py)
- [qiskit/primitives/base/__init__.py](qiskit/primitives/base/__init__.py)
- [qiskit/primitives/base/base_estimator.py](qiskit/primitives/base/base_estimator.py)
- [qiskit/primitives/base/base_sampler.py](qiskit/primitives/base/base_sampler.py)
- [qiskit/primitives/containers/__init__.py](qiskit/primitives/containers/__init__.py)
- [qiskit/primitives/containers/bindings_array.py](qiskit/primitives/containers/bindings_array.py)
- [qiskit/primitives/containers/bit_array.py](qiskit/primitives/containers/bit_array.py)
- [qiskit/primitives/containers/estimator_pub.py](qiskit/primitives/containers/estimator_pub.py)
- [qiskit/primitives/containers/observables_array.py](qiskit/primitives/containers/observables_array.py)
- [qiskit/primitives/containers/primitive_result.py](qiskit/primitives/containers/primitive_result.py)
- [qiskit/primitives/containers/pub_result.py](qiskit/primitives/containers/pub_result.py)
- [qiskit/primitives/containers/sampler_pub.py](qiskit/primitives/containers/sampler_pub.py)
- [qiskit/primitives/containers/sampler_pub_result.py](qiskit/primitives/containers/sampler_pub_result.py)
- [qiskit/primitives/statevector_estimator.py](qiskit/primitives/statevector_estimator.py)
- [qiskit/primitives/statevector_sampler.py](qiskit/primitives/statevector_sampler.py)
- [qiskit/primitives/utils.py](qiskit/primitives/utils.py)
- [qiskit/qasm2/export.py](qiskit/qasm2/export.py)
- [qiskit/result/__init__.py](qiskit/result/__init__.py)
- [qiskit/result/counts.py](qiskit/result/counts.py)
- [qiskit/result/distributions/__init__.py](qiskit/result/distributions/__init__.py)
- [qiskit/result/models.py](qiskit/result/models.py)
- [qiskit/result/postprocess.py](qiskit/result/postprocess.py)
- [qiskit/result/result.py](qiskit/result/result.py)
- [qiskit/result/utils.py](qiskit/result/utils.py)
- [test/python/primitives/containers/test_bindings_array.py](test/python/primitives/containers/test_bindings_array.py)
- [test/python/primitives/containers/test_bit_array.py](test/python/primitives/containers/test_bit_array.py)
- [test/python/primitives/containers/test_estimator_pub.py](test/python/primitives/containers/test_estimator_pub.py)
- [test/python/primitives/containers/test_observables_array.py](test/python/primitives/containers/test_observables_array.py)
- [test/python/primitives/containers/test_primitive_result.py](test/python/primitives/containers/test_primitive_result.py)
- [test/python/primitives/containers/test_sampler_pub.py](test/python/primitives/containers/test_sampler_pub.py)
- [test/python/primitives/test_backend_estimator_v2.py](test/python/primitives/test_backend_estimator_v2.py)
- [test/python/primitives/test_backend_sampler_v2.py](test/python/primitives/test_backend_sampler_v2.py)
- [test/python/primitives/test_statevector_estimator.py](test/python/primitives/test_statevector_estimator.py)
- [test/python/primitives/test_statevector_sampler.py](test/python/primitives/test_statevector_sampler.py)
- [test/python/result/__init__.py](test/python/result/__init__.py)
- [test/python/result/test_counts.py](test/python/result/test_counts.py)
- [test/python/result/test_result.py](test/python/result/test_result.py)

</details>



## Purpose and Scope

This document describes the **primitives** interface in Qiskit, specifically the `Sampler` and `Estimator` primitives which provide standardized methods for executing quantum circuits and extracting classical information. The Sampler primitive is used to sample measurement outcomes from quantum circuits, while the Estimator primitive computes expectation values of observables. This page focuses on the abstract interfaces, reference implementations, and the data containers that support these primitives.

For information about the backend abstraction layer that primitives may use, see [Backend Interface](#5.2). For details on circuit construction and representation, see [QuantumCircuit and Instructions](#3.1).

## Primitives Abstraction Layer

Qiskit primitives define two fundamental computational patterns for quantum circuits:

1.  **Sampler**: Execute circuits with measurements and return samples from classical output registers [qiskit/primitives/__init__.py:25-27]().
2.  **Estimator**: Execute circuits and observables to estimate expectation values [qiskit/primitives/__init__.py:27-29]().

The primitives abstraction separates the *what* (the computation to perform) from the *how* (the execution strategy, including error mitigation and hardware-specific compilation).

### Primitive Architecture

```mermaid
graph TB
    subgraph "User Code"
        UserCircuit["QuantumCircuit"]
        UserObservable["SparsePauliOp / SparseObservable"]
        UserParams["BindingsArray / parameter_values"]
    end
    
    subgraph "Primitive Interfaces"
        BaseSamplerV2["BaseSamplerV2<br/>(abstract interface)"]
        BaseEstimatorV2["BaseEstimatorV2<br/>(abstract interface)"]
    end
    
    subgraph "Reference Implementations"
        StatevectorSampler["StatevectorSampler<br/>(local simulation)"]
        StatevectorEstimator["StatevectorEstimator<br/>(local simulation)"]
    end
    
    subgraph "Data Containers"
        PUB["Primitive Unified Bloc (PUB)"]
        BindingsArray["BindingsArray"]
        ObservablesArray["ObservablesArray"]
        BitArray["BitArray"]
    end
    
    UserCircuit --> PUB
    UserObservable --> PUB
    UserParams --> BindingsArray
    
    PUB --> BaseSamplerV2
    PUB --> BaseEstimatorV2
    
    BaseSamplerV2 -.implements.-> StatevectorSampler
    BaseEstimatorV2 -.implements.-> StatevectorEstimator
    
    StatevectorSampler --> BitArray
    StatevectorEstimator --> PubResult
```

Sources: [qiskit/primitives/__init__.py:20-38](), [qiskit/primitives/base/base_sampler.py:35-57](), [qiskit/primitives/base/base_estimator.py:41-70]()

## Sampler Primitive

The Sampler primitive executes quantum circuits and returns samples of the classical output registers. It is used when the goal is to obtain the measurement distribution of a circuit.

### Sampler Interface (V2)

The abstract `BaseSamplerV2` [qiskit/primitives/base/base_sampler.py:35]() interface specifies:

*   **Input**: A list of "pubs" (Primitive Unified Blocs). A sampler pub is a tuple containing:
    *   A single `QuantumCircuit`, possibly parameterized [qiskit/primitives/base/base_sampler.py:45]().
    *   A collection of parameter value sets to bind the circuit against [qiskit/primitives/base/base_sampler.py:47]().
    *   Optionally, the number of shots to sample [qiskit/primitives/base/base_sampler.py:49]().
*   **Output**: A `BasePrimitiveJob` [qiskit/primitives/base/base_sampler.py:62]() that yields a `PrimitiveResult` containing `SamplerPubResult` [qiskit/primitives/base/base_sampler.py:62]() for each pub.

### Reference Implementation: StatevectorSampler

The `StatevectorSampler` [qiskit/primitives/statevector_sampler.py:23]() provides a local simulation-based implementation. It simulates the circuit to obtain the statevector and then samples from the resulting probability distribution.

```mermaid
graph LR
    Input["SamplerPub"]
    Sampler["StatevectorSampler.run()"]
    Binding["Parameter Binding"]
    Simulation["Statevector simulation"]
    BitGen["BitArray generation"]
    Output["SamplerPubResult"]
    
    Input --> Sampler
    Sampler --> Binding
    Binding --> Simulation
    Simulation --> BitGen
    BitGen --> Output
```

Sources: [qiskit/primitives/statevector_sampler.py:23](), [qiskit/primitives/__init__.py:141-172]()

## Estimator Primitive

The Estimator primitive computes expectation values for provided quantum circuit and observable combinations.

### Estimator Interface (V2)

The abstract `BaseEstimatorV2` [qiskit/primitives/base/base_estimator.py:41]() interface specifies:

*   **Input**: A list of "pubs". An estimator pub is a tuple containing:
    *   A single `QuantumCircuit`, possibly parameterized [qiskit/primitives/base/base_estimator.py:53-54]().
    *   One or more observables (specified as `ObservablesArrayLike`) [qiskit/primitives/base/base_estimator.py:56-58]().
    *   A collection of parameter value sets to bind the circuit against [qiskit/primitives/base/base_estimator.py:60]().
    *   Optionally, the estimation precision [qiskit/primitives/base/base_estimator.py:62]().
*   **Output**: A `BasePrimitiveJob` [qiskit/primitives/base/base_estimator.py:81]() that yields a `PrimitiveResult` containing `PubResult` [qiskit/primitives/base/base_estimator.py:81]() for each pub.

### Estimator Computation Flow

```mermaid
graph TB
    Circuit["QuantumCircuit"]
    Observable["ObservablesArray"]
    Params["BindingsArray"]
    
    subgraph "StatevectorEstimator"
        BoundCircuit["Bind parameters"]
        Simulate["_statevector_from_circuit"]
        ExpVal["Expectation value calculation"]
    end
    
    Circuit --> BoundCircuit
    Params --> BoundCircuit
    BoundCircuit --> Simulate
    Observable --> ExpVal
    Simulate --> ExpVal
    ExpVal --> Result["Expectation value array"]
```

Sources: [qiskit/primitives/statevector_estimator.py:23](), [qiskit/primitives/utils.py:23-40]()

## Core Data Containers

Primitives utilize specialized containers to handle multi-dimensional arrays of circuits, observables, and results.

### BindingsArray

The `BindingsArray` [qiskit/primitives/containers/bindings_array.py:55]() stores parameter binding value sets for a `QuantumCircuit`. It allows for N-dimensional sweeps over parameter values.

*   **Storage**: A dictionary of arrays attached to parameters, `{params_0: values_0, ...}` [qiskit/primitives/containers/bindings_array.py:63-64]().
*   **Broadcasting**: Leading dimensions represent the array shape of the bindings, while the last dimension indexes the circuit parameters [qiskit/primitives/containers/bindings_array.py:64-68]().

### ObservablesArray

The `ObservablesArray` [qiskit/primitives/containers/observables_array.py:50]() is an ND-array of Hermitian observables. It coerces various inputs (strings, Paulis, `SparsePauliOp`) into a unified internal format using `SparseObservable` [qiskit/primitives/containers/observables_array.py:86]().

*   **Validation**: Ensures all observables in the array have the same number of qubits [qiskit/primitives/containers/observables_array.py:88-93]().
*   **Coercion**: Supports `ObservableLike` inputs such as `str`, `Pauli`, `SparsePauliOp`, or `Mapping[str, float]` [qiskit/primitives/containers/observables_array.py:42]().

### BitArray

The `BitArray` [qiskit/primitives/containers/bit_array.py:57]() stores an array of bit values from circuit sampling.

*   **Data Layout**: A single contiguous block of `uint8` data [qiskit/primitives/containers/bit_array.py:60-61](). The last axis is over packed bits, the second last axis is over shots, and preceding axes correspond to the pub shape [qiskit/primitives/containers/bit_array.py:61-63]().
*   **Bitwise Operations**: Supports `&`, `|`, `^`, and `~` operators between `BitArray` instances [qiskit/primitives/containers/bit_array.py:73-75]().
*   **Methods**: Provides `get_counts()`, `get_bitstrings()`, and `to_bool_array()` for post-processing [qiskit/primitives/containers/bit_array.py:66-71]().

Sources: [qiskit/primitives/containers/bindings_array.py:55-90](), [qiskit/primitives/containers/observables_array.py:50-94](), [qiskit/primitives/containers/bit_array.py:57-82]()

## Acceleration Layer

Qiskit uses Rust-accelerated implementations for performance-critical result processing and expectation value calculations.

### Marginalization Acceleration

The `marginal_counts` and `marginal_memory` functions in `qiskit.result.utils` utilize the `_accelerate` extension module.

*   **`marginal_memory`**: Marginalizes shot memory using a multithreaded Rust implementation [qiskit/result/utils.py:128-142](). It supports memory levels 0, 1, and 2 [qiskit/result/utils.py:144-146]().
*   **Threading**: The Rust backend uses a thread pool (via `rayon`) controlled by the `RAYON_NUM_THREADS` environment variable [qiskit/result/utils.py:138-141]().

### Sampled Expectation Values

Expectation values can be computed from sampled data using `sampled_expectation_value` [qiskit/result/postprocess.py:29]().

```python
from qiskit.result import sampled_expectation_value
# Computes ⟨ψ|O|ψ⟩ from counts and a diagonal observable
expval = sampled_expectation_value(counts, observable)
```

The implementation requires the observable to be diagonal in the computational basis [qiskit/result/postprocess.py:29]().

Sources: [qiskit/result/utils.py:30](), [qiskit/result/utils.py:128-162](), [qiskit/result/postprocess.py:29]()

## Usage Example: Sampler and Estimator V2

```python
from qiskit.primitives import StatevectorSampler, StatevectorEstimator
from qiskit.circuit.library import RealAmplitudes
from qiskit.quantum_info import SparsePauliOp

# 1. Setup Circuits and Observables
pqc = RealAmplitudes(num_qubits=2, reps=2)
pqc.measure_all()
obs = SparsePauliOp.from_list([("ZZ", 1.0), ("IZ", 2.0)])
theta = [0.1, 0.2, 0.3, 0.4, 0.5, 0.6]

# 2. Run Sampler
sampler = StatevectorSampler()
# PUB format: (circuit, parameter_values, shots)
job_s = sampler.run([(pqc, [theta])], shots=1024)
result_s = job_s.result()
# Access BitArray
pub_res_s = result_s[0]
counts = pub_res_s.data.meas.get_counts()

# 3. Run Estimator
estimator = StatevectorEstimator()
# PUB format: (circuit, observables, parameter_values, precision)
job_e = estimator.run([(pqc, obs, [theta])])
result_e = job_e.result()
# Access expectation values
expval = result_e[0].data.evs
```

Sources: [qiskit/primitives/__init__.py:79-113](), [qiskit/primitives/__init__.py:141-172]()

---

# Page: Backend Interface

# Backend Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/cext/src/pointers.rs](crates/cext/src/pointers.rs)
- [crates/cext/src/py.rs](crates/cext/src/py.rs)
- [crates/cext/src/sparse_observable.rs](crates/cext/src/sparse_observable.rs)
- [crates/cext/src/transpiler/target.rs](crates/cext/src/transpiler/target.rs)
- [crates/providers/Cargo.toml](crates/providers/Cargo.toml)
- [crates/providers/README.md](crates/providers/README.md)
- [crates/providers/src/data_tree.rs](crates/providers/src/data_tree.rs)
- [crates/providers/src/lib.rs](crates/providers/src/lib.rs)
- [crates/providers/src/program_node.rs](crates/providers/src/program_node.rs)
- [crates/providers/src/store.rs](crates/providers/src/store.rs)
- [crates/providers/src/tensor.rs](crates/providers/src/tensor.rs)
- [crates/transpiler/src/target/mod.rs](crates/transpiler/src/target/mod.rs)
- [docs/cdoc/qk-circuit.rst](docs/cdoc/qk-circuit.rst)
- [docs/cdoc/qk-classical-register.rst](docs/cdoc/qk-classical-register.rst)
- [docs/cdoc/qk-complex64.rst](docs/cdoc/qk-complex64.rst)
- [docs/cdoc/qk-obs.rst](docs/cdoc/qk-obs.rst)
- [docs/cdoc/qk-quantum-register.rst](docs/cdoc/qk-quantum-register.rst)
- [docs/cdoc/qk-target-entry.rst](docs/cdoc/qk-target-entry.rst)
- [docs/cdoc/qk-target.rst](docs/cdoc/qk-target.rst)
- [qiskit/dagcircuit/dagdependency_v2.py](qiskit/dagcircuit/dagdependency_v2.py)
- [qiskit/passmanager/compilation_status.py](qiskit/passmanager/compilation_status.py)
- [qiskit/providers/__init__.py](qiskit/providers/__init__.py)
- [qiskit/providers/backend.py](qiskit/providers/backend.py)
- [qiskit/providers/basic_provider/basic_simulator.py](qiskit/providers/basic_provider/basic_simulator.py)
- [qiskit/providers/exceptions.py](qiskit/providers/exceptions.py)
- [qiskit/providers/job.py](qiskit/providers/job.py)
- [qiskit/providers/jobstatus.py](qiskit/providers/jobstatus.py)
- [qiskit/providers/options.py](qiskit/providers/options.py)
- [qiskit/providers/providerutils.py](qiskit/providers/providerutils.py)
- [qiskit/transpiler/passes/layout/apply_layout.py](qiskit/transpiler/passes/layout/apply_layout.py)
- [qiskit/transpiler/passes/layout/dense_layout.py](qiskit/transpiler/passes/layout/dense_layout.py)
- [qiskit/transpiler/passes/layout/disjoint_utils.py](qiskit/transpiler/passes/layout/disjoint_utils.py)
- [qiskit/transpiler/target.py](qiskit/transpiler/target.py)
- [qiskit/version.py](qiskit/version.py)
- [test/c/test_sparse_observable.c](test/c/test_sparse_observable.c)
- [test/c/test_target.c](test/c/test_target.c)
- [test/python/providers/basic_provider/__init__.py](test/python/providers/basic_provider/__init__.py)
- [test/python/providers/basic_provider/test_basic_simulator.py](test/python/providers/basic_provider/test_basic_simulator.py)
- [test/python/providers/test_backend_v2.py](test/python/providers/test_backend_v2.py)
- [test/python/providers/test_options.py](test/python/providers/test_options.py)
- [test/python/transpiler/test_apply_layout.py](test/python/transpiler/test_apply_layout.py)
- [test/python/transpiler/test_dense_layout.py](test/python/transpiler/test_dense_layout.py)
- [test/python/transpiler/test_target.py](test/python/transpiler/test_target.py)
- [test/python/transpiler/test_trivial_layout.py](test/python/transpiler/test_trivial_layout.py)

</details>



## Purpose and Scope

This document describes Qiskit's backend abstraction layer, which provides a vendor-neutral interface for executing quantum circuits on hardware and simulators. The `BackendV2` class defines the contract that hardware providers implement to integrate with Qiskit. The `Target` object specifies the capabilities and constraints of quantum hardware, including supported gates, qubit connectivity, and timing information.

For information about high-level execution using runtime-optimized primitives, see [Sampler and Estimator](#5.1). This page focuses on the lower-level backend abstraction that primitives and direct execution use.

**Sources:** [qiskit/providers/__init__.py:13-16](), [qiskit/providers/backend.py:14-15]()

---

## Backend Architecture Overview

The backend system follows a provider-backend-target pattern where providers supply backends that describe their hardware capabilities through `Target` objects.

Title: Backend Architecture Overview
```mermaid
graph TB
    subgraph "UserCodeSpace"
        QC["QuantumCircuit"]
        Primitives["Sampler/Estimator<br/>(BaseSamplerV2/BaseEstimatorV2)"]
        DirectRun["BackendV2.run()"]
    end
    
    subgraph "CodeEntitySpace (qiskit.providers)"
        BackendV2["BackendV2<br/>(abstract base class)"]
        TargetEntity["Target<br/>(qiskit.transpiler.Target)"]
        CouplingMapEntity["CouplingMap<br/>(qiskit.transpiler.CouplingMap)"]
        InstProps["InstructionProperties<br/>(qiskit.transpiler.InstructionProperties)"]
    end
    
    subgraph "ProviderImplementations"
        IBMBackend["IBM Quantum Backend<br/>(qiskit-ibm-runtime)"]
        GenericV2["GenericBackendV2<br/>(qiskit.providers.fake_provider)"]
        BasicSim["BasicSimulator<br/>(qiskit.providers.basic_provider)"]
    end
    
    subgraph "TranspilerIntegration"
        TranspileFunc["transpile(circuits, backend=...)"]
        TargetConfig["extracts Target<br/>for optimization"]
    end
    
    QC --> Primitives
    QC --> DirectRun
    Primitives --> BackendV2
    DirectRun --> BackendV2
    
    BackendV2 --> TargetEntity
    TargetEntity --> CouplingMapEntity
    TargetEntity --> InstProps
    
    GenericV2 -.implements.-> BackendV2
    BasicSim -.implements.-> BackendV2
    IBMBackend -.implements.-> BackendV2
    
    QC --> TranspileFunc
    TranspileFunc --> TargetConfig
    TargetConfig --> TargetEntity
```

**Sources:** [qiskit/providers/__init__.py:126-130](), [qiskit/providers/backend.py:38-40](), [qiskit/providers/basic_provider/basic_simulator.py:70-71]()

---

## BackendV2 Abstract Interface

The `BackendV2` class in `qiskit.providers.backend` defines the standard interface that all backend implementations must provide. It serves as the contract between Qiskit's execution layer and hardware providers. [qiskit/providers/backend.py:38-40]()

### Core Methods and Properties

| Method / Property | Purpose | Return Type |
|--------|---------|-------------|
| `run(circuits, **options)` | Execute one or more circuits on the backend | `Job` object |
| `target` | Property exposing the hardware capabilities | `Target` |
| `max_circuits` | Maximum number of circuits that can be run in a single job | `int` or `None` |
| `num_qubits` | Return the number of qubits the backend has | `int` |
| `coupling_map` | Return the connectivity of the backend | `CouplingMap` |
| `instruction_durations` | Return timing information for gates | `InstructionDurations` |

### Execution Flow

Title: Execution Flow from Circuit to Result
```mermaid
sequenceDiagram
    participant User
    participant QuantumCircuit
    participant BackendV2
    participant JobV1
    
    User->>QuantumCircuit: create circuit
    User->>BackendV2: run([circuit], shots=1024)
    BackendV2->>BackendV2: validate options (set_options)
    BackendV2-->>JobV1: return Job object
    User->>JobV1: result()
    Note over JobV1: polls hardware/simulator
    JobV1-->>User: return Result object
```

**Sources:** [qiskit/providers/backend.py:148-154](), [qiskit/providers/backend.py:156-158](), [qiskit/providers/backend.py:161-165](), [qiskit/providers/backend.py:173-174](), [qiskit/providers/backend.py:113-119]()

---

## Target Object

The `Target` class encapsulates all hardware-specific information needed by the transpiler. It is implemented as a Python wrapper around a high-performance Rust core `BaseTarget`. [qiskit/transpiler/target.py:87-88](), [crates/transpiler/src/target/mod.rs:216-217]()

### Target Structure and Data Flow

Title: Target Data Mapping (Python to Rust)
```mermaid
graph LR
    subgraph "PythonSpace (qiskit.transpiler.target)"
        PyTarget["Target"]
        PyProps["InstructionProperties"]
    end
    
    subgraph "RustSpace (qiskit._accelerate.target)"
        BaseTarget["BaseTarget (struct Target)"]
        BaseProps["BaseInstructionProperties (struct InstructionProperties)"]
        TargetProps["struct TargetProperties"]
    end
    
    PyTarget --"inherits"--> BaseTarget
    PyProps --"inherits"--> BaseProps
    
    BaseTarget --"contains"--> TargetProps
    TargetProps --"holds"--> BaseProps
    TargetProps --"holds"--> Qargs["Qargs (SmallVec)"]
```

### Target Capabilities

The `Target` object maintains a mapping of instruction names to `TargetOperation` instances and their associated `InstructionProperties` across specific `Qargs` (qubit arguments). [crates/transpiler/src/target/mod.rs:187-194]()

*   **InstructionProperties**: Stores `duration` (in seconds) and `error` rate. [qiskit/transpiler/target.py:49-57]()
*   **Angle Bounds**: Specifies inclusive lower and upper bounds for gate parameters. [qiskit/transpiler/target.py:160-165]()
*   **Connectivity**: Derived from the `Target` via `build_coupling_map()`. [qiskit/providers/backend.py:164-165]()

**Sources:** [qiskit/transpiler/target.py:87-88](), [crates/transpiler/src/target/mod.rs:187-194](), [qiskit/transpiler/target.py:49-57](), [qiskit/transpiler/target.py:160-165]()

---

## Hardware Capabilities Specification

### Qubit Connectivity and CouplingMap
The connectivity is represented by a `CouplingMap`, which is a directed graph of physical qubits. [qiskit/providers/backend.py:161-165]()

### Basis Gates
The native gate set is defined within the `Target`. For example, `BasicSimulator` supports a wide variety of standard gates by mapping them from the standard gate library. [qiskit/providers/basic_provider/basic_simulator.py:151-205]()

| Backend | Typical Basis Gates | Source |
|---------|---------------------|--------|
| `BasicSimulator` | `ccx`, `cx`, `h`, `id`, `measure`, `rx`, `ry`, `rz`, `sx`, `x`, `y`, `z` | [qiskit/providers/basic_provider/basic_simulator.py:151-205]() |
| `GenericBackendV2` | Configurable (e.g., `rx`, `u`, `cx`) | [test/python/providers/test_backend_v2.py:41-45]() |

---

## Provider Package Structure

Providers act as factories for backends. A `Provider` implementation handles authentication and discovery of available `BackendV2` instances. [qiskit/providers/__init__.py:153-158]()

### Writing a New Backend
To integrate a new hardware or simulator:
1.  Implement a `BackendV2` subclass. [qiskit/providers/__init__.py:138-139]()
2.  Define a `Target` and populate it with instructions using `add_instruction()`. [qiskit/transpiler/target.py:116-121]()
3.  Implement the `run()` method to return a `JobV1` object. [qiskit/providers/backend.py:74-75]()

**Sources:** [qiskit/providers/__init__.py:126-130](), [qiskit/providers/__init__.py:153-158]()

---

## Transpiler Integration

The transpiler heavily relies on the `Target` to guide optimization stages.

| Stage | Target Dependency | Code Reference |
|-------|-------------------|----------------|
| **Layout/Routing** | `target.build_coupling_map()` | [qiskit/providers/backend.py:164-165]() |
| **Translation** | `target.operation_names` | [qiskit/providers/backend.py:143-145]() |
| **Scheduling** | `target.durations()` | [qiskit/providers/backend.py:168-170]() |

### Backend-Specific Plugins
`BackendV2` can suggest custom transpilation stages via `get_translation_stage_plugin` and `get_scheduling_stage_plugin`. This allows hardware vendors to inject required vendor-specific passes into the default `transpile()` pipeline. [qiskit/providers/backend.py:54-62]()

**Sources:** [qiskit/providers/backend.py:54-62](), [qiskit/providers/backend.py:164-170]()

---

## C API for Backend and Target

For performance-critical or non-Python applications, Qiskit provides a C API to interact with `Target` and `SparseObservable` entities.

### Target C API
The C interface allows creating and manipulating `Target` objects directly in memory. [crates/cext/src/transpiler/target.rs:47-61]()

*   `qk_target_new(num_qubits)`: Constructor. [crates/cext/src/transpiler/target.rs:47]()
*   `qk_target_add_instruction(target, entry)`: Add gate support. [test/c/test_target.c:31]()
*   `qk_target_num_qubits(target)`: Query qubit count. [crates/cext/src/transpiler/target.rs:142]()

### SparseObservable C API
Used for expectation value calculations in primitives. [crates/cext/src/sparse_observable.rs:78-99]()

*   `qk_obs_zero(num_qubits)`: Create an empty observable. [crates/cext/src/sparse_observable.rs:78]()
*   `qk_obs_identity(num_qubits)`: Create an identity observable. [crates/cext/src/sparse_observable.rs:96]()

**Sources:** [crates/cext/src/transpiler/target.rs:47-61](), [crates/cext/src/sparse_observable.rs:78-99](), [test/c/test_target.c:23-93]()

---

# Page: Quantum Information

# Quantum Information

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [qiskit/quantum_info/__init__.py](qiskit/quantum_info/__init__.py)
- [qiskit/quantum_info/operators/__init__.py](qiskit/quantum_info/operators/__init__.py)
- [qiskit/quantum_info/operators/random.py](qiskit/quantum_info/operators/random.py)
- [qiskit/quantum_info/operators/symplectic/__init__.py](qiskit/quantum_info/operators/symplectic/__init__.py)
- [qiskit/quantum_info/operators/symplectic/base_pauli.py](qiskit/quantum_info/operators/symplectic/base_pauli.py)
- [qiskit/quantum_info/operators/symplectic/clifford.py](qiskit/quantum_info/operators/symplectic/clifford.py)
- [qiskit/quantum_info/operators/symplectic/clifford_circuits.py](qiskit/quantum_info/operators/symplectic/clifford_circuits.py)
- [qiskit/quantum_info/operators/symplectic/pauli.py](qiskit/quantum_info/operators/symplectic/pauli.py)
- [qiskit/quantum_info/operators/symplectic/pauli_list.py](qiskit/quantum_info/operators/symplectic/pauli_list.py)
- [qiskit/quantum_info/operators/symplectic/pauli_utils.py](qiskit/quantum_info/operators/symplectic/pauli_utils.py)
- [qiskit/quantum_info/operators/symplectic/random.py](qiskit/quantum_info/operators/symplectic/random.py)
- [qiskit/quantum_info/operators/symplectic/sparse_pauli_op.py](qiskit/quantum_info/operators/symplectic/sparse_pauli_op.py)
- [qiskit/quantum_info/random.py](qiskit/quantum_info/random.py)
- [qiskit/quantum_info/states/random.py](qiskit/quantum_info/states/random.py)
- [test/__init__.py](test/__init__.py)
- [test/python/quantum_info/operators/symplectic/test_clifford.py](test/python/quantum_info/operators/symplectic/test_clifford.py)
- [test/python/quantum_info/operators/symplectic/test_pauli.py](test/python/quantum_info/operators/symplectic/test_pauli.py)
- [test/python/quantum_info/operators/symplectic/test_pauli_list.py](test/python/quantum_info/operators/symplectic/test_pauli_list.py)
- [test/python/quantum_info/operators/symplectic/test_sparse_pauli_op.py](test/python/quantum_info/operators/symplectic/test_sparse_pauli_op.py)
- [test/python/quantum_info/operators/test_random.py](test/python/quantum_info/operators/test_random.py)

</details>



The Quantum Information module (`qiskit.quantum_info`) provides classes for representing and manipulating quantum operators, states, and channels. This page focuses on the operator representations, particularly the efficient symplectic-based classes for Pauli and Clifford operators that form the foundation for many quantum algorithms.

## Overview

The module provides a hierarchy of operator classes optimized for different use cases:

**Operator Classes:**
- **`Operator`**: General N-qubit unitary represented as a $2^N \times 2^N$ complex matrix [qiskit/quantum_info/operators/operator.py:41-84]().
- **`Pauli`**: Single N-qubit Pauli operator using symplectic representation [qiskit/quantum_info/operators/symplectic/pauli.py:39-158]().
- **`PauliList`**: Collection of N-qubit Pauli operators [qiskit/quantum_info/operators/symplectic/pauli_list.py:33-120]().
- **`SparsePauliOp`**: Weighted sum of Pauli operators, used for Hamiltonians and observables [qiskit/quantum_info/operators/symplectic/sparse_pauli_op.py:50-93]().
- **`Clifford`**: N-qubit Clifford operator using stabilizer tableau representation [qiskit/quantum_info/operators/symplectic/clifford.py:44-143]().
- **`CNOTDihedral`**: N-qubit operator from the CNOT-Dihedral group.

The symplectic representation stores an N-qubit Pauli as two length-N boolean arrays ($z$ and $x$) plus a phase, requiring only $O(N)$ space instead of $O(2^N)$.

**Operator Class Hierarchy**

```mermaid
graph TB
    BaseOperator["BaseOperator<br/>(qiskit.quantum_info.operators.base_operator.BaseOperator)"]
    LinearOp["LinearOp<br/>(qiskit.quantum_info.operators.linear_op.LinearOp)"]
    QuantumState["QuantumState<br/>(qiskit.quantum_info.states.quantum_state.QuantumState)"]
    
    Operator["Operator<br/>(qiskit.quantum_info.operators.operator.Operator)"]
    Statevector["Statevector<br/>(qiskit.quantum_info.states.statevector.Statevector)"]
    DensityMatrix["DensityMatrix<br/>(qiskit.quantum_info.states.densitymatrix.DensityMatrix)"]
    
    Pauli["Pauli<br/>(qiskit.quantum_info.operators.symplectic.Pauli)"]
    PauliList["PauliList<br/>(qiskit.quantum_info.operators.symplectic.PauliList)"]
    SparsePauliOp["SparsePauliOp<br/>(qiskit.quantum_info.operators.symplectic.SparsePauliOp)"]
    Clifford["Clifford<br/>(qiskit.quantum_info.operators.symplectic.Clifford)"]
    
    BaseOperator --> LinearOp
    BaseOperator --> QuantumState
    
    LinearOp --> Operator
    LinearOp --> SparsePauliOp
    
    QuantumState --> Statevector
    QuantumState --> DensityMatrix
    
    BaseOperator --> Pauli
    BaseOperator --> PauliList
    BaseOperator --> Clifford
```

Sources:
- [qiskit/quantum_info/__init__.py:12-120]()
- [qiskit/quantum_info/operators/symplectic/sparse_pauli_op.py:50-58]()
- [qiskit/quantum_info/operators/symplectic/pauli.py:39-44]()

## Symplectic Representation

The Pauli operators (`Pauli`, `PauliList`, `SparsePauliOp`) use a symplectic representation for memory efficiency. An N-qubit Pauli operator $P = (-i)^{q + z \cdot x} Z^z X^x$ is stored as:

- **z**: length-N boolean array indicating Z component [qiskit/quantum_info/operators/symplectic/base_pauli.py:58-58]().
- **x**: length-N boolean array indicating X component [qiskit/quantum_info/operators/symplectic/base_pauli.py:59-59]().
- **phase**: integer $q \in \mathbb{Z}_4$ representing coefficient $\{1, -i, -1, i\}$ [qiskit/quantum_info/operators/symplectic/pauli.py:104-112]().

**Symplectic Encoding**

| Pauli | z | x |
|-------|---|---|
| I | 0 | 0 |
| X | 0 | 1 |
| Y | 1 | 1 |
| Z | 1 | 0 |

**Internal Phase Convention**
The `BasePauli` class uses an internal ZX-phase convention where the phase accounts for the number of Y operators. `SparsePauliOp` leverages this to efficiently handle coefficients [qiskit/quantum_info/operators/symplectic/sparse_pauli_op.py:160-175]().

Sources:
- [qiskit/quantum_info/operators/symplectic/pauli.py:104-128]()
- [qiskit/quantum_info/operators/symplectic/base_pauli.py:41-62]()
- [qiskit/quantum_info/operators/symplectic/sparse_pauli_op.py:160-175]()

## Pauli and Clifford Operators

The Pauli and Clifford operator classes use specialized representations for efficiency. For details, see [Pauli and Clifford Operators](#6.1).

- **`Pauli`**: Single N-qubit Pauli operator [qiskit/quantum_info/operators/symplectic/pauli.py:39-39]().
- **`PauliList`**: Collection of N-qubit Pauli operators, supporting efficient indexing and vectorization [qiskit/quantum_info/operators/symplectic/pauli_list.py:33-40]().
- **`Clifford`**: N-qubit Clifford operator stored as a $2N \times (2N+1)$ boolean tableau [qiskit/quantum_info/operators/symplectic/clifford.py:64-74]().

**Natural Language to Code Entity Mapping**

```mermaid
graph LR
    subgraph "Natural Language Space"
        PStr["Pauli String 'XYZ'"]
        Stab["Stabilizer Generator"]
        CliffCirc["Clifford Circuit"]
    end

    subgraph "Code Entity Space"
        PauliClass["Pauli('XYZ')<br/>(qiskit.quantum_info.operators.symplectic.pauli.Pauli)"]
        Tableau["Clifford.tableau<br/>(numpy.ndarray)"]
        AppendOp["_append_operation<br/>(qiskit.quantum_info.operators.symplectic.clifford_circuits._append_operation)"]
    end

    PStr --> PauliClass
    Stab --> Tableau
    CliffCirc --> AppendOp
```

Sources:
- [qiskit/quantum_info/operators/symplectic/pauli.py:39-44]()
- [qiskit/quantum_info/operators/symplectic/clifford.py:64-74]()
- [qiskit/quantum_info/operators/symplectic/clifford_circuits.py:82-100]()

## Sparse Operators and Hamiltonians

The `SparsePauliOp` class represents linear combinations of Pauli operators with complex coefficients. For details, see [Sparse Operators and Hamiltonians](#6.2).

- **Representation**: Stores a `PauliList` and a complex Numpy array of coefficients (`coeffs`) [qiskit/quantum_info/operators/symplectic/sparse_pauli_op.py:60-64]().
- **Performance**: Optimized using Rust via `_accelerate.sparse_pauli_op` for dense matrix conversion and decomposition [qiskit/quantum_info/operators/symplectic/sparse_pauli_op.py:26-33]().
- **Symbolic Support**: Can store `ParameterExpression` coefficients for parameterized Hamiltonians [qiskit/quantum_info/operators/symplectic/sparse_pauli_op.py:69-83]().

**SparsePauliOp Operations**

| Operation | Method | Description |
|-----------|--------|-------------|
| Simplify | `simplify()` | Combines duplicate Paulis and removes zero coefficients [qiskit/quantum_info/operators/symplectic/sparse_pauli_op.py:92-92](). |
| Matrix | `to_matrix()` | Converts to dense or sparse matrix using Rust acceleration [qiskit/quantum_info/operators/symplectic/sparse_pauli_op.py:29-30](). |
| Arithmetic | `_add()`, `_multiply()` | Supports operator arithmetic for hundreds of qubits [qiskit/quantum_info/operators/symplectic/sparse_pauli_op.py:57-59](). |

Sources:
- [qiskit/quantum_info/operators/symplectic/sparse_pauli_op.py:50-93]()
- [qiskit/quantum_info/operators/symplectic/sparse_pauli_op.py:140-155]()

## Operator Algebra and Evolution

All operator classes support standard algebraic operations.

**Pauli Evolution**
The `evolve()` method transforms a Pauli operator under conjugation by a Clifford operator or circuit [qiskit/quantum_info/operators/symplectic/pauli.py:23-27]().

**Evolution Mapping**

```mermaid
graph TD
    InputPauli["Pauli P<br/>(qiskit.quantum_info.operators.symplectic.Pauli)"]
    Cliff["Clifford C<br/>(qiskit.quantum_info.operators.symplectic.Clifford)"]
    
    subgraph "Evolution (qiskit.quantum_info.operators.symplectic.pauli.Pauli.evolve)"
        Heisenberg["Heisenberg Picture<br/>C† P C"]
        Schrodinger["Schrödinger Picture<br/>C P C†"]
    end
    
    InputPauli --> Heisenberg
    InputPauli --> Schrodinger
    Cliff --> Heisenberg
    Cliff --> Schrodinger
```

Sources:
- [qiskit/quantum_info/operators/symplectic/pauli.py:33-37]()
- [qiskit/quantum_info/operators/symplectic/clifford_circuits.py:25-50]()

## Quantum States and Measures

The `qiskit.quantum_info` module also provides:
- **States**: `Statevector` and `DensityMatrix` for representing pure and mixed states [qiskit/quantum_info/__init__.py:43-54]().
- **Measures**: Functions for calculating fidelity, entropy, and purity [qiskit/quantum_info/__init__.py:68-80]().
- **Random**: Utilities for generating random states and operators [qiskit/quantum_info/__init__.py:97-108]().

Sources:
- [qiskit/quantum_info/__init__.py:12-120]()

---

# Page: Pauli and Clifford Operators

# Pauli and Clifford Operators

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/cext/src/transpiler/passes/convert_to_pauli_rotations.rs](crates/cext/src/transpiler/passes/convert_to_pauli_rotations.rs)
- [crates/cext/src/transpiler/passes/litinski_transformation.rs](crates/cext/src/transpiler/passes/litinski_transformation.rs)
- [crates/quantum_info/src/clifford.rs](crates/quantum_info/src/clifford.rs)
- [crates/transpiler/src/passes/common.rs](crates/transpiler/src/passes/common.rs)
- [crates/transpiler/src/passes/litinski_transformation.rs](crates/transpiler/src/passes/litinski_transformation.rs)
- [crates/transpiler/src/passes/substitute_pi4_rotations.rs](crates/transpiler/src/passes/substitute_pi4_rotations.rs)
- [qiskit/circuit/library/pauli_evolution.py](qiskit/circuit/library/pauli_evolution.py)
- [qiskit/quantum_info/operators/symplectic/base_pauli.py](qiskit/quantum_info/operators/symplectic/base_pauli.py)
- [qiskit/quantum_info/operators/symplectic/clifford.py](qiskit/quantum_info/operators/symplectic/clifford.py)
- [qiskit/quantum_info/operators/symplectic/clifford_circuits.py](qiskit/quantum_info/operators/symplectic/clifford_circuits.py)
- [qiskit/quantum_info/operators/symplectic/pauli.py](qiskit/quantum_info/operators/symplectic/pauli.py)
- [qiskit/quantum_info/operators/symplectic/pauli_list.py](qiskit/quantum_info/operators/symplectic/pauli_list.py)
- [qiskit/quantum_info/operators/symplectic/sparse_pauli_op.py](qiskit/quantum_info/operators/symplectic/sparse_pauli_op.py)
- [qiskit/synthesis/evolution/__init__.py](qiskit/synthesis/evolution/__init__.py)
- [qiskit/synthesis/evolution/evolution_synthesis.py](qiskit/synthesis/evolution/evolution_synthesis.py)
- [qiskit/synthesis/evolution/lie_trotter.py](qiskit/synthesis/evolution/lie_trotter.py)
- [qiskit/synthesis/evolution/matrix_synthesis.py](qiskit/synthesis/evolution/matrix_synthesis.py)
- [qiskit/synthesis/evolution/product_formula.py](qiskit/synthesis/evolution/product_formula.py)
- [qiskit/synthesis/evolution/qdrift.py](qiskit/synthesis/evolution/qdrift.py)
- [qiskit/synthesis/evolution/suzuki_trotter.py](qiskit/synthesis/evolution/suzuki_trotter.py)
- [qiskit/transpiler/passes/optimization/litinski_transformation.py](qiskit/transpiler/passes/optimization/litinski_transformation.py)
- [qiskit/transpiler/passes/optimization/substitute_pi4_rotations.py](qiskit/transpiler/passes/optimization/substitute_pi4_rotations.py)
- [releasenotes/notes/2.5/extend_litinski-3b56cbe182a5d514.yaml](releasenotes/notes/2.5/extend_litinski-3b56cbe182a5d514.yaml)
- [test/c/test_pbc.c](test/c/test_pbc.c)
- [test/python/circuit/library/test_evolution_gate.py](test/python/circuit/library/test_evolution_gate.py)
- [test/python/quantum_info/operators/symplectic/test_clifford.py](test/python/quantum_info/operators/symplectic/test_clifford.py)
- [test/python/quantum_info/operators/symplectic/test_pauli.py](test/python/quantum_info/operators/symplectic/test_pauli.py)
- [test/python/quantum_info/operators/symplectic/test_pauli_list.py](test/python/quantum_info/operators/symplectic/test_pauli_list.py)
- [test/python/quantum_info/operators/symplectic/test_sparse_pauli_op.py](test/python/quantum_info/operators/symplectic/test_sparse_pauli_op.py)
- [test/python/transpiler/test_litinski_transformation.py](test/python/transpiler/test_litinski_transformation.py)
- [test/python/transpiler/test_substitute_pi4_rotations.py](test/python/transpiler/test_substitute_pi4_rotations.py)

</details>



This page documents the Pauli, PauliList, and Clifford operator classes in Qiskit. These classes utilize symplectic representations to enable efficient classical manipulation of operators from the Pauli and Clifford groups, which is critical for stabilizer simulation, quantum error correction, and variational algorithms.

## Overview

### Pauli Operators
Pauli operators are fundamental quantum operators represented by the Pauli matrices $I, X, Y, Z$. An $N$-qubit Pauli operator is defined as:
$P = (-i)^q P_{n-1} \otimes ... \otimes P_{0}$
where $q \in \mathbb{Z}_4$ and $P_i \in \{I, X, Y, Z\}$.

### Clifford Operators
The Clifford group $\mathcal{C}_N$ is the normalizer of the Pauli group. Clifford operators map Paulis to Paulis under conjugation. They are represented in Qiskit using a stabilizer tableau, allowing $O(N^2)$ simulation of circuits containing Hadamard, Phase, and CNOT gates.

Sources: [qiskit/quantum_info/operators/symplectic/pauli.py:40-58](), [qiskit/quantum_info/operators/symplectic/clifford.py:44-62]()

## Class Hierarchy and Symplectic Representation

Qiskit uses a symplectic representation for Pauli operators, storing them as two boolean vectors ($z$ and $x$) and a phase integer $q$. For $N$ qubits:
$P = (-i)^{q + z \cdot x} Z^z X^x$

**Operator Class Relationships**
```mermaid
classDiagram
    direction TB
    class BaseOperator {
        +num_qubits
    }
    class AdjointMixin {
        +adjoint()
    }
    class MultiplyMixin {
        +_multiply()
    }
    class BasePauli {
        #_z: ndarray
        #_x: ndarray
        #_phase: ndarray
        +compose()
        +tensor()
        +commutes()
    }
    class Pauli {
        +to_label()
        +to_matrix()
        +evolve()
    }
    class PauliList {
        +to_labels()
        +commutes_with_all()
    }
    class Clifford {
        +tableau: ndarray
        +stab: ndarray
        +destab: ndarray
        +to_circuit()
    }
    class SparsePauliOp {
        +paulis: PauliList
        +coeffs: ndarray
        +simplify()
    }
    
    BaseOperator <|-- BasePauli
    BasePauli <|-- Pauli
    BasePauli <|-- PauliList
    BaseOperator <|-- Clifford
    LinearOp <|-- SparsePauliOp
```
Sources: [qiskit/quantum_info/operators/symplectic/base_pauli.py:41-62](), [qiskit/quantum_info/operators/symplectic/pauli.py:39-44](), [qiskit/quantum_info/operators/symplectic/clifford.py:44-75](), [qiskit/quantum_info/operators/symplectic/sparse_pauli_op.py:50-65]()

## The Pauli Class
The `Pauli` class represents a single $N$-qubit Pauli operator. It can be initialized from strings (e.g., `"-iXYZ"`), symplectic tuples, or `QuantumCircuit` objects containing Pauli gates.

### Key Implementation Details
- **Data Access**: Individual qubits are accessed via slicing, which returns a new `Pauli` object. [qiskit/quantum_info/operators/symplectic/pauli.py:138-158]()
- **Phase Handling**: The internal phase is an integer $q \in \{0, 1, 2, 3\}$ representing $(-i)^q$. The string representation maps `''` to 0, `'-i'` to 1, `'-'` to 2, and `'i'` to 3. [qiskit/quantum_info/operators/symplectic/pauli.py:163-164]()
- **Conversions**: Supports conversion to dense/sparse matrices via `to_matrix()` and to circuit instructions via `to_instruction()`. [qiskit/quantum_info/operators/symplectic/pauli.py:130-137]()

Sources: [qiskit/quantum_info/operators/symplectic/pauli.py:59-187]()

## The PauliList Class
`PauliList` provides a vectorized representation for a collection of Paulis. It is significantly more efficient than a Python list of `Pauli` objects for large-scale operations.

- **Storage**: Stores $M$ Paulis as two $M \times N$ boolean arrays (`_z` and `_x`) and one $M$-length integer array (`_phase`). [qiskit/quantum_info/operators/symplectic/pauli_list.py:33-40]()
- **Vectorized Operations**: Methods like `commutes()` return boolean arrays indicating commutation for the entire list against another operator. [qiskit/quantum_info/operators/symplectic/pauli_list.py:117-120]()

Sources: [qiskit/quantum_info/operators/symplectic/pauli_list.py:33-123](), [qiskit/quantum_info/operators/symplectic/base_pauli.py:15-30]()

## Clifford Operators and Tableaus
The `Clifford` class implements the stabilizer tableau representation. An $N$-qubit Clifford is a $2N \times (2N+1)$ boolean matrix.

### Tableau Structure
| Rows | Description |
| :--- | :--- |
| $0$ to $N-1$ | **Destabilizers**: Paulis $D_i$ such that $D_i$ anti-commutes with stabilizer $S_i$. |
| $N$ to $2N-1$ | **Stabilizers**: Paulis $S_i$ that generate the stabilizer group. |

**Code Entity Space: Clifford Implementation**
```mermaid
flowchart TD
    subgraph "Clifford Representation"
        Tableau["Clifford.tableau (2N x 2N+1)"]
        Stab["Clifford.stab"]
        Destab["Clifford.destab"]
    end

    subgraph "Evolution Logic (clifford_circuits.py)"
        AppendOp["_append_operation()"]
        PrependOp["_prepend_operation()"]
        AppendH["_append_h()"]
        AppendS["_append_s()"]
        AppendCX["_append_cx()"]
    end

    AppendOp --> AppendH
    AppendOp --> AppendS
    AppendOp --> AppendCX
    AppendH -.-> Tableau
    AppendS -.-> Tableau
    AppendCX -.-> Tableau
```
Sources: [qiskit/quantum_info/operators/symplectic/clifford.py:64-75](), [qiskit/quantum_info/operators/symplectic/clifford_circuits.py:25-41]()

### Clifford Evolution
The `evolve()` method in `Pauli` and `PauliList` computes the transformation of a Pauli under a Clifford operator.
- **Heisenberg Picture**: $P' = C^\dagger P C$ (default).
- **Schrödinger Picture**: $P' = C P C^\dagger$ (using `frame='s'`).

Sources: [qiskit/quantum_info/operators/symplectic/pauli.py:568-607](), [qiskit/quantum_info/operators/symplectic/base_pauli.py:236-250]()

## SparsePauliOp and Hamiltonians
`SparsePauliOp` represents a linear combination of Pauli operators, used extensively for Hamiltonians and observables.

```python
# H = 0.5 * XZ + 1.2 * YY
op = SparsePauliOp(["XZ", "YY"], coeffs=[0.5, 1.2])
```

- **Arithmetic**: Supports addition, subtraction, and scalar multiplication.
- **Simplification**: The `simplify()` method merges duplicate Pauli terms and removes terms with zero coefficients.
- **Matrix Conversion**: Accelerated via Rust in `qiskit._accelerate.sparse_pauli_op`. [qiskit/quantum_info/operators/symplectic/sparse_pauli_op.py:26-32]()

Sources: [qiskit/quantum_info/operators/symplectic/sparse_pauli_op.py:51-93](), [qiskit/quantum_info/operators/symplectic/sparse_pauli_op.py:461-480]()

## Pauli Evolution Gate
The `PauliEvolutionGate` represents the unitary $U(t) = e^{-itH}$ for a Pauli-based Hamiltonian $H$.

**Evolution Gate Flow**
```mermaid
flowchart LR
    H["SparsePauliOp (Hamiltonian)"] --> PEG["PauliEvolutionGate(H, time)"]
    PEG --> Synthesis["EvolutionSynthesis (e.g. LieTrotter)"]
    Synthesis --> Decomp["QuantumCircuit (Gates)"]
```
- **Synthesis**: Supports `LieTrotter`, `SuzukiTrotter`, and `MatrixExponential`. [qiskit/circuit/library/pauli_evolution.py:161-165]()
- **Commutation**: Supports efficient commutation checks when the operator is in `SparseObservable` format. [qiskit/circuit/library/pauli_evolution.py:60-67]()

Sources: [qiskit/circuit/library/pauli_evolution.py:31-108](), [test/python/circuit/library/test_evolution_gate.py:42-62]()

## Litinski Transformation
The `run_litinski_transformation` (implemented in Rust) transforms a circuit into a sequence of Pauli product rotations and measurements followed by a final Clifford operator. This is a key optimization for fault-tolerant quantum computing architectures.

Sources: [crates/transpiler/src/passes/litinski_transformation.rs:84-140](), [qiskit/transpiler/passes/optimization/litinski_transformation.py:20-40]()

---

# Page: Sparse Operators and Hamiltonians

# Sparse Operators and Hamiltonians

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/circuit/Cargo.toml](crates/circuit/Cargo.toml)
- [crates/circuit/src/circuit_drawer.rs](crates/circuit/src/circuit_drawer.rs)
- [crates/circuit/src/lib.rs](crates/circuit/src/lib.rs)
- [crates/quantum_info/Cargo.toml](crates/quantum_info/Cargo.toml)
- [crates/quantum_info/src/lib.rs](crates/quantum_info/src/lib.rs)
- [crates/quantum_info/src/pauli_lindblad_map/mod.rs](crates/quantum_info/src/pauli_lindblad_map/mod.rs)
- [crates/quantum_info/src/pauli_lindblad_map/pauli_lindblad_map_class.rs](crates/quantum_info/src/pauli_lindblad_map/pauli_lindblad_map_class.rs)
- [crates/quantum_info/src/pauli_lindblad_map/phased_qubit_sparse_pauli.rs](crates/quantum_info/src/pauli_lindblad_map/phased_qubit_sparse_pauli.rs)
- [crates/quantum_info/src/pauli_lindblad_map/qubit_sparse_pauli.rs](crates/quantum_info/src/pauli_lindblad_map/qubit_sparse_pauli.rs)
- [crates/quantum_info/src/sparse_observable/mod.rs](crates/quantum_info/src/sparse_observable/mod.rs)
- [crates/quantum_info/src/sparse_pauli_op.rs](crates/quantum_info/src/sparse_pauli_op.rs)
- [crates/synthesis/src/matrix/mod.rs](crates/synthesis/src/matrix/mod.rs)
- [crates/synthesis/src/matrix/sim.rs](crates/synthesis/src/matrix/sim.rs)
- [crates/transpiler/src/gate_metrics.rs](crates/transpiler/src/gate_metrics.rs)
- [qiskit/quantum_info/operators/base_operator.py](qiskit/quantum_info/operators/base_operator.py)
- [qiskit/quantum_info/operators/channel/chi.py](qiskit/quantum_info/operators/channel/chi.py)
- [qiskit/quantum_info/operators/channel/choi.py](qiskit/quantum_info/operators/channel/choi.py)
- [qiskit/quantum_info/operators/channel/kraus.py](qiskit/quantum_info/operators/channel/kraus.py)
- [qiskit/quantum_info/operators/channel/ptm.py](qiskit/quantum_info/operators/channel/ptm.py)
- [qiskit/quantum_info/operators/channel/quantum_channel.py](qiskit/quantum_info/operators/channel/quantum_channel.py)
- [qiskit/quantum_info/operators/channel/stinespring.py](qiskit/quantum_info/operators/channel/stinespring.py)
- [qiskit/quantum_info/operators/channel/superop.py](qiskit/quantum_info/operators/channel/superop.py)
- [qiskit/quantum_info/operators/channel/transformations.py](qiskit/quantum_info/operators/channel/transformations.py)
- [qiskit/quantum_info/operators/measures.py](qiskit/quantum_info/operators/measures.py)
- [qiskit/quantum_info/operators/mixins/group.py](qiskit/quantum_info/operators/mixins/group.py)
- [qiskit/quantum_info/operators/op_shape.py](qiskit/quantum_info/operators/op_shape.py)
- [qiskit/quantum_info/operators/operator.py](qiskit/quantum_info/operators/operator.py)
- [qiskit/quantum_info/operators/scalar_op.py](qiskit/quantum_info/operators/scalar_op.py)
- [qiskit/quantum_info/operators/symplectic/base_pauli.py](qiskit/quantum_info/operators/symplectic/base_pauli.py)
- [qiskit/quantum_info/operators/symplectic/clifford.py](qiskit/quantum_info/operators/symplectic/clifford.py)
- [qiskit/quantum_info/operators/symplectic/clifford_circuits.py](qiskit/quantum_info/operators/symplectic/clifford_circuits.py)
- [qiskit/quantum_info/operators/symplectic/pauli.py](qiskit/quantum_info/operators/symplectic/pauli.py)
- [qiskit/quantum_info/operators/symplectic/pauli_list.py](qiskit/quantum_info/operators/symplectic/pauli_list.py)
- [qiskit/quantum_info/operators/symplectic/sparse_pauli_op.py](qiskit/quantum_info/operators/symplectic/sparse_pauli_op.py)
- [qiskit/quantum_info/states/__init__.py](qiskit/quantum_info/states/__init__.py)
- [qiskit/quantum_info/states/densitymatrix.py](qiskit/quantum_info/states/densitymatrix.py)
- [qiskit/quantum_info/states/measures.py](qiskit/quantum_info/states/measures.py)
- [qiskit/quantum_info/states/quantum_state.py](qiskit/quantum_info/states/quantum_state.py)
- [qiskit/quantum_info/states/statevector.py](qiskit/quantum_info/states/statevector.py)
- [qiskit/quantum_info/states/utils.py](qiskit/quantum_info/states/utils.py)
- [test/python/quantum_info/operators/channel/test_chi.py](test/python/quantum_info/operators/channel/test_chi.py)
- [test/python/quantum_info/operators/channel/test_choi.py](test/python/quantum_info/operators/channel/test_choi.py)
- [test/python/quantum_info/operators/channel/test_kraus.py](test/python/quantum_info/operators/channel/test_kraus.py)
- [test/python/quantum_info/operators/channel/test_ptm.py](test/python/quantum_info/operators/channel/test_ptm.py)
- [test/python/quantum_info/operators/channel/test_stinespring.py](test/python/quantum_info/operators/channel/test_stinespring.py)
- [test/python/quantum_info/operators/channel/test_superop.py](test/python/quantum_info/operators/channel/test_superop.py)
- [test/python/quantum_info/operators/symplectic/test_clifford.py](test/python/quantum_info/operators/symplectic/test_clifford.py)
- [test/python/quantum_info/operators/symplectic/test_pauli.py](test/python/quantum_info/operators/symplectic/test_pauli.py)
- [test/python/quantum_info/operators/symplectic/test_pauli_list.py](test/python/quantum_info/operators/symplectic/test_pauli_list.py)
- [test/python/quantum_info/operators/symplectic/test_sparse_pauli_op.py](test/python/quantum_info/operators/symplectic/test_sparse_pauli_op.py)
- [test/python/quantum_info/operators/test_measures.py](test/python/quantum_info/operators/test_measures.py)
- [test/python/quantum_info/operators/test_operator.py](test/python/quantum_info/operators/test_operator.py)
- [test/python/quantum_info/operators/test_scalar_op.py](test/python/quantum_info/operators/test_scalar_op.py)
- [test/python/quantum_info/states/test_densitymatrix.py](test/python/quantum_info/states/test_densitymatrix.py)
- [test/python/quantum_info/states/test_measures.py](test/python/quantum_info/states/test_measures.py)
- [test/python/quantum_info/states/test_statevector.py](test/python/quantum_info/states/test_statevector.py)
- [test/python/quantum_info/states/test_utils.py](test/python/quantum_info/states/test_utils.py)
- [test/python/quantum_info/test_pauli_lindblad_map.py](test/python/quantum_info/test_pauli_lindblad_map.py)
- [test/python/quantum_info/test_phased_qubit_sparse_pauli.py](test/python/quantum_info/test_phased_qubit_sparse_pauli.py)
- [test/python/quantum_info/test_qubit_sparse_pauli.py](test/python/quantum_info/test_qubit_sparse_pauli.py)
- [test/python/quantum_info/test_sparse_observable.py](test/python/quantum_info/test_sparse_observable.py)

</details>



This document describes the `SparsePauliOp` class and related functionality for representing quantum operators as weighted sums of Pauli strings. This representation is efficient for operators with sparse Pauli decompositions, such as Hamiltonians commonly encountered in quantum simulation. For basic Pauli operators and Clifford group operations, see [Pauli and Clifford Operators](#6.1).

## Overview

`SparsePauliOp` represents an N-qubit operator as a linear combination of Pauli basis elements:

$$H = \sum_{i} c_i P_i$$

where $c_i$ are complex coefficients and $P_i$ are N-qubit Pauli operators from the set $\{I, X, Y, Z\}^{\otimes N}$.

**Sources:** [qiskit/quantum_info/operators/symplectic/sparse_pauli_op.py:50-93]()

## Data Model

### Internal Representation

```mermaid
graph TB
    SPO["SparsePauliOp (Python)"]
    PL["PauliList (Python/Rust)<br/>_pauli_list"]
    Coeffs["np.ndarray<br/>_coeffs"]
    
    SPO --> PL
    SPO --> Coeffs
    
    PL --> PauliZ["z: np.ndarray<br/>(size, num_qubits)"]
    PL --> PauliX["x: np.ndarray<br/>(size, num_qubits)"]
    PL --> Phase["_phase: np.ndarray<br/>(size,)"]
    
    Coeffs --> DType["dtype: complex128<br/>or object"]
    
    subgraph "Symplectic Storage"
        PauliZ
        PauliX
        Phase
    end
    
    subgraph "Coefficient Array"
        DType
    end
```

The `SparsePauliOp` stores:
- **`_pauli_list`**: A `PauliList` containing the Pauli basis terms in symplectic representation (Z and X boolean arrays) [qiskit/quantum_info/operators/symplectic/sparse_pauli_op.py:164-165]().
- **`_coeffs`**: A complex numpy array of coefficients, one per Pauli term [qiskit/quantum_info/operators/symplectic/sparse_pauli_op.py:165-165]().

The symplectic representation stores each N-qubit Pauli as two boolean vectors (z, x) where the Pauli is $(-i)^{phase} Z^z X^x$.

**Sources:** [qiskit/quantum_info/operators/symplectic/sparse_pauli_op.py:50-65](), [qiskit/quantum_info/operators/symplectic/sparse_pauli_op.py:95-188](), [qiskit/quantum_info/operators/symplectic/pauli.py:103-128]()

### Coefficient Data Types

The coefficients can be:
- **`complex128`** (default): Standard complex numbers for numerical computation [qiskit/quantum_info/operators/symplectic/sparse_pauli_op.py:68-68]().
- **`object`**: Allows `ParameterExpression` for parameterized operators [qiskit/quantum_info/operators/symplectic/sparse_pauli_op.py:69-70]().

**Restrictions for Parameterized Operators:**
Parameterized `SparsePauliOp` objects do not support `to_matrix(sparse=True)`, `to_operator()`, `sort`, `equiv`, or `chop` because `ParameterExpression` does not support comparisons or absolute value conversions [qiskit/quantum_info/operators/symplectic/sparse_pauli_op.py:84-93]().

**Sources:** [qiskit/quantum_info/operators/symplectic/sparse_pauli_op.py:66-93](), [qiskit/quantum_info/operators/symplectic/sparse_pauli_op.py:141-159]()

## Initialization Methods

### Basic Initialization
Direct initialization supports Pauli strings, `Pauli` objects, `PauliList`, or other `SparsePauliOp` instances. If `ignore_pauli_phase` is set to `True`, the phase component of the input `PauliList` is assumed to be zero for efficiency [qiskit/quantum_info/operators/symplectic/sparse_pauli_op.py:95-121]().

**Sources:** [qiskit/quantum_info/operators/symplectic/sparse_pauli_op.py:95-139]()

### List Representations

**`from_list(obj)`**: Accepts tuples of `(pauli_string, coefficient)` [qiskit/quantum_info/operators/symplectic/sparse_pauli_op.py:800-833]().

**`from_sparse_list(obj, num_qubits)`**: Accepts tuples of `(local_pauli, indices, coefficient)` for sparse specification. This is particularly useful for building local Hamiltonians on large qubit arrays [qiskit/quantum_info/operators/symplectic/sparse_pauli_op.py:869-906]().

**Sources:** [qiskit/quantum_info/operators/symplectic/sparse_pauli_op.py:800-947]()

### From Dense Operators

**`from_operator(obj, atol, rtol)`**: Decomposes a dense matrix into Pauli basis using a tensorized Pauli decomposition. Qiskit utilizes a Rust-accelerated `decompose_dense` function for this operation [qiskit/quantum_info/operators/symplectic/sparse_pauli_op.py:752-797]().

**Warning**: The number of possible Pauli terms grows as $4^n$, making this method computationally expensive for $n > 10$.

**Sources:** [qiskit/quantum_info/operators/symplectic/sparse_pauli_op.py:752-797](), [qiskit/quantum_info/operators/symplectic/sparse_pauli_op.py:28-28]()

## Operator Arithmetic

### Composition and Tensor Operations

```mermaid
graph LR
    A["SparsePauliOp A"]
    B["SparsePauliOp B"]
    
    A -- "compose(B)" --> AB["A.B (Matrix Product)"]
    A -- "dot(B)" --> BA["B.A (Reverse Product)"]
    A -- "tensor(B)" --> ATB["A ⊗ B"]
    A -- "expand(B)" --> BTA["B ⊗ A"]
```

- **`compose(other, qargs, front)`**: Composes two operators. If `front=True`, it performs $B \cdot A$; otherwise $A \cdot B$ [qiskit/quantum_info/operators/symplectic/sparse_pauli_op.py:330-363]().
- **`tensor(other)`**: Returns the tensor product $A \otimes B$ [qiskit/quantum_info/operators/symplectic/sparse_pauli_op.py:365-381]().
- **`expand(other)`**: Returns the tensor product $B \otimes A$ [qiskit/quantum_info/operators/symplectic/sparse_pauli_op.py:383-398]().

**Sources:** [qiskit/quantum_info/operators/symplectic/sparse_pauli_op.py:330-398]()

### Linear Operations
- **Addition (`+`)**: Concatenates the Pauli lists and coefficients [qiskit/quantum_info/operators/symplectic/sparse_pauli_op.py:305-316]().
- **Scalar Multiplication (`*`)**: Multiplies all coefficients by a scalar [qiskit/quantum_info/operators/symplectic/sparse_pauli_op.py:318-328]().
- **`sum(ops)`**: A static method that efficiently sums a sequence of `SparsePauliOp` objects by stacking arrays rather than repeated concatenation [qiskit/quantum_info/operators/symplectic/sparse_pauli_op.py:716-746]().

**Sources:** [qiskit/quantum_info/operators/symplectic/sparse_pauli_op.py:305-328](), [qiskit/quantum_info/operators/symplectic/sparse_pauli_op.py:716-746]()

## Utility and Simplification

### Simplification Methods
- **`simplify(atol, rtol)`**: Combines duplicate Pauli terms and removes those with coefficients below the specified tolerance. It uses the Rust function `unordered_unique` to identify duplicates efficiently [qiskit/quantum_info/operators/symplectic/sparse_pauli_op.py:465-498]().
- **`chop(tol)`**: Truncates real and imaginary parts of coefficients to zero if they are smaller than `tol` [qiskit/quantum_info/operators/symplectic/sparse_pauli_op.py:676-714]().

**Sources:** [qiskit/quantum_info/operators/symplectic/sparse_pauli_op.py:465-498](), [qiskit/quantum_info/operators/symplectic/sparse_pauli_op.py:676-714](), [qiskit/quantum_info/operators/symplectic/sparse_pauli_op.py:31-31]()

### Sorting
- **`sort(weight=False)`**: Sorts the Pauli terms lexicographically. If `weight=True`, it sorts by the number of non-identity Paulis (Hamming weight) [qiskit/quantum_info/operators/symplectic/sparse_pauli_op.py:534-639]().

**Sources:** [qiskit/quantum_info/operators/symplectic/sparse_pauli_op.py:534-674]()

## Conversion and Primitives

### Matrix Conversion
`SparsePauliOp` provides high-performance conversion to matrices via Rust-accelerated paths:
- **`to_matrix(sparse=False)`**: Returns a dense `numpy.ndarray` via `to_matrix_dense` [qiskit/quantum_info/operators/symplectic/sparse_pauli_op.py:951-992]().
- **`to_matrix(sparse=True)`**: Returns a `scipy.sparse.csr_matrix` via `to_matrix_sparse` [qiskit/quantum_info/operators/symplectic/sparse_pauli_op.py:994-1020]().

Both methods support a `force_serial` flag to toggle multi-threaded execution in the Rust layer [qiskit/quantum_info/operators/symplectic/sparse_pauli_op.py:961-962]().

**Sources:** [qiskit/quantum_info/operators/symplectic/sparse_pauli_op.py:951-1020](), [qiskit/quantum_info/operators/symplectic/sparse_pauli_op.py:29-30]()

### Integration with Rust Primitives
For high-performance execution in the `Estimator` primitive, `SparsePauliOp` can be converted to a `SparseObservable`.
- **`SparseObservable`**: A Rust-native data structure defined in `qiskit._accelerate.sparse_observable` [qiskit/quantum_info/operators/symplectic/sparse_pauli_op.py:33-33]().
- **Data Flow**: `SparsePauliOp` coefficients and symplectic arrays are passed to the Rust `SparseObservable` constructor to allow efficient expectation value calculations in the `BackendEstimatorV2` [test/python/quantum_info/operators/symplectic/test_sparse_pauli_op.py:29-31]().

**Sources:** [qiskit/quantum_info/operators/symplectic/sparse_pauli_op.py:33-33](), [crates/quantum_info/src/sparse_observable/mod.rs:19-48]()

## Layout Transformation
The **`apply_layout(layout, num_qubits)`** method is critical for mapping an operator defined on virtual qubits to the physical qubits of a device. It handles qubit permutation and expands the operator with identities to match the device's total qubit count [qiskit/quantum_info/operators/symplectic/sparse_pauli_op.py:1241-1340]().

**Sources:** [qiskit/quantum_info/operators/symplectic/sparse_pauli_op.py:1241-1340]()

---

# Page: Visualization

# Visualization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [qiskit/visualization/__init__.py](qiskit/visualization/__init__.py)
- [qiskit/visualization/array.py](qiskit/visualization/array.py)
- [qiskit/visualization/bloch.py](qiskit/visualization/bloch.py)
- [qiskit/visualization/circuit/_utils.py](qiskit/visualization/circuit/_utils.py)
- [qiskit/visualization/circuit/circuit_visualization.py](qiskit/visualization/circuit/circuit_visualization.py)
- [qiskit/visualization/circuit/latex.py](qiskit/visualization/circuit/latex.py)
- [qiskit/visualization/circuit/matplotlib.py](qiskit/visualization/circuit/matplotlib.py)
- [qiskit/visualization/circuit/text.py](qiskit/visualization/circuit/text.py)
- [qiskit/visualization/circuit_visualization.py](qiskit/visualization/circuit_visualization.py)
- [qiskit/visualization/counts_visualization.py](qiskit/visualization/counts_visualization.py)
- [qiskit/visualization/gate_map.py](qiskit/visualization/gate_map.py)
- [qiskit/visualization/state_visualization.py](qiskit/visualization/state_visualization.py)
- [qiskit/visualization/transition_visualization.py](qiskit/visualization/transition_visualization.py)
- [qiskit/visualization/utils.py](qiskit/visualization/utils.py)
- [test/python/visualization/references/test_latex_barrier_label_truncation.tex](test/python/visualization/references/test_latex_barrier_label_truncation.tex)
- [test/python/visualization/test_circuit_drawer.py](test/python/visualization/test_circuit_drawer.py)
- [test/python/visualization/test_circuit_latex.py](test/python/visualization/test_circuit_latex.py)
- [test/python/visualization/test_circuit_text_drawer.py](test/python/visualization/test_circuit_text_drawer.py)
- [test/python/visualization/test_plot_histogram.py](test/python/visualization/test_plot_histogram.py)
- [test/python/visualization/test_utils.py](test/python/visualization/test_utils.py)
- [test/visual/mpl/circuit/references/barrier_label_truncation.png](test/visual/mpl/circuit/references/barrier_label_truncation.png)
- [test/visual/mpl/circuit/test_circuit_matplotlib_drawer.py](test/visual/mpl/circuit/test_circuit_matplotlib_drawer.py)
- [tools/verify_headers.py](tools/verify_headers.py)

</details>



The Qiskit visualization module provides tools for rendering and displaying quantum circuits and other quantum objects in various formats. This page focuses on the circuit visualization capabilities, which allow quantum circuits to be drawn as ASCII text, matplotlib figures, or LaTeX-rendered images. For information about visualizing quantum states and operators, see [Quantum Information](#6).

## Overview

The visualization system enables quantum circuit diagrams to be rendered in multiple output formats based on user preferences. Each visualization backend provides different features and trade-offs:

- **Text**: Simple ASCII art representation that works in any terminal or console.
- **Matplotlib**: Interactive, customizable graphics rendered purely in Python using the matplotlib library.
- **LaTeX**: High-quality typeset circuit diagrams using the Qcircuit LaTeX package.

The primary interface to these drawing capabilities is through the `circuit_drawer()` function, which serves as a unified entry point for all rendering backends.

```mermaid
flowchart LR
    subgraph "Circuit Representation"
        QuantumCircuit["QuantumCircuit"]
    end

    subgraph "Visualization Interface"
        CircuitDrawer["circuit_drawer()"]
    end

subgraph "Output Formats"
        TextDrawer["Text ASCII Art"]
        MplDrawer["Matplotlib Graphics"]
        LatexDrawer["LaTeX Rendering"]
    end

    QuantumCircuit --> CircuitDrawer
    CircuitDrawer --> TextDrawer
    CircuitDrawer --> MplDrawer
    CircuitDrawer --> LatexDrawer
```
Sources: [qiskit/visualization/circuit/circuit_visualization.py:17-25](), [qiskit/visualization/circuit/circuit_visualization.py:56-79]()

## Circuit Drawing Architecture

The circuit drawer system is designed with a layered architecture that processes a quantum circuit through several stages:

1.  **Circuit analysis**: Breaks down the circuit into layers of operations.
2.  **Layout determination**: Maps qubits and classical bits to positions in the drawing.
3.  **Backend-specific rendering**: Renders the circuit representation in the chosen format.

```mermaid
flowchart TD
    Circuit["QuantumCircuit"] --> Analysis["Circuit Analysis"]
    Analysis --> LayerInstr["_get_layered_instructions()"]
    LayerInstr --> MapWires["get_wire_map()"]
    MapWires --> DrawerSelect{"Select Drawer"}
    DrawerSelect -->|"output='text'"| TextRender["_text_circuit_drawer()"]
    DrawerSelect -->|"output='mpl'"| MplRender["MatplotlibDrawer"]
    DrawerSelect -->|"output='latex'"| LatexRender["_latex_circuit_drawer()"]
    TextRender --> TextOutput["TextDrawing"]
    MplRender --> FigureOutput["matplotlib.figure.Figure"]
    LatexRender --> ImgOutput["LaTeX Image/Source"]
    
    Config["User Configuration\n- style\n- scale\n- fold"] --> DrawerSelect
```
Sources: [qiskit/visualization/circuit/circuit_visualization.py:371-375](), [qiskit/visualization/circuit/_utils.py:410-444](), [qiskit/visualization/circuit/matplotlib.py:91-114]()

### Circuit Drawer Function

The `circuit_drawer()` function is the primary entry point for visualizing circuits:

```python
def circuit_drawer(
    circuit: QuantumCircuit,
    scale: float | None = None,
    filename: str | None = None,
    style: dict | str | None = None,
    output: str | None = None,
    interactive: bool = False,
    plot_barriers: bool = True,
    reverse_bits: bool | None = None,
    # ... additional parameters
):
```

This function examines the requested `output` format (or uses a default from `user_config`), processes the circuit, and dispatches to the appropriate backend renderer. For details on backend implementations, see [Circuit Drawing](#7.1).

Sources: [qiskit/visualization/circuit/circuit_visualization.py:56-179](), [qiskit/visualization/__init__.py:223-224]()

## Output Formats

### Text Drawer
The text-based drawer creates ASCII art representations using extended ASCII (code page 437). It is the default output if no other backend is configured. It supports features like `cregbundle` for grouping classical bits and `fold` for wrapping long circuits.

Sources: [qiskit/visualization/circuit/text.py:14-15](), [test/python/visualization/test_circuit_text_drawer.py:83-86](), [test/python/visualization/test_circuit_text_drawer.py:128-130]()

### Matplotlib Drawer
The `MatplotlibDrawer` class produces graphical output. It uses a `MPLStyleDict` to manage visual properties like colors and fonts. It is capable of rendering complex control flow operations like `IfElseOp`, `WhileLoopOp`, and `ForLoopOp`.

Sources: [qiskit/visualization/circuit/matplotlib.py:91-96](), [qiskit/visualization/circuit/matplotlib.py:152-154](), [qiskit/visualization/circuit/matplotlib.py:32-35]()

### LaTeX Drawer
The LaTeX backend generates high-quality typeset diagrams. It can return either the raw `latex_source` or a compiled image. It requires external tools like `pdflatex` for full image rendering.

Sources: [qiskit/visualization/circuit/circuit_visualization.py:88-98](), [test/python/visualization/test_circuit_drawer.py:35-45]()

## Additional Visualizations

Beyond circuits, the module provides tools for:
- **Counts and Distributions**: `plot_histogram` and `plot_distribution` for measurement results.
- **State Visualizations**: `plot_bloch_multivector`, `plot_state_hinton`, and `plot_state_city` for quantum states.
- **Device Visualizations**: `plot_gate_map` and `plot_error_map` for hardware topologies.

Sources: [qiskit/visualization/counts_visualization.py:59-60](), [qiskit/visualization/state_visualization.py:38-40](), [qiskit/visualization/gate_map.py:28-30]()

## Customization

### Style Customization
Visualizations can be customized via the `style` parameter. Qiskit provides built-in styles such as `"iqp"`, `"clifford"`, and `"textbook"`. Users can also provide a JSON file or a dictionary to override specific elements like `subfontsize` or `gate_colors`.

Sources: [qiskit/visualization/circuit/circuit_visualization.py:112-128](), [qiskit/visualization/circuit/matplotlib.py:57-58]()

### User Configuration
Default behaviors (like the default drawer or bit reversal) can be set in the Qiskit user configuration file (`~/.qiskit/settings.conf`). The `circuit_drawer()` function checks `user_config.get_config()` to determine these defaults when parameters are not explicitly provided.

Sources: [qiskit/visualization/circuit/circuit_visualization.py:204-210](), [test/python/visualization/test_circuit_drawer.py:49-54]()

For more detailed information on specific drawing backends and their options, see [Circuit Drawing](#7.1).

---

# Page: Circuit Drawing

# Circuit Drawing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [qiskit/visualization/__init__.py](qiskit/visualization/__init__.py)
- [qiskit/visualization/array.py](qiskit/visualization/array.py)
- [qiskit/visualization/bloch.py](qiskit/visualization/bloch.py)
- [qiskit/visualization/circuit/_utils.py](qiskit/visualization/circuit/_utils.py)
- [qiskit/visualization/circuit/circuit_visualization.py](qiskit/visualization/circuit/circuit_visualization.py)
- [qiskit/visualization/circuit/latex.py](qiskit/visualization/circuit/latex.py)
- [qiskit/visualization/circuit/matplotlib.py](qiskit/visualization/circuit/matplotlib.py)
- [qiskit/visualization/circuit/qcstyle.py](qiskit/visualization/circuit/qcstyle.py)
- [qiskit/visualization/circuit/styles/__init__.py](qiskit/visualization/circuit/styles/__init__.py)
- [qiskit/visualization/circuit/text.py](qiskit/visualization/circuit/text.py)
- [qiskit/visualization/circuit_visualization.py](qiskit/visualization/circuit_visualization.py)
- [qiskit/visualization/counts_visualization.py](qiskit/visualization/counts_visualization.py)
- [qiskit/visualization/dag_visualization.py](qiskit/visualization/dag_visualization.py)
- [qiskit/visualization/gate_map.py](qiskit/visualization/gate_map.py)
- [qiskit/visualization/state_visualization.py](qiskit/visualization/state_visualization.py)
- [qiskit/visualization/timeline/__init__.py](qiskit/visualization/timeline/__init__.py)
- [qiskit/visualization/timeline/core.py](qiskit/visualization/timeline/core.py)
- [qiskit/visualization/timeline/drawings.py](qiskit/visualization/timeline/drawings.py)
- [qiskit/visualization/timeline/generators.py](qiskit/visualization/timeline/generators.py)
- [qiskit/visualization/timeline/interface.py](qiskit/visualization/timeline/interface.py)
- [qiskit/visualization/timeline/layouts.py](qiskit/visualization/timeline/layouts.py)
- [qiskit/visualization/timeline/plotters/matplotlib.py](qiskit/visualization/timeline/plotters/matplotlib.py)
- [qiskit/visualization/timeline/stylesheet.py](qiskit/visualization/timeline/stylesheet.py)
- [qiskit/visualization/timeline/types.py](qiskit/visualization/timeline/types.py)
- [qiskit/visualization/transition_visualization.py](qiskit/visualization/transition_visualization.py)
- [qiskit/visualization/utils.py](qiskit/visualization/utils.py)
- [test/python/visualization/references/dag_dep.png](test/python/visualization/references/dag_dep.png)
- [test/python/visualization/references/dag_no_reg.png](test/python/visualization/references/dag_no_reg.png)
- [test/python/visualization/references/test_latex_barrier_label_truncation.tex](test/python/visualization/references/test_latex_barrier_label_truncation.tex)
- [test/python/visualization/test_circuit_drawer.py](test/python/visualization/test_circuit_drawer.py)
- [test/python/visualization/test_circuit_latex.py](test/python/visualization/test_circuit_latex.py)
- [test/python/visualization/test_circuit_text_drawer.py](test/python/visualization/test_circuit_text_drawer.py)
- [test/python/visualization/test_dag_drawer.py](test/python/visualization/test_dag_drawer.py)
- [test/python/visualization/test_plot_histogram.py](test/python/visualization/test_plot_histogram.py)
- [test/python/visualization/test_utils.py](test/python/visualization/test_utils.py)
- [test/python/visualization/timeline/test_core.py](test/python/visualization/timeline/test_core.py)
- [test/python/visualization/timeline/test_drawings.py](test/python/visualization/timeline/test_drawings.py)
- [test/python/visualization/timeline/test_generators.py](test/python/visualization/timeline/test_generators.py)
- [test/python/visualization/timeline/test_layouts.py](test/python/visualization/timeline/test_layouts.py)
- [test/visual/mpl/circuit/references/barrier_label_truncation.png](test/visual/mpl/circuit/references/barrier_label_truncation.png)
- [test/visual/mpl/circuit/test_circuit_matplotlib_drawer.py](test/visual/mpl/circuit/test_circuit_matplotlib_drawer.py)
- [tools/verify_headers.py](tools/verify_headers.py)

</details>



This page documents Qiskit's circuit visualization system, which converts `QuantumCircuit` objects into various visual representations. Qiskit provides multiple visualization backends for different use cases, including text-based ASCII art, matplotlib-based graphics, and LaTeX-based high-quality images.

## Architecture Overview

The circuit drawing functionality is centered around the `circuit_drawer()` function in [qiskit/visualization/circuit/circuit_visualization.py:56-376](), which serves as the primary entry point. This function dispatches to one of three backend-specific functions:
- `_text_circuit_drawer()` at [qiskit/visualization/circuit/circuit_visualization.py:383-450]()
- `_matplotlib_circuit_drawer()` at [qiskit/visualization/circuit/circuit_visualization.py:457-507]()
- `_latex_circuit_drawer()` at [qiskit/visualization/circuit/circuit_visualization.py:514-576]()

### Circuit Drawing System Architecture

```mermaid
flowchart TB
    subgraph "Entry Point"
        circuit_drawer["circuit_drawer()<br/>circuit_visualization.py:56"]
    end

    subgraph "Backend Dispatcher Functions"
        _text_circuit_drawer["_text_circuit_drawer()<br/>circuit_visualization.py:383"]
        _matplotlib_circuit_drawer["_matplotlib_circuit_drawer()<br/>circuit_visualization.py:457"]
        _latex_circuit_drawer["_latex_circuit_drawer()<br/>circuit_visualization.py:514"]
    end

    subgraph "Drawing Implementation Classes"
        TextDrawing["TextDrawing<br/>text.py:699"]
        MatplotlibDrawer["MatplotlibDrawer<br/>matplotlib.py:91"]
        QCircuitImage["QCircuitImage<br/>latex.py:44"]
    end

    subgraph "Output Types"
        TextDrawingObj["TextDrawing object"]
        FigureObj["matplotlib.figure.Figure"]
        PILImage["PIL.Image"]
        LaTeXStr["str (LaTeX source)"]
    end

    subgraph "Shared Utilities"
        _utils["_utils.py<br/>get_gate_ctrl_text()<br/>get_param_str()<br/>get_wire_map()<br/>_get_layered_instructions()"]
        load_style["load_style()<br/>qcstyle.py"]
    end

    circuit_drawer --> |"output='text'"| _text_circuit_drawer
    circuit_drawer --> |"output='mpl'"| _matplotlib_circuit_drawer
    circuit_drawer --> |"output='latex'<br/>output='latex_source'"| _latex_circuit_drawer

    _text_circuit_drawer --> TextDrawing
    _matplotlib_circuit_drawer --> MatplotlibDrawer
    _latex_circuit_drawer --> QCircuitImage

    TextDrawing --> TextDrawingObj
    MatplotlibDrawer --> FigureObj
    QCircuitImage --> PILImage
    QCircuitImage --> LaTeXStr

    _utils --> TextDrawing
    _utils --> MatplotlibDrawer
    _utils --> QCircuitImage
    
    load_style --> MatplotlibDrawer
    load_style --> QCircuitImage
```

Sources: [qiskit/visualization/circuit/circuit_visualization.py:1-376](), [qiskit/visualization/circuit/text.py:699-1767](), [qiskit/visualization/circuit/matplotlib.py:91-3014](), [qiskit/visualization/circuit/latex.py:44-801]()

## Main Drawing Function

The `circuit_drawer()` function is the central entry point that provides access to all visualization backends. It accepts a wide range of parameters to customize the output:

```mermaid
flowchart TB
    Circuit["QuantumCircuit"] --> CircuitDrawer["circuit_drawer()"]

    subgraph "Common Parameters"
        output["output: text, mpl, latex, latex_source"]
        style["style: Visual appearance"]
        filename["filename: Save output to file"]
        scaling["scale: Image scaling"]
        reverse["reverse_bits: Bit ordering"]
        barriers["plot_barriers: Show barriers"]
        initial["initial_state: Show |0> at start"]
        bundle["cregbundle: Bundle classical registers"]
        expr_len["expr_len: Max length for classical expressions"]
        measure_arrows["measure_arrows: Draw arrows for measurements"]
        barrier_label_len["barrier_label_len: Max length for barrier labels"]
    end

    CircuitDrawer --> output
    CircuitDrawer --> style
    CircuitDrawer --> filename
    CircuitDrawer --> scaling
    CircuitDrawer --> reverse
    CircuitDrawer --> barriers
    CircuitDrawer --> initial
    CircuitDrawer --> bundle
    CircuitDrawer --> expr_len
    CircuitDrawer --> measure_arrows
    CircuitDrawer --> barrier_label_len

    output -->|"text"| TextBackend
    output -->|"mpl"| MPLBackend
    output -->|"latex/latex_source"| LaTeXBackend

    subgraph "Backend Selection"
        TextBackend["Text ASCII Art"]
        MPLBackend["Matplotlib Drawing"]
        LaTeXBackend["LaTeX Rendering"]
    end

    TextBackend --> TextResult["TextDrawing object"]
    MPLBackend --> MPLResult["matplotlib.figure.Figure"]
    LaTeXBackend -->|"latex"| ImageResult["PIL.Image"]
    LaTeXBackend -->|"latex_source"| SourceResult["LaTeX source code"]
```

Sources: [qiskit/visualization/circuit/circuit_visualization.py:56-203]()

## Text Drawing Backend

The text drawing backend renders circuits as ASCII art using extended ASCII (code page 437) characters. The implementation is in the `TextDrawing` class at [qiskit/visualization/circuit/text.py:699-1767]().

### Text Drawer Components

#### Drawing Element Classes

The text drawer is built from composable drawing element classes, all inheriting from `DrawElement` at [qiskit/visualization/circuit/text.py:57-150](). Each element renders three lines: `top`, `mid`, and `bot`.

| Class | Location | Purpose |
|-------|----------|---------|
| `BoxOnQuWire` | [qiskit/visualization/circuit/text.py:172-194]() | Single-qubit gate boxes |
| `BoxOnClWire` | [qiskit/visualization/circuit/text.py:150-170]() | Classical wire boxes |
| `MeasureFrom` | [qiskit/visualization/circuit/text.py:213-232]() | Measurement symbol on quantum wire |
| `MeasureTo` | [qiskit/visualization/circuit/text.py:195-211]() | Measurement target on classical wire |
| `MultiBox` | [qiskit/visualization/circuit/text.py:234-264]() | Base class for multi-qubit gates |
| `BoxOnQuWireTop` | [qiskit/visualization/circuit/text.py:266-280]() | Top part of multi-qubit gates |
| `BoxOnQuWireMid` | [qiskit/visualization/circuit/text.py:296-305]() | Middle part of multi-qubit gates |
| `BoxOnQuWireBot` | [qiskit/visualization/circuit/text.py:307-325]() | Bottom part of multi-qubit gates |
| `DirectOnQuWire` | [qiskit/visualization/circuit/text.py:465-478]() | Wire-level elements (no box) |
| `Bullet` | [qiskit/visualization/circuit/text.py:523-543]() | Control dots (■) |
| `Ex` | [qiskit/visualization/circuit/text.py:498-512]() | Swap crosses (X) |
| `Barrier` | [qiskit/visualization/circuit/text.py:480-496]() | Barrier symbols (░) |

#### Example of Text Circuit Representation

```
        ┌───┐     
q_0: |0>┤ X ├──■──
        └─┬─┘┌─┴─┐
q_1: |0>──■──┤ X ├
             └───┘
```

#### TextDrawing Class Methods

The `TextDrawing` class orchestrates the drawing process:

| Method | Location | Purpose |
|--------|----------|---------|
| `__init__()` | [qiskit/visualization/circuit/text.py:702-758]() | Initialize drawing parameters |
| `_build_layers()` | [qiskit/visualization/circuit/text.py:1049-1327]() | Organize instructions into drawable layers |
| `_get_layer_widths()` | [qiskit/visualization/circuit/text.py:1329-1416]() | Calculate width needed for each layer |
| `_build_text_layers()` | [qiskit/visualization/circuit/text.py:1418-1697]() | Convert layers to DrawElement objects |
| `__str__()` | [qiskit/visualization/circuit/text.py:1699-1767]() | Assemble final output string |

### Text Drawer Configuration

Key configuration options specific to text output:

- `fold`: Line length for folding (defaults to terminal width via `shutil.get_terminal_size()`)
- `vertical_compression`: Controls vertical spacing (`"high"`, `"medium"`, `"low"`) at [qiskit/visualization/circuit/circuit_visualization.py:152-155]().
- `encoding`: Character encoding (defaults to UTF-8).

Sources: [qiskit/visualization/circuit/text.py:1-1767](), [qiskit/visualization/circuit/circuit_visualization.py:383-450](), [test/python/visualization/test_circuit_text_drawer.py:73-100]()

## Matplotlib Drawing Backend

The matplotlib backend produces high-quality graphics using the `MatplotlibDrawer` class at [qiskit/visualization/circuit/matplotlib.py:91-3014](). This backend requires the matplotlib library.

### MatplotlibDrawer Class Structure

```mermaid
flowchart TB
    subgraph "MatplotlibDrawer Initialization"
        __init__["__init__()<br/>matplotlib.py:96"]
        _style["_style: MPLStyleDict"]
        _char_list["_char_list: dict<br/>Character width mapping"]
    end

    subgraph "Drawing Pipeline"
        draw["draw()<br/>matplotlib.py:256"]
        _set_bit_reg_info["_set_bit_reg_info()<br/>matplotlib.py:677"]
        _get_layer_widths["_get_layer_widths()<br/>matplotlib.py:407"]
        _get_coords["_get_coords()<br/>matplotlib.py:879"]
        _draw_regs_wires["_draw_regs_wires()<br/>matplotlib.py:1090"]
        _draw_ops["_draw_ops()<br/>matplotlib.py:1241"]
    end

    subgraph "Gate Drawing Methods"
        _gate["_gate()<br/>matplotlib.py:1561"]
        _multiqubit_gate["_multiqubit_gate()<br/>matplotlib.py:1822"]
        _control_gate["_control_gate()<br/>matplotlib.py:2118"]
        _measure["_measure()<br/>matplotlib.py:2531"]
    end

    __init__ --> _style
    __init__ --> _char_list
    
    draw --> _set_bit_reg_info
    draw --> _get_layer_widths
    draw --> _get_coords
    draw --> _draw_regs_wires
    draw --> _draw_ops
    
    _draw_ops --> _gate
    _draw_ops --> _multiqubit_gate
    _draw_ops --> _control_gate
    _draw_ops --> _measure
```

### Key MatplotlibDrawer Methods

| Method | Location | Purpose |
|--------|----------|---------|
| `draw()` | [qiskit/visualization/circuit/matplotlib.py:256-406]() | Main entry point; sets up figure and coordinates drawing |
| `_get_layer_widths()` | [qiskit/visualization/circuit/matplotlib.py:407-676]() | Calculate width needed for each gate layer |
| `_get_coords()` | [qiskit/visualization/circuit/matplotlib.py:879-1088]() | Assign x,y coordinates to each gate |
| `_draw_regs_wires()` | [qiskit/visualization/circuit/matplotlib.py:1090-1239]() | Draw register labels and wire lines |
| `_draw_ops()` | [qiskit/visualization/circuit/matplotlib.py:1241-1559]() | Dispatch to specific gate drawing methods |
| `_gate()` | [qiskit/visualization/circuit/matplotlib.py:1561-1820]() | Draw single-qubit gate boxes |
| `_multiqubit_gate()` | [qiskit/visualization/circuit/matplotlib.py:1822-2116]() | Draw multi-qubit gate boxes |
| `_control_gate()` | [qiskit/visualization/circuit/matplotlib.py:2118-2390]() | Draw control dots and lines |
| `_measure()` | [qiskit/visualization/circuit/matplotlib.py:2531-2644]() | Draw measurement symbols |

### MatplotlibDrawer Text Width Calculation

The drawer calculates text widths for proper gate sizing using the `_char_list` dictionary at [qiskit/visualization/circuit/matplotlib.py:160-254](), which maps characters to their display widths in the chosen font. The method `_get_text_width()` at [qiskit/visualization/circuit/matplotlib.py:846-877]() uses this mapping.

### Control Flow Gate Support

For control flow operations (`IfElseOp`, `ForLoopOp`, `WhileLoopOp`, `SwitchCaseOp`), the drawer creates nested `MatplotlibDrawer` instances stored in `self._flow_drawers`. The logic for this is in `_get_layer_widths()` at [qiskit/visualization/circuit/matplotlib.py:489-641]().

Sources: [qiskit/visualization/circuit/matplotlib.py:1-3014](), [qiskit/visualization/circuit/circuit_visualization.py:457-507](), [test/visual/mpl/circuit/test_circuit_matplotlib_drawer.py:1-1433]()

## LaTeX Drawing Backend

The LaTeX backend generates high-quality output using the Qcircuit LaTeX package. The implementation is in the `QCircuitImage` class at [qiskit/visualization/circuit/latex.py:44-801]().

### LaTeX Compilation Pipeline

```mermaid
flowchart LR
    QCircuitImage["QCircuitImage<br/>latex.py:44"]
    latex_method["latex()<br/>latex.py:163"]
    LaTeXSource["LaTeX source string"]
    
    subgraph "Compilation (latex_source output)"
        Return["Return source string"]
    end
    
    subgraph "Compilation (latex output)"
        pdflatex["pdflatex<br/>Compile TeX to PDF"]
        pdftocairo["pdftocairo<br/>Convert PDF to image"]
        PILImage["PIL.Image"]
        _trim["_trim()<br/>utils.py:19<br/>Crop whitespace"]
    end
    
    QCircuitImage --> latex_method
    latex_method --> LaTeXSource
    
    LaTeXSource -->|"output='latex_source'"| Return
    LaTeXSource -->|"output='latex'"| pdflatex
    pdflatex --> pdftocairo
    pdftocairo --> PILImage
    PILImage --> _trim
```

### QCircuitImage Class Methods

| Method | Location | Purpose |
|--------|----------|---------|
| `__init__()` | [qiskit/visualization/circuit/latex.py:53-162]() | Initialize LaTeX parameters and wire map |
| `latex()` | [qiskit/visualization/circuit/latex.py:163-203]() | Generate complete LaTeX document |
| `_initialize_latex_array()` | [qiskit/visualization/circuit/latex.py:205-259]() | Set up 2D array for LaTeX commands |
| `_build_latex_array()` | [qiskit/visualization/circuit/latex.py:261-512]() | Populate array with gate commands |
| `_get_image_depth()` | [qiskit/visualization/circuit/latex.py:514-547]() | Calculate circuit depth |
| `_draw_regs_sub()` | [qiskit/visualization/circuit/latex.py:549-626]() | Generate register labels |
| `_draw_ops()` | [qiskit/visualization/circuit/latex.py:628-801]() | Generate gate LaTeX commands |

### LaTeX Dependencies

The LaTeX backend requires:
- **pylatexenc**: For UTF-8 to LaTeX conversion (checked via `@_optionals.HAS_PYLATEX.require_in_instance` at [qiskit/visualization/circuit/matplotlib.py:90]())
- **pdflatex**: LaTeX compiler
- **pdftocairo** or **poppler**: PDF to image conversion
- **PIL/Pillow**: Image manipulation (checked via `_optionals.HAS_PIL` at [qiskit/visualization/utils.py:18]())

The actual compilation is performed in `_latex_circuit_drawer()` at [qiskit/visualization/circuit/circuit_visualization.py:514-576]() using subprocess calls to external tools.

Sources: [qiskit/visualization/circuit/latex.py:1-801](), [qiskit/visualization/circuit/circuit_visualization.py:514-624](), [qiskit/visualization/utils.py:18-29](), [test/python/visualization/test_circuit_latex.py:1-633]()

## Common Customization Options

Across all drawing backends, several common options allow for customization of the output:

| Parameter | Description | Default |
|-----------|-------------|---------|
| `output` | Backend to use (`text`, `mpl`, `latex`, `latex_source`) | `text` |
| `style` | Visual style (`iqp`, `iqp-dark`, `textbook`, `clifford`, `bw`) | `iqp` |
| `scale` | Image scaling factor | `1.0` |
| `reverse_bits` | Reverse bit order in registers | `False` |
| `plot_barriers` | Draw barriers in the circuit | `True` |
| `initial_state` | Show \|0⟩ state markers | `False` |
| `cregbundle` | Bundle classical registers | Format-dependent |
| `fold` | Circuit folding for wide circuits | Format-dependent |
| `with_layout` | Show layout information | `True` |
| `expr_len` | Maximum length for classical expression strings | `30` |
| `measure_arrows` | Draw arrows from measurements to classical bits | `False` (text), `True` (mpl, latex) |
| `barrier_label_len` | Maximum length for barrier labels | `16` |

Sources: [qiskit/visualization/circuit/circuit_visualization.py:56-203]()

## Style System

The matplotlib and LaTeX backends use style dictionaries defined by `MPLStyleDict` at [qiskit/visualization/circuit/qcstyle.py:23-71]() and loaded via `load_style()` at [qiskit/visualization/style.py:1-134]().

### Style Classes

| Class | Location | Purpose |
|-------|----------|---------|
| `MPLStyleDict` | [qiskit/visualization/circuit/qcstyle.py:23-71]() | Dictionary subclass with field validation and abbreviations |
| `MPLDefaultStyle` | [qiskit/visualization/circuit/qcstyle.py:73-131]() | Loads default `iqp` style from JSON file |

### Style Loading

```mermaid
flowchart LR
    style_param["style parameter"]
    
    subgraph "Style Resolution"
        name["String: 'iqp', 'textbook', etc.<br/>Load from styles/ directory"]
        path["String: 'my_style.json'<br/>Load from filesystem"]
        dict["Dict: Custom style dict"]
    end
    
    load_style["load_style()<br/>style.py"]
    MPLStyleDict_obj["MPLStyleDict object"]
    
    style_param -->|"str"| name
    style_param -->|"str (path)"| path
    style_param -->|"dict"| dict
    
    name --> load_style
    path --> load_style
    dict --> load_style
    
    load_style --> MPLStyleDict_obj
```

### Predefined Styles

Predefined styles are stored as JSON files in `qiskit/visualization/circuit/styles/`:
- `iqp.json`: Default style with purple gates
- `iqp-dark.json`: Dark background variant
- `textbook.json`: Classic textbook style
- `clifford.json`: Blue/green Clifford gates
- `bw.json`: Black and white for printing

### Style Parameters

The `MPLStyleDict.VALID_FIELDS` at [qiskit/visualization/circuit/qcstyle.py:30-50]() defines allowed parameters:

| Parameter | Type | Default | Purpose |
|-----------|------|---------|---------|
| `textcolor` (`tc`) | color | `"#000000"` | Color for general text |
| `gatetextcolor` (`gt`) | color | `"#000000"` | Color for text inside gates |
| `subtextcolor` (`sc`) | color | `"#000000"` | Color for subscripts/params |
| `linecolor` (`lc`) | color | `"#000000"` | Color for quantum wires |
| `creglinecolor` (`cc`) | color | `"#778899"` | Color for classical wires |
| `gatefacecolor` (`gc`) | color | `"#BB8BFF"` | Default gate fill color |
| `barrierfacecolor` (`bc`) | color | `"#666666"` | Barrier line color |
| `backgroundcolor` (`bg`) | color | `"#FFFFFF"` | Background color |
| `edgecolor` (`ec`) | color | `"#000000"` | Gate border color (bw style) |
| `fontsize` (`fs`) | int | `13` | Main font size |
| `subfontsize` (`sfs`) | int | `8` | Subscript font size |

Sources: [qiskit/visualization/circuit/qcstyle.py:1-131](), [qiskit/visualization/style.py:1-134]()

## Working with Circuit Drawings Programmatically

The circuit drawing function returns different objects depending on the backend:

1. `text`: Returns a `TextDrawing` object that can be printed or converted to a string.
2. `mpl`: Returns a `matplotlib.figure.Figure` object for further manipulation.
3. `latex`: Returns a `PIL.Image` object.
4. `latex_source`: Returns a string containing LaTeX source code.

### Example Usage Flow

```mermaid
flowchart LR
    Circuit["QuantumCircuit"] -->|"draw(output='text')"| TextDrawing["TextDrawing"]
    Circuit -->|"draw(output='mpl')"| Figure["matplotlib.figure.Figure"]
    Circuit -->|"draw(output='latex')"| Image["PIL.Image"]
    Circuit -->|"draw(output='latex_source')"| LaTeXCode["LaTeX string"]
    
    TextDrawing -->|"print()"| ConsoleOutput["Console Output"]
    Figure -->|"savefig()"| ImageFile["Image File"]
    Figure -->|"show()"| InteractiveWindow["Interactive Window"]
    Image -->|"save()"| ImageFile
    LaTeXCode -->|"write to file"| TexFile["TeX File"]
    TexFile -->|"compile"| PDF["PDF Document"]
```

Sources: [qiskit/visualization/circuit/circuit_visualization.py:175-187]()

## Configuration and User Settings

The circuit drawer reads default settings from the user configuration file (usually `~/.qiskit/settings.conf`), including:

- Default drawing backend (`circuit_drawer` setting) at [qiskit/visualization/circuit/circuit_visualization.py:133-135]().
- Bit ordering (`circuit_reverse_bits` setting) at [qiskit/visualization/circuit/circuit_visualization.py:143-145]().
- Display of idle wires (`circuit_idle_wires` setting) at [qiskit/visualization/circuit/circuit_visualization.py:159-161]().

Sources: [qiskit/visualization/circuit/circuit_visualization.py:37-38](), [qiskit/visualization/circuit/circuit_visualization.py:128-170]()

## Utility Functions

The circuit drawing system uses utility functions in [qiskit/visualization/circuit/_utils.py:1-594]() to facilitate the drawing process across all backends.

### Core Utility Functions

| Function | Location | Purpose |
|----------|----------|---------|
| `get_gate_ctrl_text()` | [qiskit/visualization/circuit/_utils.py:53-138]() | Extract gate name, control label, and raw text |
| `get_param_str()` | [qiskit/visualization/circuit/_utils.py:141-175]() | Format gate parameters as strings using `pi_check()` |
| `get_wire_map()` | [qiskit/visualization/circuit/_utils.py:178-205]() | Create dict mapping bits to wire index |
| `get_bit_reg_index()` | [qiskit/visualization/circuit/_utils.py:222-238]() | Get register and indices for a bit |
| `get_wire_label()` | [qiskit/visualization/circuit/_utils.py:241-315]() | Generate wire label text (e.g., `"q_0"`, `"q_0 → 1"`) |
| `_get_layered_instructions()` | [qiskit/visualization/circuit/_utils.py:383-594]() | Convert `QuantumCircuit` to layered list of `DAGOpNode` objects |

### Layering Algorithm

The `_get_layered_instructions()` function at [qiskit/visualization/circuit/_utils.py:383-594]() performs a critical task: converting the circuit's linear instruction list into layers for visualization. It:

1. Converts circuit to `DAGCircuit` at [qiskit/visualization/circuit/_utils.py:429]().
2. Performs topological layering based on wire dependencies.
3. Handles control flow operations recursively.
4. Returns `(qubits, clbits, nodes)` tuple where `nodes` is a list of layers.

Sources: [qiskit/visualization/circuit/_utils.py:1-594](), [test/python/visualization/test_circuit_text_drawer.py:187-237]()

## Advanced Features

### Control Flow Operations

All backends support visualization of control flow operations (`IfElseOp`, `ForLoopOp`, `WhileLoopOp`, `SwitchCaseOp`). The `text` backend uses markers like `If-0` and `End-0` at [qiskit/visualization/circuit/text.py:48-50](). The `mpl` backend uses nested drawers stored in `self._flow_drawers` at [qiskit/visualization/circuit/matplotlib.py:153]().

### Annotated Operations

The drawer represents operation modifiers like inverse, control, and power. These are canonicalized using `_canonicalize_modifiers` at [qiskit/visualization/circuit/text.py:29]() and [qiskit/visualization/circuit/matplotlib.py:40]().

### Physical Layout Information

When `with_layout=True`, the drawer displays the mapping between virtual qubits and physical qubits. The wire label generation in `get_wire_label()` at [qiskit/visualization/circuit/_utils.py:241-315]() handles formatting like `q_0 → 1`. The layout is applied in the `__init__` methods of each drawer:
- `TextDrawing`: [qiskit/visualization/circuit/text.py:723-729]()
- `MatplotlibDrawer`: [qiskit/visualization/circuit/matplotlib.py:125-131]()
- `QCircuitImage`: [qiskit/visualization/circuit/latex.py:125-131]()

Sources: [qiskit/visualization/circuit/_utils.py:241-315](), [test/visual/mpl/circuit/test_circuit_matplotlib_drawer.py:619-680]()

---

# Page: Serialization Formats

# Serialization Formats

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/circuit/src/classical/expr/unary.rs](crates/circuit/src/classical/expr/unary.rs)
- [qiskit/circuit/classical/expr/__init__.py](qiskit/circuit/classical/expr/__init__.py)
- [qiskit/circuit/classical/expr/constructors.py](qiskit/circuit/classical/expr/constructors.py)
- [qiskit/circuit/classical/expr/expr.py](qiskit/circuit/classical/expr/expr.py)
- [qiskit/circuit/classical/expr/visitors.py](qiskit/circuit/classical/expr/visitors.py)
- [qiskit/qasm3/__init__.py](qiskit/qasm3/__init__.py)
- [qiskit/qasm3/ast.py](qiskit/qasm3/ast.py)
- [qiskit/qasm3/exporter.py](qiskit/qasm3/exporter.py)
- [qiskit/qasm3/printer.py](qiskit/qasm3/printer.py)
- [qiskit/qpy/__init__.py](qiskit/qpy/__init__.py)
- [qiskit/qpy/binary_io/circuits.py](qiskit/qpy/binary_io/circuits.py)
- [qiskit/qpy/binary_io/schedules.py](qiskit/qpy/binary_io/schedules.py)
- [qiskit/qpy/binary_io/value.py](qiskit/qpy/binary_io/value.py)
- [qiskit/qpy/common.py](qiskit/qpy/common.py)
- [qiskit/qpy/formats.py](qiskit/qpy/formats.py)
- [qiskit/qpy/interface.py](qiskit/qpy/interface.py)
- [qiskit/qpy/type_keys.py](qiskit/qpy/type_keys.py)
- [test/python/circuit/classical/test_expr_constructors.py](test/python/circuit/classical/test_expr_constructors.py)
- [test/python/circuit/classical/test_expr_helpers.py](test/python/circuit/classical/test_expr_helpers.py)
- [test/python/circuit/classical/test_expr_properties.py](test/python/circuit/classical/test_expr_properties.py)
- [test/python/circuit/test_circuit_load_from_qpy.py](test/python/circuit/test_circuit_load_from_qpy.py)
- [test/python/circuit/test_circuit_vars.py](test/python/circuit/test_circuit_vars.py)
- [test/python/circuit/test_store.py](test/python/circuit/test_store.py)
- [test/python/qasm3/test_export.py](test/python/qasm3/test_export.py)
- [test/python/qasm3/test_import.py](test/python/qasm3/test_import.py)
- [test/python/qpy/test_circuit_load_from_qpy.py](test/python/qpy/test_circuit_load_from_qpy.py)
- [test/qpy_compat/test_qpy.py](test/qpy_compat/test_qpy.py)

</details>



Qiskit provides several mechanisms for serializing quantum circuits, enabling users to save, share, and interchange circuit definitions. These formats serve different purposes, ranging from preserving the full Qiskit object structure to facilitating interoperability with other quantum computing tools. This page provides a high-level overview of the primary serialization formats supported in Qiskit: QPY, OpenQASM 2, and OpenQASM 3.

## QPY Binary Format

QPY is Qiskit's native binary serialization format for `QuantumCircuit` objects. It is designed to be cross-platform, Python version agnostic, and backwards compatible, ensuring that circuits saved with older Qiskit versions can be loaded by newer ones [qiskit/qpy/__init__.py:20-23](). Unlike generic serialization methods like Python's `pickle`, QPY specifically understands the structure of Qiskit circuits, preserving details that might be lost in other formats [qiskit/qpy/__init__.py:24-32]().

The primary functions for interacting with QPY are `qiskit.qpy.dump()` and `qiskit.qpy.load()` [qiskit/qpy/interface.py:89-96, 252-257](). QPY can serialize various components of a `QuantumCircuit`, including quantum and classical registers, gates, parameters, parameter expressions, and metadata [test/python/circuit/test_circuit_load_from_qpy.py:127-205](). It also supports complex structures like control-flow operations and custom instructions [qiskit/qpy/binary_io/circuits.py:31-45]().

### Code Entity Mapping: QPY Serialization

The following diagram associates high-level serialization concepts with the specific code entities in the `qiskit.qpy` module.

```mermaid
graph LR
    subgraph "Natural Language Space"
        BinaryIO["Binary File/Stream"]
        CircuitObj["QuantumCircuit Object"]
        Serialization["Serialization Process"]
        Deserialization["Deserialization Process"]
    end

    subgraph "Code Entity Space"
        dump_func["qiskit.qpy.dump()"]
        load_func["qiskit.qpy.load()"]
        CircuitData["qiskit.qpy.binary_io.circuits.write_circuit()"]
        ValueIO["qiskit.qpy.binary_io.value.dumps_value()"]
        HeaderStruct["qiskit.qpy.formats.FILE_HEADER"]
    end

    CircuitObj --> dump_func
    dump_func --> Serialization
    Serialization --> CircuitData
    CircuitData --> ValueIO
    ValueIO --> HeaderStruct
    HeaderStruct --> BinaryIO
    
    BinaryIO --> load_func
    load_func --> Deserialization
    Deserialization --> CircuitObj
```
Sources: [qiskit/qpy/interface.py:89-96](), [qiskit/qpy/binary_io/circuits.py:506-510](), [qiskit/qpy/binary_io/value.py:541-545](), [qiskit/qpy/formats.py:37-45]()

QPY maintains versioning to manage compatibility. The current QPY format version is `17` [qiskit/qpy/common.py:26](), and the minimum compatible version for loading is `13` [qiskit/qpy/common.py:27](). This ensures that QPY files generated with a specific Qiskit version can generally be loaded by newer versions, though loading with older versions is not officially supported [qiskit/qpy/__init__.py:133-137]().

For details on the internal structure, versioning, and the Rust implementation of QPY, see [QPY Binary Format](#8.1).

## OpenQASM 2 and 3

OpenQASM (Open Quantum Assembly Language) is a widely adopted text-based intermediate representation for quantum circuits. Qiskit provides capabilities to export circuits to both OpenQASM 2 and OpenQASM 3 formats.

### OpenQASM 2

Qiskit supports exporting `QuantumCircuit` objects to OpenQASM 2. This format is suitable for representing basic quantum circuits with gates, measurements, and classical registers. It includes standard gates from `stdgates.inc` (or the older `qelib1.inc`) and can define custom gates for composite operations [qiskit/qasm3/exporter.py:196-197]().

### OpenQASM 3

OpenQASM 3 is an evolution of OpenQASM 2, offering enhanced capabilities for classical control flow, classical expressions, and more flexible circuit definitions. Qiskit provides an `Exporter` class in `qiskit.qasm3.exporter` to convert `QuantumCircuit` objects into OpenQASM 3 format [qiskit/qasm3/exporter.py:191-192]().

### Code Entity Mapping: OpenQASM 3 Export

The following diagram maps the OpenQASM 3 export workflow to the internal AST and Printer classes.

```mermaid
graph TD
    subgraph "Natural Language Space"
        QC["QuantumCircuit"]
        AST["Abstract Syntax Tree"]
        Text["QASM 3 String"]
    end

    subgraph "Code Entity Space"
        Exporter["qiskit.qasm3.exporter.Exporter"]
        ASTNodes["qiskit.qasm3.ast.Program"]
        Printer["qiskit.qasm3.printer.BasicPrinter"]
    end

    QC --> Exporter
    Exporter --> ASTNodes
    ASTNodes --> Printer
    Printer --> Text
```
Sources: [qiskit/qasm3/exporter.py:191-192](), [qiskit/qasm3/ast.py:79-89](), [qiskit/qasm3/printer.py:64-92]()

Key features supported by the OpenQASM 3 exporter include:
*   **Classical Expressions**: Representation of complex classical logic using `qiskit.circuit.classical.expr` [qiskit/qasm3/exporter.py:47]().
*   **Control Flow**: Support for advanced statements like `IfElseOp`, `ForLoopOp`, `WhileLoopOp`, and `SwitchCaseOp` [qiskit/qasm3/exporter.py:48-58]().
*   **Parameterized Circuits**: Handling of `Parameter` and `ParameterExpression` objects [qiskit/qasm3/exporter.py:36-37]().
*   **Custom Gate Definitions**: Generation of `gate` blocks for composite instructions [test/python/qasm3/test_export.py:193-197]().

The exporter also handles register aliasing and implicit `defcal` statements for hardware-level definitions [qiskit/qasm3/exporter.py:68-114, 199-200]().

| Feature | OpenQASM 2 | OpenQASM 3 | QPY |
| :--- | :--- | :--- | :--- |
| **Format** | Text | Text | Binary |
| **Classical Logic** | Basic (c_if) | Full Expression Support | Full Qiskit Expr Support |
| **Control Flow** | Limited | loops, switch, if-else | Full Qiskit Support |
| **Compatibility** | High (Interop) | High (Interop) | Qiskit Native |
| **Implementation** | Python/Rust | Python/Rust | Python/Rust |

For a detailed discussion on OpenQASM 2 parsing and export, OpenQASM 3 export with classical expression support, and the Rust-based parsers, refer to [OpenQASM 2 and 3](#8.2).

Sources: [qiskit/qpy/common.py:26-27](), [qiskit/qasm3/exporter.py:47-58](), [qiskit/qasm3/exporter.py:191-205](), [qiskit/qasm3/ast.py:79-89](), [qiskit/qasm3/printer.py:64-92](), [qiskit/qpy/interface.py:89-96](), [qiskit/qpy/binary_io/circuits.py:31-45]()

---

# Page: QPY Binary Format

# QPY Binary Format

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/circuit/src/instruction.rs](crates/circuit/src/instruction.rs)
- [crates/qpy/Cargo.toml](crates/qpy/Cargo.toml)
- [crates/qpy/src/circuit_reader.rs](crates/qpy/src/circuit_reader.rs)
- [crates/qpy/src/circuit_writer.rs](crates/qpy/src/circuit_writer.rs)
- [crates/qpy/src/expr.rs](crates/qpy/src/expr.rs)
- [crates/qpy/src/params.rs](crates/qpy/src/params.rs)
- [crates/qpy/src/py_methods.rs](crates/qpy/src/py_methods.rs)
- [crates/qpy/src/value.rs](crates/qpy/src/value.rs)
- [qiskit/qpy/__init__.py](qiskit/qpy/__init__.py)
- [qiskit/qpy/binary_io/circuits.py](qiskit/qpy/binary_io/circuits.py)
- [qiskit/qpy/binary_io/schedules.py](qiskit/qpy/binary_io/schedules.py)
- [qiskit/qpy/binary_io/value.py](qiskit/qpy/binary_io/value.py)
- [qiskit/qpy/common.py](qiskit/qpy/common.py)
- [qiskit/qpy/formats.py](qiskit/qpy/formats.py)
- [qiskit/qpy/interface.py](qiskit/qpy/interface.py)
- [qiskit/qpy/type_keys.py](qiskit/qpy/type_keys.py)
- [test/python/circuit/test_circuit_load_from_qpy.py](test/python/circuit/test_circuit_load_from_qpy.py)
- [test/python/qpy/test_circuit_load_from_qpy.py](test/python/qpy/test_circuit_load_from_qpy.py)
- [test/python/qpy/test_roundtrip.py](test/python/qpy/test_roundtrip.py)
- [test/qpy_compat/dockerfile](test/qpy_compat/dockerfile)
- [test/qpy_compat/get_forward_compat_versions.py](test/qpy_compat/get_forward_compat_versions.py)
- [test/qpy_compat/get_versions.py](test/qpy_compat/get_versions.py)
- [test/qpy_compat/process_forward_version.sh](test/qpy_compat/process_forward_version.sh)
- [test/qpy_compat/process_version.sh](test/qpy_compat/process_version.sh)
- [test/qpy_compat/process_version_with_venv.sh](test/qpy_compat/process_version_with_venv.sh)
- [test/qpy_compat/qpy_test_constraints.txt](test/qpy_compat/qpy_test_constraints.txt)
- [test/qpy_compat/qpy_test_constraints25.txt](test/qpy_compat/qpy_test_constraints25.txt)
- [test/qpy_compat/qpy_version_utils.py](test/qpy_compat/qpy_version_utils.py)
- [test/qpy_compat/run_tests.sh](test/qpy_compat/run_tests.sh)
- [test/qpy_compat/test_qpy.py](test/qpy_compat/test_qpy.py)

</details>



QPY is a binary serialization format designed for `qiskit.circuit.QuantumCircuit` objects. Its primary purpose is to provide a cross-platform, Python version-agnostic, and forward-compatible mechanism for saving and transferring `QuantumCircuit` instances while preserving their full Qiskit object structure. This distinguishes it from other serialization methods like OpenQASM, which may lead to information loss, or Python's `pickle`, which is version-specific and potentially insecure [qiskit/qpy/__init__.py:20-32]().

## Basic Usage

The QPY format provides two main user-facing functions: `qiskit.qpy.dump()` for writing QPY data to a file-like object and `qiskit.qpy.load()` for loading circuits from QPY data [qiskit/qpy/__init__.py:37-41]().

```python
from qiskit.circuit import QuantumCircuit
from qiskit import qpy
import io

# Create a QuantumCircuit
qc = QuantumCircuit(2, name='Bell', metadata={'test': True})
qc.h(0)
qc.cx(0, 1)
qc.measure_all()

# Dump to a BytesIO object (simulating a file)
qpy_file = io.BytesIO()
qpy.dump(qc, qpy_file)

# Seek to the beginning of the file-like object to read
qpy_file.seek(0)

# Load the circuit
new_qc = qpy.load(qpy_file)[0]

# Multiple circuits can be dumped and loaded as a list
qpy_file_multi = io.BytesIO()
qpy.dump([qc] * 20, qpy_file_multi)
qpy_file_multi.seek(0)
twenty_new_bells = qpy.load(qpy_file_multi)
```
Sources: [qiskit/qpy/__init__.py:64-95]()

## QPY Compatibility and Versioning

QPY is designed for forward compatibility, meaning a QPY file generated by an older Qiskit version should be loadable by any newer Qiskit version. However, loading a QPY file with an older Qiskit version than the one that generated it is not supported and may not work [qiskit/qpy/__init__.py:133-137]().

The current QPY format version is exposed as `qiskit.qpy.QPY_VERSION`, and the minimum compatible version for dumping is `qiskit.qpy.QPY_COMPATIBILITY_VERSION` [qiskit/qpy/__init__.py:116-127](). The Rust implementation supports reading QPY files from `QPY_RUST_READ_MIN_VERSION` (currently 13) and writing from `QPY_RUST_WRITE_MIN_VERSION` (currently 17) [qiskit/qpy/common.py:28-29]().

When dumping, a specific `version` can be provided to ensure compatibility with older Qiskit releases. If an older version is specified, but the circuit contains features not supported by that version, an `UnsupportedFeatureForVersion` error is raised [qiskit/qpy/__init__.py:147-150]().

Metadata and custom `Annotation` objects are serialized and deserialized using user-supplied classes, and their compatibility depends on these custom implementations [qiskit/qpy/__init__.py:143-146]().

### Symengine Compatibility Note

Prior to Qiskit 1.2.4, using `use_symengine=True` during `qpy.dump()` for `ParameterExpression` objects could cause compatibility issues. Loading such files with Qiskit versions between 0.46.0 and 1.2.2 required matching `symengine` versions between the generating and loading environments. Qiskit 1.2.4 and later can load QPY files generated with Qiskit >= 0.46.0 regardless of `symengine` version, with some caveats for Qiskit 0.45.x. It is generally safer to set `use_symengine=False` when serializing for historical compatibility [qiskit/qpy/__init__.py:153-175]().

Sources: [qiskit/qpy/__init__.py:116-175](), [qiskit/qpy/common.py:26-29](), [test/python/qpy/test_circuit_load_from_qpy.py:78-88]()

## QPY File Structure

A QPY file begins with a file header, followed by a sequence of serialized `QuantumCircuit` objects. The header contains magic bytes, the QPY version, and information about the Qiskit version that generated the file [qiskit/qpy/formats.py:10-20]().

### File Header

The file header structure varies slightly across QPY versions. For example, `FILE_HEADER_V10` includes fields for `qpy_version`, `qiskit_version_major`, `qiskit_version_minor`, and `qiskit_version_patch` [qiskit/qpy/formats.py:10-16]().

```mermaid
graph TD
    A["QPY File"] --> B{"FILE_HEADER_V10"};
    B --> C["preamble: 'QISKIT'"];
    B --> D["qpy_version"];
    B --> E["qiskit_version (Major, Minor, Patch)"];
    B --> F["num_circuits"];
    B --> G["reserved"];
    A --> H["Circuit 1 Data"];
    A --> I["Circuit 2 Data"];
    A --> J["..."];
```
**Diagram: QPY File Structure Overview**
Sources: [qiskit/qpy/formats.py:10-20](), [test/python/qpy/test_circuit_load_from_qpy.py:28-29]()

### Circuit Header

Each `QuantumCircuit` within the QPY file has its own header, which includes details like the circuit's name, global phase, number of qubits, classical bits, registers, instructions, and metadata size [qiskit/qpy/formats.py:22-36]().

```mermaid
graph TD
    A["Circuit Data"] --> B{"CIRCUIT_HEADER_V12"};
    B --> C["name_size"];
    B --> D["global_phase_type"];
    B --> E["global_phase_size"];
    B --> F["num_qubits"];
    B --> G["num_clbits"];
    B --> H["num_registers"];
    B --> I["num_instructions"];
    B --> J["num_vars"];
    B --> K["metadata_size"];
    B --> L["name (UTF-8)"];
    B --> M["global_phase value"];
    B --> N["metadata (JSON)"];
    A --> O["Registers Data"];
    A --> P["Instructions Data"];
    A --> Q["Layout Data"];
    A --> R["Annotations Data"];
```
**Diagram: QuantumCircuit Serialization Structure**
Sources: [qiskit/qpy/formats.py:22-36](), [qiskit/qpy/binary_io/circuits.py:128-151]()

## Python Implementation

The Python implementation of QPY serialization is located in `qiskit.qpy`. The core functions are `dump()` and `load()` in `qiskit/qpy/interface.py`.

### `qiskit.qpy.dump()`

The `dump()` function takes one or more `QuantumCircuit` objects and a file-like object, then writes their binary representation to the file [qiskit/qpy/interface.py:89-96]().

1.  **Header Writing**: It first writes the overall QPY file header, including the QPY version and Qiskit version [qiskit/qpy/interface.py:195-201]().
2.  **Circuit Iteration**: For each `QuantumCircuit` provided:
    *   It writes a circuit-specific header containing its name, global phase, bit counts, instruction count, and metadata size [qiskit/qpy/binary_io/circuits.py:200-222]().
    *   **Registers**: Quantum and classical registers are serialized, including their names and the UUIDs of their constituent bits [qiskit/qpy/binary_io/circuits.py:224-240]().
    *   **Instructions**: Each instruction within the circuit is serialized. This involves handling various instruction types, including standard gates, custom gates, and control flow operations (`IfElseOp`, `WhileLoopOp`, `SwitchCaseOp`) [qiskit/qpy/binary_io/circuits.py:242-260](). Parameters within instructions are also serialized, supporting `Parameter`, `ParameterVector`, and `ParameterExpression` [qiskit/qpy/binary_io/value.py:182-218]().
    *   **Layout**: If a `TranspileLayout` is present, it is serialized [qiskit/qpy/binary_io/circuits.py:262-270]().
    *   **Annotations**: Custom `Annotation` objects are serialized using user-provided `QPYSerializer` factories [qiskit/qpy/binary_io/circuits.py:62-96]().

### `qiskit.qpy.load()`

The `load()` function reads QPY binary data from a file-like object and reconstructs the `QuantumCircuit` objects [qiskit/qpy/interface.py:219-225]().

1.  **Header Reading**: It reads the QPY file header to determine the QPY version and checks for compatibility [qiskit/qpy/interface.py:227-230]().
2.  **Circuit Iteration**: It iterates through the circuits stored in the file:
    *   It reads the circuit-specific header to get basic circuit properties [qiskit/qpy/binary_io/circuits.py:128-175]().
    *   **Registers**: Quantum and classical registers are reconstructed based on their serialized data [qiskit/qpy/binary_io/circuits.py:300-316]().
    *   **Instructions**: Instructions are deserialized, mapping serialized data back to Qiskit's instruction classes [qiskit/qpy/binary_io/circuits.py:318-336]().
    *   **Layout**: If layout data is present, the `TranspileLayout` is reconstructed [qiskit/qpy/binary_io/circuits.py:338-346]().

### Key Data Flow and Components

*   **`qiskit.qpy.formats`**: Defines the `namedtuple` structures and `struct` packing strings for various QPY data blocks (e.g., `FILE_HEADER`, `CIRCUIT_HEADER`) [qiskit/qpy/formats.py]().
*   **`qiskit.qpy.common`**: Provides utility functions for reading and writing generic typed data, sequences, and mappings [qiskit/qpy/common.py:33-187]().
*   **`qiskit.qpy.binary_io.value`**: Handles the serialization of various value types, including NumPy arrays and `ParameterExpression` objects [qiskit/qpy/binary_io/value.py:13-37](). It uses a replay-based mechanism for `ParameterExpression` to reconstruct the expression tree [qiskit/qpy/binary_io/value.py:160-179]().

```mermaid
graph TD
    A["QuantumCircuit"] -->|"dump()"| B["qiskit.qpy.interface:dump"];
    B --> C["qiskit.qpy.binary_io.circuits:dump_circuit"];
    C --> D["qiskit.qpy.binary_io.value:dumps_value"];
    D --> E["Binary Stream"];
    E -->|"load()"| F["qiskit.qpy.interface:load"];
    F --> G["qiskit.qpy.binary_io.circuits:load_circuit"];
    G --> H["qiskit.qpy.binary_io.value:loads_value"];
    H --> I["Reconstructed QuantumCircuit"];
```
**Diagram: Python QPY Serialization/Deserialization Data Flow**
Sources: [qiskit/qpy/interface.py:89-225](), [qiskit/qpy/binary_io/circuits.py](), [qiskit/qpy/binary_io/value.py]()

## Rust Implementation

Qiskit includes a Rust implementation for QPY serialization and deserialization for performance. This implementation is exposed to Python via PyO3.

### Key Modules and Structures

*   **`crates/qpy/src/formats.rs`**: Defines the binary data structures used for QPY serialization, annotated with `#[binrw]` for automatic binary reading and writing [crates/qpy/src/value.rs:40-45]().
*   **`crates/qpy/src/value.rs`**: Handles the packing and unpacking of various value types categorized by the `ValueType` enum [crates/qpy/src/value.rs:137-155]().
    *   `QPYWriteData` and `QPYReadData` structs manage global state during serialization and deserialization, including the `CircuitData` and `AnnotationHandler` [crates/qpy/src/value.rs:112-130]().
*   **`crates/qpy/src/circuit_writer.rs`**: Implements the logic for serializing a `QuantumCircuit`.
    *   `pack_instructions()`: Iterates through circuit instructions and converts them into `formats::CircuitInstructionV2Pack` objects [crates/qpy/src/circuit_writer.rs:87-113]().
    *   `pack_condition()`: Serializes conditional statements associated with instructions [crates/qpy/src/circuit_writer.rs:138-183]().
*   **`crates/qpy/src/circuit_reader.rs`**: Implements the logic for deserializing QPY binary data back into a `QuantumCircuit`.
    *   `deserialize_standard_instruction()`: Handles the deserialization of common instructions like `Barrier`, `Measure`, and `Reset` [crates/qpy/src/circuit_reader.rs:106-144]().
    *   `unpack_condition()`: Deserializes conditional statements [crates/qpy/src/circuit_reader.rs:146-171]().

### Rust Serialization Process

1.  **`dump_qpy` (Python entry point)**: Receives a `PyCircuitData` and a file-like object.
2.  **`pack_circuit`**: Orchestrates the serialization using `QPYWriteData` [crates/qpy/src/value.rs:112-118]().
    *   It packs the circuit's header, registers, and instructions.
    *   It handles special cases like `UnitaryGate` and control flow operations [crates/qpy/src/circuit_writer.rs:39-44]().
    *   Custom operations are recognized via `recognize_custom_operation` [crates/qpy/src/circuit_writer.rs:51-55]().

### Rust Deserialization Process

1.  **`load_qpy` (Python entry point)**: Returns a list of `PyCircuitData` objects.
2.  **`unpack_circuit`**: Reconstructs the `QuantumCircuit` from binary data [crates/qpy/src/circuit_reader.rs:36-37]().
    *   It uses `QPYReadData` to manage deserialization state [crates/qpy/src/value.rs:122-130]().
    *   It reconstructs `Qubit` and `Clbit` objects and their associated registers [crates/qpy/src/circuit_reader.rs:31-33]().
    *   It maps standard gate names to `StandardInstruction` variants [crates/qpy/src/circuit_reader.rs:106-144]().

```mermaid
graph TD
    A["CircuitData (Rust)"] -->|"pack_circuit"| B["crates/qpy/src/circuit_writer:pack_instructions"];
    B --> C["crates/qpy/src/value:pack_generic_value"];
    C --> D["Binary Stream"];
    D -->|"unpack_circuit"| E["crates/qpy/src/circuit_reader:unpack_circuit"];
    E --> F["crates/qpy/src/value:unpack_generic_value"];
    F --> G["Reconstructed CircuitData"];
```
**Diagram: Rust QPY Serialization/Deserialization Data Flow**
Sources: [crates/qpy/src/circuit_writer.rs](), [crates/qpy/src/circuit_reader.rs](), [crates/qpy/src/value.rs]()

Sources: [qiskit/qpy/__init__.py](), [qiskit/qpy/interface.py](), [qiskit/qpy/common.py](), [qiskit/qpy/formats.py](), [qiskit/qpy/binary_io/circuits.py](), [qiskit/qpy/binary_io/value.py](), [crates/qpy/src/value.rs](), [crates/qpy/src/circuit_writer.rs](), [crates/qpy/src/circuit_reader.rs]()

---

# Page: OpenQASM 2 and 3

# OpenQASM 2 and 3

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.mergify.yml](.mergify.yml)
- [Cargo.lock](Cargo.lock)
- [Cargo.toml](Cargo.toml)
- [crates/accelerate/Cargo.toml](crates/accelerate/Cargo.toml)
- [crates/bindgen/include/qiskit/version.h](crates/bindgen/include/qiskit/version.h)
- [crates/circuit/src/classical/expr/unary.rs](crates/circuit/src/classical/expr/unary.rs)
- [crates/qasm2/Cargo.toml](crates/qasm2/Cargo.toml)
- [crates/qasm2/src/bytecode.rs](crates/qasm2/src/bytecode.rs)
- [crates/qasm2/src/expr.rs](crates/qasm2/src/expr.rs)
- [crates/qasm2/src/ext.rs](crates/qasm2/src/ext.rs)
- [crates/qasm2/src/lex.rs](crates/qasm2/src/lex.rs)
- [crates/qasm2/src/lib.rs](crates/qasm2/src/lib.rs)
- [crates/qasm2/src/parse.rs](crates/qasm2/src/parse.rs)
- [crates/qasm3/Cargo.toml](crates/qasm3/Cargo.toml)
- [crates/qasm3/src/build.rs](crates/qasm3/src/build.rs)
- [crates/qasm3/src/expr.rs](crates/qasm3/src/expr.rs)
- [docs/conf.py](docs/conf.py)
- [docs/index.rst](docs/index.rst)
- [docs/release_notes.rst](docs/release_notes.rst)
- [qiskit/VERSION.txt](qiskit/VERSION.txt)
- [qiskit/circuit/classical/expr/__init__.py](qiskit/circuit/classical/expr/__init__.py)
- [qiskit/circuit/classical/expr/constructors.py](qiskit/circuit/classical/expr/constructors.py)
- [qiskit/circuit/classical/expr/expr.py](qiskit/circuit/classical/expr/expr.py)
- [qiskit/circuit/classical/expr/visitors.py](qiskit/circuit/classical/expr/visitors.py)
- [qiskit/circuit/tools/pi_check.py](qiskit/circuit/tools/pi_check.py)
- [qiskit/qasm2/__init__.py](qiskit/qasm2/__init__.py)
- [qiskit/qasm2/parse.py](qiskit/qasm2/parse.py)
- [qiskit/qasm3/__init__.py](qiskit/qasm3/__init__.py)
- [qiskit/qasm3/ast.py](qiskit/qasm3/ast.py)
- [qiskit/qasm3/exporter.py](qiskit/qasm3/exporter.py)
- [qiskit/qasm3/printer.py](qiskit/qasm3/printer.py)
- [qiskit/transpiler/passes/basis/decompose.py](qiskit/transpiler/passes/basis/decompose.py)
- [qiskit/transpiler/passes/optimization/split_2q_unitaries.py](qiskit/transpiler/passes/optimization/split_2q_unitaries.py)
- [releasenotes/notes/pi-check-higher-fraction-integers-16356.yaml](releasenotes/notes/pi-check-higher-fraction-integers-16356.yaml)
- [releasenotes/notes/qasm2-stack-ab9d936670957c78.yaml](releasenotes/notes/qasm2-stack-ab9d936670957c78.yaml)
- [requirements.txt](requirements.txt)
- [setup.py](setup.py)
- [test/python/circuit/classical/test_expr_constructors.py](test/python/circuit/classical/test_expr_constructors.py)
- [test/python/circuit/classical/test_expr_helpers.py](test/python/circuit/classical/test_expr_helpers.py)
- [test/python/circuit/classical/test_expr_properties.py](test/python/circuit/classical/test_expr_properties.py)
- [test/python/circuit/test_bit.py](test/python/circuit/test_bit.py)
- [test/python/circuit/test_circuit_qasm.py](test/python/circuit/test_circuit_qasm.py)
- [test/python/circuit/test_circuit_registers.py](test/python/circuit/test_circuit_registers.py)
- [test/python/circuit/test_circuit_vars.py](test/python/circuit/test_circuit_vars.py)
- [test/python/circuit/test_store.py](test/python/circuit/test_store.py)
- [test/python/circuit/test_tools.py](test/python/circuit/test_tools.py)
- [test/python/qasm2/test_export.py](test/python/qasm2/test_export.py)
- [test/python/qasm2/test_expression.py](test/python/qasm2/test_expression.py)
- [test/python/qasm2/test_parse_errors.py](test/python/qasm2/test_parse_errors.py)
- [test/python/qasm2/test_structure.py](test/python/qasm2/test_structure.py)
- [test/python/qasm3/test_export.py](test/python/qasm3/test_export.py)
- [test/python/qasm3/test_import.py](test/python/qasm3/test_import.py)
- [test/python/transpiler/test_decompose.py](test/python/transpiler/test_decompose.py)
- [test/python/transpiler/test_split_2q_unitaries.py](test/python/transpiler/test_split_2q_unitaries.py)

</details>



This page details Qiskit's capabilities for working with OpenQASM 2 and OpenQASM 3. It covers the parsing and export functionalities for both versions, with a particular focus on OpenQASM 3's support for classical expressions and the underlying Rust-based parsers.

## OpenQASM 2 Export and Parsing

Qiskit provides functionality to export `QuantumCircuit` objects to OpenQASM 2 format and to parse OpenQASM 2 strings back into `QuantumCircuit` objects.

### Exporting to OpenQASM 2

The `qiskit.qasm2.dumps()` function is used to convert a `QuantumCircuit` into an OpenQASM 2 string. This function handles the translation of Qiskit's circuit elements, such as quantum registers, classical registers, gates, and measurements, into their corresponding OpenQASM 2 syntax.

For example, a simple circuit with a `p` gate, `u` gate, `s` gate, `sdg` gate, `cx` gate, `barrier`, and `measure` operations will be translated into the equivalent OpenQASM 2 statements. Composite gates defined within a `QuantumCircuit` are also exported as `gate` definitions in OpenQASM 2. If multiple composite circuits with the same name but different definitions are present, the exporter generates unique names for them by appending their object IDs to avoid conflicts [test/python/circuit/test_circuit_qasm.py:140-174]().

The exporter also handles special values like $\pi$ by converting them into their string representations (e.g., `pi`, `pi/2`) using the `qiskit.circuit.tools.pi_check.pi_check()` function [qiskit/circuit/tools/pi_check.py:32-177]().

```python
from qiskit import QuantumRegister, ClassicalRegister, QuantumCircuit
from qiskit.qasm2 import dumps

qr1 = QuantumRegister(1, "qr1")
qr2 = QuantumRegister(2, "qr2")
cr = ClassicalRegister(3, "cr")
qc = QuantumCircuit(qr1, qr2, cr)
qc.p(0.3, qr1[0])
qc.u(0.3, 0.2, 0.1, qr2[1])
qc.s(qr2[1])
qc.sdg(qr2[1])
qc.cx(qr1[0], qr2[1])
qc.barrier(qr2)
qc.cx(qr2[1], qr1[0])
qc.h(qr2[1])
qc.barrier(qr1, qr2)
qc.measure(qr1[0], cr[0])
qc.measure(qr2[0], cr[1])
qc.measure(qr2[1], cr[2])

qasm_string = dumps(qc)
print(qasm_string)
```

**Output:**
```qasm
OPENQASM 2.0;
include "qelib1.inc";
qreg qr1[1];
qreg qr2[2];
creg cr[3];
p(0.3) qr1[0];
u(0.3,0.2,0.1) qr2[1];
s qr2[1];
sdg qr2[1];
cx qr1[0],qr2[1];
barrier qr2[0],qr2[1];
cx qr2[1],qr1[0];
h qr2[1];
barrier qr1[0],qr2[0],qr2[1];
measure qr1[0] -> cr[0];
measure qr2[0] -> cr[1];
measure qr2[1] -> cr[2];
```

Sources:
* [test/python/circuit/test_circuit_qasm.py:30-69]()
* [test/python/circuit/test_circuit_qasm.py:70-103]()
* [test/python/circuit/test_circuit_qasm.py:140-174]()
* [qiskit/circuit/tools/pi_check.py:32-177]()

### OpenQASM 2 Parsing

Qiskit can parse OpenQASM 2 strings into `QuantumCircuit` objects using `QuantumCircuit.from_qasm_str()`. This method leverages a Rust-based parser for efficient and robust parsing. The parser handles various OpenQASM 2 constructs, including register declarations, gate definitions, and instructions.

The parsing process involves:
1. **Lexing:** The input QASM string is tokenized by the lexer [crates/qasm2/src/lex.rs]().
2. **Parsing:** The tokens are then processed by the parser to build an Abstract Syntax Tree (AST) [crates/qasm2/src/parse.rs]().
3. **Circuit Construction:** The AST is traversed to construct the `QuantumCircuit` object.

The parser supports expressions within gate parameters and handles the `qelib1.inc` include directive, which defines standard gates.

Sources:
* [crates/qasm2/src/lex.rs]()
* [crates/qasm2/src/parse.rs]()

## OpenQASM 3 Export

Qiskit provides a dedicated exporter for OpenQASM 3, located in `qiskit.qasm3.exporter`. This exporter supports a wider range of features compared to the OpenQASM 2 exporter, including classical expressions, control flow operations, and annotations.

### Exporter Class

The core of the OpenQASM 3 export functionality is the `qiskit.qasm3.exporter.Exporter` class [qiskit/qasm3/exporter.py:191-205](). It allows for fine-grained control over the export process through various initialization parameters:
* `includes`: Specifies files to be included in the output (e.g., `stdgates.inc`).
* `basis_gates`: Defines the basic gate set of the backend.
* `disable_constants`: Controls whether numeric parameter values are emitted as floating-point constants or OpenQASM 3 constants (e.g., `pi`).
* `alias_classical_registers` / `allow_aliasing`: Enables or disables the use of `let` statements for classical register aliases.
* `indent`: Specifies the indentation string.
* `experimental`: Enables experimental OpenQASM 3 features using `qiskit.qasm3.ExperimentalFeatures` flags [qiskit/qasm3/__init__.py:46-61]().
* `annotation_handlers`: Custom handlers for `qiskit.circuit.annotation.Annotation` objects.
* `implicit_defcals`: Defines instructions that should be assumed to have `defcal` statements.

The `Exporter` class uses an internal `BasicPrinter` [qiskit/qasm3/printer.py:64-125]() to traverse the OpenQASM 3 AST and write the output to a stream.

### High-Level Export Functions

For convenience, Qiskit provides high-level functions `qiskit.qasm3.dump()` and `qiskit.qasm3.dumps()` [qiskit/qasm3/__init__.py:29-32]().
* `dumps(circuit, **kwargs)`: Exports a `QuantumCircuit` to an OpenQASM 3 string.
* `dump(circuit, file, **kwargs)`: Exports a `QuantumCircuit` to a file-like object.

These functions internally create an `Exporter` instance and call its `dumps()` or `dump()` method.

### OpenQASM 3 AST

The exporter builds an Abstract Syntax Tree (AST) using classes defined in `qiskit.qasm3.ast` [qiskit/qasm3/ast.py:23-28](). This AST represents the structure of the OpenQASM 3 program. Key AST nodes include:
* `Program`: The root of the AST, containing a `Header` and a list of `Statement` objects [qiskit/qasm3/ast.py:81-89]().
* `Header`: Contains `Version` and `Include` statements [qiskit/qasm3/ast.py:92-103]().
* `Statement`: Base class for various OpenQASM 3 statements (e.g., declarations, control flow) [qiskit/qasm3/ast.py:29-44]().
* `Expression`: Base class for all expressions [qiskit/qasm3/ast.py:203-205]().
* `ClassicalType`: Base class for classical types (e.g., `IntType`, `BitType`, `DurationType`) [qiskit/qasm3/ast.py:142-200]().

The `BasicPrinter` then traverses this AST to generate the OpenQASM 3 code [qiskit/qasm3/printer.py:132-158]().

### Classical Expression Support

A significant feature of OpenQASM 3 export is its support for classical expressions. Qiskit's `qiskit.circuit.classical.expr` module provides the necessary components for building these expressions [qiskit/circuit/classical/expr/__init__.py:13-16]().

The expression system is based on a tree representation, where all nodes inherit from `qiskit.circuit.classical.expr.Expr` [qiskit/circuit/classical/expr/__init__.py:38-40](). Key expression nodes include:
* `Var`: Represents a variable, which can be a real-time variable or a wrapper around a `Clbit` or `ClassicalRegister` [qiskit/circuit/classical/expr/__init__.py:48-51]().
* `Value`: Represents literal values (e.g., integers) [qiskit/circuit/classical/expr/__init__.py:53-56]().
* `Unary` and `Binary`: Represent unary and binary operations, respectively [qiskit/circuit/classical/expr/__init__.py:67-72]().
* `Index`: Represents indexing into bit-like types [qiskit/circuit/classical/expr/__init__.py:77-79]().
* `Cast`: Represents type promotions or conversions [qiskit/circuit/classical/expr/__init__.py:88-91]().

The `Exporter` translates Qiskit's internal classical expression representation into the corresponding OpenQASM 3 syntax. This includes handling arithmetic operations, logical operations, comparisons, and bitwise operations.

#### Classical Expression Export Example

```python
from qiskit import QuantumCircuit, ClassicalRegister
from qiskit.circuit.classical import expr
from qiskit.qasm3 import dumps

cr = ClassicalRegister(2, "c")
qc = QuantumCircuit(cr)
qc.add_var(expr.Uint(8), "my_int", 5)
qc.add_var(expr.Bool(), "my_bool", True)

# Example of classical expression
qc.store(cr[0], expr.bit_and(cr[0], cr[1]))
qc.store(cr[1], expr.logic_not(cr[0]))
qc.store(qc.vars["my_int"], expr.add(qc.vars["my_int"], expr.Value(1, expr.Uint(8))))

qasm_string = dumps(qc)
print(qasm_string)
```

**Output:**
```qasm
OPENQASM 3.0;
include "stdgates.inc";
bit[2] c;
uint[8] my_int = 5;
bool my_bool = true;
c[0] = c[0] & c[1];
c[1] = !c[0];
my_int = my_int + 1;
```

Sources:
* [qiskit/qasm3/exporter.py:191-205]()
* [qiskit/qasm3/__init__.py:29-32]()
* [qiskit/qasm3/__init__.py:46-61]()
* [qiskit/qasm3/ast.py:23-28]()
* [qiskit/qasm3/ast.py:81-89]()
* [qiskit/qasm3/ast.py:92-103]()
* [qiskit/qasm3/ast.py:29-44]()
* [qiskit/qasm3/ast.py:203-205]()
* [qiskit/qasm3/ast.py:142-200]()
* [qiskit/qasm3/printer.py:64-125]()
* [qiskit/qasm3/printer.py:132-158]()
* [qiskit/circuit/classical/expr/__init__.py:13-16]()
* [qiskit/circuit/classical/expr/__init__.py:38-40]()
* [qiskit/circuit/classical/expr/__init__.py:48-51]()
* [qiskit/circuit/classical/expr/__init__.py:53-56]()
* [qiskit/circuit/classical/expr/__init__.py:67-72]()
* [qiskit/circuit/classical/expr/__init__.py:77-79]()
* [qiskit/circuit/classical/expr/__init__.py:88-91]()

### Control Flow Export

The OpenQASM 3 exporter supports control flow operations such as `if-else`, `for` loops, `while` loops, and `switch-case` statements. These are represented by `ControlFlowOp` subclasses in Qiskit (e.g., `IfElseOp`, `ForLoopOp`, `WhileLoopOp`, `SwitchCaseOp`) [qiskit/qasm3/exporter.py:48-58](). The exporter translates these into their corresponding OpenQASM 3 syntax.

```python
from qiskit import QuantumCircuit, ClassicalRegister, QuantumRegister
from qiskit.qasm3 import dumps, ExperimentalFeatures
from qiskit.circuit.controlflow import CASE_DEFAULT

qr = QuantumRegister(1)
cr = ClassicalRegister(1)
qc = QuantumCircuit(qr, cr)

# If-else
with qc.if_test((cr[0], 0)):
    qc.x(qr[0])
with qc.else_if((cr[0], 1)):
    qc.h(qr[0])
with qc.else_():
    qc.y(qr[0])

# For loop
with qc.for_loop(range(3)):
    qc.z(qr[0])

# While loop
with qc.while_loop((cr[0], 0)):
    qc.measure(qr[0], cr[0])

# Switch-case (requires experimental feature)
with qc.switch(cr[0]) as case:
    with case(0):
        qc.x(qr[0])
    with case(1):
        qc.h(qr[0])
    with case(CASE_DEFAULT):
        qc.y(qr[0])

qasm_string = dumps(qc, experimental=ExperimentalFeatures.SWITCH_CASE_V1)
print(qasm_string)
```

**Output:**
```qasm
OPENQASM 3.0;
include "stdgates.inc";
qubit[1] q;
bit[1] c;
if (c[0] == 0) {
  x q[0];
} else if (c[0] == 1) {
  h q[0];
} else {
  y q[0];
}
for i in [0:3-1] {
  z q[0];
}
while (c[0] == 0) {
  c[0] = measure q[0];
}
switch (c[0]) {
  case 0 {
    x q[0];
  }
  case 1 {
    h q[0];
  }
  default {
    y q[0];
  }
}
```

Sources:
* [qiskit/qasm3/exporter.py:48-58]()

### `defcal` Statements

The exporter can generate `defcal` statements for custom instructions, allowing for more detailed hardware-level descriptions. The `DefcalInstruction` dataclass [qiskit/qasm3/exporter.py:67-120]() is used to represent instructions that should have an associated `defcal` statement. This is a partial implementation, currently supporting instructions with angle-like parameters and a fixed number of qubits.

Sources:
* [qiskit/qasm3/exporter.py:67-120]()

## OpenQASM 3 Parsing (Rust-based)

Qiskit is developing a native Rust-based parser for OpenQASM 3, which is part of the core Qiskit package. This parser aims for higher performance and better error diagnostics compared to the ANTLR-based reference parser. It is currently in an experimental stage.

### Experimental Import Interface

The experimental import interface provides `qiskit.qasm3.load_experimental()` and `qiskit.qasm3.loads_experimental()` functions [qiskit/qasm3/__init__.py:197-200](). These functions leverage the Rust parser to convert OpenQASM 3 code into `QuantumCircuit` objects.

The Rust parser is implemented in the `crates/qasm3` directory.
* `crates/qasm3/src/lib.rs`: Contains the main entry points for the Rust QASM 3 parser.
* `crates/qasm3/src/expr.rs`: Handles the parsing of classical expressions.
* `crates/qasm3/src/build.rs`: Involved in the build process for the Rust crate.

### Architecture of the Rust Parser

The Rust parser follows a typical compiler pipeline:
1. **Lexing:** The input OpenQASM 3 string is tokenized.
2. **Parsing:** The tokens are parsed into an internal Rust AST representation.
3. **Circuit Conversion:** The Rust AST is then converted into Qiskit's `QuantumCircuit` data structures.

This Rust implementation allows for efficient processing of OpenQASM 3 files, especially for large circuits or those with complex classical control flow.

Sources:
* [qiskit/qasm3/__init__.py:197-200]()
* [crates/qasm3/src/lib.rs]()
* [crates/qasm3/src/expr.rs]()
* [crates/qasm3/src/build.rs]()

## OpenQASM 2 and 3 Export/Import Flow

The following diagram illustrates the general flow for exporting and importing OpenQASM 2 and 3 circuits in Qiskit.

```mermaid
graph TD
    subgraph "PythonSpace"
        A["qiskit.circuit.QuantumCircuit"] -->|dumps| B("OpenQASM 2 String")
        A -->|dumps| C("OpenQASM 3 String")
        B -->|from_qasm_str| A
        C -->|loads_experimental| A
    end

    subgraph "qiskit-qasm2 (Rust)"
        B -- "Lexer (lex.rs)" --> D("Tokens")
        D -- "Parser (parse.rs)" --> E("QASM 2 AST")
        E -- "Circuit Builder" --> A
    end

    subgraph "qiskit.qasm3.exporter (Python)"
        C_Exporter["qiskit.qasm3.Exporter"]
        A --> C_Exporter
        C_Exporter --> F("QASM 3 AST (ast.py)")
        F --> G["qiskit.qasm3.printer.BasicPrinter"]
        G --> C
    end

    subgraph "qiskit-qasm3 (Rust Experimental)"
        C -- "Lexer" --> H("Tokens")
        H -- "Parser (lib.rs)" --> I("QASM 3 Rust AST")
        I -- "Circuit Builder" --> A
    end

    subgraph "ClassicalExpressionSystem"
        J["qiskit.circuit.classical.expr.Expr"] --> F
        J --> I
    end
```
**Diagram 8.2.1: OpenQASM Export and Import Flow**

Sources:
* [qiskit/qasm2/__init__.py:1-30]()
* [qiskit/qasm3/exporter.py:191-205]()
* [qiskit/qasm3/printer.py:64-125]()
* [qiskit/qasm3/ast.py:23-28]()
* [qiskit/circuit/classical/expr/expr.py:1-50]()
* [crates/qasm2/src/lex.rs:1-100]()
* [crates/qasm2/src/parse.rs:1-100]()
* [crates/qasm3/src/lib.rs:1-100]()

## OpenQASM 3 Exporter Internal Structure

The `qiskit.qasm3.exporter.Exporter` class orchestrates the conversion of a `QuantumCircuit` into an OpenQASM 3 AST, which is then printed.

```mermaid
graph TD
    subgraph "PythonSpace"
        A["qiskit.circuit.QuantumCircuit"] -->|dumps| B["qiskit.qasm3.Exporter"]
    end

    subgraph "Exporter Logic"
        B -->|_build_program| C["qiskit.qasm3.ast.Program"]
        C -->|_build_header| D["qiskit.qasm3.ast.Header"]
        C -->|_build_statements| E("List of Statement Nodes")
        E -->|_build_gate| F["qiskit.qasm3.ast.GateDefinition"]
        E -->|_build_instruction| G["qiskit.qasm3.ast.QuantumInstruction"]
        E -->|_build_declaration| H["qiskit.qasm3.ast.ClassicalDeclaration"]
        B -->|visit| K("Output Stream")
    end

    subgraph "AST Entities"
        D -- "Version" --> AST_V["qiskit.qasm3.ast.Version"]
        F -- "Parameters" --> AST_G["qiskit.qasm3.ast.Identifier"]
    end

    subgraph "Classical Logic"
        L["qiskit.circuit.classical.expr.Expr"] --> E
    end
```
**Diagram 8.2.2: OpenQASM 3 Exporter Internal Structure**

Sources:
* [qiskit/qasm3/exporter.py:191-205]()
* [qiskit/qasm3/ast.py:23-89]()
* [qiskit/qasm3/printer.py:64-158]()
* [qiskit/circuit/classical/expr/expr.py:1-100]()

---

# Page: Development

# Development

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/coverage.yml](.github/workflows/coverage.yml)
- [.github/workflows/ctests.yml](.github/workflows/ctests.yml)
- [.github/workflows/docs_deploy.yml](.github/workflows/docs_deploy.yml)
- [.github/workflows/image-tests.yml](.github/workflows/image-tests.yml)
- [.github/workflows/miri.yml](.github/workflows/miri.yml)
- [.github/workflows/qpy.yml](.github/workflows/qpy.yml)
- [.github/workflows/randomized_tests.yml](.github/workflows/randomized_tests.yml)
- [.github/workflows/rust-tests.yml](.github/workflows/rust-tests.yml)
- [.github/workflows/slow.yml](.github/workflows/slow.yml)
- [.github/workflows/test-linux.yml](.github/workflows/test-linux.yml)
- [.github/workflows/test-mac.yml](.github/workflows/test-mac.yml)
- [.github/workflows/test-windows.yml](.github/workflows/test-windows.yml)
- [.github/workflows/wheels-build.yml](.github/workflows/wheels-build.yml)
- [.github/workflows/wheels.yml](.github/workflows/wheels.yml)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [Makefile](Makefile)
- [README.md](README.md)
- [pyproject.toml](pyproject.toml)
- [tox.ini](tox.ini)

</details>



This page provides an overview of the development workflows, build system, and contribution processes for Qiskit. It covers the multi-language build infrastructure, testing strategies, and the tools needed to develop and contribute to the project.

For specific topics, see:
- Build system configuration and dependency management: [Build System and Dependencies](#9.1)
- Testing infrastructure across Python, Rust, and C: [Testing Infrastructure](#9.2)
- Documentation generation and release notes: [Documentation and Release Management](#9.3)
- Contributing guidelines and code standards: [Contributing Guide](#9.4)

## Development Environment Overview

Qiskit development requires a multi-language environment supporting Python, Rust, and C. The project uses a hybrid architecture where Python provides the user-facing API while Rust implements performance-critical components. The build system orchestrates compilation across these languages to produce a single Python package with native extensions.

### Language Requirements

| Language | Minimum Version | Purpose |
|----------|----------------|---------|
| Python | 3.10 | User API and build orchestration [pyproject.toml:14]() |
| Rust | 1.87 | Performance-critical implementations [README.md:8]() |
| C compiler | Platform-dependent | C API library compilation [README.md:43]() |

The Rust toolchain is automatically managed via `rust-toolchain.toml` when using `rustup`. For Windows development, Visual C++ build tools are required for Rust to link against system libraries [CONTRIBUTING.md:138-141]().

### Virtual Environment Setup

Development uses isolated virtual environments to avoid system-wide package conflicts [CONTRIBUTING.md:61-64](). Two approaches are supported:

**Python venv**:
```bash
python3 -m venv ~/.venvs/qiskit-dev
source ~/.venvs/qiskit-dev/bin/activate
pip install -U pip
pip install -e .
```
[CONTRIBUTING.md:78-100]()

**Conda environment**:
```bash
conda create -y -n QiskitDevenv python=3
conda activate QiskitDevenv
pip install -e .
```
[CONTRIBUTING.md:118-124]()

Editable installs (`pip install -e .`) enable rapid development but require manual recompilation of Rust components after changes [CONTRIBUTING.md:149-150]().

## Build System Architecture

The build system integrates Python packaging tools with Rust's Cargo build system to produce the `qiskit._accelerate` extension module and optional C API library.

### Build System Components

```mermaid
graph TB
    subgraph "Build Configuration"
        pyproject["pyproject.toml<br/>PEP 517 metadata<br/>setuptools-rust config"]
        setup["setup.py<br/>setuptools-rust<br/>RustExtension config"]
        cargo["Cargo.toml<br/>workspace definition"]
        makefile["Makefile<br/>developer shortcuts"]
    end
    
    subgraph "Build Process"
        pip["pip install"]
        setuptools["setuptools-rust"]
        cargobuild["cargo rustc"]
        so["qiskit._accelerate.so"]
    end
    
    subgraph "Outputs"
        wheel["Python wheel<br/>platform-specific"]
        clib["libqiskit.so<br/>C API library"]
        cheaders["dist/c/include/<br/>header files"]
    end
    
    pip --> setup
    setup --> setuptools
    setuptools --> cargobuild
    cargobuild --> cargo
    cargo --> so
    so --> wheel
    
    makefile --> clib
    makefile --> cheaders
    
    pyproject -.metadata.-> setup
```
Sources: [pyproject.toml:1-9](), [Makefile:131-157]()

### Build Profiles

The build system supports compilation profiles controlled by environment variables. The `rust` tox environment specifically uses a `debug` profile to speed up linking during development [tox.ini:43-46]().

To manually recompile Rust components in an editable install:
```bash
python setup.py build_rust --inplace --release
```
[CONTRIBUTING.md:154-155]()

### Build Environment Variables

| Variable | Values | Effect |
|----------|--------|--------|
| `QISKIT_BUILD_PROFILE` | `release`, `debug` | Sets build optimization level [tox.ini:45]() |
| `QISKIT_BUILD_WITH_MIMALLOC` | `1` | Enables mimalloc allocator [Makefile:17-19]() |
| `QISKIT_NO_CACHE_GATES` | `1` | Disables Python gate object caching [CONTRIBUTING.md:162]() |

Sources: [Makefile:17-19](), [tox.ini:43-46](), [CONTRIBUTING.md:162]()

## Development Workflow Tools

### Makefile Targets

The `Makefile` provides convenient shortcuts for common development tasks:

| Target | Command | Purpose |
|--------|---------|---------|
| `make lint` | `ruff check` | Full code quality checks [Makefile:34-39]() |
| `make style` | `black --check` | Check code formatting [Makefile:41-42]() |
| `make black` | `black` | Apply code formatting [Makefile:44-45]() |
| `make test` | `unittest discover` | Run Python tests [Makefile:49-53]() |
| `make c` | `make cheader clib` | Build C library and headers [Makefile:155-156]() |
| `make ctest` | `cmake` + `ctest` | Run C API tests [Makefile:160-172]() |

Sources: [Makefile:34-172]()

### Tox Environments

The `tox.ini` configuration defines isolated test environments:

| Environment | Purpose |
|-------------|---------|
| `py310` - `py313` | Run Python tests via `stestr` [tox.ini:3]() |
| `rust` | Run Rust tests via `cargo` [tox.ini:33-37]() |
| `lint` | Run all style and lint checks [tox.ini:47-64]() |
| `docs` | Build documentation via `sphinx` and `doxygen` [tox.ini:85-99]() |

Sources: [tox.ini:1-109]()

### Code Style Tools

Qiskit enforces consistent code style across languages:

| Tool | Language | Purpose |
|------|----------|---------|
| `black` | Python | Code formatting [tox.ini:54]() |
| `ruff` | Python | Linting [tox.ini:56]() |
| `cargo fmt` | Rust | Code formatting [tox.ini:55]() |
| `cargo clippy` | Rust | Linting [tox.ini:57]() |
| `reno` | YAML | Release note linting [tox.ini:64]() |

Sources: [tox.ini:54-64]()

## Testing Infrastructure

Qiskit employs a three-tier testing strategy covering Python, Rust, and C components.

### Testing Workflow

```mermaid
graph TB
    subgraph "Python Tests"
        stestr["stestr<br/>Parallel runner"]
        unittest["unittest<br/>Standard library"]
        pytest["pytest<br/>Alternative runner"]
    end
    
    subgraph "Rust Tests"
        cargotest["cargo test<br/>Unit & Doc tests"]
    end
    
    subgraph "C API Tests"
        cmake["CMake build"]
        ctest["ctest runner"]
    end
    
    subgraph "Specialized Tests"
        randomized["Randomized tests"]
        slow["Nightly slow tests"]
    end
    
    stestr --> py_code["qiskit/"]
    cargotest --> rust_code["crates/"]
    ctest --> capi["crates/cext/"]
```
Sources: [tox.ini:31](), [tox.ini:37](), [Makefile:172](), [Makefile:60](), [Makefile:64]()

### Test Execution Commands

**Python tests**:
```bash
stestr run                    # standard CI execution [tox.ini:31]
make test                     # local unittest discovery [Makefile:53]
make pytest                   # local pytest execution [Makefile:60]
```

**Rust tests**:
```bash
python tools/run_cargo_test.py  # tox wrapper [tox.ini:37]
cargo test                      # direct execution
```

**C API tests**:
```bash
make ctest                    # full build and test [Makefile:160]
```

## Documentation Building

Documentation is generated using Sphinx for Python and Doxygen for C API documentation.

### Documentation Build Process

```mermaid
graph TB
    subgraph "Source"
        py["Python Docstrings"]
        rst["reStructuredText"]
        h["C Headers"]
    end
    
    subgraph "Process"
        doxygen["Doxygen"]
        cheader["make cheader"]
        sphinx["sphinx-build"]
    end
    
    subgraph "Output"
        html["HTML Docs"]
    end
    
    h --> doxygen
    py --> sphinx
    rst --> sphinx
    cheader --> h
    doxygen --> sphinx
    sphinx --> html
```
Sources: [tox.ini:97-99]()

### Building Documentation Locally

```bash
tox -e docs
```
This command runs `make cheader`, `doxygen`, and `sphinx-build` [tox.ini:97-99]().

## Release Notes Management

Qiskit uses `reno` for git-based release note management. Release notes are written as YAML files and integrated into the Sphinx documentation [CONTRIBUTING.md:19-20]().

### Creating Release Notes
Release notes should be added for any user-facing changes [CONTRIBUTING.md:294-392]().
```bash
reno new <slug>
```
The `lint` tox environment includes a check for stray release notes [tox.ini:62]().

## Contribution Workflow

### Pull Request Checklist

Before submitting a pull request, ensure:
1. ✅ Code follows style guidelines (`make style`) [Makefile:41]()
2. ✅ Lint checks pass (`make lint`) [Makefile:34]()
3. ✅ Tests pass (`stestr run`) [Makefile:67]()
4. ✅ Release note is included if applicable [CONTRIBUTING.md:20]()

### Dependency Management

Dependencies are managed via `pyproject.toml` for Python [pyproject.toml:3-8]() and `Cargo.toml` for Rust. Optional dependencies for visualization and other features are defined in `pyproject.toml` [pyproject.toml:55-80]().

Sources: [pyproject.toml:3-80](), [CONTRIBUTING.md:695-788]()

---

# Page: Build System and Dependencies

# Build System and Dependencies

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/dependabot.yml](.github/dependabot.yml)
- [.github/workflows/coverage.yml](.github/workflows/coverage.yml)
- [.github/workflows/ctests.yml](.github/workflows/ctests.yml)
- [.github/workflows/docs_deploy.yml](.github/workflows/docs_deploy.yml)
- [.github/workflows/image-tests.yml](.github/workflows/image-tests.yml)
- [.github/workflows/miri.yml](.github/workflows/miri.yml)
- [.github/workflows/qpy.yml](.github/workflows/qpy.yml)
- [.github/workflows/randomized_tests.yml](.github/workflows/randomized_tests.yml)
- [.github/workflows/rust-tests.yml](.github/workflows/rust-tests.yml)
- [.github/workflows/slow.yml](.github/workflows/slow.yml)
- [.github/workflows/test-linux.yml](.github/workflows/test-linux.yml)
- [.github/workflows/test-mac.yml](.github/workflows/test-mac.yml)
- [.github/workflows/test-windows.yml](.github/workflows/test-windows.yml)
- [.github/workflows/wheels-build.yml](.github/workflows/wheels-build.yml)
- [.github/workflows/wheels.yml](.github/workflows/wheels.yml)
- [.gitignore](.gitignore)
- [.mergify.yml](.mergify.yml)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [Cargo.lock](Cargo.lock)
- [Cargo.toml](Cargo.toml)
- [MANIFEST.in](MANIFEST.in)
- [Makefile](Makefile)
- [README.md](README.md)
- [crates/accelerate/Cargo.toml](crates/accelerate/Cargo.toml)
- [crates/bindgen/include/qiskit/version.h](crates/bindgen/include/qiskit/version.h)
- [crates/qasm2/Cargo.toml](crates/qasm2/Cargo.toml)
- [crates/qasm3/Cargo.toml](crates/qasm3/Cargo.toml)
- [crates/qasm3/src/build.rs](crates/qasm3/src/build.rs)
- [crates/qasm3/src/expr.rs](crates/qasm3/src/expr.rs)
- [docs/conf.py](docs/conf.py)
- [docs/index.rst](docs/index.rst)
- [docs/release_notes.rst](docs/release_notes.rst)
- [pyproject.toml](pyproject.toml)
- [qiskit/VERSION.txt](qiskit/VERSION.txt)
- [requirements.txt](requirements.txt)
- [setup.py](setup.py)
- [tox.ini](tox.ini)

</details>



This document details the multi-language build process for Qiskit, focusing on how Python and Rust components are integrated. It covers the build tools, dependency management, compilation process, and environment variables that influence the build.

## 1. Overview

Qiskit employs a hybrid build system that integrates Python and Rust code. Python is used for the user-facing API and higher-level logic, while Rust is leveraged for performance-critical sections. This integration is facilitated by `setuptools-rust` and `PyO3`, allowing Rust code to be compiled into a native Python extension.

### 1.1 Build System Architecture

The build system orchestrates the compilation of both Python and Rust sources into a unified Qiskit package.

```mermaid
graph TD
    subgraph "Source_Code"
        PyCode["Python Code (qiskit/*.py)"]
        RustCrates["Rust Crates (crates/*)"]
    end

    subgraph "Build_Tools"
        Setuptools["setuptools"]
        SetuptoolsRust["setuptools-rust"]
        Cargo["Cargo (Rust Build Tool)"]
    end

    subgraph "Compilation_Integration"
        PyO3Bindings["PyO3 Bindings"]
        RustCompiler["Rust Compiler"]
        Cbindgen["cbindgen (C Header Generator)"]
    end

    subgraph "Build_Artifacts"
        QiskitAccelerate["qiskit._accelerate\n(Python Extension Module)"]
        QiskitCAPI["qiskit.capi\n(C API Headers & ctypes wrapper)"]
        PythonPackage["Qiskit Python Package"]
        WheelDist["Wheel Distribution (.whl)"]
        SourceDist["Source Distribution (.tar.gz)"]
    end

    PyCode --> Setuptools
    RustCrates --> Cargo
    Setuptools --> SetuptoolsRust
    SetuptoolsRust --> Cargo
    Cargo --> RustCompiler
    RustCompiler --> PyO3Bindings
    PyO3Bindings --> QiskitAccelerate
    RustCrates --> Cbindgen
    Cbindgen --> QiskitCAPI
    QiskitAccelerate --> PythonPackage
    QiskitCAPI --> PythonPackage
    PythonPackage --> WheelDist
    PythonPackage --> SourceDist
```
Sources: [setup.py:62-74](), [pyproject.toml:1-9](), [Cargo.toml:1-70]()

## 2. Dependencies and Requirements

Qiskit's build process and runtime execution depend on a set of Python packages and Rust crates.

### 2.1 Python Dependencies

Python dependencies are managed via `pyproject.toml` and `requirements.txt`.

#### 2.1.1 Runtime Dependencies

These are the core Python packages required for Qiskit to function.
```
numpy>=2.0,<3
scipy>=1.14
rustworkx>=0.15.0
dill>=0.3
stevedore>=3.0.0
typing-extensions
```
Sources: [requirements.txt:3-10]()

#### 2.1.2 Build System Dependencies

The build system itself requires specific Python packages, primarily `setuptools` and `setuptools-rust`.
```toml
[build-system]
requires = [
    "setuptools>=77.0",
    "setuptools-rust>=1.13.0",
]
build-backend = "setuptools.build_meta"
```
Sources: [pyproject.toml:1-9]()

#### 2.1.3 Optional Dependencies

Qiskit defines several optional dependency groups in `pyproject.toml` for extended functionality, such as `qasm3-import`, `visualization`, `crosstalk-pass`, `csp-layout-pass`, and `qpy-compat`.
Sources: [pyproject.toml:55-80]()

### 2.2 Rust Dependencies

Rust dependencies are managed through a Cargo workspace, defined in `Cargo.toml`.

#### 2.2.1 Workspace Configuration

The `Cargo.toml` file defines a workspace that includes multiple Qiskit-specific crates located in the `crates/` directory. It also specifies shared dependencies and their versions.
```toml
[workspace]
members = ["crates/*"]
resolver = "2"

[workspace.package]
version = "2.6.0-dev"
edition = "2024"
rust-version = "1.87"
license = "Apache-2.0"

[workspace.dependencies]
bytemuck = "1.25"
bitfield-struct = "0.13.0"
# ... other shared dependencies ...
pyo3 = { version = "0.29.0", features = ["abi3-py310"] }

# Our own crates
qiskit-accelerate = { path = "crates/accelerate" }
qiskit-bindgen = { path = "crates/bindgen" }
# ... other Qiskit crates ...
```
The `rust-version` is explicitly set to "1.87" [Cargo.toml:8](), which is kept in sync with the project's minimum requirements [README.md:8]().
Sources: [Cargo.toml:1-70](), [README.md:8]()

#### 2.2.2 `Cargo.lock`

The `Cargo.lock` file [Cargo.lock:1-400]() (truncated) precisely records the versions of all direct and transitive Rust dependencies, ensuring reproducible builds. It is automatically generated and should not be edited manually.

## 3. Python-Rust Integration

The integration of Python and Rust is a cornerstone of Qiskit's architecture, enabling performance-critical operations to be offloaded to Rust.

### 3.1 `setuptools-rust` and `PyO3`

`setuptools-rust` is used to build the Rust code as a Python extension module. The `PyO3` library provides the necessary bindings to expose Rust functions and types to Python.

The `setup.py` script configures the `RustExtension`:
```python
RustExtension(
    "qiskit._accelerate",
    "crates/pyext/Cargo.toml",
    binding=Binding.PyO3,
    debug=rust_debug,
    features=features,
    generated_files={"include": "qiskit.capi", "_ctypes.py": "qiskit.capi"},
)
```
This defines the `qiskit._accelerate` module, which is built from the `crates/pyext/Cargo.toml` project using `PyO3` bindings [setup.py:64-71]().

### 3.2 Cargo Workspace Structure

The Rust codebase is organized as a Cargo workspace, with individual crates for different functionalities. The main Python extension logic resides in `qiskit-accelerate`.

```mermaid
graph TD
    W[("Cargo Workspace")]
    subgraph "Crates_Registry"
        A["qiskit-accelerate (crates/accelerate)"]
        B["qiskit-bindgen (crates/bindgen)"]
        C["qiskit-cext (crates/cext)"]
        E["qiskit-circuit (crates/circuit)"]
        K["qiskit-transpiler (crates/transpiler)"]
        L["qiskit-quantum-info (crates/quantum_info)"]
        P["qiskit-pyext (crates/pyext)"]
    end

    W --> A
    W --> B
    W --> C
    W --> E
    W --> K
    W --> L
    W --> P

    P -- "depends on" --> A
    A -- "depends on" --> E
    A -- "depends on" --> K
    A -- "depends on" --> L
```
Sources: [Cargo.toml:57-70](), [crates/accelerate/Cargo.toml:25-28]()

### 3.3 C API Generation

Qiskit generates a C API for internal data models (written in Rust). This is consumed as a shared library (`libqiskit.so`) or via Python extension modules.

The `Makefile` provides targets for these builds:
*   `make cheader`: Runs `qiskit-bindgen-cli` to install C headers [Makefile:144-145]().
*   `make clib`: Builds the release version of the C library [Makefile:149-151]().
*   `make c`: Orchestrates both header and library generation [Makefile:155-156]().

Sources: [Makefile:143-156](), [README.md:40-51]()

## 4. Build Process

The build process is managed by `setuptools` and `setuptools-rust`, which in turn invoke `Cargo` for Rust compilation.

### 4.1 Environment Variables for Build Configuration

Several environment variables influence the build:

*   `QISKIT_BUILD_PROFILE`: Set to `"debug"` or `"release"` [setup.py:33-40]().
*   `RUST_DEBUG`: If `QISKIT_BUILD_PROFILE` is missing, `RUST_DEBUG=1` enables debug mode [setup.py:34]().
*   `QISKIT_NO_CACHE_GATES`: Setting to `"1"` disables the `cache_pygates` feature [setup.py:53-56]().
*   `QISKIT_BUILD_WITH_MIMALLOC`: Setting to `"1"` enables the `mimalloc` allocator feature [setup.py:58-59]().

### 4.2 Makefile Integration

The `Makefile` serves as a high-level entry point for development tasks, including environment setup (`make env`), linting (`make lint`), and testing (`make test`).

| Target | Description | Code Reference |
| :--- | :--- | :--- |
| `env` | Installs dependencies via `pip` from `requirements.txt` | [Makefile:26-32]() |
| `lint` | Runs `ruff` and header verification tools | [Makefile:34-39]() |
| `test` | Runs Python unit tests | [Makefile:49-57]() |
| `ctest` | Runs C API tests using `cmake` and `ctest` | [Makefile:158-172]() |

Sources: [Makefile:21-187]()

## 5. Versioning and Release Management

Qiskit's versioning is centralized and shared across components.

*   **Version Definition**: The version is managed dynamically via `setuptools` [pyproject.toml:46]() and reflected in `Cargo.toml` as `2.6.0-dev` [Cargo.toml:6]().
*   **Documentation**: `docs/conf.py` extracts the version from the `qiskit` package to synchronize API documentation [docs/conf.py:33-35]().
*   **Release Notes**: Managed using the `reno` tool, which integrates with Sphinx via `reno.sphinxext` [docs/conf.py:50](). The `docs/release_notes.rst` file acts as the primary entry point for release documentation [docs/release_notes.rst:23-25]().

Sources: [pyproject.toml:46](), [Cargo.toml:6](), [docs/conf.py:33-50](), [docs/release_notes.rst:23-25]()

---

# Page: Testing Infrastructure

# Testing Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/branch-protection.yml](.github/workflows/branch-protection.yml)
- [.github/workflows/config.yml](.github/workflows/config.yml)
- [.github/workflows/coverage.yml](.github/workflows/coverage.yml)
- [.github/workflows/ctests.yml](.github/workflows/ctests.yml)
- [.github/workflows/docs_deploy.yml](.github/workflows/docs_deploy.yml)
- [.github/workflows/image-tests.yml](.github/workflows/image-tests.yml)
- [.github/workflows/miri.yml](.github/workflows/miri.yml)
- [.github/workflows/qpy.yml](.github/workflows/qpy.yml)
- [.github/workflows/randomized_tests.yml](.github/workflows/randomized_tests.yml)
- [.github/workflows/rust-tests.yml](.github/workflows/rust-tests.yml)
- [.github/workflows/slow.yml](.github/workflows/slow.yml)
- [.github/workflows/test-linux.yml](.github/workflows/test-linux.yml)
- [.github/workflows/test-mac.yml](.github/workflows/test-mac.yml)
- [.github/workflows/test-windows.yml](.github/workflows/test-windows.yml)
- [.github/workflows/update-caches.yml](.github/workflows/update-caches.yml)
- [.github/workflows/wheels-build.yml](.github/workflows/wheels-build.yml)
- [.github/workflows/wheels.yml](.github/workflows/wheels.yml)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [Makefile](Makefile)
- [README.md](README.md)
- [asv.conf.json](asv.conf.json)
- [pyproject.toml](pyproject.toml)
- [qiskit/circuit/twirling.py](qiskit/circuit/twirling.py)
- [test/benchmarks/converters.py](test/benchmarks/converters.py)
- [test/benchmarks/legacy_cmaps.py](test/benchmarks/legacy_cmaps.py)
- [test/benchmarks/manipulate.py](test/benchmarks/manipulate.py)
- [test/benchmarks/mapping_passes.py](test/benchmarks/mapping_passes.py)
- [test/benchmarks/passes.py](test/benchmarks/passes.py)
- [test/benchmarks/qasm3_exporter.py](test/benchmarks/qasm3_exporter.py)
- [test/benchmarks/qft.py](test/benchmarks/qft.py)
- [test/benchmarks/quantum_info.py](test/benchmarks/quantum_info.py)
- [test/benchmarks/quantum_volume.py](test/benchmarks/quantum_volume.py)
- [test/benchmarks/random_circuit_hex.py](test/benchmarks/random_circuit_hex.py)
- [test/benchmarks/randomized_benchmarking.py](test/benchmarks/randomized_benchmarking.py)
- [test/benchmarks/ripple_adder.py](test/benchmarks/ripple_adder.py)
- [test/benchmarks/transpiler_benchmarks.py](test/benchmarks/transpiler_benchmarks.py)
- [test/benchmarks/transpiler_ft.py](test/benchmarks/transpiler_ft.py)
- [test/benchmarks/transpiler_levels.py](test/benchmarks/transpiler_levels.py)
- [test/benchmarks/transpiler_qualitative.py](test/benchmarks/transpiler_qualitative.py)
- [test/benchmarks/utils.py](test/benchmarks/utils.py)
- [tox.ini](tox.ini)

</details>



## Purpose and Scope

This document describes Qiskit's comprehensive testing infrastructure, which spans three language layers (Python, Rust, and C) to validate the correctness, performance, and code quality of the quantum computing SDK. The testing system includes unit tests, integration tests, snapshot tests for visualizations, lint checks, and memory safety validation for Rust components.

Sources: [README.md:12-19](), [CONTRIBUTING.md:1-21]()

---

## Overview of Testing Architecture

Qiskit employs a three-tier testing architecture aligned with its multi-language design. Each language layer has dedicated test runners, but they are coordinated through a unified `tox` workflow that ensures consistency across development environments and CI pipelines.

### Three-Tier Testing System

| Tier | Language | Primary Runner | Test Location |
| :--- | :--- | :--- | :--- |
| **Python** | Python | `stestr` | `test/python/` |
| **Rust** | Rust | `cargo test` | `crates/*/src` (inline) and `crates/*/tests` |
| **C API** | C | `ctest` | `test/c/` |

### Unified Workflow Diagram

```mermaid
graph TB
    subgraph "Test Entry Points"
        tox["tox<br/>test orchestration"]
        make["Makefile targets<br/>quick shortcuts"]
        manual["Manual execution<br/>stestr/cargo/ctest"]
    end

    subgraph "Python Test Suite"
        stestr["stestr runner<br/>parallel execution"]
        pytest["pytest<br/>alternative runner"]
        unittest["unittest discover<br/>stdlib runner"]
        pysuite["test/python/*<br/>~5000+ test cases"]
    end

    subgraph "Rust Test Suite"
        cargotest["cargo test<br/>Rust unit tests"]
        miri["cargo +nightly miri test<br/>undefined behavior detection"]
        rustsuite["crates/*/tests<br/>inline test modules"]
    end

    subgraph "C API Test Suite"
        cmake["CMake configuration<br/>test discovery"]
        ctest["ctest runner<br/>C test execution"]
        csuite["test/c/test_*.c<br/>C API tests"]
    end

    subgraph "Lint & Style"
        black["black<br/>Python formatting"]
        ruff["ruff<br/>Python linting"]
        cargofmt["cargo fmt<br/>Rust formatting"]
        clippy["cargo clippy<br/>Rust linting"]
        clangfmt["clang-format<br/>C formatting"]
    end

    tox --> stestr
    tox --> cargotest
    tox --> black
    tox --> ruff
    tox --> cargofmt
    tox --> clippy

    make --> ctest
    make --> stestr
    make --> black
    make --> clangfmt

    stestr --> pysuite
    pytest --> pysuite
    unittest --> pysuite

    cargotest --> rustsuite
    miri --> rustsuite

    cmake --> csuite
    ctest --> cmake
```

Sources: [tox.ini:1-122](), [Makefile:21-79](), [Makefile:158-172](), [CONTRIBUTING.md:432-756]()

---

## Python Test Suite

### Test Organization and Discovery

The Python test suite is located in `test/python/` and organized by module functionality. Tests follow the standard Python `unittest` framework but are executed via `stestr` for parallel execution and enhanced reporting.

**Test Directory Structure:**
- `test/python/circuit/`: Circuit construction and instruction tests.
- `test/python/transpiler/`: Transpiler passes and pipeline tests.
- `test/python/quantum_info/`: Quantum operators and information theory tests.
- `test/python/visualization/`: Drawing and plotting tests.
- `test/randomized/`: Property-based and randomized circuit tests [Makefile:70]().

Sources: [Makefile:53](), [Makefile:70](), [CONTRIBUTING.md:509-510]()

### Execution Methods

#### Via tox (Recommended)
The primary method for running Python tests uses `tox` to create isolated virtual environments:

```bash
# Run tests for specific Python version
tox -epy312

# Run specific test subset
tox -epy312 -- circuit
```

Sources: [tox.ini:3-31](), [CONTRIBUTING.md:441-479]()

#### Via stestr (Direct)
`stestr` is used for parallel execution. In CI, it is configured with `QISKIT_TEST_CAPTURE_STREAMS=1` to prevent output interleaving.

```bash
# CI-style test run
QISKIT_TEST_CAPTURE_STREAMS=1 stestr run
```

Sources: [Makefile:67](), [tox.ini:12]()

### Test Configuration

Key environment variables control test behavior:

| Variable | Purpose | Default |
| :--- | :--- | :--- |
| `QISKIT_TEST_CAPTURE_STREAMS` | Capture stdout/stderr/logging | `1` in CI |
| `QISKIT_PARALLEL` | Enable parallel test execution | `FALSE` in tox |
| `QISKIT_IGNORE_USER_SETTINGS` | Ignore local configuration files | `TRUE` in tox |
| `RUST_BACKTRACE` | Show Rust stack traces on panic | `1` in randomized tests |

Sources: [tox.ini:7-14](), [.github/workflows/randomized_tests.yml:27]()

---

## Rust Test Suite

### Rust Test Architecture

Rust tests are defined inline within source files or in the `tests/` directory of crates. They are executed via a Python wrapper `tools/run_cargo_test.py` to ensure the environment is correctly set up for PyO3-based extensions.

### Execution Methods

#### Via tox
The `rust` environment in `tox` forces the Rust code to build in `debug` mode to speed up linking while maintaining fast enough test execution.

```bash
# Run Rust tests in isolated environment
tox -erust
```

Sources: [tox.ini:33-46](), [CONTRIBUTING.md:619-631]()

#### Manual Execution
```bash
# Run tests directly through the helper script
python tools/run_cargo_test.py
```

Sources: [tox.ini:37](), [CONTRIBUTING.md:639-649]()

### Undefined Behavior Detection (Miri)
For `unsafe` Rust code, Qiskit utilizes Miri to detect undefined behavior. This is handled in the `miri.yml` workflow.

Sources: [CONTRIBUTING.md:684-707]()

---

## C API Test Suite

### Test Organization
The C API test suite validates the standalone C library (`libqiskit.so`). Tests are located in `test/c/` and use CMake for build configuration.

### Execution
The `make ctest` target automates the build of the C header, the debug C library, and the test executables.

```bash
# Build and run C API tests
make ctest
```

This target performs the following steps:
1. `make cheader`: Generates C headers using `qiskit-bindgen-cli` [Makefile:145]().
2. `make build-clib-dev`: Compiles the Rust core as a `cdylib` [Makefile:136]().
3. `cmake`: Configures the test build with `DQISKIT_INCLUDE_PATH` [Makefile:164-166]().
4. `ctest`: Executes the compiled C test binaries [Makefile:172]().

Sources: [Makefile:158-172](), [CONTRIBUTING.md:708-755]()

---

## Coverage and Quality Enforcement

### Coverage Reporting
Qiskit generates a unified coverage report by combining Python (`coverage.py`), Rust (`grcov`), and C profile data.

```mermaid
graph LR
    subgraph "Coverage Sources"
        py_cov["Python coverage<br/>.coverage.* files"]
        rust_cov["Rust coverage<br/>.profraw files"]
        c_cov["C coverage<br/>.profraw files"]
    end

    subgraph "Processing"
        grcov["grcov<br/>Process Rust/C data"]
        cov_combine["coverage combine<br/>Process Python data"]
    end

    subgraph "Output"
        lcov["lcov --add-tracefile<br/>Final report"]
    end

    py_cov --> cov_combine
    rust_cov --> grcov
    c_cov --> grcov
    cov_combine --> lcov
    grcov --> lcov
```

Sources: [.github/workflows/coverage.yml:48-87](), [Makefile:72-74]()

### Linting and Style
Style enforcement is handled via the `lint` tox environment:
- **Python**: `black` for formatting and `ruff` for linting [tox.ini:54-56]().
- **Rust**: `cargo fmt` for formatting and `cargo clippy` for linting [tox.ini:55-57]().
- **C**: `clang-format` via `tools/run_clang_format.sh` [Makefile:118]().
- **ABI**: `qiskit-bindgen-cli check-abi` validates the C API surface against `capi_slots.txt` [tox.ini:59]().

Sources: [tox.ini:47-65](), [Makefile:34-45](), [Makefile:116-121]()

### Visualization Snapshot Testing
Visualizations (matplotlib, etc.) are tested by comparing output images against reference snapshots stored in the repository. Discrepancies are reviewed via a Jupyter notebook runner on Binder.

Sources: [CONTRIBUTING.md:555-591]()

---

## Dependency Management in Testing

Testing dependencies are defined in `pyproject.toml` under the `test` group and pinned in `constraints.txt`.

| Dependency | Purpose |
| :--- | :--- |
| `stestr` | Parallel Python test runner [pyproject.toml:200]() |
| `coverage` | Code coverage measurement [pyproject.toml:201]() |
| `hypothesis` | Property-based testing [pyproject.toml:202]() |
| `ddt` | Data-driven testing [pyproject.toml:203]() |

Sources: [pyproject.toml:200-205](), [tox.ini:27-29]()

---

# Page: Documentation and Release Management

# Documentation and Release Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/CODEOWNERS](.github/CODEOWNERS)
- [.mergify.yml](.mergify.yml)
- [CODE_OF_CONDUCT.md](CODE_OF_CONDUCT.md)
- [Cargo.lock](Cargo.lock)
- [Cargo.toml](Cargo.toml)
- [DEPRECATION.md](DEPRECATION.md)
- [MAINTAINING.md](MAINTAINING.md)
- [SECURITY.md](SECURITY.md)
- [capi_slots.txt](capi_slots.txt)
- [crates/accelerate/Cargo.toml](crates/accelerate/Cargo.toml)
- [crates/bindgen/include/qiskit/version.h](crates/bindgen/include/qiskit/version.h)
- [crates/qasm2/Cargo.toml](crates/qasm2/Cargo.toml)
- [crates/qasm3/Cargo.toml](crates/qasm3/Cargo.toml)
- [crates/qasm3/src/build.rs](crates/qasm3/src/build.rs)
- [crates/qasm3/src/expr.rs](crates/qasm3/src/expr.rs)
- [docs/conf.py](docs/conf.py)
- [docs/index.rst](docs/index.rst)
- [docs/release_notes.rst](docs/release_notes.rst)
- [qiskit/VERSION.txt](qiskit/VERSION.txt)
- [qiskit_bot.yaml](qiskit_bot.yaml)
- [releasenotes/config.yaml](releasenotes/config.yaml)
- [releasenotes/notes/1.0/platform-support-f7f693aaf5dec044.yaml](releasenotes/notes/1.0/platform-support-f7f693aaf5dec044.yaml)
- [releasenotes/notes/1.0/psutil-dependancy-removed-bf5366f516d92378.yaml](releasenotes/notes/1.0/psutil-dependancy-removed-bf5366f516d92378.yaml)
- [releasenotes/notes/2.4/constrained-reschedule-barrier-76cc2d270bd5ba15.yaml](releasenotes/notes/2.4/constrained-reschedule-barrier-76cc2d270bd5ba15.yaml)
- [releasenotes/notes/2.4/cz_synth_lnn-shape-checks-af7146b406e9ed07.yaml](releasenotes/notes/2.4/cz_synth_lnn-shape-checks-af7146b406e9ed07.yaml)
- [releasenotes/notes/2.4/fix-composition-of-virtual-permutations-7f1d92e9c45dfd3a.yaml](releasenotes/notes/2.4/fix-composition-of-virtual-permutations-7f1d92e9c45dfd3a.yaml)
- [releasenotes/notes/2.4/fix-constrained-reschedule-no-target-f27c1d813b78b8cc.yaml](releasenotes/notes/2.4/fix-constrained-reschedule-no-target-f27c1d813b78b8cc.yaml)
- [releasenotes/notes/2.4/fix-controlled-rotations-commutationchecker-73b6e758be26b5dc.yaml](releasenotes/notes/2.4/fix-controlled-rotations-commutationchecker-73b6e758be26b5dc.yaml)
- [requirements.txt](requirements.txt)
- [setup.py](setup.py)

</details>



## Purpose and Scope

This page documents Qiskit's systems for generating API documentation and managing software releases. It covers the Sphinx-based documentation build system, the reno release notes management tool, version numbering conventions across Python, Rust, and C, and the human-intervention steps in the release workflow.

For information about the build system and dependencies, see [9.1 Build System and Dependencies](). For general contribution workflows, see [9.4 Contributing Guide]().

---

## Sphinx Documentation System

Qiskit uses [Sphinx](https://www.sphinx-doc.org/) to generate API documentation from Python docstrings, Rust code comments (via C headers), and C API headers. The documentation is built locally during development and deployed to a centralized documentation hub as part of the release process.

### Configuration and Project Metadata

The main Sphinx configuration file [docs/conf.py:1-222]() defines project metadata, build settings, and extension configurations. The version number is imported from the installed `qiskit` package, which reads from [qiskit/VERSION.txt:1-1]().

```python
project = "Qiskit"
version = ".".join(qiskit.__version__.split(".")[:2])  # X.Y
release = qiskit.__version__  # Full version including pre-release
```

**Sources:** [docs/conf.py:28-35](), [qiskit/VERSION.txt:1-1]()

### Sphinx Extensions

The documentation system uses multiple extensions to handle different content types:

| Extension | Purpose |
|-----------|---------|
| `sphinx.ext.napoleon` | Parse Google-style docstrings [docs/conf.py:42]() |
| `sphinx.ext.autodoc` | Generate API docs from docstrings [docs/conf.py:43]() |
| `sphinx.ext.autosummary` | Create summary tables of modules [docs/conf.py:44]() |
| `sphinx.ext.intersphinx` | Link to external documentation (NumPy, etc.) [docs/conf.py:45]() |
| `sphinx.ext.linkcode` | Generate GitHub source links [docs/conf.py:48]() |
| `matplotlib.sphinxext.plot_directive` | Render matplotlib plots [docs/conf.py:49]() |
| `reno.sphinxext` | Include release notes [docs/conf.py:50]() |
| `breathe` | Bridge Doxygen XML to Sphinx for C API docs [docs/conf.py:52]() |

**Sources:** [docs/conf.py:41-53]()

### C API Documentation with Breathe

The Rust-based C API is documented using Breathe, which converts Doxygen XML (generated from C headers) into Sphinx-compatible reStructuredText:

```python
breathe_projects = {"qiskit": "xml/"}
breathe_default_project = "qiskit"
breathe_domain_by_extension = {"h": "c"}
```

The C API documentation is accessible via the `cdoc/index` path [docs/index.rst:14]().

**Sources:** [docs/conf.py:55-57](), [docs/index.rst:14]()

### Source Code Links

The `linkcode_resolve` function generates GitHub source links for each documented Python entity. It inspects the module to find the source file and line numbers [docs/conf.py:182-221]().

**Source-to-Code Linkage Diagram**
```mermaid
graph LR
    subgraph "Natural Language Documentation Space"
        DOC["Sphinx HTML Output"]
        LINK["[source] link"]
    end

    subgraph "Code Entity Space"
        FUNC["linkcode_resolve()"]
        INSP["inspect.getsourcefile()"]
        MOD["importlib.import_module()"]
    end

    LINK -- calls --> FUNC
    FUNC -- uses --> MOD
    FUNC -- uses --> INSP
    INSP -- identifies --> SRC["Python Source File"]
```
**Sources:** [docs/conf.py:182-221]()

---

## Release Notes System

Qiskit uses [reno](https://docs.openstack.org/reno/) to manage release notes. This tool maintains a structured changelog from individual YAML files.

### Release Notes Configuration

Release notes are integrated into Sphinx via the `reno.sphinxext` extension. The configuration in [docs/release_notes.rst:23-25]() specifies the starting tag for the notes build:

```rst
.. release-notes::
   :earliest-version: 2.5.0rc1
```

**Sources:** [docs/release_notes.rst:23-25]()

### Release Note Categories

The release note categories are defined in `qiskit_bot.yaml` to map GitHub labels to changelog sections:

| Category | Section Heading |
|----------|-----------------|
| `Changelog: Added` | "Added" |
| `Changelog: Fixed` | "Fixed" |
| `Changelog: Changed` | "Changed" |
| `Changelog: Build` | "Build System" |
| `Changelog: Performance` | "Performance" |

**Sources:** [qiskit_bot.yaml:24-33]()

---

## Version Management

Qiskit maintains version consistency across Python, Rust, and C layers. The Rust workspace version is managed in the top-level [Cargo.toml:6]().

### Versioning Architecture Diagram

```mermaid
graph TD
    subgraph "Version Authority"
        V_TXT["qiskit/VERSION.txt"]
        C_TOML["Cargo.toml [workspace.package]"]
    end

    subgraph "Python Consumption"
        S_PY["setup.py"]
        CONF["docs/conf.py"]
        Q_VER["qiskit.__version__"]
    end

    subgraph "Rust/C Consumption"
        C_LOCK["Cargo.lock"]
        R_ACCEL["qiskit-accelerate"]
        C_BIND["qiskit-bindgen"]
        C_API["qiskit/version.h"]
    end

    V_TXT -- read by --> S_PY
    S_PY -- defines --> Q_VER
    Q_VER -- read by --> CONF
    
    C_TOML -- workspace version --> R_ACCEL
    C_TOML -- workspace version --> C_BIND
    C_TOML -- generates --> C_LOCK
    C_BIND -- generates --> C_API
```
**Sources:** [qiskit/VERSION.txt:1-1](), [Cargo.toml:5-6](), [setup.py:62-74](), [docs/conf.py:33-35]()

### Rust Workspace Dependencies

The project uses a unified versioning strategy for all internal crates via the `workspace.version` property [Cargo.toml:6](). Internal crates inherit this version by setting `version.workspace = true` [crates/accelerate/Cargo.toml:3]().

**Sources:** [Cargo.toml:1-6](), [crates/accelerate/Cargo.toml:1-6]()

---

## Release Process Workflow

The release process involves coordination between automated bots and manual steps.

### Automation and Backporting

Qiskit uses Mergify to manage backports to stable branches. The configuration [ .mergify.yml:1-10]() automates the creation of backport PRs when a specific label is applied:

```yaml
pull_request_rules:
  - name: backport
    conditions:
      - label=stable backport potential
    actions:
      backport:
        branches:
          - stable/2.5
```

**Sources:** [.mergify.yml:1-10]()

### Bot Notifications

The `qiskit_bot.yaml` file defines ownership for specific components, ensuring the right maintainers are notified during the release and review process:

| Component | Notify Users |
|-----------|--------------|
| `qpy` | `@mtreinish` |
| `primitives` | `@t-imamichi`, `@ajavadia`, `@levbishop` |
| `circuit/library` | `@Cryoris`, `@ajavadia` |
| `visualization` | `@enavarro51` |

**Sources:** [qiskit_bot.yaml:5-21]()

### Code Ownership

Final approval authority for releases and merges is defined in [ .github/CODEOWNERS:1-30](). While the `@Qiskit/terra-core` team has global authority [ .github/CODEOWNERS:23](), specific subsystems have specialized owners:

- **Primitives**: `@Qiskit/qiskit-primitives` [ .github/CODEOWNERS:26]()
- **Release Notes**: No specific owners, allowing any write-access user to review [ .github/CODEOWNERS:27-29]()

**Sources:** [.github/CODEOWNERS:22-30]()

---

# Page: Contributing Guide

# Contributing Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/CODEOWNERS](.github/CODEOWNERS)
- [.github/workflows/coverage.yml](.github/workflows/coverage.yml)
- [.github/workflows/ctests.yml](.github/workflows/ctests.yml)
- [.github/workflows/docs_deploy.yml](.github/workflows/docs_deploy.yml)
- [.github/workflows/image-tests.yml](.github/workflows/image-tests.yml)
- [.github/workflows/miri.yml](.github/workflows/miri.yml)
- [.github/workflows/qpy.yml](.github/workflows/qpy.yml)
- [.github/workflows/randomized_tests.yml](.github/workflows/randomized_tests.yml)
- [.github/workflows/rust-tests.yml](.github/workflows/rust-tests.yml)
- [.github/workflows/slow.yml](.github/workflows/slow.yml)
- [.github/workflows/test-linux.yml](.github/workflows/test-linux.yml)
- [.github/workflows/test-mac.yml](.github/workflows/test-mac.yml)
- [.github/workflows/test-windows.yml](.github/workflows/test-windows.yml)
- [.github/workflows/wheels-build.yml](.github/workflows/wheels-build.yml)
- [.github/workflows/wheels.yml](.github/workflows/wheels.yml)
- [CODE_OF_CONDUCT.md](CODE_OF_CONDUCT.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [Makefile](Makefile)
- [README.md](README.md)
- [pyproject.toml](pyproject.toml)
- [qiskit/synthesis/two_qubit/xx_decompose/paths.py](qiskit/synthesis/two_qubit/xx_decompose/paths.py)
- [qiskit/synthesis/two_qubit/xx_decompose/polytopes.py](qiskit/synthesis/two_qubit/xx_decompose/polytopes.py)
- [qiskit/synthesis/unitary/__init__.py](qiskit/synthesis/unitary/__init__.py)
- [qiskit/synthesis/unitary/aqc/aqc.py](qiskit/synthesis/unitary/aqc/aqc.py)
- [qiskit/synthesis/unitary/aqc/cnot_unit_circuit.py](qiskit/synthesis/unitary/aqc/cnot_unit_circuit.py)
- [qiskit/synthesis/unitary/aqc/cnot_unit_objective.py](qiskit/synthesis/unitary/aqc/cnot_unit_objective.py)
- [qiskit/utils/__init__.py](qiskit/utils/__init__.py)
- [qiskit/utils/deprecation.py](qiskit/utils/deprecation.py)
- [qiskit/utils/lazy_tester.py](qiskit/utils/lazy_tester.py)
- [qiskit/utils/optionals.py](qiskit/utils/optionals.py)
- [qiskit/utils/parallel.py](qiskit/utils/parallel.py)
- [qiskit/utils/units.py](qiskit/utils/units.py)
- [qiskit_bot.yaml](qiskit_bot.yaml)
- [releasenotes/config.yaml](releasenotes/config.yaml)
- [test/python/utils/test_deprecation.py](test/python/utils/test_deprecation.py)
- [tools/find_optional_imports.py](tools/find_optional_imports.py)
- [tox.ini](tox.ini)

</details>



This guide provides information for developers contributing to Qiskit, with a focus on environment setup, code style standards, pull request workflows, and release processes.

## Contribution Process Overview

The following diagram illustrates the high-level contribution workflow for Qiskit:

```mermaid
flowchart TD
    A["Find Issue on GitHub"] --> B["Fork Repository"]
    B --> C["Set Up Development Environment"]
    C --> D["Implement Changes"]
    D --> E["Run Local Tests"]
    
    E -- "Python Tests" --> F["tox -epy310"]
    E -- "Rust Tests" --> G["tox -erust"]
    E -- "C API Tests" --> H["make ctest"]
    
    F --> I["Run Style Checks"]
    G --> I
    H --> I
    
    I -- "Python Style" --> J["tox -elint"]
    I -- "Rust Style" --> K["cargo clippy"]
    I -- "C Style" --> L["make cformat"]
    
    J --> M["Create Pull Request"]
    K --> M
    L --> M
    
    M --> N["GitHub CI Tests"]
    N --> O["Code Review Process"]
    O -- "Needs Changes" --> D
    O -- "Approved" --> P["Merge to Repository"]
    
    subgraph "Key Files"
    Q[".github/CODEOWNERS\n(Defines reviewers)"]
    R["CONTRIBUTING.md\n(Contribution guide)"]
    S["Makefile\n(Build & test targets)"]
    T["tox.ini\n(Test configuration)"]
    end
    
    R -.-> C
    R -.-> E
    R -.-> I
    Q -.-> O
    S -.-> E
    S -.-> I
    T -.-> F
    T -.-> G
```

Sources: [CONTRIBUTING.md:1-40](), [Makefile:21-80](), [tox.ini:1-65]()

## Code of Conduct

All contributors to Qiskit are expected to adhere to the Qiskit Code of Conduct. This ensures a welcoming and inclusive environment for all participants.

Sources: [CONTRIBUTING.md:42-49](), [CODE_OF_CONDUCT.md:1-3]()

## Choosing an Issue to Work On

Qiskit uses specific GitHub labels to help contributors find suitable issues:

| Label | Description |
|-------|-------------|
| `good first issue` | Simplest issues, ideal for newcomers. Fully scoped with clear approaches. |
| `help wanted` | More complex issues that core maintainers need help with. |
| `short project` | Larger work requiring more significant time commitment (e.g., hackathons). |

Sources: [CONTRIBUTING.md:51-57]()

## Development Environment Setup

### Python Virtual Environment

Qiskit development uses virtual environments to isolate dependencies. A minimum of `pip>=25.1` is required to use the `--group` feature for developer dependency management.

**Using venv**:
```bash
python3 -m venv ~/.venvs/qiskit-dev
source ~/.venvs/qiskit-dev/bin/activate
pip install -U pip
pip install -e .
pip install --group dev
```

**Using Conda**:
```bash
conda create -y -n QiskitDevenv python=3
conda activate QiskitDevenv
pip install -e .
```

Sources: [CONTRIBUTING.md:59-125]()

### Rust Compiler Installation

Qiskit's core performance-critical routines are written in Rust. Building from source requires a Rust compiler (minimum `rustc 1.87`).

**Installing Rust via rustup**:
Rustup automatically installs the correct version based on the project's configuration. For Windows users, Visual C++ build tools are also required.

Sources: [README.md:8-10](), [CONTRIBUTING.md:126-145]()

### Installing Qiskit from Source

Qiskit uses `setuptools-rust` for the multi-language build process.

```bash
# Editable install
pip install -e .

# Recompile Rust components after changes
python setup.py build_rust --inplace
```

**Build Profiles**:
- By default, `pip install -e .` builds Rust in **debug mode** (fast compile, slow execution).
- Use `QISKIT_BUILD_PROFILE=release` to build optimized Rust binaries.

Sources: [CONTRIBUTING.md:146-154](), [pyproject.toml:1-9](), [tox.ini:43-46]()

## Issues and Pull Requests

### Pull Request Checklist

Before marking a PR as "ready for review", ensure:
1. **Code Style**: All style checks pass (`tox -elint`).
2. **Tests**: All tests pass (`tox`, `make ctest`, `cargo test`).
3. **Documentation**: Docstrings updated and new APIs added to indexes.
4. **Release Notes**: Added using `reno` for user-facing changes.
5. **CLA Signed**: Contributor License Agreement signed.

Sources: [CONTRIBUTING.md:155-230]()

### Code Review and Ownership

PRs are reviewed by the community, but final approval and merging are handled by **Code Owners**.

- The `@Qiskit/terra-core` team has global ownership.
- Specific modules have additional owners (e.g., `primitives/` is owned by `@Qiskit/qiskit-primitives`).
- Approvals from at least one code owner are required for merging.

Sources: [.github/CODEOWNERS:1-30](), [qiskit_bot.yaml:5-21]()

## Code Style Enforcement

Qiskit enforces strict style standards across Python, Rust, and C.

### Python Style
- **black**: Code formatting (line length 100).
- **ruff**: Fast linting and import sorting.
- **pylint**: Static analysis for bugs and code smells.

```bash
# Run Python linting
tox -elint
# Auto-fix formatting
tox -eblack
```

Sources: [Makefile:34-45](), [tox.ini:47-70](), [CONTRIBUTING.md:753-783]()

### Rust Style
- **cargo fmt**: Formatting checks.
- **clippy**: Linter for Rust anti-patterns. CI treats all clippy warnings as errors (`-D warnings`).

```bash
# Run Rust linting
cargo fmt --check
cargo clippy --all-targets -- -D warnings
```

Sources: [tox.ini:55-57](), [CONTRIBUTING.md:784-792]()

### C Style
- **clang-format**: Enforces C style for the C API layer.

```bash
# Run C formatting
make cformat
# Apply C formatting
make fix_cformat
```

Sources: [Makefile:115-121](), [CONTRIBUTING.md:793-800]()

## Testing Infrastructure

Qiskit uses a three-tier testing system to cover its hybrid architecture.

| Tier | Tool | Command | Purpose |
|------|------|---------|---------|
| Python | `stestr` / `pytest` | `tox -epy311` | User API and high-level logic |
| Rust | `cargo test` | `tox -erust` | Performance-critical core |
| C API | `ctest` | `make ctest` | Standalone C library verification |

**Coverage Reporting**:
The project uses `grcov` for Rust coverage and `coverage.py` for Python, combining them into a single report for Coveralls.

Sources: [Makefile:49-74](), [Makefile:158-177](), [tox.ini:6-38](), [.github/workflows/coverage.yml:51-88]()

## Release Management

### Release Notes (reno)
Every user-facing change must include a release note.

```bash
# Create a new note
reno new my-feature-description
```

Release notes are categorized into `features`, `fixes`, `deprecations`, etc., and organized by sub-modules like `circuits` or `transpiler`.

Sources: [CONTRIBUTING.md:291-428](), [releasenotes/config.yaml:1-35]()

### Development Cycle
Qiskit follows a stable/main branch model.
- **main**: Active development for the next minor/major release.
- **stable/X.Y**: Maintenance branch for version X.Y, receiving only bug fixes.

Sources: [CONTRIBUTING.md:849-863]()

## Dependency Management

Dependencies are defined in `pyproject.toml`. Optional features (like `visualization` or `qasm3-import`) are managed via `project.optional-dependencies`.

```python
# Check for optional dependency in code
from qiskit.utils.optionals import HAS_MATPLOTLIB
if HAS_MATPLOTLIB:
    # use matplotlib
```

Sources: [pyproject.toml:55-80](), [qiskit/utils/optionals.py:103-108]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/coverage.yml](.github/workflows/coverage.yml)
- [.github/workflows/ctests.yml](.github/workflows/ctests.yml)
- [.github/workflows/docs_deploy.yml](.github/workflows/docs_deploy.yml)
- [.github/workflows/image-tests.yml](.github/workflows/image-tests.yml)
- [.github/workflows/miri.yml](.github/workflows/miri.yml)
- [.github/workflows/qpy.yml](.github/workflows/qpy.yml)
- [.github/workflows/randomized_tests.yml](.github/workflows/randomized_tests.yml)
- [.github/workflows/rust-tests.yml](.github/workflows/rust-tests.yml)
- [.github/workflows/slow.yml](.github/workflows/slow.yml)
- [.github/workflows/test-linux.yml](.github/workflows/test-linux.yml)
- [.github/workflows/test-mac.yml](.github/workflows/test-mac.yml)
- [.github/workflows/test-windows.yml](.github/workflows/test-windows.yml)
- [.github/workflows/wheels-build.yml](.github/workflows/wheels-build.yml)
- [.github/workflows/wheels.yml](.github/workflows/wheels.yml)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [Makefile](Makefile)
- [README.md](README.md)
- [crates/accelerate/src/lib.rs](crates/accelerate/src/lib.rs)
- [crates/accelerate/src/twirling.rs](crates/accelerate/src/twirling.rs)
- [crates/circuit/src/circuit_data.rs](crates/circuit/src/circuit_data.rs)
- [crates/circuit/src/circuit_instruction.rs](crates/circuit/src/circuit_instruction.rs)
- [crates/circuit/src/converters.rs](crates/circuit/src/converters.rs)
- [crates/circuit/src/dag_circuit.rs](crates/circuit/src/dag_circuit.rs)
- [crates/circuit/src/dag_node.rs](crates/circuit/src/dag_node.rs)
- [crates/circuit/src/gate_matrix.rs](crates/circuit/src/gate_matrix.rs)
- [crates/circuit/src/imports.rs](crates/circuit/src/imports.rs)
- [crates/circuit/src/operations.rs](crates/circuit/src/operations.rs)
- [crates/circuit/src/packed_instruction.rs](crates/circuit/src/packed_instruction.rs)
- [crates/pyext/src/lib.rs](crates/pyext/src/lib.rs)
- [crates/transpiler/src/passes/high_level_synthesis.rs](crates/transpiler/src/passes/high_level_synthesis.rs)
- [crates/transpiler/src/passes/mod.rs](crates/transpiler/src/passes/mod.rs)
- [pyproject.toml](pyproject.toml)
- [qiskit/__init__.py](qiskit/__init__.py)
- [qiskit/circuit/barrier.py](qiskit/circuit/barrier.py)
- [qiskit/circuit/measure.py](qiskit/circuit/measure.py)
- [qiskit/circuit/parameter.py](qiskit/circuit/parameter.py)
- [qiskit/circuit/parameterexpression.py](qiskit/circuit/parameterexpression.py)
- [qiskit/circuit/parametertable.py](qiskit/circuit/parametertable.py)
- [qiskit/circuit/parametervector.py](qiskit/circuit/parametervector.py)
- [qiskit/circuit/quantumcircuit.py](qiskit/circuit/quantumcircuit.py)
- [qiskit/circuit/reset.py](qiskit/circuit/reset.py)
- [qiskit/compiler/transpiler.py](qiskit/compiler/transpiler.py)
- [qiskit/primitives/__init__.py](qiskit/primitives/__init__.py)
- [qiskit/primitives/backend_estimator_v2.py](qiskit/primitives/backend_estimator_v2.py)
- [qiskit/primitives/backend_sampler_v2.py](qiskit/primitives/backend_sampler_v2.py)
- [qiskit/primitives/base/__init__.py](qiskit/primitives/base/__init__.py)
- [qiskit/primitives/base/base_estimator.py](qiskit/primitives/base/base_estimator.py)
- [qiskit/primitives/base/base_sampler.py](qiskit/primitives/base/base_sampler.py)
- [qiskit/primitives/containers/__init__.py](qiskit/primitives/containers/__init__.py)
- [qiskit/primitives/containers/estimator_pub.py](qiskit/primitives/containers/estimator_pub.py)
- [qiskit/primitives/containers/sampler_pub.py](qiskit/primitives/containers/sampler_pub.py)
- [qiskit/primitives/statevector_estimator.py](qiskit/primitives/statevector_estimator.py)
- [qiskit/primitives/statevector_sampler.py](qiskit/primitives/statevector_sampler.py)
- [qiskit/primitives/utils.py](qiskit/primitives/utils.py)
- [qiskit/transpiler/__init__.py](qiskit/transpiler/__init__.py)
- [qiskit/transpiler/passes/__init__.py](qiskit/transpiler/passes/__init__.py)
- [qiskit/transpiler/passes/optimization/__init__.py](qiskit/transpiler/passes/optimization/__init__.py)
- [qiskit/transpiler/passmanager_config.py](qiskit/transpiler/passmanager_config.py)
- [qiskit/transpiler/preset_passmanagers/__init__.py](qiskit/transpiler/preset_passmanagers/__init__.py)
- [qiskit/transpiler/preset_passmanagers/builtin_plugins.py](qiskit/transpiler/preset_passmanagers/builtin_plugins.py)
- [qiskit/transpiler/preset_passmanagers/common.py](qiskit/transpiler/preset_passmanagers/common.py)
- [qiskit/transpiler/preset_passmanagers/generate_preset_pass_manager.py](qiskit/transpiler/preset_passmanagers/generate_preset_pass_manager.py)
- [qiskit/transpiler/preset_passmanagers/level0.py](qiskit/transpiler/preset_passmanagers/level0.py)
- [qiskit/transpiler/preset_passmanagers/level1.py](qiskit/transpiler/preset_passmanagers/level1.py)
- [qiskit/transpiler/preset_passmanagers/level2.py](qiskit/transpiler/preset_passmanagers/level2.py)
- [qiskit/transpiler/preset_passmanagers/level3.py](qiskit/transpiler/preset_passmanagers/level3.py)
- [qiskit/transpiler/preset_passmanagers/plugin.py](qiskit/transpiler/preset_passmanagers/plugin.py)
- [test/python/circuit/library/test_pauli_product_rotation.py](test/python/circuit/library/test_pauli_product_rotation.py)
- [test/python/circuit/test_circuit_multi_registers.py](test/python/circuit/test_circuit_multi_registers.py)
- [test/python/circuit/test_circuit_operations.py](test/python/circuit/test_circuit_operations.py)
- [test/python/circuit/test_circuit_properties.py](test/python/circuit/test_circuit_properties.py)
- [test/python/circuit/test_parameters.py](test/python/circuit/test_parameters.py)
- [test/python/circuit/test_rust_equivalence.py](test/python/circuit/test_rust_equivalence.py)
- [test/python/compiler/test_transpiler.py](test/python/compiler/test_transpiler.py)
- [test/python/primitives/containers/test_estimator_pub.py](test/python/primitives/containers/test_estimator_pub.py)
- [test/python/primitives/containers/test_sampler_pub.py](test/python/primitives/containers/test_sampler_pub.py)
- [test/python/primitives/test_backend_estimator_v2.py](test/python/primitives/test_backend_estimator_v2.py)
- [test/python/primitives/test_backend_sampler_v2.py](test/python/primitives/test_backend_sampler_v2.py)
- [test/python/primitives/test_statevector_estimator.py](test/python/primitives/test_statevector_estimator.py)
- [test/python/primitives/test_statevector_sampler.py](test/python/primitives/test_statevector_sampler.py)
- [test/python/transpiler/test_clifford_t_passmanager.py](test/python/transpiler/test_clifford_t_passmanager.py)
- [test/python/transpiler/test_passmanager_config.py](test/python/transpiler/test_passmanager_config.py)
- [test/python/transpiler/test_passmanager_run.py](test/python/transpiler/test_passmanager_run.py)
- [test/python/transpiler/test_preset_passmanagers.py](test/python/transpiler/test_preset_passmanagers.py)
- [tox.ini](tox.ini)

</details>



This page defines key terms, jargon, and abbreviations used within the Qiskit codebase. It aims to provide a clear understanding of these concepts for new and existing developers, including pointers to relevant code for deeper exploration.

## Qiskit Core Concepts

### QuantumCircuit
The fundamental Python object representing a quantum circuit. It is a sequence of quantum operations on a set of qubits and classical bits. Internally, it leverages a Rust-accelerated data structure for performance.
- **Python Class**: `qiskit.circuit.quantumcircuit.QuantumCircuit` [qiskit/circuit/quantumcircuit.py:111-111]()
- **Rust Data Structure**: `CircuitData` [qiskit/circuit/quantumcircuit.py:36-36]() (Python binding), `crates/circuit/src/circuit_data.rs:162-162]()` (Rust implementation)
- **Key Attributes**:
    - `data`: A list of `CircuitInstruction` objects representing the operations in the circuit. [qiskit/circuit/quantumcircuit.py:173-174]()
    - `_data`: A Python-space handle to the underlying Rust `QkCircuit` object. [qiskit/circuit/quantumcircuit.py:175-175]()

### Instruction
The base class for all operations that can be added to a `QuantumCircuit`. This includes gates, measurements, resets, and control-flow operations.
- **Python Class**: `qiskit.circuit.instruction.Instruction` [qiskit/circuit/quantumcircuit.py:42-42]()
- **Rust Enum**: `Operation` [crates/circuit/src/operations.rs:32-32]() (See `OperationRef` and `PyOpKind`)

### Gate
A subclass of `Instruction` representing a quantum gate. Gates are the fundamental building blocks of quantum circuits, performing unitary operations on qubits.
- **Python Class**: `qiskit.circuit.gate.Gate` [qiskit/circuit/quantumcircuit.py:43-43]()
- **Rust Enum**: `StandardGate` [qiskit/circuit/quantumcircuit.py:37-37]() (Python binding), `crates/circuit/src/operations.rs:33-33]()` (Rust implementation)

### Parameter
A symbolic variable that can be used in quantum circuits, allowing for the creation of parameterized circuits. These can be bound to numerical values later.
- **Python Class**: `qiskit.circuit.parameter.Parameter` [qiskit/circuit/quantumcircuit.py:44-44]()
- **Rust Struct**: `ParameterExpression` [crates/circuit/src/parameter/parameter_expression.rs:26-26]() (Note: `ParameterUuid` is used for identification in Rust [crates/circuit/src/dag_circuit.rs:90-90]())

### ParameterExpression
An algebraic expression involving one or more `Parameter` objects. This enables complex symbolic computations within circuits.
- **Python Class**: `qiskit.circuit.parameterexpression.ParameterExpression` [qiskit/circuit/quantumcircuit.py:68-68]()
- **Rust Struct**: `ParameterExpression` [crates/circuit/src/circuit_data.rs:36-36]()

### DAGCircuit
A directed acyclic graph (DAG) representation of a quantum circuit. This representation is used extensively by the transpiler for analysis and optimization.
- **Python Class**: `qiskit.dagcircuit.DAGCircuit` [test/python/compiler/test_transpiler.py:85-85]()
- **Rust Data Structure**: `DAGCircuit` [crates/circuit/src/dag_circuit.rs:209-209]()
- **Conversion**: `circuit_to_dag()` converts a `QuantumCircuit` to a `DAGCircuit`. [test/python/compiler/test_transpiler.py:84-84]()

## Transpiler Concepts

### Transpiler
The component responsible for optimizing and mapping quantum circuits to specific hardware architectures. It transforms a `QuantumCircuit` into an equivalent one that can be executed on a target backend.
- **Main Function**: `qiskit.compiler.transpile()` [test/python/compiler/test_transpiler.py:83-83]()

### PassManager
A container for a sequence of transpiler passes. It orchestrates the execution of these passes to transform a circuit.
- **Python Class**: `qiskit.transpiler.PassManager` [test/python/compiler/test_transpiler.py:93-93]()

### StagedPassManager
A specialized `PassManager` that organizes passes into distinct stages (e.g., layout, routing, optimization). This structure is used by the preset pass managers.
- **Implementation**: Used in `generate_preset_pass_manager` [test/python/transpiler/test_preset_passmanagers.py:54-54]()

### Transpiler Passes
Individual algorithms or transformations applied to a quantum circuit during transpilation.
- **Examples**: `SabreLayout` [test/python/compiler/test_transpiler.py:100-100](), `GateDirection` [test/python/compiler/test_transpiler.py:97-97](), `VF2PostLayout` [test/python/compiler/test_transpiler.py:98-98]()

### Optimization Levels
Predefined configurations of the transpiler, ranging from 0 (no optimization) to 3 (heavy optimization).
- **Functions**: `level_0_pass_manager()` [test/python/compiler/test_transpiler.py:104-104](), `level1` [test/python/transpiler/test_preset_passmanagers.py:55-55](), `level2` [test/python/transpiler/test_preset_passmanagers.py:55-55](), `level3` [test/python/transpiler/test_preset_passmanagers.py:55-55]()

### CouplingMap
Represents the connectivity of qubits on a quantum device.
- **Python Class**: `qiskit.transpiler.CouplingMap` [test/python/compiler/test_transpiler.py:93-93]()

### Target
An object that encapsulates the capabilities and properties of a quantum backend, including basis gates, coupling map, and instruction properties.
- **Python Class**: `qiskit.transpiler.Target` [test/python/compiler/test_transpiler.py:105-105]()

## Primitives and Execution

### Sampler
A primitive that takes a quantum circuit and returns quasi-probability distributions of measurement outcomes.
- **Python Class**: `qiskit.primitives.StatevectorSampler` [README.md:88-89]()

### Estimator
A primitive that takes a quantum circuit and a list of observables, and returns expectation values.
- **Python Class**: `qiskit.primitives.StatevectorEstimator` [README.md:103-104]()

### BackendV2
An abstract base class for quantum backend providers.
- **Python Class**: `qiskit.providers.backend.BackendV2` [test/python/compiler/test_transpiler.py:87-87]()

## Quantum Information

### Pauli
Represents a single-qubit Pauli operator (I, X, Y, Z).
- **Python Class**: `qiskit.quantum_info.Pauli` [test/python/circuit/test_parameters.py:31-31]()

### SparsePauliOp
Represents a sparse sum of Pauli operators, useful for Hamiltonians.
- **Python Class**: `qiskit.quantum_info.SparsePauliOp` [README.md:99-99]()

## Build System and Rust Integration

### _accelerate
The Python module that exposes Rust-implemented functionalities to Python. This module is dynamically generated during the build process.
- **Python Module**: `qiskit._accelerate` [qiskit/__init__.py:48-48]()
- **Manual Definitions**: Submodules like `qiskit._accelerate.circuit` are manually defined in `sys.modules` [qiskit/__init__.py:55-121]()

### PyO3
A Rust library for creating Python extensions.
- **Usage**: Used for generating the extension module and handling Python-Rust type conversion [crates/circuit/src/circuit_data.rs:52-56]()

### setuptools-rust
A `setuptools` extension that allows building Rust projects as Python extensions.
- **Configuration**: Required in `pyproject.toml` [pyproject.toml:7-7]()

### Cargo
The Rust package manager and build system.
- **Make Commands**: `make build-clib` calls `cargo rustc` [Makefile:132-133]()

### cbindgen
A tool used to generate C header files from Rust code.
- **Make Command**: `make cheader` calls `cargo run -p qiskit-bindgen-cli` [Makefile:144-145]()

## Diagram: Qiskit Python-Rust Interaction

```mermaid
graph TD
    subgraph "Python Layer (qiskit/)"
        A["QuantumCircuit"] --> B["transpile()"]
        C["StatevectorSampler/Estimator"]
        D["SparsePauliOp"]
    end

    subgraph "Python-Rust Bridge (PyO3 / qiskit._accelerate)"
        E["_accelerate.circuit"]
        F["_accelerate.sabre"]
        G["_accelerate.pauli_expval"]
    end

    subgraph "Rust Layer (crates/)"
        H["CircuitData (circuit_data.rs)"]
        I["DAGCircuit (dag_circuit.rs)"]
        J["SabreSwap (sabre/src/lib.rs)"]
    end

    A -- "wraps" --> E
    B -- "calls" --> F
    C -- "accelerated via" --> G
    D -- "accelerated via" --> G
    
    E -- "impl by" --> H
    F -- "uses" --> J
    H -- "converts to" --> I
```
Sources:
- [qiskit/circuit/quantumcircuit.py:36-37]()
- [qiskit/__init__.py:48-90]()
- [crates/circuit/src/circuit_data.rs:162-165]()
- [crates/circuit/src/dag_circuit.rs:209-210]()

## Diagram: Transpiler Data Flow

```mermaid
graph TD
    subgraph "Input Space"
        QC["QuantumCircuit"]
        TGT["Target / BackendV2"]
    end

    subgraph "Transpilation Pipeline (qiskit.transpiler)"
        GP["generate_preset_pass_manager"]
        SPM["StagedPassManager"]
        
        subgraph "Stages"
            INIT["init"]
            LAY["layout (SabreLayout/VF2Layout)"]
            ROU["routing (SabreSwap)"]
            TRANS["translation (BasisTranslator)"]
            OPT["optimization (Optimize1qGates)"]
        end
    end

    QC --> GP
    TGT --> GP
    GP --> SPM
    SPM --> INIT
    INIT --> LAY
    LAY --> ROU
    ROU --> TRANS
    TRANS --> OPT
    OPT --> FINAL["Optimized QuantumCircuit"]

    subgraph "Code Entities"
        LAY_C["VF2Layout (vf2_layout.rs)"]
        ROU_C["SabreSwap (sabre/src/lib.rs)"]
    end

    LAY -.-> LAY_C
    ROU -.-> ROU_C
```
Sources:
- [test/python/compiler/test_transpiler.py:83-107]()
- [test/python/transpiler/test_preset_passmanagers.py:65-95]()
- [qiskit/transpiler/passes/__init__.py:20-191]()
- [qiskit/__init__.py:90-100]()

Sources:
- [qiskit/circuit/quantumcircuit.py]()
- [README.md]()
- [qiskit/__init__.py]()
- [crates/circuit/src/dag_circuit.rs]()
- [test/python/compiler/test_transpiler.py]()
- [Makefile]()
- [pyproject.toml]()
- [test/python/circuit/test_parameters.py]()
- [test/python/transpiler/test_preset_passmanagers.py]()
- [qiskit/transpiler/passes/__init__.py]()
- [crates/circuit/src/circuit_data.rs]()
- [tox.ini]()