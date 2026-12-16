<!-- source: DeepWiki mcp.deepwiki.com · repo Qiskit/qiskit · page 3 Core Circuit Representation · fetched 2026-11-19 -->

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

