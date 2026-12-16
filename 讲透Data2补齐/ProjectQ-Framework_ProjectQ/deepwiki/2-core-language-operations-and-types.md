<!-- source: DeepWiki mcp.deepwiki.com · repo ProjectQ-Framework/ProjectQ · page 2 Core Language: Operations and Types · fetched 2026-11-22 -->

# Core Language: Operations and Types

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [projectq/cengines/_basics.py](projectq/cengines/_basics.py)
- [projectq/cengines/_testengine_test.py](projectq/cengines/_testengine_test.py)
- [projectq/ops/_basics.py](projectq/ops/_basics.py)
- [projectq/ops/_basics_test.py](projectq/ops/_basics_test.py)
- [projectq/ops/_gates.py](projectq/ops/_gates.py)
- [projectq/ops/_gates_test.py](projectq/ops/_gates_test.py)
- [projectq/types/_qubit.py](projectq/types/_qubit.py)
- [projectq/types/_qubit_test.py](projectq/types/_qubit_test.py)

</details>



The quantum eDSL (embedded Domain Specific Language) in ProjectQ provides an intuitive syntax for expressing quantum algorithms within Python. It bridges user-facing quantum operations—such as applying gates via the `|` operator, managing qubit allocation, constructing multi-qubit operators, and defining meta-instructions—with the compiler and backend infrastructure. 

The core language design centers around a few key entities:
* **Gates**: Representations of quantum transformations (standard gates, rotation gates, math gates, and custom matrix gates).
* **Commands**: Encapsulations of a gate applied to specific target and control qubits, flowing through the compiler engine pipeline.
* **Qubits and Registers**: Types representing physical or logical qubits (`Qubit`, `WeakQubitRef`, `Qureg`) supporting automatic resource management and scoping [projectq/types/_qubit.py:15-137]().
* **Operators and Meta-Instructions**: Algebraic operators for Hamiltonians (`QubitOperator`) and context managers for advanced circuit structures (compute/uncompute, looping, and controlled/daggered operations).

---

## High-Level Architecture of Core Language Types

The following diagram maps natural language quantum programming concepts to their corresponding code entities within ProjectQ's codebase:

Title: "Mapping Quantum eDSL Concepts to Code Entities"
```mermaid
graph TD
    subgraph NaturalLanguageSpace["Natural Language Space"]
        GateConcept["Quantum Gate"]
        QubitConcept["Qubit / Register"]
        OperationConcept["Gate Application (|)"]
        OperatorConcept["Hamiltonian / Operator"]
    end

    subgraph CodeEntitySpace["Code Entity Space"]
        BasicGateClass["BasicGate / MatrixGate\nprojectq/ops/_basics.py"]
        StandardGates["H, X, Y, Z, CNOT\nprojectq/ops/_gates.py"]
        QubitClass["Qubit / WeakQubitRef / Qureg\nprojectq/types/_qubit.py"]
        CommandClass["Command\nprojectq/ops/_command.py"]
        OrOperator["__or__()\nprojectq/ops/_basics.py"]
        QubitOperatorClass["QubitOperator\nprojectq/ops/_qubitoperator.py"]
    end

    GateConcept --> BasicGateClass
    GateConcept --> StandardGates
    QubitConcept --> QubitClass
    OperationConcept --> CommandClass
    OperationConcept --> OrOperator
    OperatorConcept --> QubitOperatorClass
```
Sources: `projectq/ops/_basics.py:66-212`, `projectq/ops/_gates.py:62-254`, `projectq/types/_qubit.py:35-194`, `projectq/ops/_command.py`

---

## Child Pages Overview

For detailed technical references, implementations, and syntax guides, refer to the child pages:

* **[Gate Hierarchy and Standard Gates](#2.1)**: Covers `BasicGate`, `MatrixGate`, rotation gates (`Rx`, `Ry`, `Rz`), phase gates, self-inverse gates, arithmetic gates, and concrete standard gate instances (`H`, `X`, `Y`, `Z`, `Swap`, etc.) `[projectq/ops/_basics.py:66-212]`, `[projectq/ops/_gates.py:62-254]()`.
* **[Meta-Gates, Commands, Qubits and Registers](#2.2)**: Details `Command` objects, memory management via `Qubit`, `WeakQubitRef`, and `Qureg`, as well as structural wrappers like `DaggeredGate`, `ControlledGate`, `Tensor`, and `All` `[projectq/types/_qubit.py:35-194]()`.
* **[Qubit Operators and Time Evolution](#2.3)**: Explores `QubitOperator` algebra, Hamiltonian representations, `TimeEvolution`, state preparation, and algorithmic modules like QFT, QPE, and QAA `[projectq/ops/_qubitoperator.py]()`.
* **[Meta Instructions (Compute/Uncompute, Loop, Control, Dagger)](#2.4)**: Examines context managers in `projectq/meta`, metadata tagging (`DirtyQubitTag`, `LogicalQubitIDTag`), and engine insertion utilities `[projectq/cengines/_basics.py:84-118]()`.

---

## Qubit Lifecycle and Command Generation Flow

The interaction between user-level eDSL syntax (`Gate | qubits`) and compiler command generation is managed through operator overloading on `BasicGate` and automatic resource tracking in `MainEngine` and `BasicEngine`.

The following diagram illustrates how qubit allocation and gate invocation translate into `Command` objects sent through the compiler engine pipeline:

Title: "Qubit Allocation and Command Generation Flow"
```mermaid
sequenceDiagram
    participant User as User Code
    participant Engine as BasicEngine / MainEngine
    participant Qubit as Qubit / Qureg
    participant Gate as BasicGate
    participant Pipeline as Compiler Pipeline

    User->>Engine: allocate_qubit() / allocate_qureg(n)
    Engine->>Qubit: Create Qubit(engine, id)
    Engine->>Pipeline: Send Command(Allocate, [qubit])
    User->>Gate: Gate | qubit (using __or__)
    Gate->>Gate: generate_command(qubits)
    Gate->>Pipeline: apply_command(Command(engine, Gate, qubits))
    Note over User,Pipeline: When Qubit goes out of scope:
    Qubit->>Qubit: __del__()
    Qubit->>Engine: deallocate_qubit(weak_copy)
    Engine->>Pipeline: Send Command(Deallocate, [weak_copy])
```
Sources: `projectq/ops/_basics.py:166-203`, `projectq/types/_qubit.py:87-109`, `projectq/cengines/_basics.py:84-161`

---

## Summary

The ProjectQ core language provides a clean abstraction layer for quantum algorithms. By overloading the `|` operator (`[projectq/ops/_basics.py:186-203]()`), users write code that closely mirrors mathematical notation while maintaining strict separation between the high-level eDSL and low-level compiler engines (`[projectq/cengines/_basics.py:39-53]()`). 

Sources: `projectq/ops/_basics.py:186-203`, `projectq/cengines/_basics.py:39-53`

---

