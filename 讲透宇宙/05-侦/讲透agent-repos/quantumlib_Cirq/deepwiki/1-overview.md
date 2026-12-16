<!-- source: DeepWiki mcp.deepwiki.com · repo quantumlib/Cirq · page 1 Overview · fetched 2026-11-19 -->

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

