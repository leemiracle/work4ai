<!-- source: DeepWiki mcp.deepwiki.com · repo quantumlib/Cirq · page 2 Core Circuit Representation · fetched 2026-11-19 -->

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

