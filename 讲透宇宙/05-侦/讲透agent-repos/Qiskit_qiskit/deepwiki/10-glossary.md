<!-- source: DeepWiki mcp.deepwiki.com · repo Qiskit/qiskit · page 10 Glossary · fetched 2026-11-19 -->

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