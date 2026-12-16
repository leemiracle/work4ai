# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [cirq-aqt/setup.py](cirq-aqt/setup.py)
- [cirq-core/cirq/__init__.py](cirq-core/cirq/__init__.py)
- [cirq-core/cirq/json_resolver_cache.py](cirq-core/cirq/json_resolver_cache.py)
- [cirq-core/cirq/ops/__init__.py](cirq-core/cirq/ops/__init__.py)
- [cirq-core/cirq/protocols/__init__.py](cirq-core/cirq/protocols/__init__.py)
- [cirq-core/cirq/protocols/json_test_data/spec.py](cirq-core/cirq/protocols/json_test_data/spec.py)
- [cirq-core/cirq/transformers/__init__.py](cirq-core/cirq/transformers/__init__.py)
- [cirq-core/cirq/transformers/analytical_decompositions/__init__.py](cirq-core/cirq/transformers/analytical_decompositions/__init__.py)
- [cirq-core/cirq/transformers/analytical_decompositions/pauli_string_decomposition.py](cirq-core/cirq/transformers/analytical_decompositions/pauli_string_decomposition.py)
- [cirq-core/cirq/transformers/analytical_decompositions/pauli_string_decomposition_test.py](cirq-core/cirq/transformers/analytical_decompositions/pauli_string_decomposition_test.py)
- [cirq-core/cirq/transformers/analytical_decompositions/two_qubit_state_preparation.py](cirq-core/cirq/transformers/analytical_decompositions/two_qubit_state_preparation.py)
- [cirq-core/cirq/transformers/analytical_decompositions/two_qubit_state_preparation_test.py](cirq-core/cirq/transformers/analytical_decompositions/two_qubit_state_preparation_test.py)
- [cirq-core/setup.py](cirq-core/setup.py)
- [cirq-google/setup.py](cirq-google/setup.py)
- [cirq-ionq/setup.py](cirq-ionq/setup.py)
- [cirq-pasqal/setup.py](cirq-pasqal/setup.py)
- [cirq-web/setup.py](cirq-web/setup.py)
- [dev_tools/modules_test_data/mod1/setup.py](dev_tools/modules_test_data/mod1/setup.py)
- [docs/_book.yaml](docs/_book.yaml)
- [docs/build/_index.yaml](docs/build/_index.yaml)
- [docs/experiments/_index.yaml](docs/experiments/_index.yaml)
- [docs/hardware/_index.yaml](docs/hardware/_index.yaml)
- [docs/noise/_index.yaml](docs/noise/_index.yaml)
- [docs/noise/qcvv/xeb_theory.ipynb](docs/noise/qcvv/xeb_theory.ipynb)
- [docs/simulate/_index.yaml](docs/simulate/_index.yaml)
- [docs/transform/_index.yaml](docs/transform/_index.yaml)
- [pyproject.toml](pyproject.toml)
- [setup.py](setup.py)

</details>



Cirq is a Python framework for creating, manipulating, and optimizing quantum circuits and running them on quantum computers and simulators. It is specifically designed for Noisy Intermediate-Scale Quantum (NISQ) computers, where hardware constraints—such as qubit connectivity and gate fidelities—are critical to algorithm performance.

Cirq provides a comprehensive suite of tools for:
- **Circuit Construction**: Defining quantum programs using a hierarchical model of gates and moments.
- **Hardware Modeling**: Representing specific hardware constraints, topologies, and noise profiles.
- **Simulation**: Executing circuits on local simulators, including state-vector, density-matrix, and Clifford simulators.
- **Optimization**: Transforming circuits through analytical decompositions and heuristic compilers.
- **Execution**: Running programs on real quantum hardware, such as Google's Sycamore processors.

```mermaid
graph TD
    subgraph "Core Framework (cirq-core)"
        Core["Fundamental Abstractions"]
        Circuit["Circuit System\n(Circuit, Moment, Operation)"]
        Simulation["Simulation System\n(Simulator, StateVector)"]
        Transformers["Transformation System\n(Optimizers, Decompositions)"]
        Protocols["Protocol System\n(Unitary, Decompose, JSON)"]
        Core --> Circuit
        Core --> Simulation
        Core --> Transformers
        Core --> Protocols
    end
    
    subgraph "Hardware Integration"
        Google["cirq-google\n(Google Quantum AI)"]
        IonQ["cirq-ionq\n(IonQ)"]
        AQT["cirq-aqt\n(Alpine Quantum Tech)"]
        Pasqal["cirq-pasqal\n(Neutral Atoms)"]
    end
    
    subgraph "Visualization & Tools"
        Web["cirq-web\n(3D/Web Visualization)"]
        Exps["cirq-core/experiments\n(XEB, Benchmarking)"]
    end
    
    Core --> Google
    Core --> IonQ
    Core --> AQT
    Core --> Pasqal
    Core --> Web
    Core --> Exps
```

Sources: [README.md:6-16](), [README.md:31-49](), [cirq-core/cirq/__init__.py:15-16](), [setup.py:33-36]().

## Architecture and Module Layout

Cirq is organized as a metapackage that installs several specialized sub-packages. The primary logic resides in `cirq-core`, while hardware-specific integrations are maintained in separate modules to allow for independent versioning and dependency management.

### Package Structure
- **`cirq-core`**: The foundation containing all hardware-agnostic quantum primitives [cirq-core/setup.py:24-29]().
- **`cirq-google`**: Tools and API clients specifically for Google's Quantum Computing Service [cirq-google/setup.py:26-28]().
- **`cirq-aqt`**, **`cirq-ionq`**, **`cirq-pasqal`**: Integrations for Trapped Ion and Neutral Atom hardware providers.
- **`cirq-web`**: Web-based visualization components using TypeScript and Three.js.

### Internal Module Organization
The `cirq` namespace flattens many sub-modules for ease of use, but internally it is partitioned by functionality:

| Module | Purpose | Key Entities |
| :--- | :--- | :--- |
| `cirq.circuits` | Circuit data structures | `Circuit`, `Moment`, `FrozenCircuit` |
| `cirq.ops` | Gates and operations | `Gate`, `Operation`, `PauliString`, `GateFamily` |
| `cirq.sim` | Simulation engines | `Simulator`, `DensityMatrixSimulator`, `CliffordSimulator` |
| `cirq.devices` | Hardware abstractions | `Device`, `GridQubit`, `NoiseModel` |
| `cirq.transformers` | Compilation & Optimization | `RouteCQC`, `PointOptimizer`, `SynchronizeTerminalMeasurements` |
| `cirq.protocols` | Structural subtyping | `unitary`, `decompose`, `to_json` |

Sources: [cirq-core/cirq/__init__.py:27-59](), [cirq-core/cirq/__init__.py:67-118](), [setup.py:41-42]().

## Core Circuit Representation

Cirq represents quantum programs as a `Circuit`, which is a collection of `Moment` objects. Each `Moment` represents a slice of time where `Operation`s act on disjoint sets of `Qid` (Quantum Identifiers).

```mermaid
classDiagram
    class Circuit {
        +moments: List[Moment]
        +append(ops)
        +all_qubits()
    }
    class Moment {
        +operations: Tuple[Operation]
        +qubits: FrozenSet[Qid]
    }
    class Operation {
        +gate: Gate
        +qubits: Tuple[Qid]
    }
    class Gate {
        +on(*qubits) Operation
        +num_qubits() int
    }
    class Qid {
        +dimension: int
    }

    Circuit "1" *-- "n" Moment : contains
    Moment "1" *-- "n" Operation : contains
    Operation "1" o-- "1" Gate : applies
    Operation "1" o-- "n" Qid : acts on
    Qid <|-- GridQubit
    Qid <|-- LineQubit
```

- **`Gate`**: A mathematical operator (e.g., `cirq.X`, `cirq.CNOT`) [cirq-core/cirq/ops/__init__.py:188-189]().
- **`Operation`**: A binding of a `Gate` to specific qubits (e.g., `cirq.X(q0)`) [cirq-core/cirq/ops/__init__.py:105-105]().
- **`Moment`**: A horizontal slice of a circuit where all operations occur "simultaneously" in the circuit's logical timeline [cirq-core/cirq/__init__.py:74-74]().

Sources: [cirq-core/cirq/__init__.py:67-79](), [cirq-core/cirq/ops/__init__.py:14-14]().

## Simulation and Protocols

Cirq relies on a **Protocol System** to interact with objects without knowing their concrete types. For example, the `cirq.unitary` protocol attempts to retrieve a matrix representation from any object that supports it.

### Common Protocols
- **`cirq.unitary(obj)`**: Returns the unitary matrix of a gate or operation [cirq-core/cirq/protocols/__init__.py:176-176]().
- **`cirq.decompose(obj)`**: Breaks an operation into simpler component operations [cirq-core/cirq/protocols/__init__.py:73-80]().
- **`cirq.resolve_parameters(obj, resolver)`**: Replaces symbolic `sympy` expressions with concrete values [cirq-core/cirq/protocols/__init__.py:158-165]().

### Simulator Implementations
The `cirq.sim` module provides various engines to execute circuits:
- **`Simulator`**: A sparse state-vector simulator for pure states [cirq-core/cirq/protocols/json_test_data/spec.py:169-169]().
- **`DensityMatrixSimulator`**: Handles noisy circuits and mixed states [cirq-core/cirq/protocols/json_test_data/spec.py:37-37]().
- **`CliffordSimulator`**: Efficiently simulates stabilizer circuits with thousands of qubits [cirq-core/cirq/protocols/json_test_data/spec.py:168-168]().

Sources: [cirq-core/cirq/protocols/__init__.py:15-177](), [cirq-core/cirq/json_resolver_cache.py:121-123]().

## Transformation and Optimization

Circuits are often transformed before execution to satisfy hardware constraints or to reduce gate counts. This is handled by the `cirq.transformers` module.

```mermaid
graph LR
    Input["Original Circuit"] --> T1["Decomposition\n(expand_composite)"]
    T1 --> T2["Optimization\n(merge_single_qubit_gates)"]
    T2 --> T3["Routing\n(RouteCQC)"]
    T3 --> Output["Hardware-Native Circuit"]

    subgraph "Transformers (cirq.transformers)"
        T1
        T2
        T3
    end
```

Key transformation categories:
- **Analytical Decompositions**: Converting arbitrary unitaries into native gates like `CZ` or `FSimGate` [cirq-core/cirq/transformers/__init__.py:17-42]().
- **Routing**: Mapping logical qubits to a hardware graph (e.g., `GridDevice`) using algorithms like `RouteCQC` [cirq-core/cirq/transformers/__init__.py:50-57]().
- **Gate Merging**: Combining adjacent single-qubit rotations into a single `PhasedXZGate` to reduce noise [cirq-core/cirq/transformers/__init__.py:103-108]().

Sources: [cirq-core/cirq/transformers/__init__.py:15-156](), [cirq-core/cirq/json_resolver_cache.py:146-149]().

## Hardware Integration and Serialization

Cirq provides a bridge to real-world quantum hardware through `cirq-google` and other provider modules.

### Device Modeling
The `Device` class enforces hardware constraints such as:
- Valid qubit connectivity [cirq-core/cirq/__init__.py:98-101]().
- Supported `Gateset` (the set of gates the hardware can physically execute) [cirq-core/cirq/ops/__init__.py:107-107]().
- `NoiseModel` describing the error rates of the hardware [cirq-core/cirq/__init__.py:92-94]().

### Serialization
To transmit circuits to remote services, Cirq uses a JSON serialization system. The `json_resolver_cache` maintains a mapping of string identifiers to Cirq classes, ensuring that complex objects like `CircuitOperation` or `FSimGate` can be reconstructed across process boundaries.

Sources: [cirq-core/cirq/json_resolver_cache.py:104-170](), [cirq-core/cirq/protocols/json_test_data/spec.py:23-28](), [cirq-google/setup.py:26-28]().

---

# Page: Core Circuit Representation

# Core Circuit Representation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cirq-core/cirq/circuits/circuit.py](cirq-core/cirq/circuits/circuit.py)
- [cirq-core/cirq/circuits/circuit_operation.py](cirq-core/cirq/circuits/circuit_operation.py)
- [cirq-core/cirq/circuits/circuit_operation_test.py](cirq-core/cirq/circuits/circuit_operation_test.py)
- [cirq-core/cirq/circuits/circuit_test.py](cirq-core/cirq/circuits/circuit_test.py)
- [cirq-core/cirq/circuits/frozen_circuit.py](cirq-core/cirq/circuits/frozen_circuit.py)
- [cirq-core/cirq/circuits/frozen_circuit_test.py](cirq-core/cirq/circuits/frozen_circuit_test.py)
- [cirq-core/cirq/circuits/moment.py](cirq-core/cirq/circuits/moment.py)
- [cirq-core/cirq/circuits/moment_test.py](cirq-core/cirq/circuits/moment_test.py)
- [cirq-core/cirq/devices/grid_qubit.py](cirq-core/cirq/devices/grid_qubit.py)
- [cirq-core/cirq/devices/grid_qubit_test.py](cirq-core/cirq/devices/grid_qubit_test.py)
- [cirq-core/cirq/devices/line_qubit.py](cirq-core/cirq/devices/line_qubit.py)
- [cirq-core/cirq/devices/line_qubit_test.py](cirq-core/cirq/devices/line_qubit_test.py)
- [cirq-core/cirq/ops/common_gates.py](cirq-core/cirq/ops/common_gates.py)
- [cirq-core/cirq/ops/common_gates_test.py](cirq-core/cirq/ops/common_gates_test.py)
- [cirq-core/cirq/ops/gate_operation.py](cirq-core/cirq/ops/gate_operation.py)
- [cirq-core/cirq/ops/gate_operation_test.py](cirq-core/cirq/ops/gate_operation_test.py)
- [cirq-core/cirq/ops/measurement_gate.py](cirq-core/cirq/ops/measurement_gate.py)
- [cirq-core/cirq/ops/measurement_gate_test.py](cirq-core/cirq/ops/measurement_gate_test.py)
- [cirq-core/cirq/ops/named_qubit.py](cirq-core/cirq/ops/named_qubit.py)
- [cirq-core/cirq/ops/named_qubit_test.py](cirq-core/cirq/ops/named_qubit_test.py)
- [cirq-core/cirq/ops/raw_types.py](cirq-core/cirq/ops/raw_types.py)
- [cirq-core/cirq/ops/raw_types_test.py](cirq-core/cirq/ops/raw_types_test.py)
- [cirq-core/cirq/ops/swap_gates.py](cirq-core/cirq/ops/swap_gates.py)
- [cirq-core/cirq/ops/three_qubit_gates.py](cirq-core/cirq/ops/three_qubit_gates.py)
- [cirq-core/cirq/ops/three_qubit_gates_test.py](cirq-core/cirq/ops/three_qubit_gates_test.py)
- [cirq-core/cirq/protocols/circuit_diagram_info_protocol.py](cirq-core/cirq/protocols/circuit_diagram_info_protocol.py)
- [cirq-core/cirq/protocols/circuit_diagram_info_protocol_test.py](cirq-core/cirq/protocols/circuit_diagram_info_protocol_test.py)
- [cirq-core/cirq/protocols/json_test_data/CCY.json](cirq-core/cirq/protocols/json_test_data/CCY.json)
- [cirq-core/cirq/protocols/json_test_data/CCY.repr](cirq-core/cirq/protocols/json_test_data/CCY.repr)
- [cirq-core/cirq/protocols/json_test_data/MeasurementKey.json](cirq-core/cirq/protocols/json_test_data/MeasurementKey.json)
- [cirq-core/cirq/protocols/json_test_data/MeasurementKey.repr](cirq-core/cirq/protocols/json_test_data/MeasurementKey.repr)
- [cirq-core/cirq/protocols/json_test_data/Moment.json](cirq-core/cirq/protocols/json_test_data/Moment.json)
- [cirq-core/cirq/protocols/json_test_data/Moment.repr](cirq-core/cirq/protocols/json_test_data/Moment.repr)
- [cirq-core/cirq/protocols/measurement_key_protocol.py](cirq-core/cirq/protocols/measurement_key_protocol.py)
- [cirq-core/cirq/protocols/measurement_key_protocol_test.py](cirq-core/cirq/protocols/measurement_key_protocol_test.py)
- [cirq-core/cirq/transformers/measurement_transformers.py](cirq-core/cirq/transformers/measurement_transformers.py)
- [cirq-core/cirq/transformers/measurement_transformers_test.py](cirq-core/cirq/transformers/measurement_transformers_test.py)
- [cirq-core/cirq/value/measurement_key.py](cirq-core/cirq/value/measurement_key.py)
- [cirq-core/cirq/value/measurement_key_test.py](cirq-core/cirq/value/measurement_key_test.py)
- [cirq-core/cirq/value/value_equality_attr.py](cirq-core/cirq/value/value_equality_attr.py)
- [cirq-core/cirq/value/value_equality_attr_test.py](cirq-core/cirq/value/value_equality_attr_test.py)

</details>



## Introduction

This page provides an overview of the fundamental data structures used to represent quantum circuits in Cirq. The architecture follows a hierarchical model where circuits are composed of moments, which in turn contain operations acting on qubits.

The core representation focuses on the static structure of quantum programs. For sophisticated control flow, see [Advanced Circuit Operations](#2.1). For the mathematical properties of the gates themselves, see [Gates and Operations Reference](#2.2).

## Circuit Hierarchy

Cirq's circuit representation is built upon the `AbstractCircuit` base class [cirq-core/cirq/circuits/circuit.py:104-136](). This interface is implemented by two primary classes:

*   `Circuit`: A mutable representation that supports dynamic modification like `append`, `insert`, and `__setitem__` [cirq-core/cirq/circuits/circuit.py:927-1050]().
*   `FrozenCircuit`: An immutable, hashable version of a circuit [cirq-core/cirq/circuits/frozen_circuit.py:34-40]().

### Code Entity Space to Natural Language Space

The following diagram maps the high-level quantum concepts to their specific class implementations in the Cirq codebase.

```mermaid
graph TD
    subgraph "Natural Language Space"
        QuantumProgram["Quantum Program"]
        TimeSlice["Time Slice"]
        Action["Quantum Action"]
        PhysicalQubit["Quantum Bit"]
        MathematicalRule["Unitary/Channel Rule"]
    end

    subgraph "Code Entity Space"
        CircuitEntity["cirq.Circuit / cirq.FrozenCircuit"]
        MomentEntity["cirq.Moment"]
        OperationEntity["cirq.Operation / cirq.GateOperation"]
        QidEntity["cirq.Qid"]
        GateEntity["cirq.Gate"]
    end

    CircuitEntity --- QuantumProgram
    MomentEntity --- TimeSlice
    OperationEntity --- Action
    QidEntity --- PhysicalQubit
    GateEntity --- MathematicalRule

    CircuitEntity -->|"Sequence of"| MomentEntity
    MomentEntity -->|"Set of"| OperationEntity
    OperationEntity -->|"Uses"| GateEntity
    OperationEntity -->|"Acts on"| QidEntity
```
Sources: [cirq-core/cirq/circuits/circuit.py:15-20](), [cirq-core/cirq/circuits/moment.py:51-67](), [cirq-core/cirq/ops/raw_types.py:181-197](), [cirq-core/cirq/ops/raw_types.py:507-517]()

## Core Components

### Qubits (Qid)
The `Qid` class identifies a quantum object [cirq-core/cirq/ops/raw_types.py:43-55](). It is defined by its `dimension` (2 for qubits, 3 for qutrits, etc.) [cirq-core/cirq/ops/raw_types.py:67-72]() and a `_comparison_key` used for sorting and equality [cirq-core/cirq/ops/raw_types.py:57-65]().

Common implementations include:
*   `LineQubit`: Qubits arranged in a 1D line, identified by an integer `x` [cirq-core/cirq/devices/line_qubit.py:27-35]().
*   `GridQubit`: Qubits on a 2D lattice, identified by `row` and `col` [cirq-core/cirq/devices/grid_qubit.py:214-225]().
*   `NamedQubit`: Qubits identified by a simple string name [cirq-core/cirq/ops/named_qubit.py:25-33]().

### Gates and Operations
A `Gate` is a reusable effect that can be applied to qubits [cirq-core/cirq/ops/raw_types.py:181-197](). An `Operation` is the binding of a `Gate` to a specific set of `Qid`s [cirq-core/cirq/ops/raw_types.py:507-517]().

The most common implementation is `GateOperation`, which is immutable and represents a specific gate applied to specific qubits [cirq-core/cirq/ops/gate_operation.py:35-42]().

### Moments
A `Moment` is a collection of operations that occur during the same time slice [cirq-core/cirq/circuits/moment.py:51-58]().
**Constraint**: All operations within a single `Moment` must act on disjoint sets of qubits [cirq-core/cirq/circuits/moment.py:104-110]().

## Data Structure Relationships

The following class diagram illustrates the internal composition and inheritance of the core circuit entities.

```mermaid
classDiagram
    class AbstractCircuit {
        <<abstract>>
        +moments: Sequence~Moment~
        +all_qubits() Set~Qid~
    }
    class Circuit {
        +append(ops, strategy)
        +insert(index, ops)
    }
    class FrozenCircuit {
        +tags: Tuple
        +__hash__() int
    }
    class Moment {
        +operations: Tuple~Operation~
        +qubits: Set~Qid~
    }
    class Operation {
        <<interface>>
        +qubits: Tuple~Qid~
        +gate: Gate
    }
    class Gate {
        <<interface>>
        +num_qubits() int
        +on(*qubits) Operation
    }

    AbstractCircuit <|-- Circuit
    AbstractCircuit <|-- FrozenCircuit
    Circuit o-- Moment
    FrozenCircuit o-- Moment
    Moment o-- Operation
    Operation o-- Gate
```
Sources: [cirq-core/cirq/circuits/circuit.py:104-136](), [cirq-core/cirq/circuits/frozen_circuit.py:34-40](), [cirq-core/cirq/circuits/moment.py:51-74](), [cirq-core/cirq/ops/raw_types.py:181-197](), [cirq-core/cirq/ops/raw_types.py:507-517]()

## Circuit Manipulation

### Creation and Appending
Circuits can be constructed by passing an `OP_TREE` (a flexible nested structure of operations) to the constructor [cirq-core/cirq/circuits/circuit.py:927-945](). When appending operations, Cirq uses an `InsertStrategy` to determine how to pack operations into moments [cirq-core/cirq/circuits/insert_strategy.py:22-35]().

Common strategies include:
*   `EARLIEST`: Slides the operation back to the first moment where it doesn't conflict with existing operations.
*   `NEW`: Always creates a new moment at the end of the circuit.
*   `INLINE`: Attempts to fit the operation into the last moment, otherwise creates a new one.

### Transformations and Properties
*   **Slicing**: Circuits support standard Python slicing to retrieve specific moments or sub-circuits [cirq-core/cirq/circuits/circuit.py:1052-1085]().
*   **Unitary**: If all operations are unitary, the entire circuit's unitary matrix can be retrieved via `cirq.unitary(circuit)` [cirq-core/cirq/circuits/circuit.py:1612-1628]().
*   **Diagrams**: The `to_text_diagram()` method generates a human-readable ASCII representation of the circuit [cirq-core/cirq/circuits/circuit.py:1676-1692]().

## Advanced Features and Sub-Pages

For more complex circuit structures, refer to the following child pages:

*   **[Advanced Circuit Operations](#2.1)**: Covers `CircuitOperation` for subcircuit encapsulation [cirq-core/cirq/circuits/circuit_operation.py:64-71](), loops, and `ClassicallyControlledOperation` for measurement-based branching.
*   **[Gates and Operations Reference](#2.2)**: A catalog of standard gates (Pauli, Clifford, etc.) and the `Gateset` system for device compatibility.

Sources: [cirq-core/cirq/circuits/circuit.py:15-136](), [cirq-core/cirq/circuits/moment.py:51-110](), [cirq-core/cirq/ops/raw_types.py:43-100](), [cirq-core/cirq/ops/gate_operation.py:35-61]()

---

# Page: Advanced Circuit Operations

# Advanced Circuit Operations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cirq-aqt/cirq_aqt/aqt_sampler_test.py](cirq-aqt/cirq_aqt/aqt_sampler_test.py)
- [cirq-core/cirq/circuits/circuit.py](cirq-core/cirq/circuits/circuit.py)
- [cirq-core/cirq/circuits/circuit_operation.py](cirq-core/cirq/circuits/circuit_operation.py)
- [cirq-core/cirq/circuits/circuit_operation_test.py](cirq-core/cirq/circuits/circuit_operation_test.py)
- [cirq-core/cirq/circuits/circuit_test.py](cirq-core/cirq/circuits/circuit_test.py)
- [cirq-core/cirq/circuits/frozen_circuit.py](cirq-core/cirq/circuits/frozen_circuit.py)
- [cirq-core/cirq/circuits/frozen_circuit_test.py](cirq-core/cirq/circuits/frozen_circuit_test.py)
- [cirq-core/cirq/circuits/moment.py](cirq-core/cirq/circuits/moment.py)
- [cirq-core/cirq/circuits/moment_test.py](cirq-core/cirq/circuits/moment_test.py)
- [cirq-core/cirq/interop/quirk/__init__.py](cirq-core/cirq/interop/quirk/__init__.py)
- [cirq-core/cirq/interop/quirk/cells/__init__.py](cirq-core/cirq/interop/quirk/cells/__init__.py)
- [cirq-core/cirq/interop/quirk/cells/arithmetic_cells.py](cirq-core/cirq/interop/quirk/cells/arithmetic_cells.py)
- [cirq-core/cirq/interop/quirk/cells/arithmetic_cells_test.py](cirq-core/cirq/interop/quirk/cells/arithmetic_cells_test.py)
- [cirq-core/cirq/interop/quirk/cells/composite_cell_test.py](cirq-core/cirq/interop/quirk/cells/composite_cell_test.py)
- [cirq-core/cirq/interop/quirk/cells/input_cells_test.py](cirq-core/cirq/interop/quirk/cells/input_cells_test.py)
- [cirq-core/cirq/linalg/operator_spaces_test.py](cirq-core/cirq/linalg/operator_spaces_test.py)
- [cirq-core/cirq/ops/arithmetic_operation.py](cirq-core/cirq/ops/arithmetic_operation.py)
- [cirq-core/cirq/ops/arithmetic_operation_test.py](cirq-core/cirq/ops/arithmetic_operation_test.py)
- [cirq-core/cirq/ops/classically_controlled_operation.py](cirq-core/cirq/ops/classically_controlled_operation.py)
- [cirq-core/cirq/ops/classically_controlled_operation_test.py](cirq-core/cirq/ops/classically_controlled_operation_test.py)
- [cirq-core/cirq/ops/controlled_gate.py](cirq-core/cirq/ops/controlled_gate.py)
- [cirq-core/cirq/ops/controlled_gate_test.py](cirq-core/cirq/ops/controlled_gate_test.py)
- [cirq-core/cirq/ops/controlled_operation.py](cirq-core/cirq/ops/controlled_operation.py)
- [cirq-core/cirq/ops/controlled_operation_test.py](cirq-core/cirq/ops/controlled_operation_test.py)
- [cirq-core/cirq/ops/gate_operation.py](cirq-core/cirq/ops/gate_operation.py)
- [cirq-core/cirq/ops/qubit_manager.py](cirq-core/cirq/ops/qubit_manager.py)
- [cirq-core/cirq/ops/qubit_manager_test.py](cirq-core/cirq/ops/qubit_manager_test.py)
- [cirq-core/cirq/ops/raw_types.py](cirq-core/cirq/ops/raw_types.py)
- [cirq-core/cirq/ops/raw_types_test.py](cirq-core/cirq/ops/raw_types_test.py)
- [cirq-core/cirq/protocols/circuit_diagram_info_protocol.py](cirq-core/cirq/protocols/circuit_diagram_info_protocol.py)
- [cirq-core/cirq/protocols/circuit_diagram_info_protocol_test.py](cirq-core/cirq/protocols/circuit_diagram_info_protocol_test.py)
- [cirq-core/cirq/protocols/decompose_protocol.py](cirq-core/cirq/protocols/decompose_protocol.py)
- [cirq-core/cirq/protocols/decompose_protocol_test.py](cirq-core/cirq/protocols/decompose_protocol_test.py)
- [cirq-core/cirq/protocols/json_test_data/Moment.json](cirq-core/cirq/protocols/json_test_data/Moment.json)
- [cirq-core/cirq/protocols/json_test_data/Moment.repr](cirq-core/cirq/protocols/json_test_data/Moment.repr)
- [cirq-core/cirq/protocols/json_test_data/SympyCondition.json](cirq-core/cirq/protocols/json_test_data/SympyCondition.json)
- [cirq-core/cirq/protocols/json_test_data/SympyCondition.repr](cirq-core/cirq/protocols/json_test_data/SympyCondition.repr)
- [cirq-core/cirq/protocols/measurement_key_protocol.py](cirq-core/cirq/protocols/measurement_key_protocol.py)
- [cirq-core/cirq/protocols/measurement_key_protocol_test.py](cirq-core/cirq/protocols/measurement_key_protocol_test.py)
- [cirq-core/cirq/value/__init__.py](cirq-core/cirq/value/__init__.py)
- [cirq-core/cirq/value/condition.py](cirq-core/cirq/value/condition.py)
- [cirq-core/cirq/value/condition_test.py](cirq-core/cirq/value/condition_test.py)
- [cirq-web/cirq_web/src/bloch_sphere/bloch_sphere_test.ts](cirq-web/cirq_web/src/bloch_sphere/bloch_sphere_test.ts)
- [docs/experiments/shor.ipynb](docs/experiments/shor.ipynb)
- [release.md](release.md)

</details>



## Purpose and Scope

This page documents advanced circuit manipulation techniques in Cirq that allow for more complex and powerful circuit structures beyond the fundamental representations. These operations enable modularity, classical-quantum hybrid workflows, and sophisticated gate constructions. Specifically, we cover:

1.  **Circuit Encapsulation**: Using `CircuitOperation` to treat subcircuits as reusable, repeatable, and mappable operations.
2.  **Classical Control**: Using `ClassicallyControlledOperation` to execute quantum gates based on the results of previous measurements.
3.  **Controlled Gates**: Using `ControlledGate` to augment existing gates with one or more quantum control qubits.

## Circuit Operations: Encapsulating Subcircuits

`CircuitOperation` is a class that encapsulates a `FrozenCircuit` (an immutable version of a `Circuit`) as a single operation. This is a primary mechanism for building hierarchical circuits and performing condensed serialization of repeated structures.

### Entity Relationship: Circuit to Operation
The following diagram illustrates how a standard `Circuit` is transformed into a `CircuitOperation` to be embedded within a parent circuit.

```mermaid
graph TD
    subgraph "cirq.circuits.circuit.Circuit" [Source Circuit]
        C["Circuit Instance"]
    end

    subgraph "cirq.circuits.frozen_circuit.FrozenCircuit" [Immutable Circuit]
        FC["FrozenCircuit"]
    end

    subgraph "cirq.circuits.circuit_operation.CircuitOperation" [Encapsulated Operation]
        CO["CircuitOperation"]
    end

    C -- "freeze()" --> FC
    FC -- "Constructor" --> CO
    CO -- "append to" --> PC["Parent Circuit"]
```
Sources: [cirq-core/cirq/circuits/circuit.py:193-198](), [cirq-core/cirq/circuits/circuit_operation.py:72-84]()

### Key Features of CircuitOperation
A `CircuitOperation` does not just wrap a circuit; it provides a layer of abstraction for remapping and repetition:

| Feature | Description | Implementation |
| :--- | :--- | :--- |
| **Repetitions** | Repeats the subcircuit $N$ times. Supports `sympy` expressions for parameterized loops. | [cirq-core/cirq/circuits/circuit_operation.py:89-92]() |
| **Qubit Mapping** | Maps internal qubits of the subcircuit to different qubits in the parent context. | [cirq-core/cirq/circuits/circuit_operation.py:709-769]() |
| **Key Mapping** | Renames measurement keys to avoid collisions in the parent circuit. | [cirq-core/cirq/circuits/circuit_operation.py:769-805]() |
| **Repetition IDs** | Assigns unique identifiers to each loop iteration, often used to scope measurement keys. | [cirq-core/cirq/circuits/circuit_operation.py:98-102]() |
| **Repeat Until** | A `cirq.Condition` that repeats the subcircuit until a measurement result is met. | [cirq-core/cirq/circuits/circuit_operation.py:115-120]() |

Sources: [cirq-core/cirq/circuits/circuit_operation.py:72-133]()

## Classically Controlled Operations

`ClassicallyControlledOperation` allows quantum operations to be executed conditionally based on classical measurement outcomes. This is essential for algorithms like Quantum Teleportation or Iterative Phase Estimation.

### Data Flow for Classical Control
The diagram below shows how measurement results from a `MeasurementKey` flow into a `Condition` to control a `sub_operation`.

```mermaid
graph LR
    subgraph "cirq.ops.raw_types.Operation" [Measurement Source]
        M["cirq.measure(q0, key='m')"]
    end

    subgraph "cirq.value.condition.Condition" [Classical Logic]
        KC["KeyCondition('m')"]
    end

    subgraph "cirq.ops.classically_controlled_operation.ClassicallyControlledOperation" [Conditional Op]
        CCO["ClassicallyControlledOperation"]
    end

    M -- "defines" --> KC
    KC -- "controls" --> CCO
    CCO -- "wraps" --> SO["Sub Operation (e.g., cirq.X)"]
```
Sources: [cirq-core/cirq/ops/classically_controlled_operation.py:30-40](), [cirq-core/cirq/ops/classically_controlled_operation.py:101-111]()

### Implementation Details
*   **Creation**: Typically created via `operation.with_classical_controls(*conditions)`. [cirq-core/cirq/ops/classically_controlled_operation.py:38-39]()
*   **Conditions**: Can be strings (parsed as `MeasurementKey`), `KeyCondition` objects, or `SympyCondition` for symbolic logic. [cirq-core/cirq/ops/classically_controlled_operation.py:102-109]()
*   **Restrictions**: You cannot classically control an operation that itself contains a measurement. [cirq-core/cirq/ops/classically_controlled_operation.py:93-96]()
*   **Decomposition**: When a `ClassicallyControlledOperation` is decomposed, the control condition is propagated to all resulting sub-operations. [cirq-core/cirq/ops/classically_controlled_operation.py:129-136]()

Sources: [cirq-core/cirq/ops/classically_controlled_operation.py:72-136]()

## Controlled Gates

While `ClassicallyControlledOperation` uses classical bits, `ControlledGate` implements quantum control, where a gate is applied to target qubits depending on the state of control qubits.

### The ControlledGate Class
The `ControlledGate` class augments a `sub_gate` with one or more control qubits.

```mermaid
classDiagram
    class ControlledGate {
        +sub_gate: Gate
        +num_controls: int
        +control_values: AbstractControlValues
        +control_qid_shape: Tuple[int]
        +num_controls() int
        +_decompose_with_context_()
    }
    Gate <|-- ControlledGate
    ControlledGate o-- Gate : wraps
```
Sources: [cirq-core/cirq/ops/controlled_gate.py:43-55]()

### Advanced Quantum Control
*   **Multi-Level Controls**: Supports qudits via `control_qid_shape`. [cirq-core/cirq/ops/controlled_gate.py:69-72]()
*   **Flexible Control Values**: Controls can be triggered by states other than $|1\rangle$. `control_values` can specify a set of integers for each control qubit. [cirq-core/cirq/ops/controlled_gate.py:62-68]()
*   **Flattening**: If a `ControlledGate` is applied to another `ControlledGate`, Cirq automatically flattens them into a single multi-controlled gate. [cirq-core/cirq/ops/controlled_gate.py:117-122]()
*   **Unitary Decomposition**: If the `sub_gate` has a unitary, `ControlledGate` can attempt to decompose the operation using analytical strategies. [cirq-core/cirq/ops/controlled_gate.py:170-180]()

Sources: [cirq-core/cirq/ops/controlled_gate.py:49-123](), [cirq-core/cirq/ops/controlled_gate.py:142-170]()

## Summary of Advanced Operation Classes

| Class | Purpose | Key Method |
| :--- | :--- | :--- |
| `CircuitOperation` | Encapsulates a subcircuit for reuse/loops. | `FrozenCircuit.to_op()` |
| `ClassicallyControlledOperation` | Conditional execution based on measurement. | `op.with_classical_controls()` |
| `ControlledGate` | Quantum control (e.g., CZ, CNOT). | `gate.controlled()` |
| `ControlledOperation` | Quantum control applied to an `Operation` instance. | `op.controlled_by()` |

Sources: [cirq-core/cirq/circuits/circuit_operation.py:64](), [cirq-core/cirq/ops/classically_controlled_operation.py:30](), [cirq-core/cirq/ops/controlled_gate.py:43](), [cirq-core/cirq/ops/controlled_operation.py:35]()

---

# Page: Gates and Operations Reference

# Gates and Operations Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [benchmarks/dynamical_decoupling_perf.py](benchmarks/dynamical_decoupling_perf.py)
- [benchmarks/phased_x_z_gate_perf.py](benchmarks/phased_x_z_gate_perf.py)
- [cirq-core/cirq/experiments/fidelity_estimation.py](cirq-core/cirq/experiments/fidelity_estimation.py)
- [cirq-core/cirq/experiments/fidelity_estimation_test.py](cirq-core/cirq/experiments/fidelity_estimation_test.py)
- [cirq-core/cirq/neutral_atoms/__init__.py](cirq-core/cirq/neutral_atoms/__init__.py)
- [cirq-core/cirq/neutral_atoms/convert_to_neutral_atom_gates.py](cirq-core/cirq/neutral_atoms/convert_to_neutral_atom_gates.py)
- [cirq-core/cirq/neutral_atoms/convert_to_neutral_atom_gates_test.py](cirq-core/cirq/neutral_atoms/convert_to_neutral_atom_gates_test.py)
- [cirq-core/cirq/neutral_atoms/neutral_atom_devices.py](cirq-core/cirq/neutral_atoms/neutral_atom_devices.py)
- [cirq-core/cirq/ops/common_channels.py](cirq-core/cirq/ops/common_channels.py)
- [cirq-core/cirq/ops/common_channels_test.py](cirq-core/cirq/ops/common_channels_test.py)
- [cirq-core/cirq/ops/common_gate_families.py](cirq-core/cirq/ops/common_gate_families.py)
- [cirq-core/cirq/ops/common_gate_families_test.py](cirq-core/cirq/ops/common_gate_families_test.py)
- [cirq-core/cirq/ops/common_gates.py](cirq-core/cirq/ops/common_gates.py)
- [cirq-core/cirq/ops/common_gates_test.py](cirq-core/cirq/ops/common_gates_test.py)
- [cirq-core/cirq/ops/diagonal_gate.py](cirq-core/cirq/ops/diagonal_gate.py)
- [cirq-core/cirq/ops/diagonal_gate_test.py](cirq-core/cirq/ops/diagonal_gate_test.py)
- [cirq-core/cirq/ops/eigen_gate.py](cirq-core/cirq/ops/eigen_gate.py)
- [cirq-core/cirq/ops/eigen_gate_test.py](cirq-core/cirq/ops/eigen_gate_test.py)
- [cirq-core/cirq/ops/fourier_transform.py](cirq-core/cirq/ops/fourier_transform.py)
- [cirq-core/cirq/ops/fourier_transform_test.py](cirq-core/cirq/ops/fourier_transform_test.py)
- [cirq-core/cirq/ops/gate_features.py](cirq-core/cirq/ops/gate_features.py)
- [cirq-core/cirq/ops/gate_features_test.py](cirq-core/cirq/ops/gate_features_test.py)
- [cirq-core/cirq/ops/gateset.py](cirq-core/cirq/ops/gateset.py)
- [cirq-core/cirq/ops/gateset_test.py](cirq-core/cirq/ops/gateset_test.py)
- [cirq-core/cirq/ops/global_phase_op.py](cirq-core/cirq/ops/global_phase_op.py)
- [cirq-core/cirq/ops/global_phase_op_test.py](cirq-core/cirq/ops/global_phase_op_test.py)
- [cirq-core/cirq/ops/identity.py](cirq-core/cirq/ops/identity.py)
- [cirq-core/cirq/ops/identity_test.py](cirq-core/cirq/ops/identity_test.py)
- [cirq-core/cirq/ops/matrix_gates.py](cirq-core/cirq/ops/matrix_gates.py)
- [cirq-core/cirq/ops/matrix_gates_test.py](cirq-core/cirq/ops/matrix_gates_test.py)
- [cirq-core/cirq/ops/parity_gates.py](cirq-core/cirq/ops/parity_gates.py)
- [cirq-core/cirq/ops/parity_gates_test.py](cirq-core/cirq/ops/parity_gates_test.py)
- [cirq-core/cirq/ops/pauli_interaction_gate.py](cirq-core/cirq/ops/pauli_interaction_gate.py)
- [cirq-core/cirq/ops/pauli_string_raw_types.py](cirq-core/cirq/ops/pauli_string_raw_types.py)
- [cirq-core/cirq/ops/pauli_string_raw_types_test.py](cirq-core/cirq/ops/pauli_string_raw_types_test.py)
- [cirq-core/cirq/ops/permutation_gate.py](cirq-core/cirq/ops/permutation_gate.py)
- [cirq-core/cirq/ops/permutation_gate_test.py](cirq-core/cirq/ops/permutation_gate_test.py)
- [cirq-core/cirq/ops/phased_iswap_gate.py](cirq-core/cirq/ops/phased_iswap_gate.py)
- [cirq-core/cirq/ops/phased_iswap_gate_test.py](cirq-core/cirq/ops/phased_iswap_gate_test.py)
- [cirq-core/cirq/ops/phased_x_gate.py](cirq-core/cirq/ops/phased_x_gate.py)
- [cirq-core/cirq/ops/phased_x_gate_test.py](cirq-core/cirq/ops/phased_x_gate_test.py)
- [cirq-core/cirq/ops/phased_x_z_gate.py](cirq-core/cirq/ops/phased_x_z_gate.py)
- [cirq-core/cirq/ops/phased_x_z_gate_test.py](cirq-core/cirq/ops/phased_x_z_gate_test.py)
- [cirq-core/cirq/ops/random_gate_channel.py](cirq-core/cirq/ops/random_gate_channel.py)
- [cirq-core/cirq/ops/random_gate_channel_test.py](cirq-core/cirq/ops/random_gate_channel_test.py)
- [cirq-core/cirq/ops/swap_gates.py](cirq-core/cirq/ops/swap_gates.py)
- [cirq-core/cirq/ops/three_qubit_gates.py](cirq-core/cirq/ops/three_qubit_gates.py)
- [cirq-core/cirq/ops/three_qubit_gates_test.py](cirq-core/cirq/ops/three_qubit_gates_test.py)
- [cirq-core/cirq/ops/two_qubit_diagonal_gate.py](cirq-core/cirq/ops/two_qubit_diagonal_gate.py)
- [cirq-core/cirq/ops/two_qubit_diagonal_gate_test.py](cirq-core/cirq/ops/two_qubit_diagonal_gate_test.py)
- [cirq-core/cirq/ops/wait_gate.py](cirq-core/cirq/ops/wait_gate.py)
- [cirq-core/cirq/ops/wait_gate_test.py](cirq-core/cirq/ops/wait_gate_test.py)
- [cirq-core/cirq/protocols/json_test_data/CCY.json](cirq-core/cirq/protocols/json_test_data/CCY.json)
- [cirq-core/cirq/protocols/json_test_data/CCY.repr](cirq-core/cirq/protocols/json_test_data/CCY.repr)
- [cirq-core/cirq/protocols/json_test_data/GateFamily.json](cirq-core/cirq/protocols/json_test_data/GateFamily.json)
- [cirq-core/cirq/protocols/json_test_data/Gateset.json](cirq-core/cirq/protocols/json_test_data/Gateset.json)
- [cirq-core/cirq/protocols/json_test_data/Gateset.repr](cirq-core/cirq/protocols/json_test_data/Gateset.repr)
- [cirq-core/cirq/protocols/json_test_data/PhasedISwapPowGate.json](cirq-core/cirq/protocols/json_test_data/PhasedISwapPowGate.json)
- [cirq-core/cirq/protocols/json_test_data/PhasedISwapPowGate.json_inward](cirq-core/cirq/protocols/json_test_data/PhasedISwapPowGate.json_inward)
- [cirq-core/cirq/protocols/json_test_data/PhasedISwapPowGate.repr](cirq-core/cirq/protocols/json_test_data/PhasedISwapPowGate.repr)
- [cirq-core/cirq/protocols/json_test_data/PhasedISwapPowGate.repr_inward](cirq-core/cirq/protocols/json_test_data/PhasedISwapPowGate.repr_inward)
- [cirq-core/cirq/protocols/trace_distance_bound.py](cirq-core/cirq/protocols/trace_distance_bound.py)
- [cirq-core/cirq/testing/lin_alg_utils.py](cirq-core/cirq/testing/lin_alg_utils.py)
- [cirq-core/cirq/transformers/analytical_decompositions/single_qubit_decompositions.py](cirq-core/cirq/transformers/analytical_decompositions/single_qubit_decompositions.py)
- [cirq-core/cirq/transformers/dynamical_decoupling.py](cirq-core/cirq/transformers/dynamical_decoupling.py)
- [cirq-core/cirq/transformers/dynamical_decoupling_test.py](cirq-core/cirq/transformers/dynamical_decoupling_test.py)
- [cirq-core/cirq/transformers/heuristic_decompositions/gate_tabulation_math_utils.py](cirq-core/cirq/transformers/heuristic_decompositions/gate_tabulation_math_utils.py)
- [cirq-core/cirq/transformers/heuristic_decompositions/two_qubit_gate_tabulation.py](cirq-core/cirq/transformers/heuristic_decompositions/two_qubit_gate_tabulation.py)
- [cirq-core/cirq/transformers/routing/initial_mapper.py](cirq-core/cirq/transformers/routing/initial_mapper.py)
- [cirq-core/cirq/value/duration.py](cirq-core/cirq/value/duration.py)
- [cirq-core/cirq/value/duration_test.py](cirq-core/cirq/value/duration_test.py)
- [cirq-core/cirq/value/type_alias.py](cirq-core/cirq/value/type_alias.py)
- [dev_tools/requirements/mypy.env.txt](dev_tools/requirements/mypy.env.txt)
- [docs/build/custom_gates.ipynb](docs/build/custom_gates.ipynb)

</details>



This page catalogs the built-in gate library in Cirq. It details the fundamental mathematical abstractions for gates, specific implementations for single- and multi-qubit operations, noise channels, and the system for defining hardware-supported gate sets.

## Core Gate Abstractions

### EigenGate
Most common gates in Cirq (like Pauli gates and their powers) inherit from `cirq.EigenGate` [cirq-core/cirq/ops/eigen_gate.py:53-83](). An `EigenGate` is defined by its eigendecomposition, allowing it to be raised to arbitrary powers (e.g., `cirq.X**0.5`).

The unitary of an `EigenGate` is calculated by applying an exponent $e$ and a global shift $s$ to its eigenvalues $\lambda = e^{i \pi \theta}$ [cirq-core/cirq/ops/eigen_gate.py:64-81]():
$$\exp(i \pi ( \theta + s ) e)$$

### PhasedXZGate
The `cirq.PhasedXZGate` is a universal single-qubit gate [cirq-core/cirq/ops/phased_x_z_gate.py:35-53](). It is equivalent to the sequence $Z^a X^x Z^{-a} Z^z$ [cirq-core/cirq/ops/phased_x_z_gate.py:36](). This gate is highly efficient for hardware backends that implement "virtual Z" gates by updating the phase of subsequent X pulses.

**Gate Relationship Diagram**

| Component | Code Entity | Description |
| :--- | :--- | :--- |
| **Base Class** | `EigenGate` | Logic for power-based gates [cirq-core/cirq/ops/eigen_gate.py:53](). |
| **Universal 1Q** | `PhasedXZGate` | $Z, X, Z$ sequence [cirq-core/cirq/ops/phased_x_z_gate.py:35](). |
| **Matrix Gate** | `MatrixGate` | Defined by raw NumPy array [cirq-core/cirq/ops/matrix_gates.py:42](). |

**Sources:** [cirq-core/cirq/ops/eigen_gate.py:53-122](), [cirq-core/cirq/ops/phased_x_z_gate.py:35-75](), [cirq-core/cirq/ops/matrix_gates.py:42-114]().

---

## Built-in Gate Library

Cirq provides a comprehensive set of standard gates implemented as `EigenGate` subclasses.

### Single-Qubit Gates
*   **Pauli Gates**: `X`, `Y`, `Z` (implemented as `XPowGate`, `YPowGate`, `ZPowGate`) [cirq-core/cirq/ops/common_gates.py:63-230]().
*   **Clifford Gates**: `H` (Hadamard), `S` (Phase gate) [cirq-core/cirq/ops/common_gates.py:19]().
*   **T-Gate**: Non-Clifford phase gate [cirq-core/cirq/ops/common_gates.py:20]().

### Multi-Qubit Gates
*   **Two-Qubit**: `CNOT` (CX), `CZ` (Controlled-Z), `SWAP`, `ISWAP` [cirq-core/cirq/ops/common_gates.py:21-23]().
*   **Three-Qubit**: `CCZ` (Doubly-controlled Z) and `CCX` (Toffoli) [cirq-core/cirq/ops/three_qubit_gates.py:44-61]().

**Gate Hierarchy Mapping**

```mermaid
graph TD
    subgraph "Natural Language"
    NL_Pauli["Pauli X/Y/Z"]
    NL_Toffoli["Toffoli Gate"]
    NL_Matrix["Custom Unitary"]
    end

    subgraph "Code Entity Space"
    CE_X["XPowGate"]
    CE_Y["YPowGate"]
    CE_Z["ZPowGate"]
    CE_CCX["CCXPowGate"]
    CE_MG["MatrixGate"]
    end

    NL_Pauli --> CE_X
    NL_Pauli --> CE_Y
    NL_Pauli --> CE_Z
    NL_Toffoli --> CE_CCX
    NL_Matrix --> CE_MG

    style CE_X stroke-dasharray: 5 5
```

**Sources:** [cirq-core/cirq/ops/common_gates.py:15-26](), [cirq-core/cirq/ops/three_qubit_gates.py:44-61]().

---

## Noise Channels

Cirq represents non-unitary quantum processes using Channels. These are operations that support the `_mixture_` or `_kraus_` protocols.

*   **AsymmetricDepolarizingChannel**: Applies Pauli $X, Y, Z$ with different probabilities [cirq-core/cirq/ops/common_channels.py:34-53]().
*   **DepolarizingChannel**: Symmetrically applies $X, Y, Z$ [cirq-core/cirq/ops/common_channels.py:210]().
*   **GeneralizedAmplitudeDampingChannel**: Models T1 decay and thermal excitation [cirq-core/cirq/ops/common_channels.py:530]().
*   **BitFlipChannel / PhaseFlipChannel**: Specific Pauli error models [cirq-core/cirq/ops/common_channels.py:340]().

**Sources:** [cirq-core/cirq/ops/common_channels.py:34-112](), [cirq-core/cirq/ops/common_channels.py:530-560]().

---

## Gatesets and GateFamilies

Hardware devices typically support only a subset of possible gates. Cirq uses the `Gateset` and `GateFamily` classes to define and validate these constraints.

### GateFamily
A `GateFamily` acts as a predicate for gates or operations [cirq-core/cirq/ops/gateset.py:36-100](). It can be defined by:
1.  **Type**: Accepts any instance of a specific class (e.g., any `XPowGate`) [cirq-core/cirq/ops/gateset.py:60]().
2.  **Instance**: Accepts gates equal to a specific instance (e.g., only `cirq.X`) [cirq-core/cirq/ops/gateset.py:53]().

### Gateset
A `Gateset` is a collection of `GateFamily` objects [cirq-core/cirq/ops/gateset.py:350](). It provides high-level methods to validate if a circuit or operation is compatible with a specific hardware target.

**Hardware Validation Flow**

```mermaid
graph LR
    Circuit["cirq.Circuit"] --> GS["cirq.Gateset"]
    GS --> GF1["GateFamily(XPowGate)"]
    GS --> GF2["GateFamily(CZ)"]
    GF1 -- "contains?" --> Op1["X**0.5"]
    GF2 -- "contains?" --> Op2["CZ"]
    Op1 -- "Yes" --> Valid["Validated Operation"]
    Op2 -- "Yes" --> Valid
```

**Sources:** [cirq-core/cirq/ops/gateset.py:36-131](), [cirq-core/cirq/ops/gateset.py:350-400]().

---

## Specialized Operations

### Dynamical Decoupling
The `cirq.add_dynamical_decoupling` transformer inserts sequences of gates (like $XYXY$) into idle qubit intervals to suppress decoherence [cirq-core/cirq/transformers/dynamical_decoupling.py:441]().

**Implementation Details:**
*   It identifies "idle" moments where a qubit is not being acted upon [cirq-core/cirq/transformers/dynamical_decoupling.py:127-135]().
*   It validates that the sequence product is identity (up to global phase) [cirq-core/cirq/transformers/dynamical_decoupling.py:64-92]().
*   It can merge single-qubit Clifford gates with decoupling pulses using `PhasedXZGate` to maintain circuit depth [cirq-core/cirq/transformers/dynamical_decoupling.py:138-148]().

**Sources:** [cirq-core/cirq/transformers/dynamical_decoupling.py:40-54](), [cirq-core/cirq/transformers/dynamical_decoupling.py:64-112](), [cirq-core/cirq/transformers/dynamical_decoupling.py:441-480]().

---

# Page: Simulation Framework

# Simulation Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cirq-core/cirq/contrib/noise_models/noise_models.py](cirq-core/cirq/contrib/noise_models/noise_models.py)
- [cirq-core/cirq/contrib/noise_models/noise_models_test.py](cirq-core/cirq/contrib/noise_models/noise_models_test.py)
- [cirq-core/cirq/contrib/quimb/mps_simulator.py](cirq-core/cirq/contrib/quimb/mps_simulator.py)
- [cirq-core/cirq/contrib/quimb/mps_simulator_test.py](cirq-core/cirq/contrib/quimb/mps_simulator_test.py)
- [cirq-core/cirq/devices/insertion_noise_model.py](cirq-core/cirq/devices/insertion_noise_model.py)
- [cirq-core/cirq/devices/insertion_noise_model_test.py](cirq-core/cirq/devices/insertion_noise_model_test.py)
- [cirq-core/cirq/devices/noise_model.py](cirq-core/cirq/devices/noise_model.py)
- [cirq-core/cirq/devices/noise_model_test.py](cirq-core/cirq/devices/noise_model_test.py)
- [cirq-core/cirq/devices/thermal_noise_model.py](cirq-core/cirq/devices/thermal_noise_model.py)
- [cirq-core/cirq/devices/thermal_noise_model_test.py](cirq-core/cirq/devices/thermal_noise_model_test.py)
- [cirq-core/cirq/protocols/approximate_equality_protocol.py](cirq-core/cirq/protocols/approximate_equality_protocol.py)
- [cirq-core/cirq/protocols/approximate_equality_protocol_test.py](cirq-core/cirq/protocols/approximate_equality_protocol_test.py)
- [cirq-core/cirq/protocols/equal_up_to_global_phase_protocol.py](cirq-core/cirq/protocols/equal_up_to_global_phase_protocol.py)
- [cirq-core/cirq/protocols/json_test_data/InsertionNoiseModel.json](cirq-core/cirq/protocols/json_test_data/InsertionNoiseModel.json)
- [cirq-core/cirq/protocols/json_test_data/InsertionNoiseModel.repr](cirq-core/cirq/protocols/json_test_data/InsertionNoiseModel.repr)
- [cirq-core/cirq/protocols/pow_protocol.py](cirq-core/cirq/protocols/pow_protocol.py)
- [cirq-core/cirq/protocols/resolve_parameters.py](cirq-core/cirq/protocols/resolve_parameters.py)
- [cirq-core/cirq/protocols/resolve_parameters_test.py](cirq-core/cirq/protocols/resolve_parameters_test.py)
- [cirq-core/cirq/sim/clifford/clifford_simulator.py](cirq-core/cirq/sim/clifford/clifford_simulator.py)
- [cirq-core/cirq/sim/clifford/clifford_simulator_test.py](cirq-core/cirq/sim/clifford/clifford_simulator_test.py)
- [cirq-core/cirq/sim/clifford/stabilizer_sampler.py](cirq-core/cirq/sim/clifford/stabilizer_sampler.py)
- [cirq-core/cirq/sim/density_matrix_simulation_state.py](cirq-core/cirq/sim/density_matrix_simulation_state.py)
- [cirq-core/cirq/sim/density_matrix_simulation_state_test.py](cirq-core/cirq/sim/density_matrix_simulation_state_test.py)
- [cirq-core/cirq/sim/density_matrix_simulator.py](cirq-core/cirq/sim/density_matrix_simulator.py)
- [cirq-core/cirq/sim/density_matrix_simulator_test.py](cirq-core/cirq/sim/density_matrix_simulator_test.py)
- [cirq-core/cirq/sim/mux.py](cirq-core/cirq/sim/mux.py)
- [cirq-core/cirq/sim/simulation_state.py](cirq-core/cirq/sim/simulation_state.py)
- [cirq-core/cirq/sim/simulation_state_test.py](cirq-core/cirq/sim/simulation_state_test.py)
- [cirq-core/cirq/sim/simulator.py](cirq-core/cirq/sim/simulator.py)
- [cirq-core/cirq/sim/simulator_base.py](cirq-core/cirq/sim/simulator_base.py)
- [cirq-core/cirq/sim/simulator_base_test.py](cirq-core/cirq/sim/simulator_base_test.py)
- [cirq-core/cirq/sim/simulator_test.py](cirq-core/cirq/sim/simulator_test.py)
- [cirq-core/cirq/sim/sparse_simulator.py](cirq-core/cirq/sim/sparse_simulator.py)
- [cirq-core/cirq/sim/sparse_simulator_test.py](cirq-core/cirq/sim/sparse_simulator_test.py)
- [cirq-core/cirq/sim/state_vector_simulation_state.py](cirq-core/cirq/sim/state_vector_simulation_state.py)
- [cirq-core/cirq/sim/state_vector_simulation_state_test.py](cirq-core/cirq/sim/state_vector_simulation_state_test.py)
- [cirq-core/cirq/sim/state_vector_simulator.py](cirq-core/cirq/sim/state_vector_simulator.py)
- [cirq-core/cirq/sim/state_vector_simulator_test.py](cirq-core/cirq/sim/state_vector_simulator_test.py)
- [cirq-core/cirq/testing/consistent_act_on.py](cirq-core/cirq/testing/consistent_act_on.py)
- [cirq-core/cirq/work/observable_grouping.py](cirq-core/cirq/work/observable_grouping.py)
- [cirq-core/cirq/work/observable_measurement.py](cirq-core/cirq/work/observable_measurement.py)
- [cirq-core/cirq/work/observable_measurement_data.py](cirq-core/cirq/work/observable_measurement_data.py)
- [cirq-core/cirq/work/observable_measurement_data_test.py](cirq-core/cirq/work/observable_measurement_data_test.py)
- [cirq-core/cirq/work/observable_measurement_test.py](cirq-core/cirq/work/observable_measurement_test.py)
- [cirq-core/cirq/work/observable_settings.py](cirq-core/cirq/work/observable_settings.py)
- [cirq-core/cirq/work/observable_settings_test.py](cirq-core/cirq/work/observable_settings_test.py)
- [cirq-core/cirq/work/sampler.py](cirq-core/cirq/work/sampler.py)
- [cirq-core/cirq/work/sampler_test.py](cirq-core/cirq/work/sampler_test.py)
- [cirq-google/cirq_google/api/v1/programs.py](cirq-google/cirq_google/api/v1/programs.py)
- [cirq-google/cirq_google/engine/validating_sampler.py](cirq-google/cirq_google/engine/validating_sampler.py)
- [cirq-google/cirq_google/engine/validating_sampler_test.py](cirq-google/cirq_google/engine/validating_sampler_test.py)

</details>



The Cirq Simulation Framework provides the infrastructure to simulate quantum circuits using different simulation techniques. It enables users to run quantum programs without physical quantum hardware, observe quantum state evolution, and obtain measurement results. This framework is central to Cirq's capabilities for testing and developing quantum algorithms.

## Overview of the Simulation Architecture

The simulation framework in Cirq is built around a set of key abstractions that enable different simulation strategies while maintaining a consistent interface.

```mermaid
classDiagram
    class "SimulatesSamples" {
        <<interface>>
        +run(program, param_resolver, repetitions)
        +run_sweep(program, params, repetitions)
        +_run()* 
    }
    
    class "SimulatesAmplitudes" {
        <<interface>>
        +compute_amplitudes(program, bitstrings, param_resolver, qubit_order)
        +compute_amplitudes_sweep(program, bitstrings, params, qubit_order)
    }
    
    class "SimulatesExpectationValues" {
        <<interface>>
        +simulate_expectation_values(program, observables, param_resolver, qubit_order, initial_state)
        +simulate_expectation_values_sweep(program, observables, params, qubit_order, initial_state)
    }
    
    class "SimulatesFinalState" {
        <<interface>>
        +simulate(program, param_resolver, qubit_order, initial_state)
        +simulate_sweep(program, params, qubit_order, initial_state)
    }
    
    class "SimulatesIntermediateState" {
        <<interface>>
        +simulate_moment_steps(circuit, param_resolver, qubit_order, initial_state)
    }
    
    SimulatesIntermediateState --|> SimulatesFinalState
    
    class "SimulatorBase" {
        <<abstract>>
        +noise: NoiseModel
        +_create_partial_simulation_state()*
        +_create_step_result()*
        +_core_iterator()
        +_run()
    }
    
    SimulatorBase --|> SimulatesIntermediateState
    SimulatorBase --|> SimulatesSamples

    class "Simulator" {
        +__init__(dtype, noise, seed, split_untangled_states)
        +_create_partial_simulation_state()
        +_create_step_result()
    }
    
    class "DensityMatrixSimulator" {
        +__init__(dtype, noise, seed, split_untangled_states)
        +_create_partial_simulation_state()
        +_create_step_result()
    }
    
    class "CliffordSimulator" {
        +__init__(seed, split_untangled_states)
        +_create_partial_simulation_state()
        +_create_step_result()
    }
    
    Simulator --|> SimulatorBase
    Simulator --|> SimulatesExpectationValues
    
    DensityMatrixSimulator --|> SimulatorBase
    DensityMatrixSimulator --|> SimulatesExpectationValues
    
    CliffordSimulator --|> SimulatorBase
```

Sources: [cirq-core/cirq/sim/simulator.py:17-51](), [cirq-core/cirq/sim/simulator_base.py:46-80](), [cirq-core/cirq/sim/sparse_simulator.py:31-135](), [cirq-core/cirq/sim/density_matrix_simulator.py:32-152](), [cirq-core/cirq/sim/clifford/clifford_simulator.py:1-100]()

## Simulator Interface Hierarchy

The simulation framework defines several interfaces that represent different simulation capabilities. `SimulatesSamples` mimics hardware behavior, while `SimulatesIntermediateState` provides deep access to the evolving quantum state.

```mermaid
flowchart TD
    subgraph "Base Simulation Capabilities"
        A["SimulatesSamples"] --> |"Mimics hardware\nsampling"| S["cirq.Result"]
        B["SimulatesAmplitudes"] --> |"Computes\nprobability amplitudes"| P["complex[]"]
        C["SimulatesExpectationValues"] --> |"Calculates\nobservable expectations"| E["float"]
        D["SimulatesFinalState"] --> |"Provides final\nquantum state"| F["SimulationTrialResult"]
        E1["SimulatesIntermediateState"] --> |"Provides step-by-step\nstate access"| I["StepResult"]
    end

    subgraph "Concrete Simulator Implementations"
        Sim["Simulator\n(State Vector)"]
        DMS["DensityMatrixSimulator"]
        CS["CliffordSimulator"]
        MPS["MPSSimulator\n(contrib/quimb)"]
    end

    SB["SimulatorBase"] --> Sim
    SB --> DMS
    SB --> CS
    SB --> MPS
    
    E1 --> D
    
    SB --> A
    SB --> E1
    
    Sim --> B
    Sim --> C
    
    DMS --> C
```

Sources: [cirq-core/cirq/sim/simulator.py:51-118](), [cirq-core/cirq/sim/simulator.py:119-211](), [cirq-core/cirq/sim/simulator.py:315-442](), [cirq-core/cirq/sim/simulator.py:444-539](), [cirq-core/cirq/sim/simulator.py:541-570]()

## Core Components of the Simulation Framework

### Simulation State

The simulation state represents the quantum state during simulation. `SimulationStateBase` [cirq-core/cirq/sim/simulation_state_base.py:28-100]() provides the interface for applying operations. `SimulationProductState` [cirq-core/cirq/sim/simulation_product_state.py:1-50]() allows for optimizing simulations by splitting unentangled qubits into independent sub-states.

```mermaid
classDiagram
    class "SimulationStateBase" {
        <<abstract>>
        +qubits: Tuple[Qid]
        +classical_data: ClassicalDataStore
        +apply_operation()
    }
    
    class "StateVectorSimulationState" {
        +target_tensor: ndarray
        +sample()
    }
    
    class "DensityMatrixSimulationState" {
        +target_tensor: ndarray
        +sample()
    }
    
    SimulationStateBase <|-- StateVectorSimulationState
    SimulationStateBase <|-- DensityMatrixSimulationState
    
    class "SimulationProductState" {
        +states: Dict[Optional[Qid], StateType]
        +merge()
    }
    
    SimulationProductState --> SimulationStateBase: manages
```

Sources: [cirq-core/cirq/sim/simulator_base.py:109-114](), [cirq-core/cirq/sim/state_vector_simulation_state.py:34-45](), [cirq-core/cirq/sim/density_matrix_simulation_state.py:147-160]()

### Simulation Results

The results of a simulation are encapsulated in different result classes. `SimulationTrialResult` [cirq-core/cirq/sim/simulator.py:444-539]() is the base container for measurements and final states.

- **StateVectorTrialResult**: Provides access to the final complex state vector via `final_state_vector` [cirq-core/cirq/sim/state_vector_simulator.py:107-145]().
- **DensityMatrixTrialResult**: Provides the density matrix representing mixed states [cirq-core/cirq/sim/density_matrix_simulator.py:32-118]().
- **CliffordTrialResult**: Returns a `CliffordTableau` representing the stabilizer state.

Sources: [cirq-core/cirq/sim/simulator.py:62-105](), [cirq-core/cirq/sim/state_vector_simulator.py:107-185](), [cirq-core/cirq/sim/density_matrix_simulator.py:27-147]()

## State Vector Simulation

The state vector simulator (`cirq.Simulator` or `SparseSimulator`) represents quantum states as complex vectors. It uses `numpy`'s `einsum` for efficient matrix operations [cirq-core/cirq/sim/sparse_simulator.py:15-34]().

For details on the underlying linear algebra and state vector utilities, see [Quantum Information and Linear Algebra](#3.3).

Sources: [cirq-core/cirq/sim/sparse_simulator.py:31-135](), [cirq-core/cirq/sim/state_vector_simulator.py:38-98]()

## Density Matrix Simulation

`DensityMatrixSimulator` is designed for noisy quantum circuits. It can handle quantum channels represented as Kraus operators, mixtures of unitaries, or unitary gates [cirq-core/cirq/sim/density_matrix_simulator.py:40-56](). It is the primary tool for modeling decoherence and environmental noise.

Sources: [cirq-core/cirq/sim/density_matrix_simulator.py:120-152](), [cirq-core/cirq/sim/density_matrix_simulator_test.py:58-111]()

## Clifford and Stabilizer Simulation

The `CliffordSimulator` provides efficient simulation of Clifford circuits using the stabilizer formalism. It is capable of simulating thousands of qubits as long as the gates are restricted to the Clifford group.

For details, see [Clifford Gates and Stabilizer Simulation](#3.2).

Sources: [cirq-core/cirq/sim/clifford/clifford_simulator.py:1-66]()

## Matrix Product State (MPS) Simulation

The `MPSSimulator` (located in `cirq.contrib.quimb`) represents quantum states as tensor networks. This is particularly useful for circuits with limited entanglement where the bond dimension remains small [cirq-core/cirq/contrib/quimb/mps_simulator.py:14-68]().

Sources: [cirq-core/cirq/contrib/quimb/mps_simulator.py:57-87](), [cirq-core/cirq/contrib/quimb/mps_simulator_test.py:18-44]()

## Performance Optimizations

Cirq simulators include several architectural optimizations:

1. **Split Untangled States**: If `split_untangled_states` is `True`, the simulator tracks unentangled groups of qubits independently using `SimulationProductState` [cirq-core/cirq/sim/simulator_base.py:95-102]().
2. **Repetition Optimization**: When all measurements are terminal, `Simulator._run` avoids re-simulating the unitary prefix of a circuit [cirq-core/cirq/sim/simulator_base.py:67-73]().
3. **Parameter Sweeps**: Simulators efficiently handle `cirq.Sweepable` parameters by reusing intermediate results where possible [cirq-core/cirq/sim/simulator.py:62-81]().

Sources: [cirq-core/cirq/sim/simulator_base.py:81-103](), [cirq-core/cirq/sim/simulator_base_test.py:119-150]()

## Sub-topics

### Pauli Operators and Linear Combinations
Explain Pauli strings, sums, and operations which are essential for defining Hamiltonians and quantum operations. Covers `PauliString`, `PauliSum`, `DensePauliString`, and `PauliStringPhasor`.
For details, see [Pauli Operators and Linear Combinations](#3.1).

### Clifford Gates and Stabilizer Simulation
Describe Clifford operations and the efficient simulation of stabilizer circuits using Clifford tableaus. Covers `CliffordGate`, `CliffordTableau`, and the stabilizer simulator.
For details, see [Clifford Gates and Stabilizer Simulation](#3.2).

### Quantum Information and Linear Algebra
Describe the mathematical foundations used in Cirq's simulation: state vector and density matrix utilities, quantum channels, measures (fidelity, entropy), and linear algebra decompositions used for gate synthesis.
For details, see [Quantum Information and Linear Algebra](#3.3).

---

# Page: Pauli Operators and Linear Combinations

# Pauli Operators and Linear Combinations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cirq-core/cirq/contrib/acquaintance/bipartite_test.py](cirq-core/cirq/contrib/acquaintance/bipartite_test.py)
- [cirq-core/cirq/contrib/acquaintance/permutation_test.py](cirq-core/cirq/contrib/acquaintance/permutation_test.py)
- [cirq-core/cirq/ops/dense_pauli_string.py](cirq-core/cirq/ops/dense_pauli_string.py)
- [cirq-core/cirq/ops/dense_pauli_string_test.py](cirq-core/cirq/ops/dense_pauli_string_test.py)
- [cirq-core/cirq/ops/linear_combinations.py](cirq-core/cirq/ops/linear_combinations.py)
- [cirq-core/cirq/ops/linear_combinations_test.py](cirq-core/cirq/ops/linear_combinations_test.py)
- [cirq-core/cirq/ops/measure_util.py](cirq-core/cirq/ops/measure_util.py)
- [cirq-core/cirq/ops/measure_util_test.py](cirq-core/cirq/ops/measure_util_test.py)
- [cirq-core/cirq/ops/pauli_gates.py](cirq-core/cirq/ops/pauli_gates.py)
- [cirq-core/cirq/ops/pauli_gates_test.py](cirq-core/cirq/ops/pauli_gates_test.py)
- [cirq-core/cirq/ops/pauli_interaction_gate_test.py](cirq-core/cirq/ops/pauli_interaction_gate_test.py)
- [cirq-core/cirq/ops/pauli_measurement_gate.py](cirq-core/cirq/ops/pauli_measurement_gate.py)
- [cirq-core/cirq/ops/pauli_measurement_gate_test.py](cirq-core/cirq/ops/pauli_measurement_gate_test.py)
- [cirq-core/cirq/ops/pauli_string.py](cirq-core/cirq/ops/pauli_string.py)
- [cirq-core/cirq/ops/pauli_string_phasor.py](cirq-core/cirq/ops/pauli_string_phasor.py)
- [cirq-core/cirq/ops/pauli_string_phasor_test.py](cirq-core/cirq/ops/pauli_string_phasor_test.py)
- [cirq-core/cirq/ops/pauli_string_test.py](cirq-core/cirq/ops/pauli_string_test.py)
- [cirq-core/cirq/ops/state_preparation_channel.py](cirq-core/cirq/ops/state_preparation_channel.py)
- [cirq-core/cirq/ops/state_preparation_channel_test.py](cirq-core/cirq/ops/state_preparation_channel_test.py)
- [cirq-core/cirq/protocols/json_test_data/PauliMeasurementGate.json](cirq-core/cirq/protocols/json_test_data/PauliMeasurementGate.json)
- [cirq-core/cirq/protocols/json_test_data/PauliMeasurementGate.json_inward](cirq-core/cirq/protocols/json_test_data/PauliMeasurementGate.json_inward)
- [cirq-core/cirq/protocols/json_test_data/PauliMeasurementGate.repr](cirq-core/cirq/protocols/json_test_data/PauliMeasurementGate.repr)
- [cirq-core/cirq/protocols/json_test_data/PauliMeasurementGate.repr_inward](cirq-core/cirq/protocols/json_test_data/PauliMeasurementGate.repr_inward)
- [cirq-core/cirq/protocols/json_test_data/PauliStringPhasor.json](cirq-core/cirq/protocols/json_test_data/PauliStringPhasor.json)
- [cirq-core/cirq/protocols/json_test_data/PauliStringPhasor.repr](cirq-core/cirq/protocols/json_test_data/PauliStringPhasor.repr)
- [cirq-core/cirq/protocols/json_test_data/StatePreparationChannel.json](cirq-core/cirq/protocols/json_test_data/StatePreparationChannel.json)
- [cirq-core/cirq/protocols/json_test_data/StatePreparationChannel.repr](cirq-core/cirq/protocols/json_test_data/StatePreparationChannel.repr)
- [cirq-core/cirq/value/linear_dict_test.py](cirq-core/cirq/value/linear_dict_test.py)
- [cirq-core/cirq/value/timestamp_test.py](cirq-core/cirq/value/timestamp_test.py)

</details>



This document explains the representation and manipulation of Pauli operators and their linear combinations within Cirq. These are fundamental building blocks for representing quantum observables, Hamiltonians, and quantum operations. We cover the core classes for working with Pauli operators, including `PauliString`, `DensePauliString`, and `PauliSum`, as well as more general linear combination representations and specialized operations like `PauliStringPhasor`.

## Pauli Operators Overview

The Pauli operators (I, X, Y, Z) form a basis for single-qubit operations. In Cirq, these are represented by the classes `cirq.I`, `cirq.X`, `cirq.Y`, and `cirq.Z` [cirq-core/cirq/ops/pauli_gates.py:180-229](). These classes inherit from `Pauli`, which defines algebraic relationships such as `relative_index` and `phased_pauli_product` [cirq-core/cirq/ops/pauli_gates.py:38-81]().

```mermaid
graph TD
    subgraph "Pauli Operators [cirq.ops.pauli_gates]"
        I["I (IdentityGate)"]
        X["X (PauliX)"]
        Y["Y (PauliY)"]
        Z["Z (PauliZ)"]
    end
```

Sources: [cirq-core/cirq/ops/pauli_gates.py:38-231](). [cirq-core/cirq/ops/pauli_string.py:88-99]().

Mathematically, these operators are represented as 2×2 matrices [cirq-core/cirq/ops/pauli_gates.py:187-227]():

| Operator | Matrix Representation |
|----------|----------------------|
| I | [[1, 0], [0, 1]] |
| X | [[0, 1], [1, 0]] |
| Y | [[0, -i], [i, 0]] |
| Z | [[1, 0], [0, -1]] |

## Pauli Strings

A `PauliString` represents a multi-qubit operator formed by the tensor product of single-qubit Pauli operations, each acting on a different qubit, multiplied by a complex coefficient [cirq-core/cirq/ops/pauli_string.py:103-152]().

```mermaid
classDiagram
    class PauliString {
        +coefficient: complex | sympy.Expr
        +_qubit_pauli_map: Dict[TKey, Pauli]
        +qubits: Tuple[Qid]
        +__mul__(other): PauliString
        +__add__(other): PauliSum
        +expectation_from_state_vector()
        +expectation_from_density_matrix()
        +conjugated_by(clifford)
        +dense(qubits): DensePauliString
    }
```

Sources: [cirq-core/cirq/ops/pauli_string.py:103-188](). [cirq-core/cirq/ops/pauli_string.py:292-337]().

### Creating Pauli Strings

Pauli strings can be constructed from maps, lists of operations, or via multiplication of single-qubit Pauli operations [cirq-core/cirq/ops/pauli_string.py:154-179]().

```python
# Direct construction with a map
ps = cirq.PauliString({q0: cirq.X, q1: cirq.Y}, coefficient=2j)

# Via algebraic multiplication
ps = 2j * cirq.X(q0) * cirq.Y(q1)
```

Sources: [cirq-core/cirq/ops/pauli_string.py:116-148](). [cirq-core/cirq/ops/pauli_string_test.py:111-127]().

### Operations and Transformations

`PauliString` supports several key transformations:
*   **Conjugation**: The `conjugated_by` method transforms the Pauli string under Clifford operations [cirq-core/cirq/ops/pauli_string.py:741-766]().
*   **Basis Transformation**: `to_z_basis_ops` returns a list of operations to rotate the qubits into the Z basis for measurement [cirq-core/cirq/ops/pauli_string.py:817-832]().
*   **Measurement**: `cirq.measure_single_paulistring` creates a `PauliMeasurementGate` to measure the observable [cirq-core/cirq/ops/measure_util.py:35-72]().

Sources: [cirq-core/cirq/ops/pauli_string.py:741-832](). [cirq-core/cirq/ops/measure_util.py:35-72]().

## Dense Pauli Strings

`DensePauliString` and `MutableDensePauliString` provide a vectorized representation where Pauli operators are stored as integers (0=I, 1=X, 2=Y, 3=Z) in a NumPy array (`pauli_mask`) [cirq-core/cirq/ops/dense_pauli_string.py:44-91]().

```mermaid
classDiagram
    class BaseDensePauliString {
        +coefficient: complex | sympy.Expr
        +pauli_mask: np.ndarray
    }
    
    class DensePauliString {
        +frozen(): DensePauliString
        +mutable_copy(): MutableDensePauliString
        +sparse(qubits): PauliString
    }
    
    class MutableDensePauliString {
        +__setitem__(index, value)
    }
    
    BaseDensePauliString <|-- DensePauliString
    BaseDensePauliString <|-- MutableDensePauliString
```

Sources: [cirq-core/cirq/ops/dense_pauli_string.py:44-108](). [cirq-core/cirq/ops/dense_pauli_string.py:329-355]().

### Pauli String Phasors

The `PauliStringPhasor` class represents an operation that phases the eigenstates of a Pauli string [cirq-core/cirq/ops/pauli_string_phasor.py:40-54](). It applies a phase of $e^{i \pi \text{exponent\_neg}}$ to the -1 eigenstates and $e^{i \pi \text{exponent\_pos}}$ to the +1 eigenstates [cirq-core/cirq/ops/pauli_string_phasor.py:47-49]().

Sources: [cirq-core/cirq/ops/pauli_string_phasor.py:40-84](). [cirq-core/cirq/ops/pauli_string_phasor_test.py:42-51]().

## Linear Combinations

Cirq uses `LinearDict` to represent linear combinations of quantum objects.

### PauliSum

`PauliSum` is a linear combination of `PauliString` objects, frequently used to represent Hamiltonians [cirq-core/cirq/ops/linear_combinations.py:366-410]().

```python
# Create a PauliSum (Hamiltonian)
h = 0.5 * cirq.Z(q0) * cirq.Z(q1) + 1.0 * cirq.X(q0)
```

Sources: [cirq-core/cirq/ops/linear_combinations.py:366-410](). [cirq-core/cirq/ops/linear_combinations_test.py:393-408]().

### LinearCombinationOfGates and Operations

These classes represent general linear combinations that may not be unitary [cirq-core/cirq/ops/linear_combinations.py:49-71]().
*   **LinearCombinationOfGates**: Sum of `cirq.Gate` objects [cirq-core/cirq/ops/linear_combinations.py:49-71]().
*   **LinearCombinationOfOperations**: Sum of `cirq.Operation` objects [cirq-core/cirq/ops/linear_combinations.py:188-201]().

```mermaid
graph TD
    subgraph "Linear Combination Classes [cirq.ops.linear_combinations]"
        LD["LinearDict (Base)"]
        PSum["PauliSum"]
        LCG["LinearCombinationOfGates"]
        LCO["LinearCombinationOfOperations"]
    end
    
    LD --> PSum
    LD --> LCG
    LD --> LCO
```

Sources: [cirq-core/cirq/ops/linear_combinations.py:49-201](). [cirq-core/cirq/ops/linear_combinations.py:366-410]().

## Expectation Values and Simulation

Pauli operators can compute expectation values directly from simulation results:
*   `expectation_from_state_vector`: Calculates $\langle \psi | P | \psi \rangle$ [cirq-core/cirq/ops/pauli_string.py:521-596]().
*   `expectation_from_density_matrix`: Calculates $Tr(\rho P)$ [cirq-core/cirq/ops/pauli_string.py:630-672]().

Sources: [cirq-core/cirq/ops/pauli_string.py:521-672](). [cirq-core/cirq/ops/linear_combinations.py:751-800]().

## Summary of Key Classes

| Class | Purpose | Mutability |
|-------|---------|------------|
| `PauliString` | Sparse tensor product of Paulis with coefficient. | Immutable |
| `DensePauliString` | Vectorized representation for many qubits. | Immutable |
| `MutableDensePauliString` | Vectorized representation for efficient manipulation. | Mutable |
| `PauliSum` | Linear combination of `PauliString` objects. | Mutable (via LinearDict) |
| `PauliStringPhasor` | Gate operation phasing Pauli string eigenstates. | Immutable |

Sources: [cirq-core/cirq/ops/pauli_string.py:103-152](). [cirq-core/cirq/ops/dense_pauli_string.py:44-91](). [cirq-core/cirq/ops/linear_combinations.py:366-410](). [cirq-core/cirq/ops/pauli_string_phasor.py:40-54]().

---

# Page: Clifford Gates and Stabilizer Simulation

# Clifford Gates and Stabilizer Simulation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cirq-core/cirq/contrib/quimb/mps_simulator.py](cirq-core/cirq/contrib/quimb/mps_simulator.py)
- [cirq-core/cirq/contrib/quimb/mps_simulator_test.py](cirq-core/cirq/contrib/quimb/mps_simulator_test.py)
- [cirq-core/cirq/ops/clifford_gate.py](cirq-core/cirq/ops/clifford_gate.py)
- [cirq-core/cirq/ops/clifford_gate_test.py](cirq-core/cirq/ops/clifford_gate_test.py)
- [cirq-core/cirq/protocols/commutes_protocol.py](cirq-core/cirq/protocols/commutes_protocol.py)
- [cirq-core/cirq/qis/clifford_tableau.py](cirq-core/cirq/qis/clifford_tableau.py)
- [cirq-core/cirq/qis/clifford_tableau_test.py](cirq-core/cirq/qis/clifford_tableau_test.py)
- [cirq-core/cirq/sim/classical_simulator.py](cirq-core/cirq/sim/classical_simulator.py)
- [cirq-core/cirq/sim/classical_simulator_test.py](cirq-core/cirq/sim/classical_simulator_test.py)
- [cirq-core/cirq/sim/clifford/clifford_simulator.py](cirq-core/cirq/sim/clifford/clifford_simulator.py)
- [cirq-core/cirq/sim/clifford/clifford_simulator_test.py](cirq-core/cirq/sim/clifford/clifford_simulator_test.py)
- [cirq-core/cirq/sim/clifford/clifford_tableau_simulation_state.py](cirq-core/cirq/sim/clifford/clifford_tableau_simulation_state.py)
- [cirq-core/cirq/sim/clifford/stabilizer_ch_form_simulation_state.py](cirq-core/cirq/sim/clifford/stabilizer_ch_form_simulation_state.py)
- [cirq-core/cirq/sim/clifford/stabilizer_simulation_state.py](cirq-core/cirq/sim/clifford/stabilizer_simulation_state.py)
- [cirq-core/cirq/sim/clifford/stabilizer_state_ch_form.py](cirq-core/cirq/sim/clifford/stabilizer_state_ch_form.py)
- [cirq-core/cirq/sim/density_matrix_simulator.py](cirq-core/cirq/sim/density_matrix_simulator.py)
- [cirq-core/cirq/sim/density_matrix_simulator_test.py](cirq-core/cirq/sim/density_matrix_simulator_test.py)
- [cirq-core/cirq/sim/simulator.py](cirq-core/cirq/sim/simulator.py)
- [cirq-core/cirq/sim/simulator_base.py](cirq-core/cirq/sim/simulator_base.py)
- [cirq-core/cirq/sim/simulator_base_test.py](cirq-core/cirq/sim/simulator_base_test.py)
- [cirq-core/cirq/sim/simulator_test.py](cirq-core/cirq/sim/simulator_test.py)
- [cirq-core/cirq/sim/sparse_simulator.py](cirq-core/cirq/sim/sparse_simulator.py)
- [cirq-core/cirq/sim/sparse_simulator_test.py](cirq-core/cirq/sim/sparse_simulator_test.py)
- [cirq-core/cirq/sim/state_vector_simulator.py](cirq-core/cirq/sim/state_vector_simulator.py)
- [cirq-core/cirq/sim/state_vector_simulator_test.py](cirq-core/cirq/sim/state_vector_simulator_test.py)

</details>



This document explains Cirq's implementation of Clifford gates and stabilizer simulation, which enable efficient classical simulation of certain quantum circuits. While general quantum simulation has exponential time complexity, circuits composed entirely of Clifford operations (such as H, S, CNOT) acting on computational basis states can be simulated efficiently in polynomial time using the stabilizer formalism.

For information about general quantum simulation, see [Simulation Framework](#3). For details on quantum operators, see [Pauli Operators and Linear Combinations](#3.1).

## Theoretical Background

The Gottesman-Knill theorem proves that quantum circuits consisting solely of:
- Clifford gates (H, S, CNOT, etc.)
- Measurements in the computational basis
- State preparation in computational basis states

can be efficiently simulated on classical computers, despite exhibiting quantum properties like entanglement.

Clifford gates are operations that map Pauli operators to Pauli operators under conjugation. For a gate $U$ and a Pauli operator $P$, if $U$ is a Clifford gate, then $U^\dagger P U$ is always another Pauli operator (possibly with a phase).

Stabilizer states are quantum states that can be represented by a set of Pauli operators (stabilizers) that "stabilize" the state—meaning each stabilizer operator, when applied to the state, leaves it unchanged ($P|\psi\rangle = |\psi\rangle$).

Sources:
[cirq-core/cirq/ops/clifford_gate.py:347-394](), 
[cirq-core/cirq/qis/clifford_tableau.py:29-37](), 
[cirq-core/cirq/sim/clifford/clifford_simulator.py:15-31]()

## Representation of Stabilizer States

Cirq provides two main representations for stabilizer states:

### CliffordTableau

The `CliffordTableau` represents a stabilizer state using a binary tableau following the Aaronson-Gottesman formalism. The tableau stores the stabilizer generators of the state using three binary arrays:

- `xs`: X components of the Pauli operators. [cirq-core/cirq/qis/clifford_tableau.py:141-141]()
- `zs`: Z components of the Pauli operators. [cirq-core/cirq/qis/clifford_tableau.py:141-141]()
- `rs`: Phase bits of the Pauli operators (0 for +1, 1 for -1). [cirq-core/cirq/qis/clifford_tableau.py:141-141]()

The tableau has dimensions $(2n+1) \times n$ where $n$ is the number of qubits. The first $n$ rows represent "destabilizers" and the second $n$ rows represent the stabilizer generators. The final row is a scratch row for measurement computations. [cirq-core/cirq/qis/clifford_tableau.py:163-165]()

### StabilizerChForm

The CH-form (CNOT-Hadamard form) enables capabilities beyond the standard tableau, including:
- Tracking global phase information.
- Efficient access to state vector amplitudes.
- Computing inner products between stabilizer states.

Sources:
[cirq-core/cirq/qis/clifford_tableau.py:134-145](), 
[cirq-core/cirq/qis/clifford_tableau.py:147-169](), 
[cirq-core/cirq/sim/clifford/stabilizer_state_ch_form.py:1-14]()

## State Representation Classes

```mermaid
classDiagram
    direction TB
    class QuantumStateRepresentation {
        <<interface>>
    }
    class StabilizerState {
        <<interface>>
        +apply_x(axis, exponent, global_shift)
        +apply_y(axis, exponent, global_shift)
        +apply_z(axis, exponent, global_shift)
        +apply_h(axis, exponent, global_shift)
        +apply_cz(control_axis, target_axis, exponent, global_shift)
        +apply_cx(control_axis, target_axis, exponent, global_shift)
        +apply_global_phase(coefficient)
    }
    class CliffordTableau {
        +n: int
        +xs: np.ndarray
        +zs: np.ndarray
        +rs: np.ndarray
        +initial_state: int
        +copy()
        +then(second: CliffordTableau)
        +inverse()
        +stabilizers()
        +destabilizers()
        +apply_x/y/z/h/cx/cz()
    }
    
    QuantumStateRepresentation <|-- StabilizerState
    StabilizerState <|-- CliffordTableau
```

**Title: Stabilizer State Representation Hierarchy**

Sources:
[cirq-core/cirq/qis/clifford_tableau.py:32-132](), 
[cirq-core/cirq/qis/clifford_tableau.py:134-266]()

## Clifford Gates in Cirq

Cirq provides specialized gate classes for Clifford operations:

### SingleQubitCliffordGate

`SingleQubitCliffordGate` represents any of the 24 single-qubit Clifford operations. [cirq-core/cirq/ops/clifford_gate.py:471-471]() It can be constructed from:
- Predefined constants like `SingleQubitCliffordGate.H` or `.S`. [cirq-core/cirq/ops/clifford_gate.py:163-177]()
- Transformation maps (e.g., `from_xz_map` where you specify what $X$ and $Z$ map to). [cirq-core/cirq/ops/clifford_gate.py:534-548]()
- Quarter-turn specifications using `from_quarter_turns`. [cirq-core/cirq/ops/clifford_gate.py:514-532]()

### CliffordGate

`CliffordGate` is the general class for multi-qubit Clifford operations, defined by its action on a `CliffordTableau`. [cirq-core/cirq/ops/clifford_gate.py:345-345]() It supports standard multi-qubit operations like `CNOT`, `CZ`, and `SWAP`. [cirq-core/cirq/ops/clifford_gate.py:270-290]()

```mermaid
classDiagram
    direction TB
    class Gate {
        <<interface>>
    }
    class CommonCliffordGates {
        <<metaclass>>
        +I, H, X, Y, Z, S
        +CNOT, CZ, SWAP
    }
    class CliffordGate {
        +_clifford_tableau: CliffordTableau
        +clifford_tableau()
        +_decompose_(qubits)
    }
    class SingleQubitCliffordGate {
        +from_xz_map(x_to, z_to)
        +from_single_map(pauli_map_to)
        +pauli_tuple(pauli)
        +to_phased_xz_gate()
    }
    
    Gate <|-- CliffordGate
    CommonCliffordGates <|-- CliffordGate
    CliffordGate <|-- SingleQubitCliffordGate
```

**Title: Clifford Gate Class Hierarchy**

Sources:
[cirq-core/cirq/ops/clifford_gate.py:137-266](), 
[cirq-core/cirq/ops/clifford_gate.py:345-468](), 
[cirq-core/cirq/ops/clifford_gate.py:471-887]()

## CliffordSimulator

The `CliffordSimulator` is a specialized simulator that efficiently processes Clifford circuits. It inherits from `SimulatorBase`. [cirq-core/cirq/sim/clifford/clifford_simulator.py:42-42]()

Key features:
- **Efficient Scaling**: Polynomial $O(n^2)$ time and space complexity.
- **State Access**: Provides access to the final state as a `CliffordTableau` or `StabilizerChForm`.
- **Sampling**: Supports `run` and `run_sweep` for hardware-like sampling. [cirq-core/cirq/sim/simulator.py:57-81]()

```mermaid
graph TD
    subgraph "Simulation Core"
        SimulatorBase["SimulatorBase"]
        SimulatesSamples["SimulatesSamples"]
    end
    
    subgraph "Clifford Implementation"
        CliffordSimulator["CliffordSimulator"]
        CTSS["CliffordTableauSimulationState"]
        SChSS["StabilizerChFormSimulationState"]
    end
    
    SimulatorBase --> CliffordSimulator
    SimulatesSamples --> SimulatorBase
    CliffordSimulator --> CTSS
    CliffordSimulator --> SChSS
```

**Title: CliffordSimulator Architecture**

Sources:
[cirq-core/cirq/sim/clifford/clifford_simulator.py:42-59](), 
[cirq-core/cirq/sim/simulator_base.py:46-79](), 
[cirq-core/cirq/sim/simulator.py:51-55]()

## Simulation Process

When `CliffordSimulator.simulate()` is called, the following logic occurs:
1. A `SimulationState` is initialized (either `CliffordTableauSimulationState` or `StabilizerChFormSimulationState`). [cirq-core/cirq/sim/clifford/clifford_simulator.py:112-121]()
2. The simulator iterates through the `Circuit` moments. [cirq-core/cirq/sim/simulator_base.py:169-185]()
3. For each operation, the simulator uses the `act_on` protocol to update the internal stabilizer representation. [cirq-core/cirq/sim/simulator_base.py:207-210]()
4. Measurements trigger a collapse of the tableau/CH-form based on the calculated probabilities. [cirq-core/cirq/qis/clifford_tableau.py:440-456]()

Sources:
[cirq-core/cirq/sim/simulator_base.py:169-215](), 
[cirq-core/cirq/qis/clifford_tableau.py:367-427](), 
[cirq-core/cirq/sim/clifford/clifford_simulator.py:109-158]()

## Performance Comparison

| Simulator | Time Complexity | Space Complexity | Best Use Case |
|-----------|-----------------|------------------|---------------|
| `Simulator` (State Vector) | $O(2^n)$ | $O(2^n)$ | Small circuits, non-Clifford gates. |
| `DensityMatrixSimulator` | $O(4^n)$ | $O(4^n)$ | Noisy circuits, mixed states. |
| `CliffordSimulator` | $O(n^2)$ | $O(n^2)$ | Large Clifford-only circuits. |

Sources:
[cirq-core/cirq/sim/simulator.py:15-28](), 
[cirq-core/cirq/sim/clifford/clifford_simulator.py:15-31]()

## Limitations

1. **Gate Restriction**: Only supports Clifford gates. Using non-Clifford gates (like `T` or `CCZ`) will cause the simulator to fail or attempt a decomposition that may not be Clifford. [cirq-core/cirq/sim/clifford/clifford_simulator.py:15-31]()
2. **Global Phase**: The standard `CliffordTableau` does not track global phase. If global phase is required, use the CH-form representation. [cirq-core/cirq/ops/clifford_gate.py:390-393]()
3. **Pure States**: Stabilizer simulation assumes the system starts in a stabilizer state (usually $|0\rangle^{\otimes n}$). [cirq-core/cirq/qis/clifford_tableau.py:158-160]()

Sources:
[cirq-core/cirq/sim/clifford/clifford_simulator.py:15-31](), 
[cirq-core/cirq/ops/clifford_gate.py:390-393](), 
[cirq-core/cirq/qis/clifford_tableau.py:158-160]()

---

# Page: Quantum Information and Linear Algebra

# Quantum Information and Linear Algebra

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cirq-core/cirq/contrib/quantum_volume/quantum_volume.py](cirq-core/cirq/contrib/quantum_volume/quantum_volume.py)
- [cirq-core/cirq/linalg/__init__.py](cirq-core/cirq/linalg/__init__.py)
- [cirq-core/cirq/linalg/decompositions.py](cirq-core/cirq/linalg/decompositions.py)
- [cirq-core/cirq/linalg/predicates.py](cirq-core/cirq/linalg/predicates.py)
- [cirq-core/cirq/linalg/predicates_test.py](cirq-core/cirq/linalg/predicates_test.py)
- [cirq-core/cirq/linalg/transformations.py](cirq-core/cirq/linalg/transformations.py)
- [cirq-core/cirq/linalg/transformations_test.py](cirq-core/cirq/linalg/transformations_test.py)
- [cirq-core/cirq/ops/pauli_sum_exponential.py](cirq-core/cirq/ops/pauli_sum_exponential.py)
- [cirq-core/cirq/ops/pauli_sum_exponential_test.py](cirq-core/cirq/ops/pauli_sum_exponential_test.py)
- [cirq-core/cirq/protocols/apply_channel_protocol.py](cirq-core/cirq/protocols/apply_channel_protocol.py)
- [cirq-core/cirq/protocols/apply_channel_protocol_test.py](cirq-core/cirq/protocols/apply_channel_protocol_test.py)
- [cirq-core/cirq/protocols/apply_mixture_protocol.py](cirq-core/cirq/protocols/apply_mixture_protocol.py)
- [cirq-core/cirq/protocols/apply_mixture_protocol_test.py](cirq-core/cirq/protocols/apply_mixture_protocol_test.py)
- [cirq-core/cirq/protocols/apply_unitary_protocol.py](cirq-core/cirq/protocols/apply_unitary_protocol.py)
- [cirq-core/cirq/protocols/apply_unitary_protocol_test.py](cirq-core/cirq/protocols/apply_unitary_protocol_test.py)
- [cirq-core/cirq/protocols/has_unitary_protocol.py](cirq-core/cirq/protocols/has_unitary_protocol.py)
- [cirq-core/cirq/protocols/has_unitary_protocol_test.py](cirq-core/cirq/protocols/has_unitary_protocol_test.py)
- [cirq-core/cirq/protocols/kraus_protocol.py](cirq-core/cirq/protocols/kraus_protocol.py)
- [cirq-core/cirq/protocols/kraus_protocol_test.py](cirq-core/cirq/protocols/kraus_protocol_test.py)
- [cirq-core/cirq/protocols/mixture_protocol.py](cirq-core/cirq/protocols/mixture_protocol.py)
- [cirq-core/cirq/protocols/mixture_protocol_test.py](cirq-core/cirq/protocols/mixture_protocol_test.py)
- [cirq-core/cirq/protocols/pauli_expansion_protocol_test.py](cirq-core/cirq/protocols/pauli_expansion_protocol_test.py)
- [cirq-core/cirq/protocols/phase_protocol.py](cirq-core/cirq/protocols/phase_protocol.py)
- [cirq-core/cirq/protocols/qid_shape_protocol.py](cirq-core/cirq/protocols/qid_shape_protocol.py)
- [cirq-core/cirq/protocols/unitary_protocol.py](cirq-core/cirq/protocols/unitary_protocol.py)
- [cirq-core/cirq/protocols/unitary_protocol_test.py](cirq-core/cirq/protocols/unitary_protocol_test.py)
- [cirq-core/cirq/qis/__init__.py](cirq-core/cirq/qis/__init__.py)
- [cirq-core/cirq/qis/channels.py](cirq-core/cirq/qis/channels.py)
- [cirq-core/cirq/qis/channels_test.py](cirq-core/cirq/qis/channels_test.py)
- [cirq-core/cirq/qis/measures.py](cirq-core/cirq/qis/measures.py)
- [cirq-core/cirq/qis/measures_test.py](cirq-core/cirq/qis/measures_test.py)
- [cirq-core/cirq/qis/quantum_state_representation.py](cirq-core/cirq/qis/quantum_state_representation.py)
- [cirq-core/cirq/qis/states.py](cirq-core/cirq/qis/states.py)
- [cirq-core/cirq/qis/states_test.py](cirq-core/cirq/qis/states_test.py)
- [cirq-core/cirq/sim/density_matrix_utils.py](cirq-core/cirq/sim/density_matrix_utils.py)
- [cirq-core/cirq/sim/simulation_product_state.py](cirq-core/cirq/sim/simulation_product_state.py)
- [cirq-core/cirq/sim/state_vector.py](cirq-core/cirq/sim/state_vector.py)
- [cirq-core/cirq/sim/state_vector_test.py](cirq-core/cirq/sim/state_vector_test.py)
- [examples/direct_fidelity_estimation.py](examples/direct_fidelity_estimation.py)
- [examples/direct_fidelity_estimation_test.py](examples/direct_fidelity_estimation_test.py)

</details>



This page describes the mathematical foundations and utility methods used in Cirq's simulation and gate synthesis. Cirq provides a robust suite of linear algebra tools for manipulating state vectors, density matrices, and quantum channels, as well as analytical decompositions for translating unitary matrices into hardware-native gates.

## Quantum State Representation

Cirq represents quantum states primarily through state vectors (pure states) and density matrices (mixed states). The `cirq.qis` module provides abstractions to handle these representations interchangeably where possible.

### The QuantumState Class
The `QuantumState` class acts as a wrapper around `numpy` arrays, providing metadata such as `qid_shape` to handle systems with different dimensions (qubits, qutrits, etc.) [cirq-core/cirq/qis/states.py:59-96](). It includes methods to convert between state vectors, state tensors, and density matrices [cirq-core/cirq/qis/states.py:112-155]().

### State Utilities
*   **Validation**: Functions like `validate_normalized_state_vector` and `validate_density_matrix` ensure that input arrays meet physical requirements (e.g., unit norm, Hermitian, positive semi-definite) [cirq-core/cirq/qis/states.py:175-190]().
*   **Dirac Notation**: The `dirac_notation` function converts a state vector into a human-readable string representation [cirq-core/cirq/sim/state_vector.py:98-107]().
*   **Bloch Vector**: `bloch_vector_from_state_vector` computes the $(x, y, z)$ coordinates of a single qubit's reduced state [cirq-core/cirq/sim/state_vector.py:147-168]().

### Data Flow: State Manipulations
The following diagram illustrates how raw numerical data is transformed into validated Cirq state objects.

**State Initialization and Conversion**
```mermaid
graph TD
    subgraph "Natural Language Space"
        Input["Raw Complex Array"]
        QubitConfig["Qubit Configuration"]
    end

    subgraph "Code Entity Space"
        Input --> QS["QuantumState (cirq.qis.states.py)"]
        QubitConfig --> QShape["qid_shape (cirq.protocols.qid_shape_protocol.py)"]
        
        QS --> SV["state_vector()"]
        QS --> DM["density_matrix()"]
        
        SV --> V_SV["validate_normalized_state_vector()"]
        DM --> V_DM["validate_density_matrix()"]
    end
```
Sources: [cirq-core/cirq/qis/states.py:59-201](), [cirq-core/cirq/sim/state_vector.py:109-145]()

## Quantum Channels and Noise

Cirq represents open quantum systems using various channel representations. The `cirq.qis` module facilitates conversions between these representations to support different simulation strategies.

### Channel Representations
*   **Kraus Operators**: A sequence of matrices $\{K_i\}$ such that $\rho \to \sum K_i \rho K_i^\dagger$.
*   **Choi Matrix**: A unique matrix representation $J(E)$ of a channel $E$ [cirq-core/cirq/qis/channels.py:26-55]().
*   **Superoperator**: The natural representation $K(E)$ such that $vec(E(\rho)) = K(E) vec(\rho)$ [cirq-core/cirq/qis/channels.py:114-148]().

### Conversion Functions
Cirq provides a complete set of utilities to move between these forms:
| From | To | Function | Complexity |
| :--- | :--- | :--- | :--- |
| Kraus | Choi | `kraus_to_choi` | $O(kd^4)$ [cirq-core/cirq/qis/channels.py:26]() |
| Choi | Kraus | `choi_to_kraus` | $O(d^6)$ [cirq-core/cirq/qis/channels.py:62]() |
| Kraus | Superoperator | `kraus_to_superoperator` | $O(kd^4)$ [cirq-core/cirq/qis/channels.py:114]() |
| Superoperator | Kraus | `superoperator_to_kraus` | $O(d^6)$ [cirq-core/cirq/qis/channels.py:151]() |

Sources: [cirq-core/cirq/qis/channels.py:15-182]()

## Measures and Metrics

To compare quantum states and processes, Cirq implements standard quantum information measures.

*   **Fidelity**: `cirq.fidelity` computes the state fidelity between two quantum states (state vectors or density matrices). For density matrices $\rho$ and $\sigma$, it is defined as $Tr(\sqrt{\sqrt{\rho}\sigma\sqrt{\rho}})^2$ [cirq-core/cirq/qis/measures.py:72-103]().
*   **Von Neumann Entropy**: `cirq.von_neumann_entropy` measures the uncertainty in a quantum state [cirq-core/cirq/qis/__init__.py:36]().
*   **Entanglement Fidelity**: `cirq.entanglement_fidelity` measures how well a channel preserves entanglement with a reference system [cirq-core/cirq/qis/__init__.py:34]().

Sources: [cirq-core/cirq/qis/measures.py:72-153](), [cirq-core/cirq/qis/__init__.py:33-37]()

## Linear Algebra and Decompositions

Cirq relies on advanced linear algebra for circuit optimization and gate synthesis.

### Matrix Transformations
The `cirq.linalg` module contains utilities for high-performance tensor operations:
*   **Targeted Multiplication**: `targeted_left_multiply` applies a matrix to specific axes of a high-dimensional tensor, which is the core operation for state-vector simulation [cirq-core/cirq/linalg/transformations.py:105-172]().
*   **Global Phase Matching**: `match_global_phase` adjusts two matrices so they agree on the phase of their largest entry, facilitating matrix comparisons [cirq-core/cirq/linalg/transformations.py:67-102]().

### Unitary Decompositions
Cirq can decompose arbitrary unitary matrices into standard gate sets:
*   **Single-Qubit Deconstruction**: `deconstruct_single_qubit_matrix_into_angles` breaks a $2 \times 2$ unitary into $ZYZ$ Euler angles [cirq-core/cirq/linalg/decompositions.py:63-97]().
*   **Kronecker Factoring**: `kron_factor_4x4_to_2x2s` determines if a $4 \times 4$ matrix can be factored into the tensor product of two $2 \times 2$ matrices [cirq-core/cirq/linalg/decompositions.py:159-195]().
*   **Unitary Eigendecomposition**: `unitary_eig` provides a guaranteed orthogonal eigendecomposition for normal matrices, avoiding precision issues in standard libraries [cirq-core/cirq/linalg/decompositions.py:99-132]().

### Logic Flow: Matrix Decomposition
This diagram shows the relationship between raw unitary matrices and the analytical tools used to synthesize circuits.

**Unitary Analysis Pipeline**
```mermaid
graph LR
    subgraph "Natural Language Space"
        U["Unitary Matrix"]
        Logic["Gate Synthesis"]
    end

    subgraph "Code Entity Space"
        U --> Eig["unitary_eig (cirq.linalg.decompositions.py)"]
        U --> Euler["deconstruct_single_qubit_matrix_into_angles()"]
        U --> Kron["kron_factor_4x4_to_2x2s()"]
        
        Euler --> Angles["Euler Angles (phi0, phi1, phi2)"]
        Kron --> Factor["2x2 Sub-matrices"]
        
        Angles --> Logic
        Factor --> Logic
    end
```
Sources: [cirq-core/cirq/linalg/decompositions.py:15-195](), [cirq-core/cirq/linalg/transformations.py:105-172]()

## Matrix Predicates
Cirq includes a set of predicates to verify the properties of matrices during simulation and testing:
*   `is_unitary`: Checks if $U U^\dagger = I$ [cirq-core/cirq/linalg/predicates.py:105-124]().
*   `is_hermitian`: Checks if $M = M^\dagger$ [cirq-core/cirq/linalg/predicates.py:46-61]().
*   `is_normal`: Checks if a matrix commutes with its adjoint [cirq-core/cirq/linalg/predicates.py:147-160]().
*   `is_cptp`: Verifies if a set of Kraus operators represents a completely positive trace-preserving map [cirq-core/cirq/linalg/predicates.py:163-179]().

Sources: [cirq-core/cirq/linalg/predicates.py:29-180]()

---

# Page: Hardware Integration

# Hardware Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cirq-aqt/cirq_aqt/__init__.py](cirq-aqt/cirq_aqt/__init__.py)
- [cirq-core/cirq/contrib/graph_device/graph_device.py](cirq-core/cirq/contrib/graph_device/graph_device.py)
- [cirq-core/cirq/contrib/graph_device/graph_device_test.py](cirq-core/cirq/contrib/graph_device/graph_device_test.py)
- [cirq-core/cirq/devices/device.py](cirq-core/cirq/devices/device.py)
- [cirq-core/cirq/devices/device_test.py](cirq-core/cirq/devices/device_test.py)
- [cirq-core/cirq/devices/named_topologies.py](cirq-core/cirq/devices/named_topologies.py)
- [cirq-core/cirq/devices/named_topologies_test.py](cirq-core/cirq/devices/named_topologies_test.py)
- [cirq-google/cirq_google/__init__.py](cirq-google/cirq_google/__init__.py)
- [cirq-google/cirq_google/devices/__init__.py](cirq-google/cirq_google/devices/__init__.py)
- [cirq-google/cirq_google/json_resolver_cache.py](cirq-google/cirq_google/json_resolver_cache.py)
- [cirq-google/cirq_google/json_test_data/cirq.google.HardcodedQubitPlacer.json](cirq-google/cirq_google/json_test_data/cirq.google.HardcodedQubitPlacer.json)
- [cirq-google/cirq_google/json_test_data/cirq.google.HardcodedQubitPlacer.repr](cirq-google/cirq_google/json_test_data/cirq.google.HardcodedQubitPlacer.repr)
- [cirq-google/cirq_google/json_test_data/spec.py](cirq-google/cirq_google/json_test_data/spec.py)
- [cirq-google/cirq_google/ops/__init__.py](cirq-google/cirq_google/ops/__init__.py)
- [cirq-google/cirq_google/workflow/__init__.py](cirq-google/cirq_google/workflow/__init__.py)
- [cirq-google/cirq_google/workflow/quantum_executable.py](cirq-google/cirq_google/workflow/quantum_executable.py)
- [cirq-google/cirq_google/workflow/quantum_executable_test.py](cirq-google/cirq_google/workflow/quantum_executable_test.py)
- [cirq-pasqal/cirq_pasqal/__init__.py](cirq-pasqal/cirq_pasqal/__init__.py)
- [cirq-pasqal/cirq_pasqal/json_resolver_cache.py](cirq-pasqal/cirq_pasqal/json_resolver_cache.py)
- [cirq-pasqal/cirq_pasqal/json_test_data/PasqalGateset.json](cirq-pasqal/cirq_pasqal/json_test_data/PasqalGateset.json)
- [cirq-pasqal/cirq_pasqal/json_test_data/PasqalGateset.repr](cirq-pasqal/cirq_pasqal/json_test_data/PasqalGateset.repr)
- [cirq-pasqal/cirq_pasqal/json_test_data/spec.py](cirq-pasqal/cirq_pasqal/json_test_data/spec.py)
- [cirq-pasqal/cirq_pasqal/pasqal_device.py](cirq-pasqal/cirq_pasqal/pasqal_device.py)
- [cirq-pasqal/cirq_pasqal/pasqal_device_test.py](cirq-pasqal/cirq_pasqal/pasqal_device_test.py)
- [cirq-web/cirq_web/__init__.py](cirq-web/cirq_web/__init__.py)
- [docs/named_topologies.ipynb](docs/named_topologies.ipynb)

</details>



This document explains how Cirq connects to quantum computing hardware through its hardware integration modules, focusing on the Engine interface for Google's Quantum Computing Service and support for other hardware providers. It covers how to submit circuits to quantum processors, monitor job execution, retrieve results, and work with processor-specific data like calibrations.

For quantum circuit representations, see [Core Circuit Representation](#2). For simulation capabilities without real hardware, see [Simulation Framework](#3).

## System Overview

Cirq-Google's hardware integration system provides the infrastructure needed to run quantum circuits on Google's quantum processors. The system consists of several key components:

```mermaid
graph TD
    subgraph "User Code Space"
        Circuit["cirq.Circuit"]
        QE["QuantumExecutable"]
    end
    
    subgraph "Engine API Space (cirq_google.engine)"
        Engine["Engine\n(Main interface)"]
        EngineProcessor["EngineProcessor\n(Processor-specific interface)"]
        EngineProgram["EngineProgram\n(Program container)"]
        EngineJob["EngineJob\n(Execution instance)"]
        Sampler["ProcessorSampler\n(cirq.Sampler implementation)"]
    end
    
    subgraph "Communication Layer"
        EngineClient["EngineClient\n(gRPC communication)"]
        Serializer["CircuitSerializer\n(Protobuf serialization)"]
    end
    
    subgraph "Hardware Execution"
        Processor["Quantum Processor\n(e.g., Sycamore)"]
        Results["Execution Results"]
    end
    
    Circuit -- "Wrapped in" --> QE
    QE -- "Submitted via" --> Engine
    Engine -- "Creates" --> EngineProgram
    Engine -- "Accesses" --> EngineProcessor
    EngineProcessor -- "Creates" --> Sampler
    EngineProgram -- "Creates" --> EngineJob
    
    EngineJob -- "Uses" --> EngineClient
    Sampler -- "Uses" --> EngineClient
    EngineClient -- "Serializes via" --> Serializer
    EngineClient -- "Communicates with" --> Processor
    Processor -- "Returns" --> Results
    Results -- "Returned to" --> EngineJob
```

Sources:
- [cirq-google/cirq_google/engine/engine.py:147-693]()
- [cirq-google/cirq_google/engine/engine_processor.py:44-440]()
- [cirq-google/cirq_google/engine/engine_program.py:31-443]()
- [cirq-google/cirq_google/engine/engine_job.py:43-596]()
- [cirq-google/cirq_google/engine/processor_sampler.py:25-134]()
- [cirq-google/cirq_google/serialization/circuit_serializer.py:38-65]()

## Google Quantum Computing Service

The `cirq_google` module provides the primary interface for Google's hardware. The `Engine` class manages the lifecycle of quantum programs, from creation to execution on specific processors like `Sycamore`.

For details, see [Google Quantum Computing Service](#4.1).

### Engine and Processors
The `Engine` class [cirq-google/cirq_google/engine/engine.py:147-177]() serves as the central hub. It allows users to:
- Retrieve an `EngineProcessor` [cirq-google/cirq_google/engine/engine_processor.py:44-88]() representing a specific hardware device.
- Obtain a `ProcessorSampler` [cirq-google/cirq_google/engine/processor_sampler.py:25-86]() which implements the standard `cirq.Sampler` interface for hardware execution.

### Workflow and Executables
For complex experiments, Cirq uses a workflow API centered around `QuantumExecutable` [cirq-google/cirq_google/workflow/quantum_executable.py:126-153](). This object bundles a `cirq.Circuit` with its measurement requirements, parameter resolvers, and metadata.

Sources:
- [cirq-google/cirq_google/__init__.py:29-47]()
- [cirq-google/cirq_google/workflow/quantum_executable.py:126-153]()

## Circuit Serialization

Before a circuit can be sent to Google's hardware, it must be serialized into a format the service understands, typically Google's internal protocol buffer (protobuf) format.

For details, see [Circuit Serialization](#4.2).

### Serializers and Deserializers
- **Protobuf Serialization**: The `CircuitSerializer` [cirq-google/cirq_google/serialization/circuit_serializer.py:38-65]() handles the conversion of Cirq circuits to the hardware-compatible protobuf format.
- **JSON Serialization**: Cirq also maintains a JSON registry for all `cirq_google` objects in `json_resolver_cache.py` [cirq-google/cirq_google/json_resolver_cache.py:32-96]() to ensure experimental setups can be persisted and shared.

Sources:
- [cirq-google/cirq_google/serialization/__init__.py:85-92]()
- [cirq-google/cirq_google/json_resolver_cache.py:32-96]()

## Google Device and Noise Models

Cirq represents physical hardware constraints using the `Device` class. For Google hardware, this is specialized into `GridDevice`.

For details, see [Google Device and Noise Models](#4.3).

### Device Representation
- **GridDevice**: Represents processors like `Sycamore` [cirq-google/cirq_google/devices/__init__.py:21-27]() where qubits are arranged in a 2D grid.
- **DeviceMetadata**: Contains information about qubit connectivity and supported gate sets [cirq-core/cirq/devices/device.py:107-139]().
- **Noise Models**: Calibration data retrieved from the `Engine` can be converted into `GoogleNoiseProperties` [cirq-google/cirq_google/devices/__init__.py:21-27]() to provide realistic simulations of the hardware's behavior.

Sources:
- [cirq-core/cirq/devices/device.py:29-60]()
- [cirq-google/cirq_google/devices/__init__.py:21-27]()

## Other Hardware Providers

Cirq is designed to be provider-agnostic, supporting several other quantum hardware vendors through dedicated modules.

For details, see [Other Hardware Providers](#4.4).

### Supported Providers
| Provider | Qubit Type | Integration Point |
| :--- | :--- | :--- |
| **Pasqal** | `ThreeDQubit`, `TwoDQubit` | `PasqalDevice` [cirq-pasqal/cirq_pasqal/pasqal_device.py:30-40]() |
| **AQT** | Ion-based | `cirq_aqt` module [cirq-aqt/cirq_aqt/__init__.py:1-20]() |
| **IonQ** | Trapped Ion | `cirq_ionq` module |

### Pasqal Integration Example
Pasqal hardware uses neutral atoms in optical tweezers. The `PasqalDevice` [cirq-pasqal/cirq_pasqal/pasqal_device.py:30-40]() enforces constraints such as the `control_radius` for multi-qubit gates in 3D space.

```mermaid
graph LR
    subgraph "Pasqal Space (cirq_pasqal)"
        PD["PasqalDevice"]
        PVD["PasqalVirtualDevice"]
        PGS["PasqalGateset"]
    end
    
    subgraph "Core Interface"
        CD["cirq.Device"]
    end
    
    PD -- "Inherits" --> CD
    PVD -- "Inherits" --> PD
    PD -- "Uses" --> PGS
```

Sources:
- [cirq-pasqal/cirq_pasqal/pasqal_device.py:30-40]()
- [cirq-pasqal/cirq_pasqal/pasqal_device.py:164-171]()
- [cirq-aqt/cirq_aqt/__init__.py:1-20]()

---

# Page: Google Quantum Computing Service

# Google Quantum Computing Service

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cirq-core/cirq/devices/superconducting_qubits_noise_properties.py](cirq-core/cirq/devices/superconducting_qubits_noise_properties.py)
- [cirq-core/cirq/testing/pytest_utils.py](cirq-core/cirq/testing/pytest_utils.py)
- [cirq-core/cirq/testing/pytest_utils_test.py](cirq-core/cirq/testing/pytest_utils_test.py)
- [cirq-core/cirq/value/product_state_test.py](cirq-core/cirq/value/product_state_test.py)
- [cirq-google/cirq_google/__init__.py](cirq-google/cirq_google/__init__.py)
- [cirq-google/cirq_google/devices/__init__.py](cirq-google/cirq_google/devices/__init__.py)
- [cirq-google/cirq_google/devices/calibrations/rainbow_2021_08_26_zphase.json](cirq-google/cirq_google/devices/calibrations/rainbow_2021_08_26_zphase.json)
- [cirq-google/cirq_google/devices/calibrations/weber_2021_04_20_zphase.json](cirq-google/cirq_google/devices/calibrations/weber_2021_04_20_zphase.json)
- [cirq-google/cirq_google/devices/google_noise_properties.py](cirq-google/cirq_google/devices/google_noise_properties.py)
- [cirq-google/cirq_google/devices/google_noise_properties_test.py](cirq-google/cirq_google/devices/google_noise_properties_test.py)
- [cirq-google/cirq_google/engine/__init__.py](cirq-google/cirq_google/engine/__init__.py)
- [cirq-google/cirq_google/engine/abstract_engine.py](cirq-google/cirq_google/engine/abstract_engine.py)
- [cirq-google/cirq_google/engine/abstract_job.py](cirq-google/cirq_google/engine/abstract_job.py)
- [cirq-google/cirq_google/engine/abstract_job_test.py](cirq-google/cirq_google/engine/abstract_job_test.py)
- [cirq-google/cirq_google/engine/abstract_local_engine.py](cirq-google/cirq_google/engine/abstract_local_engine.py)
- [cirq-google/cirq_google/engine/abstract_local_engine_test.py](cirq-google/cirq_google/engine/abstract_local_engine_test.py)
- [cirq-google/cirq_google/engine/abstract_local_job.py](cirq-google/cirq_google/engine/abstract_local_job.py)
- [cirq-google/cirq_google/engine/abstract_local_job_test.py](cirq-google/cirq_google/engine/abstract_local_job_test.py)
- [cirq-google/cirq_google/engine/abstract_local_processor.py](cirq-google/cirq_google/engine/abstract_local_processor.py)
- [cirq-google/cirq_google/engine/abstract_local_processor_test.py](cirq-google/cirq_google/engine/abstract_local_processor_test.py)
- [cirq-google/cirq_google/engine/abstract_local_program.py](cirq-google/cirq_google/engine/abstract_local_program.py)
- [cirq-google/cirq_google/engine/abstract_local_program_test.py](cirq-google/cirq_google/engine/abstract_local_program_test.py)
- [cirq-google/cirq_google/engine/abstract_processor.py](cirq-google/cirq_google/engine/abstract_processor.py)
- [cirq-google/cirq_google/engine/abstract_program.py](cirq-google/cirq_google/engine/abstract_program.py)
- [cirq-google/cirq_google/engine/calibration_to_noise_properties.py](cirq-google/cirq_google/engine/calibration_to_noise_properties.py)
- [cirq-google/cirq_google/engine/calibration_to_noise_properties_test.py](cirq-google/cirq_google/engine/calibration_to_noise_properties_test.py)
- [cirq-google/cirq_google/engine/engine.py](cirq-google/cirq_google/engine/engine.py)
- [cirq-google/cirq_google/engine/engine_client.py](cirq-google/cirq_google/engine/engine_client.py)
- [cirq-google/cirq_google/engine/engine_client_test.py](cirq-google/cirq_google/engine/engine_client_test.py)
- [cirq-google/cirq_google/engine/engine_job.py](cirq-google/cirq_google/engine/engine_job.py)
- [cirq-google/cirq_google/engine/engine_job_test.py](cirq-google/cirq_google/engine/engine_job_test.py)
- [cirq-google/cirq_google/engine/engine_processor.py](cirq-google/cirq_google/engine/engine_processor.py)
- [cirq-google/cirq_google/engine/engine_processor_test.py](cirq-google/cirq_google/engine/engine_processor_test.py)
- [cirq-google/cirq_google/engine/engine_program.py](cirq-google/cirq_google/engine/engine_program.py)
- [cirq-google/cirq_google/engine/engine_program_test.py](cirq-google/cirq_google/engine/engine_program_test.py)
- [cirq-google/cirq_google/engine/engine_test.py](cirq-google/cirq_google/engine/engine_test.py)
- [cirq-google/cirq_google/engine/engine_validator_test.py](cirq-google/cirq_google/engine/engine_validator_test.py)
- [cirq-google/cirq_google/engine/processor_config.py](cirq-google/cirq_google/engine/processor_config.py)
- [cirq-google/cirq_google/engine/processor_config_test.py](cirq-google/cirq_google/engine/processor_config_test.py)
- [cirq-google/cirq_google/engine/processor_sampler.py](cirq-google/cirq_google/engine/processor_sampler.py)
- [cirq-google/cirq_google/engine/processor_sampler_test.py](cirq-google/cirq_google/engine/processor_sampler_test.py)
- [cirq-google/cirq_google/engine/qcs_notebook.py](cirq-google/cirq_google/engine/qcs_notebook.py)
- [cirq-google/cirq_google/engine/qcs_notebook_test.py](cirq-google/cirq_google/engine/qcs_notebook_test.py)
- [cirq-google/cirq_google/engine/simulated_local_job.py](cirq-google/cirq_google/engine/simulated_local_job.py)
- [cirq-google/cirq_google/engine/simulated_local_job_test.py](cirq-google/cirq_google/engine/simulated_local_job_test.py)
- [cirq-google/cirq_google/engine/simulated_local_processor.py](cirq-google/cirq_google/engine/simulated_local_processor.py)
- [cirq-google/cirq_google/engine/simulated_local_processor_test.py](cirq-google/cirq_google/engine/simulated_local_processor_test.py)
- [cirq-google/cirq_google/engine/stream_manager.py](cirq-google/cirq_google/engine/stream_manager.py)
- [cirq-google/cirq_google/engine/stream_manager_test.py](cirq-google/cirq_google/engine/stream_manager_test.py)
- [cirq-google/cirq_google/engine/util.py](cirq-google/cirq_google/engine/util.py)
- [cirq-google/cirq_google/engine/virtual_engine_factory.py](cirq-google/cirq_google/engine/virtual_engine_factory.py)
- [cirq-google/cirq_google/engine/virtual_engine_factory_test.py](cirq-google/cirq_google/engine/virtual_engine_factory_test.py)
- [cirq-google/cirq_google/json_resolver_cache.py](cirq-google/cirq_google/json_resolver_cache.py)
- [cirq-google/cirq_google/json_test_data/cirq.google.EngineProcessorRecord.json](cirq-google/cirq_google/json_test_data/cirq.google.EngineProcessorRecord.json)
- [cirq-google/cirq_google/json_test_data/cirq.google.EngineProcessorRecord.repr](cirq-google/cirq_google/json_test_data/cirq.google.EngineProcessorRecord.repr)
- [cirq-google/cirq_google/json_test_data/cirq.google.ExecutableGroupResult.json](cirq-google/cirq_google/json_test_data/cirq.google.ExecutableGroupResult.json)
- [cirq-google/cirq_google/json_test_data/cirq.google.ExecutableGroupResult.repr](cirq-google/cirq_google/json_test_data/cirq.google.ExecutableGroupResult.repr)
- [cirq-google/cirq_google/json_test_data/cirq.google.ExecutableResult.json](cirq-google/cirq_google/json_test_data/cirq.google.ExecutableResult.json)
- [cirq-google/cirq_google/json_test_data/cirq.google.ExecutableResult.repr](cirq-google/cirq_google/json_test_data/cirq.google.ExecutableResult.repr)
- [cirq-google/cirq_google/json_test_data/cirq.google.QuantumRuntimeConfiguration.json](cirq-google/cirq_google/json_test_data/cirq.google.QuantumRuntimeConfiguration.json)
- [cirq-google/cirq_google/json_test_data/cirq.google.QuantumRuntimeConfiguration.repr](cirq-google/cirq_google/json_test_data/cirq.google.QuantumRuntimeConfiguration.repr)
- [cirq-google/cirq_google/json_test_data/cirq.google.RuntimeInfo.json](cirq-google/cirq_google/json_test_data/cirq.google.RuntimeInfo.json)
- [cirq-google/cirq_google/json_test_data/cirq.google.RuntimeInfo.repr](cirq-google/cirq_google/json_test_data/cirq.google.RuntimeInfo.repr)
- [cirq-google/cirq_google/json_test_data/cirq.google.SharedRuntimeInfo.json](cirq-google/cirq_google/json_test_data/cirq.google.SharedRuntimeInfo.json)
- [cirq-google/cirq_google/json_test_data/cirq.google.SharedRuntimeInfo.repr](cirq-google/cirq_google/json_test_data/cirq.google.SharedRuntimeInfo.repr)
- [cirq-google/cirq_google/json_test_data/cirq.google.SimulatedProcessorRecord.json](cirq-google/cirq_google/json_test_data/cirq.google.SimulatedProcessorRecord.json)
- [cirq-google/cirq_google/json_test_data/cirq.google.SimulatedProcessorRecord.repr](cirq-google/cirq_google/json_test_data/cirq.google.SimulatedProcessorRecord.repr)
- [cirq-google/cirq_google/json_test_data/spec.py](cirq-google/cirq_google/json_test_data/spec.py)
- [cirq-google/cirq_google/ops/__init__.py](cirq-google/cirq_google/ops/__init__.py)
- [cirq-google/cirq_google/workflow/__init__.py](cirq-google/cirq_google/workflow/__init__.py)
- [cirq-google/cirq_google/workflow/io.py](cirq-google/cirq_google/workflow/io.py)
- [cirq-google/cirq_google/workflow/io_test.py](cirq-google/cirq_google/workflow/io_test.py)
- [cirq-google/cirq_google/workflow/quantum_executable.py](cirq-google/cirq_google/workflow/quantum_executable.py)
- [cirq-google/cirq_google/workflow/quantum_executable_test.py](cirq-google/cirq_google/workflow/quantum_executable_test.py)
- [cirq-google/cirq_google/workflow/quantum_runtime.py](cirq-google/cirq_google/workflow/quantum_runtime.py)
- [cirq-google/cirq_google/workflow/quantum_runtime_test.py](cirq-google/cirq_google/workflow/quantum_runtime_test.py)
- [docs/google/concepts.ipynb](docs/google/concepts.ipynb)
- [docs/tutorials/google/colab.ipynb](docs/tutorials/google/colab.ipynb)
- [docs/tutorials/google/echoes.ipynb](docs/tutorials/google/echoes.ipynb)
- [docs/tutorials/google/spin_echoes.ipynb](docs/tutorials/google/spin_echoes.ipynb)
- [docs/tutorials/google/start.ipynb](docs/tutorials/google/start.ipynb)
- [docs/tutorials/google/visualizing_calibration_metrics.ipynb](docs/tutorials/google/visualizing_calibration_metrics.ipynb)

</details>



The Google Quantum Computing Service provides an interface to execute quantum circuits on Google's quantum processors or simulator backends through Cirq. This page documents how to authenticate with the service, create and submit quantum programs, run them on quantum processors, and retrieve results using the `cirq_google` package.

## System Overview

The Google Quantum Computing Service is accessed through the `Engine` class, which is the primary interface for submitting quantum circuits to Google's quantum processors [cirq-google/cirq_google/engine/engine.py:175-180](). The service is organized hierarchically:

- **Project**: A Google Cloud project containing quantum programs [cirq-google/cirq_google/engine/engine.py:186-187]().
- **Program**: A quantum circuit or collection of circuits to run [cirq-google/cirq_google/engine/engine_program.py:31-36]().
- **Job**: A specific execution of a program with particular parameters [cirq-google/cirq_google/engine/engine_job.py:52-67]().
- **Processor**: A quantum processor device that runs jobs [cirq-google/cirq_google/engine/engine_processor.py:51-57]().

### Component Architecture

The following diagram maps the logical service components to their corresponding code entities in the `cirq_google` module.

```mermaid
graph TD
    subgraph "cirq_google.engine"
        Engine["Engine Class\n(engine.py)"]
        EngineProgram["EngineProgram\n(engine_program.py)"]
        EngineJob["EngineJob\n(engine_job.py)"]
        EngineProcessor["EngineProcessor\n(engine_processor.py)"]
        
        Engine -- "create_program()" --> EngineProgram
        EngineProgram -- "run_sweep()" --> EngineJob
        Engine -- "get_processor()" --> EngineProcessor
        EngineProcessor -- "run_sweep_async()" --> EngineJob
    end
    
    subgraph "cirq_google.api.v2"
        V2Proto["v2.run_context_to_proto\n(Circuit Serialization)"]
    end
    
    subgraph "Cloud Infrastructure"
        QES["QuantumEngineServiceAsyncClient\n(engine_client.py)"]
    end
    
    Engine -- "uses" --> QES
    EngineJob -- "polls via" --> QES
```

Sources:
- [cirq-google/cirq_google/engine/engine.py:175-211]()
- [cirq-google/cirq_google/engine/engine_client.py:65-72]()
- [cirq-google/cirq_google/engine/engine_processor.py:51-57]()

## Authentication and Setup

To use the service, users must authenticate with Google Cloud Platform and have the Quantum Engine API enabled for their project [docs/tutorials/google/start.ipynb:112-127]().

### Creating an Engine Instance
The `Engine` object requires a `project_id` and an `EngineContext` [cirq-google/cirq_google/engine/engine.py:81-97](). The `EngineContext` manages the protocol version (defaulting to V2) and the underlying `EngineClient` [cirq-google/cirq_google/engine/engine.py:126-135]().

```python
import cirq_google as cg

# Create an Engine object
engine = cg.Engine(project_id='my-project-id')
```

Sources:
- [cirq-google/cirq_google/engine/engine.py:182-192]()
- [cirq-google/cirq_google/engine/engine.py:86-97]()

## Key Components

### Engine
The `Engine` class is the main entry point. It provides methods to create programs, list processors, and run circuits directly [cirq-google/cirq_google/engine/engine.py:175-211]().

### EngineProcessor
Represents a specific hardware device (e.g., Sycamore). It allows users to:
- Retrieve the `GridDevice` representation via `get_device()` [cirq-google/cirq_google/engine/engine_processor.py:252-261]().
- Access calibration data via `get_current_calibration()` [cirq-google/cirq_google/engine/engine_processor.py:296-304]().
- Obtain a `ProcessorSampler` for standard Cirq sampling workflows [cirq-google/cirq_google/engine/engine_processor.py:95-118]().

### EngineJob
A handle to a circuit execution. It tracks the `ExecutionStatus` (e.g., READY, RUNNING, SUCCESS, FAILURE) [cirq-google/cirq_google/engine/engine_job.py:41-45](). Results are retrieved as `EngineResult` objects, which extend `cirq.ResultDict` with engine-specific metadata [cirq-google/cirq_google/engine/engine_result.py:26-30]().

Sources:
- [cirq-google/cirq_google/engine/engine_processor.py:51-83]()
- [cirq-google/cirq_google/engine/engine_job.py:52-101]()
- [cirq-google/cirq_google/engine/engine_result.py:26-40]()

## Execution Workflow

The execution flow involves serializing the Cirq `Circuit` into a protocol buffer format (V2) before sending it to the Quantum Engine API.

```mermaid
sequenceDiagram
    participant U as User Code
    participant E as Engine
    participant EC as EngineClient
    participant SM as StreamManager
    participant QES as Quantum Engine Service

    U->>E: run(circuit, repetitions)
    E->>E: _serialize_program(circuit)
    Note over E: Uses CIRCUIT_SERIALIZER (v2)
    E->>EC: create_job_async(project, program, code, ...)
    EC->>QES: CreateQuantumJobRequest
    QES-->>EC: QuantumJob (Status: READY)
    EC-->>E: EngineJob
    E->>SM: get_job_results(job_id)
    Note over SM: Uses gRPC streaming if enabled
    QES-->>SM: Result Protos
    SM-->>E: EngineResult
    E-->>U: cirq.Result
```

Sources:
- [cirq-google/cirq_google/engine/engine.py:144-150]()
- [cirq-google/cirq_google/engine/engine_client.py:165-188]()
- [cirq-google/cirq_google/engine/stream_manager.py:48-65]()

## Processor Management and Samplers

### ProcessorSampler
The `ProcessorSampler` implements the `cirq.Sampler` interface, allowing Google hardware to be used interchangeably with local simulators [cirq-google/cirq_google/engine/processor_sampler.py:25-49](). It delegates the actual execution to an `EngineProcessor` [cirq-google/cirq_google/engine/processor_sampler.py:51-60]().

### Virtual Engine Factory
For testing and development, the `VirtualEngineFactory` can create simulated `Engine` instances that mimic the behavior of the cloud service using local simulators or noise models [cirq-google/cirq_google/engine/virtual_engine_factory.py:33-45]().

Sources:
- [cirq-google/cirq_google/engine/processor_sampler.py:25-60]()
- [cirq-google/cirq_google/engine/virtual_engine_factory.py:33-70]()

## QuantumExecutable Workflow

The `cirq_google.workflow` module provides a higher-level abstraction for managing complex experiments.

| Class | Purpose | Source |
| :--- | :--- | :--- |
| `QuantumExecutable` | Encapsulates a circuit, its executable specification, and repetitions. | [cirq-google/cirq_google/workflow/quantum_executable.py:29-40]() |
| `QuantumRuntimeConfiguration` | Defines where and how an executable should run (e.g., `EngineProcessorRecord`). | [cirq-google/cirq_google/workflow/quantum_runtime.py:237-250]() |
| `ExecutableResult` | Contains the execution results and `RuntimeInfo`. | [cirq-google/cirq_google/workflow/quantum_executable.py:401-410]() |
| `QubitPlacer` | Interface for mapping logical qubits to hardware qubits (e.g., `RandomDevicePlacer`). | [cirq-google/cirq_google/workflow/quantum_executable.py:186-195]() |

Sources:
- [cirq-google/cirq_google/workflow/quantum_executable.py:29-40]()
- [cirq-google/cirq_google/workflow/quantum_runtime.py:237-250]()
- [cirq-google/cirq_google/workflow/__init__.py:94-116]()

## Calibration and Noise

The service provides access to detailed calibration data, which Cirq can convert into noise models for realistic local simulation.

- `get_engine_calibration`: A helper to fetch the latest calibration for a processor [cirq-google/cirq_google/engine/engine.py:734-751]().
- `noise_properties_from_calibration`: Converts a `MetricsSnapshot` into `GoogleNoiseProperties` [cirq-google/cirq_google/engine/calibration_to_noise_properties.py:48-60]().
- `NoiseModelFromGoogleNoiseProperties`: A noise model that uses these properties to simulate hardware noise [cirq-google/cirq_google/devices/google_noise_properties.py:218-230]().

Sources:
- [cirq-google/cirq_google/engine/engine.py:734-751]()
- [cirq-google/cirq_google/engine/calibration_to_noise_properties.py:48-60]()
- [cirq-google/cirq_google/devices/google_noise_properties.py:218-230]()

---

# Page: Circuit Serialization

# Circuit Serialization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [MANIFEST.in](MANIFEST.in)
- [cirq-core/cirq/_compat.py](cirq-core/cirq/_compat.py)
- [cirq-core/cirq/_compat_test.py](cirq-core/cirq/_compat_test.py)
- [cirq-core/cirq/contrib/bayesian_network/bayesian_network_gate.py](cirq-core/cirq/contrib/bayesian_network/bayesian_network_gate.py)
- [cirq-core/cirq/contrib/json.py](cirq-core/cirq/contrib/json.py)
- [cirq-core/cirq/protocols/json_serialization.py](cirq-core/cirq/protocols/json_serialization.py)
- [cirq-core/cirq/protocols/json_serialization_test.py](cirq-core/cirq/protocols/json_serialization_test.py)
- [cirq-core/cirq/testing/_compat_test_data/__init__.py](cirq-core/cirq/testing/_compat_test_data/__init__.py)
- [cirq-core/cirq/testing/_compat_test_data/module_a/__init__.py](cirq-core/cirq/testing/_compat_test_data/module_a/__init__.py)
- [cirq-google/cirq_google/api/v1/__init__.py](cirq-google/cirq_google/api/v1/__init__.py)
- [cirq-google/cirq_google/api/v1/operations_pb2.pyi](cirq-google/cirq_google/api/v1/operations_pb2.pyi)
- [cirq-google/cirq_google/api/v1/params_pb2.pyi](cirq-google/cirq_google/api/v1/params_pb2.pyi)
- [cirq-google/cirq_google/api/v1/program_pb2.pyi](cirq-google/cirq_google/api/v1/program_pb2.pyi)
- [cirq-google/cirq_google/api/v2/batch_pb2.pyi](cirq-google/cirq_google/api/v2/batch_pb2.pyi)
- [cirq-google/cirq_google/api/v2/calibration_pb2.pyi](cirq-google/cirq_google/api/v2/calibration_pb2.pyi)
- [cirq-google/cirq_google/api/v2/metrics_pb2.pyi](cirq-google/cirq_google/api/v2/metrics_pb2.pyi)
- [cirq-google/cirq_google/api/v2/program.proto](cirq-google/cirq_google/api/v2/program.proto)
- [cirq-google/cirq_google/api/v2/program_pb2.py](cirq-google/cirq_google/api/v2/program_pb2.py)
- [cirq-google/cirq_google/api/v2/program_pb2.pyi](cirq-google/cirq_google/api/v2/program_pb2.pyi)
- [cirq-google/cirq_google/api/v2/result.proto](cirq-google/cirq_google/api/v2/result.proto)
- [cirq-google/cirq_google/api/v2/result_pb2.py](cirq-google/cirq_google/api/v2/result_pb2.py)
- [cirq-google/cirq_google/api/v2/result_pb2.pyi](cirq-google/cirq_google/api/v2/result_pb2.pyi)
- [cirq-google/cirq_google/api/v2/run_context.proto](cirq-google/cirq_google/api/v2/run_context.proto)
- [cirq-google/cirq_google/api/v2/run_context.py](cirq-google/cirq_google/api/v2/run_context.py)
- [cirq-google/cirq_google/api/v2/run_context_pb2.py](cirq-google/cirq_google/api/v2/run_context_pb2.py)
- [cirq-google/cirq_google/api/v2/run_context_pb2.pyi](cirq-google/cirq_google/api/v2/run_context_pb2.pyi)
- [cirq-google/cirq_google/api/v2/run_context_test.py](cirq-google/cirq_google/api/v2/run_context_test.py)
- [cirq-google/cirq_google/api/v2/sweeps.py](cirq-google/cirq_google/api/v2/sweeps.py)
- [cirq-google/cirq_google/api/v2/sweeps_test.py](cirq-google/cirq_google/api/v2/sweeps_test.py)
- [cirq-google/cirq_google/cloud/quantum/__init__.py](cirq-google/cirq_google/cloud/quantum/__init__.py)
- [cirq-google/cirq_google/cloud/quantum_v1alpha1/__init__.py](cirq-google/cirq_google/cloud/quantum_v1alpha1/__init__.py)
- [cirq-google/cirq_google/cloud/quantum_v1alpha1/gapic_metadata.json](cirq-google/cirq_google/cloud/quantum_v1alpha1/gapic_metadata.json)
- [cirq-google/cirq_google/cloud/quantum_v1alpha1/services/quantum_engine_service/async_client.py](cirq-google/cirq_google/cloud/quantum_v1alpha1/services/quantum_engine_service/async_client.py)
- [cirq-google/cirq_google/cloud/quantum_v1alpha1/services/quantum_engine_service/client.py](cirq-google/cirq_google/cloud/quantum_v1alpha1/services/quantum_engine_service/client.py)
- [cirq-google/cirq_google/cloud/quantum_v1alpha1/services/quantum_engine_service/pagers.py](cirq-google/cirq_google/cloud/quantum_v1alpha1/services/quantum_engine_service/pagers.py)
- [cirq-google/cirq_google/cloud/quantum_v1alpha1/services/quantum_engine_service/transports/__init__.py](cirq-google/cirq_google/cloud/quantum_v1alpha1/services/quantum_engine_service/transports/__init__.py)
- [cirq-google/cirq_google/cloud/quantum_v1alpha1/services/quantum_engine_service/transports/base.py](cirq-google/cirq_google/cloud/quantum_v1alpha1/services/quantum_engine_service/transports/base.py)
- [cirq-google/cirq_google/cloud/quantum_v1alpha1/services/quantum_engine_service/transports/grpc.py](cirq-google/cirq_google/cloud/quantum_v1alpha1/services/quantum_engine_service/transports/grpc.py)
- [cirq-google/cirq_google/cloud/quantum_v1alpha1/services/quantum_engine_service/transports/grpc_asyncio.py](cirq-google/cirq_google/cloud/quantum_v1alpha1/services/quantum_engine_service/transports/grpc_asyncio.py)
- [cirq-google/cirq_google/cloud/quantum_v1alpha1/types/__init__.py](cirq-google/cirq_google/cloud/quantum_v1alpha1/types/__init__.py)
- [cirq-google/cirq_google/cloud/quantum_v1alpha1/types/engine.py](cirq-google/cirq_google/cloud/quantum_v1alpha1/types/engine.py)
- [cirq-google/cirq_google/cloud/quantum_v1alpha1/types/quantum.py](cirq-google/cirq_google/cloud/quantum_v1alpha1/types/quantum.py)
- [cirq-google/cirq_google/engine/engine_validator.py](cirq-google/cirq_google/engine/engine_validator.py)
- [cirq-google/cirq_google/serialization/arg_func_langs.py](cirq-google/cirq_google/serialization/arg_func_langs.py)
- [cirq-google/cirq_google/serialization/arg_func_langs_test.py](cirq-google/cirq_google/serialization/arg_func_langs_test.py)
- [cirq-google/cirq_google/serialization/circuit_serializer.py](cirq-google/cirq_google/serialization/circuit_serializer.py)
- [cirq-google/cirq_google/serialization/circuit_serializer_test.py](cirq-google/cirq_google/serialization/circuit_serializer_test.py)
- [cirq-google/cirq_google/serialization/op_deserializer.py](cirq-google/cirq_google/serialization/op_deserializer.py)
- [cirq-google/cirq_google/serialization/op_deserializer_test.py](cirq-google/cirq_google/serialization/op_deserializer_test.py)
- [cirq-google/cirq_google/serialization/op_serializer.py](cirq-google/cirq_google/serialization/op_serializer.py)
- [cirq-google/cirq_google/serialization/op_serializer_test.py](cirq-google/cirq_google/serialization/op_serializer_test.py)
- [dev_tools/cloned_env_test.py](dev_tools/cloned_env_test.py)
- [dev_tools/requirements/deps/packaging.txt](dev_tools/requirements/deps/packaging.txt)
- [dev_tools/requirements/deps/pytest.txt](dev_tools/requirements/deps/pytest.txt)

</details>



Circuit serialization in Cirq is the process of converting quantum circuit objects to a format that can be transmitted to quantum hardware or stored persistently. This page covers the serialization and deserialization of Cirq circuits to and from Google's Protocol Buffer (protobuf) format, which is used primarily when interacting with Google's quantum hardware.

## Overview

Circuit serialization is a key component of the hardware integration system in Cirq. It provides the bridge between Cirq's Python-based circuit representation and the platform-specific formats required by quantum hardware devices.

```mermaid
graph TD
    subgraph "Cirq Python Environment"
        Circuit["cirq.Circuit"]
        Serialized["v2.program_pb2.Program"]
    end
    
    subgraph "Google Quantum Service"
        QuantumProcessor["Quantum Processor"]
    end
    
    Circuit -->|"CircuitSerializer.serialize()"| Serialized
    Serialized -->|"Submit to Engine API"| QuantumProcessor
    QuantumProcessor -->|"Results as proto"| ResultsProto["v2.result_pb2.Result"]
    ResultsProto -->|"Deserialization"| Results["cirq.Result"]
```

Sources:
- [cirq-google/cirq_google/serialization/circuit_serializer.py:65-73]()
- [cirq-google/cirq_google/api/v2/program.proto:13-37]()

## Protocol Buffer Structure

Serialization uses a structured Protocol Buffer schema defined in `program.proto`. The `Program` message acts as the top-level container, holding the circuit definition and a shared constants table.

```mermaid
classDiagram
    class Program {
        +Language language
        +Circuit circuit
        +Constant[] constants
        +KeyedCircuit[] keyed_circuits
    }
    
    class Circuit {
        +SchedulingStrategy scheduling_strategy
        +Moment[] moments
        +int32[] moment_indices
        +int32[] tag_indices
    }
    
    class Moment {
        +Operation[] operations
        +CircuitOperation[] circuit_operations
        +int32[] operation_indices
        +int32[] tag_indices
    }
    
    class Constant {
        +string string_value
        +Circuit circuit_value
        +Qubit qubit
        +Moment moment_value
        +Operation operation_value
        +Tag tag_value
    }

    Program "1" *-- "1" Circuit
    Program "1" *-- "many" Constant
    Circuit "1" *-- "many" Moment
    Moment "1" *-- "many" Operation
```

Sources:
- [cirq-google/cirq_google/api/v2/program.proto:13-61]()
- [cirq-google/cirq_google/api/v2/program_pb2.pyi:29-137]()

## CircuitSerializer

The primary class responsible for circuit serialization is `CircuitSerializer` [cirq-google/cirq_google/serialization/circuit_serializer.py:65](). It inherits from a base `Serializer` class and implements the logic to traverse a `cirq.Circuit` and populate a `v2.program_pb2.Program` proto.

Key methods include:
- `serialize()`: Converts a `cirq.AbstractCircuit` into a `Program` proto [cirq-google/cirq_google/serialization/circuit_serializer.py:99-123]().
- `serialize_multi_program()`: Serializes multiple circuits into the `keyed_circuits` field for batch processing [cirq-google/cirq_google/serialization/circuit_serializer.py:125-170]().
- `deserialize()`: Reconstructs a `cirq.Circuit` from a `Program` proto [cirq-google/cirq_google/serialization/circuit_serializer.py:442-473]().

Sources:
- [cirq-google/cirq_google/serialization/circuit_serializer.py:65-170]()

## Constants Table Optimization

A key feature of the v2.5 serialization format (`_SERIALIZER_NAME = 'v2_5'`) is the constants table. This table provides efficient storage by deduplicating repeated elements.

Instead of embedding full qubit or operation definitions inside every moment, the serializer adds unique elements to the `constants` list and uses integer indices to refer to them [cirq-google/cirq_google/serialization/circuit_serializer.py:69-73]().

| Element Type | Protobuf Field | Use Case |
| :--- | :--- | :--- |
| **Qubit** | `qubit` | Standard `GridQubit` indices [cirq-google/cirq_google/api/v2/program.proto:49-50](). |
| **Moment** | `moment_value` | Repeated patterns of gates [cirq-google/cirq_google/api/v2/program.proto:52-53](). |
| **Operation** | `operation_value` | Identical operations appearing multiple times [cirq-google/cirq_google/api/v2/program.proto:55-56](). |
| **Circuit** | `circuit_value` | Subcircuits used in `CircuitOperation` [cirq-google/cirq_google/api/v2/program.proto:46-47](). |

Sources:
- [cirq-google/cirq_google/api/v2/program.proto:41-61]()
- [cirq-google/cirq_google/serialization/circuit_serializer.py:114-122]()

## Serialization Data Flow

The flow of data from a Python object to a Protobuf message involves mapping Cirq gate types to their corresponding proto messages.

```mermaid
graph LR
    subgraph "Python Objects"
        XGate["cirq.XPowGate"]
        FSim["cirq.FSimGate"]
        Sym["sympy.Symbol('theta')"]
    end

    subgraph "Mapping Logic"
        CS["CircuitSerializer"]
        AF["arg_func_langs"]
    end

    subgraph "Protobuf Message"
        XProto["v2.XPowGate"]
        FProto["v2.FSimGate"]
        FloatArg["v2.FloatArg"]
    end

    XGate --> CS --> XProto
    FSim --> CS --> FProto
    Sym --> AF --> FloatArg
```

Sources:
- [cirq-google/cirq_google/serialization/circuit_serializer.py:175-320]()
- [cirq-google/cirq_google/serialization/arg_func_langs.py:72-100]()

## JSON Serialization

In addition to Protobuf serialization for hardware, Cirq supports a general-purpose JSON serialization system. This is primarily used for local storage and sharing circuits between Python environments.

### Key Components
- **`SupportsJSON`**: A protocol for objects that define a `_json_dict_` method [cirq-core/cirq/protocols/json_serialization.py:101-113]().
- **Resolvers**: Functions that map a `cirq_type` string back to a Python class during deserialization [cirq-core/cirq/protocols/json_serialization.py:37-40]().
- **`DEFAULT_RESOLVERS`**: A registry of resolvers for all standard Cirq types [cirq-core/cirq/protocols/json_serialization.py:59-76]().

### JSON Structure
Serialized JSON objects include a `cirq_type` key which identifies the class. For example, a `LineQubit` is serialized as:
```json
{
  "cirq_type": "LineQubit",
  "x": 12
}
```

Sources:
- [cirq-core/cirq/protocols/json_serialization.py:101-180]()
- [cirq-core/cirq/protocols/json_serialization_test.py:102-110]()

## Parameter and Sweep Serialization

When running parameter sweeps, the parameters themselves must be serialized. This is handled in `cirq_google.api.v2.sweeps`.

- **`sweep_to_proto()`**: Converts a `cirq.Sweep` into a `run_context_pb2.Sweep` [cirq-google/cirq_google/api/v2/sweeps.py:105-127]().
- **`FloatArg`**: A protobuf message that can represent a literal float, a symbol string, or a complex function (e.g., addition of symbols) [cirq-google/cirq_google/api/v2/program.proto:168-174]().

Sources:
- [cirq-google/cirq_google/api/v2/sweeps.py:105-167]()
- [cirq-google/cirq_google/api/v2/program.proto:168-174]()

---

# Page: Google Device and Noise Models

# Google Device and Noise Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cirq-core/cirq/devices/__init__.py](cirq-core/cirq/devices/__init__.py)
- [cirq-core/cirq/devices/grid_device_metadata.py](cirq-core/cirq/devices/grid_device_metadata.py)
- [cirq-core/cirq/devices/grid_device_metadata_test.py](cirq-core/cirq/devices/grid_device_metadata_test.py)
- [cirq-core/cirq/devices/superconducting_qubits_noise_properties.py](cirq-core/cirq/devices/superconducting_qubits_noise_properties.py)
- [cirq-core/cirq/protocols/json_test_data/GridDeviceMetadata.json](cirq-core/cirq/protocols/json_test_data/GridDeviceMetadata.json)
- [cirq-core/cirq/protocols/json_test_data/GridDeviceMetadata.repr](cirq-core/cirq/protocols/json_test_data/GridDeviceMetadata.repr)
- [cirq-google/cirq_google/api/v2/device.proto](cirq-google/cirq_google/api/v2/device.proto)
- [cirq-google/cirq_google/api/v2/device_pb2.py](cirq-google/cirq_google/api/v2/device_pb2.py)
- [cirq-google/cirq_google/api/v2/device_pb2.pyi](cirq-google/cirq_google/api/v2/device_pb2.pyi)
- [cirq-google/cirq_google/devices/calibrations/rainbow_2021_08_26_zphase.json](cirq-google/cirq_google/devices/calibrations/rainbow_2021_08_26_zphase.json)
- [cirq-google/cirq_google/devices/calibrations/weber_2021_04_20_zphase.json](cirq-google/cirq_google/devices/calibrations/weber_2021_04_20_zphase.json)
- [cirq-google/cirq_google/devices/google_noise_properties.py](cirq-google/cirq_google/devices/google_noise_properties.py)
- [cirq-google/cirq_google/devices/google_noise_properties_test.py](cirq-google/cirq_google/devices/google_noise_properties_test.py)
- [cirq-google/cirq_google/devices/grid_device.py](cirq-google/cirq_google/devices/grid_device.py)
- [cirq-google/cirq_google/devices/grid_device_test.py](cirq-google/cirq_google/devices/grid_device_test.py)
- [cirq-google/cirq_google/devices/known_devices.py](cirq-google/cirq_google/devices/known_devices.py)
- [cirq-google/cirq_google/devices/known_devices_test.py](cirq-google/cirq_google/devices/known_devices_test.py)
- [cirq-google/cirq_google/engine/__init__.py](cirq-google/cirq_google/engine/__init__.py)
- [cirq-google/cirq_google/engine/abstract_engine.py](cirq-google/cirq_google/engine/abstract_engine.py)
- [cirq-google/cirq_google/engine/abstract_local_engine.py](cirq-google/cirq_google/engine/abstract_local_engine.py)
- [cirq-google/cirq_google/engine/calibration_to_noise_properties.py](cirq-google/cirq_google/engine/calibration_to_noise_properties.py)
- [cirq-google/cirq_google/engine/calibration_to_noise_properties_test.py](cirq-google/cirq_google/engine/calibration_to_noise_properties_test.py)
- [cirq-google/cirq_google/engine/engine_validator_test.py](cirq-google/cirq_google/engine/engine_validator_test.py)
- [cirq-google/cirq_google/engine/util.py](cirq-google/cirq_google/engine/util.py)
- [cirq-google/cirq_google/engine/virtual_engine_factory.py](cirq-google/cirq_google/engine/virtual_engine_factory.py)
- [cirq-google/cirq_google/engine/virtual_engine_factory_test.py](cirq-google/cirq_google/engine/virtual_engine_factory_test.py)
- [cirq-google/cirq_google/json_test_data/cirq.google.GridDevice.json](cirq-google/cirq_google/json_test_data/cirq.google.GridDevice.json)
- [cirq-google/cirq_google/json_test_data/cirq.google.GridDevice.repr](cirq-google/cirq_google/json_test_data/cirq.google.GridDevice.repr)
- [cirq-google/cirq_google/line/placement/anneal.py](cirq-google/cirq_google/line/placement/anneal.py)
- [cirq-google/cirq_google/line/placement/chip.py](cirq-google/cirq_google/line/placement/chip.py)
- [cirq-google/cirq_google/line/placement/greedy.py](cirq-google/cirq_google/line/placement/greedy.py)
- [cirq-ionq/cirq_ionq/ionq_exceptions.py](cirq-ionq/cirq_ionq/ionq_exceptions.py)
- [cirq-ionq/cirq_ionq/json_test_data/spec.py](cirq-ionq/cirq_ionq/json_test_data/spec.py)
- [cirq-ionq/cirq_ionq/results.py](cirq-ionq/cirq_ionq/results.py)
- [cirq-ionq/cirq_ionq/results_test.py](cirq-ionq/cirq_ionq/results_test.py)
- [examples/deutsch.py](examples/deutsch.py)

</details>



Google quantum processors are represented in Cirq primarily through the `GridDevice` class. This representation encapsulates the physical topology (qubits and their couplings), the supported gateset, and timing information. Furthermore, Cirq provides tools to transform raw calibration data from these devices into realistic noise models for simulation.

## GridDevice Representation

The `GridDevice` class is the standard representation for Google's hardware [cirq-google/cirq_google/devices/grid_device.py:15-16](). It inherits from `cirq.Device` and uses `GridDeviceMetadata` to store the underlying hardware specifications [cirq-core/cirq/devices/grid_device_metadata.py:43-44]().

### Key Components
*   **Topology**: Defined by a set of `GridQubit`s and their bidirectional couplings (pairs) [cirq-core/cirq/devices/grid_device_metadata.py:48-51]().
*   **Gateset**: A `cirq.Gateset` object that defines which operations are valid on the device [cirq-core/cirq/devices/grid_device_metadata.py:164-166]().
*   **Gate Durations**: A mapping from `GateFamily` to `cirq.Duration`, specifying the execution time for each supported operation [cirq-core/cirq/devices/grid_device_metadata.py:174-175]().
*   **Compilation Targets**: A list of `CompilationTargetGateset` objects used by transformers to compile circuits for the device (e.g., `SycamoreTargetGateset`) [cirq-google/cirq_google/devices/grid_device.py:61-68]().

### Known Devices
Cirq includes pre-defined instances for famous Google processors:
*   **Sycamore**: The 88-coupling grid used in the 2019 "Quantum Supremacy" experiment [cirq-google/cirq_google/devices/known_devices.py:177-178]().
*   **Sycamore23**: A 32-coupling subset of the Sycamore grid [cirq-google/cirq_google/devices/known_devices.py:195-197]().

### Data Flow: Specification to Entity
The following diagram illustrates how Google hardware definitions are mapped from protocol buffers into Cirq Python entities.

**Hardware Specification Mapping**
```mermaid
graph TD
    subgraph "Protocol Buffer (v2.device_pb2)"
        spec["DeviceSpecification"]
        v_gates["valid_gates (GateSpecification)"]
        v_qubits["valid_qubits (string)"]
        v_targets["valid_targets (TargetSet)"]
    end

    subgraph "Cirq Entity Space"
        GD["GridDevice"]
        GDM["GridDeviceMetadata"]
        GS["cirq.Gateset"]
        GQ["cirq.GridQubit"]
        DUR["cirq.Duration"]
    end

    spec --> GD
    v_qubits -- "qubit_from_proto_id" --> GQ
    v_gates -- "gate_duration_picos" --> DUR
    v_gates -- "oneof gate" --> GS
    v_targets -- "SYMMETRIC" --> GDM
    
    GQ --> GDM
    GS --> GDM
    DUR --> GDM
    GDM --> GD
```
Sources: [cirq-google/cirq_google/api/v2/device.proto:13-40](), [cirq-google/cirq_google/devices/grid_device.py:100-111](), [cirq-core/cirq/devices/grid_device_metadata.py:46-54]()

## Device Specifications (Protobuf)

Google devices are described externally using the `DeviceSpecification` protocol buffer [cirq-google/cirq_google/api/v2/device.proto:13](). This format allows the Google Quantum Computing Service to communicate hardware constraints to the client.

| Protobuf Field | Cirq Mapping | Description |
| :--- | :--- | :--- |
| `valid_gates` | `cirq.Gateset` | List of `GateSpecification` messages including durations [cirq-google/cirq_google/api/v2/device.proto:44-70](). |
| `valid_qubits` | `List[GridQubit]` | Qubit IDs in `<int>_<int>` format [cirq-google/cirq_google/api/v2/device.proto:25-28](). |
| `valid_targets` | `qubit_pairs` | Defines connectivity; `SYMMETRIC` ordering implies bidirectional coupling [cirq-google/cirq_google/api/v2/device.proto:164-170](). |
| `qubit_attributes` | `Metadata` | Dictionary of hardware-specific properties per qubit [cirq-google/cirq_google/api/v2/device.proto:39](). |

Sources: [cirq-google/cirq_google/api/v2/device.proto:13-40](), [cirq-google/cirq_google/api/v2/device_pb2.pyi:28-114]()

## Calibration and Noise Models

Cirq can generate high-fidelity noise models by combining a `GridDevice` with hardware calibration data. This is facilitated by the `VirtualEngineFactory` and `NoiseProperties` systems.

### Calibration Data
Calibration data is encapsulated in the `Calibration` class, which stores metrics such as:
*   `single_qubit_rb_pauli_error_per_gate` [cirq-google/cirq_google/engine/virtual_engine_factory.py:72]().
*   `two_qubit_sycamore_gate_xeb_pauli_error_per_cycle` [cirq-google/cirq_google/engine/virtual_engine_factory.py:77]().
*   `single_qubit_idle_t1_micros` [cirq-google/cirq_google/engine/virtual_engine_factory.py:92]().

### Noise Model Generation
The function `noise_properties_from_calibration` converts raw metrics into a `GoogleNoiseProperties` object [cirq-google/cirq_google/engine/virtual_engine_factory.py:136-138](). This object is then used to create a `NoiseModelFromGoogleNoiseProperties` for use in simulators like `cirq.DensityMatrixSimulator`.

**Calibration to Noise Model Data Flow**
```mermaid
graph LR
    subgraph "Data Sources"
        CAL["Calibration (JSON/Proto)"]
        SPEC["DeviceSpecification"]
        ZPH["Z-Phase Data"]
    end

    subgraph "Transformation Logic"
        NPC["noise_properties_from_calibration"]
        VEC["VirtualEngineFactory"]
    end

    subgraph "Noise Entities"
        GNP["GoogleNoiseProperties"]
        NM["NoiseModel"]
    end

    CAL --> NPC
    SPEC -- "gate_times_ns" --> NPC
    ZPH --> NPC
    NPC --> GNP
    GNP -- "applied to" --> NM
    VEC -- "load_device_noise_properties" --> GNP
```
Sources: [cirq-google/cirq_google/engine/virtual_engine_factory.py:116-139](), [cirq-google/cirq_google/engine/calibration_to_noise_properties.py:51-53]()

### Virtual Engine Factory
The `virtual_engine_factory` provides utility functions to instantiate simulated environments that mimic specific Google processors (e.g., "Rainbow" or "Weber") using median calibration data stored within Cirq [cirq-google/cirq_google/engine/virtual_engine_factory.py:141-145]().

Key functions include:
*   `load_device_noise_properties(processor_id)`: Combines calibration, gate times, and Z-phase data [cirq-google/cirq_google/engine/virtual_engine_factory.py:116]().
*   `create_device_from_processor_id(processor_id)`: Returns a `GridDevice` for a known Google chip [cirq-google/cirq_google/engine/virtual_engine_factory.py:65-66]().
*   `load_median_device_calibration(processor_id)`: Retrieves representative calibration snapshots [cirq-google/cirq_google/engine/virtual_engine_factory.py:141]().

Sources: [cirq-google/cirq_google/engine/virtual_engine_factory.py:44-113](), [cirq-google/cirq_google/engine/virtual_engine_factory_test.py:78-95]()

---

# Page: Other Hardware Providers

# Other Hardware Providers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cirq-aqt/cirq_aqt/__init__.py](cirq-aqt/cirq_aqt/__init__.py)
- [cirq-aqt/cirq_aqt/aqt_device.py](cirq-aqt/cirq_aqt/aqt_device.py)
- [cirq-aqt/cirq_aqt/aqt_device_metadata.py](cirq-aqt/cirq_aqt/aqt_device_metadata.py)
- [cirq-aqt/cirq_aqt/aqt_device_metadata_test.py](cirq-aqt/cirq_aqt/aqt_device_metadata_test.py)
- [cirq-aqt/cirq_aqt/aqt_device_test.py](cirq-aqt/cirq_aqt/aqt_device_test.py)
- [cirq-aqt/cirq_aqt/aqt_sampler.py](cirq-aqt/cirq_aqt/aqt_sampler.py)
- [cirq-aqt/cirq_aqt/aqt_simulator_test.py](cirq-aqt/cirq_aqt/aqt_simulator_test.py)
- [cirq-aqt/cirq_aqt/aqt_target_gateset.py](cirq-aqt/cirq_aqt/aqt_target_gateset.py)
- [cirq-aqt/cirq_aqt/aqt_target_gateset_test.py](cirq-aqt/cirq_aqt/aqt_target_gateset_test.py)
- [cirq-aqt/cirq_aqt/json_resolver_cache.py](cirq-aqt/cirq_aqt/json_resolver_cache.py)
- [cirq-core/cirq/contrib/circuitdag/circuit_dag_test.py](cirq-core/cirq/contrib/circuitdag/circuit_dag_test.py)
- [cirq-core/cirq/contrib/graph_device/graph_device.py](cirq-core/cirq/contrib/graph_device/graph_device.py)
- [cirq-core/cirq/contrib/graph_device/graph_device_test.py](cirq-core/cirq/contrib/graph_device/graph_device_test.py)
- [cirq-core/cirq/devices/device.py](cirq-core/cirq/devices/device.py)
- [cirq-core/cirq/devices/device_test.py](cirq-core/cirq/devices/device_test.py)
- [cirq-core/cirq/transformers/heuristic_decompositions/two_qubit_gate_tabulation_test.py](cirq-core/cirq/transformers/heuristic_decompositions/two_qubit_gate_tabulation_test.py)
- [cirq-google/cirq_google/transformers/target_gatesets/sycamore_gateset.py](cirq-google/cirq_google/transformers/target_gatesets/sycamore_gateset.py)
- [cirq-google/cirq_google/transformers/target_gatesets/sycamore_gateset_test.py](cirq-google/cirq_google/transformers/target_gatesets/sycamore_gateset_test.py)
- [cirq-ionq/cirq_ionq/__init__.py](cirq-ionq/cirq_ionq/__init__.py)
- [cirq-ionq/cirq_ionq/ionq_client.py](cirq-ionq/cirq_ionq/ionq_client.py)
- [cirq-ionq/cirq_ionq/ionq_client_test.py](cirq-ionq/cirq_ionq/ionq_client_test.py)
- [cirq-ionq/cirq_ionq/ionq_devices.py](cirq-ionq/cirq_ionq/ionq_devices.py)
- [cirq-ionq/cirq_ionq/ionq_devices_test.py](cirq-ionq/cirq_ionq/ionq_devices_test.py)
- [cirq-ionq/cirq_ionq/ionq_gateset.py](cirq-ionq/cirq_ionq/ionq_gateset.py)
- [cirq-ionq/cirq_ionq/ionq_gateset_test.py](cirq-ionq/cirq_ionq/ionq_gateset_test.py)
- [cirq-ionq/cirq_ionq/ionq_native_gates.py](cirq-ionq/cirq_ionq/ionq_native_gates.py)
- [cirq-ionq/cirq_ionq/ionq_native_gates_test.py](cirq-ionq/cirq_ionq/ionq_native_gates_test.py)
- [cirq-ionq/cirq_ionq/job.py](cirq-ionq/cirq_ionq/job.py)
- [cirq-ionq/cirq_ionq/job_test.py](cirq-ionq/cirq_ionq/job_test.py)
- [cirq-ionq/cirq_ionq/json_resolver_cache.py](cirq-ionq/cirq_ionq/json_resolver_cache.py)
- [cirq-ionq/cirq_ionq/json_test_data/IonQTargetGateset.json](cirq-ionq/cirq_ionq/json_test_data/IonQTargetGateset.json)
- [cirq-ionq/cirq_ionq/json_test_data/IonQTargetGateset.repr](cirq-ionq/cirq_ionq/json_test_data/IonQTargetGateset.repr)
- [cirq-ionq/cirq_ionq/json_test_data/MSGate.json](cirq-ionq/cirq_ionq/json_test_data/MSGate.json)
- [cirq-ionq/cirq_ionq/json_test_data/MSGate.repr](cirq-ionq/cirq_ionq/json_test_data/MSGate.repr)
- [cirq-ionq/cirq_ionq/sampler.py](cirq-ionq/cirq_ionq/sampler.py)
- [cirq-ionq/cirq_ionq/sampler_test.py](cirq-ionq/cirq_ionq/sampler_test.py)
- [cirq-ionq/cirq_ionq/serializer.py](cirq-ionq/cirq_ionq/serializer.py)
- [cirq-ionq/cirq_ionq/serializer_test.py](cirq-ionq/cirq_ionq/serializer_test.py)
- [cirq-ionq/cirq_ionq/service.py](cirq-ionq/cirq_ionq/service.py)
- [cirq-ionq/cirq_ionq/service_test.py](cirq-ionq/cirq_ionq/service_test.py)
- [cirq-pasqal/cirq_pasqal/__init__.py](cirq-pasqal/cirq_pasqal/__init__.py)
- [cirq-pasqal/cirq_pasqal/json_resolver_cache.py](cirq-pasqal/cirq_pasqal/json_resolver_cache.py)
- [cirq-pasqal/cirq_pasqal/json_test_data/PasqalGateset.json](cirq-pasqal/cirq_pasqal/json_test_data/PasqalGateset.json)
- [cirq-pasqal/cirq_pasqal/json_test_data/PasqalGateset.repr](cirq-pasqal/cirq_pasqal/json_test_data/PasqalGateset.repr)
- [cirq-pasqal/cirq_pasqal/json_test_data/spec.py](cirq-pasqal/cirq_pasqal/json_test_data/spec.py)
- [cirq-pasqal/cirq_pasqal/pasqal_device.py](cirq-pasqal/cirq_pasqal/pasqal_device.py)
- [cirq-pasqal/cirq_pasqal/pasqal_device_test.py](cirq-pasqal/cirq_pasqal/pasqal_device_test.py)
- [cirq-pasqal/cirq_pasqal/pasqal_gateset.py](cirq-pasqal/cirq_pasqal/pasqal_gateset.py)
- [cirq-pasqal/cirq_pasqal/pasqal_gateset_test.py](cirq-pasqal/cirq_pasqal/pasqal_gateset_test.py)
- [cirq-web/cirq_web/__init__.py](cirq-web/cirq_web/__init__.py)
- [dev_tools/output_capture.py](dev_tools/output_capture.py)
- [dev_tools/snippets_test.py](dev_tools/snippets_test.py)
- [docs/build/circuits.ipynb](docs/build/circuits.ipynb)
- [docs/build/gates.ipynb](docs/build/gates.ipynb)
- [docs/experiments/fourier_checking.ipynb](docs/experiments/fourier_checking.ipynb)
- [docs/experiments/fourier_checking.tst](docs/experiments/fourier_checking.tst)
- [docs/experiments/hidden_linear_function.ipynb](docs/experiments/hidden_linear_function.ipynb)
- [docs/experiments/quantum_walks.ipynb](docs/experiments/quantum_walks.ipynb)
- [docs/experiments/textbook_algorithms.ipynb](docs/experiments/textbook_algorithms.ipynb)
- [docs/hardware/aqt/access.md](docs/hardware/aqt/access.md)
- [docs/hardware/ionq/access.md](docs/hardware/ionq/access.md)
- [docs/hardware/ionq/calibrations.md](docs/hardware/ionq/calibrations.md)
- [docs/hardware/ionq/circuits.md](docs/hardware/ionq/circuits.md)
- [docs/hardware/ionq/jobs.md](docs/hardware/ionq/jobs.md)
- [docs/hardware/ionq/service.md](docs/hardware/ionq/service.md)
- [docs/hardware/pasqal/getting_started.ipynb](docs/hardware/pasqal/getting_started.ipynb)
- [docs/hardware/pasqal/sampler.md](docs/hardware/pasqal/sampler.md)
- [docs/noise/qcvv/isolated_xeb.ipynb](docs/noise/qcvv/isolated_xeb.ipynb)
- [docs/simulate/params.ipynb](docs/simulate/params.ipynb)
- [docs/start/best_practices.md](docs/start/best_practices.md)

</details>



Cirq provides first-class support for several non-Google quantum hardware providers, including **IonQ**, **Pasqal**, and **AQT (Alpine Quantum Technologies)**. Each integration includes specialized device models that enforce hardware-specific constraints (such as connectivity and gate sets), native gate definitions, and service clients for remote job submission.

## IonQ Integration

The IonQ integration allows users to run circuits on IonQ's trapped-ion quantum computers or their cloud-based simulators.

### Service and Client Architecture
The primary interface for IonQ is the `cirq_ionq.Service` class [cirq-ionq/cirq_ionq/service.py:1](), which uses an internal `_IonQClient` [cirq-ionq/cirq_ionq/ionq_client.py:55]() to communicate with the IonQ API.

| Class | Role |
| :--- | :--- |
| `Service` | High-level interface for creating, listing, and retrieving jobs [cirq-ionq/cirq_ionq/service.py:1](). |
| `_IonQClient` | Handles authenticated REST requests, retries, and API versioning (`v0.4`) [cirq-ionq/cirq_ionq/ionq_client.py:55-70](). |
| `IonQJob` | Represents a remote execution task and provides methods to poll status and fetch results [cirq-ionq/cirq_ionq/job.py:1](). |
| `Serializer` | Converts Cirq circuits into the JSON format required by IonQ [cirq-ionq/cirq_ionq/serializer.py:1](). |

### Native Gates
IonQ hardware utilizes a specific set of native gates optimized for trapped ions [cirq-ionq/cirq_ionq/ionq_native_gates.py:14]():
*   **`GPIGate`**: A single-qubit $\pi$-pulse with a phase $\phi$ [cirq-ionq/cirq_ionq/ionq_native_gates.py:31]().
*   **`GPI2Gate`**: A single-qubit $\pi/2$-pulse [cirq-ionq/cirq_ionq/ionq_native_gates.py:106]().
*   **`MSGate`**: The Mølmer-Sørensen entangling gate [cirq-ionq/cirq_ionq/ionq_native_gates.py:183]().

### IonQ Data Flow
The following diagram illustrates how a `cirq.Circuit` is processed and sent to IonQ hardware.

**IonQ Execution Pipeline**
```mermaid
graph TD
    subgraph "Local Environment"
        CIR["cirq.Circuit"] --> SER["cirq_ionq.Serializer"]
        SER --> SP["SerializedProgram"]
        SVC["cirq_ionq.Service"] --> CLIENT["_IonQClient"]
        SP --> SVC
    end
    
    subgraph "IonQ API Space"
        CLIENT -- "POST /jobs" --> JOBS["IonQ Job Queue"]
        JOBS --> QPU["IonQ Hardware / Simulator"]
    end
    
    QPU --> RES["JSON Results"]
    RES --> CLIENT
    CLIENT --> JOB_OBJ["cirq_ionq.IonQJob"]
```
Sources: [cirq-ionq/cirq_ionq/ionq_client.py:112-141](), [cirq-ionq/cirq_ionq/service.py:166-182](), [cirq-ionq/cirq_ionq/serializer.py:110-130]().

---

## Pasqal Integration

Pasqal provides neutral-atom quantum processors where qubits are trapped in optical lattices. Cirq supports Pasqal through specialized qubit types and device models that handle 3D topology.

### Qubits and Topology
Unlike standard grid qubits, Pasqal qubits can be positioned in arbitrary 2D or 3D configurations:
*   **`ThreeDQubit`**: A qubit with $(x, y, z)$ coordinates [cirq-pasqal/cirq_pasqal/pasqal_device.py:26]().
*   **`TwoDQubit`**: A specialized `ThreeDQubit` confined to the $z=0$ plane [cirq-pasqal/cirq_pasqal/pasqal_device.py:26]().

### Device Models
*   **`PasqalDevice`**: A generic device enforcing basic Pasqal constraints [cirq-pasqal/cirq_pasqal/pasqal_device.py:30]().
*   **`PasqalVirtualDevice`**: Enforces physical constraints like the **Control Radius** [cirq-pasqal/cirq_pasqal/pasqal_device.py:164](). Two-qubit gates (like `CZ`) are only valid if the distance between qubits is less than or equal to the `control_radius` [cirq-pasqal/cirq_pasqal/pasqal_device.py:179-182]().

**Pasqal Entity Mapping**
```mermaid
graph LR
    subgraph "Natural Language Space"
        LATTICE["Qubit Lattice"]
        RADIUS["Interaction Limit"]
        GATESET["Pasqal Gate Set"]
    end

    subgraph "Code Entity Space"
        LATTICE --> T3D["cirq_pasqal.ThreeDQubit"]
        RADIUS --> PVD["PasqalVirtualDevice.control_radius"]
        GATESET --> PGS["cirq_pasqal.PasqalGateset"]
    end
    
    PVD --> VAL["validate_operation()"]
```
Sources: [cirq-pasqal/cirq_pasqal/pasqal_device.py:164-192](), [cirq-pasqal/cirq_pasqal/pasqal_gateset.py:1]().

---

## AQT (Alpine Quantum Technologies) Integration

AQT provides ion-trap quantum computing resources. The Cirq integration includes a dedicated simulator and noise model.

### Hardware Constraints
The AQT device is based on a linear string of calcium ions [cirq-aqt/cirq_aqt/aqt_device.py:17](). Its native gate set includes:
*   **`XXPowGate`**: (Mapped as `MS` in AQT API) [cirq-aqt/cirq_aqt/aqt_device.py:47]().
*   **`ZPowGate`**: (Mapped as `RZ`) [cirq-aqt/cirq_aqt/aqt_device.py:48]().
*   **`PhasedXPowGate`**: (Mapped as `R`) [cirq-aqt/cirq_aqt/aqt_device.py:49]().

### Simulation and Noise
The `AQTSimulator` [cirq-aqt/cirq_aqt/aqt_device.py:165]() supports both ideal and noisy simulations. The `AQTNoiseModel` [cirq-aqt/cirq_aqt/aqt_device.py:85]() implements:
1.  **Depolarizing Noise**: Gate-dependent strength [cirq-aqt/cirq_aqt/aqt_device.py:97]().
2.  **Crosstalk**: Models unintended interactions between neighboring qubits in the ion chain [cirq-aqt/cirq_aqt/aqt_device.py:98]().

**AQT System Architecture**
```mermaid
graph TD
    subgraph "AQT Module"
        SIM["AQTSimulator"]
        NM["AQTNoiseModel"]
        META["AQTDeviceMetadata"]
    end

    subgraph "Operation Mapping"
        XX["cirq.XXPowGate"] -- "OperationString.MS" --> AQT_MS["AQT RXX"]
        PHX["cirq.PhasedXPowGate"] -- "OperationString.R" --> AQT_R["AQT R"]
    end

    SIM --> NM
    NM --> XTAL["get_crosstalk_operation()"]
```
Sources: [cirq-aqt/cirq_aqt/aqt_device.py:43-57](), [cirq-aqt/cirq_aqt/aqt_device.py:85-117](), [cirq-aqt/cirq_aqt/aqt_device.py:119-162]().

## Comparison of Provider Devices

| Provider | Primary Device Class | Qubit Type | Connectivity |
| :--- | :--- | :--- | :--- |
| **IonQ** | `IonQAPIDevice` [cirq-ionq/cirq_ionq/ionq_devices.py:24]() | `LineQubit` | All-to-all [cirq-ionq/cirq_ionq/ionq_devices.py:57]() |
| **Pasqal** | `PasqalVirtualDevice` [cirq-pasqal/cirq_pasqal/pasqal_device.py:164]() | `ThreeDQubit` | Distance-based (Control Radius) [cirq-pasqal/cirq_pasqal/pasqal_device.py:179]() |
| **AQT** | `AQTSimulator` [cirq-aqt/cirq_aqt/aqt_device.py:165]() | `LineQubit` | Linear chain with crosstalk [cirq-aqt/cirq_aqt/aqt_device.py:17, 98]() |

Sources: [cirq-ionq/cirq_ionq/ionq_devices.py:24-59](), [cirq-pasqal/cirq_pasqal/pasqal_device.py:164-192](), [cirq-aqt/cirq_aqt/aqt_device.py:15-25]().

---

# Page: Circuit Transformers and Optimization

# Circuit Transformers and Optimization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cirq-core/cirq/transformers/_connected_component.py](cirq-core/cirq/transformers/_connected_component.py)
- [cirq-core/cirq/transformers/_connected_component_test.py](cirq-core/cirq/transformers/_connected_component_test.py)
- [cirq-core/cirq/transformers/align.py](cirq-core/cirq/transformers/align.py)
- [cirq-core/cirq/transformers/align_test.py](cirq-core/cirq/transformers/align_test.py)
- [cirq-core/cirq/transformers/drop_negligible_operations.py](cirq-core/cirq/transformers/drop_negligible_operations.py)
- [cirq-core/cirq/transformers/drop_negligible_operations_test.py](cirq-core/cirq/transformers/drop_negligible_operations_test.py)
- [cirq-core/cirq/transformers/merge_single_qubit_gates.py](cirq-core/cirq/transformers/merge_single_qubit_gates.py)
- [cirq-core/cirq/transformers/merge_single_qubit_gates_test.py](cirq-core/cirq/transformers/merge_single_qubit_gates_test.py)
- [cirq-core/cirq/transformers/optimize_for_target_gateset.py](cirq-core/cirq/transformers/optimize_for_target_gateset.py)
- [cirq-core/cirq/transformers/optimize_for_target_gateset_test.py](cirq-core/cirq/transformers/optimize_for_target_gateset_test.py)
- [cirq-core/cirq/transformers/stratify.py](cirq-core/cirq/transformers/stratify.py)
- [cirq-core/cirq/transformers/stratify_test.py](cirq-core/cirq/transformers/stratify_test.py)
- [cirq-core/cirq/transformers/synchronize_terminal_measurements.py](cirq-core/cirq/transformers/synchronize_terminal_measurements.py)
- [cirq-core/cirq/transformers/synchronize_terminal_measurements_test.py](cirq-core/cirq/transformers/synchronize_terminal_measurements_test.py)
- [cirq-core/cirq/transformers/tag_transformers.py](cirq-core/cirq/transformers/tag_transformers.py)
- [cirq-core/cirq/transformers/tag_transformers_test.py](cirq-core/cirq/transformers/tag_transformers_test.py)
- [cirq-core/cirq/transformers/target_gatesets/__init__.py](cirq-core/cirq/transformers/target_gatesets/__init__.py)
- [cirq-core/cirq/transformers/target_gatesets/compilation_target_gateset.py](cirq-core/cirq/transformers/target_gatesets/compilation_target_gateset.py)
- [cirq-core/cirq/transformers/target_gatesets/compilation_target_gateset_test.py](cirq-core/cirq/transformers/target_gatesets/compilation_target_gateset_test.py)
- [cirq-core/cirq/transformers/transformer_api.py](cirq-core/cirq/transformers/transformer_api.py)
- [cirq-core/cirq/transformers/transformer_api_test.py](cirq-core/cirq/transformers/transformer_api_test.py)
- [cirq-core/cirq/transformers/transformer_primitives.py](cirq-core/cirq/transformers/transformer_primitives.py)
- [cirq-core/cirq/transformers/transformer_primitives_test.py](cirq-core/cirq/transformers/transformer_primitives_test.py)

</details>



Cirq provides a robust system for manipulating quantum circuits through a unified transformer API. This system allows for high-level circuit optimizations, mapping to hardware-specific gate sets, and topological rearrangements while maintaining a consistent interface for logging and recursive sub-circuit processing.

### Transformer Infrastructure

The core of Cirq's transformation system is built around the `cirq.TRANSFORMER` protocol and the `TransformerContext` [cirq-core/cirq/transformers/transformer_api.py:15-100](). Transformers are functions decorated with `@transformer_api.transformer` that take an `AbstractCircuit` and return a modified `Circuit` [cirq-core/cirq/transformers/transformer_api.py:41-45]().

#### Key Components:
- **TransformerContext**: Stores configuration for transformations, such as `tags_to_ignore` (to prevent modification of specific operations) and the `deep` flag (to determine if transformations should recurse into `CircuitOperation` sub-circuits) [cirq-core/cirq/transformers/transformer_api.py:29-100]().
- **TransformerLogger**: Provides a standardized way to record the state of a circuit before and after each transformation stage, supporting nested logs for hierarchical optimizations [cirq-core/cirq/transformers/transformer_api.py:80-151]().
- **Transformer Primitives**: Low-level utilities like `map_moments`, `map_operations`, and `merge_moments` that handle the boilerplate of iterating through circuits and rebuilding them while preserving structure [cirq-core/cirq/transformers/transformer_primitives.py:89-175]().

#### Transformation Flow
The following diagram illustrates how a circuit moves through the transformer API infrastructure:

**Circuit Transformation Pipeline**
```mermaid
graph TD
    Input["cirq.AbstractCircuit"] --> Context["cirq.TransformerContext"]
    Context --> Decorator["@transformer_api.transformer"]
    subgraph "Transformer Logic"
        Decorator --> Logger["cirq.TransformerLogger"]
        Logger --> Primitive["transformer_primitives.map_operations"]
        Primitive --> Logic["Custom Rewrite Logic"]
    end
    Logic --> Output["cirq.Circuit"]
    
    style Input stroke-dasharray: 5 5
    style Output stroke-width: 2px
```
Sources: [cirq-core/cirq/transformers/transformer_api.py:15-151](), [cirq-core/cirq/transformers/transformer_primitives.py:89-175]()

---

### Common Optimization Passes

Cirq includes several built-in transformers for standard circuit cleanup and optimization:

| Transformer | Purpose | File Reference |
| :--- | :--- | :--- |
| `merge_single_qubit_gates_to_phxz` | Consolidates adjacent single-qubit rotations into a single `PhasedXZGate`. | [cirq-core/cirq/transformers/merge_single_qubit_gates.py:78-111]() |
| `drop_negligible_operations` | Removes gates with a `trace_distance_bound` below a specified tolerance (`atol`). | [cirq-core/cirq/transformers/drop_negligible_operations.py:29-63]() |
| `align_left` / `align_right` | Shifts operations as far as possible to the start or end of the circuit to minimize depth or manage idle time. | [cirq-core/cirq/transformers/align.py:30-84]() |
| `stratified_circuit` | Rearranges operations so that only specific categories of gates (e.g., all `CZ` gates) appear in the same moments. | [cirq-core/cirq/transformers/stratify.py:42-96]() |

**Entity Association: Optimization Classes**
```mermaid
graph LR
    subgraph "Code Entities"
        MSQG["merge_single_qubit_gates.py"]
        DNO["drop_negligible_operations.py"]
        STRAT["stratify.py"]
        ALIGN["align.py"]
    end

    subgraph "Optimization Categories"
        GateMerging["Gate Merging"] --- MSQG
        Cleanup["Circuit Cleanup"] --- DNO
        MomentStructure["Moment Stratification"] --- STRAT
        Timing["Gate Alignment"] --- ALIGN
    end
```
Sources: [cirq-core/cirq/transformers/merge_single_qubit_gates.py:15-111](), [cirq-core/cirq/transformers/stratify.py:15-45](), [cirq-core/cirq/transformers/align.py:15-30]()

---

### Target Gateset Compilation

The `CompilationTargetGateset` class defines the interface for compiling arbitrary circuits into hardware-native gate sets [cirq-core/cirq/transformers/target_gatesets/compilation_target_gateset.py:78-112](). 

A gateset implementation must provide:
1. **num_qubits**: The maximum width of supported gates [cirq-core/cirq/transformers/target_gatesets/compilation_target_gateset.py:117-120]().
2. **decompose_to_target_gateset**: Logic to rewrite a non-native operation into native gates [cirq-core/cirq/transformers/target_gatesets/compilation_target_gateset.py:122-132]().
3. **preprocess_transformers**: A list of optimizations (like `merge_k_qubit_unitaries`) to run before decomposition [cirq-core/cirq/transformers/target_gatesets/compilation_target_gateset.py:159-165]().

For details on the specific mathematical techniques used during compilation, see [Analytical Decompositions](#5.1).

---

### Routing and Placement

When targeting physical hardware with limited connectivity, Cirq uses routing transformers to insert `SWAP` gates or use bridge operations. This process involves:
- **Qubit Placement**: Mapping logical qubits to physical `GridQubit` locations.
- **Routing**: Using algorithms like `RouteCQC` to ensure all two-qubit operations satisfy the device topology.

For details, see [Circuit Routing and Qubit Placement](#5.2).

---

### Child Pages
* [Analytical Decompositions](#5.1) — Exact mathematical gate synthesis and Shannon decompositions.
* [Circuit Routing and Qubit Placement](#5.2) — Mapping logical circuits to physical hardware topologies.

---

# Page: Analytical Decompositions

# Analytical Decompositions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cirq-core/cirq/__init__.py](cirq-core/cirq/__init__.py)
- [cirq-core/cirq/contrib/paulistring/optimize_test.py](cirq-core/cirq/contrib/paulistring/optimize_test.py)
- [cirq-core/cirq/json_resolver_cache.py](cirq-core/cirq/json_resolver_cache.py)
- [cirq-core/cirq/ops/__init__.py](cirq-core/cirq/ops/__init__.py)
- [cirq-core/cirq/protocols/__init__.py](cirq-core/cirq/protocols/__init__.py)
- [cirq-core/cirq/protocols/json_test_data/CZTargetGateset.json](cirq-core/cirq/protocols/json_test_data/CZTargetGateset.json)
- [cirq-core/cirq/protocols/json_test_data/CZTargetGateset.repr](cirq-core/cirq/protocols/json_test_data/CZTargetGateset.repr)
- [cirq-core/cirq/protocols/json_test_data/SqrtIswapTargetGateset.json](cirq-core/cirq/protocols/json_test_data/SqrtIswapTargetGateset.json)
- [cirq-core/cirq/protocols/json_test_data/SqrtIswapTargetGateset.repr](cirq-core/cirq/protocols/json_test_data/SqrtIswapTargetGateset.repr)
- [cirq-core/cirq/protocols/json_test_data/spec.py](cirq-core/cirq/protocols/json_test_data/spec.py)
- [cirq-core/cirq/testing/random_circuit_test.py](cirq-core/cirq/testing/random_circuit_test.py)
- [cirq-core/cirq/transformers/__init__.py](cirq-core/cirq/transformers/__init__.py)
- [cirq-core/cirq/transformers/analytical_decompositions/__init__.py](cirq-core/cirq/transformers/analytical_decompositions/__init__.py)
- [cirq-core/cirq/transformers/analytical_decompositions/pauli_string_decomposition.py](cirq-core/cirq/transformers/analytical_decompositions/pauli_string_decomposition.py)
- [cirq-core/cirq/transformers/analytical_decompositions/pauli_string_decomposition_test.py](cirq-core/cirq/transformers/analytical_decompositions/pauli_string_decomposition_test.py)
- [cirq-core/cirq/transformers/analytical_decompositions/quantum_shannon_decomposition.py](cirq-core/cirq/transformers/analytical_decompositions/quantum_shannon_decomposition.py)
- [cirq-core/cirq/transformers/analytical_decompositions/quantum_shannon_decomposition_test.py](cirq-core/cirq/transformers/analytical_decompositions/quantum_shannon_decomposition_test.py)
- [cirq-core/cirq/transformers/analytical_decompositions/three_qubit_decomposition.py](cirq-core/cirq/transformers/analytical_decompositions/three_qubit_decomposition.py)
- [cirq-core/cirq/transformers/analytical_decompositions/three_qubit_decomposition_test.py](cirq-core/cirq/transformers/analytical_decompositions/three_qubit_decomposition_test.py)
- [cirq-core/cirq/transformers/analytical_decompositions/two_qubit_state_preparation.py](cirq-core/cirq/transformers/analytical_decompositions/two_qubit_state_preparation.py)
- [cirq-core/cirq/transformers/analytical_decompositions/two_qubit_state_preparation_test.py](cirq-core/cirq/transformers/analytical_decompositions/two_qubit_state_preparation_test.py)
- [cirq-core/cirq/transformers/analytical_decompositions/two_qubit_to_cz.py](cirq-core/cirq/transformers/analytical_decompositions/two_qubit_to_cz.py)
- [cirq-core/cirq/transformers/analytical_decompositions/two_qubit_to_cz_test.py](cirq-core/cirq/transformers/analytical_decompositions/two_qubit_to_cz_test.py)
- [cirq-core/cirq/transformers/analytical_decompositions/two_qubit_to_fsim.py](cirq-core/cirq/transformers/analytical_decompositions/two_qubit_to_fsim.py)
- [cirq-core/cirq/transformers/analytical_decompositions/two_qubit_to_fsim_test.py](cirq-core/cirq/transformers/analytical_decompositions/two_qubit_to_fsim_test.py)
- [cirq-core/cirq/transformers/analytical_decompositions/two_qubit_to_sqrt_iswap.py](cirq-core/cirq/transformers/analytical_decompositions/two_qubit_to_sqrt_iswap.py)
- [cirq-core/cirq/transformers/analytical_decompositions/two_qubit_to_sqrt_iswap_test.py](cirq-core/cirq/transformers/analytical_decompositions/two_qubit_to_sqrt_iswap_test.py)
- [cirq-core/cirq/transformers/insertion_sort.py](cirq-core/cirq/transformers/insertion_sort.py)
- [cirq-core/cirq/transformers/insertion_sort_test.py](cirq-core/cirq/transformers/insertion_sort_test.py)
- [cirq-core/cirq/transformers/target_gatesets/cz_gateset.py](cirq-core/cirq/transformers/target_gatesets/cz_gateset.py)
- [cirq-core/cirq/transformers/target_gatesets/cz_gateset_test.py](cirq-core/cirq/transformers/target_gatesets/cz_gateset_test.py)
- [cirq-core/cirq/transformers/target_gatesets/sqrt_iswap_gateset.py](cirq-core/cirq/transformers/target_gatesets/sqrt_iswap_gateset.py)
- [cirq-core/cirq/transformers/target_gatesets/sqrt_iswap_gateset_test.py](cirq-core/cirq/transformers/target_gatesets/sqrt_iswap_gateset_test.py)

</details>



Analytical decompositions in Cirq provide exact mathematical methods for synthesizing quantum gates and unitaries into specific target hardware gate sets. Unlike heuristic search methods, these algorithms leverage the algebraic structure of quantum operators (such as the KAK decomposition or Cosine-Sine decomposition) to produce circuits with guaranteed depth bounds.

## Two-Qubit Gate Synthesis

Cirq provides several specialized functions to decompose arbitrary $4 \times 4$ unitary matrices into two-qubit interactions supported by common hardware backends (Google, IonQ, etc.).

### CZ and CNOT Synthesis
The most fundamental decomposition target is the `cirq.CZ` gate. The implementation primarily uses the KAK decomposition to reduce a two-qubit unitary into at most three CZ gates.

*   **`two_qubit_matrix_to_cz_operations`**: Decomposes a $4 \times 4$ matrix into a sequence of single-qubit rotations and CZ gates [cirq-core/cirq/transformers/analytical_decompositions/two_qubit_to_cz.py:53-86]().
*   **`two_qubit_matrix_to_diagonal_and_cz_operations`**: A variation that extracts a diagonal matrix $D$ such that $V = Circuit(ops) \times D$. This is useful for phase-tracking optimizations [cirq-core/cirq/transformers/analytical_decompositions/two_qubit_to_cz.py:89-138]().

### FSim and iSWAP Synthesis
For architectures using Fermionic Simulation (`FSimGate`) or `sqrt-iSWAP` as native primitives, Cirq offers specialized synthesis routines.

*   **`decompose_two_qubit_interaction_into_four_fsim_gates`**: Decomposes a two-qubit operation into exactly four `FSimGate` instances plus single-qubit gates [cirq-core/cirq/transformers/analytical_decompositions/two_qubit_to_fsim.py:107-112]().
*   **`two_qubit_matrix_to_sqrt_iswap_operations`**: Synthesizes unitaries into the `sqrt-iSWAP` basis [cirq-core/cirq/transformers/analytical_decompositions/__init__.py:61-64]().

### Mølmer-Sørensen (IonQ)
For trapped-ion systems, Cirq provides:
*   **`two_qubit_matrix_to_ion_operations`**: Decomposes two-qubit unitaries into the native $XX$ interaction (MS gate) [cirq-core/cirq/transformers/analytical_decompositions/__init__.py:57-59]().

### Data Flow: Matrix to Operations
The following diagram illustrates the flow from a raw NumPy unitary matrix to a Cirq operation tree using analytical transformers.

**Matrix Synthesis Workflow**
```mermaid
graph TD
    Matrix["np.ndarray (4x4)"] --> KAK["cirq.linalg.kak_decomposition"]
    KAK --> Dispatcher{"Target Gateset?"}
    Dispatcher -- "CZ/CNOT" --> CZ_Synth["two_qubit_matrix_to_cz_operations"]
    Dispatcher -- "FSim" --> FSim_Synth["decompose_two_qubit_interaction_into_four_fsim_gates"]
    Dispatcher -- "Ion/MS" --> MS_Synth["two_qubit_matrix_to_ion_operations"]
    
    CZ_Synth --> Clean["cleanup_operations (Eject Z/PhasedPauli)"]
    FSim_Synth --> Clean
    MS_Synth --> Clean
    
    Clean --> OpTree["List[cirq.Operation]"]
```
Sources: [cirq-core/cirq/transformers/analytical_decompositions/two_qubit_to_cz.py:79-86](), [cirq-core/cirq/transformers/analytical_decompositions/two_qubit_to_fsim.py:107-112]().

---

## Quantum Shannon Decomposition (QSD)

The Quantum Shannon Decomposition is a recursive algorithm used to decompose arbitrary $n$-qubit unitaries ($2^n \times 2^n$ matrices) into a sequence of one- and two-qubit gates.

*   **Implementation**: `quantum_shannon_decomposition` [cirq-core/cirq/transformers/analytical_decompositions/quantum_shannon_decomposition.py:50-150]().
*   **Mechanism**: It uses the Cosine-Sine decomposition (CSD) via `scipy.linalg.cossin` to recursively split the $n$-qubit operator into multiplexed $R_y$ and $R_z$ rotations and $(n-1)$-qubit unitaries [cirq-core/cirq/transformers/analytical_decompositions/quantum_shannon_decomposition.py:192-195]().
*   **Base Case**: When the recursion reaches 2 qubits, it defaults to the CZ-based synthesis described above [cirq-core/cirq/transformers/analytical_decompositions/quantum_shannon_decomposition.py:99-102]().

**QSD Recursion Structure**
```mermaid
graph TD
    Start["quantum_shannon_decomposition(U)"] --> Check{"n == 2?"}
    Check -- "Yes" --> Base["_single_qubit_decomposition"]
    Check -- "No" --> Recurse["_recursive_decomposition"]
    Recurse --> CSD["scipy.linalg.cossin"]
    CSD --> Demux["_msb_demuxer"]
    Demux --> MuxCS["_multiplexed_cossin"]
    MuxCS --> Gray["_nth_gray (Gray Code Sequencing)"]
    Gray --> Next["(n-1) Qubit Decomposition"]
```
Sources: [cirq-core/cirq/transformers/analytical_decompositions/quantum_shannon_decomposition.py:50-150](), [cirq-core/cirq/transformers/analytical_decompositions/quantum_shannon_decomposition_test.py:24-31]().

---

## Single-Qubit Decompositions

Cirq provides high-performance utilities to convert $2 \times 2$ matrices into sequences of native single-qubit gates.

| Function | Target Gate(s) | Source |
| :--- | :--- | :--- |
| `single_qubit_matrix_to_phxz` | `PhasedXZGate` | [cirq-core/cirq/transformers/analytical_decompositions/single_qubit_decompositions.py:40]() |
| `single_qubit_matrix_to_pauli_rotations` | `Rx`, `Ry`, `Rz` | [cirq-core/cirq/transformers/analytical_decompositions/single_qubit_decompositions.py:38]() |
| `single_qubit_op_to_framed_phase_form` | $U = Z^a X^b Z^c$ | [cirq-core/cirq/transformers/analytical_decompositions/single_qubit_decompositions.py:41]() |

---

## Pauli String Decomposition

The `unitary_to_pauli_string` function performs an analytical expansion of a unitary matrix into a `cirq.PauliString` or a linear combination of Pauli operators.

*   **Function**: `unitary_to_pauli_string(u, atol=1e-8)` [cirq-core/cirq/transformers/analytical_decompositions/pauli_string_decomposition.py:76-78]().
*   **Logic**: It projects the input matrix onto the Pauli basis using the Hilbert-Schmidt inner product to determine the coefficients of the expansion.

---

## Multi-Controlled Gate Decompositions

Analytical methods are provided to break down complex controlled operations into basic gates.

*   **`decompose_multi_controlled_x`**: Decomposes a `NOT` gate with $n$ controls into `CCNOT` and `CNOT` gates, optionally using ancilla qubits for reduced depth [cirq-core/cirq/transformers/analytical_decompositions/controlled_gate_decomposition.py:22-22]().
*   **`decompose_multi_controlled_rotation`**: Decomposes multi-controlled $R_x$, $R_y$, or $R_z$ gates [cirq-core/cirq/transformers/analytical_decompositions/controlled_gate_decomposition.py:23-23]().

Sources: [cirq-core/cirq/transformers/analytical_decompositions/__init__.py:21-24]().

---

## Summary Table of Key Entities

| Code Entity | Purpose | File Path |
| :--- | :--- | :--- |
| `kak_decomposition` | Basis for most 2-qubit analytical synthesis | [cirq-core/cirq/linalg/decompositions.py]() |
| `quantum_shannon_decomposition` | Arbitrary $n$-qubit synthesis | [cirq-core/cirq/transformers/analytical_decompositions/quantum_shannon_decomposition.py]() |
| `two_qubit_matrix_to_cz_operations` | Standard Google-style synthesis | [cirq-core/cirq/transformers/analytical_decompositions/two_qubit_to_cz.py]() |
| `single_qubit_matrix_to_phxz` | Canonical 1-qubit decomposition | [cirq-core/cirq/transformers/analytical_decompositions/single_qubit_decompositions.py]() |

Sources: [cirq-core/cirq/transformers/__init__.py:17-42](), [cirq-core/cirq/json_resolver_cache.py:105-170]().

---

# Page: Circuit Routing and Qubit Placement

# Circuit Routing and Qubit Placement

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [benchmarks/dynamical_decoupling_perf.py](benchmarks/dynamical_decoupling_perf.py)
- [benchmarks/phased_x_z_gate_perf.py](benchmarks/phased_x_z_gate_perf.py)
- [cirq-core/cirq/ops/phased_x_gate.py](cirq-core/cirq/ops/phased_x_gate.py)
- [cirq-core/cirq/ops/phased_x_gate_test.py](cirq-core/cirq/ops/phased_x_gate_test.py)
- [cirq-core/cirq/ops/phased_x_z_gate.py](cirq-core/cirq/ops/phased_x_z_gate.py)
- [cirq-core/cirq/ops/phased_x_z_gate_test.py](cirq-core/cirq/ops/phased_x_z_gate_test.py)
- [cirq-core/cirq/transformers/dynamical_decoupling.py](cirq-core/cirq/transformers/dynamical_decoupling.py)
- [cirq-core/cirq/transformers/dynamical_decoupling_test.py](cirq-core/cirq/transformers/dynamical_decoupling_test.py)
- [cirq-core/cirq/transformers/routing/__init__.py](cirq-core/cirq/transformers/routing/__init__.py)
- [cirq-core/cirq/transformers/routing/initial_mapper.py](cirq-core/cirq/transformers/routing/initial_mapper.py)
- [cirq-core/cirq/transformers/routing/mapping_manager.py](cirq-core/cirq/transformers/routing/mapping_manager.py)
- [cirq-core/cirq/transformers/routing/mapping_manager_test.py](cirq-core/cirq/transformers/routing/mapping_manager_test.py)
- [cirq-core/cirq/transformers/routing/route_circuit_cqc.py](cirq-core/cirq/transformers/routing/route_circuit_cqc.py)
- [cirq-core/cirq/transformers/routing/route_circuit_cqc_test.py](cirq-core/cirq/transformers/routing/route_circuit_cqc_test.py)
- [cirq-core/cirq/transformers/routing/visualize_routed_circuit.py](cirq-core/cirq/transformers/routing/visualize_routed_circuit.py)
- [cirq-google/cirq_google/engine/runtime_estimator.py](cirq-google/cirq_google/engine/runtime_estimator.py)
- [cirq-google/cirq_google/engine/runtime_estimator_test.py](cirq-google/cirq_google/engine/runtime_estimator_test.py)
- [docs/build/classical_control.ipynb](docs/build/classical_control.ipynb)
- [docs/google/qubit-placement.ipynb](docs/google/qubit-placement.ipynb)
- [docs/hardware/devices.ipynb](docs/hardware/devices.ipynb)
- [docs/hardware/ionq/getting_started.ipynb](docs/hardware/ionq/getting_started.ipynb)
- [docs/noise/heatmaps.ipynb](docs/noise/heatmaps.ipynb)
- [docs/simulate/simulation.ipynb](docs/simulate/simulation.ipynb)
- [docs/start/start.ipynb](docs/start/start.ipynb)
- [docs/transform/custom_transformers.ipynb](docs/transform/custom_transformers.ipynb)
- [docs/transform/routing_transformer.ipynb](docs/transform/routing_transformer.ipynb)
- [docs/transform/transformers.ipynb](docs/transform/transformers.ipynb)

</details>



In order to execute a quantum circuit on hardware, logical qubits must be mapped to physical qubits. Because hardware devices often have limited connectivity, a circuit's two-qubit operations may involve logical qubits that are not adjacent on the device. Cirq provides a suite of tools and transformers to solve this "Routing" problem by placing qubits and inserting `cirq.SWAP` gates to satisfy hardware constraints [docs/transform/routing_transformer.ipynb:63-63]().

## Routing Architecture

The routing process in Cirq is primarily handled by the `RouteCQC` transformer. It utilizes a `MappingManager` to track the state of the logical-to-physical mapping and applies heuristic search strategies to minimize the overhead of inserted swaps [cirq-core/cirq/transformers/routing/route_circuit_cqc.py:61-61]().

### The Routing Pipeline
The following diagram illustrates the flow of a circuit through the routing system:

**Circuit Routing Data Flow**
```mermaid
graph TD
    subgraph "Input Space"
        Circuit["cirq.Circuit (Logical)"]
        DeviceGraph["nx.Graph (Hardware Topology)"]
    end

    subgraph "RouteCQC Implementation"
        Timesteps["_compute_timesteps()"]
        InitialMapper["cirq.AbstractInitialMapper"]
        MapMan["mapping_manager.MappingManager"]
        Heuristic["_rank_swaps()"]
    end

    Circuit --> Timesteps
    DeviceGraph --> MapMan
    Timesteps --> InitialMapper
    InitialMapper --> MapMan
    MapMan --> Heuristic
    Heuristic --> RoutedCircuit["cirq.Circuit (Physical)"]

    style MapMan stroke-dasharray: 5 5
```
Sources: [cirq-core/cirq/transformers/routing/route_circuit_cqc.py:61-105](), [cirq-core/cirq/transformers/routing/mapping_manager.py:29-39]()

## MappingManager

The `MappingManager` is the core state machine for routing. It translates between logical and physical qubit representations using integer indexing for performance, avoiding repeated hashing of qubit objects in hot-paths [cirq-core/cirq/transformers/routing/mapping_manager.py:32-35]().

### Key Responsibilities
- **Distance Calculation**: Uses Floyd-Warshall pre-computed distances to find the shortest path between physical qubits on the `device_graph` [cirq-core/cirq/transformers/routing/mapping_manager.py:82-85]().
- **State Updates**: Provides `apply_swap(lq1, lq2)` to update the internal mapping when a swap gate is inserted [cirq-core/cirq/transformers/routing/mapping_manager.py:177-177]().
- **Directed Graph Support**: For directed hardware (like unidirectional CNOTs), it maintains both directed and undirected distance matrices, as SWAP gates are logically symmetric [cirq-core/cirq/transformers/routing/mapping_manager.py:86-92]().

Sources: [cirq-core/cirq/transformers/routing/mapping_manager.py:1-200]()

## RouteCQC Algorithm

The `RouteCQC` class (Circuit Qubit Compiler) implements a heuristic algorithm based on arXiv:1902.08091 [cirq-core/cirq/transformers/routing/route_circuit_cqc.py:15-15]().

### Algorithm Steps
1. **Timestep Partitioning**: The circuit is divided into "timesteps"—maximal sets of two-qubit operations acting on disjoint qubits [cirq-core/cirq/transformers/routing/route_circuit_cqc.py:66-69]().
2. **Initial Placement**: Qubits are placed using an `InitialMapper`. By default, `cirq.LineInitialMapper` is used [cirq-core/cirq/transformers/routing/route_circuit_cqc.py:71-72]().
3. **Swap Selection**: For non-executable gates in a timestep, candidate swaps are ranked using a **lookahead cost function** that evaluates the distance between qubits in future timesteps [cirq-core/cirq/transformers/routing/route_circuit_cqc.py:79-82]().
4. **Decomposition**: If the graph is directed, inserted SWAPs are decomposed into a directional-aware sequence (the "Hadamard trick"): `CNOT - H⊗H - CNOT - H⊗H - CNOT` [cirq-core/cirq/transformers/routing/route_circuit_cqc.py:88-91]().

**Code Entity Association**
```mermaid
classDiagram
    class RouteCQC {
        +device_graph: nx.Graph
        +route_circuit(circuit, lookahead_radius)
    }
    class MappingManager {
        +_logical_to_physical: np.ndarray
        +dist_on_device(lq1, lq2)
        +apply_swap(lq1, lq2)
    }
    class AbstractInitialMapper {
        <<interface>>
        +initial_mapping(circuit)
    }
    class LineInitialMapper {
        +initial_mapping(circuit)
    }

    RouteCQC ..> MappingManager : uses
    RouteCQC ..> AbstractInitialMapper : uses
    AbstractInitialMapper <|-- LineInitialMapper
```
Sources: [cirq-core/cirq/transformers/routing/route_circuit_cqc.py:61-167](), [cirq-core/cirq/transformers/routing/mapping_manager.py:29-41]()

## Qubit Placement Strategies

Placement is the first step of routing. Cirq provides several `AbstractInitialMapper` implementations:
- **LineInitialMapper**: Maps qubits based on their linear order in the circuit, which is effective for circuits with heavy nearest-neighbor interactions [cirq-core/cirq/transformers/routing/route_circuit_cqc.py:138-139]().
- **HardCodedInitialMapper**: Allows the user to specify a fixed starting dictionary of logical to physical qubits [cirq-core/cirq/transformers/routing/route_circuit_cqc_test.py:33-33]().

## Dynamical Decoupling

While not strictly routing, `add_dynamical_decoupling` is a transformer that acts on idle qubits after placement and routing to mitigate decoherence [cirq-core/cirq/transformers/dynamical_decoupling.py:15-15](). It inserts sequences like `X-Y-X-Y` or `X-X` during idle periods [cirq-core/cirq/transformers/dynamical_decoupling.py:43-52]().

### Integration with Routing
Dynamical decoupling often requires single-qubit Clifford gates to be merged into `PhasedXZGate` representations to maintain timing [cirq-core/cirq/transformers/dynamical_decoupling.py:138-147]().

Sources: [cirq-core/cirq/transformers/dynamical_decoupling.py:40-150](), [cirq-core/cirq/ops/phased_x_z_gate.py:35-53]()

---

# Page: Parameters, Sweeps, and Results

# Parameters, Sweeps, and Results

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cirq-core/cirq/contrib/acquaintance/gates.py](cirq-core/cirq/contrib/acquaintance/gates.py)
- [cirq-core/cirq/contrib/quantikz/circuit_to_latex_quantikz.py](cirq-core/cirq/contrib/quantikz/circuit_to_latex_quantikz.py)
- [cirq-core/cirq/contrib/quantikz/circuit_to_latex_render.py](cirq-core/cirq/contrib/quantikz/circuit_to_latex_render.py)
- [cirq-core/cirq/interop/quirk/cells/control_cells.py](cirq-core/cirq/interop/quirk/cells/control_cells.py)
- [cirq-core/cirq/interop/quirk/cells/parse.py](cirq-core/cirq/interop/quirk/cells/parse.py)
- [cirq-core/cirq/ops/boolean_hamiltonian.py](cirq-core/cirq/ops/boolean_hamiltonian.py)
- [cirq-core/cirq/ops/boolean_hamiltonian_test.py](cirq-core/cirq/ops/boolean_hamiltonian_test.py)
- [cirq-core/cirq/protocols/json_test_data/Concat.json](cirq-core/cirq/protocols/json_test_data/Concat.json)
- [cirq-core/cirq/protocols/json_test_data/Concat.repr](cirq-core/cirq/protocols/json_test_data/Concat.repr)
- [cirq-core/cirq/protocols/pow_protocol.py](cirq-core/cirq/protocols/pow_protocol.py)
- [cirq-core/cirq/study/__init__.py](cirq-core/cirq/study/__init__.py)
- [cirq-core/cirq/study/flatten_expressions.py](cirq-core/cirq/study/flatten_expressions.py)
- [cirq-core/cirq/study/resolver.py](cirq-core/cirq/study/resolver.py)
- [cirq-core/cirq/study/resolver_test.py](cirq-core/cirq/study/resolver_test.py)
- [cirq-core/cirq/study/result.py](cirq-core/cirq/study/result.py)
- [cirq-core/cirq/study/result_test.py](cirq-core/cirq/study/result_test.py)
- [cirq-core/cirq/study/sweeps.py](cirq-core/cirq/study/sweeps.py)
- [cirq-core/cirq/study/sweeps_test.py](cirq-core/cirq/study/sweeps_test.py)
- [cirq-core/cirq/value/abc_alt.py](cirq-core/cirq/value/abc_alt.py)
- [cirq-core/cirq/value/classical_data.py](cirq-core/cirq/value/classical_data.py)
- [cirq-core/cirq/work/observable_grouping.py](cirq-core/cirq/work/observable_grouping.py)
- [cirq-core/cirq/work/observable_measurement.py](cirq-core/cirq/work/observable_measurement.py)
- [cirq-core/cirq/work/observable_measurement_data.py](cirq-core/cirq/work/observable_measurement_data.py)
- [cirq-core/cirq/work/observable_measurement_data_test.py](cirq-core/cirq/work/observable_measurement_data_test.py)
- [cirq-core/cirq/work/observable_measurement_test.py](cirq-core/cirq/work/observable_measurement_test.py)
- [cirq-core/cirq/work/observable_settings.py](cirq-core/cirq/work/observable_settings.py)
- [cirq-core/cirq/work/observable_settings_test.py](cirq-core/cirq/work/observable_settings_test.py)
- [cirq-core/cirq/work/sampler.py](cirq-core/cirq/work/sampler.py)
- [cirq-core/cirq/work/sampler_test.py](cirq-core/cirq/work/sampler_test.py)
- [cirq-google/cirq_google/api/v1/programs.py](cirq-google/cirq_google/api/v1/programs.py)
- [cirq-google/cirq_google/api/v1/programs_test.py](cirq-google/cirq_google/api/v1/programs_test.py)
- [cirq-google/cirq_google/engine/validating_sampler.py](cirq-google/cirq_google/engine/validating_sampler.py)
- [cirq-google/cirq_google/engine/validating_sampler_test.py](cirq-google/cirq_google/engine/validating_sampler_test.py)
- [cirq-google/cirq_google/ops/fsim_gate_family.py](cirq-google/cirq_google/ops/fsim_gate_family.py)

</details>



This page details how Cirq manages parameterized quantum circuits, defines parameter sweeps for variational algorithms, and structures measurement outcomes using the `Result` and `ResultDict` classes.

## Parameterization and Resolution

Cirq uses `sympy` symbols to represent parameters within a circuit. A parameter is a placeholder value that is not determined until the circuit is executed or simulated [cirq-core/cirq/study/resolver.py:61-65]().

### ParamResolver
The `ParamResolver` class is the core entity responsible for mapping these symbols to concrete numeric values [cirq-core/cirq/study/resolver.py:60-61](). It maintains a `param_dict` which maps parameter keys (strings or `sympy.Symbol` objects) to assigned values [cirq-core/cirq/study/resolver.py:69-72]().

Key behaviors of `ParamResolver`:
*   **Recursive Evaluation**: It can resolve complex `sympy` expressions by substituting symbols recursively until a numeric value is reached [cirq-core/cirq/study/resolver.py:108-132]().
*   **Performance Optimization**: For high-performance simulation, it is recommended to flatten formulas beforehand to avoid the overhead of `sympy` resolution [cirq-core/cirq/study/resolver.py:122-125]().
*   **Hashability**: `ParamResolver` objects are hashable, provided their internal dictionary is not mutated [cirq-core/cirq/study/resolver.py:67-68]().

### Data Flow: Resolution
The following diagram illustrates how a `Sampler` uses a `ParamResolver` to transform a parameterized `AbstractCircuit` into executable operations.

**Parameter Resolution Data Flow**
```mermaid
graph TD
    subgraph "Input Space"
        Circuit["cirq.AbstractCircuit"]
        Resolver["cirq.ParamResolver"]
    end

    subgraph "Resolution Logic (cirq.ParamResolver.value_of)"
        SympyExpr["sympy.Expr"]
        ValueLookup{"In param_dict?"}
        NumericVal["Numeric Value"]
    end

    Circuit --> |"contains"| SympyExpr
    Resolver --> |"provides"| ValueLookup
    SympyExpr --> ValueLookup
    ValueLookup -- "Yes" --> NumericVal
    ValueLookup -- "No" --> SympyExpr
    
    NumericVal --> |"used by"| Sampler["cirq.Sampler.run"]
```
Sources: [cirq-core/cirq/study/resolver.py:108-162](), [cirq-core/cirq/work/sampler.py:43-68]()

---

## Parameter Sweeps

A `Sweep` represents an iterator over multiple `ParamResolver` instances. This is essential for variational algorithms (like QAOA or VQE) where the same circuit is run across a grid or sequence of parameters [cirq-core/cirq/study/sweeps.py:46-53]().

### Sweep Types
Cirq provides several built-in sweep types in `cirq.study.sweeps`:

| Class | Description | Implementation |
| :--- | :--- | :--- |
| `Linspace` | Linearly spaced values between a start and end point. | [cirq-core/cirq/study/sweeps.py:441-442]() |
| `Points` | An explicit list of values for a specific symbol. | [cirq-core/cirq/study/sweeps.py:531-532]() |
| `Product` | Cartesian product of two or more sweeps (all combinations). | [cirq-core/cirq/study/sweeps.py:203-210]() |
| `Zip` | Combines sweeps by iterating through them in parallel. | [cirq-core/cirq/study/sweeps.py:314-319]() |
| `ListSweep` | An explicit list of `ParamResolver` objects. | [cirq-core/cirq/study/sweeps.py:660-661]() |

### Sweep Composition
Sweeps support algebraic operators for composition:
*   **Multiplication (`*`)**: Creates a `Product` sweep [cirq-core/cirq/study/sweeps.py:67-79]().
*   **Addition (`+`)**: Creates a `Zip` sweep [cirq-core/cirq/study/sweeps.py:81-93]().

**Code Entity Space: Sweep Hierachy**
```mermaid
classDiagram
    class Sweep {
        <<abstract>>
        +keys: List
        +param_tuples() Iterator
    }
    class Product {
        +factors: List[Sweep]
    }
    class Zip {
        +sweeps: List[Sweep]
    }
    class Linspace {
        +key: TParamKey
        +start: float
        +end: float
        +length: int
    }
    Sweep <|-- Product
    Sweep <|-- Zip
    Sweep <|-- Linspace
    Sweep <|-- Points
    Sweep <|-- ListSweep
```
Sources: [cirq-core/cirq/study/sweeps.py:46-93](), [cirq-core/cirq/study/sweeps.py:203-210](), [cirq-core/cirq/study/sweeps.py:314-319]()

---

## Results and Data Analysis

When a circuit is executed via `Sampler.run` or `Sampler.run_sweep`, the output is returned as a `Result` (for single runs) or a sequence of `Result` objects [cirq-core/cirq/work/sampler.py:43-70]().

### Result and ResultDict
The `Result` class is an abstract interface for measurement outcomes, while `ResultDict` is the standard concrete implementation [cirq-core/cirq/study/result.py:88-128]().

Key properties of a `Result`:
*   **`params`**: The `ParamResolver` used for that specific run [cirq-core/cirq/study/result.py:91-94]().
*   **`measurements`**: A mapping from measurement keys to a 2D NumPy array (shape: `[repetitions, qubits]`) [cirq-core/cirq/study/result.py:98-104]().
*   **`records`**: A mapping to a 3D NumPy array (shape: `[repetitions, instances, qubits]`), supporting circuits where the same key is measured multiple times [cirq-core/cirq/study/result.py:108-115]().
*   **`data`**: A `pandas.DataFrame` representation where rows are repetitions and columns are measurement keys [cirq-core/cirq/study/result.py:119-127]().

### Data Analysis Utilities
`Result` provides methods to aggregate and analyze outcomes:
*   **`histogram(key, fold_func)`**: Counts occurrences of bitstrings for a specific key [cirq-core/cirq/study/result.py:228-245]().
*   **`multi_measurement_histogram(keys)`**: Tensors multiple measurement results together to count combined outcomes [cirq-core/cirq/study/result.py:157-182]().

### Result Data Structure Comparison
| Feature | `measurements` | `records` | `data` |
| :--- | :--- | :--- | :--- |
| **Type** | `Mapping[str, np.ndarray]` | `Mapping[str, np.ndarray]` | `pandas.DataFrame` |
| **Dimensions** | 2D (Reps x Qubits) | 3D (Reps x Instances x Qubits) | 2D (Reps x Keys) |
| **Values** | Raw Bits | Raw Bits | Big-Endian Integers |

Sources: [cirq-core/cirq/study/result.py:88-150](), [cirq-core/cirq/study/result.py:157-182]()

---

## Sampler Interface

The `Sampler` class is the high-level abstraction for anything that can execute a circuit (simulators or hardware) [cirq-core/cirq/work/sampler.py:40-41]().

### Key Methods
*   **`run()`**: Executes a circuit once with a single `ParamResolver` [cirq-core/cirq/work/sampler.py:43-69]().
*   **`run_sweep()`**: Executes a circuit for every `ParamResolver` in a `Sweep` [cirq-core/cirq/work/sampler.py:182-184]().
*   **`sample()`**: A convenience method that returns a single `pandas.DataFrame` containing all sweep parameters and measurement results flattened together [cirq-core/cirq/work/sampler.py:94-118]().
*   **`run_batch()`**: Allows running multiple different circuits with different sweeps in a single call, optimizing communication with hardware backends [cirq-core/cirq/work/sampler.py:195-204]().

Sources: [cirq-core/cirq/work/sampler.py:40-216]()

---

# Page: Experiments and Characterization

# Experiments and Characterization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cirq-core/cirq/_import.py](cirq-core/cirq/_import.py)
- [cirq-core/cirq/contrib/routing/initialization.py](cirq-core/cirq/contrib/routing/initialization.py)
- [cirq-core/cirq/contrib/routing/router_test.py](cirq-core/cirq/contrib/routing/router_test.py)
- [cirq-core/cirq/devices/superconducting_qubits_noise_properties_test.py](cirq-core/cirq/devices/superconducting_qubits_noise_properties_test.py)
- [cirq-core/cirq/experiments/__init__.py](cirq-core/cirq/experiments/__init__.py)
- [cirq-core/cirq/experiments/purity_estimation.py](cirq-core/cirq/experiments/purity_estimation.py)
- [cirq-core/cirq/experiments/qubit_characterizations.py](cirq-core/cirq/experiments/qubit_characterizations.py)
- [cirq-core/cirq/experiments/qubit_characterizations_test.py](cirq-core/cirq/experiments/qubit_characterizations_test.py)
- [cirq-core/cirq/experiments/random_quantum_circuit_generation.py](cirq-core/cirq/experiments/random_quantum_circuit_generation.py)
- [cirq-core/cirq/experiments/random_quantum_circuit_generation_test.py](cirq-core/cirq/experiments/random_quantum_circuit_generation_test.py)
- [cirq-core/cirq/experiments/readout_confusion_matrix.py](cirq-core/cirq/experiments/readout_confusion_matrix.py)
- [cirq-core/cirq/experiments/readout_confusion_matrix_test.py](cirq-core/cirq/experiments/readout_confusion_matrix_test.py)
- [cirq-core/cirq/experiments/single_qubit_readout_calibration.py](cirq-core/cirq/experiments/single_qubit_readout_calibration.py)
- [cirq-core/cirq/experiments/single_qubit_readout_calibration_test.py](cirq-core/cirq/experiments/single_qubit_readout_calibration_test.py)
- [cirq-core/cirq/experiments/t1_decay_experiment.py](cirq-core/cirq/experiments/t1_decay_experiment.py)
- [cirq-core/cirq/experiments/t1_decay_experiment_test.py](cirq-core/cirq/experiments/t1_decay_experiment_test.py)
- [cirq-core/cirq/experiments/t2_decay_experiment.py](cirq-core/cirq/experiments/t2_decay_experiment.py)
- [cirq-core/cirq/experiments/t2_decay_experiment_test.py](cirq-core/cirq/experiments/t2_decay_experiment_test.py)
- [cirq-core/cirq/experiments/two_qubit_xeb.py](cirq-core/cirq/experiments/two_qubit_xeb.py)
- [cirq-core/cirq/experiments/two_qubit_xeb_test.py](cirq-core/cirq/experiments/two_qubit_xeb_test.py)
- [cirq-core/cirq/experiments/xeb_fitting.py](cirq-core/cirq/experiments/xeb_fitting.py)
- [cirq-core/cirq/experiments/xeb_fitting_test.py](cirq-core/cirq/experiments/xeb_fitting_test.py)
- [cirq-core/cirq/experiments/xeb_sampling.py](cirq-core/cirq/experiments/xeb_sampling.py)
- [cirq-core/cirq/experiments/xeb_sampling_test.py](cirq-core/cirq/experiments/xeb_sampling_test.py)
- [cirq-core/cirq/experiments/xeb_simulation.py](cirq-core/cirq/experiments/xeb_simulation.py)
- [cirq-core/cirq/experiments/xeb_simulation_test.py](cirq-core/cirq/experiments/xeb_simulation_test.py)
- [cirq-core/cirq/experiments/z_phase_calibration.py](cirq-core/cirq/experiments/z_phase_calibration.py)
- [cirq-core/cirq/experiments/z_phase_calibration_test.py](cirq-core/cirq/experiments/z_phase_calibration_test.py)
- [cirq-core/cirq/linalg/combinators.py](cirq-core/cirq/linalg/combinators.py)
- [cirq-core/cirq/linalg/tolerance.py](cirq-core/cirq/linalg/tolerance.py)
- [cirq-core/cirq/ops/fsim_gate.py](cirq-core/cirq/ops/fsim_gate.py)
- [cirq-core/cirq/ops/fsim_gate_test.py](cirq-core/cirq/ops/fsim_gate_test.py)
- [cirq-core/cirq/ops/projector.py](cirq-core/cirq/ops/projector.py)
- [cirq-core/cirq/protocols/json_test_data/MeasurementGate.json](cirq-core/cirq/protocols/json_test_data/MeasurementGate.json)
- [cirq-core/cirq/protocols/json_test_data/MeasurementGate.repr](cirq-core/cirq/protocols/json_test_data/MeasurementGate.repr)
- [cirq-core/cirq/protocols/json_test_data/SingleQubitReadoutCalibrationResult.repr](cirq-core/cirq/protocols/json_test_data/SingleQubitReadoutCalibrationResult.repr)
- [cirq-core/cirq/study/sweepable.py](cirq-core/cirq/study/sweepable.py)
- [cirq-core/cirq/vis/heatmap.py](cirq-core/cirq/vis/heatmap.py)
- [cirq-core/cirq/vis/heatmap_test.py](cirq-core/cirq/vis/heatmap_test.py)
- [cirq-core/cirq/vis/histogram.py](cirq-core/cirq/vis/histogram.py)
- [cirq-core/cirq/vis/histogram_test.py](cirq-core/cirq/vis/histogram_test.py)
- [cirq-core/cirq/vis/state_histogram.py](cirq-core/cirq/vis/state_histogram.py)
- [cirq-core/cirq/vis/state_histogram_test.py](cirq-core/cirq/vis/state_histogram_test.py)
- [cirq-core/requirements.txt](cirq-core/requirements.txt)
- [dev_tools/requirements/deps/ipython.txt](dev_tools/requirements/deps/ipython.txt)
- [docs/start/intro.ipynb](docs/start/intro.ipynb)
- [examples/qubit_characterizations_example.py](examples/qubit_characterizations_example.py)
- [examples/stabilizer_code.py](examples/stabilizer_code.py)

</details>



Cirq provides a robust suite of tools for characterizing quantum hardware and executing experimental protocols. These tools range from low-level qubit characterization (T1/T2 decay) to sophisticated gate fidelity estimations like Cross-Entropy Benchmarking (XEB) and Randomized Benchmarking (RB). The `cirq.experiments` module contains the core logic for generating experiment circuits, analyzing results, and fitting data to physical models.

### Characterization Workflow
The general workflow for characterization in Cirq involves generating specific circuit patterns, executing them via a `cirq.Sampler`, and passing the resulting data to analysis functions that return structured result objects.

The following diagram maps the high-level characterization concepts to their corresponding entities in the `cirq.experiments` namespace:

**Entity Mapping: Characterization Framework**
```mermaid
graph TD
    subgraph "Experiment Logic"
        A["single_qubit_rb"] -->|"returns"| B["RandomizedBenchMarkResult"]
        C["t1_decay"] -->|"returns"| D["T1DecayResult"]
        E["t2_decay"] -->|"returns"| F["T2DecayResult"]
        G["measure_confusion_matrix"] -->|"returns"| H["TensoredConfusionMatrices"]
    end

    subgraph "Data Analysis"
        B -->|"uses"| I["curve_fit"]
        D -->|"uses"| I
        H -->|"mitigates"| J["Readout Errors"]
    end

    subgraph "Code Entities"
        ce_rb["cirq.experiments.qubit_characterizations"]
        ce_t1["cirq.experiments.t1_decay_experiment"]
        ce_ro["cirq.experiments.readout_confusion_matrix"]
    end

    A -.-> ce_rb
    C -.-> ce_t1
    G -.-> ce_ro
```
Sources: [cirq-core/cirq/experiments/__init__.py:16-93](), [cirq-core/cirq/experiments/qubit_characterizations.py:74-139](), [cirq-core/cirq/experiments/readout_confusion_matrix.py:34-61]()

---

## Randomized Benchmarking (RB)
Randomized Benchmarking is used to estimate the average error per gate by applying sequences of random Clifford gates that compose to the identity. Cirq supports single-qubit, two-qubit, and parallel RB.

*   **Clifford Group:** Cirq defines the single-qubit Clifford group and its decompositions into elementary gates (e.g., X, Y, Z rotations) in the `Cliffords` dataclass [cirq-core/cirq/experiments/qubit_characterizations.py:49-72]().
*   **Analysis:** The `RandomizedBenchMarkResult` class provides a `pauli_error()` method that infers the Pauli error from the exponential decay of ground state probability [cirq-core/cirq/experiments/qubit_characterizations.py:139-155]().
*   **Visualization:** Results can be visualized using the `plot()` method, which shows the data points alongside the exponential fit [cirq-core/cirq/experiments/qubit_characterizations.py:113-137]().

Sources: [cirq-core/cirq/experiments/qubit_characterizations.py:1-167](), [cirq-core/cirq/experiments/qubit_characterizations_test.py:107-170]()

---

## Cross-Entropy Benchmarking (XEB)
XEB is a powerful technique for characterizing the fidelity of quantum gates, particularly multi-qubit gates like `FSimGate` or `CZ`. It compares the experimental output distribution of random circuits to their simulated ideal distributions.

*   **Parallel XEB:** The `parallel_two_qubit_xeb` function allows for simultaneous characterization of multiple qubit pairs [cirq-core/cirq/experiments/two_qubit_xeb.py:81-86]().
*   **Fidelity Estimation:** Functions like `linear_xeb_fidelity` and `log_xeb_fidelity` provide different statistical estimators for the benchmarking process [cirq-core/cirq/experiments/__init__.py:29-36]().
*   **Z-Phase Calibration:** XEB is often used in a workflow to calibrate parasitic Z-phases, implemented in `calibrate_z_phases` [cirq-core/cirq/experiments/z_phase_calibration.py:91-92]().

For details, see [Cross-Entropy Benchmarking (XEB)](#7.1).

Sources: [cirq-core/cirq/experiments/two_qubit_xeb.py:107-206](), [cirq-core/cirq/experiments/xeb_fitting.py:48-78]()

---

## Physical Characterization (T1, T2, and Readout)
Cirq includes experiments to measure the fundamental coherence times of qubits and the quality of measurement.

| Experiment | Code Entity | Description |
| :--- | :--- | :--- |
| **T1 Decay** | `t1_decay` | Measures the longitudinal relaxation time (energy loss) [cirq-core/cirq/experiments/t1_decay_experiment.py:68-70](). |
| **T2 Decay** | `t2_decay` | Measures the transverse dephasing time [cirq-core/cirq/experiments/t2_decay_experiment.py:73-75](). |
| **Readout Calibration** | `estimate_single_qubit_readout_errors` | Estimates probabilities of bit-flips during measurement [cirq-core/cirq/experiments/single_qubit_readout_calibration.py:61-65](). |
| **Confusion Matrix** | `TensoredConfusionMatrices` | Captures correlated readout errors across multiple qubits for mitigation [cirq-core/cirq/experiments/readout_confusion_matrix.py:34-61](). |

Sources: [cirq-core/cirq/experiments/__init__.py:50-75](), [cirq-core/cirq/experiments/readout_confusion_matrix.py:37-52]()

---

## Algorithm Examples
Cirq includes a library of reference implementations for standard quantum algorithms and protocols. These serve as both educational resources and benchmarks for hardware performance.

*   **Textbook Algorithms:** Implementations of Grover's search, Shor's factoring, and the Quantum Fourier Transform (QFT).
*   **NISQ Protocols:** Demonstrations of Quantum Approximate Optimization Algorithm (QAOA) and Variational Quantum Eigensolver (VQE).
*   **Communication:** Protocols such as Quantum Teleportation and Superdense Coding.

For details, see [Algorithm Examples](#7.2).

Sources: [cirq-core/cirq/experiments/__init__.py:14-15](), [docs/start/intro.ipynb:63-66]()

---

## Random Circuit Generation
Many experiments rely on the ability to generate structured random circuits. The `cirq.experiments.random_quantum_circuit_generation` module provides utilities for creating these circuits, often following patterns used in hardware supremacy demonstrations.

**Circuit Generation Architecture**
```mermaid
graph LR
    subgraph "Patterns"
        P1["GRID_STAGGERED_PATTERN"]
        P2["GRID_ALIGNED_PATTERN"]
    end

    subgraph "Generators"
        G1["random_rotations_between_grid_interaction_layers_circuit"]
        G2["random_rotations_between_two_qubit_circuit"]
    end

    subgraph "Components"
        C1["GridInteractionLayer"]
        C2["FSimGate / CZ"]
    end

    P1 --> G1
    P2 --> G1
    C1 --> P1
    C2 --> G2
```
Sources: [cirq-core/cirq/experiments/random_quantum_circuit_generation.py:38-168](), [cirq-core/cirq/experiments/random_quantum_circuit_generation.py:171-205]()

---

# Page: Cross-Entropy Benchmarking (XEB)

# Cross-Entropy Benchmarking (XEB)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cirq-core/cirq/contrib/routing/router_test.py](cirq-core/cirq/contrib/routing/router_test.py)
- [cirq-core/cirq/devices/superconducting_qubits_noise_properties_test.py](cirq-core/cirq/devices/superconducting_qubits_noise_properties_test.py)
- [cirq-core/cirq/experiments/__init__.py](cirq-core/cirq/experiments/__init__.py)
- [cirq-core/cirq/experiments/readout_confusion_matrix.py](cirq-core/cirq/experiments/readout_confusion_matrix.py)
- [cirq-core/cirq/experiments/readout_confusion_matrix_test.py](cirq-core/cirq/experiments/readout_confusion_matrix_test.py)
- [cirq-core/cirq/experiments/single_qubit_readout_calibration.py](cirq-core/cirq/experiments/single_qubit_readout_calibration.py)
- [cirq-core/cirq/experiments/single_qubit_readout_calibration_test.py](cirq-core/cirq/experiments/single_qubit_readout_calibration_test.py)
- [cirq-core/cirq/experiments/two_qubit_xeb.py](cirq-core/cirq/experiments/two_qubit_xeb.py)
- [cirq-core/cirq/experiments/two_qubit_xeb_test.py](cirq-core/cirq/experiments/two_qubit_xeb_test.py)
- [cirq-core/cirq/experiments/xeb_fitting.py](cirq-core/cirq/experiments/xeb_fitting.py)
- [cirq-core/cirq/experiments/xeb_fitting_test.py](cirq-core/cirq/experiments/xeb_fitting_test.py)
- [cirq-core/cirq/experiments/xeb_simulation.py](cirq-core/cirq/experiments/xeb_simulation.py)
- [cirq-core/cirq/experiments/xeb_simulation_test.py](cirq-core/cirq/experiments/xeb_simulation_test.py)
- [cirq-core/cirq/experiments/z_phase_calibration.py](cirq-core/cirq/experiments/z_phase_calibration.py)
- [cirq-core/cirq/experiments/z_phase_calibration_test.py](cirq-core/cirq/experiments/z_phase_calibration_test.py)
- [cirq-core/cirq/ops/fsim_gate.py](cirq-core/cirq/ops/fsim_gate.py)
- [cirq-core/cirq/ops/fsim_gate_test.py](cirq-core/cirq/ops/fsim_gate_test.py)
- [cirq-core/cirq/protocols/json_test_data/MeasurementGate.json](cirq-core/cirq/protocols/json_test_data/MeasurementGate.json)
- [cirq-core/cirq/protocols/json_test_data/MeasurementGate.repr](cirq-core/cirq/protocols/json_test_data/MeasurementGate.repr)
- [cirq-core/cirq/protocols/json_test_data/SingleQubitReadoutCalibrationResult.repr](cirq-core/cirq/protocols/json_test_data/SingleQubitReadoutCalibrationResult.repr)
- [docs/_book.yaml](docs/_book.yaml)
- [docs/build/_index.yaml](docs/build/_index.yaml)
- [docs/experiments/_index.yaml](docs/experiments/_index.yaml)
- [docs/google/best_practices.ipynb](docs/google/best_practices.ipynb)
- [docs/hardware/_index.yaml](docs/hardware/_index.yaml)
- [docs/noise/_index.yaml](docs/noise/_index.yaml)
- [docs/noise/qcvv/coherent_vs_incoherent_xeb.ipynb](docs/noise/qcvv/coherent_vs_incoherent_xeb.ipynb)
- [docs/noise/qcvv/xeb_theory.ipynb](docs/noise/qcvv/xeb_theory.ipynb)
- [docs/noise/representing_noise.ipynb](docs/noise/representing_noise.ipynb)
- [docs/simulate/_index.yaml](docs/simulate/_index.yaml)
- [docs/transform/_index.yaml](docs/transform/_index.yaml)
- [docs/tutorials/google/identifying_hardware_changes.ipynb](docs/tutorials/google/identifying_hardware_changes.ipynb)

</details>



Cross-Entropy Benchmarking (XEB) is a framework used to characterize the fidelity of quantum gates by comparing the output distributions of random quantum circuits executed on hardware against ideal classical simulations. Cirq provides a comprehensive suite for generating these circuits, performing the necessary simulations, and fitting the results to estimate error rates and calibrate coherent phases.

### Overview of Data Flow

The XEB workflow typically involves generating random circuits, sampling them on a device or simulator, calculating the "pure" probabilities of the outcomes via simulation, and then performing statistical fitting to extract fidelity metrics.

1.  **Circuit Generation**: Create random circuits using `cirq.experiments.random_quantum_circuit_generation`.
2.  **Sampling**: Execute circuits on a `cirq.Sampler` to obtain bitstrings.
3.  **Simulation**: Use `cirq.experiments.xeb_simulation` to compute ideal state probabilities.
4.  **Fitting**: Use `cirq.experiments.xeb_fitting` to estimate layer fidelity and error per gate.
5.  **Calibration**: (Optional) Use `cirq.experiments.z_phase_calibration` to refine gate parameters based on XEB data.

**Sources**: [cirq-core/cirq/experiments/__init__.py:14-93](), [cirq-core/cirq/experiments/two_qubit_xeb.py:15-46]()

---

### Random Circuit Generation

XEB relies on circuits that scramble the state space. Cirq provides tools to generate these for both 1D and 2D topologies.

*   **`random_rotations_between_grid_interaction_layers_circuit`**: Generates circuits for grid-based devices by interleaving layers of single-qubit random rotations with two-qubit interaction layers [cirq-core/cirq/experiments/random_quantum_circuit_generation.py:42-48]().
*   **Interaction Patterns**: Supports patterns like `GRID_ALIGNED_PATTERN` and `GRID_STAGGERED_PATTERN` to manage crosstalk and parallel execution on hardware like Google's Sycamore [cirq-core/cirq/experiments/random_quantum_circuit_generation.py:43-46]().

**Sources**: [cirq-core/cirq/experiments/random_quantum_circuit_generation.py:42-48](), [cirq-core/cirq/experiments/__init__.py:42-48]()

---

### XEB Simulation and Fitting

Once data is collected, the "pure" probabilities must be computed to calculate the XEB estimator.

#### Simulation Framework
The function `simulate_2q_xeb_circuits` is the primary entry point for computing ideal probabilities. It is optimized to use intermediate states to avoid redundant computation when evaluating circuits at multiple cycle depths [cirq-core/cirq/experiments/xeb_simulation.py:27-30]().

#### Fidelity Estimation
Cirq implements several estimators to compare sampled data $P_{sampled}$ with pure data $P_{pure}$:
*   **Linear XEB**: `linear_xeb_fidelity` [cirq-core/cirq/experiments/fidelity_estimation.py:32-32]().
*   **Log XEB**: `log_xeb_fidelity` [cirq-core/cirq/experiments/fidelity_estimation.py:33-33]().
*   **Least Squares XEB**: Used in `benchmark_2q_xeb_fidelities` to provide a vectorized fit across multiple pairs and depths [cirq-core/cirq/experiments/xeb_fitting.py:48-54]().

#### XEB Entity Relationship
The following diagram maps the logical XEB process to the Cirq classes and functions that implement them.

Title: XEB Implementation Mapping
```mermaid
graph TD
    subgraph "Logic Space"
        Gen["Generate Random Circuits"]
        Sim["Compute Pure Probabilities"]
        Fit["Fit Fidelity vs Depth"]
        Vis["Visualize Heatmap"]
    end

    subgraph "Code Entity Space"
        RQCG["random_rotations_between_grid_interaction_layers_circuit"]
        XSim["simulate_2q_xeb_circuits"]
        XFit["benchmark_2q_xeb_fidelities"]
        XRes["TwoQubitXEBResult"]
        FidEst["linear_xeb_fidelity"]
    end

    Gen --> RQCG
    Sim --> XSim
    Fit --> XFit
    Fit --> FidEst
    XFit --> XRes
    Vis --> XRes
```
**Sources**: [cirq-core/cirq/experiments/xeb_simulation.py:27-30](), [cirq-core/cirq/experiments/xeb_fitting.py:48-147](), [cirq-core/cirq/experiments/two_qubit_xeb.py:107-150]()

---

### Parallel XEB Characterization

For multi-qubit devices, running XEB on all pairs simultaneously is required to capture crosstalk effects.

*   **`parallel_two_qubit_xeb`**: This function orchestrates the execution of XEB across multiple qubit pairs in parallel. It handles the partitioning of pairs to avoid overlapping operations that the hardware cannot support simultaneously [cirq-core/cirq/experiments/two_qubit_xeb.py:84-84]().
*   **`TwoQubitXEBResult`**: A container for the results of a parallel experiment. It includes methods for plotting heatmaps (`plot_heatmap`) and fitted exponential decays (`plot_fitted_exponential`) for each pair [cirq-core/cirq/experiments/two_qubit_xeb.py:107-150]().

**Sources**: [cirq-core/cirq/experiments/two_qubit_xeb.py:84-206]()

---

### Z-Phase Calibration

XEB data is often used to calibrate the coherent phases of two-qubit gates, specifically the `PhasedFSimGate`.

*   **`XEBPhasedFSimCharacterizationOptions`**: Defines which parameters (theta, phi, chi, zeta, gamma) should be optimized during the fitting process [cirq-core/cirq/experiments/xeb_fitting.py:77-80]().
*   **`calibrate_z_phases`**: Uses a Nelder-Mead optimization (via `scipy.optimize`) to find the phase parameters that maximize the XEB fidelity between the hardware execution and the parameterized simulation [cirq-core/cirq/experiments/z_phase_calibration.py:27-27]().
*   **`z_phase_calibration_workflow`**: A high-level wrapper that manages the full cycle of sampling, characterizing, and returning the optimized gate parameters [cirq-core/cirq/experiments/z_phase_calibration.py:30-30]().

Title: Z-Phase Calibration Flow
```mermaid
graph LR
    subgraph "Input"
        Gate["PhasedFSimGate"]
        Opts["XEBPhasedFSimCharacterizationOptions"]
    end

    subgraph "Processing"
        Work["z_phase_calibration_workflow"]
        Cal["calibrate_z_phases"]
        Fit["XEB Fitting / Optimization"]
    end

    subgraph "Output"
        Res["Calibration Result"]
        Trans["CalibrationTransformer"]
    end

    Gate --> Work
    Opts --> Work
    Work --> Cal
    Cal --> Fit
    Fit --> Res
    Res --> Trans
```
**Sources**: [cirq-core/cirq/experiments/z_phase_calibration.py:26-31](), [cirq-core/cirq/experiments/xeb_fitting.py:43-46](), [cirq-core/cirq/experiments/z_phase_calibration_test.py:103-125]()

---

### Key Classes and Functions

| Entity | Description | File Path |
| :--- | :--- | :--- |
| `simulate_2q_xeb_circuits` | Efficiently computes pure probabilities for a set of XEB circuits. | [cirq-core/cirq/experiments/xeb_simulation.py:27-30]() |
| `benchmark_2q_xeb_fidelities` | Calculates fidelity per cycle depth using least-squares fitting. | [cirq-core/cirq/experiments/xeb_fitting.py:48-54]() |
| `TwoQubitXEBResult` | Dataclass holding fidelity dataframes and visualization logic. | [cirq-core/cirq/experiments/two_qubit_xeb.py:107-107]() |
| `calibrate_z_phases` | Characterizes and calibrates coherent errors in `PhasedFSimGate`. | [cirq-core/cirq/experiments/z_phase_calibration.py:91-91]() |
| `FSimGate` | The base gate for fermionic simulation, often the target of XEB. | [cirq-core/cirq/ops/fsim_gate.py:60-60]() |

**Sources**: [cirq-core/cirq/experiments/xeb_simulation.py:27-30](), [cirq-core/cirq/experiments/xeb_fitting.py:48-54](), [cirq-core/cirq/experiments/two_qubit_xeb.py:107-107](), [cirq-core/cirq/experiments/z_phase_calibration.py:91-91](), [cirq-core/cirq/ops/fsim_gate.py:60-60]()

---

# Page: Algorithm Examples

# Algorithm Examples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cirq-core/cirq/interop/quirk/__init__.py](cirq-core/cirq/interop/quirk/__init__.py)
- [cirq-core/cirq/interop/quirk/cells/__init__.py](cirq-core/cirq/interop/quirk/cells/__init__.py)
- [cirq-core/cirq/interop/quirk/cells/arithmetic_cells.py](cirq-core/cirq/interop/quirk/cells/arithmetic_cells.py)
- [cirq-core/cirq/interop/quirk/cells/arithmetic_cells_test.py](cirq-core/cirq/interop/quirk/cells/arithmetic_cells_test.py)
- [cirq-core/cirq/interop/quirk/cells/composite_cell_test.py](cirq-core/cirq/interop/quirk/cells/composite_cell_test.py)
- [cirq-core/cirq/interop/quirk/cells/input_cells_test.py](cirq-core/cirq/interop/quirk/cells/input_cells_test.py)
- [cirq-core/cirq/ops/arithmetic_operation.py](cirq-core/cirq/ops/arithmetic_operation.py)
- [cirq-core/cirq/ops/arithmetic_operation_test.py](cirq-core/cirq/ops/arithmetic_operation_test.py)
- [docs/experiments/shor.ipynb](docs/experiments/shor.ipynb)
- [examples/advanced/__init__.py](examples/advanced/__init__.py)
- [examples/advanced/quantum_volume.ipynb](examples/advanced/quantum_volume.ipynb)
- [examples/advanced/quantum_volume.py](examples/advanced/quantum_volume.py)
- [examples/advanced/quantum_volume_errors.ipynb](examples/advanced/quantum_volume_errors.ipynb)
- [examples/advanced/quantum_volume_routing.ipynb](examples/advanced/quantum_volume_routing.ipynb)
- [examples/advanced/quantum_volume_test.py](examples/advanced/quantum_volume_test.py)
- [examples/basic_arithmetic.py](examples/basic_arithmetic.py)
- [examples/bcs_mean_field.py](examples/bcs_mean_field.py)
- [examples/bell_inequality.py](examples/bell_inequality.py)
- [examples/bernstein_vazirani.py](examples/bernstein_vazirani.py)
- [examples/examples_test.py](examples/examples_test.py)
- [examples/grover.py](examples/grover.py)
- [examples/heatmaps.py](examples/heatmaps.py)
- [examples/hello_qubit.py](examples/hello_qubit.py)
- [examples/hhl.py](examples/hhl.py)
- [examples/phase_estimator.py](examples/phase_estimator.py)
- [examples/qaoa.py](examples/qaoa.py)
- [examples/quantum_fourier_transform.py](examples/quantum_fourier_transform.py)
- [examples/quantum_teleportation.py](examples/quantum_teleportation.py)
- [examples/shor.py](examples/shor.py)

</details>



Cirq includes a comprehensive collection of quantum algorithm implementations, ranging from fundamental textbook examples to advanced demonstrations of quantum protocols and benchmarking tools. These examples serve as both functional code for users to adapt and as a test suite for Cirq's core features, such as `ArithmeticGate`, `PhaseEstimation`, and various simulators.

## Textbook Algorithms

Cirq provides implementations for several canonical quantum algorithms. These implementations often leverage specialized base classes to handle complex reversible logic.

### Shor's Algorithm
Shor's algorithm performs integer factorization by reducing the problem to order-finding via Quantum Phase Estimation (QPE). The implementation in `examples/shor.py` includes:
*   **`ModularExp`**: A subclass of `ArithmeticGate` [examples/shor.py:105-130]() that implements the unitary $V|y\rangle|e\rangle = |y \cdot x^e \pmod n\rangle |e\rangle$. It overrides `apply` to define the classical modular exponentiation logic [examples/shor.py:162-167]().
*   **Order Finding**: Supports both a `naive_order_finder` [examples/shor.py:79-102]() and a `quantum_order_finder` [examples/examples_test.py:235-242]().

### HHL (Harrow-Hassidim-Lloyd)
The HHL algorithm solves linear systems of the form $Ax = b$. The example in `examples/hhl.py` demonstrates this for $2 \times 2$ Hermitian matrices using:
*   **`PhaseEstimation`**: A custom gate that decomposes into Hadamard gates, `PhaseKickback`, and an inverse QFT [examples/hhl.py:86-109]().
*   **`HamiltonianSimulation`**: An `EigenGate` implementation that represents $e^{iAt}$ [examples/hhl.py:111-138]().
*   **`EigenRotation`**: Performs controlled rotations on an ancilla qubit based on eigenvalues stored in a register to perform the $1/\lambda$ scaling [examples/hhl.py:162-183]().

### QAOA (Quantum Approximate Optimization Algorithm)
The QAOA example targets the Max-Cut problem on random graphs.
*   **`qaoa_max_cut_circuit`**: Constructs the circuit by alternating cost Hamiltonians (using `ZZPowGate` or `BooleanHamiltonianGate`) and mixer Hamiltonians (`Rx` gates) [examples/qaoa.py:148-158]().
*   **Optimization Loop**: Uses `scipy.optimize.minimize` with the 'Nelder-Mead' method to find optimal $\beta$ and $\gamma$ parameters [examples/qaoa.py:90-115]().

### Other Textbook Examples
*   **Grover's Algorithm**: Search algorithm implementation [examples/examples_test.py:79-81]().
*   **Bernstein-Vazirani**: Finding a hidden bitstring [examples/examples_test.py:38-46]().
*   **Quantum Fourier Transform (QFT)**: Standard and inverse transforms [examples/examples_test.py:71-73]().

**Sources:** [examples/shor.py](), [examples/hhl.py](), [examples/qaoa.py](), [examples/examples_test.py]()

---

## Quantum Protocols

Cirq demonstrates communication and cryptographic protocols that rely on quantum mechanical properties.

| Protocol | Description | Key File |
| :--- | :--- | :--- |
| **BB84** | Quantum Key Distribution (QKD) protocol. | `examples/bb84.py` |
| **Teleportation** | Transmitting a quantum state using two classical bits and a shared Bell pair. | `examples/quantum_teleportation.py` |
| **Superdense Coding** | Sending two classical bits by transmitting one qubit of an entangled pair. | `examples/superdense_coding.py` |
| **Bell Inequality** | Demonstration of the CHSH game to prove non-locality. | `examples/bell_inequality.py` |

### Teleportation Data Flow
The `make_quantum_teleportation_circuit` function coordinates the state transfer from a "Message" qubit to "Bob's" qubit.

```mermaid
graph TD
    subgraph "Alice's Side"
        MSG["Message Qubit (q0)"]
        ALICE_Q["Alice's Entangled (q1)"]
        PREP["State Preparation (X^a, Y^b)"] --> MSG
        BELL_GEN["Bell State (H, CNOT)"] --> ALICE_Q
        MSG & ALICE_Q --> BELL_MEAS["Bell Measurement (CNOT, H, Measure)"]
    end

    subgraph "Classical Channel"
        BIT_A["alice key"]
        BIT_M["msg key"]
        BELL_MEAS -.-> BIT_A
        BELL_MEAS -.-> BIT_M
    end

    subgraph "Bob's Side"
        BOB_Q["Bob's Entangled (q2)"]
        BELL_GEN --> BOB_Q
        BIT_A -- "Control X" --> BOB_Q
        BIT_M -- "Control Z" --> BOB_Q
    end

    classDef code font-family:monospace;
    class MSG,ALICE_Q,BOB_Q,PREP,BELL_GEN,BELL_MEAS code;
```
**Sources:** [examples/quantum_teleportation.py:51-68](), [examples/bell_inequality.py:101-134]()

---

## Benchmarking and Characterization

Cirq includes advanced examples for measuring hardware performance and error rates.

### Quantum Volume
The Quantum Volume (QV) benchmark [examples/advanced/quantum_volume.py]() measures the capability of a quantum computer.
*   **`calculate_quantum_volume`**: The main driver that generates model circuits, compiles them for a target device (e.g., `cirq_google.Sycamore`), and samples results [examples/advanced/quantum_volume.py:54-63]().
*   **Error Analysis**: The `quantum_volume_errors.ipynb` notebook uses `DensityMatrixSimulator` with `DepolarizingChannel` noise to plot Heavy Output Generation (HOG) probability against error rates [examples/advanced/quantum_volume_errors.ipynb:60-84]().

### Arithmetic Operations
Cirq provides a framework for reversible classical arithmetic, which is critical for algorithms like Shor's.

```mermaid
graph TD
    subgraph "cirq.ops.arithmetic_operation"
        AG["ArithmeticGate (ABC)"]
        AG --> |defines| RU["_apply_unitary_"]
        AG --> |abstract| REG["registers()"]
        AG --> |abstract| APP["apply()"]
    end

    subgraph "examples.shor"
        ME["ModularExp"]
        ME --|> AG
        ME --> |impl| APP_ME["apply: (y*x^e)%n"]
    end

    subgraph "examples.basic_arithmetic"
        ADD["AddGate"]
        ADD --|> AG
        ADD --> |impl| APP_ADD["apply: a + b"]
    end

    classDef code font-family:monospace;
    class AG,RU,REG,APP,ME,ADD code;
```
**Sources:** [cirq-core/cirq/ops/arithmetic_operation.py:31-165](), [examples/shor.py:105-168](), [examples/basic_arithmetic.py]()

---

## Simulation and Optimization Examples

*   **BCS Mean Field**: Prepares ground states for superconductors using Bogoliubov transformations and Fast Fermionic Fourier Transforms (FFFT) [examples/bcs_mean_field.py:3-33]().
*   **Swap Networks**: Demonstrates how to use swap networks for all-to-all interactions on a linear topology [examples/examples_test.py:145-146]().
*   **Two-Qubit Gate Compilation**: Shows how to compile arbitrary two-qubit unitaries into a specific target gateset [examples/examples_test.py:34]().

**Sources:** [examples/bcs_mean_field.py](), [examples/examples_test.py](), [examples/advanced/quantum_volume.py]()

---

# Page: Web Visualization

# Web Visualization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cirq-core/cirq/_import_test.py](cirq-core/cirq/_import_test.py)
- [cirq-core/cirq/circuits/qasm_output.py](cirq-core/cirq/circuits/qasm_output.py)
- [cirq-core/cirq/circuits/qasm_output_test.py](cirq-core/cirq/circuits/qasm_output_test.py)
- [cirq-core/cirq/contrib/qasm_import/_lexer.py](cirq-core/cirq/contrib/qasm_import/_lexer.py)
- [cirq-core/cirq/contrib/qasm_import/_lexer_test.py](cirq-core/cirq/contrib/qasm_import/_lexer_test.py)
- [cirq-core/cirq/contrib/qasm_import/_parser.py](cirq-core/cirq/contrib/qasm_import/_parser.py)
- [cirq-core/cirq/contrib/qasm_import/_parser_test.py](cirq-core/cirq/contrib/qasm_import/_parser_test.py)
- [cirq-core/cirq/contrib/svg/svg.py](cirq-core/cirq/contrib/svg/svg.py)
- [cirq-core/cirq/contrib/svg/svg_test.py](cirq-core/cirq/contrib/svg/svg_test.py)
- [cirq-core/cirq/interop/quirk/cells/parse_test.py](cirq-core/cirq/interop/quirk/cells/parse_test.py)
- [cirq-core/cirq/interop/quirk/url_to_circuit.py](cirq-core/cirq/interop/quirk/url_to_circuit.py)
- [cirq-core/cirq/protocols/json_test_data/QasmUGate.json](cirq-core/cirq/protocols/json_test_data/QasmUGate.json)
- [cirq-core/cirq/protocols/json_test_data/QasmUGate.repr](cirq-core/cirq/protocols/json_test_data/QasmUGate.repr)
- [cirq-core/cirq/testing/consistent_qasm.py](cirq-core/cirq/testing/consistent_qasm.py)
- [cirq-core/cirq/testing/equals_tester_test.py](cirq-core/cirq/testing/equals_tester_test.py)
- [cirq-core/cirq/value/random_state_test.py](cirq-core/cirq/value/random_state_test.py)
- [cirq-core/cirq/value/timestamp.py](cirq-core/cirq/value/timestamp.py)
- [cirq-core/cirq/vis/__init__.py](cirq-core/cirq/vis/__init__.py)
- [cirq-core/cirq/vis/density_matrix.py](cirq-core/cirq/vis/density_matrix.py)
- [cirq-core/cirq/vis/density_matrix_test.py](cirq-core/cirq/vis/density_matrix_test.py)
- [cirq-core/cirq/work/collector.py](cirq-core/cirq/work/collector.py)
- [cirq-core/cirq/work/collector_test.py](cirq-core/cirq/work/collector_test.py)
- [cirq-core/cirq/work/pauli_sum_collector.py](cirq-core/cirq/work/pauli_sum_collector.py)
- [cirq-core/cirq/work/pauli_sum_collector_test.py](cirq-core/cirq/work/pauli_sum_collector_test.py)
- [cirq-web/cirq_web/circuits/circuit.py](cirq-web/cirq_web/circuits/circuit.py)
- [cirq-web/cirq_web/circuits/circuit_test.py](cirq-web/cirq_web/circuits/circuit_test.py)
- [cirq-web/cirq_web/dist/bloch_sphere.bundle.js](cirq-web/cirq_web/dist/bloch_sphere.bundle.js)
- [cirq-web/cirq_web/dist/circuit.bundle.js](cirq-web/cirq_web/dist/circuit.bundle.js)
- [cirq-web/cirq_web/e2e/bloch_sphere/bloch_sphere_e2e_test.ts](cirq-web/cirq_web/e2e/bloch_sphere/bloch_sphere_e2e_test.ts)
- [cirq-web/cirq_web/e2e/circuit/circuit_e2e_test.ts](cirq-web/cirq_web/e2e/circuit/circuit_e2e_test.ts)
- [cirq-web/cirq_web/eslint.config.cjs](cirq-web/cirq_web/eslint.config.cjs)
- [cirq-web/cirq_web/package-lock.json](cirq-web/cirq_web/package-lock.json)
- [cirq-web/cirq_web/package.json](cirq-web/cirq_web/package.json)
- [cirq-web/cirq_web/src/bloch_sphere/components/meridians.ts](cirq-web/cirq_web/src/bloch_sphere/components/meridians.ts)
- [cirq-web/cirq_web/src/bloch_sphere/components/text.ts](cirq-web/cirq_web/src/bloch_sphere/components/text.ts)
- [cirq-web/cirq_web/tsconfig.json](cirq-web/cirq_web/tsconfig.json)
- [cirq-web/cirq_web/vite.config.ts](cirq-web/cirq_web/vite.config.ts)
- [dev_tools/profiling/benchmark_serializers.py](dev_tools/profiling/benchmark_serializers.py)
- [dev_tools/profiling/benchmark_serializers_test.py](dev_tools/profiling/benchmark_serializers_test.py)
- [dev_tools/profiling/benchmark_simulators.py](dev_tools/profiling/benchmark_simulators.py)
- [dev_tools/profiling/benchmark_simulators_test.py](dev_tools/profiling/benchmark_simulators_test.py)
- [examples/bb84.py](examples/bb84.py)

</details>



The Cirq Web Visualization system provides interactive, browser-based visualizations for quantum circuits and quantum states. This module allows users to render quantum circuits and Bloch spheres directly in Jupyter notebooks or export them as standalone web elements using a TypeScript/Three.js frontend and a Python-based bridge.

## Overview

Cirq-web consists of TypeScript components compiled to JavaScript that provide interactive visualizations for quantum computing concepts. The package is organized under `cirq-web` and utilizes a modern web stack for high-performance rendering.

### System Architecture

The visualization pipeline bridges the gap between Python-defined quantum objects and browser-based rendering engines.

```mermaid
graph TD
    subgraph "Cirq Core (Python)"
        Circuit["cirq.Circuit"]
        State["cirq.StateVector"]
    end
    
    subgraph "cirq-web (Python Bridge)"
        CircuitPy["cirq_web.circuits.circuit.Circuit"]
        BlochPy["cirq_web.bloch_sphere.BlochSphere"]
    end
    
    subgraph "Web Frontend (TypeScript/Vite)"
        Vite["Vite Bundler"]
        ThreeJS["Three.js Engine"]
        CircuitBundle["circuit.bundle.js"]
        BlochBundle["bloch_sphere.bundle.js"]
    end
    
    Circuit --> CircuitPy
    State --> BlochPy
    CircuitPy -- "JSON/Data Flow" --> CircuitBundle
    BlochPy -- "JSON/Data Flow" --> BlochBundle
    CircuitBundle --> ThreeJS
    BlochBundle --> ThreeJS
```

Sources: `cirq-web/cirq_web/package.json:34-35` (), `cirq-web/cirq_web/circuits/circuit.py:1-50` (), `cirq-web/cirq_web/dist/circuit.bundle.js:1-100` ()

## Components

The system is split into two primary bundles targeting different quantum primitives.

### Circuit Visualization
The `circuit` bundle provides a 3D or 2D interactive rendering of `cirq.Circuit` objects. It translates the internal `Moment` and `Operation` structures into visual nodes.
- **Implementation**: Managed by Vite with a specific `circuit` mode [cirq-web/cirq_web/package.json:35]().
- **Output**: A standalone bundle at `cirq-web/cirq_web/dist/circuit.bundle.js` [cirq-web/cirq_web/dist/circuit.bundle.js:1-5]().

### Bloch Sphere Visualization
The `bloch_sphere` bundle uses Three.js to render state vectors on a unit sphere.
- **Implementation**: Built using Vite in `bloch_sphere` mode [cirq-web/cirq_web/package.json:35]().
- **Features**: Includes components for meridians [cirq-web/cirq_web/src/bloch_sphere/components/meridians.ts:1-20](), text labels [cirq-web/cirq_web/src/bloch_sphere/components/text.ts:1-20](), and vector rendering.

## Technical Implementation

### Frontend Stack
The frontend is written in TypeScript and uses `Vite` for modern, fast bundling.

| Component | Code Entity / Dependency |
|-----------|--------------------------|
| **Language** | TypeScript [cirq-web/cirq_web/package.json:11]() |
| **3D Engine** | `three` [cirq-web/cirq_web/package.json:28]() |
| **Bundler** | `vite` [cirq-web/cirq_web/package.json:31]() |
| **Testing** | `vitest` [cirq-web/cirq_web/package.json:35]() |
| **E2E Driver**| `puppeteer` [cirq-web/cirq_web/package.json:25]() |

Sources: `cirq-web/cirq_web/package.json:8-33` ()

### Data Flow and Interaction
The following diagram illustrates how a Python `Circuit` is transformed into a web-ready visualization.

```mermaid
sequenceDiagram
    participant Py as cirq_web.circuits.circuit.Circuit
    participant Vite as Vite (Build Mode: circuit)
    participant Bundle as circuit.bundle.js
    participant Three as Three.js Renderer

    Py->>Py: Convert cirq.Circuit to JSON
    Vite->>Bundle: Compile TS to optimized JS
    Bundle->>Three: Initialize Scene
    Py->>Bundle: Inject Circuit JSON
    Three->>Three: Render Gates/Wires
```

Sources: `cirq-web/cirq_web/package.json:34-35` (), `cirq-web/cirq_web/dist/circuit.bundle.js:1-20` ()

## Integration with QASM
Cirq provides utilities to interoperate with OpenQASM, which is often used as an intermediate representation for web-based tools (like Quirk).
- **QasmParser**: Parses QASM 2.0 strings into `cirq.Circuit` [cirq-core/cirq/contrib/qasm_import/_parser.py:182-191]().
- **QasmUGate**: A universal single-qubit gate used for standardizing QASM output [cirq-core/cirq/circuits/qasm_output.py:34-45]().
- **QasmOutput**: Generates QASM text from Cirq circuits [cirq-core/cirq/circuits/qasm_output.py:188-209]().

Sources: `cirq-core/cirq/contrib/qasm_import/_parser.py:182-191` (), `cirq-core/cirq/circuits/qasm_output.py:34-45` ()

## Testing and Quality Assurance

The `cirq-web` package maintains high reliability through a multi-tiered testing strategy:

1.  **Unit Tests**: Uses `vitest` for TypeScript logic [cirq-web/cirq_web/package.json:36]().
2.  **End-to-End (E2E) Tests**: Uses `puppeteer` to verify rendering in a headless browser [cirq-web/cirq_web/package.json:38]().
    - Circuit E2E: `cirq-web/cirq_web/e2e/circuit/circuit_e2e_test.ts`
    - Bloch Sphere E2E: `cirq-web/cirq_web/e2e/bloch_sphere/bloch_sphere_e2e_test.ts`
3.  **Linting**: Enforced via `gts` (Google TypeScript Style) [cirq-web/cirq_web/package.json:39]().

Sources: `cirq-web/cirq_web/package.json:34-44` (), `cirq-web/cirq_web/package-lock.json:12-35` ()

## SVG Fallback Visualization
For non-interactive environments, Cirq provides an SVG-based renderer in `cirq.contrib.svg`.
- **tdd_to_svg**: Converts a `TextDiagramDrawer` (Cirq's internal layout engine) into an SVG string [cirq-core/cirq/contrib/svg/svg.py:169-181]().
- **Horizontal/Vertical Fitting**: Logic to calculate gate spacing and wire positions [cirq-core/cirq/contrib/svg/svg.py:64-91](), [cirq-core/cirq/contrib/svg/svg.py:94-145]().

Sources: `cirq-core/cirq/contrib/svg/svg.py:169-181` (), `cirq-core/cirq/contrib/svg/svg.py:64-145` ()

---

# Page: Module Structure

# Module Structure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/CODEOWNERS](.github/CODEOWNERS)
- [MANIFEST.in](MANIFEST.in)
- [cirq-aqt/cirq_aqt/_version.py](cirq-aqt/cirq_aqt/_version.py)
- [cirq-aqt/cirq_aqt/_version_test.py](cirq-aqt/cirq_aqt/_version_test.py)
- [cirq-aqt/setup.py](cirq-aqt/setup.py)
- [cirq-core/cirq/__init__.py](cirq-core/cirq/__init__.py)
- [cirq-core/cirq/_compat.py](cirq-core/cirq/_compat.py)
- [cirq-core/cirq/_compat_test.py](cirq-core/cirq/_compat_test.py)
- [cirq-core/cirq/_version.py](cirq-core/cirq/_version.py)
- [cirq-core/cirq/_version_test.py](cirq-core/cirq/_version_test.py)
- [cirq-core/cirq/contrib/bayesian_network/bayesian_network_gate.py](cirq-core/cirq/contrib/bayesian_network/bayesian_network_gate.py)
- [cirq-core/cirq/contrib/json.py](cirq-core/cirq/contrib/json.py)
- [cirq-core/cirq/json_resolver_cache.py](cirq-core/cirq/json_resolver_cache.py)
- [cirq-core/cirq/ops/__init__.py](cirq-core/cirq/ops/__init__.py)
- [cirq-core/cirq/protocols/__init__.py](cirq-core/cirq/protocols/__init__.py)
- [cirq-core/cirq/protocols/json_serialization.py](cirq-core/cirq/protocols/json_serialization.py)
- [cirq-core/cirq/protocols/json_serialization_test.py](cirq-core/cirq/protocols/json_serialization_test.py)
- [cirq-core/cirq/protocols/json_test_data/spec.py](cirq-core/cirq/protocols/json_test_data/spec.py)
- [cirq-core/cirq/testing/_compat_test_data/__init__.py](cirq-core/cirq/testing/_compat_test_data/__init__.py)
- [cirq-core/cirq/testing/_compat_test_data/module_a/__init__.py](cirq-core/cirq/testing/_compat_test_data/module_a/__init__.py)
- [cirq-core/cirq/transformers/__init__.py](cirq-core/cirq/transformers/__init__.py)
- [cirq-core/cirq/transformers/analytical_decompositions/__init__.py](cirq-core/cirq/transformers/analytical_decompositions/__init__.py)
- [cirq-core/cirq/transformers/analytical_decompositions/pauli_string_decomposition.py](cirq-core/cirq/transformers/analytical_decompositions/pauli_string_decomposition.py)
- [cirq-core/cirq/transformers/analytical_decompositions/pauli_string_decomposition_test.py](cirq-core/cirq/transformers/analytical_decompositions/pauli_string_decomposition_test.py)
- [cirq-core/cirq/transformers/analytical_decompositions/two_qubit_state_preparation.py](cirq-core/cirq/transformers/analytical_decompositions/two_qubit_state_preparation.py)
- [cirq-core/cirq/transformers/analytical_decompositions/two_qubit_state_preparation_test.py](cirq-core/cirq/transformers/analytical_decompositions/two_qubit_state_preparation_test.py)
- [cirq-core/setup.py](cirq-core/setup.py)
- [cirq-google/cirq_google/_version.py](cirq-google/cirq_google/_version.py)
- [cirq-google/cirq_google/_version_test.py](cirq-google/cirq_google/_version_test.py)
- [cirq-google/cirq_google/api/v1/__init__.py](cirq-google/cirq_google/api/v1/__init__.py)
- [cirq-google/setup.py](cirq-google/setup.py)
- [cirq-ionq/cirq_ionq/_version.py](cirq-ionq/cirq_ionq/_version.py)
- [cirq-ionq/cirq_ionq/_version_test.py](cirq-ionq/cirq_ionq/_version_test.py)
- [cirq-ionq/setup.py](cirq-ionq/setup.py)
- [cirq-pasqal/cirq_pasqal/_version.py](cirq-pasqal/cirq_pasqal/_version.py)
- [cirq-pasqal/cirq_pasqal/_version_test.py](cirq-pasqal/cirq_pasqal/_version_test.py)
- [cirq-pasqal/setup.py](cirq-pasqal/setup.py)
- [cirq-web/cirq_web/_version.py](cirq-web/cirq_web/_version.py)
- [cirq-web/cirq_web/_version_test.py](cirq-web/cirq_web/_version_test.py)
- [cirq-web/setup.py](cirq-web/setup.py)
- [dev_tools/cloned_env_test.py](dev_tools/cloned_env_test.py)
- [dev_tools/codeowners_test.py](dev_tools/codeowners_test.py)
- [dev_tools/conf/pip-install-minimal-for-pytest-changed-files.sh](dev_tools/conf/pip-install-minimal-for-pytest-changed-files.sh)
- [dev_tools/modules.py](dev_tools/modules.py)
- [dev_tools/modules_test.py](dev_tools/modules_test.py)
- [dev_tools/modules_test_data/mod1/setup.py](dev_tools/modules_test_data/mod1/setup.py)
- [dev_tools/requirements/deps/packaging.txt](dev_tools/requirements/deps/packaging.txt)
- [dev_tools/requirements/deps/pytest.txt](dev_tools/requirements/deps/pytest.txt)
- [dev_tools/version_test.py](dev_tools/version_test.py)
- [pyproject.toml](pyproject.toml)
- [setup.py](setup.py)

</details>



This page explains the organization of Cirq into multiple Python modules, including the core functionality in `cirq-core` and various extension modules for hardware-specific integrations. Understanding this modular structure is essential for developers who want to contribute to Cirq or build extensions on top of it.

## Modular Architecture Overview

Cirq uses a modular architecture that separates functionality into distinct packages. The main `cirq` package is a metapackage that installs all component modules by listing them in its requirements [setup.py:41-42]().

Title: Cirq Module Dependency Graph
```mermaid
graph TD
    subgraph "Main Package"
        Cirq["cirq\n(metapackage)"]
    end
    
    subgraph "Core System"
        Core["cirq-core\n(fundamental abstractions)"]
    end
    
    subgraph "Hardware Platforms"
        Google["cirq-google\n(Google Quantum hardware)"]
        Ionq["cirq-ionq\n(IonQ hardware)"]
        Aqt["cirq-aqt\n(Alpine Quantum Tech)"]
        Pasqal["cirq-pasqal\n(Pasqal hardware)"]
    end
    
    subgraph "Utilities"
        Web["cirq-web\n(visualization tools)"]
    end
    
    Cirq --> Core
    Cirq --> Google
    Cirq --> Ionq
    Cirq --> Aqt
    Cirq --> Pasqal
    Cirq --> Web
    
    Google --> Core
    Ionq --> Core
    Aqt --> Core
    Pasqal --> Core
    Web --> Core
```

This architecture allows users to install only the modules they need. For example, a user might install `cirq-core` and `cirq-google` to work exclusively with Google's hardware [setup.py:31-42]().

Sources:
- [setup.py:31-42]()
- [cirq-core/cirq/__init__.py:19-60]()
- [.github/CODEOWNERS:15-30]()

## Version Management

All Cirq modules share a synchronized version number, which is centrally defined in `cirq-core/cirq/_version.py` [setup.py:27-28](). The top-level `setup.py` and each sub-module's setup script reference this single source of truth to ensure consistency across the ecosystem.

Title: Version Propagation
```mermaid
graph TD
    VersionFile["cirq-core/cirq/_version.py\n(__version__)"]
    
    MainSetup["setup.py"] -- "runpy.run_path" --> VersionFile
    CoreInit["cirq-core/cirq/__init__.py"] -- "from _version import" --> VersionFile
    
    MainSetup --> MetaPkg["cirq metapackage"]
    CoreInit --> Runtime["cirq.__version__"]
```

Sources:
- [setup.py:27-29]()
- [cirq-core/cirq/_version.py:1-20]()
- [cirq-core/cirq/__init__.py:63-63]()

## cirq-core Module Structure

The `cirq-core` module is the foundation of Cirq. Its internal organization is strictly managed via `cirq-core/cirq/__init__.py` to enforce a specific dependency order at import time [cirq-core/cirq/__init__.py:23-26]().

### Core Sub-modules

| Module | Purpose | File Reference |
|--------|---------|----------------|
| `protocols` | Type interfaces and structural typing | [cirq-core/cirq/protocols/__init__.py]() |
| `ops` | Gates, Operations, and Qubits | [cirq-core/cirq/ops/__init__.py]() |
| `linalg` | Linear algebra utilities for quantum states | [cirq-core/cirq/linalg/__init__.py]() |
| `circuits` | Circuit and Moment representations | [cirq-core/cirq/circuits/__init__.py]() |
| `transformers` | Circuit optimization and compilation | [cirq-core/cirq/transformers/__init__.py]() |
| `sim` | Quantum simulators (StateVector, DensityMatrix) | [cirq-core/cirq/sim/__init__.py]() |

The import order in `cirq-core/cirq/__init__.py` is:
1. Low-level (`_version`, `_doc`) [cirq-core/cirq/__init__.py:27-31]()
2. Core Abstractions (`protocols`, `value`, `linalg`, `qis`, `ops`, `devices`, `study`) [cirq-core/cirq/__init__.py:33-43]()
3. Higher-level (`circuits`, `work`, `sim`, `vis`, `experiments`) [cirq-core/cirq/__init__.py:44-59]()

Sources:
- [cirq-core/cirq/__init__.py:19-61]()
- [cirq-core/cirq/ops/__init__.py:1-214]()
- [cirq-core/cirq/transformers/__init__.py:1-156]()

## JSON Serialization System

Cirq implements a registry-based JSON serialization system. Objects that support serialization implement the `SupportsJSON` protocol via a `_json_dict_` method [cirq-core/cirq/protocols/json_serialization.py:101-114]().

### Resolver Registry
To deserialize objects, Cirq uses a list of `JsonResolver` functions in `DEFAULT_RESOLVERS` [cirq-core/cirq/protocols/json_serialization.py:59-76](). These resolvers map a string `cirq_type` back to a Python class or factory [cirq-core/cirq/protocols/json_serialization.py:37-40]().

The `cirq-core` resolver is populated in `cirq-core/cirq/json_resolver_cache.py` [cirq-core/cirq/json_resolver_cache.py:44-294]().

Title: JSON Serialization Flow
```mermaid
graph LR
    Obj["Python Object\n(e.g. LineQubit)"] -- "_json_dict_" --> JSON["JSON String\n{'cirq_type': 'LineQubit', ...}"]
    JSON -- "read_json" --> Resolver["DEFAULT_RESOLVERS"]
    Resolver -- "Lookup" --> Cache["_class_resolver_dictionary"]
    Cache -- "Factory" --> NewObj["New Python Object"]
```

Sources:
- [cirq-core/cirq/protocols/json_serialization.py:37-114]()
- [cirq-core/cirq/json_resolver_cache.py:44-104]()
- [cirq-core/cirq/protocols/json_test_data/spec.py:23-28]()

## Transformers and Analytical Decompositions

The `transformers` module handles the logic for modifying circuits. It is organized into functional categories:
*   **Analytical Decompositions**: Mathematical rules for breaking down gates (e.g., `two_qubit_matrix_to_cz_operations`) [cirq-core/cirq/transformers/analytical_decompositions/__init__.py:17-42]().
*   **Target Gatesets**: Definitions of hardware-native operations like `CZTargetGateset` [cirq-core/cirq/transformers/target_gatesets.py:62-62]().
*   **Routing**: Mapping logical qubits to physical device topologies [cirq-core/cirq/transformers/routing/__init__.py:50-57]().

Sources:
- [cirq-core/cirq/transformers/__init__.py:17-156]()
- [cirq-core/cirq/transformers/analytical_decompositions/__init__.py:17-42]()

## Module Dependencies and Tooling

Cirq uses several development tools to maintain this structure:
*   **Import Testing**: Enforced by `dev_tools/import_test.py` to ensure import order is respected [cirq-core/cirq/__init__.py:23-25]().
*   **JSON Testing**: `ModuleJsonTestSpec` in `cirq-core/cirq/protocols/json_test_data/spec.py` ensures all registered types can round-trip through JSON [cirq-core/cirq/protocols/json_test_data/spec.py:23-28]().
*   **Metapackage Management**: `dev_tools/modules.py` handles the listing and versioning of all sub-packages [setup.py:24-25]().

Sources:
- [setup.py:21-25]()
- [cirq-core/cirq/protocols/json_serialization_test.py:50-58]()
- [cirq-core/cirq/protocols/json_test_data/spec.py:1-182]()

---

# Page: Development and Testing

# Development and Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/SECURITY.md](.github/SECURITY.md)
- [CITATION.cff](CITATION.cff)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [SUPPORT.md](SUPPORT.md)
- [check/all](check/all)
- [check/doctest](check/doctest)
- [check/format-incremental](check/format-incremental)
- [check/mypy](check/mypy)
- [check/pylint](check/pylint)
- [check/pylint-changed-files](check/pylint-changed-files)
- [check/pytest](check/pytest)
- [check/pytest-and-incremental-coverage](check/pytest-and-incremental-coverage)
- [check/pytest-changed-files](check/pytest-changed-files)
- [check/pytest-changed-files-and-incremental-coverage](check/pytest-changed-files-and-incremental-coverage)
- [cirq-core/cirq/_doc.py](cirq-core/cirq/_doc.py)
- [cirq-core/cirq/sim/clifford/stabilizer_simulation_state_test.py](cirq-core/cirq/sim/clifford/stabilizer_simulation_state_test.py)
- [cirq-core/cirq/testing/__init__.py](cirq-core/cirq/testing/__init__.py)
- [cirq-core/cirq/testing/circuit_compare.py](cirq-core/cirq/testing/circuit_compare.py)
- [cirq-core/cirq/testing/circuit_compare_test.py](cirq-core/cirq/testing/circuit_compare_test.py)
- [cirq-core/cirq/testing/consistent_decomposition.py](cirq-core/cirq/testing/consistent_decomposition.py)
- [cirq-core/cirq/testing/consistent_decomposition_test.py](cirq-core/cirq/testing/consistent_decomposition_test.py)
- [cirq-core/cirq/testing/consistent_protocols.py](cirq-core/cirq/testing/consistent_protocols.py)
- [cirq-core/cirq/testing/consistent_protocols_test.py](cirq-core/cirq/testing/consistent_protocols_test.py)
- [cirq-core/cirq/testing/consistent_unitary.py](cirq-core/cirq/testing/consistent_unitary.py)
- [cirq-core/cirq/testing/consistent_unitary_test.py](cirq-core/cirq/testing/consistent_unitary_test.py)
- [cirq-core/cirq/testing/repr_pretty_tester.py](cirq-core/cirq/testing/repr_pretty_tester.py)
- [cirq-core/cirq/testing/repr_pretty_tester_test.py](cirq-core/cirq/testing/repr_pretty_tester_test.py)
- [cirq-core/cirq/testing/sample_gates.py](cirq-core/cirq/testing/sample_gates.py)
- [cirq-core/cirq/value/abc_alt_test.py](cirq-core/cirq/value/abc_alt_test.py)
- [cirq-web/cirq_web/src/bloch_sphere/components/meridians_test.ts](cirq-web/cirq_web/src/bloch_sphere/components/meridians_test.ts)
- [cirq-web/cirq_web/src/bloch_sphere/components/scene.ts](cirq-web/cirq_web/src/bloch_sphere/components/scene.ts)
- [cirq-web/cirq_web/src/bloch_sphere/main.ts](cirq-web/cirq_web/src/bloch_sphere/main.ts)
- [cirq-web/cirq_web/src/circuit/main.ts](cirq-web/cirq_web/src/circuit/main.ts)
- [dev_tools/__init__.py](dev_tools/__init__.py)
- [dev_tools/bash_scripts_test.py](dev_tools/bash_scripts_test.py)
- [dev_tools/check.py](dev_tools/check.py)
- [dev_tools/env_tools.py](dev_tools/env_tools.py)
- [dev_tools/git_env_tools.py](dev_tools/git_env_tools.py)
- [dev_tools/incremental_coverage.py](dev_tools/incremental_coverage.py)
- [dev_tools/packaging/generate-dev-version-id.sh](dev_tools/packaging/generate-dev-version-id.sh)
- [dev_tools/packaging/packaging_test.sh](dev_tools/packaging/packaging_test.sh)
- [dev_tools/packaging/produce-package.sh](dev_tools/packaging/produce-package.sh)
- [dev_tools/packaging/verify-published-package.sh](dev_tools/packaging/verify-published-package.sh)
- [dev_tools/prepared_env.py](dev_tools/prepared_env.py)
- [dev_tools/shell_tools.py](dev_tools/shell_tools.py)
- [dev_tools/shell_tools_test.py](dev_tools/shell_tools_test.py)

</details>



This page documents the development and testing infrastructure for the Cirq quantum computing framework. It provides guidance on setting up a development environment, running tests locally, understanding the continuous integration (CI) system, and contributing to the codebase.

## Overview of Development and Testing Infrastructure

Cirq uses a comprehensive development and testing infrastructure to maintain code quality and ensure that changes don't break existing functionality. The infrastructure includes:

- Local development tools and scripts for testing and code quality.
- Continuous integration pipelines that automatically test changes.
- Specialized testing for Jupyter notebooks.
- Tools for building, packaging, and releasing Cirq.

Sources: [CONTRIBUTING.md:104-112](), [check/all:1-27]()

## Development Environment Setup

### Cloning the Repository

```bash
git clone https://github.com/quantumlib/Cirq.git
cd Cirq
```

For contributors, it's recommended to fork the repository and clone your fork instead. [CONTRIBUTING.md:37-49]()

### Git Setup

Configure git to ignore large refactoring revisions when using blame:

```bash
git config blame.ignoreRevsFile .git-blame-ignore-revs
```

### System Dependencies

Cirq requires several system-level dependencies for its development tools, including `shellcheck`, `docker`, and `virtualenv`. These are managed via `apt` on supported Linux distributions.

### Python Environment

Create and configure a Python virtual environment. It is recommended to use `pip` to install the requirements found in `dev_tools/requirements/`. [dev_tools/packaging/verify-published-package.sh:73-78]()

Verify your setup by running tests:

```bash
./check/pytest .
```

### Editable Installation

To install Cirq in editable mode for development, use `pip install -e` on the sub-packages like `cirq-core`, `cirq-google`, etc.

Sources: [CONTRIBUTING.md:99-102](), [dev_tools/packaging/verify-published-package.sh:73-82]()

## Continuous Integration System

Cirq uses GitHub Actions for automated testing of pull requests and branches.

### CI Architecture

```mermaid
graph TD
    subgraph "Natural Language Space (Triggers)"
        PR["Pull Request"]
        Daily["Daily Schedule"]
        Push["Push to Main"]
    end
    
    subgraph "Code Entity Space (CI Logic)"
        PR --> CI_YML[".github/workflows/ci.yml"]
        Daily --> DAILY_YML[".github/workflows/ci-daily.yml"]
        Push --> RELEASE_YML[".github/workflows/release-main.yml"]
        
        CI_YML --> PytestCheck["check/pytest"]
        CI_YML --> MypyCheck["check/mypy"]
        CI_YML --> PylintCheck["check/pylint"]
        CI_YML --> FormatCheck["check/format-incremental"]
        CI_YML --> NotebookCheck["dev_tools/notebooks/notebook_test.py"]
        
        RELEASE_YML --> ProducePkg["dev_tools/packaging/produce-package.sh"]
        RELEASE_YML --> VerifyPkg["dev_tools/packaging/verify-published-package.sh"]
    end
```

Sources: [check/pytest:1-34](), [check/mypy:1-17](), [check/format-incremental:1-142](), [dev_tools/packaging/produce-package.sh:1-50](), [dev_tools/packaging/verify-published-package.sh:1-105]()

For details, see [Continuous Integration](#10.1).

## Local Testing Tools

Cirq provides scripts in the `check/` directory to run tests locally. These scripts help developers verify changes before submitting pull requests.

### Fast Checks

For quick validation during development:

- **Format checking for changed lines**: Uses `black` and `isort` to verify only modified files. [check/format-incremental:1-142]()
  ```bash
  ./check/format-incremental [--apply] [BASE_REVISION]
  ```
- **Run tests only for changed files**: Automatically identifies and runs tests associated with modified `.py` files. [check/pytest-changed-files:1-92]()
  ```bash
  ./check/pytest-changed-files [BASE_REVISION]
  ```
- **Type checking**: Runs `mypy` across the repository. [check/mypy:1-17]()
  ```bash
  ./check/mypy
  ```

### Thorough Checks

For more comprehensive testing:

- **Full Pytest Suite**: Runs all tests in parallel by default using `pytest-xdist`. [check/pytest:19-25]()
  ```bash
  ./check/pytest
  ```
- **Incremental Coverage**: Identifies lines that were changed but are not covered by tests. [check/pytest-and-incremental-coverage:1-98](), [dev_tools/incremental_coverage.py:62-117]()
  ```bash
  ./check/pytest-and-incremental-coverage [BASE_REVISION]
```
- **Run All CI Checks**: Runs a suite of checks (lint, format, tests, mypy) to approximate CI. [check/all:1-131]()
  ```bash
  ./check/all
  ```

Sources: [check/format-incremental:1-142](), [check/pytest-changed-files:1-92](), [check/pytest:1-34](), [check/all:1-131](), [dev_tools/incremental_coverage.py:1-191]()

## Notebook Testing System

Jupyter notebooks are an important part of Cirq's documentation. The testing infrastructure ensures they remain functional as the codebase evolves.

### Notebook Testing Workflow

```mermaid
graph TD
    subgraph "Notebook Execution"
        NB["*.ipynb"] --> Papermill["Papermill Engine"]
    end
    
    subgraph "Verification Tools"
        Papermill --> NB_Test["dev_tools/notebooks/notebook_test.py"]
        NB_Test --> CI["GitHub Actions"]
    end
    
    subgraph "Isolation"
        Isolated["dev_tools/notebooks/isolated_notebook_test.py"] --> Venv["Virtualenv"]
        Venv --> PipInstall["pip install cirq"]
    end
```

For details, see [Notebook Testing](#10.2).

Sources: [dev_tools/packaging/verify-published-package.sh:88-105]()

## Performance Benchmarks

Cirq includes a benchmarking suite to track the performance of core operations like circuit construction, simulation, and serialization.

For details, see [Performance Benchmarks](#10.3).

Sources: [dev_tools/incremental_coverage.py:32-32]()

## Release Process

Cirq releases are automated and verified through specialized scripts that test the package in clean environments.

- **Package Production**: `dev_tools/packaging/produce-package.sh` generates the distribution wheels. [dev_tools/packaging/produce-package.sh:1-50]()
- **Verification**: `dev_tools/packaging/verify-published-package.sh` creates a fresh virtual environment, installs the package from PyPI (Test or Prod), and runs the full test suite against the installed artifacts. [dev_tools/packaging/verify-published-package.sh:64-96]()

Sources: [dev_tools/packaging/produce-package.sh:1-50](), [dev_tools/packaging/verify-published-package.sh:1-105]()

## Testing Utilities

The `cirq.testing` module provides a rich set of assertions and helpers for writing quantum-specific tests:

| Utility | Purpose |
| :--- | :--- |
| `EqualsTester` | Validates `__eq__`, `__ne__`, and `__hash__` implementations. [cirq-core/cirq/testing/__init__.py:79]() |
| `assert_allclose_up_to_global_phase` | Compares unitaries while ignoring global phase differences. [cirq-core/cirq/testing/__init__.py:97]() |
| `assert_implements_consistent_protocols` | Ensures a gate correctly implements expected protocols (unitary, decomposition, etc.). [cirq-core/cirq/testing/__init__.py:59]() |
| `assert_json_roundtrip_works` | Verifies that an object can be serialized to and deserialized from JSON. [cirq-core/cirq/testing/__init__.py:94]() |
| `random_circuit` | Generates random circuits for fuzz testing. [cirq-core/cirq/testing/__init__.py:121]() |

Sources: [cirq-core/cirq/testing/__init__.py:15-147]()

---

# Page: Continuous Integration

# Continuous Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ci-daily.yml](.github/workflows/ci-daily.yml)
- [.github/workflows/ci-monitoring.yml](.github/workflows/ci-monitoring.yml)
- [.github/workflows/ci-weekly.yml](.github/workflows/ci-weekly.yml)
- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.github/workflows/cifuzz.yml](.github/workflows/cifuzz.yml)
- [.github/workflows/pr-labeler.yaml](.github/workflows/pr-labeler.yaml)
- [.github/workflows/release-main.yml](.github/workflows/release-main.yml)
- [.github/workflows/scorecard-scanner.yaml](.github/workflows/scorecard-scanner.yaml)
- [.github/workflows/stale.yml](.github/workflows/stale.yml)
- [check/all](check/all)
- [check/doctest](check/doctest)
- [check/format-incremental](check/format-incremental)
- [check/mypy](check/mypy)
- [check/pylint](check/pylint)
- [check/pylint-changed-files](check/pylint-changed-files)
- [check/pytest](check/pytest)
- [check/pytest-and-incremental-coverage](check/pytest-and-incremental-coverage)
- [check/pytest-changed-files](check/pytest-changed-files)
- [check/pytest-changed-files-and-incremental-coverage](check/pytest-changed-files-and-incremental-coverage)
- [cirq-google/requirements.txt](cirq-google/requirements.txt)
- [dev_tools/bash_scripts_test.py](dev_tools/bash_scripts_test.py)
- [dev_tools/requirements/deps/format.txt](dev_tools/requirements/deps/format.txt)
- [dev_tools/requirements/deps/mypy.txt](dev_tools/requirements/deps/mypy.txt)
- [dev_tools/requirements/deps/protos.txt](dev_tools/requirements/deps/protos.txt)
- [dev_tools/requirements/deps/ruff.txt](dev_tools/requirements/deps/ruff.txt)

</details>



This document details the Continuous Integration (CI) system used in the Cirq repository. It covers the CI workflows, their configuration, and how they ensure code quality through automated testing, linting, type checking, security scanning, and performance monitoring.

For information about notebook testing specifically, see [Notebook Testing](10.2).

## CI System Overview

Cirq uses GitHub Actions for implementing its CI pipelines. The system runs checks on every pull request, periodically through scheduled workflows, and during release processes.

### Workflow Types

CI Pipeline Architecture:

```mermaid
flowchart TD
    subgraph "Trigger Events"
        pull_request["Pull Requests"]
        daily["Daily Schedule"]
        weekly["Weekly Schedule"]
        merge_main["Merge to Main"]
    end

    subgraph "GitHub Action Workflows"
        main_ci["Main CI Pipeline\n.github/workflows/ci.yml"]
        daily_ci["Daily CI Pipeline\n.github/workflows/ci-daily.yml"]
        weekly_ci["Weekly CI Pipeline\n.github/workflows/ci-weekly.yml"]
        release["Release Pipeline\n.github/workflows/release-main.yml"]
        monitoring["Monitoring Pipeline\n.github/workflows/ci-monitoring.yml"]
    end

    pull_request --> main_ci
    daily --> daily_ci
    weekly --> weekly_ci
    merge_main --> release
    merge_main --> main_ci
    merge_main --> monitoring
```

Sources: [.github/workflows/ci.yml:3-12](), [.github/workflows/ci-daily.yml:3-6](), [.github/workflows/ci-weekly.yml:3-6](), [.github/workflows/release-main.yml:3-6](), [.github/workflows/ci-monitoring.yml:7-12]()

### Main CI Workflow Jobs

The main CI workflow executes a comprehensive suite of validation jobs:

```mermaid
flowchart TD
    subgraph "Code Quality"
        format["Format Check\ncheck/format-incremental"]
        lint["Lint Check\ncheck/pylint"]
        mypy["Type Check\ncheck/mypy"]
        shellcheck["Shell Check\ncheck/shellcheck"]
    end
    
    subgraph "Testing"
        quick_test["Misc Checks\ncheck/misc"]
        changed_files["Changed Files Test\ncheck/pytest-changed-files"]
        pytest["Pytest Ubuntu\ncheck/pytest"]
        isolated_modules["Isolated Modules Test\ndev_tools/packaging/isolated_packages_test.py"]
    end
    
    subgraph "Documentation"
        doc_test["Doc Test\ncheck/doctest"]
        nbformat["Notebook Format\ncheck/nbformat"]
    end
    
    subgraph "Build & Packaging"
        packaging_test["Packaging Test\n./dev_tools/packaging/packaging_test.sh"]
    end
```

Sources: [.github/workflows/ci.yml:22-190]()

## Job Execution Environment

The CI pipeline runs jobs across multiple environments to ensure cross-platform compatibility. While PRs focus on Ubuntu, daily runs expand coverage.

| Environment | Python Versions | Purpose |
|-------------|----------------|---------|
| Ubuntu 22.04 | 3.11 | Primary PR validation platform [[.github/workflows/ci.yml:197-200]()] |
| Ubuntu 22.04 | 3.11, 3.12, 3.13, 3.14 | Daily extended testing [[.github/workflows/ci-daily.yml:24]()] |
| Windows 2022 | 3.11, 3.12, 3.13, 3.14 | Windows compatibility [[.github/workflows/ci-daily.yml:54-55]()] |
| MacOS 15 | 3.11, 3.12, 3.13 | MacOS compatibility [[.github/workflows/ci-daily.yml:83-84]()] |

Sources: [.github/workflows/ci.yml:197-200](), [.github/workflows/ci-daily.yml:24-84]()

## Key CI Checks

### 1. Static Analysis and Formatting

Cirq enforces strict formatting and typing rules. The `format` job uses `isort` and `black` to ensure consistent style across Python files and Jupyter notebooks.

```mermaid
flowchart LR
    source["Source Code"] --> isort_check["isort\n(Import Sorting)"]
    isort_check --> black_check["black\n(Code Formatting)"]
    black_check --> mypy_check["mypy\n(Type Checking)"]
    mypy_check --> ruff_pylint["ruff & pylint\n(Linting)"]
```

*   **Formatting**: The `check/format-incremental` script identifies changed `.py` and `.ipynb` files and runs `isort` followed by `black` [[check/format-incremental:83-142]()].
*   **Type Checking**: The `check/mypy` script uses `mypy==2.1.0` along with protobuf and requests stubs [[dev_tools/requirements/deps/mypy.txt:1-7]()].
*   **Linting**: Uses `ruff` for fast checks and `pylint` for deeper analysis [[.github/workflows/ci.yml:128-131]()].

Sources: [check/format-incremental:83-142](), [.github/workflows/ci.yml:72-87](), [.github/workflows/ci.yml:110-131](), [dev_tools/requirements/deps/mypy.txt:1-7]()

### 2. Testing Strategies

Cirq employs several testing strategies to balance speed and coverage:

*   **Changed Files Test**: The `check/pytest-changed-files` script uses `git diff` to identify and run only the tests affected by current changes [[.github/workflows/ci.yml:108-109]()].
*   **Isolated Module Testing**: The `isolated-modules` job ensures that each Cirq sub-package (e.g., `cirq-core`, `cirq-google`) can be installed and tested in isolation from the others [[.github/workflows/ci.yml:175-190]()].
*   **Fuzz Testing**: The `CIFuzz` workflow performs continuous fuzz testing on pull requests targeting `cirq-*` directories using `google/oss-fuzz` [[.github/workflows/cifuzz.yml:1-57]()].

Sources: [.github/workflows/ci.yml:88-109](), [.github/workflows/ci.yml:175-190](), [.github/workflows/cifuzz.yml:1-57]()

### 3. Security and Monitoring

*   **Security Scanning**: The `scorecard-scanner.yaml` workflow (mentioned in cluster) performs security audits.
*   **Performance Monitoring**: The `ci-monitoring.yml` workflow runs on every push to `main` and on new tags. It tracks the duration of the 20 slowest tests and persists the results in a JUnit XML report [[.github/workflows/ci-monitoring.yml:8-57]()].

Sources: [.github/workflows/ci-monitoring.yml:8-57]()

## Release Pipeline

When code is merged to `main`, a development release is automatically triggered, provided the PR does not carry the `ci/no-release` label [[.github/workflows/release-main.yml:30-42]()].

```mermaid
flowchart TD
    merge["Push to main"] --> check_labels["Check 'ci/no-release' Label"]
    check_labels -- "Label absent" --> gen_version["Generate Dev Version\ngenerate-dev-version-id.sh"]
    gen_version --> build["Build Wheels\nproduce-package.sh"]
    build --> diff_check["Compare with Previous Build"]
    diff_check -- "Different" --> upload["Upload to PyPI\ntwine upload"]
    diff_check -- "Identical" --> skip["Skip Release"]
```

The pipeline includes a safety check that compares the newly built wheels against the build from the previous commit; if they are identical, the release is skipped to avoid redundant PyPI versions [[.github/workflows/release-main.yml:69-78]()].

Sources: [.github/workflows/release-main.yml:30-80](), [dev_tools/packaging/generate-dev-version-id.sh:1-53]()

## Maintenance Workflows

### Stale Issue Management
The `stale.yml` workflow runs daily to manage project health [[.github/workflows/stale.yml:18-20]()]:
*   **Stale Threshold**: 90 days of inactivity [[.github/workflows/stale.yml:32]()].
*   **Closing Threshold**: 60 additional days after being marked stale [[.github/workflows/stale.yml:34]()].
*   **Exemptions**: Labels like `kind/design-issue`, `roadmap`, and `triage/accepted` prevent automatic stale marking [[.github/workflows/stale.yml:40-55]()].

### PR Labeler
The `pr-labeler.yaml` workflow automatically labels PRs based on size using the `dev_tools/ci/size-labeler.sh` script [[.github/workflows/pr-labeler.yaml:51-77]()]. It also converts Dependabot PRs to drafts and adds a `status/on-hold` label [[.github/workflows/pr-labeler.yaml:79-98]()].

Sources: [.github/workflows/stale.yml:18-55](), [.github/workflows/pr-labeler.yaml:51-98]()

---

# Page: Notebook Testing

# Notebook Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/dependabot.yml](.github/dependabot.yml)
- [dev_tools/conftest.py](dev_tools/conftest.py)
- [dev_tools/docs/build_api_docs.py](dev_tools/docs/build_api_docs.py)
- [dev_tools/notebooks/__init__.py](dev_tools/notebooks/__init__.py)
- [dev_tools/notebooks/isolated_notebook_test.py](dev_tools/notebooks/isolated_notebook_test.py)
- [dev_tools/notebooks/notebook_test.py](dev_tools/notebooks/notebook_test.py)
- [dev_tools/notebooks/utils.py](dev_tools/notebooks/utils.py)
- [dev_tools/notebooks/utils_test.py](dev_tools/notebooks/utils_test.py)
- [dev_tools/packaging/isolated_packages_test.py](dev_tools/packaging/isolated_packages_test.py)
- [dev_tools/pylint_copyright_checker.py](dev_tools/pylint_copyright_checker.py)
- [dev_tools/requirements/deps/cirq-all-no-contrib.txt](dev_tools/requirements/deps/cirq-all-no-contrib.txt)
- [dev_tools/requirements/deps/notebook.txt](dev_tools/requirements/deps/notebook.txt)
- [dev_tools/requirements/deps/pylint.txt](dev_tools/requirements/deps/pylint.txt)
- [dev_tools/requirements/deps/tensorflow-docs.txt](dev_tools/requirements/deps/tensorflow-docs.txt)
- [docs/build/interop.ipynb](docs/build/interop.ipynb)
- [docs/google/internal_gates.ipynb](docs/google/internal_gates.ipynb)
- [docs/hardware/aqt/getting_started.ipynb](docs/hardware/aqt/getting_started.ipynb)
- [docs/noise/qcvv/parallel_xeb.ipynb](docs/noise/qcvv/parallel_xeb.ipynb)

</details>



This page documents the automated testing framework used to ensure that the tutorial and example Jupyter notebooks in the Cirq repository remain functional as the codebase evolves. Notebook testing is an essential part of Cirq's quality assurance process, as the notebooks serve both as documentation and as functional examples for users.

## Purpose

The notebook testing system ensures that:

1. All tutorial and example notebooks execute successfully [dev_tools/notebooks/notebook_test.py:107-108]().
2. Notebooks install Cirq conditionally if they cannot import it [dev_tools/notebooks/isolated_notebook_test.py:17-18]().
3. Notebooks remain compatible with released versions of Cirq [dev_tools/notebooks/isolated_notebook_test.py:18-20]().
4. Notebooks don't break when the codebase changes [dev_tools/notebooks/notebook_test.py:19-20]().

The system supports two types of testing approaches to achieve comprehensive coverage of different use cases.

Sources: [dev_tools/notebooks/isolated_notebook_test.py:15-26](), [dev_tools/notebooks/notebook_test.py:15-21]()

## Types of Notebook Tests

Cirq uses two complementary approaches for testing notebooks:

### Continuous Notebook Tests

These tests run for all notebooks against the current branch. They assume that notebooks will not install Cirq if it is already on the `PYTHONPATH`. This ensures that notebooks are working with the latest development version of the code [dev_tools/notebooks/notebook_test.py:17-20]().

```mermaid
flowchart TD
    subgraph "Continuous Notebook Testing (notebook_test.py)"
        A["list_all_notebooks()"] --> B["filter_notebooks()"]
        B --> C["test_notebooks_against_cirq_head()"]
        C --> D["Execute via papermill"]
        D --> E["Verify Result"]
    end
```

Sources: [dev_tools/notebooks/notebook_test.py:15-21](), [dev_tools/notebooks/notebook_test.py:103-106]()

### Isolated Notebook Tests

These tests focus on the installation path by exercising each notebook in an isolated virtual environment. This verifies that the conditional installation logic (`!pip install cirq`) works correctly for end users [dev_tools/notebooks/isolated_notebook_test.py:17-20]().

```mermaid
flowchart TD
    subgraph "Isolated Notebook Testing (isolated_notebook_test.py)"
        E["_list_changed_notebooks()"] --> F["filter_notebooks()"]
        F --> G["cloned_env() fixture"]
        G --> H["_rewrite_and_run_notebook()"]
        H --> I["papermill execution"]
        I --> J["Cleanup"]
    end
```

Sources: [dev_tools/notebooks/isolated_notebook_test.py:15-26](), [dev_tools/notebooks/isolated_notebook_test.py:136-174]()

## Test Architecture and Components

The notebook testing system consists of several key components that work together to identify, prepare, execute, and verify notebooks.

```mermaid
classDiagram
    class NotebookUtils {
        +list_all_notebooks()
        +filter_notebooks()
        +rewrite_notebook()
        +create_parallel_scheduler()
    }

    class IsolatedTesting {
        +NOTEBOOKS_DEPENDING_ON_UNRELEASED_FEATURES
        +_list_changed_notebooks()
        +_rewrite_and_run_notebook()
    }

    class ContinuousTesting {
        +require_packages_not_changed()
        +env_with_temporary_pip_target()
        +test_notebooks_against_cirq_head()
    }

    NotebookUtils <.. IsolatedTesting : uses
    NotebookUtils <.. ContinuousTesting : uses
```

Sources: [dev_tools/notebooks/isolated_notebook_test.py:27-41](), [dev_tools/notebooks/notebook_test.py:22-38](), [dev_tools/notebooks/utils.py:1-28]()

## Notebook Selection

### Finding Notebooks

The system uses `list_all_notebooks()` which calls `git ls-files *.ipynb` to find all notebooks in the repository [dev_tools/notebooks/utils.py:30-37]().

For isolated testing, the system often focuses on changed notebooks to save time. It uses `_find_base_revision()` to determine the Git merge base and `git diff` to list modified files [dev_tools/notebooks/isolated_notebook_test.py:88-109](). If the test file itself or dev tools requirements change, all notebooks are executed [dev_tools/notebooks/isolated_notebook_test.py:110-115]().

Sources: [dev_tools/notebooks/utils.py:30-40](), [dev_tools/notebooks/isolated_notebook_test.py:88-116]()

### Skip Lists

Some notebooks are excluded from testing, such as those requiring vendor-specific authentication (AQT, IonQ, Azure) or those that are too computationally expensive [dev_tools/notebooks/notebook_test.py:39-52]().

```python
SKIP_NOTEBOOKS = [
    '**/aqt/*.ipynb',
    '**/azure-quantum/*.ipynb',
    '**/ionq/*.ipynb',
    'examples/advanced/*quantum_utility*',
    # ...
]
```

Sources: [dev_tools/notebooks/isolated_notebook_test.py:54-73](), [dev_tools/notebooks/notebook_test.py:39-52]()

## Test Execution Process

### Notebook Preparation and Rewriting

Notebooks can be modified before execution to make them faster or compatible with testing environments. The `rewrite_notebook()` function looks for a corresponding `.tst` file containing `pattern->replacement` rules [dev_tools/notebooks/utils.py:64-88](). These replacements are applied to a temporary copy of the notebook [dev_tools/notebooks/utils.py:108-124]().

Sources: [dev_tools/notebooks/utils.py:64-124]()

### Virtual Environment Management

The `cloned_env` fixture in `dev_tools/conftest.py` manages virtual environments for isolated tests. It creates a prototype environment with base packages like `papermill` and `jupyter` and then uses `virtualenv-clone` to provide a fresh environment for each test case [dev_tools/conftest.py:55-110]().

Sources: [dev_tools/conftest.py:55-138](), [dev_tools/notebooks/isolated_notebook_test.py:79-85]()

### Papermill Scheduler

To prevent kernel crashes when running many notebooks in parallel (especially with `pytest-xdist`), Cirq uses a `papermill_scheduler`. This fixture, created via `create_parallel_scheduler`, synchronizes the start times of papermill executions using a shared queue file and a minimum interval [dev_tools/notebooks/utils.py:127-153]().

Sources: [dev_tools/notebooks/utils.py:127-175](), [dev_tools/conftest.py:142-149]()

### Notebook Execution

Execution is performed using the `papermill` command-line tool, which runs the notebook and saves the output to a new file in the `out/` directory for inspection [dev_tools/notebooks/notebook_test.py:120-123]().

```python
cmd = f'papermill "{rewritten_notebook_path}" "{REPO_ROOT/out_path}" {papermill_flags}'
```

Sources: [dev_tools/notebooks/notebook_test.py:120-123](), [dev_tools/notebooks/isolated_notebook_test.py:150-154]()

## Notebook Structure Requirements

For notebooks to be testable, they should follow the conditional installation pattern:

```python
try:
    import cirq
except ImportError:
    print("installing cirq...")
    !pip install --quiet cirq
```

This pattern is essential for the isolated notebook tests to pass, as they start in an environment where Cirq is not yet installed [dev_tools/notebooks/isolated_notebook_test.py:17-18]().

Sources: [docs/build/interop.ipynb:73-78](), [dev_tools/notebooks/isolated_notebook_test.py:17-18]()

## Troubleshooting Notebook Test Failures

When a notebook test fails:

1. **Check Output**: The failed notebook is saved in the `out/` directory [dev_tools/notebooks/notebook_test.py:142-145]().
2. **Examine Logs**: In GitHub Actions, the output notebooks can be downloaded as workflow artifacts named `notebook-outputs` [dev_tools/notebooks/notebook_test.py:144-145]().
3. **Check Dependencies**: Ensure any new dependencies are added to `PACKAGES` in `isolated_notebook_test.py` [dev_tools/notebooks/isolated_notebook_test.py:79-85]() or the relevant requirements file [dev_tools/requirements/deps/notebook.txt:1-12]().

Sources: [dev_tools/notebooks/notebook_test.py:140-146](), [dev_tools/notebooks/isolated_notebook_test.py:79-85]()

---

# Page: Performance Benchmarks

# Performance Benchmarks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [benchmarks/README.md](benchmarks/README.md)
- [benchmarks/dynamical_decoupling_perf.py](benchmarks/dynamical_decoupling_perf.py)
- [benchmarks/phased_x_z_gate_perf.py](benchmarks/phased_x_z_gate_perf.py)
- [cirq-core/cirq/contrib/svg/svg.py](cirq-core/cirq/contrib/svg/svg.py)
- [cirq-core/cirq/contrib/svg/svg_test.py](cirq-core/cirq/contrib/svg/svg_test.py)
- [cirq-core/cirq/interop/quirk/url_to_circuit.py](cirq-core/cirq/interop/quirk/url_to_circuit.py)
- [cirq-core/cirq/ops/phased_x_gate.py](cirq-core/cirq/ops/phased_x_gate.py)
- [cirq-core/cirq/ops/phased_x_gate_test.py](cirq-core/cirq/ops/phased_x_gate_test.py)
- [cirq-core/cirq/ops/phased_x_z_gate.py](cirq-core/cirq/ops/phased_x_z_gate.py)
- [cirq-core/cirq/ops/phased_x_z_gate_test.py](cirq-core/cirq/ops/phased_x_z_gate_test.py)
- [cirq-core/cirq/transformers/dynamical_decoupling.py](cirq-core/cirq/transformers/dynamical_decoupling.py)
- [cirq-core/cirq/transformers/dynamical_decoupling_test.py](cirq-core/cirq/transformers/dynamical_decoupling_test.py)
- [cirq-core/cirq/transformers/routing/initial_mapper.py](cirq-core/cirq/transformers/routing/initial_mapper.py)
- [dev_tools/profiling/benchmark_serializers.py](dev_tools/profiling/benchmark_serializers.py)
- [dev_tools/profiling/benchmark_serializers_test.py](dev_tools/profiling/benchmark_serializers_test.py)
- [dev_tools/profiling/benchmark_simulators.py](dev_tools/profiling/benchmark_simulators.py)
- [dev_tools/profiling/benchmark_simulators_test.py](dev_tools/profiling/benchmark_simulators_test.py)
- [examples/bb84.py](examples/bb84.py)

</details>



Performance benchmarking in Cirq ensures that core operations—such as circuit construction, simulation, serialization, and transformations—remain efficient as the codebase evolves. The infrastructure primarily utilizes `pytest-benchmark` for automated regression testing and dedicated profiling scripts for deep-dive analysis.

## Benchmarking Infrastructure

Cirq employs a two-tiered approach to performance measurement:
1.  **Continuous Benchmarking**: Located in the `/benchmarks` directory, these use `pytest-benchmark` to track the performance of specific components like gates and transformers.
2.  **Ad-hoc Profiling**: Located in `dev_tools/profiling/`, these scripts are designed for manual execution to benchmark simulators and serializers across varying scales (e.g., increasing qubit counts).

Output from these tools is typically ignored by version control via `.gitignore` entries for `/.benchmarks/` and `/prof/` [[.gitignore:10-12]]().

### Key Benchmarked Components

| Component | Description | Source Reference |
| :--- | :--- | :--- |
| **Gates** | Performance of protocol implementations like `_unitary_` and `_has_stabilizer_effect_` for gates like `PhasedXZGate`. | [benchmarks/phased_x_z_gate_perf.py:21-64]() |
| **Simulators** | Execution time per gate for `DensityMatrixSimulator` and state vector simulations. | [dev_tools/profiling/benchmark_simulators.py:31-65]() |
| **Transformers** | Efficiency of circuit passes, such as adding dynamical decoupling sequences. | [benchmarks/dynamical_decoupling_perf.py]() |
| **Serializers** | Speed of converting circuits to/from formats like JSON or Protocol Buffers. | [dev_tools/profiling/benchmark_serializers.py]() |

## Gate Performance

The performance of fundamental gates is critical because they are invoked repeatedly during simulation and decomposition. For example, `PhasedXZGate` benchmarks compare the time taken to check stabilizer effects and compute unitaries for Clifford gates versus random gates.

### PhasedXZGate Benchmarking Logic
The `PhasedXZGate` [[cirq-core/cirq/ops/phased_x_z_gate.py:35]]() is a universal single-qubit gate. Its performance is tracked using `pytest.mark.benchmark` groups [[benchmarks/phased_x_z_gate_perf.py:21]]().

**Data Flow for Gate Benchmarking:**
1.  **Setup**: Generate a set of `PhasedXZGate` instances (e.g., from all 24 single-qubit Cliffords).
2.  **Execution**: The benchmark runner executes a lambda function (e.g., computing `cirq.unitary(g)`) multiple times.
3.  **Validation**: Asserts that the results are mathematically correct while recording timing statistics.

Sources: [benchmarks/phased_x_z_gate_perf.py:21-64](), [cirq-core/cirq/ops/phased_x_z_gate.py:35-53]()

## Simulator Benchmarking

Simulators are benchmarked by measuring the "seconds per gate" across a range of qubit counts. This helps identify the scaling limits of different simulation strategies.

### `benchmark_simulators.py` Implementation
The `simulate` function [[dev_tools/profiling/benchmark_simulators.py:31]]() constructs random circuits containing `PhasedXPowGate`, `ZPowGate`, and `CZPowGate` [[dev_tools/profiling/benchmark_simulators.py:37-50]](). It then executes either a unitary simulation via `final_state_vector` or a `DensityMatrixSimulator.run` call [[dev_tools/profiling/benchmark_simulators.py:58-63]]().

**Simulator Benchmark Architecture**
```mermaid
graph TD
    subgraph "Benchmark Script (benchmark_simulators.py)"
        START["main()"] --> PARSE["parse_arguments()"]
        PARSE --> LOOP["Loop: num_qubits"]
        LOOP --> SIM["simulate()"]
        SIM --> GEN["Random Circuit Generator"]
        GEN -->|Circuit| EXEC["Simulator Execution"]
        EXEC -->|Timing| RESULT["Print seconds_per_gate"]
    end

    subgraph "Cirq Core Entities"
        EXEC --> DS["DensityMatrixSimulator"]
        EXEC --> SV["StateVector Simulation"]
        GEN --> PX["PhasedXPowGate"]
        GEN --> CZP["CZPowGate"]
    end
```
Sources: [dev_tools/profiling/benchmark_simulators.py:31-80](), [cirq-core/cirq/ops/phased_x_gate.py:35]()

## Transformer Benchmarking

Circuit transformers, such as `add_dynamical_decoupling` [[cirq-core/cirq/transformers/dynamical_decoupling.py:15]](), are benchmarked to ensure that optimization passes do not become bottlenecks for large circuits.

### Dynamical Decoupling Performance
The transformer benchmarks evaluate the time taken to:
1.  Identify idle intervals on qubits [[cirq-core/cirq/transformers/dynamical_decoupling.py:127]]().
2.  Insert decoupling sequences (e.g., `X-Y-X-Y`) [[cirq-core/cirq/transformers/dynamical_decoupling.py:44]]().
3.  Merge adjacent single-qubit operations into `PhasedXZGate` to maintain circuit depth [[cirq-core/cirq/transformers/dynamical_decoupling.py:138]]().

**Transformer Benchmarking Logic**
```mermaid
graph LR
    subgraph "Transformer Logic"
        C["Circuit"] --> BUSY["_calc_busy_moment_range_of_each_qubit"]
        BUSY --> IDLE["Identify Idle Slots"]
        IDLE --> DD["Insert DD Sequence"]
        DD --> MERGE["_merge_single_qubit_ops_to_phxz"]
    end

    subgraph "Benchmark Metrics"
        MERGE --> T1["Execution Time"]
        MERGE --> T2["Memory Usage"]
    end
```
Sources: [cirq-core/cirq/transformers/dynamical_decoupling.py:15-147](), [benchmarks/dynamical_decoupling_perf.py]()

## Running and Interpreting Benchmarks

### Running Pytest Benchmarks
To run the standard benchmark suite:
```bash
pytest benchmarks/ --benchmark-only
```
This generates a summary table including:
*   **Min/Max/Mean**: Execution time for the function.
*   **Ops**: Operations per second.
*   **Iterations**: Number of times the function was called to get a stable measurement.

### Running Simulator Profiles
To profile simulator scaling:
```bash
python dev_tools/profiling/benchmark_simulators.py \
    --sim_type unitary \
    --min_num_qubits 4 \
    --max_num_qubits 20 \
    --num_gates 100
```
This outputs CSV-formatted data: `num_qubits,seconds per gate`, which can be used to visualize the exponential scaling of quantum simulation [[dev_tools/profiling/benchmark_simulators.py:75-79]]().

Sources: [dev_tools/profiling/benchmark_simulators.py:82-109](), [benchmarks/README.md]()

---

# Page: Documentation System

# Documentation System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cirq-core/cirq/testing/json.py](cirq-core/cirq/testing/json.py)
- [dev_tools/conf/apt-list-dev-tools.txt](dev_tools/conf/apt-list-dev-tools.txt)
- [dev_tools/docs/build_api_docs.py](dev_tools/docs/build_api_docs.py)
- [dev_tools/requirements/deps/tensorflow-docs.txt](dev_tools/requirements/deps/tensorflow-docs.txt)
- [docs/_book.yaml](docs/_book.yaml)
- [docs/_template.ipynb](docs/_template.ipynb)
- [docs/build/_index.yaml](docs/build/_index.yaml)
- [docs/build/ecosystem.md](docs/build/ecosystem.md)
- [docs/build/interop.ipynb](docs/build/interop.ipynb)
- [docs/build/pauli_observables.ipynb](docs/build/pauli_observables.ipynb)
- [docs/citation.md](docs/citation.md)
- [docs/dev/development.md](docs/dev/development.md)
- [docs/dev/gates.md](docs/dev/gates.md)
- [docs/dev/modules.md](docs/dev/modules.md)
- [docs/dev/notebooks.md](docs/dev/notebooks.md)
- [docs/dev/plotting.md](docs/dev/plotting.md)
- [docs/dev/rfc_process.md](docs/dev/rfc_process.md)
- [docs/dev/serialization.md](docs/dev/serialization.md)
- [docs/dev/style.md](docs/dev/style.md)
- [docs/dev/support.md](docs/dev/support.md)
- [docs/dev/triage.md](docs/dev/triage.md)
- [docs/dev/versions.md](docs/dev/versions.md)
- [docs/experiments/_index.yaml](docs/experiments/_index.yaml)
- [docs/experiments/variational_algorithm.ipynb](docs/experiments/variational_algorithm.ipynb)
- [docs/google/access.md](docs/google/access.md)
- [docs/google/calibration.md](docs/google/calibration.md)
- [docs/google/devices.md](docs/google/devices.md)
- [docs/google/engine.md](docs/google/engine.md)
- [docs/google/internal_gates.ipynb](docs/google/internal_gates.ipynb)
- [docs/google/specification.md](docs/google/specification.md)
- [docs/hardware/_index.yaml](docs/hardware/_index.yaml)
- [docs/hardware/aqt/getting_started.ipynb](docs/hardware/aqt/getting_started.ipynb)
- [docs/images/notebook_header.png](docs/images/notebook_header.png)
- [docs/noise/_index.yaml](docs/noise/_index.yaml)
- [docs/noise/qcvv/parallel_xeb.ipynb](docs/noise/qcvv/parallel_xeb.ipynb)
- [docs/noise/qcvv/xeb_theory.ipynb](docs/noise/qcvv/xeb_theory.ipynb)
- [docs/simulate/_index.yaml](docs/simulate/_index.yaml)
- [docs/start/install.md](docs/start/install.md)
- [docs/transform/_index.yaml](docs/transform/_index.yaml)

</details>



This page describes how Cirq's documentation is structured, maintained, and deployed. It outlines the organization of documentation files, the standards for writing and formatting documentation, the automated generation of API references, and the processes for testing and publishing documentation.

## Overview of Cirq's Documentation

Cirq provides comprehensive documentation through multiple channels:

1.  **API Reference Documentation**: Generated from docstrings in the code using `tensorflow-docs` [dev_tools/docs/build_api_docs.py:33-40]().
2.  **Tutorials and Guides**: Markdown and Jupyter Notebook files explaining concepts with examples.
3.  **Notebooks**: Interactive examples of Cirq features, often hosted as Colabs [docs/build/interop.ipynb:54-55]().
4.  **Landing Pages**: Overview pages for main documentation sections defined by `_index.yaml` files.

The documentation is hosted on the Google Quantum site and is designed for a technical audience ranging from quantum algorithm researchers to hardware engineers.

Sources: [docs/_book.yaml:16-283](), [dev_tools/docs/build_api_docs.py:15-24](), [docs/dev/development.md:271-312]()

## Documentation Structure and Organization

### Documentation File Organization

```mermaid
graph TD
    subgraph "Natural Language Space (Documentation Root)"
        docRoot["docs/"]
        
        docRoot --> book["_book.yaml (Navigation)"]
        docRoot --> startDir["start/ (Getting Started)"]
        docRoot --> buildDir["build/ (Construction)"]
        docRoot --> simDir["simulate/ (Simulation)"]
        docRoot --> transDir["transform/ (Transformers)"]
        docRoot --> hwDir["hardware/ (Hardware)"]
        docRoot --> noiseDir["noise/ (Noise Models)"]
        docRoot --> expDir["experiments/ (Experiments)"]
        docRoot --> devDir["dev/ (Contributor Guides)"]
        docRoot --> googleDir["google/ (Google Service)"]
    end

    subgraph "Code Entity Space (Maintainance Tools)"
        buildScript["dev_tools/docs/build_api_docs.py"]
        protoGen["dev_tools/build-protos.sh"]
        jsonTest["cirq-core/cirq/testing/json.py"]
    end

    book -.-> |"Defines Menu for"| quantumSite["Google Quantum AI Site"]
    buildScript --> |"Generates"| apiDocs["docs/api_docs/"]
```

The documentation is organized hierarchically. Each directory contains Markdown files for specific topics, and YAML files define landing pages for each section.

Sources: [docs/_book.yaml:16-283](), [dev_tools/docs/build_api_docs.py:43-53](), [docs/dev/development.md:158-161]()

### Navigation Structure

Cirq's documentation uses a hierarchical navigation structure defined in `_book.yaml` [docs/_book.yaml:16-18](), which organizes content for the "devsite" platform:

| Section | Purpose |
|---------|---------|
| **Start** | Installation, "Hello Qubit", and basics [docs/_book.yaml:28-40]() |
| **Build** | Qubits, Gates, and Circuit construction [docs/_book.yaml:46-73]() |
| **Simulate** | Exact/Noisy simulation and Quantum Virtual Machine [docs/_book.yaml:75-98]() |
| **Transform** | Circuit Transformers and Routing [docs/_book.yaml:100-109]() |
| **Hardware** | AQT, IonQ, Pasqal, and Google hardware integrations [docs/_book.yaml:111-160]() |
| **Noise** | XEB theory, characterization, and heatmaps [docs/_book.yaml:162-179]() |
| **Experiments** | Shor's, VQE, and textbook algorithm workshops [docs/_book.yaml:181-198]() |
| **Contribute** | Style guides, RFC process, and development setup [docs/_book.yaml:200-243]() |
| **Reference** | Generated Python API reference for all modules [docs/_book.yaml:245-281]() |

Sources: [docs/_book.yaml:20-283]()

## Documentation Content Standards

### Docstring and Type Annotation Format

Cirq uses Google-style docstrings with Markdown and LaTeX support. For technical precision, type annotations are strictly enforced.

```mermaid
graph TD
    subgraph "Docstring Structure (Code Entity Space)"
        docstring["Google-style Docstring"]
        
        docstring --> summary["One-line summary"]
        docstring --> typeCheck["TYPE_CHECKING guarded imports"]
        docstring --> latex["LaTeX equations ($$)"]
        docstring --> args["Args: Param descriptions"]
        docstring --> returns["Returns: Type & behavior"]
    end

    subgraph "Implementation (cirq-core)"
        typeChecking["typing.TYPE_CHECKING"]
        futureAnn["from __future__ import annotations"]
    end

    typeCheck --> typeChecking
    docstring --> futureAnn
```

To avoid circular dependencies while maintaining rich documentation, `cirq-core` uses `from __future__ import annotations` and guards top-level `cirq` imports inside `if TYPE_CHECKING:` blocks [docs/dev/style.md:87-99]().

Sources: [docs/dev/style.md:73-106](), [docs/dev/development.md:271-312]()

## Documentation Testing and Generation

### Reference Documentation Generation
The `dev_tools/docs/build_api_docs.py` script automates the creation of external API documentation. It uses `tensorflow_docs.api_generator` to process the following modules:
*   `cirq` (core) [dev_tools/docs/build_api_docs.py:92-129]()
*   `cirq_google` [dev_tools/docs/build_api_docs.py:202-214]()
*   `cirq_aqt`, `cirq_ionq`, `cirq_pasqal`, `cirq_web` [dev_tools/docs/build_api_docs.py:86-89]()

The generator filters unwanted inherited methods (e.g., from `networkx.DiGraph` for `CircuitDag`) to reduce noise in the reference docs [dev_tools/docs/build_api_docs.py:58-72]().

### Automated Testing
Documentation quality is enforced via CI:
*   **Doctest**: Runs `pytest` on code snippets within docstrings [docs/dev/development.md:166-169]().
*   **Notebook Testing**: Validates that Jupyter notebooks in `docs/` execute without error using `papermill` or specialized notebook testers [docs/dev/development.md:200-203]().
*   **Format Checks**: `ruff` and `pylint` ensure docstrings adhere to style guidelines [docs/dev/development.md:191-195]().

Sources: [dev_tools/docs/build_api_docs.py:15-133](), [docs/dev/development.md:162-204]()

## Sub-Topic Details

### Developer Guide
Provides granular details on the RFC process for major features [docs/dev/rfc_process.md:1-9]() and coding standards like timezone-aware datetimes [docs/dev/style.md:123-145]().
For details, see [Developer Guide](#11.1).

### Tutorials and Experiment Notebooks
Describes the collection of interactive content, ranging from `basics.ipynb` to complex algorithm implementations like Shor's algorithm [docs/_book.yaml:188-189]().
For details, see [Tutorials and Experiment Notebooks](#11.2).

## JSON Serialization Documentation
Cirq maintains strict documentation and testing for JSON serialization. Every public class must have a corresponding `.json` and `.repr` file in the package's `json_test_data` directory to ensure backwards compatibility [docs/dev/serialization.md:82-116]().
*   `_json_dict_`: Method defining the serialization schema [docs/dev/serialization.md:59-60]().
*   `_from_json_dict_`: Method defining the deserialization logic [docs/dev/serialization.md:78-79]().

Sources: [docs/dev/serialization.md:1-166](), [cirq-core/cirq/testing/json.py:1-50]()

---

# Page: Developer Guide

# Developer Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/SECURITY.md](.github/SECURITY.md)
- [CITATION.cff](CITATION.cff)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [SUPPORT.md](SUPPORT.md)
- [cirq-core/cirq/testing/json.py](cirq-core/cirq/testing/json.py)
- [dev_tools/conf/apt-list-dev-tools.txt](dev_tools/conf/apt-list-dev-tools.txt)
- [docs/_template.ipynb](docs/_template.ipynb)
- [docs/build/ecosystem.md](docs/build/ecosystem.md)
- [docs/build/pauli_observables.ipynb](docs/build/pauli_observables.ipynb)
- [docs/citation.md](docs/citation.md)
- [docs/dev/development.md](docs/dev/development.md)
- [docs/dev/gates.md](docs/dev/gates.md)
- [docs/dev/modules.md](docs/dev/modules.md)
- [docs/dev/notebooks.md](docs/dev/notebooks.md)
- [docs/dev/plotting.md](docs/dev/plotting.md)
- [docs/dev/rfc_process.md](docs/dev/rfc_process.md)
- [docs/dev/serialization.md](docs/dev/serialization.md)
- [docs/dev/style.md](docs/dev/style.md)
- [docs/dev/support.md](docs/dev/support.md)
- [docs/dev/triage.md](docs/dev/triage.md)
- [docs/dev/versions.md](docs/dev/versions.md)
- [docs/experiments/variational_algorithm.ipynb](docs/experiments/variational_algorithm.ipynb)
- [docs/google/access.md](docs/google/access.md)
- [docs/google/calibration.md](docs/google/calibration.md)
- [docs/google/devices.md](docs/google/devices.md)
- [docs/google/engine.md](docs/google/engine.md)
- [docs/google/specification.md](docs/google/specification.md)
- [docs/images/notebook_header.png](docs/images/notebook_header.png)
- [docs/start/install.md](docs/start/install.md)

</details>



This guide provides technical instructions for contributors to Cirq. It covers the project's coding standards, the process for proposing major features (RFCs), module organization, serialization requirements, and versioning policies.

## 1. Development Workflow and Coding Style

Cirq maintains high code quality through automated linting, type checking, and strict architectural patterns.

### 1.1 Python Standards
*   **Version Support**: Cirq supports Python 3.11 and later, following NEP 29 [docs/start/install.md:13-20]().
*   **Style Enforcement**: We use `Pylint` to enforce PEP 8 and `ruff` for fast linting [docs/dev/style.md:3-7](), [docs/dev/development.md:191]().
*   **Type Annotations**: All new code must include type annotations as defined by PEP 484 [docs/dev/style.md:73-80](). Use the `TYPE_CHECKING` pattern to avoid circular imports [docs/dev/style.md:93-102]().
*   **Import Conventions**: In implementation code, prefer importing the full module (e.g., `from cirq import ops`) to facilitate mocking [docs/dev/style.md:21-33](). In test code, use the top-level `import cirq` to mimic external usage [docs/dev/style.md:45-52]().

### 1.2 Testing Requirements
*   **Framework**: We use `pytest` [CONTRIBUTING.md:121]().
*   **Coverage**: New code should be covered by tests. Use `# pragma: no cover` for intentionally uncovered blocks [CONTRIBUTING.md:125-132]().
*   **Incremental Checks**: Developers can use `./check/format-incremental` and `./check/pylint-changed-files` to check only modified lines [docs/dev/development.md:182-191]().

**Sources**: [docs/dev/style.md:1-145](), [CONTRIBUTING.md:104-149](), [docs/dev/development.md:162-191](), [docs/start/install.md:13-20]()

---

## 2. Request for Comment (RFC) Process

Major features must undergo a formal design review before implementation.

### 2.1 What Requires an RFC?
An RFC is required for features that drastically change user experience, create new library dependencies, add new simulators/packages, or impact performance significantly [docs/dev/rfc_process.md:15-23]().

### 2.2 RFC Lifecycle
1.  **Drafting**: Use the [RFC template](https://tinyurl.com/cirq-rfc-template) in a Google Doc [docs/dev/rfc_process.md:7-8]().
2.  **Sponsorship**: Recruit a maintainer to act as a **Sponsor** [docs/dev/rfc_process.md:43-47]().
3.  **Review**: Present the design at the weekly "Cirq Cync" meeting [docs/dev/rfc_process.md:48-50]().
4.  **Implementation**: Once approved, implementation follows standard PR processes, ensuring backwards compatibility [docs/dev/rfc_process.md:85-96]().

**Sources**: [docs/dev/rfc_process.md:1-120]()

---

## 3. Module Organization and Versioning

Cirq is a metapackage composed of several modular subpackages.

### 3.1 Package Structure
| Module | Purpose |
| :--- | :--- |
| `cirq-core` | Fundamental abstractions (Circuit, Gate, Operation) and simulators. |
| `cirq-google` | Integration with Google's Quantum Computing Service and Sycamore devices. |
| `cirq-aqt`, `cirq-ionq`, `cirq-pasqal` | Hardware-specific integrations for other providers. |
| `cirq-web` | Web-based visualizations. |

### 3.2 Developer Installation
For development, you must install modules in an editable fashion individually:
`pip install -e ./cirq-core -e ./cirq-google ...` [docs/dev/development.md:143-151]().

**Sources**: [docs/dev/development.md:143-151](), [docs/dev/modules.md:1-20]()

---

## 4. Serialization Requirements

All public classes in Cirq must be serializable to JSON to support experiment persistence and remote execution.

### 4.1 Implementing Serialization
To make a class serializable, it must implement `_json_dict_` [docs/dev/serialization.md:59-60]().

#### Serialization Logic Flow
The following diagram illustrates how `cirq.to_json` and `cirq.read_json` interact with class methods.

**Title: JSON Serialization and Deserialization Flow**
```mermaid
graph TD
    subgraph "Serialization (to_json)"
        A["Object Instance"] --> B{"Has _json_dict_?"}
        B -- "Yes" --> C["Call _json_dict()"]
        B -- "No" --> D["Check Hardcoded Cases (NumPy, SymPy)"]
        C --> E["Recursive JSON encoding"]
        D --> E
    end

    subgraph "Deserialization (read_json)"
        F["JSON String"] --> G["json.loads with object_hook"]
        G --> H{"Contains 'cirq_type'?"}
        H -- "Yes" --> I["Lookup in json_resolver_cache.py"]
        I --> J{"Has _from_json_dict_?"}
        J -- "Yes" --> K["Call _from_json_dict(attrs)"]
        J -- "No" --> L["Call Constructor(**attrs)"]
    end
```
**Sources**: [docs/dev/serialization.md:58-80]()

### 4.2 Adding Test Data
Every serializable class must have test data in its module's `json_test_data` directory [docs/dev/serialization.md:106-108]():
1.  `class_name.repr`: A Python expression that reconstructs the object [docs/dev/serialization.md:109-114]().
2.  `class_name.json`: The expected JSON output [docs/dev/serialization.md:115-116]().

**Sources**: [docs/dev/serialization.md:81-117]()

---

## 5. Adding New Gates and Protocols

When adding a new gate, you must ensure it integrates with Cirq's protocol system and, if applicable, hardware specifications.

### 5.1 Protocol Implementation
Gates should implement relevant protocols (e.g., `_unitary_`, `_decompose_`, `_circuit_diagram_info_`) to work with simulators and transformers.

### 5.2 Hardware Integration (Google)
For Google hardware, gates must be defined in the `v2` protocol buffer format [docs/google/specification.md:13-14]().

**Title: Hardware Gate Validation and Execution**
```mermaid
graph LR
    subgraph "Logical Space"
        Circuit["cirq.Circuit"] --> Gate["cirq.Gate"]
    end

    subgraph "Hardware Space (cirq_google)"
        Gate --> Serializer["cirq_google.api.v2.Serializer"]
        Serializer --> Proto["Device Proto (GateSet)"]
        Proto --> Validator["GridDevice.validate_circuit()"]
    end

    Validator -- "Valid" --> Engine["cirq_google.Engine.run()"]
    Validator -- "Invalid" --> Error["ValueError"]
```
**Sources**: [docs/google/specification.md:15-31](), [docs/google/engine.md:112-119](), [docs/google/devices.md:102-109]()

### 5.3 Protocol Buffers
If you modify `cirq-google` APIs, you must rebuild the Python proto API using `dev_tools/build-protos.sh` [docs/dev/development.md:158-161]().

**Sources**: [docs/dev/development.md:154-161](), [docs/google/specification.md:1-130]()

---

# Page: Tutorials and Experiment Notebooks

# Tutorials and Experiment Notebooks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cirq-core/cirq/contrib/quimb/Cirq-to-Tensor-Networks.ipynb](cirq-core/cirq/contrib/quimb/Cirq-to-Tensor-Networks.ipynb)
- [cirq-core/cirq/contrib/quimb/Contract-a-Grid-Circuit.ipynb](cirq-core/cirq/contrib/quimb/Contract-a-Grid-Circuit.ipynb)
- [cirq-core/cirq/value/product_state_test.py](cirq-core/cirq/value/product_state_test.py)
- [cirq-google/cirq_google/engine/abstract_local_engine_test.py](cirq-google/cirq_google/engine/abstract_local_engine_test.py)
- [cirq-google/cirq_google/engine/abstract_local_processor.py](cirq-google/cirq_google/engine/abstract_local_processor.py)
- [cirq-google/cirq_google/engine/abstract_local_processor_test.py](cirq-google/cirq_google/engine/abstract_local_processor_test.py)
- [cirq-google/cirq_google/engine/qcs_notebook.py](cirq-google/cirq_google/engine/qcs_notebook.py)
- [cirq-google/cirq_google/engine/qcs_notebook_test.py](cirq-google/cirq_google/engine/qcs_notebook_test.py)
- [cirq-pasqal/cirq_pasqal/pasqal_gateset.py](cirq-pasqal/cirq_pasqal/pasqal_gateset.py)
- [cirq-pasqal/cirq_pasqal/pasqal_gateset_test.py](cirq-pasqal/cirq_pasqal/pasqal_gateset_test.py)
- [cirq-web/bloch_sphere_example.ipynb](cirq-web/bloch_sphere_example.ipynb)
- [cirq-web/circuit_example.ipynb](cirq-web/circuit_example.ipynb)
- [docs/build/circuits.ipynb](docs/build/circuits.ipynb)
- [docs/build/gates.ipynb](docs/build/gates.ipynb)
- [docs/build/protocols.ipynb](docs/build/protocols.ipynb)
- [docs/experiments/fourier_checking.ipynb](docs/experiments/fourier_checking.ipynb)
- [docs/experiments/fourier_checking.tst](docs/experiments/fourier_checking.tst)
- [docs/experiments/hidden_linear_function.ipynb](docs/experiments/hidden_linear_function.ipynb)
- [docs/experiments/quantum_walks.ipynb](docs/experiments/quantum_walks.ipynb)
- [docs/experiments/textbook_algorithms.ipynb](docs/experiments/textbook_algorithms.ipynb)
- [docs/gatezoo.ipynb](docs/gatezoo.ipynb)
- [docs/google/concepts.ipynb](docs/google/concepts.ipynb)
- [docs/hardware/azure-quantum/access.md](docs/hardware/azure-quantum/access.md)
- [docs/hardware/azure-quantum/getting_started_honeywell.ipynb](docs/hardware/azure-quantum/getting_started_honeywell.ipynb)
- [docs/hardware/azure-quantum/getting_started_ionq.ipynb](docs/hardware/azure-quantum/getting_started_ionq.ipynb)
- [docs/hardware/pasqal/getting_started.ipynb](docs/hardware/pasqal/getting_started.ipynb)
- [docs/hardware/qubit_picking.ipynb](docs/hardware/qubit_picking.ipynb)
- [docs/noise/qcvv/isolated_xeb.ipynb](docs/noise/qcvv/isolated_xeb.ipynb)
- [docs/simulate/noisy_simulation.ipynb](docs/simulate/noisy_simulation.ipynb)
- [docs/simulate/params.ipynb](docs/simulate/params.ipynb)
- [docs/simulate/quantum_virtual_machine.ipynb](docs/simulate/quantum_virtual_machine.ipynb)
- [docs/simulate/qvm_basic_example.ipynb](docs/simulate/qvm_basic_example.ipynb)
- [docs/simulate/qvm_builder_code.ipynb](docs/simulate/qvm_builder_code.ipynb)
- [docs/simulate/qvm_stabilizer_example.ipynb](docs/simulate/qvm_stabilizer_example.ipynb)
- [docs/simulate/virtual_engine_interface.ipynb](docs/simulate/virtual_engine_interface.ipynb)
- [docs/start/basics.ipynb](docs/start/basics.ipynb)
- [docs/start/best_practices.md](docs/start/best_practices.md)
- [docs/tutorials/google/colab.ipynb](docs/tutorials/google/colab.ipynb)
- [docs/tutorials/google/echoes.ipynb](docs/tutorials/google/echoes.ipynb)
- [docs/tutorials/google/spin_echoes.ipynb](docs/tutorials/google/spin_echoes.ipynb)
- [docs/tutorials/google/start.ipynb](docs/tutorials/google/start.ipynb)
- [docs/tutorials/google/visualizing_calibration_metrics.ipynb](docs/tutorials/google/visualizing_calibration_metrics.ipynb)

</details>



Cirq provides a comprehensive collection of Jupyter notebooks designed to guide users from basic quantum circuit construction to advanced hardware experiments and noise characterization. These notebooks serve as both educational resources and functional templates for research on Google's Quantum Computing Service (QCS) and other hardware platforms.

## 1. Getting Started and Basics

The foundational tutorials introduce the core concepts of Cirq, including the representation of qubits, gates, and operations.

*   **Cirq Basics**: Covers the creation of circuits using `cirq.NamedQubit`, `cirq.LineQubit`, and `cirq.GridQubit` [docs/start/basics.ipynb:116-120](). It distinguishes between a `cirq.Gate` (an abstract effect) and a `cirq.Operation` (a gate applied to specific qubits) [docs/start/basics.ipynb:181-186]().
*   **Gate Zoo**: Acts as a reference for standard single-qubit gates (Pauli $X, Y, Z$, Hadamard, $S, T$), rotation gates ($R_x, R_y, R_z$), and two-qubit gates such as `cirq.CZ`, `cirq.CNOT`, and `cirq.ISWAP` [docs/gatezoo.ipynb:104-211]().
*   **Colab Integration**: Provides a template for running Cirq within Google Colaboratory, including environment setup and repository cloning [docs/tutorials/google/colab.ipynb:99-125]().

**Sources:** [docs/start/basics.ipynb:1-186](), [docs/gatezoo.ipynb:1-211](), [docs/tutorials/google/colab.ipynb:1-125]()

## 2. Google Hardware and QCS Integration

These tutorials focus on the workflow for accessing Google's quantum hardware via the Quantum Engine API.

### 2.1 Connection and Authentication
Access is mediated through the `cirq_google` module. The primary entry point for notebook users is `get_qcs_objects_for_notebook`, which handles authentication and provides essential engine objects [cirq-google/cirq_google/engine/qcs_notebook.py:56-87]().

| Entity | Role | Source |
| :--- | :--- | :--- |
| `authenticate_user` | Handles OAuth2 flow for Google Cloud | [cirq-google/cirq_google/engine/qcs_notebook.py:143-183]() |
| `QCSObjectsForNotebook` | Dataclass containing Engine, Processor, and Sampler | [cirq-google/cirq_google/engine/qcs_notebook.py:34-54]() |
| `get_engine` | Factory for `AbstractEngine` instances | [cirq-google/cirq_google/engine/qcs_notebook.py:101]() |

### 2.2 Quantum Virtual Machine (QVM)
The QVM mimics Google quantum processors using simulation and noise data [docs/simulate/quantum_virtual_machine.ipynb:71-73]().
*   **QVM Setup**: Users can choose specific processors like `willow_pink`, `weber`, or `rainbow` [docs/simulate/quantum_virtual_machine.ipynb:136-140]().
*   **Noisy Simulation**: Utilizes `cirq_google.NoiseModelFromGoogleNoiseProperties` to create realistic hardware-backed simulations [docs/simulate/quantum_virtual_machine.ipynb:165-170]().
*   **Stabilizer Experiments**: Demonstrates how QVM can simulate larger circuits to reveal hardware errors through Z-stabilizer measurements [docs/simulate/qvm_stabilizer_example.ipynb:71-73]().

**Sources:** [docs/tutorials/google/start.ipynb:138-153](), [cirq-google/cirq_google/engine/qcs_notebook.py:1-183](), [docs/simulate/quantum_virtual_machine.ipynb:71-170](), [docs/simulate/qvm_stabilizer_example.ipynb:66-143]()

## 3. Experimentation and Characterization

Advanced notebooks detail how to characterize hardware and optimize circuits for better fidelity.

### 3.1 Calibration and Metrics
Google QCS provides calibration data that can be visualized to identify high-performing qubits.
*   **Visualizing Metrics**: Uses `cirq_google.get_engine_calibration` to retrieve and plot heatmaps for single-qubit errors and two-qubit interaction errors [docs/tutorials/google/visualizing_calibration_metrics.ipynb:39-162]().
*   **Qubit Picking**: The **Loschmidt Echo** experiment applies $U U^\dagger$ to estimate gate error per cycle, helping users select the best qubit configurations [docs/tutorials/google/echoes.ipynb:73-76]().

### 3.2 Circuit Optimization
The **Spin Echoes** tutorial demonstrates techniques to improve circuit fidelity, including:
1.  Converting to target gatesets.
2.  Aligning gates within `cirq.Moment` structures.
3.  Inserting spin echoes (using `cirq.PhasedXPowGate`) to reduce leakage and crosstalk [docs/tutorials/google/spin_echoes.ipynb:73-79]().

### 3.3 Algorithm Demonstrations
*   **Fourier Checking**: Implements oracles and query-based algorithms to demonstrate quantum speedups in the black-box model [docs/experiments/fourier_checking.ipynb:112-120]().

**Sources:** [docs/tutorials/google/visualizing_calibration_metrics.ipynb:39-162](), [docs/tutorials/google/echoes.ipynb:73-200](), [docs/tutorials/google/spin_echoes.ipynb:73-205](), [docs/experiments/fourier_checking.ipynb:98-120]()

## 4. Hardware-Specific Workflows

### Pasqal Integration
Cirq supports neutral atom hardware via `cirq_pasqal`.
*   **Qubit Representation**: Uses `ThreeDQubit` and `TwoDQubit` to represent atoms in 3D space or on a lattice [docs/hardware/pasqal/getting_started.ipynb:101-129]().
*   **Device Constraints**: The `PasqalVirtualDevice` enforces physical restrictions, such as the Rydberg blockade radius, which limits the distance for multi-qubit gates like `cirq.CZ` [docs/hardware/pasqal/getting_started.ipynb:160-187]().

**Sources:** [docs/hardware/pasqal/getting_started.ipynb:80-187]()

## 5. Technical Architecture: Notebook Data Flow

The following diagram illustrates how a notebook interacts with the `cirq_google` engine to execute on either hardware or a virtual simulator.

**Notebook to Engine Interaction**
```mermaid
graph TD
    subgraph "Notebook Layer"
        NB["Jupyter/Colab Notebook"]
        QCSO["QCSObjectsForNotebook"]
    end

    subgraph "cirq-google Engine API"
        AUTH["authenticate_user()"]
        GETE["get_engine()"]
        PROC["AbstractProcessor"]
        SAMP["ProcessorSampler"]
    end

    subgraph "Execution Layer"
        HW["Google Quantum Hardware"]
        QVM["Quantum Virtual Machine (Simulator)"]
    end

    NB --> AUTH
    AUTH --> GETE
    GETE --> QCSO
    QCSO --> PROC
    PROC --> SAMP
    SAMP -- "virtual=False" --> HW
    SAMP -- "virtual=True" --> QVM
```
**Sources:** [cirq-google/cirq_google/engine/qcs_notebook.py:34-140](), [docs/tutorials/google/start.ipynb:138-153]()

**Hardware Characterization Workflow**
```mermaid
graph TD
    subgraph "Calibration Data Flow"
        ENG["Engine"]
        CAL["Calibration (Metrics)"]
        HEAT["Heatmap Visualization"]
    end

    subgraph "Experiment Execution"
        CIRC["cirq.Circuit"]
        ECHO["Loschmidt Echo Experiment"]
        FIT["Exponential Decay Fitting"]
    end

    ENG -->|get_engine_calibration| CAL
    CAL --> HEAT
    CIRC --> ECHO
    ECHO --> FIT
    FIT -->|Informs| QUBIT_SELECT["Qubit Selection"]
```
**Sources:** [docs/tutorials/google/visualizing_calibration_metrics.ipynb:159-162](), [docs/tutorials/google/echoes.ipynb:73-76](), [docs/tutorials/google/echoes.ipynb:201-207]()

Would you like the summary of the next section, "Glossary"?

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cirq-aqt/setup.py](cirq-aqt/setup.py)
- [cirq-core/cirq/__init__.py](cirq-core/cirq/__init__.py)
- [cirq-core/cirq/circuits/circuit.py](cirq-core/cirq/circuits/circuit.py)
- [cirq-core/cirq/circuits/circuit_operation.py](cirq-core/cirq/circuits/circuit_operation.py)
- [cirq-core/cirq/circuits/circuit_operation_test.py](cirq-core/cirq/circuits/circuit_operation_test.py)
- [cirq-core/cirq/circuits/circuit_test.py](cirq-core/cirq/circuits/circuit_test.py)
- [cirq-core/cirq/circuits/frozen_circuit.py](cirq-core/cirq/circuits/frozen_circuit.py)
- [cirq-core/cirq/circuits/frozen_circuit_test.py](cirq-core/cirq/circuits/frozen_circuit_test.py)
- [cirq-core/cirq/circuits/moment.py](cirq-core/cirq/circuits/moment.py)
- [cirq-core/cirq/circuits/moment_test.py](cirq-core/cirq/circuits/moment_test.py)
- [cirq-core/cirq/contrib/acquaintance/bipartite_test.py](cirq-core/cirq/contrib/acquaintance/bipartite_test.py)
- [cirq-core/cirq/contrib/acquaintance/permutation_test.py](cirq-core/cirq/contrib/acquaintance/permutation_test.py)
- [cirq-core/cirq/contrib/quimb/mps_simulator.py](cirq-core/cirq/contrib/quimb/mps_simulator.py)
- [cirq-core/cirq/contrib/quimb/mps_simulator_test.py](cirq-core/cirq/contrib/quimb/mps_simulator_test.py)
- [cirq-core/cirq/json_resolver_cache.py](cirq-core/cirq/json_resolver_cache.py)
- [cirq-core/cirq/ops/__init__.py](cirq-core/cirq/ops/__init__.py)
- [cirq-core/cirq/ops/clifford_gate.py](cirq-core/cirq/ops/clifford_gate.py)
- [cirq-core/cirq/ops/clifford_gate_test.py](cirq-core/cirq/ops/clifford_gate_test.py)
- [cirq-core/cirq/ops/dense_pauli_string.py](cirq-core/cirq/ops/dense_pauli_string.py)
- [cirq-core/cirq/ops/dense_pauli_string_test.py](cirq-core/cirq/ops/dense_pauli_string_test.py)
- [cirq-core/cirq/ops/gate_operation.py](cirq-core/cirq/ops/gate_operation.py)
- [cirq-core/cirq/ops/linear_combinations.py](cirq-core/cirq/ops/linear_combinations.py)
- [cirq-core/cirq/ops/linear_combinations_test.py](cirq-core/cirq/ops/linear_combinations_test.py)
- [cirq-core/cirq/ops/pauli_interaction_gate_test.py](cirq-core/cirq/ops/pauli_interaction_gate_test.py)
- [cirq-core/cirq/ops/pauli_string.py](cirq-core/cirq/ops/pauli_string.py)
- [cirq-core/cirq/ops/pauli_string_phasor.py](cirq-core/cirq/ops/pauli_string_phasor.py)
- [cirq-core/cirq/ops/pauli_string_phasor_test.py](cirq-core/cirq/ops/pauli_string_phasor_test.py)
- [cirq-core/cirq/ops/pauli_string_test.py](cirq-core/cirq/ops/pauli_string_test.py)
- [cirq-core/cirq/ops/raw_types.py](cirq-core/cirq/ops/raw_types.py)
- [cirq-core/cirq/ops/raw_types_test.py](cirq-core/cirq/ops/raw_types_test.py)
- [cirq-core/cirq/protocols/__init__.py](cirq-core/cirq/protocols/__init__.py)
- [cirq-core/cirq/protocols/circuit_diagram_info_protocol.py](cirq-core/cirq/protocols/circuit_diagram_info_protocol.py)
- [cirq-core/cirq/protocols/circuit_diagram_info_protocol_test.py](cirq-core/cirq/protocols/circuit_diagram_info_protocol_test.py)
- [cirq-core/cirq/protocols/commutes_protocol.py](cirq-core/cirq/protocols/commutes_protocol.py)
- [cirq-core/cirq/protocols/json_test_data/Moment.json](cirq-core/cirq/protocols/json_test_data/Moment.json)
- [cirq-core/cirq/protocols/json_test_data/Moment.repr](cirq-core/cirq/protocols/json_test_data/Moment.repr)
- [cirq-core/cirq/protocols/json_test_data/PauliStringPhasor.json](cirq-core/cirq/protocols/json_test_data/PauliStringPhasor.json)
- [cirq-core/cirq/protocols/json_test_data/PauliStringPhasor.repr](cirq-core/cirq/protocols/json_test_data/PauliStringPhasor.repr)
- [cirq-core/cirq/protocols/json_test_data/spec.py](cirq-core/cirq/protocols/json_test_data/spec.py)
- [cirq-core/cirq/protocols/measurement_key_protocol.py](cirq-core/cirq/protocols/measurement_key_protocol.py)
- [cirq-core/cirq/protocols/measurement_key_protocol_test.py](cirq-core/cirq/protocols/measurement_key_protocol_test.py)
- [cirq-core/cirq/qis/clifford_tableau.py](cirq-core/cirq/qis/clifford_tableau.py)
- [cirq-core/cirq/qis/clifford_tableau_test.py](cirq-core/cirq/qis/clifford_tableau_test.py)
- [cirq-core/cirq/sim/clifford/clifford_simulator.py](cirq-core/cirq/sim/clifford/clifford_simulator.py)
- [cirq-core/cirq/sim/clifford/clifford_simulator_test.py](cirq-core/cirq/sim/clifford/clifford_simulator_test.py)
- [cirq-core/cirq/sim/clifford/clifford_tableau_simulation_state.py](cirq-core/cirq/sim/clifford/clifford_tableau_simulation_state.py)
- [cirq-core/cirq/sim/clifford/stabilizer_ch_form_simulation_state.py](cirq-core/cirq/sim/clifford/stabilizer_ch_form_simulation_state.py)
- [cirq-core/cirq/sim/clifford/stabilizer_simulation_state.py](cirq-core/cirq/sim/clifford/stabilizer_simulation_state.py)
- [cirq-core/cirq/sim/clifford/stabilizer_state_ch_form.py](cirq-core/cirq/sim/clifford/stabilizer_state_ch_form.py)
- [cirq-core/cirq/sim/density_matrix_simulator.py](cirq-core/cirq/sim/density_matrix_simulator.py)
- [cirq-core/cirq/sim/density_matrix_simulator_test.py](cirq-core/cirq/sim/density_matrix_simulator_test.py)
- [cirq-core/cirq/sim/simulator.py](cirq-core/cirq/sim/simulator.py)
- [cirq-core/cirq/sim/simulator_base.py](cirq-core/cirq/sim/simulator_base.py)
- [cirq-core/cirq/sim/simulator_base_test.py](cirq-core/cirq/sim/simulator_base_test.py)
- [cirq-core/cirq/sim/simulator_test.py](cirq-core/cirq/sim/simulator_test.py)
- [cirq-core/cirq/sim/sparse_simulator.py](cirq-core/cirq/sim/sparse_simulator.py)
- [cirq-core/cirq/sim/sparse_simulator_test.py](cirq-core/cirq/sim/sparse_simulator_test.py)
- [cirq-core/cirq/sim/state_vector_simulator.py](cirq-core/cirq/sim/state_vector_simulator.py)
- [cirq-core/cirq/sim/state_vector_simulator_test.py](cirq-core/cirq/sim/state_vector_simulator_test.py)
- [cirq-core/cirq/transformers/__init__.py](cirq-core/cirq/transformers/__init__.py)
- [cirq-core/cirq/transformers/analytical_decompositions/__init__.py](cirq-core/cirq/transformers/analytical_decompositions/__init__.py)
- [cirq-core/cirq/transformers/analytical_decompositions/pauli_string_decomposition.py](cirq-core/cirq/transformers/analytical_decompositions/pauli_string_decomposition.py)
- [cirq-core/cirq/transformers/analytical_decompositions/pauli_string_decomposition_test.py](cirq-core/cirq/transformers/analytical_decompositions/pauli_string_decomposition_test.py)
- [cirq-core/cirq/transformers/analytical_decompositions/two_qubit_state_preparation.py](cirq-core/cirq/transformers/analytical_decompositions/two_qubit_state_preparation.py)
- [cirq-core/cirq/transformers/analytical_decompositions/two_qubit_state_preparation_test.py](cirq-core/cirq/transformers/analytical_decompositions/two_qubit_state_preparation_test.py)
- [cirq-core/setup.py](cirq-core/setup.py)
- [cirq-google/cirq_google/api/v2/program.proto](cirq-google/cirq_google/api/v2/program.proto)
- [cirq-google/cirq_google/api/v2/program_pb2.py](cirq-google/cirq_google/api/v2/program_pb2.py)
- [cirq-google/cirq_google/api/v2/program_pb2.pyi](cirq-google/cirq_google/api/v2/program_pb2.pyi)
- [cirq-google/cirq_google/engine/abstract_processor.py](cirq-google/cirq_google/engine/abstract_processor.py)
- [cirq-google/cirq_google/engine/engine.py](cirq-google/cirq_google/engine/engine.py)
- [cirq-google/cirq_google/engine/engine_client.py](cirq-google/cirq_google/engine/engine_client.py)
- [cirq-google/cirq_google/engine/engine_client_test.py](cirq-google/cirq_google/engine/engine_client_test.py)
- [cirq-google/cirq_google/engine/engine_processor.py](cirq-google/cirq_google/engine/engine_processor.py)
- [cirq-google/cirq_google/engine/engine_processor_test.py](cirq-google/cirq_google/engine/engine_processor_test.py)
- [cirq-google/cirq_google/engine/engine_test.py](cirq-google/cirq_google/engine/engine_test.py)
- [cirq-google/cirq_google/engine/processor_config.py](cirq-google/cirq_google/engine/processor_config.py)
- [cirq-google/cirq_google/engine/processor_config_test.py](cirq-google/cirq_google/engine/processor_config_test.py)
- [cirq-google/cirq_google/engine/processor_sampler.py](cirq-google/cirq_google/engine/processor_sampler.py)
- [cirq-google/cirq_google/engine/processor_sampler_test.py](cirq-google/cirq_google/engine/processor_sampler_test.py)
- [cirq-google/cirq_google/engine/simulated_local_job.py](cirq-google/cirq_google/engine/simulated_local_job.py)
- [cirq-google/cirq_google/engine/simulated_local_job_test.py](cirq-google/cirq_google/engine/simulated_local_job_test.py)
- [cirq-google/cirq_google/engine/simulated_local_processor.py](cirq-google/cirq_google/engine/simulated_local_processor.py)
- [cirq-google/cirq_google/engine/simulated_local_processor_test.py](cirq-google/cirq_google/engine/simulated_local_processor_test.py)
- [cirq-google/cirq_google/serialization/arg_func_langs.py](cirq-google/cirq_google/serialization/arg_func_langs.py)
- [cirq-google/cirq_google/serialization/arg_func_langs_test.py](cirq-google/cirq_google/serialization/arg_func_langs_test.py)
- [cirq-google/cirq_google/serialization/circuit_serializer.py](cirq-google/cirq_google/serialization/circuit_serializer.py)
- [cirq-google/cirq_google/serialization/circuit_serializer_test.py](cirq-google/cirq_google/serialization/circuit_serializer_test.py)
- [cirq-google/cirq_google/serialization/op_deserializer.py](cirq-google/cirq_google/serialization/op_deserializer.py)
- [cirq-google/cirq_google/serialization/op_deserializer_test.py](cirq-google/cirq_google/serialization/op_deserializer_test.py)
- [cirq-google/cirq_google/serialization/op_serializer.py](cirq-google/cirq_google/serialization/op_serializer.py)
- [cirq-google/cirq_google/serialization/op_serializer_test.py](cirq-google/cirq_google/serialization/op_serializer_test.py)
- [cirq-google/setup.py](cirq-google/setup.py)
- [cirq-ionq/setup.py](cirq-ionq/setup.py)
- [cirq-pasqal/setup.py](cirq-pasqal/setup.py)
- [cirq-web/setup.py](cirq-web/setup.py)
- [dev_tools/modules_test_data/mod1/setup.py](dev_tools/modules_test_data/mod1/setup.py)
- [pyproject.toml](pyproject.toml)
- [setup.py](setup.py)

</details>



This glossary defines codebase-specific terms, jargon, and domain concepts used throughout Cirq. It provides a mapping between quantum computing theory and the specific implementation details found in the `cirq-core` and `cirq-google` modules.

## Core Domain Concepts

### Qid (Quantum Identifier)
The fundamental unit of quantum identification. While "qubit" is the most common, Cirq uses `Qid` as a base class to support qudits (quantum digits with dimension $d > 2$).
*   **Implementation**: `Qid` defines comparability via `_comparison_key`, which determines the canonical ordering of qubits in circuits and simulators [cirq-core/cirq/ops/raw_types.py:43-58]().
*   **Key Subclasses**:
    *   `GridQubit`: Qubits identified by $(row, col)$ coordinates on a 2D lattice, primarily used for Google hardware [cirq-core/cirq/devices/grid_qubit.py:1-20]().
    *   `LineQubit`: Qubits identified by a single integer index on a 1D line [cirq-core/cirq/devices/line_qubit.py:1-20]().
    *   `NamedQubit`: Qubits identified by a string name [cirq-core/cirq/ops/named_qubit.py:1-20]().

### Gate
A logical quantum operation that can be applied to a specific number of qubits/qids. It does not contain information about *which* qubits it acts upon until it is bound to them to create an `Operation`.
*   **Implementation**: `Gate` is an abstract base class that uses the `ABCMetaImplementAnyOneOf` metaclass [cirq-core/cirq/ops/raw_types.py:181-197]().
*   **Protocols**: Gates typically implement `_unitary_`, `_decompose_`, or `_circuit_diagram_info_` [cirq-core/cirq/ops/raw_types.py:192-197]().

### Operation
The binding of a `Gate` to a specific set of `Qid` objects.
*   **Implementation**: Defined in `Operation` [cirq-core/cirq/ops/raw_types.py:435-450]().
*   **Data Flow**: `Gate.on(*qubits)` produces an `Operation` [cirq-core/cirq/ops/raw_types.py:184-187]().

### Moment
A horizontal slice of a `Circuit`. All `Operation` objects within a `Moment` must act on disjoint sets of qubits, representing operations that can (theoretically) be executed in parallel.
*   **Implementation**: `Moment` [cirq-core/cirq/circuits/moment.py:1-30]().
*   **Validation**: The `Circuit` class ensures that moments maintain the disjoint qubit constraint during insertion [cirq-core/cirq/circuits/circuit.py:17-20]().

### Circuit
The primary data structure in Cirq, representing a collection of `Moment` objects.
*   **Implementation**: `Circuit` [cirq-core/cirq/circuits/circuit.py:104-136]().
*   **FrozenCircuit**: An immutable version of a circuit that is hashable and can be used as a gate inside another circuit via `CircuitOperation` [cirq-core/cirq/circuits/frozen_circuit.py:1-30]().

## System Entity Mapping

The following diagram maps high-level quantum concepts to their specific class implementations and file locations within the Cirq codebase.

### Natural Language to Code Entity Space: Circuit Structures
```mermaid
graph TD
    subgraph "Quantum Logic"
        A["Logical Gate (e.g. H, X)"]
        B["Applied Action"]
        C["Parallel Step"]
        D["Program"]
    end

    subgraph "Cirq Code Entities"
        A1["cirq.Gate"]
        B1["cirq.Operation"]
        C1["cirq.Moment"]
        D1["cirq.Circuit"]
    end

    A --- A1
    B --- B1
    C --- C1
    D --- D1

    A1 -- "gate.on(q1)" --> B1
    B1 -- "added to" --> C1
    C1 -- "list of" --> D1

    style A1 fill:none,stroke-width:2px
    style B1 fill:none,stroke-width:2px
    style C1 fill:none,stroke-width:2px
    style D1 fill:none,stroke-width:2px
```
**Sources**: [cirq-core/cirq/circuits/circuit.py:15-20](), [cirq-core/cirq/ops/raw_types.py:181-197]().

## Google Hardware Specifics

### Engine
The client-side interface for interacting with Google's Quantum Computing Service.
*   **Implementation**: `cirq_google.Engine` [cirq-google/cirq_google/engine/engine.py:175-185]().
*   **EngineClient**: The low-level gRPC wrapper that handles raw protocol buffer communication with the `QuantumEngineService` [cirq-google/cirq_google/engine/engine_client.py:65-72]().

### Serialization (v2)
The process of converting Cirq objects into Google-specific Protocol Buffer messages for hardware execution.
*   **CircuitSerializer**: Converts `cirq.Circuit` to `v2.program_pb2.Program` [cirq-google/cirq_google/serialization/circuit_serializer.py:65-80]().
*   **Constants Table**: An optimization in the v2 format where repeated objects (like Qubits or large Gate definitions) are stored once in a table and referenced by index in the operation list [cirq-google/cirq_google/serialization/circuit_serializer.py:114-122]().

### Natural Language to Code Entity Space: Google Cloud Execution
```mermaid
graph LR
    subgraph "Hardware Interface"
        API["Quantum Engine API"]
        PB["Proto Messages"]
    end

    subgraph "Cirq Google Classes"
        E["Engine"]
        EC["EngineClient"]
        CS["CircuitSerializer"]
        V2["v2.program_pb2"]
    end

    E --> EC
    EC -- "gRPC" --> API
    E --> CS
    CS -- "generates" --> V2
    V2 --- PB

    style E fill:none,stroke-width:2px
    style EC fill:none,stroke-width:2px
    style CS fill:none,stroke-width:2px
```
**Sources**: [cirq-google/cirq_google/engine/engine.py:81-100](), [cirq-google/cirq_google/serialization/circuit_serializer.py:65-74](), [cirq-google/cirq_google/engine/engine_client.py:107-116]().

## Simulation Terms

### Clifford Tableau
A representation of a stabilizer state or Clifford operation using $2n \times 2n$ matrices of bits, enabling efficient simulation of Clifford circuits.
*   **Implementation**: `CliffordTableau` [cirq-core/cirq/qis/clifford_tableau.py:1-30]().
*   **Usage**: Used by the stabilizer simulator and for Clifford gate analysis [cirq-core/cirq/ops/clifford_gate.py:54-80]().

### Pauli String
A tensor product of Pauli operators ($I, X, Y, Z$) acting on specific qubits, often with a scalar coefficient.
*   **Implementation**: `PauliString` [cirq-core/cirq/ops/pauli_string.py:1-40]().
*   **DensePauliString**: A memory-efficient representation for cases where most qubits in a register are involved [cirq-core/cirq/ops/pauli_string.py:1-40]().

## Infrastructure and Tooling

### JSON Resolver
A registry that maps string identifiers in JSON files to Python classes/factories, allowing for cross-version serialization compatibility.
*   **Implementation**: `_class_resolver_dictionary` in `json_resolver_cache.py` [cirq-core/cirq/json_resolver_cache.py:43-104]().

### Metapackage
The `cirq` package itself is a "metapackage" that does not contain much code but instead installs sub-packages like `cirq-core`, `cirq-google`, and `cirq-ionq`.
*   **Implementation**: Managed via `setup.py` using `dev_tools.modules.list_modules()` [setup.py:31-42]().

| Term | Code Pointer | Description |
| :--- | :--- | :--- |
| **InsertStrategy** | `cirq.circuits.InsertStrategy` | Defines how operations are placed into moments when appending to a circuit. |
| **Sweep** | `cirq.study.Sweep` | A collection of parameter assignments for running a circuit multiple times with different values. |
| **Result** | `cirq.study.Result` | The data returned from a simulator or hardware run, containing measurement outcomes. |
| **Transformer** | `cirq.transformers` | A function or class that modifies a circuit (e.g., optimization, decomposition). |

**Sources**: [cirq-core/cirq/circuits/circuit.py:51-54](), [cirq-core/cirq/__init__.py:67-118](), [cirq-core/cirq/json_resolver_cache.py:104-170]().