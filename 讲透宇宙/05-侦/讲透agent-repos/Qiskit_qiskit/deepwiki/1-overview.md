<!-- source: DeepWiki mcp.deepwiki.com · repo Qiskit/qiskit · page 1 Overview · fetched 2026-11-19 -->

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

