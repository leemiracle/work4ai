# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [MANIFEST.in](MANIFEST.in)
- [README.rst](README.rst)
- [docs/conf.py](docs/conf.py)
- [docs/images/braket_notation.svg](docs/images/braket_notation.svg)
- [docs/index.rst](docs/index.rst)
- [docs/package_description.py](docs/package_description.py)
- [docs/projectq.rst](docs/projectq.rst)
- [examples/README.rst](examples/README.rst)
- [examples/compiler_tutorial.ipynb](examples/compiler_tutorial.ipynb)
- [examples/mapper_tutorial.ipynb](examples/mapper_tutorial.ipynb)
- [examples/teleport_circuit.py](examples/teleport_circuit.py)
- [projectq/__init__.py](projectq/__init__.py)
- [projectq/ops/_command.py](projectq/ops/_command.py)

</details>



ProjectQ is an open-source software framework for quantum computing designed to facilitate inventing, implementing, testing, debugging, and running quantum algorithms `[README.rst:23-28]`, `[docs/index.rst:6-8]`. It combines an intuitive embedded domain-specific language (eDSL) in Python with a modular, highly extensible compilation framework and high-performance simulation and hardware execution backends `[README.rst:23-38]`, `[docs/index.rst:10-15]`.

For detailed instructions on installation, requirements, and running your first program, see [Getting Started & Installation](#1.1). For a comprehensive tour of provided code examples, Jupyter notebooks, and tutorials, see [Examples and Tutorials](#1.2).

## High-Level Architecture

ProjectQ's architecture is structured around three primary components: an eDSL that translates Python statements into quantum operations (`projectq.ops`), a compiler engine pipeline that transforms and optimizes these operations (`projectq.cengines`), and terminal backends that simulate, count resources, or execute the circuits on physical hardware (`projectq.backends`) `[README.rst:25-38]`, `[docs/projectq.rst:11-22]`.

```mermaid
graph TD
  UserCode["User Python Script / eDSL"] --> CommandClass["projectq.ops.Command"]
  CommandClass --> Engine["projectq.MainEngine"]
  Engine --> CompilerPipeline["projectq.cengines (AutoReplacer, LocalOptimizer, Mappers)"]
  CompilerPipeline --> BackendTarget["projectq.backends (Simulator, ResourceCounter, IBMBackend)"]
```
*Sources: [README.rst:23-38]*, `[docs/projectq.rst:11-22]*

### Embedded Domain-Specific Language (eDSL)
The eDSL allows users to write quantum programs using standard Python syntax that closely mirrors mathematical notation `[README.rst:62-76]`. The `|` operator (Python's `__or__` magic method) binds gate operations on the left-hand side to target qubits or quantum registers on the right-hand side, producing a `Command` object that is automatically routed into the compilation engine chain `[projectq/ops/_command.py:20-37]`.

### Compiler Engine Pipeline
When quantum operations are invoked, they pass through a linear linked list of compiler engines derived from `BasicEngine` and managed by `MainEngine` `[examples/compiler_tutorial.ipynb:158-160]`. Each engine in the pipeline can inspect, modify, filter, decompose, or reroute `Command` objects before forwarding them to the next engine or final backend `[examples/mapper_tutorial.ipynb:14-18]`.

```mermaid
graph LR
  Cmd["projectq.ops.Command"] --> Apply["projectq.ops.apply_command"]
  Apply --> MainEng["projectq.MainEngine"]
  MainEng --> EngineList["projectq.cengines.BasicEngine Pipeline"]
  EngineList --> Backend["projectq.backends._sim._simulator.Simulator"]
```
*Sources: [projectq/ops/_command.py:58-69]*, `[examples/compiler_tutorial.ipynb:158-160]*, `[examples/README.rst:12-16]*

### Backends
At the terminal end of the compiler pipeline lies a backend, which processes the fully compiled command stream. ProjectQ supports multiple backend categories:
* **Simulators**: High-performance Python/C++ state-vector simulators, classical reversible simulators, and unitary matrix accumulators `[README.rst:32]`, `[examples/README.rst:12-16]`.
* **Resource Counters**: Analyzers that count gate types and circuit widths under specific hardware connectivity restrictions `[README.rst:37]`, `[examples/compiler_tutorial.ipynb:30]`.
* **Cloud Hardware Interfaces**: Native connectors for IBM Quantum Experience, AQT ion trap devices, AWS Braket, and Azure Quantum `[README.rst:30]`.

Sources: `[README.rst:23-38]`, `[docs/index.rst:6-16]`, `[projectq/ops/_command.py:20-69]`, `[examples/README.rst:12-16]`, `[examples/compiler_tutorial.ipynb:158-160]`

---

## Child Pages

- [Getting Started & Installation](#1.1) — Details on installing via pip, compiling the C++ extension versus pure-Python builds, handling optional requirements, and executing your first quantum program.
- [Examples and Tutorials](#1.2) — Walkthroughs of notebooks and scripts covering teleportation, Shor's algorithm, Grover search, VQE, compiler setups, mapper tutorials, and hardware execution.

---

# Page: Getting Started & Installation

# Getting Started & Installation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [README.rst](README.rst)
- [docs/images/braket_notation.svg](docs/images/braket_notation.svg)
- [docs/index.rst](docs/index.rst)
- [docs/tutorials.rst](docs/tutorials.rst)
- [examples/README.rst](examples/README.rst)
- [examples/mapper_tutorial.ipynb](examples/mapper_tutorial.ipynb)
- [pyproject.toml](pyproject.toml)
- [setup.cfg](setup.cfg)
- [setup.py](setup.py)

</details>



## Purpose and Scope
This document covers the technical setup, installation procedures, build configurations, and execution mechanics for ProjectQ. It details the process of installing ProjectQ via PyPI or source, managing the compilation of high-performance C++ simulator extensions versus pure-Python fallbacks, configuring optional ecosystem extras, and initializing your first quantum program using the embedded Domain-Specific Language (eDSL).

---

## 1. Installation via PyPI and Source Packages
ProjectQ can be installed as a pre-compiled binary wheel or compiled directly from source [docs/tutorials.rst:18-22](). The build system relies on `setuptools` and `pyproject.toml` [pyproject.toml:1-8](), supporting modern Python packaging standards.

```bash
python -m pip install --user projectq
```

If compiling from a cloned repository [docs/tutorials.rst:24-30]():
```bash
cd /path/to/projectq
python -m pip install --user .
```

```mermaid
graph TD
    User["User Environment"] -->|pip install projectq| PyPI["PyPI Package Repository"]
    PyPI -->|Downloads| Wheel["Pre-compiled Binary Wheel"]
    PyPI -->|Or Source| Src["Source Distribution"]
    Wheel -->|Installs| PythonEnv["Python Environment"]
    Src -->|Triggers| SetupPy["setup.py build_ext"]
    SetupPy -->|Compiles C++ Extension| CppSim["C++ Simulator Extension"]
    CppSim --> PythonEnv

    sub5["Code Entities"]
    SetupPy -.->|Defined in| File1["setup.py:50-53"]
    CppSim -.->|Managed by| File2["pyproject.toml:1-8"]
    Wheel -.->|Instructions| File3["docs/tutorials.rst:18-22"]
    
    classDef default stroke:#000,fill:none;
```
*Diagram 1: Installation workflow mapping user deployment commands to build system code entities (`setup.py` and `pyproject.toml`).*

Sources: [docs/tutorials.rst:12-31](), [setup.py:50-53](), [pyproject.toml:1-8]()

---

## 2. C++ Extension vs. Pure-Python Build
ProjectQ features a high-performance quantum simulator implemented in C++ with optional SIMD/OpenMP accelerations [docs/tutorials.rst:32-34](). During installation, `setup.py` attempts to build the C++ extension module using `pybind11` [setup.py:162-179]().

### Compilation Fallback and Control
If C++ compilation fails due to missing toolchains (e.g., `build-essential`), the installation automatically falls back to a pure-Python simulator implementation [docs/tutorials.rst:35-38](). 

Users can bypass the compilation stage entirely by setting the `PROJECTQ_DISABLE_CEXT` environment variable [docs/tutorials.rst:40-42]():
```bash
export PROJECTQ_DISABLE_CEXT=1
python -m pip install --user projectq
```

To specify an alternate compiler supporting C++11 or newer [docs/tutorials.rst:44-50]():
```bash
env CC=g++-10 python -m pip install --user projectq
```

Sources: [docs/tutorials.rst:32-51](), [setup.py:162-179]()

---

## 3. Optional Dependencies and Extras
ProjectQ defines optional feature sets in `pyproject.toml` [pyproject.toml:44-70]() to integrate with cloud backends (AWS Braket, Azure Quantum), synthesis frameworks (RevKit), and testing utilities.

| Extra Name | Required Packages | Installation Command |
| :--- | :--- | :--- |
| `braket` | `boto3` [pyproject.toml:50-52]() | `python -m pip install projectq[braket]` [README.rst:180-184]() |
| `azure-quantum` | `azure-quantum` [pyproject.toml:46-48]() | `python -m pip install projectq[azure-quantum]` [docs/tutorials.rst:79-81]() |
| `revkit` | `revkit`, `dormouse` [pyproject.toml:54-57]() | `python -m pip install projectq[revkit]` |
| `test` | `pytest`, `pytest-cov`, `flaky`, `mock`, `pytest-mock` [pyproject.toml:59-65]() | `python -m pip install projectq[test]` |
| `docs` | `sphinx`, `sphinx_rtd_theme` [pyproject.toml:67-70]() | `python -m pip install projectq[docs]` |

Sources: [pyproject.toml:44-70](), [docs/tutorials.rst:62-81](), [README.rst:180-197]()

---

## 4. First Program and Runtime Initialization
Once installed, a quantum program can be written using ProjectQ's eDSL syntax. The code initializes a `MainEngine`, allocates qubits, applies gates via the pipe (`|`) operator, and flushes the compiler engine pipeline [README.rst:46-60]().

```mermaid
graph TD
    Start["User Script"] -->|Imports| MainEngine["MainEngine()"]
    MainEngine -->|Allocates| Qubit["eng.allocate_qubit()"]
    Qubit -->|Applies eDSL| Gate["H | qubit"]
    Gate -->|Measures| Meas["Measure | qubit"]
    Meas -->|Flushes Pipeline| Flush["eng.flush()"]
    Flush -->|Executes Backend| Sim["Simulator / Backend"]

    subCode["Code Symbols"]
    MainEngine -.->|Defined in| E1["projectq.cengines._main.MainEngine"]
    Qubit -.->|Managed by| E2["BasicEngine.allocate_qubit()"]
    Gate -.->|Operator| E3["projectq.ops.H"]
    Flush -.->|Method| E4["MainEngine.flush()"]

    classDef default stroke:#000,fill:none;
```
*Diagram 2: Execution flow of the first quantum program linking high-level eDSL commands to internal compiler engine methods.*

### Code Walkthrough
```python
from projectq import MainEngine  # import the main compiler engine
from projectq.ops import H, Measure  # import Hadamard and measurement operations

eng = MainEngine()  # create default compiler (default backend is simulator)
qubit = eng.allocate_qubit()  # allocate a 1-qubit register

H | qubit  # apply Hadamard gate using eDSL pipe operator
Measure | qubit  # measure the qubit

eng.flush()  # flush all gates through compiler engines to backend
print(f"Measured {int(qubit)}")  # retrieve measurement outcome
```

Sources: [README.rst:42-60]()

---

# Page: Examples and Tutorials

# Examples and Tutorials

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/examples.rst](docs/examples.rst)
- [examples/aqt.py](examples/aqt.py)
- [examples/bellpair_circuit.py](examples/bellpair_circuit.py)
- [examples/gate_zoo.py](examples/gate_zoo.py)
- [examples/grover.py](examples/grover.py)
- [examples/ibm.py](examples/ibm.py)
- [examples/ibm_entangle.ipynb](examples/ibm_entangle.ipynb)
- [examples/ibmq_tutorial.ipynb](examples/ibmq_tutorial.ipynb)
- [examples/quantum_random_numbers_ibm.py](examples/quantum_random_numbers_ibm.py)
- [examples/simulator_tutorial.ipynb](examples/simulator_tutorial.ipynb)
- [examples/spectral_measurement.ipynb](examples/spectral_measurement.ipynb)
- [examples/teleport.py](examples/teleport.py)
- [examples/variational_quantum_eigensolver.ipynb](examples/variational_quantum_eigensolver.ipynb)
- [projectq/libs/hist/__init__.py](projectq/libs/hist/__init__.py)
- [projectq/libs/hist/_histogram.py](projectq/libs/hist/_histogram.py)
- [projectq/libs/hist/_histogram_test.py](projectq/libs/hist/_histogram_test.py)

</details>



## Purpose and Scope
This page provides a technical tour of the example scripts, Jupyter notebooks, and tutorials found in the `examples/` directory of ProjectQ. It examines how core components—such as `MainEngine`, `Simulator`, hardware backends (`IBMBackend`, `AQTBackend`), and meta-instructions (`Control`, `Dagger`)—are integrated into complete quantum programs ranging from foundational circuits to variational eigensolvers and cloud-executed hardware jobs.

Sources: `docs/examples.rst:1-169](), [examples/ibm.py:1-73](), [examples/simulator_tutorial.ipynb:1-674]()`

---

## Basic Algorithms: Quantum Random Number Generator (QRNG)
The simplest illustrative script in ProjectQ is the Quantum Random Number Generator. It allocates a single qubit, applies a Hadamard gate (`H`) to generate an equal superposition, and measures it in the computational basis.

### Implementation Pattern
- **Initialization**: A `MainEngine` instance is created, defaulting to the high-performance local simulator.
- **Allocation**: `eng.allocate_qubit()` reserves a qubit resource.
- **Gate Application**: The eDSL operator `|` applies gates, e.g., `H | q1` and `Measure | q1`.
- **Execution**: `eng.flush()` pushes commands through the compiler pipeline.

To execute the same circuit on cloud hardware, the script replaces the local backend with `IBMBackend` and configures the engine list via `projectq.setups.ibm.get_engine_list()`.

```mermaid
graph TD
    UserScript["User Script"] -->|Allocates Qubit| MainEngine[MainEngine]
    MainEngine -->|Applies H & Measure| Simulator[Simulator Backend]
    Simulator -->|Returns Bit| UserScript
```
*Figure 1: Data flow for a local QRNG execution.*

Sources: `docs/examples.rst:11-52](), [examples/quantum_random_numbers_ibm.py:1-24]()`

---

## Quantum Teleportation and the Gate Zoo
The quantum teleportation example (`examples/teleport.py`) demonstrates entangled state generation, Bell-pair creation, and dynamic conditional feedback using meta-instructions.

### Key Functions and Data Flow
- `create_bell_pair(eng)`: Allocates two qubits, applies `H` to the first, and applies a `CNOT` gate across `(b1, b2)` [examples/teleport.py:10-29]().
- `run_teleport(eng, state_creation_function, verbose)`: 
  1. Creates a Bell pair `(b1, b2)` [examples/teleport.py:48]().
  2. Alice prepares an arbitrary state `psi` via `state_creation_function` [examples/teleport.py:51-54]().
  3. Alice entangles `psi` with her half of the Bell pair (`b1`) via `CNOT | (psi, b1)` [examples/teleport.py:57]().
  4. Alice measures both qubits in the Hadamard and computational bases [examples/teleport.py:62-64]().
  5. Bob conditionally applies `X` and `Z` gates using `with Control(eng, b1):` and `with Control(eng, psi):` [examples/teleport.py:71-74]().
  6. Bob attempts to uncompute the state using `with Dagger(eng):` and verifies success by deallocating the qubit [examples/teleport.py:79-84]().

### Gate Zoo Showcase
The `examples/gate_zoo.py` script exercises almost all available gates and constructs a complete LaTeX circuit diagram via `CircuitDrawer` [examples/gate_zoo.py:40-95](). Supported operations include Pauli operators (`X`, `Y`, `Z`), rotations (`Rx`, `Ry`, `Rz`, `Ph`), Clifford gates (`H`, `S`, `T`), multi-qubit gates (`Toffoli`, `Swap`, `SqrtSwap`), time evolution (`TimeEvolution`), and custom math gates (`BasicMathGate`) [examples/gate_zoo.py:55-81]().

```mermaid
graph TD
    NaturalLanguageSpace["Quantum Teleportation Protocol"] -->|Maps to| CodeEntities
    subgraph CodeEntities
        A[create_bell_pair] --> B[MainEngine]
        B --> C[Control Context Manager]
        C --> D[Dagger Context Manager]
    end
```
*Figure 2: Bridging natural language concepts of teleportation to ProjectQ code entities.*

Sources: `examples/teleport.py:1-105](), [examples/gate_zoo.py:1-129]()`

---

## Advanced Algorithms: Shor, VQE, and Spectral Measurement
ProjectQ includes advanced implementations of polynomial-speedup and variational algorithms.

### Variational Quantum Eigensolver (VQE)
The VQE tutorial (`examples/variational_quantum_eigensolver.ipynb`) implements the molecular energy simulation for H₂ described in arXiv:1512.06860.
- **Ansatz Construction**: Uses `QubitOperator('X0 Y1')` and applies parameterized time evolution via `TimeEvolution(theta, ansatz_op) | wavefunction` [examples/variational_quantum_eigensolver.ipynb:107-109]().
- **Expectation Evaluation**: The simulator backend evaluates expectation values directly via `eng.backend.get_expectation_value(hamiltonian, wavefunction)` without explicitly expanding unmeasured circuit terms [examples/variational_quantum_eigensolver.ipynb:116]().

### Spectral Measurement
The spectral measurement tutorial (`examples/spectral_measurement.ipynb`) implements eigenvalue estimation with lower gate counts (arXiv:1711.11025).
- **Implicit Matrix-Vector Product**: `get_eigenvalue_and_eigenvector` uses `projectq.MainEngine` combined with `eng.backend.set_wavefunction()` and `eng.backend.apply_qubit_operator()` to construct a `scipy.sparse.linalg.LinearOperator` without materializing full Hamiltonian matrices [examples/spectral_measurement.ipynb:94-117]().

Sources: `docs/examples.rst:118-169](), [examples/variational_quantum_eigensolver.ipynb:1-122](), [examples/spectral_measurement.ipynb:1-124]()`

---

## Simulator Tutorial and Waveform Scaling
The simulator tutorial (`examples/simulator_tutorial.ipynb`) details memory constraints and performance tuning for state-vector simulation.

### RAM Scaling Table
| Number of Qubits ($n$) | Wavefunction RAM Requirement |
|-----------------------|------------------------------|
| 10                    | 16 KB                        |
| 20                    | 16 MB                        |
| 30                    | 16 GB                        |
| 31                    | 32 GB                        |
| 32                    | 64 GB                        |
| 40                    | 16 TB                        |

The simulator engine supports reproducible sampling via random seeds (`Simulator(rnd_seed=10)`) and optimized C++ kernels utilizing OpenMP multi-threading and SIMD intrinsics [examples/simulator_tutorial.ipynb:1-124]().

Sources: `examples/simulator_tutorial.ipynb:1-152]()`

---

## Hardware Integration Examples (IBM Q and AQT)
ProjectQ supports execution on physical quantum hardware and third-party cloud platforms using dedicated backend wrappers and setup pipelines.

### IBM Quantum Backend Example
`examples/ibm.py` and `examples/ibmq_tutorial.ipynb` demonstrate hardware execution workflows:
- **Engine Configuration**: `projectq.setups.ibm.get_engine_list()` generates the necessary mapper, compiler, and optimization passes to match hardware connectivity [examples/ibm.py:68-70]().
- **Job Submissions**: `IBMBackend(use_hardware=True, token=token, num_runs=1024, device=device)` handles authentication, QASM translation, and job polling [examples/ibm.py:68-69]().
- **Result Visualization**: `histogram(eng.backend, qureg)` plots measurement outcome frequencies [examples/ibm.py:44]().

### AQT Backend Example
`examples/aqt.py` mirrors the IBM workflow for Austrian Quantum Technologies (AQT) hardware or simulators, utilizing `AQTBackend` and `projectq.setups.aqt.get_engine_list()` [examples/aqt.py:9-70]().

```mermaid
graph TD
    CloudExecution["Cloud Hardware Execution"] -->|Maps to| HardwareCodeEntities
    subgraph HardwareCodeEntities
        IBM[IBMBackend] --> SetupIBM[projectq.setups.ibm.get_engine_list]
        AQT[AQTBackend] --> SetupAQT[projectq.setups.aqt.get_engine_list]
        Main[MainEngine] --> IBM
        Main --> AQT
    end
```
*Figure 3: Mapping cloud hardware integration concepts to ProjectQ backend classes.*

Sources: `examples/ibm.py:1-74](), [examples/aqt.py:1-72](), [examples/ibmq_tutorial.ipynb:1-85]()`

---

# Page: Core Language: Operations and Types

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

# Page: Gate Hierarchy and Standard Gates

# Gate Hierarchy and Standard Gates

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [projectq/ops/__init__.py](projectq/ops/__init__.py)
- [projectq/ops/_basics.py](projectq/ops/_basics.py)
- [projectq/ops/_basics_test.py](projectq/ops/_basics_test.py)
- [projectq/ops/_gates.py](projectq/ops/_gates.py)
- [projectq/ops/_gates_test.py](projectq/ops/_gates_test.py)
- [projectq/setups/decompositions/__init__.py](projectq/setups/decompositions/__init__.py)

</details>



## Purpose and Scope

This page details ProjectQ's core quantum operation and gate abstractions. It covers the abstract base classes rooted in `BasicGate` (`[projectq/ops/_basics.py:66-67]()`), specialization classes such as `SelfInverseGate` (`[projectq/ops/_basics.py:148-152]()`) and `BasicRotationGate` (`[projectq/ops/_basics.py:163-185]()`), the eDSL embedding via bitwise-or operator overloading (`[projectq/ops/_basics.py:186-202]()`), and concrete standard gate instances defined across `projectq/ops/_basics.py` and `projectq/ops/_gates.py`.

---

## 1. Abstract Gate Hierarchy and Base Classes

The foundation of ProjectQ's operation system is the `BasicGate` class (`[projectq/ops/_basics.py:66-67]()`). All quantum gates inherit from `BasicGate` or its specialized derivatives. 

### Key Base Classes
* **`BasicGate`**: The root class for all gates. It provides configuration for interchangeable qubit indices via `self.interchangeable_qubit_indices` (`[projectq/ops/_basics.py:102-102]()`), interface methods for inverse retrieval (`[projectq/ops/_basics.py:104-113]()`), gate merging (`[projectq/ops/_basics.py:115-124]()`), and eDSL command generation (`[projectq/ops/_basics.py:166-184]()`).
* **`SelfInverseGate`**: Inherits from `BasicGate` and implements an identity inverse mapping where $G = G^{-1}$ (`[projectq/ops/_basics.py:148-152]()`). Examples include `HGate`, `XGate`, `YGate`, `ZGate`, and `SwapGate` (`[projectq/ops/_gates.py:62,79,96,113,189]()`).
* **`BasicRotationGate`**: Base class for single-qubit parameterized rotation operations, handling angle normalization modulo $4\pi$ and internal string/LaTeX representations (`[projectq/ops/_basics.py:163-185]()`).
* **`MatrixGate`**: Represents arbitrary unitary operations defined directly by an explicit numpy matrix representation (`[projectq/ops/_basics_test.py:119-124]()`).
* **`BasicMathGate`, `ClassicalInstructionGate`, `FastForwardingGate`**: Auxiliary base classes used for arithmetic operations, classical register manipulations, and circuit control flow or allocation markers (`[projectq/ops/_basics.py:17-18]()`).

```mermaid
graph TD
    BasicGate["BasicGate"] --> SelfInverseGate["SelfInverseGate"]
    BasicGate --> BasicRotationGate["BasicRotationGate"]
    BasicGate --> MatrixGate["MatrixGate"]
    BasicGate --> BasicMathGate["BasicMathGate"]
    BasicGate --> ClassicalInstructionGate["ClassicalInstructionGate"]
    BasicGate --> FastForwardingGate["FastForwardingGate"]
    SelfInverseGate --> HGate["HGate"]
    SelfInverseGate --> XGate["XGate"]
    SelfInverseGate --> YGate["YGate"]
    SelfInverseGate --> ZGate["ZGate"]
    SelfInverseGate --> SwapGate["SwapGate"]
```
*Sources: `projectq/ops/_basics.py:66-185()`, `projectq/ops/_basics_test.py:119-124()`*

---

## 2. eDSL Command Generation and Operator Overloading

ProjectQ provides an embedded Domain Specific Language (eDSL) where quantum operations are applied to qubits and quantum registers (`Qureg`) using the bitwise-or operator (`|`) (`[projectq/ops/_basics.py:20-31]()`).

### Mechanics of `__or__` and Command Building
1. **Operator Overloading**: Every `BasicGate` overloads `__or__` (`[projectq/ops/_basics.py:186-202]()`). When a user writes `Gate | qubits`, `__or__` delegates to `generate_command(qubits)` (`[projectq/ops/_basics.py:186-201]`).
2. **Input Normalization**: `make_tuple_of_qureg(qubits)` normalizes various user-facing syntaxes (single `Qubit`, lists of qubits, `Qureg` instances, or mixed tuples) into canonical `Qureg` representations (`[projectq/ops/_basics.py:127-164]()`).
3. **Engine Validation**: `generate_command` verifies that all target qubits belong to the same engine instance (`[projectq/ops/_basics.py:180-184]()`).
4. **Dispatch**: A `Command` object is constructed and immediately dispatched to the engine chain via `apply_command(cmd)` (`[projectq/ops/_basics.py:184-202]`).

```mermaid
graph TD
    UserCode["Gate | qubits"] --> Overload["BasicGate.__or__"]
    Overload --> Normalize["BasicGate.make_tuple_of_qureg"]
    Normalize --> Validate["Engine Consistency Check"]
    Validate --> CmdGen["Command(eng, gate, qubits)"]
    CmdGen --> Dispatch["apply_command(cmd)"]
```
*Sources: `projectq/ops/_basics.py:127-202()`*

---

## 3. Concrete Standard Gate Instances

ProjectQ pre-instantiates standard single-qubit and multi-qubit gates for immediate use in quantum algorithms.

| Gate Name / Symbol | Python Class | Inverse Symbol / Instance | Description & Matrix Properties |
| :--- | :--- | :--- | :--- |
| **`H`** (Hadamard) | `HGate` (`[projectq/ops/_gates.py:62-63]()`) | `H` (Self-inverse) | Creates superposition: $\frac{1}{\sqrt{2}}\begin{pmatrix} 1 & 1 \\ 1 & -1 \end{pmatrix}$ (`[projectq/ops/_gates.py:70-72]()`). |
| **`X` / `NOT`** | `XGate` (`[projectq/ops/_gates.py:79-80]()`) | `X` (Self-inverse) | Pauli-X bit-flip: $\begin{pmatrix} 0 & 1 \\ 1 & 0 \end{pmatrix}$ (`[projectq/ops/_gates.py:87-89]()`). |
| **`Y`** | `YGate` (`[projectq/ops/_gates.py:96-97]()`) | `Y` (Self-inverse) | Pauli-Y: $\begin{pmatrix} 0 & -i \\ i & 0 \end{pmatrix}$ (`[projectq/ops/_gates.py:103-106]()`). |
| **`Z`** | `ZGate` (`[projectq/ops/_gates.py:113-114]()`) | `Z` (Self-inverse) | Pauli-Z phase-flip: $\begin{pmatrix} 1 & 0 \\ 0 & -1 \end{pmatrix}$ (`[projectq/ops/_gates.py:120-123]()`). |
| **`S`** | `SGate` (`[projectq/ops/_gates.py:130-131]()`) | `Sdag` / `Sdagger` (`[projectq/ops/_gates.py:146-146]()`) | Phase gate ($\sqrt{Z}$): $\begin{pmatrix} 1 & 0 \\ 0 & i \end{pmatrix}$ (`[projectq/ops/_gates.py:134-136]()`). |
| **`T`** | `TGate` (`[projectq/ops/_gates.py:149-150]()`) | `Tdag` / `Tdagger` (`[projectq/ops/_gates.py:165-165]()`) | $\pi/4$ phase gate ($\sqrt{S}$): $\begin{pmatrix} 1 & 0 \\ 0 & e^{i\pi/4} \end{pmatrix}$ (`[projectq/ops/_gates.py:153-155]()`). |
| **`SqrtX`** | `SqrtXGate` (`[projectq/ops/_gates.py:168-169]()`) | `get_inverse(SqrtX)` | Square-root of X gate (`[projectq/ops/_gates.py:171-174]()`). |
| **`Swap`** | `SwapGate` (`[projectq/ops/_gates.py:189-190]()`) | `Swap` (Self-inverse) | Swaps 2 qubits; interchangeable indices `[[0, 1]]` (`[projectq/ops/_gates.py:192-208]()`). |
| **`SqrtSwap`** | `SqrtSwapGate` (`[projectq/ops/_gates.py:216-217]()`) | `get_inverse(SqrtSwap)` | Square-root SWAP gate (`[projectq/ops/_gates.py:228-238]()`). |

*Sources: `projectq/ops/_gates.py:62-242()`*

---

## 4. Rotation, Phase, and Multi-Qubit Rotation Gates

Parameterized rotation and phase gates inherit from rotation base classes and accept floating-point angles.

### Rotation Gate Mapping
* **Single-Qubit Rotations**: `Rx(angle)`, `Ry(angle)`, `Rz(angle)` apply rotations around the X, Y, and Z axes respectively (`[projectq/ops/_gates.py:29-31]()`).
* **Two-Qubit Rotations**: `Rxx(angle)`, `Ryy(angle)`, `Rzz(angle)` apply entangling two-qubit Pauli tensor product rotations (`[projectq/ops/_gates.py:32-34]()`).
* **Phase Gates**: `Ph(angle)` applies a global phase shift, and `R(angle)` (or phase-shift gate) applies a relative phase ($\vert 1 \rangle \rightarrow e^{i\phi} \vert 1 \rangle$) (`[projectq/ops/_gates.py:28,35]()`).

```mermaid
graph TD
    RotationFamily["Rotation and Phase Gates"] --> SingleQubit["Single-Qubit Rotations"]
    RotationFamily --> TwoQubit["Two-Qubit Rotations"]
    RotationFamily --> PhaseOps["Phase Operations"]
    SingleQubit --> Rx["Rx(angle)"]
    SingleQubit --> Ry["Ry(angle)"]
    SingleQubit --> Rz["Rz(angle)"]
    TwoQubit --> Rxx["Rxx(angle)"]
    TwoQubit --> Ryy["Ryy(angle)"]
    TwoQubit --> Rzz["Rzz(angle)"]
    PhaseOps --> Ph["Ph(angle)"]
    PhaseOps --> R["R(angle)"]
```
*Sources: `projectq/ops/_gates.py:28-35()`*

---

# Page: Meta-Gates, Commands, Qubits and Registers

# Meta-Gates, Commands, Qubits and Registers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [projectq/cengines/_basics.py](projectq/cengines/_basics.py)
- [projectq/cengines/_testengine_test.py](projectq/cengines/_testengine_test.py)
- [projectq/ops/_metagates.py](projectq/ops/_metagates.py)
- [projectq/ops/_metagates_test.py](projectq/ops/_metagates_test.py)
- [projectq/types/__init__.py](projectq/types/__init__.py)
- [projectq/types/_qubit.py](projectq/types/_qubit.py)
- [projectq/types/_qubit_test.py](projectq/types/_qubit_test.py)

</details>



This page covers the core data structures and meta-operations of the ProjectQ embedded Domain-Specific Language (eDSL). It details how quantum registers and qubits are managed, how operations are encapsulated into command objects, and how meta-gates (`DaggeredGate`, `ControlledGate`, `Tensor`, and `All`) dynamically modify and compose quantum operations.

---

## 1. Qubit and Register Types

ProjectQ defines a hierarchy of qubit reference classes in `projectq/types/_qubit.py` to handle logical resource allocation, automatic garbage collection, and safe pipeline transmission.

### BasicQubit and Qubit
- **`BasicEngine` / `BasicQubit`**: The base class for qubit references (`[projectq/types/_qubit.py:35-85]()`). It stores an integer `id` and a reference to the owning engine (`engine`). It implements comparisons, hashing, and boolean conversion based on measurement results [projectq/types/_qubit.py:53-84]().
- **`Qubit`**: Subclass of `BasicQubit` representing a logical qubit [projectq/types/_qubit.py:87-127](). It implements automatic resource management via Python's garbage collector (`__del__`) [projectq/types/_qubit.py:97-109](). When a `Qubit` variable goes out of scope and is destroyed, its destructor automatically triggers deallocation through the engine pipeline by converting itself into a `WeakQubitRef` and invoking `deallocate_qubit()` [projectq/types/_qubit.py:106-108](). To prevent double-free bugs and handle safe scoping, `Qubit` objects are marked non-copyable (`__copy__` and `__deepcopy__` return `self`) [projectq/types/_qubit.py:110-127]().

### WeakQubitRef and Qureg
- **`WeakQubitRef`**: Subclass of `BasicQubit` used internally within `Command` objects [projectq/types/_qubit.py:129-137](). Unlike `Qubit`, `WeakQubitRef` does not execute automatic deallocation upon destruction, allowing safe duplication and propagation through compiler engines where original user scopes may have shifted.
- **`Qureg`**: A subclass of Python's built-in `list` representing a quantum register [projectq/types/_qubit.py:140-194](). It simplifies measurement access for single-qubit registers (e.g., evaluating `bool(qureg)` or `int(qureg)` directly when length is 1) [projectq/types/_qubit.py:148-174]() and implements custom pretty-printing for ranges of qubit IDs [projectq/types/_qubit.py:176-194]().

```mermaid
graph TD
    A["MainEngine"] -->|"allocate_qubit()"| B["Qureg"]
    B -->|"contains"| C["Qubit"]
    C -->|"out of scope / __del__"| D["WeakQubitRef"]
    D -->|"Deallocate Command"| E["Compiler Pipeline"]

    classDef default fill:none,stroke:#000,stroke-width:1px;
```
*Figure 1: Qubit allocation, scoping, and conversion lifecycle.*

Sources: `projectq/types/_qubit.py:35-194()`, `projectq/cengines/_basics.py:84-161()`

---

## 2. Command Objects

Operations in ProjectQ are not executed immediately upon eDSL invocation (e.g., `H | qubit`). Instead, they construct `Command` objects that encapsulate the target gate, argument qubits, control qubits, and compiler metadata tags. Commands are then forwarded down the compiler engine linked list.

- A `Command` holds attributes including `engine`, `gate`, `qubits` (a tuple of quregs), `control_qubits`, and a list of `tags`.
- When operations are applied using the bitwise OR operator (`|`), the eDSL constructs these commands and passes them to the engine hierarchy via `engine.send()` [projectq/cengines/_basics.py:106]().

Sources: `projectq/cengines/_basics.py:84-118()`, `projectq/ops/_metagates.py:185-202()`

---

## 3. Meta-Gates and Modifiers

ProjectQ provides meta-gates and helper functions in `projectq/ops/_metagates.py` to dynamically construct inverse operations, controlled gates, and tensor products.

### DaggeredGate and get_inverse()
- **`DaggeredGate`**: A wrapper class (`[projectq/ops/_metagates.py:38-96]()`) that represents the inverse (conjugate transpose) of an arbitrary gate. If the underlying gate defines a matrix, `DaggeredGate` computes its conjugate transpose via `gate.matrix.getH()` [projectq/ops/_metagates.py:71](). If no explicit inverse exists, compiler engines can use auto-replacers to invert decomposition rules.
- **`get_inverse(gate)`**: Helper function that attempts to call `gate.get_inverse()`, falling back to returning a `DaggeredGate(gate)` if `NotInvertible` is raised [projectq/ops/_metagates.py:98-116]().

### ControlledGate and C()
- **`ControlledGate`**: A wrapper class (`[projectq/ops/_metagates.py:136-202]rout()`) enabling multi-controlled operations. It tracks the number of control qubits (`_n`) [projectq/ops/_metagates.py:161-175]() and overrides the `__or__` operator to parse control qubits from the leading positions of the input argument tuple [projectq/ops/_metagates.py:185-202]().
- **`C(gate, n=1)`**: Meta-function used to cleanly instantiate `ControlledGate(gate, n)` [projectq/ops/_metagates.py:141](). Multiple or nested calls accumulate control levels.

### Tensor and All
- **`Tensor` / `All`**: Meta-gates that take a single-qubit gate and broadcast or tensored-apply it across a collection of target qubits. For example, `Tensor(H) | (qb1, qb2)` or `All(Measure) | qureg` apply the gate to all specified elements in parallel.

```mermaid
graph TD
    A["User eDSL Call"] -->|"C(X, 1) | (ctrl, target)"| B["ControlledGate"]
    B -->|"Parses controls"| C["Command Object"]
    C -->|"engine.send()"| D["BasicEngine Pipeline"]
    
    E["get_inverse(gate)"] -->|"Has get_inverse()"| F["Inverted Gate"]
    E -->|"Raises NotInvertible"| G["DaggeredGate"]

    classDef default fill:none,stroke:#000,stroke-width:1px;
```
*Figure 2: Meta-gate wrapping flow for controlled and daggered operations.*

Sources: `projectq/ops/_metagates.py:31-202()`, `projectq/ops/_metagates_test.py:40-198()`

---

## 4. Entity Mapping Architecture

The following diagram links natural language concepts of the core language and meta-operations to their concrete Python classes in the codebase.

```mermaid
graph TD
    subgraph Natural_Language_Space
        Q["Quantum Register / Qubit"]
        Cmd["Quantum Operation / Command"]
        Inv["Inverse / Adjoint Gate"]
        Ctrl["Controlled Gate"]
    end

    subgraph Code_Entity_Space
        Q --> Qureg["projectq.types.Qureg"]
        Q --> QubitClass["projectq.types.Qubit"]
        Q --> WeakRef["projectq.types.WeakQubitRef"]
        
        Cmd --> CommandObj["projectq.ops._command.Command"]
        
        Inv --> Dag["projectq.ops._metagates.DaggeredGate"]
        Inv --> InvFunc["projectq.ops._metagates.get_inverse"]
        
        Ctrl --> CGate["projectq.ops._metagates.ControlledGate"]
        Ctrl --> CFunc["projectq.ops._metagates.C"]
    end

    classDef default fill:none,stroke:#000,stroke-width:1px;
```
*Figure 3: Mapping from conceptual quantum programming terms to ProjectQ code entities.*

Sources: `projectq/types/_qubit.py:35-194()`, `projectq/ops/_metagates.py:31-202()`

---

# Page: Qubit Operators and Time Evolution

# Qubit Operators and Time Evolution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [projectq/libs/revkit/_control_function_test.py](projectq/libs/revkit/_control_function_test.py)
- [projectq/ops/_qaagate.py](projectq/ops/_qaagate.py)
- [projectq/ops/_qaagate_test.py](projectq/ops/_qaagate_test.py)
- [projectq/ops/_qpegate.py](projectq/ops/_qpegate.py)
- [projectq/ops/_qpegate_test.py](projectq/ops/_qpegate_test.py)
- [projectq/ops/_qubit_operator.py](projectq/ops/_qubit_operator.py)
- [projectq/ops/_qubit_operator_test.py](projectq/ops/_qubit_operator_test.py)
- [projectq/ops/_state_prep.py](projectq/ops/_state_prep.py)
- [projectq/ops/_state_prep_test.py](projectq/ops/_state_prep_test.py)
- [projectq/ops/_time_evolution.py](projectq/ops/_time_evolution.py)
- [projectq/ops/_time_evolution_test.py](projectq/ops/_time_evolution_test.py)
- [projectq/setups/decompositions/amplitudeamplification.py](projectq/setups/decompositions/amplitudeamplification.py)
- [projectq/setups/decompositions/amplitudeamplification_test.py](projectq/setups/decompositions/amplitudeamplification_test.py)
- [projectq/setups/decompositions/phaseestimation_test.py](projectq/setups/decompositions/phaseestimation_test.py)
- [projectq/setups/decompositions/qubitop2onequbit.py](projectq/setups/decompositions/qubitop2onequbit.py)
- [projectq/setups/decompositions/qubitop2onequbit_test.py](projectq/setups/decompositions/qubitop2onequbit_test.py)
- [projectq/setups/decompositions/stateprep2cnot.py](projectq/setups/decompositions/stateprep2cnot.py)
- [projectq/setups/decompositions/stateprep2cnot_test.py](projectq/setups/decompositions/stateprep2cnot_test.py)

</details>



## Purpose and Scope

This page documents advanced quantum operators, Hamiltonian simulation constructs, state preparation routines, and higher-level algorithmic gates in ProjectQ. Specifically, it covers the algebraic representation of Pauli operator sums via `QubitOperator`, time evolution propagators via `TimeEvolution`, arbitrary state preparation via `StatePreparation`, and quantum algorithmic primitives such as Quantum Amplitude Amplification (`QAA`) and Quantum Phase Estimation (`QPE`), along with their associated compiler decomposition rules.

Sources: [`projectq/ops/_qubit_operator.py:14-15`]() [`projectq/ops/_time_evolution.py:15-16`]() [`projectq/ops/_state_prep.py:15-16`]() [`projectq/ops/_qaagate.py:15-16`]()

---

## QubitOperator Algebra and Data Structures

The `QubitOperator` class represents a linear combination of tensor products of Pauli operators ('I', 'X', 'Y', 'Z') acting on distinct qubits. It extends `BasicGate` and overloads arithmetic operations (`+`, `-`, `*`, `+=`) to support symbolic Hamiltonian assembly and observable specification.

### Data Layout and Initialization
A `QubitOperator` instance stores its terms inside a dictionary attribute `self.terms`. 
- **Keys**: Sorted tuples of non-trivial local Pauli actions, where each element is a tuple `(qubit_index, pauli_string)`. The identity operator is represented by an empty tuple `()`.
- **Values**: Complex or real coefficients representing the amplitude of each Pauli product term.

Initialization accepts a string descriptor (e.g., `'X0 Y2 Z5'`), a tuple of tuples, or an empty term for identity/zero operators, alongside an optional scalar coefficient.

```python
# Example initialization and algebra
hamiltonian = 0.5 * QubitOperator('X0 X5') + 1.2 * QubitOperator('Z1')
```

### Key Methods and Validation
- `__init__(term, coefficient)`: Validates that coefficients are numeric types (`int`, `float`, `complex`) and that Pauli actions belong to `{'X', 'Y', 'Z'}` with non-negative integer qubit indices [projectq/ops/_qubit_operator.py:97-150]().
- `compress(tol)`: Removes terms whose absolute coefficients fall below a specified numerical tolerance `tol` [projectq/ops/_qubit_operator_test.py:132-160]().
- `get_inverse()`: Computes the inverse of a unitary `QubitOperator` by conjugating its coefficients or raising `NotInvertible` if multiple non-commuting terms exist [projectq/ops/_qubit_operator_test.py:194-202]().
- `get_merged(other)`: Combines compatible single-term operators [projectq/ops/_qubit_operator_test.py:204-213]().

Sources: [`projectq/ops/_qubit_operator.py:50-150`]() [`projectq/ops/_qubit_operator_test.py:30-213`]()

---

## Hamiltonian Simulation and TimeEvolution Gate

The `TimeEvolution` class implements the unitary propagator corresponding to time evolution under a specified Hamiltonian:

$$U(t) = \exp(-i H t)$$

where $H$ is a hermitian `QubitOperator` and $t$ is a real numeric time value.

### Implementation Details
- **Hermiticity Enforcement**: During initialization, `TimeEvolution` verifies that all coefficients in the provided `QubitOperator` are purely real (imaginary component strictly zero). If any term has a non-zero imaginary component, `NotHermitianOperatorError` is raised [projectq/ops/_time_evolution.py:52-80]().
- **Register Rescaling (`__or__`)**: When applied to a quantum register via the `|` operator, `TimeEvolution` inspects the index bounds of its Hamiltonian terms and automatically shifts/rescales qubit indices to match the target register layout passed in the eDSL expression [projectq/ops/_time_evolution.py:127-168]().
- **Merging and Inversion**: `get_inverse()` negates the time parameter $t$. `get_merged()` combines two `TimeEvolution` gates acting on proportional Hamiltonians by summing their effective times [projectq/ops/_time_evolution.py:81-125]().

```mermaid
title "TimeEvolution Data Flow and Validation"
graph TD
    A["User Expression: TimeEvolution(t, H) | qureg"] --> B["__init__ checks Hamiltonian Hermiticity"]
    B --> C{"Coefficients Real?"}
    C -->|No| D["Raise NotHermitianOperatorError"]
    C -->|Yes| E["Store time and deepcopy Hamiltonian"]
    E --> F["__or__ validates single qureg/qubit target"]
    F --> G["Rescale qubit indices & send Command to MainEngine"]

    subclass SourceFiles
    style A fill:#f9f,stroke:#333,stroke-width:1px
    style B fill:#f9f,stroke:#333,stroke-width:1px
    style F fill:#f9f,stroke:#333,stroke-width:1px
    end
```

Sources: [`projectq/ops/_time_evolution.py:29-168`]() [`projectq/ops/_time_evolution_test.py:30-191`]()

---

## StatePreparation Gate and Decompositions

The `StatePreparation` gate transforms an allocated quantum register initialized in the computational basis state $|0\rangle^{\otimes n}$ into an arbitrary target quantum state defined by a normalized vector of probability amplitudes.

### Gate Definition and Decomposition
- `StatePreparation` stores a list of complex amplitudes (`final_state`) whose length must equal $2^n$ for an $n$-qubit register, satisfying unit norm $\sum |\alpha_i|^2 = 1$ [projectq/ops/_state_prep.py:20-42]().
- **Decomposition Module**: The `stateprep2cnot` decomposition rule translates a `StatePreparation` command into a sequence of uniformly controlled rotations (`UniformlyControlledRy`, `UniformlyControlledRz`) and global phase shifts (`Ph`) following standard circuit synthesis techniques [projectq/setups/decompositions/stateprep2cnot.py:30-86]().

Sources: [`projectq/ops/_state_prep.py:20-42`]() [`projectq/setups/decompositions/stateprep2cnot.py:30-90`]()

---

## Algorithmic Primitives: QAA, QPE, and QFT Decompositions

ProjectQ provides high-level gate abstractions for quantum algorithms that are lowered through decomposition rule sets into primitive hardware-supported gate sets.

### Quantum Amplitude Amplification (QAA)
- **Class**: `QAA` encapsulated in `projectq.ops` [projectq/ops/_qaagate.py:20-79]().
- **Parameters**: Takes an initialization algorithm callable (`algorithm`) and a marked-state marking oracle callable (`oracle`) [projectq/ops/_qaagate.py:74-78]().
- **Decomposition**: The `amplitudeamplification` module unwraps `QAA` into oracle applications, inverse algorithm invocations, conditional phase reflections, and targeted multi-qubit inversions [projectq/setups/decompositions/amplitudeamplification.py:79-110]().

### Quantum Phase Estimation (QPE)
- Evaluates eigenvalues of unitary operators or time-evolution propagators using ancilla estimation registers and inverse Quantum Fourier Transforms (`QFT`). Decomposed via `phaseestimation` and `qft2crandhadamard` rule modules [projectq/setups/decompositions/phaseestimation_test.py:33-40]().

Sources: [`projectq/ops/_qaagate.py:20-83`]() [`projectq/setups/decompositions/amplitudeamplification.py:79-110`]() [`projectq/setups/decompositions/phaseestimation_test.py:33-40`]()

---

## Code-to-Concept Architecture Diagrams

The following diagrams bridge natural language concepts to concrete ProjectQ code entities (files, classes, and methods).

```mermaid
title "Concept-to-Code Mapping: Operator Algebra and Simulation"
graph LR
    subgraph NaturalLanguage["Natural Language Space"]
        NL1["Hamiltonian Sum of Paulis"]
        NL2["Time Evolution Propagator"]
        NL3["Arbitrary State Preparation"]
    end

    subgraph CodeSpace["Code Entity Space"]
        C1["projectq.ops._qubit_operator.QubitOperator"]
        C2["projectq.ops._time_evolution.TimeEvolution"]
        C3["projectq.ops._state_prep.StatePreparation"]
        C4["projectq.setups.decompositions.stateprep2cnot"]
    end

    NL1 --> C1
    NL2 --> C2
    NL3 --> C3
    C3 -.->|"Decomposed by"| C4

    style C1 fill:#f9f,stroke:#333,stroke-width:1px
    style C2 fill:#f9f,stroke:#333,stroke-width:1px
    style C3 fill:#f9f,stroke:#333,stroke-width:1px
    style C4 fill:#f9f,stroke:#333,stroke-width:1px
```

Sources: [`projectq/ops/_qubit_operator.py:50-136`]() [`projectq/ops/_time_evolution.py:29-80`]() [`projectq/ops/_state_prep.py:20-42`]() [`projectq/setups/decompositions/stateprep2cnot.py:30-90`]()

```mermaid
title "Concept-to-Code Mapping: Algorithmic Gates and Compilation"
graph LR
    subgraph NaturalLanguage["Natural Language Space"]
        A1["Quantum Amplitude Amplification"]
        A2["Phase Estimation"]
        A3["Unitary QubitOperator Lowering"]
    end

    subgraph CodeSpace["Code Entity Space"]
        S1["projectq.ops._qaagate.QAA"]
        S2["projectq.setups.decompositions.amplitudeamplification._decompose_QAA"]
        S3["projectq.setups.decompositions.qubitop2onequbit._decompose_qubitop"]
        S4["projectq.cengines.DecompositionRule"]
    end

    A1 --> S1
    S1 --> S2
    A3 --> S3
    S2 --> S4
    S3 --> S4

    style S1 fill:#f9f,stroke:#333,stroke-width:1px
    style S2 fill:#f9f,stroke:#333,stroke-width:1px
    style S3 fill:#f9f,stroke:#333,stroke-width:1px
    style S4 fill:#f9f,stroke:#333,stroke-width:1px
```

Sources: [`projectq/ops/_qaagate.py:20-79`]() [`projectq/setups/decompositions/amplitudeamplification.py:79-110`]() [`projectq/setups/decompositions/qubitop2onequbit.py:29-49`]()

---

# Page: Meta Instructions (Compute/Uncompute, Loop, Control, Dagger)

# Meta Instructions (Compute/Uncompute, Loop, Control, Dagger)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [projectq/cengines/_optimize.py](projectq/cengines/_optimize.py)
- [projectq/meta/__init__.py](projectq/meta/__init__.py)
- [projectq/meta/_compute.py](projectq/meta/_compute.py)
- [projectq/meta/_compute_test.py](projectq/meta/_compute_test.py)
- [projectq/meta/_control_test.py](projectq/meta/_control_test.py)
- [projectq/meta/_dagger.py](projectq/meta/_dagger.py)
- [projectq/meta/_logicalqubit.py](projectq/meta/_logicalqubit.py)
- [projectq/meta/_loop.py](projectq/meta/_loop.py)
- [projectq/meta/_loop_test.py](projectq/meta/_loop_test.py)

</details>



## Purpose and Scope

The `projectq.meta` module provides high-level eDSL context managers and compiler engine utilities that simplify the writing of complex quantum algorithms. These meta-instructions—namely `Compute`/`Uncompute`, `Loop`, `Control`, and `Dagger`—intercept command streams via temporary compiler engines (`BasicEngine` subclasses) inserted dynamically into the engine pipeline. They allow blocks of code to be inverted, repeated, conditioned on control qubits, or separated into uncomputation steps, minimizing manual boilerplate and enabling advanced circuit synthesis.

Sources: `projectq/meta/__init__.py:1-37`()

---

## 1. Engine Insertion and Pipeline Utilities

Meta instructions operate by dynamically mutating the compiler engine linked list during the entry and exit of Python `with`-statements. This is managed by helper functions that insert temporary metadata-handling engines immediately after the `MainEngine` (or the engine invoking the context) and remove them upon context exit.

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        Ctx[""with MetaContext(eng):""]
    end
    subgraph "CodeEntitySpace"
        MainEng["MainEngine"]
        MetaEng["BasicEngine (ComputeEngine / LoopEngine / DaggerEngine)"]
        NextEng["Next Engine / Backend"]
        
        MainEng -->|"insert_engine()"| MetaEng
        MetaEng -->|"send()"| NextEng
        MetaEng -->|"drop_engine_after()"| MainEng
    end
    Ctx --> MainEng
```
*Figure 1: Bridging natural language context managers to compiler engine insertion utilities.*

Sources: `projectq/meta/_compute.py:28-29`(), `projectq/meta/_loop.py:31-32`(), `projectq/meta/_dagger.py:28-29`()

---

## 2. Compute, Uncompute, and CustomUncompute

The `Compute` and `Uncompute` block construct facilitates reversible quantum computing patterns (e.g., in phase estimation or arithmetic oracles). Inside a `with Compute(eng):` block, generated gates are annotated with a `ComputeTag` and cached. When `Uncompute(eng)` is called, the cached operations are executed in reverse order with their inverse gates, annotated with `UncomputeTag`.

### Key Classes and Data Flow
- **`ComputeTag` & `UncomputeTag`**: Marker tags appended to `Command.tags` to distinguish compute versus uncompute phases [projectq/meta/_compute.py:35-49]().
- **`ComputeEngine`**: Inherits from `BasicEngine` [projectq/meta/_compute.py:62](). It intercepts commands, stores them in `self._l`, tracks allocated and deallocated qubit IDs (`self._allocated_qubit_ids`, `self._deallocated_qubit_ids`), and handles complex ancilla lifecycle management during `run_uncompute()` [projectq/meta/_compute.py:65-82]().

```mermaid
graph TD
    subgraph "CodeEntitySpace"
        CE[ComputeEngine]
        CE -->|Cache Command| Store[self._l List]
        CE -->|Track Ancillas| QSet[Allocation Sets]
        CE -->|run_uncompute| Rev[Reverse Command Stream]
        Rev -->|get_inverse| InvGates[Inverted Gates]
        InvGates -->|Add UncomputeTag| Send[Send to Next Engine]
    end
```
*Figure 2: Data flow and execution path of `ComputeEngine.run_uncompute()`.*

Sources: `projectq/meta/_compute.py:1-158`(), `projectq/meta/_compute_test.py:51-90`()

---

## 3. Loop Instructions

The `Loop` context manager executes a block of quantum operations a specified number of times.

### Implementation Mechanics
- **`LoopTag`**: Uniquely identifies a loop iteration count (`self.num`) and assigns a monotonically increasing loop tag ID [projectq/meta/_loop.py:34-48]().
- **`LoopEngine`**: Intercepts commands inside `with Loop(eng, num):` [projectq/meta/_loop.py:50-56](). 
  - If the downstream engine supports `LoopTag` (via `is_meta_tag_handler`), `LoopEngine` appends `LoopTag` directly to the commands and streams them.
  - If downstream engines do not support `LoopTag`, `LoopEngine` buffers the loop body and unrolls it explicitly. During unrolling, local ancilla qubits allocated within the loop body are reallocated per iteration to avoid ID collisions [projectq/meta/_loop.py:77-121]().

Sources: `projectq/meta/_loop.py:1-166`(), `projectq/meta/_loop_test.py:52-116`()

---

## 4. Dagger Inversion Context

The `Dagger` context manager inverts an entire sub-circuit block automatically.

### Mechanics
- **`DaggerEngine`**: Buffers incoming commands via `receive(command_list)` while recording allocation and deallocation of local qubits [projectq/meta/_dagger.py:31-71]().
- **`Dagger.__exit__`**: Triggers `DaggerEngine.run()`, which iterates through stored commands in reverse order, extracts the inverse gate using `cmd.get_inverse()`, and sends them down the pipeline [projectq/meta/_dagger.py:41-57, 130-141]().

```mermaid
graph TD
    subgraph "CodeEntitySpace"
        Dag[Dagger Context] -->|__enter__| DE[DaggerEngine]
        DE -->|receive| Buf[Store Commands]
        Dag -->|__exit__| Run[DaggerEngine.run]
        Run -->|reversed()| Rev[Reverse Command List]
        Rev -->|get_inverse| Inv[Send Inverted Command]
        DE -->|drop_engine_after| Main[MainEngine Pipeline]
    end
```
*Figure 3: Execution lifecycle of the `Dagger` context manager and `DaggerEngine`.*

Sources: `projectq/meta/_dagger.py:1-142`()

---

## 5. Control Context and State Management

The `Control` meta instruction wraps operations to execute conditionally based on control qubits and specified control states (supporting both positive and negative controls).

### Key Functions
- **`canonical_ctrl_state(state, num_qubits)`**: Normalizes control state representations (integers, binary strings, `CtrlAll.Zero`, `CtrlAll.One`) into canonical binary control strings [projectq/meta/_control_test.py:31-60]().
- **`has_negative_control(cmd)`**: Inspects a `Command` object to determine if any control qubit requires a zero (negative) state [projectq/meta/_control_test.py:62-78]().

Sources: `projectq/meta/__init__.py:26-31`(), `projectq/meta/_control_test.py:31-78`()

---

# Page: Compiler Engine Pipeline

# Compiler Engine Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [projectq/cengines/__init__.py](projectq/cengines/__init__.py)
- [projectq/cengines/_main.py](projectq/cengines/_main.py)
- [projectq/cengines/_main_test.py](projectq/cengines/_main_test.py)
- [projectq/cengines/_withflushing_test.py](projectq/cengines/_withflushing_test.py)
- [projectq/meta/_util.py](projectq/meta/_util.py)
- [projectq/meta/_util_test.py](projectq/meta/_util_test.py)

</details>



The compiler engine pipeline in ProjectQ is responsible for transforming quantum circuits from high-level eDSL expressions into optimized, hardware-compatible instruction sets. Quantum operations flow as `Command` objects through a singly-linked list of compiler engines, starting from the `MainEngine` and terminating at a target backend (such as a simulator or hardware interface) [projectq/cengines/_main.py:53-69](), [projectq/meta/_util.py:18-37](). 

This parent page provides a high-level architectural overview of the pipeline components. For in-depth technical details, refer to the individual child pages linked below.

```mermaid
graph TD
  MainEngine["MainEngine"] --> EngineList["BasicEngine Linked List"]
  EngineList --> AutoReplacer["AutoReplacer"]
  AutoReplacer --> LocalOptimizer["LocalOptimizer"]
  LocalOptimizer --> Backend["Simulator / Backend"]
  
  subclassDef default fill:#fff,stroke:#000,stroke-width:1px;
```
*Sources: [projectq/cengines/_main.py:53-69](), [projectq/meta/_util.py:18-37]()*

---

## 3.1. MainEngine and BasicEngine

The entry point of the compilation pipeline is `MainEngine`, which inherits from `BasicEngine` and manages qubit allocation, measurement result caching, global engine settings, and pipeline flushing [projectq/cengines/_main.py:53-70](). Compiler engines are organized as a singly-linked list where each engine references the next via its `next_engine` attribute [projectq/meta/_util.py:18-37](). 

`MainEngine` tracks active qubits using weak references and provides facilities for inserting or dropping engines dynamically at runtime using utility functions like `insert_engine` and `drop_engine_after` [projectq/cengines/_main.py:60-68](), [projectq/meta/_util.py:18-55]().

For detailed mechanics on engine linked lists, qubit allocation, measurement tracking, flushing, error handling, and dynamic insertion, see [MainEngine and BasicEngine](#3.1).

*Sources: [projectq/cengines/_main.py:53-169](), [projectq/meta/_util.py:18-55]()*

---

## 3.2. Optimization and Command Rewriting Engines

Optimization and rewriting engines inspect streams of `Command` objects to eliminate redundancies, commute gates, or adjust instruction modifiers. Key components include `LocalOptimizer` (which caches and optimizes gates locally within a sliding window), `CommandModifier` (which modifies gate controls or tags), `SwapAndCNOTFlipper` (which optimizes CNOT orientations and swap sequences), and `TagRemover` [projectq/cengines/__init__.py:19-38]().

```mermaid
graph TD
  IncomingCmd["Command Stream"] --> LocalOptimizer["LocalOptimizer (projectq.cengines.LocalOptimizer)"]
  LocalOptimizer --> CommandModifier["CommandModifier (projectq.cengines.CommandModifier)"]
  CommandModifier --> SwapAndCNOTFlipper["SwapAndCNOTFlipper (projectq.cengines.SwapAndCNOTFlipper)"]
  SwapAndCNOTFlipper --> OutgoingCmd["Optimized Command Stream"]
```
*Sources: [projectq/cengines/__init__.py:19-38]()*, [projectq/cengines/_main_test.py:107-109]()

For details on local optimization caching strategies, command rewriting rules, and test engines, see [Optimization and Command Rewriting Engines](#3.2).

*Sources: [projectq/cengines/__init__.py:19-38](), [projectq/cengines/_main_test.py:107-109]()*

---

## 3.3. Decomposition Replacer Engine

The decomposition replacer subsystem translates high-level gates into native hardware instruction sets using rule-based replacement. `AutoReplacer` matches incoming gates against a `DecompositionRuleSet` containing individual `DecompositionRule` objects [projectq/cengines/__init__.py:30-35](). It coordinates with `InstructionFilter` instances to decide whether a given gate should be decomposed or passed through unmodified.

For details on `AutoReplacer`, decomposition rule matching, rule sets, and instruction filtering mechanics, see [Decomposition Replacer Engine](#3.3).

*Sources: [projectq/cengines/__init__.py:30-35]()*

---

## 3.4. Qubit Mappers

Qubit mappers bridge logical qubit indices to physical hardware layout constraints. Engines such as `LinearMapper`, `GridMapper` (`_twodmapper`), `ManualMapper`, and hardware-specific mappers like `IBM5QubitMapper` insert `SWAP` networks to satisfy physical connectivity graphs [projectq/cengines/__init__.py:21-28](). The base class `BasicMapperEngine` defines the shared interface for tracking `current_mapping` and route calculation [projectq/cengines/__init__.py:21]().

For details on mapping algorithms, swap insertion strategies, and hardware topology constraints, see [Qubit Mappers](#3.4).

*Sources: [projectq/cengines/__init__.py:21-28]()*

---

# Page: MainEngine and BasicEngine

# MainEngine and BasicEngine

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [projectq/cengines/_basics.py](projectq/cengines/_basics.py)
- [projectq/cengines/_main.py](projectq/cengines/_main.py)
- [projectq/cengines/_main_test.py](projectq/cengines/_main_test.py)
- [projectq/cengines/_testengine_test.py](projectq/cengines/_testengine_test.py)
- [projectq/meta/_util.py](projectq/meta/_util.py)
- [projectq/meta/_util_test.py](projectq/meta/_util_test.py)
- [projectq/types/_qubit.py](projectq/types/_qubit.py)
- [projectq/types/_qubit_test.py](projectq/types/_qubit_test.py)

</details>



## Purpose and Scope
This page details the core architectural backbone of ProjectQ's compiler pipeline: `MainEngine` and `BasicEngine`. Together, they form the singly-linked list structure through which quantum operations (`Command` objects) flow from the user-facing eDSL to backend simulators or hardware [projectq/cengines/_main.py:15-69](), [projectq/cengines/_basics.py:39-52](). This section covers initialization, qubit lifecycle management, measurement storage, circuit flushing, error handling mechanics, and runtime engine insertion/removal utilities.

Sources: [projectq/cengines/_main.py:15-69](), [projectq/cengines/_basics.py:39-52]()

---

## Engine Linked List Architecture

The execution pipeline is anchored by `MainEngine` [projectq/cengines/_main.py:53](), which inherits from `BasicEngine` [projectq/cengines/_basics.py:39](). When a `MainEngine` is instantiated, it stitches together a sequence of compiler engines specified in `engine_list` (defaulting to `projectq.setups.default.get_engine_list()`) and terminates the chain with a backend (defaulting to `Simulator()`) [projectq/cengines/_main.py:71-152]().

Each engine in the chain maintains references to its successor (`next_engine`) and the root orchestrator (`main_engine`) [projectq/cengines/_basics.py:48-52]().

```mermaid
title "Compiler Pipeline Architecture"
graph TD
    User["User Code / eDSL"] --> MainEngine["MainEngine (projectq.cengines._main.MainEngine)"]
    MainEngine --> Engine1["BasicEngine / Compiler Engine (projectq.cengines._basics.BasicEngine)"]
    Engine1 --> EngineN["... (projectq.cengines)"]
    EngineN --> Backend["Backend / Simulator (projectq.backends)"]
```

Sources: [projectq/cengines/_main.py:53-152](), [projectq/cengines/_basics.py:39-62]()

---

## Qubit Allocation, Types, and Resource Management

Qubits are managed via specialized types defined in `projectq.types` and allocated through engine methods. 

### Qubit Classes
- **`BasicService` / `BasicQubit`**: Base class holding an engine reference and a unique `id` [projectq/types/_qubit.py:35-52]().
- **`Qubit`**: Represents a logical qubit with automatic garbage-collection cleanup [projectq/types/_qubit.py:87-95](). When a `Qubit` instance goes out of scope, its `__del__` method automatically triggers `deallocate_qubit` on its owning engine [projectq/types/_qubit.py:97-109]().
- **`WeakQubitRef`**: Lightweight reference used internally inside `Command` objects to prevent circular references and premature destruction issues during pipeline transmission [projectq/types/_qubit.py:129-137]().
- **`Qureg`**: A subclass of `python:list` representing a register of qubits, enabling utility formatting and single-qubit boolean/integer evaluations [projectq/types/_qubit.py:140-194]().

### Allocation Mechanics
When `allocate_qubit(dirty=False)` is invoked on a `BasicEngine`:
1. A unique ID is requested from `MainEngine.get_new_qubit_id()` [projectq/cengines/_basics.py:104]().
2. A `Qubit` and `Qureg` are instantiated [projectq/cengines/_basics.py:105]().
3. If `dirty=True`, a `DirtyQubitTag` is attached if supported, and the ID is tracked in `MainEngine.dirty_qubits` [projectq/cengines/_basics.py:107-114]().
4. The qubit is registered in `MainEngine.active_qubits` (as a `weakref.WeakSet`) [projectq/cengines/_main.py:127](), [projectq/cengines/_basics.py:115]().
5. An `Allocate` command is dispatched via `self.send([cmd])` [projectq/cengines/_basics.py:116]().

Sources: [projectq/types/_qubit.py:35-194](), [projectq/cengines/_basics.py:84-161]()

---

## Measurements and Result Storage

`MainEngine` tracks measurement outcomes via its internal `_measurements` dictionary [projectq/cengines/_main.py:128](). 
- When a qubit is measured, its result is stored against its identifier using `set_measurement_result(qubit, value)`.
- Accessing measurement values via `bool(qubit)` or `int(qubit)` invokes `BasicQubit.__bool__`, querying the parent `MainEngine` [projectq/types/_qubit.py:57-64]().
- If a measurement result is accessed before the qubit has been measured, `NotYetMeasuredError` is raised [projectq/cengines/_main.py:30-31]().

Sources: [projectq/cengines/_main.py:30-31](), [projectq/types/_qubit.py:57-64]()

---

## Flushing, Error Handling, and Program Cleanup

### Flushing
Commands can be buffered in optimization engines (e.g., `LocalOptimizer`). Calling `eng.flush()` sends a `FlushGate` command down the pipeline, forcing all intermediate engines to process and clear their command buffers [projectq/cengines/_main_test.py:107-115](). `eng.flush(deallocate_qubits=True)` also deallocates remaining active qubits [projectq/cengines/_main_test.py:149-152]().

### Error Handling & Exceptions
- **`UnsupportedEngineError`**: Raised during `MainEngine` initialization if an invalid backend or engine (not subclassing `BasicEngine`) is provided [projectq/cengines/_main.py:34-36], [projectq/cengines/_main.py:137-166]().
- **`LastEngineException`**: Thrown when the terminal engine (backend) attempts to forward a command to a non-existent next engine [projectq/cengines/_basics.py:21-36]().
- **`atexit` Cleanup**: `MainEngine` registers a garbage-collection/exit hook (`_delfun`) that flushes remaining commands and ensures proper deallocation of surviving qubits when the Python process terminates [projectq/cengines/_main_test.py:156-178]().

Sources: [projectq/cengines/_main.py:34-36](), [projectq/cengines/_basics.py:21-36](), [projectq/cengines/_main_test.py:102-178]()

---

## Dynamic Engine Insertion and Removal

ProjectQ supports modifying the compiler engine pipeline dynamically at runtime using utility functions defined in `projectq.meta._util` [projectq/meta/_util.py:15-55]().

### Key Functions
- **`insert_engine(prev_engine, engine_to_insert)`**: Inserts `engine_to_insert` immediately after `prev_engine` in the singly-linked list [projectq/meta/_util.py:18-37](). It updates `main_engine` and increments `n_engines`, enforcing the engine count limit `_N_ENGINES_THRESHOLD` (default: 100) [projectq/cengines/_main.py:50](), [projectq/meta/_util.py:28-36]().
- **`drop_engine_after(prev_engine)`**: Removes the engine immediately following `prev_engine`, decrementing `n_engines` and cleaning up references [projectq/meta/_util.py:39-55]().

```mermaid
title "Dynamic Engine Insertion Data Flow"
graph TD
    PrevEngine["BasicEngine / prev_engine"] -->|updates next_engine| InsertedEngine["BasicEngine / engine_to_insert"]
    InsertedEngine -->|points to old next| NextEngine["BasicEngine / old next_engine"]
    MainEngineRef["MainEngine"] -->|increments n_engines| CheckLimit{"n_engines > n_engines_max?"}
    CheckLimit -- "Yes" --> RaiseErr["RuntimeError"]
    CheckLimit -- "No" --> Success["Insertion Complete"]
```

Sources: [projectq/cengines/_main.py:50](), [projectq/meta/_util.py:15-55]()

---

# Page: Optimization and Command Rewriting Engines

# Optimization and Command Rewriting Engines

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [projectq/cengines/_cmdmodifier.py](projectq/cengines/_cmdmodifier.py)
- [projectq/cengines/_optimize.py](projectq/cengines/_optimize.py)
- [projectq/cengines/_swapandcnotflipper.py](projectq/cengines/_swapandcnotflipper.py)
- [projectq/cengines/_testengine.py](projectq/cengines/_testengine.py)
- [projectq/meta/_loop.py](projectq/meta/_loop.py)
- [projectq/meta/_loop_test.py](projectq/meta/_loop_test.py)

</details>



## Purpose and Scope

This page covers the technical implementation of optimization, rewriting, and utility compiler engines located within `projectq.cengines`. These engines intercept the command stream between the `MainEngine` and backend targets to perform local circuit optimizations, transform commands, adapt circuits to hardware connectivity constraints, or facilitate testing. 

The primary classes detailed here are `LocalOptimizer` (`projectq/cengines/_optimize.py:24`), `CommandModifier` (`projectq/cengines/_cmdmodifier.py:24`), `SwapAndCNOTFlipper` (`projectq/cengines/_swapandcnotflipper.py:28`), and testing engines (`CompareEngine`, `DummyEngine` in `projectq/cengines/_testengine.py:30-104`).

---

## 1. Local Circuit Optimization (`LocalOptimizer`)

The `LocalOptimizer` compiler engine optimizes quantum circuits locally by maintaining a sliding window of gates per qubit, merging adjacent rotation gates, and cancelling inverse gate pairs [projectq/cengines/_optimize.py:24-35].

### Implementation and Data Structures

`LocalOptimizer` stores incoming commands in an internal dictionary of lists (`self._l`), where each qubit ID maps to its active gate pipeline [projectq/cengines/_optimize.py:45]:

* **`__init__(cache_size=5, m=None)`**: Initializes the cache size threshold (`self._cache_size`) [projectq/cengines/_optimize.py:37-54]. If `m` is specified, it raises a deprecation warning [projectq/cengines/_optimize.py:47-53].
* **`_send_qubit_pipeline(idx, n_gates)`**: Flushes `n_gates` operations for qubit `idx` to the next engine, recursively resolving dependencies for multi-qubit gates involving other qubits [projectq/cengines/_optimize.py:57-87].
* **`_get_gate_indices(idx, i, qubit_ids)`**: Resolves the exact position indices of a multi-qubit command across all participating qubit lists [projectq/cengines/_optimize.py:88-114].
* **`_optimize(idx, lim=None)`**: Scans the gate list for qubit `idx` up to limit `lim`, searching for identity gates via `is_identity()`, self-inverse pairs, or mergeable rotations using gate-specific methods [projectq/cengines/_optimize.py:116-158].

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Incoming Command Stream"] --> B["Per-Qubit Gate Pipeline Cache"]
        B --> C["Identity and Inverse Cancellation"]
        C --> D["Rotation Gate Merging"]
        D --> E["Optimized Command Stream"]
    end

    subgraph "Code Entity Space"
        AA["MainEngine.send()"] --> BB["LocalOptimizer._l"]
        BB --> CC["LocalOptimizer._optimize()"]
        CC --> DD["BasicRotationGate.get_merged / get_inverse"]
        DD --> EE["LocalOptimizer._send_qubit_pipeline()"]
    end

    A -.-> AA
    B -.-> BB
    C -.-> CC
    D -.-> DD
    E -.-> EE

    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```
*Sources: projectq/cengines/_optimize.py:24-158*

---

## 2. Command Transformation (`CommandModifier`)

The `CommandModifier` engine applies a user-defined function to every incoming command, allowing custom transformations such as metadata injection or tag manipulation [projectq/cengines/_cmdmodifier.py:14-30].

### Key Classes and Methods

* **`CommandModifier(cmd_mod_fun)`**: Inherits from `BasicEngine` [projectq/cengines/_cmdmodifier.py:24]. Stores `self._cmd_mod_fun`, a callable taking a `Command` object and returning a modified `Command` [projectq/cengines/_cmdmodifier.py:32-50].
* **`receive(command_list)`**: Iterates over incoming commands, applies `self._cmd_mod_fun`, and forwards the resulting list using `self.send(new_command_list)` [projectq/cengines/_cmdmodifier.py:52-62].

```mermaid
graph TD
    subgraph "Natural Language Space"
        IN["Command List"] --> MOD["Command Modification Function"]
        MOD --> OUT["Modified Command List"]
    end

    subgraph "Code Entity Space"
        I2["CommandModifier.receive()"] --> M2["CommandModifier._cmd_mod_fun()"]
        M2 --> O2["BasicEngine.send()"]
    end

    IN -.-> I2
    MOD -.-> M2
    OUT -.-> O2

    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```
*Sources: projectq/cengines/_cmdmodifier.py:24-62*

---

## 3. Hardware Connectivity Adaptation (`SwapAndCNOTFlipper`)

The `SwapAndCNOTFlipper` compiler engine adapts quantum circuits to hardware architectures with restricted CNOT directionality and translates `Swap` gates into primitive CNOT operations [projectq/cengines/_swapandcnotflipper.py:14-37].

### Mechanics

* **`__init__(connectivity)`**: Accepts a set of tuples `(control, target)` representing valid physical CNOT directed edges [projectq/cengines/_swapandcnotflipper.py:39-48].
* **`_needs_flipping(cmd)`**: Verifies whether a `CNOT` command violates the connectivity graph, raising a `RuntimeError` if neither direction is supported [projectq/cengines/_swapandcnotflipper.py:77-92].
* **`_send_cnot(cmd, control, target, flip=False)`**: If `flip=True`, decomposes a reversed CNOT into a sequence of Hadamard gates and a reversed CNOT: $\text{CNOT}_{t,c} = (H \otimes H) \text{CNOT}_{c,t} (H \otimes H)$ [projectq/cengines/_swapandcnotflipper.py:94-115].
* **`receive(command_list)`**: Intercepts `Swap` gates (decomposing them into three alternating CNOTs) and misdirected `CNOT` gates, routing all other commands to `self.next_engine` [projectq/cengines/_swapandcnotflipper.py:116-147].

```mermaid
graph TD
    subgraph "Natural Language Space"
        S1["Incoming Command"] --> S2{"Is Swap Gate?"}
        S2 -- Yes --> S3["Decompose into Three CNOTs"]
        S2 -- No --> S4{"Is CNOT Gate?"}
        S4 -- Yes --> S5{"Violates Connectivity?"}
        S5 -- Yes --> S6["Flip using Hadamard gates"]
        S5 -- No --> S7["Forward as-is"]
        S4 -- No --> S7
        S3 --> S8["Check CNOT Connectivity"]
        S6 --> S9["Forward Modified CNOT"]
    end

    subgraph "Code Entity Space"
        CE1["SwapAndCNOTFlipper.receive()"] --> CS2["SwapAndCNOTFlipper._is_swap()"]
        CS2 --> CS3["SwapAndCNOTFlipper._send_cnot()"]
        CS2 --> CS4["SwapAndCNOTFlipper._is_cnot()"]
        CS4 --> CS5["SwapAndCNOTFlipper._needs_flipping()"]
        CS5 --> CS6["SwapAndCNOTFlipper._send_cnot(..., flip=True)"]
        CS5 --> CS7["BasicEngine.next_engine.receive()"]
    end

    S1 -.-> CE1
    S2 -.-> CS2
    S3 -.-> CS3
    S4 -.-> CS4
    S5 -.-> CS5
    S6 -.-> CS6
    S7 -.-> CS7

    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```
*Sources: projectq/cengines/_swapandcnotflipper.py:28-147*

---

## 4. Test and Inspection Engines (`CompareEngine`, `DummyEngine`)

ProjectQ provides lightweight engines dedicated to unit testing compiler pipelines and verifying output command sequences [projectq/cengines/_testengine.py:14].

### Classes

* **`CompareEngine`**: Caches all received commands (excluding `FlushGate`) sorted by qubit ID [projectq/cengines/_testengine.py:30-101]. Implements `__eq__` to compare two compiler execution traces for structural equality [projectq/cengines/_testengine.py:81-91].
* **`DummyEngine`**: Forwards all commands to the next engine [projectq/cengines/_testengine.py:104-144]. If initialized with `save_commands=True`, it appends every received command to an internal `self.received_commands` list for assertion checks in tests [projectq/cengines/_testengine.py:114-141].

```mermaid
graph TD
    subgraph "Testing Pipeline Space"
        TE1["MainEngine"] --> TE2["DummyEngine (save_commands=True)"]
        TE1 --> TE3["CompareEngine"]
        TE2 --> TE4["Assert received_commands match"]
        TE3 --> TE5["Compare __eq__ against reference"]
    end

    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```
*Sources: projectq/cengines/_testengine.py:30-144*

---

# Page: Decomposition Replacer Engine

# Decomposition Replacer Engine

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [projectq/cengines/_replacer/__init__.py](projectq/cengines/_replacer/__init__.py)
- [projectq/cengines/_replacer/_decomposition_rule.py](projectq/cengines/_replacer/_decomposition_rule.py)
- [projectq/cengines/_replacer/_decomposition_rule_set.py](projectq/cengines/_replacer/_decomposition_rule_set.py)
- [projectq/cengines/_replacer/_decomposition_rule_test.py](projectq/cengines/_replacer/_decomposition_rule_test.py)
- [projectq/cengines/_replacer/_replacer.py](projectq/cengines/_replacer/_replacer.py)
- [projectq/cengines/_replacer/_replacer_test.py](projectq/cengines/_replacer/_replacer_test.py)
- [projectq/ops/_qftgate.py](projectq/ops/_qftgate.py)
- [projectq/ops/_qftgate_test.py](projectq/ops/_qftgate_test.py)

</details>



## Purpose and Scope

The Decomposition Replacer Engine subsystem provides mechanisms within the ProjectQ compiler pipeline to inspect quantum instructions, determine their availability on downstream engines or backends, and automatically decompose unsupported high-level gates into equivalent sequences of primitive operations using predefined rule sets. 

The primary components covered in this document are `AutoReplacer`, `InstructionFilter`, `DecompositionRule`, and `DecompositionRuleSet`.

Sources: `projectq/cengines/_replacer/_replacer.py:15-22`, `projectq/cengines/_replacer/_decomposition_rule.py:15-25`, `projectq/cengines/_replacer/_decomposition_rule_set.py:15-21`

---

## 1. Core Classes and Interfaces

The replacer subsystem relies on four foundational Python classes that handle rule definition, rule collection storage, command filtering, and automatic replacement execution.

### `InstructionFilter`
`InstructionFilter` is a subclass of `BasicEngine` [projectq/cengines/_replacer/_replacer.py:32-39]() that modifies the behavior of `is_available()` according to a user-provided predicate function, `filterfun` [projectq/cengines/_replacer/_replacer.py:41-65](). Commands that evaluate to `False` are flagged for decomposition by upstream engines, while `True` values allow the command to pass through.

### `AutoReplacer`
`AutoReplacer` inherits from `BasicEngine` [projectq/cengines/_replacer/_replacer.py:79-86]() and intercepts incoming commands. If a command is not available (`self.is_available(cmd)` returns `False`) [projectq/cengines/_replacer/_replacer.py:136](), `AutoReplacer` queries its associated `DecompositionRuleSet` to locate a valid decomposition path [projectq/cengines/_replacer/_replacer.py:139-146](). It supports a customizable `decomposition_chooser` callable to select among multiple candidate rules [projectq/cengines/_replacer/_replacer.py:88-121]().

### `DecompositionRule` and `DecompositionRuleSet`
- `DecompositionRule` defines a mapping for a specific `gate_class` [projectq/cengines/_replacer/_decomposition_rule.py:24-32]() to a `gate_decomposer` function and an optional `gate_recognizer` predicate [projectq/cengines/_replacer/_decomposition_rule.py:40-48](). It guards against incorrect type usage via `ThisIsNotAGateClassError` [projectq/cengines/_replacer/_decomposition_rule.py:20-21]().
- `DecompositionRuleSet` collects and indexes decomposition rules by gate class name (`cls = rule.gate_class.__name__`) [projectq/cengines/_replacer/_decomposition_rule_set.py:20-59](). It also provides inverse decomposition wrapping via `_Decomposition.get_inverse_decomposition()` [projectq/cengines/_replacer/_decomposition_rule_set.py:114-133]().

Sources: `projectq/cengines/_replacer/_replacer.py:32-122`, `projectq/cengines/_replacer/_decomposition_rule.py:24-65`, `projectq/cengines/_replacer/_decomposition_rule_set.py:20-59`, `projectq/cengines/_replacer/_decomposition_rule_set.py:114-133`

---

## Architecture and Natural Language Space Mapping

To bridge the high-level conceptual compiler actions to the exact codebase entities, the following diagram maps natural language descriptions of instruction filtering and replacement to the underlying class structures.

Title: Architecture Mapping of Replacer Engine Components

```mermaid
graph TD
    A["MainEngine"] -->|SendsCommand| B["InstructionFilter"]
    B -->|CallsIsAvailable| C["AutoReplacer"]
    C -->|QueriesRules| D["DecompositionRuleSet"]
    D -->|StoresDecompositions| E["_Decomposition"]
    E -->|AppliesRule| F["DecomposerFunction"]
    
    subclass1["Instruction Filtering Logic"] --> B
    subclass2["Automatic Replacement Logic"] --> C
    subclass3["Rule Indexing & Storage"] --> D
    
    click B "https://github.com/ProjectQ-Framework/ProjectQ/blob/master/projectq/cengines/_replacer/_replacer.py" "InstructionFilter definition"
    click C "https://github.com/ProjectQ-Framework/ProjectQ/blob/master/projectq/cengines/_replacer/_replacer.py" "AutoReplacer definition"
    click D "https://github.com/ProjectQ-Framework/ProjectQ/blob/master/projectq/cengines/_replacer/_decomposition_rule_set.py" "DecompositionRuleSet definition"
```

Sources: `projectq/cengines/_replacer/_replacer.py:32-122`, `projectq/cengines/_replacer/_decomposition_rule_set.py:20-59`

---

## 2. Command Processing and MRO Lookup Mechanics

When `AutoReplacer._process_command(cmd)` encounters an unsupported command, it performs a systematic search across the Method Resolution Order (MRO) of both the gate class and its inverse [projectq/cengines/_replacer/_replacer.py:123-146]().

### Search Strategy and Execution Flow
1. **Availability Check**: Evaluates `self.is_available(cmd)` [projectq/cengines/_replacer/_replacer.py:136](). If `True`, the command is sent directly to the next engine via `self.send([cmd])` [projectq/cengines/_replacer/_replacer.py:137]().
2. **Control State Rule Priority**: Immediately prioritizes control state removal rules (e.g., `_decompose_controlstate`) if present in the rule set for `BasicGate` [projectq/cengines/_replacer/_replacer.py:150-155]().
3. **MRO Traversal**: Inspects `gate_mro` (`type(cmd.gate).mro()[:-1]`) and `inverse_mro` (`type(get_inverse(cmd.gate)).mro()[:-2]`) level by level [projectq/cengines/_replacer/_replacer.py:142-160]().
4. **Recognizer Evaluation**: Filters potential decomposition rules using `decomp.check(cmd)` [projectq/cengines/_replacer/_replacer.py:169-171]().
5. **Chooser Selection & Execution**: Passes the matching list to `self._decomposition_chooser(cmd, decomp_list)` [projectq/cengines/_replacer/_replacer.py:91](), then executes the chosen decomposition function. If no rule is found for the gate or its inverse, `NoGateDecompositionError` is raised [projectq/cengines/_replacer/_replacer.py:149-151]().

Sources: `projectq/cengines/_replacer/_replacer.py:123-173`, `projectq/cengines/_replacer/_decomposition_rule_set.py:114-133`

---

## Data Flow and MRO Lookup Mechanics

Title: Data Flow for AutoReplacer Command Resolution

```mermaid
graph TD
    Start["AutoReplacer._process_command(cmd)"] --> CheckAvail{"self.is_available(cmd)"}
    CheckAvail -->|True| SendCmd["self.send([cmd])"]
    CheckAvail -->|False| CheckControlState["Check for _decompose_controlstate"]
    
    CheckControlState --> FoundControlState{"Match found?"}
    FoundControlState -->|Yes| ApplyControlState["Execute controlstate rule"]
    FoundControlState -->|No| BuildMRO["Inspect gate_mro and inverse_mro"]
    
    BuildMRO --> LoopLevels["Iterate through MRO levels"]
    LoopLevels --> QueryRules["Fetch rules from DecompositionRuleSet.decompositions"]
    QueryRules --> CheckRecognizers["Evaluate decomp.check(cmd)"]
    
    CheckRecognizers --> AnyMatches{"Decompositions found?"}
    AnyMatches -->|No Match| RaiseError["Raise NoGateDecompositionError"]
    AnyMatches -->|Matches Found| RunChooser["Call decomposition_chooser(cmd, decomp_list)"]
    
    RunChooser --> ExecuteDecomp["Execute chosen decomposition function"]
    
    click Start "https://github.com/ProjectQ-Framework/ProjectQ/blob/master/projectq/cengines/_replacer/_replacer.py" "AutoReplacer._process_command"
    click RaiseError "https://github.com/ProjectQ-Framework/ProjectQ/blob/master/projectq/cengines/_replacer/_replacer.py" "NoGateDecompositionError"
    click QueryRules "https://github.com/ProjectQ-Framework/ProjectQ/blob/master/projectq/cengines/_replacer/_decomposition_rule_set.py" "DecompositionRuleSet"
```

Sources: `projectq/cengines/_replacer/_replacer.py:123-173`, `projectq/cengines/_replacer/_decomposition_rule_set.py:20-59`

---

# Page: Qubit Mappers

# Qubit Mappers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [projectq/backends/_azure/_azure_quantum_test.py](projectq/backends/_azure/_azure_quantum_test.py)
- [projectq/backends/_ionq/_ionq_mapper.py](projectq/backends/_ionq/_ionq_mapper.py)
- [projectq/cengines/_basicmapper.py](projectq/cengines/_basicmapper.py)
- [projectq/cengines/_basicmapper_test.py](projectq/cengines/_basicmapper_test.py)
- [projectq/cengines/_ibm5qubitmapper.py](projectq/cengines/_ibm5qubitmapper.py)
- [projectq/cengines/_linearmapper.py](projectq/cengines/_linearmapper.py)
- [projectq/cengines/_linearmapper_test.py](projectq/cengines/_linearmapper_test.py)
- [projectq/cengines/_manualmapper.py](projectq/cengines/_manualmapper.py)
- [projectq/cengines/_twodmapper.py](projectq/cengines/_twodmapper.py)
- [projectq/cengines/_twodmapper_test.py](projectq/cengines/_twodmapper_test.py)
- [projectq/meta/_control.py](projectq/meta/_control.py)
- [projectq/ops/_command_test.py](projectq/ops/_command_test.py)

</details>



## Purpose and Scope
Qubit mappers are compiler engine components in ProjectQ that bridge the gap between logical qubit spaces (used when writing quantum algorithms) and physical hardware topologies (which feature restricted connectivity, such as linear chains, 2D square grids, or fixed hardware qubit limits). Mappers intercept commands, analyze gate dependencies, compute mappings, and insert routing operations (such as `Swap` gates) or translate qubit identifiers before passing commands down the compiler pipeline.

---

## 1. BasicMapperEngine: The Foundation

`BasicMapperEngine` serves as the abstract base class for all mapping engines in ProjectQ [projectq/cengines/_basicmapper.py:29-37]. It manages the core mapping dictionary (`current_mapping`), which maps logical qubit IDs to physical or mapped qubit IDs, and handles downstream command translation.

### Key Class & Methods
*   `BasicEngine`: Inherits from ProjectQ's base compiler engine [projectq/cengines/_basicmapper.py:29].
*   `current_mapping`: Property providing access to a deep copy of the mapping dictionary (`dict` where keys are logical IDs and values are mapped IDs) [projectq/cengines/_basicmapper.py:44-51].
*   `_send_cmd_with_mapped_ids(cmd)`: Translates qubit and control qubit IDs in a command object using `current_mapping` [projectq/cengines/_basicmapper.py:53-83]. For `MeasureGate` instances, it dynamically injects a `CommandModifier` engine to append a `LogicalQubitIDTag` for downstream reconstruction [projectq/cengines/_basicmapper.py:71-80].
*   `receive(command_list)`: Default hook that iterates through incoming commands and forwards them with mapped identifiers [projectq/cengines/_basicmapper.py:84-92].

```mermaid
graph TD
    A["MainEngine"] -->|"receive(command_list)"| B["BasicMapperEngine"]
    B -->|"_send_cmd_with_mapped_ids(cmd)"| C{"Is MeasureGate?"}
    C -->|"Yes"| D["CommandModifier + LogicalQubitIDTag"]
    C -->|"No"| E["Next Compiler Engine"]
    D --> E

    classDef default fill:#fff,stroke:#333,stroke-width:2px;
```
*Sources: `projectq/cengines/_basicmapper.py:29-92`*

---

## 2. LinearMapper (1D Chain Mapping)

`LinearMapper` maps a quantum circuit onto a 1-D linear chain of physical qubits where 2-qubit interactions are strictly restricted to nearest neighbors [projectq/cengines/_linearmapper.py:62-85]. It supports open or cyclic boundary conditions and caches commands before computing routing strategies [projectq/cengines/_linearmapper.py:66-73].

### Implementation Details
*   **Caching**: Gates are accumulated in `self._stored_commands` up to a configurable `storage` limit (default 1000) [projectq/cengines/_linearmapper.py:87-101]. Fast-forwarding gates do not flush the cache, but `FlushGate` triggers mapping and execution [projectq/cengines/_linearmapper.py:80-85].
*   **Constraint Checking**: `is_available(cmd)` checks that incoming operations act on at most two qubits [projectq/cengines/_linearmapper.py:111-116].
*   **Mapping Heuristics**: `return_new_mapping(...)` analyzes stored commands and currently allocated IDs to build a feasible linear layout, minimizing swap distances using heuristics [projectq/cengines/_linearmapper.py:119-145].
*   **Statistics**: Tracks `num_mappings`, `depth_of_swaps`, and `num_of_swaps_per_mapping` [projectq/cengines/_linearmapper.py:106-110]. The helper function `return_swap_depth(swaps)` calculates the parallel circuit depth required to execute a set of swaps [projectq/cengines/_linearmapper.py:40-60].

```mermaid
graph TD
    A["LinearMapper"] -->|"Receive Commands"| B["_stored_commands cache"]
    B -->|"Cache reaches storage limit or FlushGate"| C["return_new_mapping(...)"]
    C -->|"Compute Swap Path"| D["Insert Swap Gates"]
    D -->|"_send_cmd_with_mapped_ids"| E["Next Engine"]

    classDef default fill:#fff,stroke:#333,stroke-width:2px;
```
*Sources: `projectq/cengines/_linearmapper.py:40-145`*

---

## 3. GridMapper (`TwoDMapper`)

`GridMapper` maps arbitrary quantum circuits onto a 2-D square grid topology where 2-qubit gates can only be executed between adjacent grid nodes [projectq/cengines/_twodmapper.py:43-73].

### Key Mechanics
*   **Grid Layout**: Qubits are indexed in row-major order across `num_rows` and `num_columns` [projectq/cengines/_twodmapper.py:47-58].
*   **Backend ID Translation**: Supports mapping internal row-major mapped IDs to arbitrary hardware backend identifiers via `mapped_ids_to_backend_ids` [projectq/cengines/_twodmapper.py:75-120].
*   **Optimization**: Utilizes an optimization function (default `return_swap_depth`) over a configurable number of optimization steps (`num_optimization_steps=50`) with an isolated random number generator (`self._rng`) [projectq/cengines/_twodmapper.py:81-131].

```mermaid
graph TD
    A["GridMapper.__init__"] -->|"Define num_rows & num_columns"| B["Generate Row-Major Map"]
    B -->|"mapped_ids_to_backend_ids"| C["Translate to Hardware IDs"]
    C -->|"Optimization Steps"| D["Minimizing return_swap_depth"]
    D --> E["Route via Swap Insertions"]

    classDef default fill:#fff,stroke:#333,stroke-width:2px;
```
*Sources: `projectq/cengines/_twodmapper.py:43-131`*

---

## 4. ManualMapper

`ManualMapper` allows users to assign static, pre-defined physical placements to logical qubits via a user-supplied mapping function [projectq/cengines/_manualmapper.py:20-27].

### Implementation
*   Initialized with a `map_fun` callable (defaulting to identity `lambda x: x`) [projectq/cengines/_manualmapper.py:29-41].
*   When receiving commands, it inspects qubit IDs in both standard and control registers. If an ID has not been mapped, it evaluates `self.map(qubit_id)` and stores it in `self.current_mapping` before forwarding the command [projectq/cengines/_manualmapper.py:43-56].

```mermaid
graph TD
    A["ManualMapper.receive"] -->|"Extract qubit IDs"| B{"ID in current_mapping?"}
    B -->|"No"| C["Compute self.map(qubit_id)"]
    C --> D["Store in current_mapping"]
    B -->|"Yes"| E["_send_cmd_with_mapped_ids(cmd)"]
    D --> E

    classDef default fill:#fff,stroke:#333,stroke-width:2px;
```
*Sources: `projectq/cengines/_manualmapper.py:20-56`*

---

## 5. IBM5QubitMapper

`IBM5QubitMapper` targets the 5-qubit IBM Quantum Experience architecture, accounting for directed CNOT connectivity constraints [projectq/cengines/_ibm5qubitmapper.py:26-38].

### Behavior & Restrictions
*   **All-or-Nothing Mapping**: The entire circuit must be processed. Commands are stored in `self._cmds` and interactions are accumulated in `self._interactions` until a `FlushGate` is received [projectq/cengines/_ibm5qubitmapper.py:48-51, 145-188].
*   **Permutation Search**: Upon flushing, it evaluates all permutations of physical qubit assignments across the 5-qubit graph to find a valid mapping that satisfies CNOT directionality without inserting `Swap` gates [projectq/cengines/_ibm5qubitmapper.py:108-139].
*   **Error Handling**: If no valid mapping exists without swaps, or if more than 5 qubits are allocated, a `RuntimeError` is raised [projectq/cengines/_ibm5qubitmapper.py:117-136].

```mermaid
graph TD
    A["IBM5QubitMapper.receive"] -->|"Store commands & CNOT interactions"| B{"FlushGate received?"}
    B -->|"No"| A
    B -->|"Yes"| C["itertools.permutations(range(5))"]
    C --> D["_determine_cost(mapping)"]
    D --> E{"Valid mapping found?"}
    E -->|"No"| F["Raise RuntimeError (Swaps required)"]
    E -->|"Yes"| G["Apply best_mapping & send commands"]

    classDef default fill:#fff,stroke:#333,stroke-width:2px;
```
*Sources: `projectq/cengines/_ibm5qubitmapper.py:26-188`*

---

## 6. IonQ / BoundedQubitMapper

`BoundedQubitMapper` (found in the IonQ backend integration) restricts circuit execution to a fixed maximum number of hardware qubits (`max_qubits`) [projectq/backends/_ionq/_ionq_mapper.py:23-31].

### Key Functions
*   `_process_cmd(cmd)`: Intercepts `AllocateQubitGate` and `DeallocateQubitGate` commands [projectq/backends/_ionq/_ionq_mapper.py:36-76].
*   Enforces hardware bounds, raising a `RuntimeError` if allocation exceeds `max_qubits` or if duplicate IDs are allocated [projectq/backends/_ionq/_ionq_mapper.py:41-48].
*   Maintains sequential re-indexing of physical qubits starting from `0` up to `max_qubits - 1`, attaching `LogicalQubitIDTag` annotations to allocation and deallocation commands [projectq/backends/_ionq/_ionq_mapper.py:49-74].

```mermaid
graph TD
    A["BoundedQubitMapper"] -->|"Receive AllocateQubitGate"| B{"_qubit_idx >= max_qubits?"}
    B -->|"Yes"| C["Raise RuntimeError"]
    B -->|"No"| D["Assign new sequential ID"]
    D --> E["Attach LogicalQubitIDTag"]
    E --> F["Send to Backend"]

    classDef default fill:#fff,stroke:#333,stroke-width:2px;
```
*Sources: `projectq/backends/_ionq/_ionq_mapper.py:23-77`*

---

# Page: Decomposition Rules and Compiler Setups

# Decomposition Rules and Compiler Setups

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [projectq/ops/_shortcuts.py](projectq/ops/_shortcuts.py)
- [projectq/setups/__init__.py](projectq/setups/__init__.py)
- [projectq/setups/decompositions/cnot2cz.py](projectq/setups/decompositions/cnot2cz.py)
- [projectq/setups/decompositions/cnot2cz_test.py](projectq/setups/decompositions/cnot2cz_test.py)
- [projectq/setups/grid.py](projectq/setups/grid.py)
- [projectq/setups/grid_test.py](projectq/setups/grid_test.py)
- [projectq/setups/linear.py](projectq/setups/linear.py)
- [projectq/setups/linear_test.py](projectq/setups/linear_test.py)
- [projectq/setups/restrictedgateset.py](projectq/setups/restrictedgateset.py)
- [projectq/setups/restrictedgateset_test.py](projectq/setups/restrictedgateset_test.py)

</details>



The `projectq.setups` package provides a collection of pre-configured compiler setups, hardware architecture configurations, and a comprehensive library of gate decomposition rules [projectq/setups/__init__.py:15](). These modules enable the `MainEngine` and `AutoReplacer` compiler engines to translate high-level quantum algorithms and arbitrary gate operations into physically realizable gate sets and connectivity constraints.

This is a parent page providing a high-level overview of the setup and decomposition framework. For detailed technical implementations and specific rule mechanics, refer to the child pages:
- [Setup Modules (default, linear, grid, restrictedgateset, hardware setups)](#4.1)
- [Single-Qubit and Rotation Decompositions](#4.2)
- [Multi-Qubit and Algorithmic Decompositions](#4.3)

---

## 4.1. Setup Modules and Architecture Constraints

Setup modules define standard compiler pipelines (`engine_list`) tailored for specific simulation targets or physical quantum hardware topologies. They configure components such as `AutoReplacer`, `InstructionFilter`, and hardware-specific mappers like `LinearMapper` and `GridMapper`.

For example, `projectq.setups.restrictedgateset` constructs an engine list restricting allowed one-qubit and two-qubit gates, utilizing decomposition rules to rewrite unsupported instructions [projectq/setups/restrictedgateset.py:14-20](). Similarly, `projectq.setups.linear` and `projectq.setups.grid` append topology-aware mapping engines to route qubits via `Swap` operations [projectq/setups/linear.py:14-21](), [projectq/setups/grid.py:14-21]().

Diagram: Setup Engine Pipeline Architecture
```mermaid
graph TD
    MainEngine["MainEngine"] --> AutoReplacer["AutoReplacer"]
    AutoReplacer --> InstructionFilter["InstructionFilter"]
    InstructionFilter --> Mapper["LinearMapper / GridMapper"]
    Mapper --> Backend["Hardware / Simulator Backend"]
    
    sub-topic-4.1["For details, see Setup Modules (4.1)"]
```
Sources: [projectq/setups/restrictedgateset.py:17-33](), [projectq/setups/grid.py:17-25](), [projectq/setups/linear.py:17-24]()

For details, see [Setup Modules (default, linear, grid, restrictedgateset, hardware setups)](#4.1).

---

## 4.2. Single-Qubit and Rotation Decompositions

Single-qubit operations and arbitrary rotations often need to be broken down into native hardware gate sets, such as $R_z$ and $R_y$ or $R_x$ rotations. ProjectQ provides specialized decomposition rules that convert arbitrary single-qubit unitaries and parameterised gates into sequences of elementary rotations.

These rules interact with the `DecompositionRuleSet` to match commands based on gate type and parameter thresholds, replacing them with hardware-supported equivalents during compilation passes.

Diagram: Single-Qubit Decomposition Workflow
```mermaid
graph LR
    InputOp["Arb1QubitGate"] --> RuleMatch["DecompositionRuleSet"]
    RuleMatch --> RzRy["Rz / Ry Decompositions"]
    RzRy --> NativeOps["Native Hardware Gates"]

    sub-topic-4.2["For details, see Single-Qubit and Rotation Decompositions (4.2)"]
```
Sources: [projectq/setups/restrictedgateset.py:100-100]()

For details, see [Single-Qubit and Rotation Decompositions](#4.2).

---

## 4.3. Multi-Qubit and Algorithmic Decompositions

Complex multi-qubit gates, quantum arithmetic blocks, and algorithmic primitives (such as the Quantum Fourier Transform or time evolution operators) require extensive decomposition into two-qubit entangling gates like `CNOT` or `CZ`, combined with single-qubit rotations.

The decomposition library supplies rules for translating higher-level constructs—including `Toffoli`, `Swap`, `QFT`, and time evolution—into primitive instruction sets compatible with restricted backends.

Diagram: Multi-Qubit and Algorithmic Expansion
```mermaid
graph TD
    ComplexGate["QFT / TimeEvolution / Toffoli"] --> RuleLookup["AutoReplacer & RuleSet"]
    RuleLookup --> ElementaryGates["CNOT / CZ / Rz / H"]
    ElementaryGates --> BackendExecution["Target Backend"]

    sub-topic-4.3["For details, see Multi-Qubit and Algorithmic Decompositions (4.3)"]
```
Sources: [projectq/setups/restrictedgateset.py:100-100](), [projectq/setups/decompositions/cnot2cz.py:15-37]()

For details, see [Multi-Qubit and Algorithmic Decompositions](#4.3).

---

# Page: Setup Modules (default, linear, grid, restrictedgateset, hardware setups)

# Setup Modules (default, linear, grid, restrictedgateset, hardware setups)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [projectq/cengines/_ibm5qubitmapper_test.py](projectq/cengines/_ibm5qubitmapper_test.py)
- [projectq/ops/_shortcuts.py](projectq/ops/_shortcuts.py)
- [projectq/setups/_utils.py](projectq/setups/_utils.py)
- [projectq/setups/awsbraket.py](projectq/setups/awsbraket.py)
- [projectq/setups/decompositions/cnot2cz.py](projectq/setups/decompositions/cnot2cz.py)
- [projectq/setups/decompositions/cnot2cz_test.py](projectq/setups/decompositions/cnot2cz_test.py)
- [projectq/setups/default.py](projectq/setups/default.py)
- [projectq/setups/grid.py](projectq/setups/grid.py)
- [projectq/setups/grid_test.py](projectq/setups/grid_test.py)
- [projectq/setups/ibm.py](projectq/setups/ibm.py)
- [projectq/setups/ibm_test.py](projectq/setups/ibm_test.py)
- [projectq/setups/linear.py](projectq/setups/linear.py)
- [projectq/setups/linear_test.py](projectq/setups/linear_test.py)
- [projectq/setups/restrictedgateset.py](projectq/setups/restrictedgateset.py)
- [projectq/setups/restrictedgateset_test.py](projectq/setups/restrictedgateset_test.py)
- [projectq/setups/trapped_ion_decomposer.py](projectq/setups/trapped_ion_decomposer.py)

</details>



Setup modules in ProjectQ provide pre-configured compiler engine lists for the `MainEngine` [projectq/setups/default.py:15-20](). These modules abstract the boilerplate required to assemble optimization passes, qubit routing mappers, and gate decomposition engines [projectq/setups/linear.py:15-21] [projectq/setups/grid.py:14-21] [projectq/setups/restrictedgateset.py:14-20] [projectq/setups/ibm.py:15-26] [projectq/setups/awsbraket.py:15-26]. By importing a setup module and passing its `get_engine_list()` output to a `MainEngine`, users can compile high-level quantum algorithms directly down to target topologies or restricted hardware instruction sets.

---

## 1. Default Setup (`projectq.setups.default`)

The default setup provides a general-purpose compiler pipeline designed for state-vector simulation without architectural constraints [projectq/setups/default.py:15-20](). 

### Pipeline Construction
The function `get_engine_list()` constructs an engine chain consisting of tag management, peephole optimization, and automated gate replacement [projectq/setups/default.py:32-35]():
1. `TagRemover`: Cleans up incoming instruction tags.
2. `LocalOptimizer(10)`: Performs local peephole optimization with a window size of 10 commands.
3. `AutoReplacer(rule_set)`: Automatically decomposes high-level gates (e.g., QFT, arithmetic gates, multi-qubit controls) using standard rules from `projectq.setups.decompositions`.
4. `TagRemover`: Strips intermediate tags generated during decomposition.
5. `LocalOptimizer(10)`: Final optimization pass to cancel out adjacent inverse gates.

```mermaid
graph TD
    MainEngine["MainEngine"] --> TagRemover1["TagRemover\nprojectq.cengines.TagRemover"]
    TagRemover1 --> LocalOptimizer1["LocalOptimizer(10)\nprojectq.cengines.LocalOptimizer"]
    LocalOptimizer1 --> AutoReplacer["AutoReplacer\nprojectq.cengines.AutoReplacer"]
    AutoReplacer --> RuleSet["DecompositionRuleSet\nprojectq.setups.decompositions"]
    AutoReplacer --> TagRemover2["TagRemover\nprojectq.cengines.TagRemover"]
    TagRemover2 --> LocalOptimizer2["LocalOptimizer(10)\nprojectq.cengines.LocalOptimizer"]
    LocalOptimizer2 --> Backend["Backend / Simulator"]
    
    subgraph "projectq.setups.default"
        TagRemover1
        LocalOptimizer1
        AutoReplacer
        RuleSet
        TagRemover2
        LocalOptimizer2
    end
```

Sources: `projectq/setups/default.py:1-35`

---

## 2. Linear and Grid Topologies (`projectq.setups.linear` & `projectq.setups.grid`)

Architectures with limited physical connectivity require qubit routing. The linear and grid setup modules inject specific mapper engines [projectq/setups/linear.py:15-21] [projectq/setups/grid.py:14-21] via `get_engine_list_linear_grid_base` [projectq/setups/_utils.py]().

### Linear Chains and Circles
`projectq.setups.linear.get_engine_list()` takes parameters `num_qubits`, `cyclic`, `one_qubit_gates`, and `two_qubit_gates` [projectq/setups/linear.py:29-65](). It instantiates `LinearMapper` [projectq/setups/linear.py:23]() to map virtual qubits onto a 1D chain or ring topology, inserting `Swap` gates when non-adjacent qubits interact.

### 2D Grids
`projectq.setups.grid.get_engine_list()` accepts `num_rows`, `num_columns`, `one_qubit_gates`, and `two_qubit_gates` [projectq/setups/grid.py:30-66](). It uses `GridMapper` [projectq/setups/grid.py:24]() to handle 2D grid connectivity.

```mermaid
graph TD
    UserCode["User Quantum Program"] --> MainEngine["MainEngine"]
    MainEngine --> Mapper{"Mapper Selection"}
    Mapper -->|Linear Topology| LinearMapper["LinearMapper\nprojectq.cengines.LinearMapper"]
    Mapper -->|Grid Topology| GridMapper["GridMapper\nprojectq.cengines.GridMapper"]
    LinearMapper --> AutoReplacer["AutoReplacer"]
    GridMapper --> AutoReplacer
    AutoReplacer --> Backend["Hardware / Simulator Backend"]

    subgraph "Setup Modules"
        LinearMapper
        GridMapper
    end
```

Sources: `projectq/setups/linear.py:1-65`, `projectq/setups/grid.py:1-66`, `projectq/setups/_utils.py`

---

## 3. Restricted Gate Set Compilation (`projectq.setups.restrictedgateset`)

When targeting a backend supporting only a subset of quantum gates, `projectq.setups.restrictedgateset` decomposes arbitrary circuits into the permitted instruction set [projectq/setups/restrictedgateset.py:14-20]().

### Configuration Parameters
`get_engine_list()` accepts filters for allowed instructions [projectq/setups/restrictedgateset.py:44-87]():
- `one_qubit_gates`: Can be `"any"` or a tuple of allowed 1-qubit gate classes/instances (requires `Rz` and at least one of `{Ry, Rx, H}`) [projectq/setups/restrictedgateset.py:45] [projectq/setups/restrictedgateset.py:57-58].
- `two_qubit_gates`: Allowed 2-qubit gates (defaults to `(CNOT,)`) [projectq/setups/restrictedgateset.py:46] [projectq/setups/restrictedgateset.py:58].
- `other_gates`: Additional allowed operations (e.g., `TimeEvolution`, `Barrier`) [projectq/setups/restrictedgateset.py:47].
- `compiler_chooser`: A callable to select specific decomposition paths [projectq/setups/restrictedgateset.py:39-41] [projectq/setups/restrictedgateset.py:48].

### Implementation Details
The function builds a `DecompositionRuleSet` loaded with standard mathematical and circuit decompositions [projectq/setups/restrictedgateset.py:100](). It validates that input gate specifications are either `"any"` or valid `BasicGate` classes/instances, raising `TypeError` or `RuntimeError` if invalid configurations or unsupported controlled gates are encountered [projectq/setups/restrictedgateset.py:88-144].

```mermaid
graph TD
    GetEngineList["restrictedgateset.get_engine_list()"] --> Validate["Validate Gate Tuples"]
    Validate --> RuleSet["DecompositionRuleSet(modules=[math, decompositions])"]
    RuleSet --> ClassFilter["Classify Allowed 1Q, 2Q, and Other Gates"]
    ClassFilter --> AutoReplacer["AutoReplacer Engine"]
    AutoReplacer --> TargetBackend["Restricted Backend"]

    subgraph "projectq.setups.restrictedgateset"
        GetEngineList
        Validate
        RuleSet
        ClassFilter
    end
```

Sources: `projectq/setups/restrictedgateset.py:1-189`, `projectq/setups/restrictedgateset_test.py:1-113`

---

## 4. Hardware-Specific Setup Modules (`ibm.py`, `awsbraket.py`)

Hardware setups query remote platform APIs to inspect device availability and physical topology, dynamically constructing tailored compiler pipelines [projectq/setups/ibm.py:15-26] [projectq/setups/awsbraket.py:15-26].

### IBM Quantum Setup (`projectq.setups.ibm`)
The `get_engine_list(token, device)` function queries available devices via `show_devices(token)` [projectq/setups/ibm.py:41-46]():
- **5-Qubit Devices**: Instantiates `IBM5QubitMapper`, `SwapAndCNOTFlipper`, and `LocalOptimizer` [projectq/setups/ibm.py:50-56].
- **32-Qubit QASM Simulator**: Uses a `BasicMapperEngine` with a trivial identity mapping [projectq/setups/ibm.py:57-69].
- **16-Qubit Melbourne**: Instantiates `GridMapper` with a custom physical-to-logical translation dictionary, combined with `SwapAndCNOTFlipper` and `LocalOptimizer` [projectq/setups/ibm.py:70-98].
- It appends a restricted gate set compiler targeting `Rx`, `Ry`, `Rz`, `H`, and `CNOT` [projectq/setups/ibm.py:109-112].

### AWS Braket Setup (`projectq.setups.awsbraket`)
The `get_engine_list(credentials, device)` function queries AWS devices via `show_devices(credentials)` [projectq/setups/awsbraket.py:50-55] and configures gate restriction engines for simulators (`SV1`) or QPUs (`Aspen-8`, `IonQ Device`) using `restrictedgateset.get_engine_list()` [projectq/setups/awsbraket.py:67-87].

```mermaid
graph TD
    CallGetEngineList["MainEngine(backend, get_engine_list(device))"] --> QueryAPI{"Query Hardware API"}
    QueryAPI -->|IBM QPU / Simulator| IBMBranch["projectq.setups.ibm.get_engine_list()"]
    QueryAPI -->|AWS Braket Device| AWSBranch["projectq.setups.awsbraket.get_engine_list()"]
    
    IBMBranch --> IBMQMap{"Device Type"}
    IBMQMap -->|5-Qubit| IBM5Mapper["IBM5QubitMapper\nprojectq.cengines.IBM5QubitMapper"]
    IBMQMap -->|Melbourne 15Q| GridMap["GridMapper\nprojectq.cengines.GridMapper"]
    IBMQMap -->|Simulator| BasicMap["BasicMapperEngine\nprojectq.cengines.BasicMapperEngine"]
    IBM5Mapper --> Flipper["SwapAndCNOTFlipper\nprojectq.cengines.SwapAndCNOTFlipper"]
    GridMap --> Flipper
    
    AWSBranch --> AWSRestrict["restrictedgateset.get_engine_list()\nTarget Gate Set"]

    subgraph "Hardware Code Entity Space"
        IBM5Mapper
        GridMap
        BasicMap
        Flipper
        AWSRestrict
    end
```

Sources: `projectq/setups/ibm.py:1-122`, `projectq/setups/awsbraket.py:1-88`, `projectq/setups/ibm_test.py:1-87`

---

# Page: Single-Qubit and Rotation Decompositions

# Single-Qubit and Rotation Decompositions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/shor.py](examples/shor.py)
- [projectq/setups/decompositions/arb1qubit2rzandry.py](projectq/setups/decompositions/arb1qubit2rzandry.py)
- [projectq/setups/decompositions/arb1qubit2rzandry_test.py](projectq/setups/decompositions/arb1qubit2rzandry_test.py)
- [projectq/setups/decompositions/barrier.py](projectq/setups/decompositions/barrier.py)
- [projectq/setups/decompositions/carb1qubit2cnotrzandry.py](projectq/setups/decompositions/carb1qubit2cnotrzandry.py)
- [projectq/setups/decompositions/carb1qubit2cnotrzandry_test.py](projectq/setups/decompositions/carb1qubit2cnotrzandry_test.py)
- [projectq/setups/decompositions/cnu2toffoliandcu.py](projectq/setups/decompositions/cnu2toffoliandcu.py)
- [projectq/setups/decompositions/cnu2toffoliandcu_test.py](projectq/setups/decompositions/cnu2toffoliandcu_test.py)
- [projectq/setups/decompositions/crz2cxandrz.py](projectq/setups/decompositions/crz2cxandrz.py)
- [projectq/setups/decompositions/h2rx.py](projectq/setups/decompositions/h2rx.py)
- [projectq/setups/decompositions/ph2r.py](projectq/setups/decompositions/ph2r.py)
- [projectq/setups/decompositions/r2rzandph.py](projectq/setups/decompositions/r2rzandph.py)
- [projectq/setups/decompositions/rx2rz.py](projectq/setups/decompositions/rx2rz.py)
- [projectq/setups/decompositions/rx2rz_test.py](projectq/setups/decompositions/rx2rz_test.py)
- [projectq/setups/decompositions/ry2rz.py](projectq/setups/decompositions/ry2rz.py)
- [projectq/setups/decompositions/ry2rz_test.py](projectq/setups/decompositions/ry2rz_test.py)
- [projectq/setups/decompositions/rz2rx.py](projectq/setups/decompositions/rz2rx.py)

</details>



This page details the single-qubit and rotation decomposition rules provided in `projectq/setups/decompositions/`. These decomposition modules enable the ProjectQ compiler (`AutoReplacer`) to translate high-level, arbitrary, or axis-specific single-qubit unitary operations down to hardware-supported native gate sets (such as $R_z$, $R_y$, $C^nNOT$, and global/local phase adjustments).

---

## 1. Arbitrary Single-Qubit Gates (`arb1qubit2rzandry`)

The `arb1qubit2rzandry` module decomposes any arbitrary single-qubit unitary gate $U$ possessing a matrix representation into a sequence of Z- and Y-rotations: $U = e^{i\alpha} R_z(\beta) R_y(\gamma) R_z(\delta)$. If the gate belongs to $SU(2)$ (determinant equal to 1), the global phase parameter $\alpha$ is zero.

### Recognition and Parameter Extraction
The engine uses `_recognize_arb1qubit` to identify un-controlled single-qubit gates that expose a `matrix` attribute [projectq/setups/decompositions/arb1qubit2rzandry.py:41-53](). Once recognized, `_find_parameters` analyzes the $2 \times 2$ unitary matrix elements across three mathematical branches (depending on whether $\sin(c/2)$ or $\cos(c/2)$ are near zero) to extract the rotation angles $\alpha, \beta, \gamma, \delta$ [projectq/setups/decompositions/arb1qubit2rzandry.py:85-172]().

```mermaid
graph TD
    A["Command"] --> B["_recognize_arb1qubit"]
    B -->|"Matrix & No Controls"| C["_find_parameters"]
    C -->|"Case 1: sin(c/2) == 0"| D["Extract a, b, d_half"]
    C -->|"Case 2: cos(c/2) == 0"| E["Extract a, b, c_half"]
    C -->|"Case 3: General"| F["Extract a, b, d"]
    D --> G["Decomposition Rule Replacement"]
    E --> G
    F --> G
```
*Sources: [projectq/setups/decompositions/arb1qubit2rzandry.py:41-172]()*

---

## 2. Controlled Arbitrary Single-Qubit Gates (`carb1qubit2cnotrzandry`)

When an arbitrary single-qubit gate is controlled by a single qubit, `arb1qubit2rzandry` refuses to apply (to prevent infinite loops in the `AutoReplacer`), and `carb1qubit2cnotrzandry` takes over. 

### Implementation Mechanics
Controlled arbitrary single-qubit gates are decomposed following Barenco et al. and Nielsen & Chuang (Chapter 4.3). The module defines `_recognize_carb1qubit` to check for exactly one control qubit and a $2 \times 2$ matrix [projectq/setups/decompositions/carb1qubit2cnotrzandry.py:36-44](). The helper `_recognize_v` checks if the matrix matches specific optimization forms (such as for controlled Pauli-$Y$ or $Z$), which reduces the required CNOT gate count [projectq/setups/decompositions/carb1qubit2cnotrzandry.py:75-151]().

```mermaid
graph TD
    A["ControlledCommand"] --> B["_recognize_carb1qubit"]
    B -->|"Control Count == 1 & 2x2 Matrix"| C["_decompose_carb1qubit"]
    C --> D["_recognize_v"]
    D -->|"Matches Special Form V"| E["Decompose into C(exp(ja)), E, CNOT, D"]
    D -->|"General Unitary U"| F["Decompose into C(exp(ja)), A, CNOT, B, CNOT, C"]
```
*Sources: [projectq/setups/decompositions/carb1qubit2cnotrzandry.py:36-180]()*

---

## 3. Axis-Specific Rotation Conversions (`rx2rz`, `ry2rz`, `rz2rx`, `h2rx`)

ProjectQ provides setup rules to rotate or convert between $X$, $Y$, and $Z$ rotation bases using basis-change gates like Hadamard ($H$).

### $Rx$ and $Ry$ to $Rz$ Decompositions
- **`rx2rz`**: Decomposes an $Rx(\theta)$ gate into an $Rz(\theta)$ sandwiched between Hadamard gates using `Compute` and `Uncompute` blocks [projectq/setups/decompositions/rx2rz.py:22-34](). It restricts application to un-controlled gates via `_recognize_RxNoCtrl` [projectq/setups/decompositions/rx2rz.py:35-38]().
- **`ry2rz`**: Decomposes an $Ry(\theta)$ gate into an $Rz(\theta)$ bracketed by $Rx(\pi/2)$ and its inverse via `Compute`/`Uncompute` [projectq/setups/decompositions/ry2rz.py:24-35]().

Sources:
- [projectq/setups/decompositions/rx2rz.py:1-41]()
- [projectq/setups/decompositions/ry2rz.py:1-43]()

---

## 4. Phase and Shift Decompositions (`ph2r`, `r2rzandph`)

Global phase gates and phase-shift gates can be translated into simpler primitive operations:

- **`ph2r`**: Converts a controlled global phase gate ($\text{C}^n\text{Ph}$) into a controlled phase-shift gate ($R$), stripping away one control qubit per application [projectq/setups/decompositions/ph2r.py:26-38]().
- **`r2rzandph`**: Decomposes a phase-shift gate $R(\theta)$ into a combination of a global phase gate $\text{Ph}(0.5\theta)$ and a Z-rotation $R_z(\theta)$ [projectq/setups/decompositions/r2rzandph.py:26-35]().

Sources:
- [projectq/setups/decompositions/ph2r.py:1-42]()
- [projectq/setups/decompositions/r2rzandph.py:1-38]()

---

# Page: Multi-Qubit and Algorithmic Decompositions

# Multi-Qubit and Algorithmic Decompositions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [projectq/ops/_uniformly_controlled_rotation.py](projectq/ops/_uniformly_controlled_rotation.py)
- [projectq/ops/_uniformly_controlled_rotation_test.py](projectq/ops/_uniformly_controlled_rotation_test.py)
- [projectq/setups/decompositions/cnot2rxx.py](projectq/setups/decompositions/cnot2rxx.py)
- [projectq/setups/decompositions/controlstate.py](projectq/setups/decompositions/controlstate.py)
- [projectq/setups/decompositions/entangle.py](projectq/setups/decompositions/entangle.py)
- [projectq/setups/decompositions/globalphase.py](projectq/setups/decompositions/globalphase.py)
- [projectq/setups/decompositions/phaseestimation.py](projectq/setups/decompositions/phaseestimation.py)
- [projectq/setups/decompositions/qft2crandhadamard.py](projectq/setups/decompositions/qft2crandhadamard.py)
- [projectq/setups/decompositions/sqrtswap2cnot.py](projectq/setups/decompositions/sqrtswap2cnot.py)
- [projectq/setups/decompositions/sqrtswap2cnot_test.py](projectq/setups/decompositions/sqrtswap2cnot_test.py)
- [projectq/setups/decompositions/swap2cnot.py](projectq/setups/decompositions/swap2cnot.py)
- [projectq/setups/decompositions/time_evolution.py](projectq/setups/decompositions/time_evolution.py)
- [projectq/setups/decompositions/time_evolution_test.py](projectq/setups/decompositions/time_evolution_test.py)
- [projectq/setups/decompositions/toffoli2cnotandtgate.py](projectq/setups/decompositions/toffoli2cnotandtgate.py)
- [projectq/setups/decompositions/uniformlycontrolledr2cnot.py](projectq/setups/decompositions/uniformlycontrolledr2cnot.py)
- [projectq/setups/decompositions/uniformlycontrolledr2cnot_test.py](projectq/setups/decompositions/uniformlycontrolledr2cnot_test.py)

</details>



This page details the multi-qubit gate decompositions and algorithmic transformation rules implemented in `projectq.setups.decompositions`. These rules allow the ProjectQ compiler pipeline to translate high-level algorithmic constructs and multi-qubit gates (such as `Swap`, `SqrtSwap`, `TimeEvolution`, `QFT`, `QPE`, and `UniformlyControlledRy`) into elementary hardware-supported gate sets.

---

## 1. Swap and SqrtSwap Decompositions

The `Swap` gate and square-root of swap (`SqrtSwap`) gate are decomposed into elementary CNOT and single-qubit rotation gates using local context managers (`Compute`, `Control`, `Uncompute`).

- `_decompose_swap` breaks a swap operation into three CNOT gates [projectq/setups/decompositions/swap2cnot.py:26-34]().
- `_decompose_sqrtswap` decomposes the `SqrtSwap` gate into a CNOT and a `SqrtX` gate controlled on the target qubit [projectq/setups/decompositions/sqrtswap2cnot.py:22-39]().

```mermaid
graph TD
    S["SqrtSwap"] -->|"_decompose_sqrtswap"| C["Compute CNOT"]
    C -->|Control| X["SqrtX on qubit0"]
    X -->|Uncompute| End["End Decomposition"]
```
Sources: `projectq/setups/decompositions/swap2cnot.py`, `projectq/setups/decompositions/sqrtswap2cnot.py`

---

## 2. Quantum Fourier Transform and Phase Estimation

Algorithmic components like the Quantum Fourier Transform (`QFT`) and Quantum Phase Estimation (`QPE`) are defined via decomposition rules that translate high-level operations into Hadamard (`H`), controlled-phase (`R`), and loop structures.

- `_decompose_QFT` implements the recursive QFT circuit using Hadamard gates and conditional phase rotations [projectq/setups/decompositions/qft2crandhadamard.py:31-40]().
- `_decompose_QPE` sets up ancilla Hadamard transformations, controlled unitary powers via `Loop` or callables, and inverse QFT [projectq/setups/decompositions/phaseestimation.py:93-122]().

```mermaid
graph TD
    QPE["QPE Gate"] -->|"_decompose_QPE"| H["Tensor H on qpe_ancillas"]
    H -->|ConditionalLoop| U["Apply Unitary / Function"]
    U -->|InverseQFT| IQFT["get_inverse QFT"]
```
Sources: `projectq/setups/decompositions/qft2crandhadamard.py`, `projectq/setups/decompositions/phaseestimation.py`

---

## 3. Time Evolution Decompositions

The `TimeEvolution` gate supports decompositions for commuting terms and individual Pauli string terms [projectq/setups/decompositions/time_evolution.py:16-139]().

- `_recognize_time_evolution_commuting_terms` checks if multi-term Hamiltonians commute [projectq/setups/decompositions/time_evolution.py:28-41]().
- `_decompose_time_evolution_commuting_terms` splits commuting terms into individual `TimeEvolution` invocations [projectq/setups/decompositions/time_evolution.py:44-53]().
- `_decompose_time_evolution_individual_terms` converts single-term Pauli strings into diagonal $Z$ evolutions via local basis changes (`H`, `Rx`, `Ry`) and CNOT parity trees [projectq/setups/decompositions/time_evolution.py:59-124]().

```mermaid
graph TD
    TE["TimeEvolution"] -->|"_recognize_time_evolution_individual_terms"| Single["Single Term Handler"]
    TE -->|"_recognize_time_evolution_commuting_terms"| Commute["Commuting Terms Handler"]
    Single -->|"_decompose_time_evolution_individual_terms"| Basis["Basis Rotation & CNOT Parity"]
    Commute -->|"_decompose_time_evolution_commuting_terms"| Iterate["Iterate Individual Terms"]
```
Sources: `projectq/setups/decompositions/time_evolution.py`

---

## 4. Uniformly Controlled Rotations and State Preparation

Uniformly controlled single-qubit rotations (`UniformlyControlledRy` and `UniformlyControlledRz`) generalize multi-qubit controlled rotations [projectq/ops/_uniformly_controlled_rotation.py:22-143]().

- `UniformlyControlledRy` and `UniformlyControlledRz` store angle lists of size $2^{n-1}$ [projectq/ops/_uniformly_controlled_rotation.py:22-143]().
- `_decompose_ucr` invokes recursive angle halving and CNOT placement via `_apply_ucr_n` [projectq/setups/decompositions/uniformlycontrolledr2cnot.py:22-136]().

```mermaid
graph TD
    UCR["UniformlyControlledRy/Rz"] -->|"_decompose_ucr"| Split["Angle Halving & Recursion"]
    Split -->|"_apply_ucr_n"| Recurse["Recursive CNOT / Rotation Tree"]
    Recurse -->|Compute/CustomUncompute| Target["Target Qubit Update"]
```
Sources: `projectq/ops/_uniformly_controlled_rotation.py`, `projectq/setups/decompositions/uniformlycontrolledr2cnot.py`

---

## 5. Control State and Barrier Handling

Control-state decomposition rules allow negative control qualifiers (i.e., controlling on state `0` instead of `1`) to be translated into positive controls by wrapping operations with Pauli `X` gates [projectq/setups/decompositions/controlstate.py:15-43]().

- `_decompose_controlstate` inspects `cmd.control_state`, applies `X` to controls where state is `'0'`, normalizes `cmd.ctrl_state` to all ones, resends the command, and uncomputes the `X` operations [projectq/setups/decompositions/controlstate.py:28-40]().

Sources: `projectq/setups/decompositions/controlstate.py`

---

# Page: Backends

# Backends

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/unitary_simulator.py](examples/unitary_simulator.py)
- [projectq/backends/__init__.py](projectq/backends/__init__.py)
- [projectq/backends/_unitary.py](projectq/backends/_unitary.py)
- [projectq/backends/_unitary_test.py](projectq/backends/_unitary_test.py)

</details>



The purpose of this page is to provide a high-level overview of the backend infrastructure in ProjectQ. Backends represent the termination point of the compiler engine pipeline [projectq/backends/__init__.py:14-30](). They receive fully optimized and decomposed quantum commands from the compiler engine chain and execute them, which may involve local state-vector simulation, resource estimation, circuit visualization, or translation and submission to external cloud-hosted quantum hardware.

For detailed technical descriptions, implementation internals, and advanced usage of specific backend categories, refer to the child pages:
- [Simulator Backends](#5.1) — Overview of state-vector, classical, and unitary simulators.
- [Analysis and Visualization Backends](#5.2) — ResourceCounter, CommandPrinter, LaTeX/Matplotlib circuit drawers, and histogram library.
- [Cloud Hardware Backends](#5.3) — Overview of hardware backends and shared utilities for job submission.

Sources: `projectq/backends/__init__.py:14-30`

---

```mermaid
graph TD
    MainEngine["MainEngine"] --> Pipeline["Compiler Engine Chain"]
    Pipeline --> Backends["projectq.backends"]
    
    Backends --> Simulators["Simulator Backends"]
    Backends --> Analysis["Analysis and Visualization"]
    Backends --> Hardware["Cloud Hardware Backends"]
    
    Simulators --> Simulator["Simulator / ClassicalSimulator / UnitarySimulator"]
    Analysis --> ResourceCounter["ResourceCounter / CommandPrinter / CircuitDrawer"]
    Hardware --> Cloud["IBMBackend / IonQBackend / AQTBackend / AWSBraketBackend / AzureQuantumBackend"]
```
*Figure 1: Architectural relationship between the main compilation pipeline and the `projectq.backends` modules.*

Sources: `projectq/backends/__init__.py:31-41`

---

## 5.1. Simulator Backends

Simulator backends execute quantum circuits locally within Python or via high-performance C++ extensions. ProjectQ provides state-vector simulation, classical reversibility simulation, and unitary matrix accumulation. 

For detailed information on the simulator engine API, fallback mechanisms, C++ SIMD kernels, and unitary simulation algorithms, see [Simulator Backends](#5.1).

Sources: `projectq/backends/_sim.py:1-50`, `projectq/backends/_unitary.py:64-101`

---

## 5.2. Analysis and Visualization Backends

Analysis and visualization backends inspect, count, print, or draw quantum circuits without executing them on physical hardware. These engines allow developers to audit circuit structure, gate counts, and circuit width at any point during compilation.

For detailed documentation on resource counting, command printing, text-based and Matplotlib/LaTeX circuit drawers, and result histograms, see [Analysis and Visualization Backends](#5.2).

Sources: `projectq/backends/_printer.py:1-40`, `projectq/backends/_resource.py:1-50`, `projectq/backends/_circuits.py:1-50`

---

## 5.3. Cloud Hardware Backends

Cloud hardware backends translate ProjectQ intermediate representations into vendor-specific job payloads (such as OpenQASM or JSON schemas), handle authentication, submit jobs to remote quantum hardware or simulators, poll for completion, and return measurement statistics.

For detailed information regarding IBM Quantum, IonQ, AQT, AWS Braket, and Azure Quantum integrations, client sessions, and exception handling, see [Cloud Hardware Backends](#5.3).

Sources: `projectq/backends/_ibm.py:1-50`, `projectq/backends/_ionq.py:1-50`, `projectq/backends/_awsbraket.py:1-50`, `projectq/backends/_azure.py:1-50`

---

# Page: Simulator Backends

# Simulator Backends

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [projectq/backends/_sim/__init__.py](projectq/backends/_sim/__init__.py)
- [projectq/backends/_sim/_cppkernels/simulator.hpp](projectq/backends/_sim/_cppkernels/simulator.hpp)
- [projectq/backends/_sim/_cppsim.cpp](projectq/backends/_sim/_cppsim.cpp)
- [projectq/backends/_sim/_pysim.py](projectq/backends/_sim/_pysim.py)
- [projectq/backends/_sim/_simulator.py](projectq/backends/_sim/_simulator.py)
- [projectq/backends/_sim/_simulator_test.py](projectq/backends/_sim/_simulator_test.py)

</details>



## Purpose and Scope

This page provides a high-level overview of the simulation backends available in ProjectQ. ProjectQ supports different simulation paradigms depending on the requirements of the quantum circuit, ranging from high-performance state-vector simulation to specialized classical and unitary tracking. 

For deep technical details on specific simulator engines, kernels, and specialized backends, please refer to the child pages:
- [Python/C++ State-Vector Simulator](#5.1.1)
- [C++ Kernels and SIMD Intrinsics](#5.1.2)
- [Classical and Unitary Simulators](#5.1.3)

---

## 1. Overview of Simulation Backends

The `projectq.backends` module houses the execution targets for quantum circuits. The primary general-purpose simulator backend is implemented via the `Simulator` class, which dispatches operations either to a high-performance C++ extension (`_cppsim`) or falls back to a pure-Python reference implementation (`_pysim`) [projectq/backends/_sim/_simulator.py:37-43](). Additionally, specialized backends such as `ClassicalSimulator` cater to deterministic or reversible classical logic circuits [projectq/backends/_sim/__init__.py:17]().

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
      A["QuantumMainEngine"] --> B["SimulatorBackendDispatcher"]
      B --> C["CppStateVectorSimulator"]
      B --> D["PythonFallbackSimulator"]
      E["ClassicalReversibleSimulator"] --> F["ClassicalCircuitEngine"]
    end
    subgraph "CodeEntitySpace"
      A_CODE["MainEngine"] --> B_CODE["projectq/backends/_sim/_simulator.py:Simulator"]
      B_CODE --> C_CODE["projectq/backends/_sim/_cppsim.cpp:Simulator"]
      B_CODE --> D_CODE["projectq/backends/_sim/_pysim.py:Simulator"]
      E_CODE["projectq/backends/_sim/_classical_simulator.py:ClassicalSimulator"] --> F_CODE["ClassicalSimulator"]
    end
    A -.-> A_CODE
    B -.-> B_CODE
    C -.-> C_CODE
    D -.-> D_CODE
    E -.-> E_CODE
    F -.-> F_CODE
```
*Sources: `projectq/backends/_sim/_simulator.py:37-43`, `projectq/backends/_sim/__init__.py:17-19`, `projectq/backends/_sim/_cppsim.cpp:45-67`, `projectq/backends/_sim/_pysim.py:31-37`*

---

## 2. State-Vector Simulators

The state-vector simulator maintains the full quantum state vector in memory. The user-facing interface is defined by the `Simulator` engine class in `projectq/backends/_sim/_simulator.py` [projectq/backends/_sim/_simulator.py:46-56](). 

When initialized, `Simulator` attempts to load the optimized C++ backend (`_cppsim`). If the extension is unavailable, it gracefully falls back to the Python implementation (`_pysim`) [projectq/backends/_sim/_simulator.py:37-43](). The simulator supports features such as gate fusion for operational intensity optimization [projectq/backends/_sim/_simulator.py:58-84](), expectation value evaluations [projectq/backends/_sim/_simulator.py:136-168](), and direct wavefunction inspection via the `cheat()` method [projectq/backends/_sim/_simulator.py:195-218]().

For detailed engine APIs, fallback logic, and gate fusion mechanics, see [Python/C++ State-Vector Simulator](#5.1.1). For details on underlying C++ memory management, vector alignment, and SIMD/OpenMP parallelization kernels, see [C++ Kernels and SIMD Intrinsics](#5.1.2).

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
      SV["StateVectorSimulator"] --> GF["GateFusionOptimizer"]
      SV --> KERN["NativeSimulationKernels"]
    end
    subgraph "CodeEntitySpace"
      SV_CODE["projectq/backends/_sim/_simulator.py:Simulator"] --> GF_CODE["projectq/backends/_sim/_simulator.py:gate_fusion"]
      SV_CODE --> KERN_CODE["projectq/backends/_sim/_cppkernels/simulator.hpp:Simulator"]
    end
    SV -.-> SV_CODE
    GF -.-> GF_CODE
    KERN -.-> KERN_CODE
```
*Sources: `projectq/backends/_sim/_simulator.py:46-84`, `projectq/backends/_sim/_cppkernels/simulator.hpp:37-53`*

---

## 3. Classical and Unitary Simulators

Beyond full state-vector tracking, ProjectQ provides alternative backends designed for restricted circuit classes:

- **Classical Simulators**: Optimized for circuits containing only reversible classical operations (e.g., CNOT, Toffoli, X, and permutation logic) without full superposition overhead, tracking bit values deterministically.
- **Unitary Simulators**: Accumulates the global unitary matrix representation of a quantum circuit rather than operating on state vectors, useful for small circuit analysis and gate verification.

For implementation details, matrix accumulation strategies, and usage rules, see [Classical and Unitary Simulators](#5.1.3).

Sources: `projectq/backends/_sim/__init__.py:17-19`

---

# Page: Python/C++ State-Vector Simulator

# Python/C++ State-Vector Simulator

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [projectq/backends/_sim/_cppkernels/simulator.hpp](projectq/backends/_sim/_cppkernels/simulator.hpp)
- [projectq/backends/_sim/_cppsim.cpp](projectq/backends/_sim/_cppsim.cpp)
- [projectq/backends/_sim/_pysim.py](projectq/backends/_sim/_pysim.py)
- [projectq/backends/_sim/_simulator.py](projectq/backends/_sim/_simulator.py)
- [projectq/backends/_sim/_simulator_test.py](projectq/backends/_sim/_simulator_test.py)

</details>



## Purpose and Scope
This page details the implementation, architecture, and API of the ProjectQ state-vector simulator engine (`projectq.backends.Simulator`) [projectq/backends/_sim/_simulator.py:46](). The simulator operates as a compiler backend engine, intercepting quantum commands and maintaining a state-vector representation of the quantum register. It supports a high-performance C++ backend (`_cppsim` / `_cppkernels/simulator.hpp`) [projectq/backends/_sim/_cppkernels/simulator.hpp:37]() interfaced via pybind11 [projectq/backends/_sim/_cppcpp.cpp:43]() and falls back to a pure Python implementation (`_pysim.Simulator`) [projectq/backends/_sim/_pysim.py:31]() when the C++ extension is absent. Key features include wave-function inspection via emulation (`cheat()`) [projectq/backends/_sim/_simulator.py:195](), expectation value computation (`get_expectation_value()`) [projectq/backends/_sim/_simulator.py:136](), and execution optimization via gate fusion (`gate_fusion=True`) [projectq/backends/_sim/_simulator.py:58]().

Sources:
- `projectq/backends/_sim/_simulator.py:46-58`
- `projectq/backends/_sim/_pysim.py:31-37`
- `projectq/backends/_sim/_cppkernels/simulator.hpp:37-45`
- `projectq/backends/_sim/_cppsim.cpp:43-67`

---

## Backend Selection and Fallback Architecture
The `Simulator` class initializes by checking whether the compiled C++ extension `projectq.backends._sim._cppsim` can be imported [projectq/backends/_sim/_simulator.py:38](). If an `ImportError` occurs, `FALLBACK_TO_PYSIM` is set to `True`, and `SimulatorBackend` points to `projectq.backends._sim._pysim.Simulator` [projectq/backends/_sim/_pysim.py:31](). Otherwise, it instantiates `projectq.backends._sim._cppsim.Simulator` [projectq/backends/_sim/_cppcpp.cpp:45]().

```mermaid
graph TD
    A["MainEngine"] --> B["Simulator"]
    B --> C{"Import _cppsim"}
    C -- "Success" --> D["SimulatorBackend_cppsim"]
    C -- "ImportError" --> E["SimulatorBackend_pysim"]
    D --> F["Simulator_hpp_Kernels"]
    E --> G["NumPy_ComplexVector"]

    sub-graph "Code Entity Space"
    B
    D
    E
    F
    G
    end
```
*Figure 1: Backend selection and fallback routing between Python and C++ implementations.*

Sources:
- `projectq/backends/_sim/_simulator.py:37-44`
- `projectq/backends/_sim/_pysim.py:31-53`
- `projectq/backends/_sim/_cppsim.cpp:43-47`

---

## Simulator Engine API and Command Handling
Inheriting from `BasicEngine` [projectq/backends/_sim/_simulator.py:46](), the `Simulator` class overrides `is_available(cmd)` [projectq/backends/_sim/_simulator.py:86]() to declare which quantum operations it can process directly. 

### Supported Operations
- `Measure`, `Allocate`, and `Deallocate` [projectq/backends/_sim/_simulator.py:103]()
- `BasicMathGate` and `TimeEvolution` instances [projectq/backends/_sim/_simulator.py:106]()
- Arbitrarily controlled gates acting on 5 or fewer target qubits (not counting controls) that provide a valid matrix via `cmd.gate.matrix` [projectq/backends/_sim/_simulator.py:110](), provided they do not use negative controls [projectq/backends/_sim/_simulator.py:99]().

```mermaid
graph TD
    H["Command"] --> I["Simulator_is_available"]
    I --> J{"has_negative_control"}
    J -- "Yes" --> K["Return_False"]
    J -- "No" --> L{"Gate_Type"}
    L -- "Measure_Allocate_Math" --> M["Return_True"]
    L -- "MatrixGate" --> N{"Matrix_Size_LE_2_5"}
    N -- "Yes" --> O["Return_True"]
    N -- "No" --> P["Return_False"]

    sub-graph "Code Entity Space"
    H
    I
    J
    K
    L
    M
    N
    O
    P
    end
```
*Figure 2: Control flow of `Simulator.is_available` checking gate support.*

Sources:
- `projectq/backends/_sim/_simulator.py:86-117`

---

## Wavefunction Access and Expectation Values
The simulator provides internal state visibility through special methods that bypass standard gate emission:

- `cheat()`: Returns a tuple containing the qubit-index-to-position mapping dictionary and the underlying state vector [projectq/backends/_sim/_simulator.py:195](), [projectq/backends/_sim/_pysim.py:64]().
- `get_expectation_value(qubit_operator, qureg)`: Translates logical qubits to mapped physical qubits via `_convert_logical_to_mapped_qureg()` [projectq/backends/_sim/_simulator.py:161](), validates that the operator does not exceed the register size [projectq/backends/_sim/_simulator.py:163](), and invokes the backend's expectation value calculation kernel [projectq/backends/_sim/_simulator.py:167]().
- `apply_qubit_operator(qubit_operator, qureg)`: Applies a (potentially non-unitary) Pauli string operator directly to the state vector.

Sources:
- `projectq/backends/_sim/_simulator.py:118-173`
- `projectq/backends/_sim/_pysim.py:54-64`

---

## Gate Fusion Mechanics
When initialized with `gate_fusion=True`, the C++ simulator engine caches incoming single-qubit and small multi-qubit gates. Instead of applying individual gate matrices sequentially—which requires multiple passes over the state-vector memory—the fusion engine multiplies the matrices together (calculating Kronecker products for disjoint qubits or matrix products for overlapping ones) up to a maximum fusion size (`fusion_qubits_max_ = 5`) [projectq/backends/_sim/_cppkernels/simulator.hpp:48](). This increases operational intensity and maximizes cache locality during memory-bound state vector updates.

Sources:
- `projectq/backends/_sim/_simulator.py:58-84`
- `projectq/backends/_sim/_cppkernels/simulator.hpp:37-53`

---

# Page: C++ Kernels and SIMD Intrinsics

# C++ Kernels and SIMD Intrinsics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [projectq/backends/_sim/_cppkernels/fusion.hpp](projectq/backends/_sim/_cppkernels/fusion.hpp)
- [projectq/backends/_sim/_cppkernels/intrin/kernel1.hpp](projectq/backends/_sim/_cppkernels/intrin/kernel1.hpp)
- [projectq/backends/_sim/_cppkernels/intrin/kernel2.hpp](projectq/backends/_sim/_cppkernels/intrin/kernel2.hpp)
- [projectq/backends/_sim/_cppkernels/intrin/kernel3.hpp](projectq/backends/_sim/_cppkernels/intrin/kernel3.hpp)
- [projectq/backends/_sim/_cppkernels/intrin/kernel4.hpp](projectq/backends/_sim/_cppkernels/intrin/kernel4.hpp)
- [projectq/backends/_sim/_cppkernels/intrin/kernel5.hpp](projectq/backends/_sim/_cppkernels/intrin/kernel5.hpp)
- [projectq/backends/_sim/_cppkernels/nointrin/kernel1.hpp](projectq/backends/_sim/_cppkernels/nointrin/kernel1.hpp)
- [projectq/backends/_sim/_cppkernels/nointrin/kernel2.hpp](projectq/backends/_sim/_cppkernels/nointrin/kernel2.hpp)
- [projectq/backends/_sim/_cppkernels/nointrin/kernel3.hpp](projectq/backends/_sim/_cppkernels/nointrin/kernel3.hpp)
- [projectq/backends/_sim/_cppkernels/nointrin/kernel4.hpp](projectq/backends/_sim/_cppkernels/nointrin/kernel4.hpp)
- [projectq/backends/_sim/_cppkernels/nointrin/kernel5.hpp](projectq/backends/_sim/_cppkernels/nointrin/kernel5.hpp)

</details>



## Purpose and Scope

The `_cppkernels` module (`projectq/backends/_sim/_cppkernels/`) provides high-performance C++ backend kernels for the ProjectQ state-vector quantum simulator. It implements advanced quantum gate fusion, vectorized SIMD intrinsics (AVX `__m256d`), fallback scalar computation (`nointrin`), memory alignment (`aligned_allocator`), and multi-threaded parallel execution via OpenMP. This page details the architectural design, core classes, data flow, and mathematical kernels that accelerate quantum circuit simulation.

---

## 1. Overview of `_cppkernels` Architecture

The C++ kernel subsystem is designed to minimize memory overhead and maximize instruction-level parallelism (ILP) and thread-level parallelism when updating the quantum state vector $\psi$. Instead of applying individual gate operations sequentially, the simulation pipeline aggregates compatible gates via gate fusion into multi-qubit unitary matrices, which are then dispatched to optimized C++ kernels ranging from 1 to 5 qubits.

Depending on hardware support determined during compilation, the kernel layer selects either scalar loops (`nointrin`) or AVX vector intrinsics (`intrin`), parallelized over amplitude indices using OpenMP directives.

```mermaid
graph TD
    subcode["Code Entity Space"]
    MainEngine["MainEngine / Simulator Backend"] -->|Queue & Fusion| FusionClass["Fusion (fusion.hpp)"]
    FusionClass -->|Generates Fused Unitary Matrix| ItemClass["Item (fusion.hpp)"]
    ItemClass -->|Dispatches Fused Gate & Qubit Indices| KernelDispatcher["kernel() (kernel1.hpp - kernel5.hpp)"]
    KernelDispatcher -->|OpenMP Parallel Loop| OMP["#pragma omp for schedule(static)"]
    OMP -->|Scalar Fallback| NoIntrin["nointrin/kernel_core"]
    OMP -->|AVX Vectorized| Intrin["intrin/kernel_core (__m256d)"]
end
```

**Sources:**
- `projectq/backends/_sim/_cppkernels/fusion.hpp:39-165]()`
- `projectq/backends/_sim/_cppkernels/nointrin/kernel2.hpp:32-62]()`
- `projectq/backends/_sim/_cppkernels/intrin/kernel2.hpp:31-71]()`

---

## 2. Gate Fusion Mechanics (`fusion.hpp`)

Before executing numerical updates on the state vector, the `Fusion` engine accumulates gate operations to reduce memory bandwidth bottlenecks.

### Core Classes

- `Item`: Represents a single unitary matrix operation acting on a specific subset of qubit indices (`projectq/backends/_sim/_cppkernels/fusion.hpp:25-37]`). It stores:
  - `mat_`: A 2D vector of complex numbers (`std::complex<double>`) aligned with 64-byte boundaries (`projectq/backends/_sim/_cppkernels/fusion.hpp:30]()`).
  - `idx_`: An `IndexVector` of active qubit indices (`projectq/backends/_sim/_cppkernels/fusion.hpp:28]()`).
- `Fusion`: Manages a collection of `Item` instances and global control qubits (`projectq/backends/_sim/_cppkernels/fusion.hpp:39-165]`). Key methods include:
  - `insert()`: Adds a gate matrix and its target/control indices to the fusion queue (`projectq/backends/_sim/_cppkernels/fusion.hpp:56-63]`).
  - `handle_controls()` and `add_controls()`: Dynamically incorporate control qubits into the matrix representation when control masks change across queued gates (`projectq/backends/_sim/_cppkernels/fusion.hpp:112-160]`).
  - `perform_fusion()`: Combines all queued items into a single overarching unitary matrix `fused_matrix` spanning all involved qubits (`projectq/backends/_sim/_cppkernels/fusion.hpp:65-109]`).

```mermaid
graph TD
    subcode["Code Entity Space"]
    InsertCall["Fusion::insert(Matrix, IndexVector, ctrl_list)"] --> HandleCtrls["Fusion::handle_controls()"]
    HandleCtrls -->|Expands Matrix Dimensions| AddCtrls["Fusion::add_controls()"]
    HandleCtrls --> StoreItem["Item(Matrix, IndexVector) pushed to items_"]
    StoreItem --> PerformFusion["Fusion::perform_fusion()"]
    PerformFusion --> BuildMatrix["Constructs fused_matrix (1UL << N)"]
end
```

**Sources:**
- `projectq/backends/_sim/_cppkernels/fusion.hpp:25-165]()`

---

## 3. Non-Intrinsified Kernels (`nointrin`)

When SIMD instructions are disabled or unavailable, the `nointrin` directory provides standard C++ template implementations for kernel dimensions 1 through 5.

### Implementation Details

Each kernel file (`kernel1.hpp` through `kernel5.hpp`) defines two main templates:
1. `kernel_core()`: Performs the matrix-vector multiplication for a block of amplitudes determined by bit strides (`d0`, `d1`, etc.) (`projectq/backends/_sim/_cppkernels/nointrin/kernel2.hpp:15-29]`).
2. `kernel()`: Iterates over the state vector `psi` using OpenMP parallel loops with static scheduling (`projectq/backends/_sim/_cppkernels/nointrin/kernel2.hpp:32-62]`).

For example, in 2-qubit non-intrinsified kernels:
```cpp
template <class V, class M>
void kernel(V &psi, unsigned id1, unsigned id0, M const& m, std::size_t ctrlmask)
{
    std::size_t n = psi.size();
    std::size_t d0 = 1UL << id0;
    std::size_t d1 = 1UL << id1;
    std::size_t dsorted[] = {d0 , d1};
    std::sort(dsorted, dsorted + 2, std::greater<std::size_t>());

    if (ctrlmask == 0){
        #pragma omp for collapse(LOOP_COLLAPSE2) schedule(static)
        for (std::size_t i0 = 0; i0 < n; i0 += 2 * dsorted[0]){
            for (std::size_t i1 = 0; i1 < dsorted[0]; i1 += 2 * dsorted[1]){
                for (std::size_t i2 = 0; i2 < dsorted[1]; ++i2){
                    kernel_core(psi, i0 + i1 + i2, d0, d1, m);
                }
            }
        }
    }
    // ... control mask handling ...
}
```
*(Cited from `projectq/backends/_sim/_cppkernels/nointrin/kernel2.hpp:32-62()`)*

**Sources:**
- `projectq/backends/_sim/_cppkernels/nointrin/kernel1.hpp:15-53]()`
- `projectq/backends/_sim/_cppkernels/nointrin/kernel2.hpp:15-62]()`
- `projectq/backends/_sim/_cppkernels/nointrin/kernel3.hpp:15-87]()`
- `projectq/backends/_sim/_cppkernels/nointrin/kernel4.hpp:15-93]()`
- `projectq/backends/_sim/_cppkernels/nointrin/kernel5.hpp:15-85]()`

---

## 4. AVX/SIMD Intrinsified Kernels (`intrin`)

For x86_64 architectures supporting AVX, the `intrin` kernels utilize 256-bit vector registers (`__m256d`) packing pairs of double-precision complex numbers (real and imaginary parts).

### Key Intrinsics and Transformations
- **Loading & Storing**: Uses `load()`, `load2()`, and `_mm256_storeu2_m128d()` to load and store complex amplitudes efficiently across non-contiguous memory strides (`projectq/backends/_sim/_cppkernels/intrin/kernel2.hpp:18-28]`).
- **Matrix Transformation (`mmt`)**: Precomputes transposed and sign-permuted matrix representations (`mmt`) using `_mm256_permute_pd` and `_mm256_mul_pd` to streamline complex multiplication inside the kernel core (`projectq/backends/_sim/_cppkernels/intrin/kernel2.hpp:38-45]`).

```cpp
template <class V, class M>
inline void kernel_core(V &psi, std::size_t I, std::size_t d0, std::size_t d1, M const& m, M const& mt)
{
    __m256d v[4];

    v[0] = load2(&psi[I]);
    v[1] = load2(&psi[I + d0]);
    v[2] = load2(&psi[I + d1]);
    v[3] = load2(&psi[I + d0 + d1]);

    _mm256_storeu2_m128d((double*)&psi[I + d0], (double*)&psi[I], add(mul(v[0], m[0], mt[0]), add(mul(v[1], m[1], mt[1]), add(mul(v[2], m[2], mt[2]), mul(v[3], m[3], mt[3])))));
    _mm256_storeu2_m128d((double*)&psi[I + d0 + d1], (double*)&psi[I + d1], add(mul(v[0], m[4], mt[4]), add(mul(v[1], m[5], mt[5]), add(mul(v[2], m[6], mt[6]), mul(v[3], m[7], mt[7])))));
}
```
*(Cited from `projectq/backends/_sim/_cppkernels/intrin/kernel2.hpp:15-28()`)*

**Sources:**
- `projectq/backends/_sim/_cppkernels/intrin/kernel1.hpp:15-62]()`
- `projectq/backends/_sim/_cppkernels/intrin/kernel2.hpp:15-71]()`
- `projectq/backends/_sim/_cppkernels/intrin/kernel3.hpp:15-90]()`
- `projectq/backends/_sim/_cppkernels/intrin/kernel4.hpp:15-89]()`
- `projectq/backends/_sim/_cppkernels/intrin/kernel5.hpp:15-81]()`

---

## 5. Alignment and OpenMP Parallelization

### Memory Alignment
To support vector load/store instructions and prevent unaligned access penalties, dynamic structures and matrices rely on `aligned_allocator` configured with 64-byte alignment (`projectq/backends/_sim/_cppkernels/fusion.hpp:23-30]`).

### OpenMP Loop Scheduling
Kernel loops partition the state vector space across available CPU threads using OpenMP (`#pragma omp for schedule(static)`). Index bit strides are sorted in descending order (`std::sort(dsorted, ...)`) to ensure cache-friendly memory access patterns and correct loop collapse dimensionality (`LOOP_COLLAPSE1` through `LOOP_COLLAPSE3`) (`projectq/backends/_sim/_cppkernels/nointrin/kernel2.hpp:32-62]`).

**Sources:**
- `projectq/backends/_sim/_cppkernels/fusion.hpp:23-30]()`
- `projectq/backends/_sim/_cppkernels/nointrin/kernel2.hpp:32-62]()`
- `projectq/backends/_sim/_cppkernels/intrin/kernel2.hpp:31-71]()`

---

# Page: Classical and Unitary Simulators

# Classical and Unitary Simulators

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/unitary_simulator.py](examples/unitary_simulator.py)
- [projectq/backends/__init__.py](projectq/backends/__init__.py)
- [projectq/backends/_printer.py](projectq/backends/_printer.py)
- [projectq/backends/_printer_test.py](projectq/backends/_printer_test.py)
- [projectq/backends/_sim/_classical_simulator.py](projectq/backends/_sim/_classical_simulator.py)
- [projectq/backends/_sim/_classical_simulator_test.py](projectq/backends/_sim/_classical_simulator_test.py)
- [projectq/backends/_unitary.py](projectq/backends/_unitary.py)
- [projectq/backends/_unitary_test.py](projectq/backends/_unitary_test.py)

</details>



## Purpose and Scope
This page documents the implementation and data flow of specialized simulation backends in ProjectQ: `ClassicalSimulator` for reversible classical logic and arithmetic [projectq/backends/_sim/_classical_simulator.py:23-29](), and `UnitarySimulator` for accumulating global unitary matrices representing quantum circuits [projectq/backends/_unitary.py:64-70](). These engines inherit from `BasicEngine` and provide introspection, testing, and debugging capabilities without requiring full state-vector calculations.

Sources: [projectq/backends/__init__.py:40-41](), [projectq/backends/_sim/_classical_simulator.py:23-29](), [projectq/backends/_unitary.py:64-70]()

---

## 1. Classical Simulator (`ClassicalSimulator`)

The `ClassicalSimulator` class (`projectq/backends/_sim/_classical_simulator.py`) is an introspective engine designed to execute classical reversible circuits, logical bit manipulations, and custom arithmetic operations defined via `BasicMathGate` [projectq/backends/_sim/_classical_simulator.py:23-29]().

### 1.1 Internal State and Mapping
The simulator tracks the global computational state as a Python integer (`self._state`), where individual bit positions are mapped via `self._bit_positions` [projectq/backends/_sim/_classical_simulator.py:34-35](). When a qubit mapper is active in the compilation chain, logical qubit identifiers are resolved to physical/mapped qubit references using `_convert_logical_to_mapped_qubit` [projectq/backends/_sim/_classical_simulator.py:37-49]().

| Attribute / Method | Code Entity | Description |
| :--- | :--- | :--- |
| State Representation | `self._state` [projectq/backends/_sim/_classical_simulator.py:34]() | Integer bitmask holding the current classical bit configuration. |
| Bit Indexing | `self._bit_positions` [projectq/backends/_sim/_classical_simulator.py:35]() | Dictionary mapping qubit IDs to bit indices within `self._state`. |
| Logical-to-Physical | `_convert_logical_to_mapped_qubit(qubit)` [projectq/backends/_sim/_classical_simulator.py:37]() | Resolves logical qubit IDs against `mapper.current_mapping`. |
| Bit Operations | `read_bit()`, `write_bit()` [projectq/backends/_sim/_classical_simulator.py:51-76]() | Inspects or modifies individual bits in the bitmask. |
| Register Operations | `read_register()`, `write_register()` [projectq/backends/_sim/_classical_simulator.py:118-149]() | Reads or writes little-endian integer values across qubit registers. |
| Gate Availability | `is_available(cmd)` [projectq/backends/_sim/_classical_simulator.py:177]() | Restricts supported gates to `Measure`, `Allocate`, `Deallocate`, `FlushGate`, `XGate`, and `BasicMathGate`. |

Sources: [projectq/backends/_sim/_classical_simulator.py:23-184]()

### 1.2 Execution Data Flow
When commands are received via `receive()`, `ClassicalSimulator` processes allocation, deallocation, NOT operations, measurements, and math gate applications directly against its integer state variable.

```mermaid
graph TD
    A["MainEngine"] --> B["ClassicalSimulator.receive"]
    B --> C{"Check Gate Type"}
    C -->|Allocate/Deallocate| D["Update _bit_positions"]
    C -->|XGate / NOT| E["Modify bit via bitmask"]
    C -->|BasicMathGate| F["Evaluate lambda function on register"]
    C -->|Measure| G["No-op / Read bit state"]
    
    sub: "Code Space"
    click B href "https://github.com/ProjectQ-Framework/ProjectQ/blob/master/projectq/backends/_sim/_classical_simulator.py"
    click D href "https://github.com/ProjectQ-Framework/ProjectQ/blob/master/projectq/backends/_sim/_classical_simulator.py"
    click F href "https://github.com/ProjectQ-Framework/ProjectQ/blob/master/projectq/backends/_sim/_classical_simulator.py"
```
*Figure 1: Control and data flow mapping for `ClassicalSimulator`.*

Sources: [projectq/backends/_sim/_classical_simulator.py:186-248]()

---

## 2. Unitary Simulator (`UnitarySimulator`)

The `UnitarySimulator` class (`projectq/backends/_unitary.py`) computes the aggregate unitary matrix representation of a quantum circuit [projectq/backends/_unitary.py:64-70](). It multiplies incoming gate matrices sequentially and manages state snapshots when measurements or deallocations occur [projectq/backends/_unitary.py:153-171]().

### 2.1 Matrix Accumulation and History
The simulator maintains the current cumulative matrix in `self._unitary` and historical matrices in `self._history` [projectq/backends/_unitary.py:95-100](). Qubit allocations expand the unitary dimension via Kronecker products (`np.kron`), while gate applications multiply matrices [projectq/backends/_unitary.py:188-195]().

| Attribute / Method | Code Entity | Description |
| :--- | :--- | :--- |
| Current Unitary | `self.unitary` [projectq/backends/_sim/_classical_simulator.py:103]() | Returns a deepcopy of the active NumPy unitary matrix array. |
| Circuit History | `self.history` [projectq/backends/_sim/_classical_simulator.py:113]() | Returns previous unitaries separated by measurement or deallocation events. |
| Gate Support Check | `is_available(cmd)` [projectq/backends/_sim/_classical_simulator.py:126]() | Validates that gates provide a `.matrix` attribute and lack negative controls. |
| Command Handling | `_handle(cmd)` [projectq/backends/_sim/_classical_simulator.py:178]() | Updates qubit maps, Kronecker products, and matrix transformations. |

Sources: [projectq/backends/_unitary.py:64-195]()

### 2.2 Unitary Evolution Flow
The diagram below maps natural language circuit operations to specific functions and variables within `UnitarySimulator`.

```mermaid
graph TD
    A["User Circuit Command"] --> B["UnitarySimulator.receive"]
    B --> C["UnitarySimulator._handle"]
    C --> D{"Gate Type?"}
    D -->|AllocateQubitGate| E["np.kron(np.identity(2), self._unitary)"]
    D -->|MatrixGate / Standard Gate| F["Construct full-space matrix & multiply @"]
    D -->|MeasureGate / Deallocate| G["Store snapshot & reset / flush state"]
    
    sub: "Code Space"
    click B href "https://github.com/ProjectQ-Framework/ProjectQ/blob/master/projectq/backends/_unitary.py"
    click C href "https://github.com/ProjectQ-Framework/ProjectQ/blob/master/projectq/backends/_unitary.py"
    click E href "https://github.com/ProjectQ-Framework/ProjectQ/blob/master/projectq/backends/_unitary.py"
    click F href "https://github.com/ProjectQ-Framework/ProjectQ/blob/master/projectq/backends/_unitary.py"
```
*Figure 2: Natural Language to Code Entity Mapping for `UnitarySimulator` execution flow.*

Sources: [projectq/backends/_unitary.py:126-191]()

---

# Page: Analysis and Visualization Backends

# Analysis and Visualization Backends

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/bellpair_circuit.py](examples/bellpair_circuit.py)
- [examples/ibmq_tutorial.ipynb](examples/ibmq_tutorial.ipynb)
- [projectq/backends/_circuits/__init__.py](projectq/backends/_circuits/__init__.py)
- [projectq/backends/_circuits/_drawer.py](projectq/backends/_circuits/_drawer.py)
- [projectq/backends/_circuits/_drawer_matplotlib.py](projectq/backends/_circuits/_drawer_matplotlib.py)
- [projectq/backends/_circuits/_drawer_matplotlib_test.py](projectq/backends/_circuits/_drawer_matplotlib_test.py)
- [projectq/backends/_circuits/_drawer_test.py](projectq/backends/_circuits/_drawer_test.py)
- [projectq/backends/_circuits/_plot.py](projectq/backends/_circuits/_plot.py)
- [projectq/backends/_circuits/_plot_test.py](projectq/backends/_circuits/_plot_test.py)
- [projectq/backends/_circuits/_to_latex.py](projectq/backends/_circuits/_to_latex.py)
- [projectq/backends/_circuits/_to_latex_test.py](projectq/backends/_circuits/_to_latex_test.py)
- [projectq/backends/_resource.py](projectq/backends/_resource.py)
- [projectq/backends/_resource_test.py](projectq/backends/_resource_test.py)
- [projectq/cengines/_basics_test.py](projectq/cengines/_basics_test.py)
- [projectq/libs/hist/__init__.py](projectq/libs/hist/__init__.py)
- [projectq/libs/hist/_histogram.py](projectq/libs/hist/_histogram.py)
- [projectq/libs/hist/_histogram_test.py](projectq/libs/hist/_histogram_test.py)
- [projectq/meta/_logicalqubit_test.py](projectq/meta/_logicalqubit_test.py)

</details>



The purpose of this section is to document the analysis and visualization engines and backends provided by ProjectQ. These modules operate as compiler engines within the execution pipeline or as standalone utilities to inspect quantum programs. They calculate hardware resource metrics, export circuit diagrams to LaTeX/TikZ or Matplotlib figures, print command streams, and plot measurement histograms.

---

### 5.2.1 Resource Counter (`ResourceCounter`)

The `ResourceCounter` class functions as an analysis compiler engine that monitors circuit statistics without executing quantum states. It tracks gate usage counts, gate class counts, the maximum number of simultaneously active qubits (width), and the depth of the directed acyclic graph (DAG) representing the circuit execution path.

```mermaid
graph TD
    MainEngine["MainEngine"] -->|sends command_list| ResourceCounter["ResourceCounter\nprojectq/backends/_resource.py"]
    ResourceCounter -->|tracks active qubits| MaxWidth["max_width"]
    ResourceCounter -->|tracks dependency graph| DagDepth["depth_of_dag"]
    ResourceCounter -->|counts gate instances| GateCounts["gate_counts"]
    ResourceCounter -->|counts gate classes| GateClassCounts["gate_class_counts"]
    ResourceCounter -->|forwards commands if chained| NextEngine["NextEngine / DummyEngine"]
```
*Diagram 1: Natural Language Space to Code Entity Space mapping for resource analysis via `ResourceCounter`.*

Sources: `projectq/backends/_resource.py:27-169`, `projectq/backends/_resource_test.py:32-142`

The `ResourceCounter` intercepts commands via its `receive()` method (`[projectq/backends/_resource.py:166-169]()`). Upon encountering `Allocate` and `Deallocate` commands, it updates the active qubit count and computes the maximum circuit width (`max_width`) (`[projectq/backends/_resource.py:84-91]`). It maintains a per-qubit depth dictionary (`_depth_of_qubit`) to evaluate the overall circuit depth (`depth_of_dag`) based on the longest dependency path in the DAG (`[projectq/backends/_resource.py:37-80]()`).

Sources: `projectq/backends/_resource.py:27-169`

---

### 5.2.2 Circuit Drawers and Exporters

ProjectQ provides two primary visualization mechanisms for rendering quantum circuits: a LaTeX/TikZ exporter and a Matplotlib-based drawer.

#### TikZ/LaTeX Circuit Drawer (`CircuitDrawer` and `to_latex`)
The `CircuitDrawer` compiler engine (`[projectq/backends/_circuits/_drawer.py:52-186]`) records applied gates, control connections, and measurements, structuring them into `CircuitItem` objects (`[projectq/backends/_circuits/_drawer.py:25-50]()`). It cooperates with `to_latex` (`[projectq/backends/_circuits/_to_latex.py:51-89]()`) to generate a standalone TikZ document string. Layout properties, gate dimensions, offsets, and shadows are managed dynamically through a configuration file (`settings.json`), initialized via `get_default_settings()` (`[projectq/backends/_circuits/_to_latex.py:104-147]()`).

```mermaid
graph TD
    CircuitDrawer["CircuitDrawer\nprojectq/backends/_circuits/_drawer.py"] -->|collects CircuitItem| ToLatex["to_latex()\nprojectq/backends/_circuits/_to_latex.py"]
    ToLatex -->|reads settings| SettingsJSON["settings.json"]
    ToLatex -->|generates header| Header["_header()\nprojectq/backends/_circuits/_to_latex.py"]
    ToLatex -->|generates body| Body["_body()\nprojectq/backends/_circuits/_to_latex.py"]
    Header --> TikZOutput["TikZ/LaTeX Document String"]
    Body --> TikZOutput
```
*Diagram 2: Data flow and transformation from `CircuitDrawer` items to LaTeX/TikZ output.*

Sources: `projectq/backends/_circuits/_drawer.py:25-186`, `projectq/backends/_circuits/_to_latex.py:51-147`

#### Matplotlib Circuit Drawer (`CircuitDrawerMatplotlib` and `to_draw`)
Alternatively, `CircuitDrawerMatplotlib` (`[projectq/backends/_circuits/_drawer_matplotlib.py:52-218]()`) buffers circuit operations and delegates plotting to `to_draw` in the `_plot` module (`[projectq/backends/_circuits/_plot.py:64-147]()`). It constructs a Matplotlib figure (`fig, axes`), calculates column and wire grids, renders qubit labels, and draws gate symbols.

Sources: `projectq/backends/_circuits/_drawer_matplotlib.py:52-219`, `projectq/backends/_circuits/_plot.py:64-147`

---

### 5.2.3 Histogram Library (`projectq.libs.hist`)

The histogram library provides helper functions to visualize measurement probability distributions resulting from quantum simulator runs. 

```python
from projectq.libs.hist import histogram
```

The core function `histogram` (`[projectq/libs/hist/_histogram.py]()`) accepts probability dictionaries or measurement outcomes and generates structured plots, supporting analytical evaluation and presentation of simulator statistics.

Sources: `projectq/libs/hist/__init__.py:1-21`, `projectq/libs/hist/_histogram.py`

---

# Page: Cloud Hardware Backends

# Cloud Hardware Backends

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/unitary_simulator.py](examples/unitary_simulator.py)
- [projectq/backends/__init__.py](projectq/backends/__init__.py)
- [projectq/backends/_unitary.py](projectq/backends/_unitary.py)
- [projectq/backends/_unitary_test.py](projectq/backends/_unitary_test.py)
- [projectq/backends/_utils.py](projectq/backends/_utils.py)

</details>



## Purpose and Scope

The cloud hardware backends module in ProjectQ bridges the local compiler and optimization engine chain with third-party quantum computing hardware and cloud-hosted simulator platforms. By subclassing `BasicEngine` [projectq/backends/_unitary.py:25] (or the standard backend interface), these hardware backends translate ProjectQ's internal command lists [projectq/backends/_unitary.py:164] and gate operations into provider-specific intermediate representations (such as OpenQASM, JSON payloads, or vendor SDK method calls), handle authentication and session management, submit jobs, and poll for results.

Common service exceptions and shared utilities—such as device availability checking, result formatting, and bit-string rearrangement—are shared across these modules to ensure robust error handling when interacting with remote services (`DeviceNotHandledError`, `DeviceOfflineError`, `DeviceTooSmall`) [projectq/backends/__init__.py:31-35].

```mermaid
graph TD
    sub:MainEngine["MainEngine"] --> eng:Compiler["Compiler Engine Chain"]
    eng:Compiler --> cloud:Backend["Cloud Hardware Backend"]
    
    sub:BackendMap["Cloud Backends (Code Entities)"] --> cls:IBM["IBMBackend\nprojectq/backends/_ibm.py"]
    sub:BackendMap --> cls:IonQ["IonQBackend\nprojectq/backends/_ionq.py"]
    sub:BackendMap --> cls:AQT["AQTBackend\nprojectq/backends/_aqt.py"]
    sub:BackendMap --> cls:AWS["AWSBraketBackend\nprojectq/backends/_awsbraket.py"]
    sub:BackendMap --> cls:Azure["AzureQuantumBackend\nprojectq/backends/_azure.py"]

    cloud:Backend -.-> cls:IBM
    cloud:Backend -.-> cls:IonQ
    cloud:Backend -.-> cls:AQT
    cloud:Backend -.-> cls:AWS
    cloud:Backend -.-> cls:Azure
```

Sources: `projectq/backends/__init__.py:31-41`, `projectq/backends/_unitary.py:25`

---

## Architecture and Execution Flow

When a user program calls `eng.flush()`, accumulated quantum commands are dispatched to the terminal backend in the engine pipeline. Cloud hardware backends intercept these commands, map qubit allocations and logical measurements to physical identifiers or hardware registers, serialize the circuit structure, and transmit the job over HTTPS or vendor SDK clients (like `boto3`).

```mermaid
sequenceDiagram
    participant User as "User Program"
    participant Engine as "MainEngine"
    participant Backend as "Cloud Hardware Backend"
    participant CloudAPI as "Vendor Cloud API / SDK"

    User->>Engine: "Circuit Operations (e.g. H | q, Measure | q)"
    Engine->>Backend: "receive(command_list)"
    Note over Backend: "Translate to QASM / JSON / SDK Payloads"
    Backend->>CloudAPI: "Submit Job / Poll Status"
    CloudAPI-->>Backend: "Execution Results / Counts"
    Backend-->>Engine: "Populate Measurement Results"
```

Sources: `projectq/backends/__init__.py:31-41`, `projectq/backends/_utils.py:18-28`

---

## Summary of Cloud Backend Modules

ProjectQ organizes cloud hardware integrations into discrete modules within `projectq.backends`:

| Backend Class | Target Platform | Module Path | Child Page Reference |
| :--- | :--- | :--- | :--- |
| `IBMBackend` | IBM Quantum Experience | `projectq.backends._ibm` | [IBM Quantum Backend](#5.3.1) |
| `IonQBackend` | IonQ Trapped-Ion Hardware | `projectq.backends._ionq` | [IonQ and AQT Backends](#5.3.2) |
| `AQTBackend` | AQT Trapped-Ion Hardware | `projectq.backends._aqt` | [IonQ and AQT Backends](#5.3.2) |
| `AWSBraketBackend` | Amazon Braket Devices | `projectq.backends._awsbraket` | [AWS Braket and Azure Quantum Backends](#5.3.3) |
| `AzureQuantumBackend` | Microsoft Azure Quantum | `projectq.backends._azure` | [AWS Braket and Azure Quantum Backends](#5.3.3) |

Sources: `projectq/backends/__init__.py:31-41`

---

## 5.3.1 IBM Quantum Backend

The IBM Quantum backend integration (`IBMBackend`) manages authentication, HTTP sessions against the IBM Quantum Experience API or IBM Qiskit runtime endpoints, job translation into OpenQASM or JSON formats, and asynchronous job status polling. 

For deep technical details on initialization parameters, token handling, QASM translation, and result parsing, see [IBM Quantum Backend](#5.3.1).

Sources: `projectq/backends/__init__.py:36`

---

## 5.3.2 IonQ and AQT Backends

Trapped-ion systems are supported via dedicated backends:
- **IonQ Backend** (`IonQBackend`): Handles mapping to IonQ native gate sets, managing HTTP client requests, and formatting payloads for IonQ's API service.
- **AQT Backend** (`AQTBackend`): Interfaces with Alpine Quantum Technologies (AQT) devices and local/remote simulators through custom HTTP client wrappers.

For detailed descriptions of gate mappers, payload construction, and error management, see [IonQ and AQT Backends](#5.3.2).

Sources: `projectq/backends/__init__.py:31`, `projectq/backends/__init__.py:37`

---

## 5.3.3 AWS Braket and Azure Quantum Backends

Cloud-agnostic broker platforms offer access to diverse underlying hardware architectures:
- **AWS Braket Backend** (`AWSBraketBackend`): Leverages the `boto3` client library and Amazon Braket SDK to execute circuits across multiple hardware backends (superconducting, trapped-ion, neutral atoms) and simulators.
- **Azure Quantum Backend** (`AzureQuantumBackend`): Integrates with Microsoft Azure Quantum workspaces to target heterogeneous quantum devices.

This subsystem also includes shared exception classes (`DeviceNotHandledError`, `DeviceOfflineError`, `DeviceTooSmall`) [projectq/backends/__init__.py:35] and robust test fixtures. For configuration and execution details, see [AWS Braket and Azure Quantum Backends](#5.3.3).

Sources: `projectq/backends/__init__.py:32-35`

---

# Page: IBM Quantum Backend

# IBM Quantum Backend

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [projectq/backends/_ibm/__init__.py](projectq/backends/_ibm/__init__.py)
- [projectq/backends/_ibm/_ibm.py](projectq/backends/_ibm/_ibm.py)
- [projectq/backends/_ibm/_ibm_http_client.py](projectq/backends/_ibm/_ibm_http_client.py)
- [projectq/backends/_ibm/_ibm_http_client_test.py](projectq/backends/_ibm/_ibm_http_client_test.py)
- [projectq/backends/_ibm/_ibm_test.py](projectq/backends/_ibm/_ibm_test.py)
- [projectq/cengines/_ibm5qubitmapper_test.py](projectq/cengines/_ibm5qubitmapper_test.py)
- [projectq/cengines/_manualmapper_test.py](projectq/cengines/_manualmapper_test.py)
- [projectq/setups/default.py](projectq/setups/default.py)
- [projectq/setups/ibm.py](projectq/setups/ibm.py)
- [projectq/setups/ibm_test.py](projectq/setups/ibm_test.py)

</details>



The IBM Quantum Backend provides integration between ProjectQ and IBM's Quantum Experience (IBM QE) cloud platform. This page covers the `IBMBackend` compiler engine, the `IBMQ` HTTP session and authentication manager, circuit translation into OpenQASM and JSON formats, object-storage-based job submission, polling mechanisms, and hardware-specific compilation setups.

---

## 1. Architecture and Core Components

The IBM backend infrastructure consists of two primary modules:
1. **`IBMBackend`**: A compiler engine subclassing `BasicEngine` that intercepts quantum commands, checks gate availability, converts circuits into OpenQASM strings and JSON payloads, and interfaces with the HTTP client [projectq/backends/_ibm/_ibm.py:40-45]().
2. **`IBMQ`**: A `requests.Session` subclass handling REST API authentication, device capability discovery, object storage job uploading, and result polling [projectq/backends/_ibm/_ibm_http_client.py:40-47]().

```mermaid
graph TD
    MainEngine["MainEngine"] -->|flush/send commands| IBMBackend["IBMBackend\n(projectq/backends/_ibm/_ibm.py)"]
    IBMBackend -->|QASM & JSON payload| IBMQ["IBMQ Session\n(projectq/backends/_ibm/_ibm_http_client.py)"]
    IBMQ -->|HTTP REST / Object Storage| IBMCloud["IBM Quantum Cloud API"]
    
    subclass IBMBackend code-entity
    subclass IBMQ code-entity
```
*Sources: [projectq/backends/_ibm/_ibm.py:40-45](), [projectq/backends/_ibm/_ibm_http_client.py:40-47]()*

---

## 2. Gate Availability and Circuit Translation

### Gate Support Validation
`IBMBackend.is_available(cmd)` evaluates whether a given quantum command can be executed natively or via supported decompositions on IBM hardware [projectq/backends/_ibm/_ibm.py:98-117](). IBM chips support `H`, rotation gates (`Rx`, `Ry`, `Rz`), single-control `NOT` (mapped to `CX`), `Measure`, `Allocate`, `Deallocate`, and `Barrier` operations, provided no negative controls are present [projectq/backends/_ibm/_ibm.py:108-117]().

### Serialization to OpenQASM and JSON
When commands are flushed, `IBMBackend._store(cmd)` translates operations into OpenQASM syntax and structured JSON dictionaries [projectq/backends/_ibm/_ibm.py:132-191](). For example:
- **CNOT (`NOT` with 1 control)** translates to `cx q[ctrl], q[target];` [projectq/backends/_ibm/_ibm.py:168-172]().
- **Rotation gates (`Rx`, `Ry`, `Rz`)** translate to IBM native `u3` or `u1` instructions [projectq/backends/_ibm/_ibm.py:181-191]().
- **Barriers** map directly to `barrier` instructions [projectq/backends/_ibm/_ibm.py:173-180]().

```mermaid
graph TD
    Cmd["Command\n(projectq/ops)"] --> Check{"IBMBackend.is_available()\n(projectq/backends/_ibm/_ibm.py)"}
    Check -->|Supported| Store["IBMBackend._store()\n(projectq/backends/_ibm/_ibm.py)"]
    Store --> QASM["OpenQASM String\n(self.qasm)"]
    Store --> JSON["JSON Instructions\n(self._json)"]
    
    subclass IBMBackend code-entity
    subclass Check code-entity
    subclass Store code-entity
```
*Sources: [projectq/backends/_ibm/_ibm.py:98-191]()*

---

## 3. HTTP Session, Authentication, and Job Lifecycle

The `IBMQ` class manages cloud communication with the IBM Quantum API [projectq/backends/_ibm/_ibm_http_client.py:40-47]().

### Authentication Flow
Users authenticate via `IBMQ.authenticate(token)` [projectq/backends/_ibm/_ibm_http_client.py:108-129]() by sending the API token to `_AUTH_API_URL` [projectq/backends/_ibm/_ibm_http_client.py:33]() and updating the session access token [projectq/backends/_ibm/_ibm_http_client.py:128]().

### Object Storage Execution Protocol
Job submission uses IBM's object storage protocol:
1. `IBMQ.run(info, device)` requests an execution slot via a `POST` request to create a job and obtain an upload URL [projectq/backends/_ibm/_ibm_http_client.py:130-164]().
2. The compiled circuit JSON and qobj configuration are uploaded.
3. Job completion is polled until the execution status reaches `COMPLETED`.

```mermaid
sequenceDiagram
    participant Eng as IBMBackend
    participant Sess as IBMQ
    participant API as IBM REST API
    
    Eng->>Sess: run(info, device)
    Sess->>API: POST /Jobs (init job)
    API-->>Sess: Returns uploadUrl & execution_id
    Sess->>API: PUT /uploadUrl (upload JSON/Qobj data)
    Sess->>API: POST /jobDataUploaded
    loop Polling
        Sess->>API: GET /Jobs/{execution_id}
        API-->>Sess: Status (RUNNING / COMPLETED)
    end
    Sess->>API: GET /resultDownloadUrl
    API-->>Sess: Execution Results
    Sess-->>Eng: Counts / Statistics
```
*Sources: [projectq/backends/_ibm/_ibm_http_client.py:130-180]()*

---

## 4. Hardware Setups and Compiler Pipelines

The `projectq.setups.ibm` module configures compiler engine lists tailored to specific IBM device topologies (such as 5-qubit chips, 15-qubit Melbourne, or the 32-qubit simulator) [projectq/setups/ibm.py:15-26]().

```mermaid
graph TD
    Main["MainEngine"] --> Restricted["restrictedgateset\n(projectq/setups/restrictedgateset.py)"]
    Restricted --> MapperChoice{"Device NQ?"}
    MapperChoice -->|5 Qubits| Map5["IBM5QubitMapper\n(projectq/cengines)"]
    MapperChoice -->|16 Qubits| MapGrid["GridMapper\n(projectq/cengines)"]
    MapperChoice -->|Simulator| MapBase["BasicMapperEngine\n(projectq/cengines)"]
    Map5 --> Swap["SwapAndCNOTFlipper\n(projectq/cengines)"]
    MapGrid --> Swap
    Swap --> Opt["LocalOptimizer\n(projectq/cengines)"]
    Opt --> Backend["IBMBackend\n(projectq/backends)"]

    subclass IBM5QubitMapper code-entity
    subclass GridMapper code-entity
    subclass BasicMapperEngine code-entity
    subclass SwapAndCNOTFlipper code-entity
    subclass LocalOptimizer code-entity
    subclass IBMBackend code-entity
```
*Sources: [projectq/setups/ibm.py:41-113]()*

---

# Page: IonQ and AQT Backends

# IonQ and AQT Backends

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/control_tester.py](examples/control_tester.py)
- [examples/ionq.ipynb](examples/ionq.ipynb)
- [examples/ionq.py](examples/ionq.py)
- [examples/ionq_bv.py](examples/ionq_bv.py)
- [examples/ionq_half_adder.py](examples/ionq_half_adder.py)
- [projectq/backends/_aqt/__init__.py](projectq/backends/_aqt/__init__.py)
- [projectq/backends/_aqt/_aqt.py](projectq/backends/_aqt/_aqt.py)
- [projectq/backends/_aqt/_aqt_http_client.py](projectq/backends/_aqt/_aqt_http_client.py)
- [projectq/backends/_aqt/_aqt_http_client_test.py](projectq/backends/_aqt/_aqt_http_client_test.py)
- [projectq/backends/_aqt/_aqt_test.py](projectq/backends/_aqt/_aqt_test.py)
- [projectq/backends/_awsbraket/_awsbraket_boto3_client_test.py](projectq/backends/_awsbraket/_awsbraket_boto3_client_test.py)
- [projectq/backends/_ionq/__init__.py](projectq/backends/_ionq/__init__.py)
- [projectq/backends/_ionq/_ionq.py](projectq/backends/_ionq/_ionq.py)
- [projectq/backends/_ionq/_ionq_http_client.py](projectq/backends/_ionq/_ionq_http_client.py)
- [projectq/backends/_ionq/_ionq_http_client_test.py](projectq/backends/_ionq/_ionq_http_client_test.py)
- [projectq/backends/_ionq/_ionq_mapper_test.py](projectq/backends/_ionq/_ionq_mapper_test.py)
- [projectq/backends/_ionq/_ionq_test.py](projectq/backends/_ionq/_ionq_test.py)
- [projectq/setups/aqt.py](projectq/setups/aqt.py)
- [projectq/setups/aqt_test.py](projectq/setups/aqt_test.py)
- [projectq/setups/awsbraket_test.py](projectq/setups/awsbraket_test.py)
- [projectq/setups/ionq.py](projectq/setups/ionq.py)
- [projectq/setups/ionq_test.py](projectq/setups/ionq_test.py)
- [projectq/setups/trapped_ion_decomposer_test.py](projectq/setups/trapped_ion_decomposer_test.py)

</details>



## Purpose and Scope

This document details the architecture, implementation, and data flow of the cloud hardware backends and HTTP clients for trapped-ion quantum computing platforms provided by **IonQ** and **AQT** within ProjectQ. It covers backend engine restrictions, gate mapping, HTTP session management, qubit mappers, and integration setups.

---

## 1. IonQ Backend and HTTP Client

The IonQ integration consists of `IonQBackend`, which processes compiler commands, translates them into IonQ's JSON circuit format, and delegates network communication to the `Ion` HTTP client session class.

### Gate Mapping and Availability

`IonQBackend` is defined in `projectq/backends/_ionq/_ionq.py:71-371`. It supports a designated set of single-qubit and multi-qubit native gates mapped via `GATE_MAP` [projectq/backends/_ionq/_ionq.py:52-67]:

* **Single-qubit gates**: `XGate`, `YGate`, `ZGate`, `HGate`, `Rx`, `Ry`, `Rz`, `SGate`, `TGate`, `SqrtXGate` (mapped to `'v'`), `Sdag`, `Tdag`.
* **Two-qubit gates**: `SwapGate` (`'swap'`), `Rxx`, `Ryy`, `Rzz`.
* **Control logic**: Supports up to 7 control qubits for `XGate` (CNOT) without negative controls [projectq/backends/_ionq/_ionq.py:132-146].

The `is_available(cmd)` method verifies whether a given command can be executed directly or requires decomposition [projectq/backends/_ionq/_ionq.py:116-146].

### HTTP Client Implementation

The HTTP communication is implemented in `projectq/backends/_ionq/_ionq_http_client.py:37-393` via the `Ion` class, which inherits from `requests.Session`. 

Key methods of the `Ion` class include:
* `update_devices_list()`: Queries the `/backends` endpoint to retrieve available devices, qubit counts (`nq`), and targets [projectq/backends/_ionq/_ionq_http_client.py:48-70].
* `authenticate(token)`: Configures the HTTP `Authorization` header using an API key (`apiKey <token>`) [projectq/backends/_ionq/_ionq_http_client.py:104-118].
* `run(info, device)`: Submits JSON payloads containing circuit descriptions and measurement metadata to `/jobs` [projectq/backends/_ionq/_ionq_http_client.py:119-168].
* `get_result(device, execution_id)`: Polls job completion status and retrieves output probabilities [projectq/backends/_ionq/_ionq_http_client.py:169-393].

### Diagram: IonQ Code Entity Space
```mermaid
graph TD
    A["MainEngine"] --> B["IonQBackend"]
    B --> C["BoundedQubitMapper"]
    B --> D["Ion"]
    D --> E["_job_api_url"]
    
    sub5["projectq/backends/_ionq/_ionq.py"]
    sub6["projectq/backends/_ionq/_ionq_mapper.py"]
    sub7["projectq/backends/_ionq/_ionq_http_client.py"]
    
    style A fill:#fff,stroke:#000,stroke-width:1px
    style B fill:#fff,stroke:#000,stroke-width:1px
    style C fill:#fff,stroke:#000,stroke-width:1px
    style D fill:#fff,stroke:#000,stroke-width:1px
    style E fill:#fff,stroke:#000,stroke-width:1px
```
*Figure 1: Component architecture bridging abstract execution engines to the IonQ HTTP client (`projectq/backends/_ionq/_ionq.py`, `projectq/backends/_ionq/_ionq_mapper.py`, `projectq/backends/_ionq/_ionq_http_client.py`).*

Sources:
- `projectq/backends/_ionq/_ionq.py:52-146`
- `projectq/backends/_ionq/_ionq_http_client.py:37-168`

---

## 2. IonQ Qubit Mapper and Setup

To target IonQ devices with strict qubit index limits (such as the 11-qubit QPU or 29-qubit simulator), ProjectQ provides a bounded mapper and setup configuration.

### BoundedQubitMapper

The `BoundedQubitMapper` (`projectq/backends/_ionq/_ionq_mapper.py`) checks that the number of allocated logical qubits does not exceed the hardware target's maximum capacity (`max_qubits`) [projectq/setups/ionq.py:59].

### Setup Configuration

The setup module `projectq/setups/ionq.py` defines `get_engine_list(token=None, device=None)` [projectq/setups/ionq.py:47-71]:
1. Initializes an `Ion` service instance and authenticates if a token is provided [projectq/setups/ionq.py:49-51].
2. Validates the device against available remote backends [projectq/setups/ionq.py:52-54].
3. Instantiates a `BoundedQubitMapper` using the device's qubit capacity (`nq`) [projectq/setups/ionq.py:59].
4. Restricts the compiler gate set via `restrictedgateset.get_engine_list()` to IonQ native operations [projectq/setups/ionq.py:66-70].

Sources:
- `projectq/setups/ionq.py:22-71`

---

## 3. AQT Backend and HTTP Client

The Austrian Quantum Technologies (AQT) integration provides direct submission to AQT's Marmot cloud platform via `AQTBackend` and the `AQT` HTTP client.

### Backend Execution and Gate Translation

`AQTBackend` (`projectq/backends/_aqt/_aqt.py:41-310`) converts commands into AQT's custom JSON-based instruction format:
* **Gate Restrictions**: `is_available(cmd)` restricts un-controlled operations to `Rx`, `Ry`, and `Rxx` (Mølmer-Sørensen gate), alongside meta instructions (`Measure`, `Allocate`, `Deallocate`, `Barrier`) [projectq/backends/_aqt/_aqt.py:95-110].
* **Instruction Serialization**: `_store(cmd)` scales rotation angles by $\pi$ and maps gate classes to AQT identifiers (`Rx` $\rightarrow$ `"X"`, `Ry` $\rightarrow$ `"Y"`, `Rxx` $\rightarrow$ `"MS"`) [projectq/backends/_aqt/_aqt.py:149-161].
* **Result Formatting**: `_format_counts(samples, length)` rearranges raw measurement arrays into sorted histogram dictionaries using `_rearrange_result` [projectq/backends/_aqt/_aqt.py:30-38].

### HTTP Client Implementation

The `AQT` session class inherits from `requests.Session` in `projectq/backends/_aqt/_aqt_http_client.py:34-271`:
* `update_devices_list(verbose)`: Populates internal backend descriptions (`aqt_simulator`, `aqt_simulator_noise`, `aqt_device`) [projectq/backends/_aqt/_aqt_http_client.py:44-67].
* `authenticate(token)`: Updates session headers with `'Ocp-Apim-Subscription-Key'` and `'SDK': 'ProjectQ'` [projectq/backends/_aqt/_aqt_http_client.py:95-106].
* `run(info, device)`: Sends PUT requests to the device-specific URL endpoint (`sim/`, `sim/noise-model-1`, or `lint/`) with circuit data and repetition counts [projectq/backends/_aqt/_aqt_http_client.py:107-122].
* `get_result(device, execution_id)`: Polls execution status with timeout handling and SIGINT signal interception [projectq/backends/_aqt/_aqt_http_client.py:123-163].

### Diagram: AQT Code Entity Space
```mermaid
graph TD
    A["MainEngine"] --> B["AQTBackend"]
    B --> C["AQT"]
    C --> D["_API_URL"]
    
    sub8["projectq/backends/_aqt/_aqt.py"]
    sub9["projectq/backends/_aqt/_aqt_http_client.py"]
    
    style A fill:#fff,stroke:#000,stroke-width:1px
    style B fill:#fff,stroke:#000,stroke-width:1px
    style C fill:#fff,stroke:#000,stroke-width:1px
    style D fill:#fff,stroke:#000,stroke-width:1px
```
*Figure 2: Component architecture for AQT execution flow (`projectq/backends/_aqt/_aqt.py`, `projectq/backends/_aqt/_aqt_http_client.py`).*

Sources:
- `projectq/backends/_aqt/_aqt.py:41-164`
- `projectq/backends/_aqt/_aqt_http_client.py:34-122`

---

## 4. Error Handling and Shared Exceptions

Both cloud backends utilize common exception definitions located in `projectq/backends/_exceptions.py` to handle remote execution failures:
* `DeviceOfflineError`: Raised when a requested target device is inactive or unrecognized [projectq/backends/_ionq/_ionq_http_client.py:189, projectq/backends/_aqt/_aqt_http_client.py:154].
* `DeviceTooSmall`: Raised when the circuit requires more qubits than the target device supports [projectq/backends/_ionq/_ionq_http_client.py:146].
* `JobSubmissionError`: Raised if the API returns non-ready status codes or validation failures upon job creation [projectq/backends/_ionq/_ionq_http_client.py:128].
* `RequestTimeoutError`: Raised when job polling exceeds `num_retries` intervals [projectq/backends/_aqt/_aqt_http_client.py:162].

Sources:
- `projectq/backends/_ionq/_ionq_http_client.py:26-31`
- `projectq/backends/_aqt/_aqt_http_client.py:25`

---

# Page: AWS Braket and Azure Quantum Backends

# AWS Braket and Azure Quantum Backends

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/awsbraket.ipynb](examples/awsbraket.ipynb)
- [examples/azure-quantum.ipynb](examples/azure-quantum.ipynb)
- [projectq/backends/_awsbraket/__init__.py](projectq/backends/_awsbraket/__init__.py)
- [projectq/backends/_awsbraket/_awsbraket.py](projectq/backends/_awsbraket/_awsbraket.py)
- [projectq/backends/_awsbraket/_awsbraket_boto3_client.py](projectq/backends/_awsbraket/_awsbraket_boto3_client.py)
- [projectq/backends/_awsbraket/_awsbraket_boto3_client_test_fixtures.py](projectq/backends/_awsbraket/_awsbraket_boto3_client_test_fixtures.py)
- [projectq/backends/_awsbraket/_awsbraket_test.py](projectq/backends/_awsbraket/_awsbraket_test.py)
- [projectq/backends/_awsbraket/_awsbraket_test_fixtures.py](projectq/backends/_awsbraket/_awsbraket_test_fixtures.py)
- [projectq/backends/_azure/__init__.py](projectq/backends/_azure/__init__.py)
- [projectq/backends/_azure/_azure_quantum.py](projectq/backends/_azure/_azure_quantum.py)
- [projectq/backends/_azure/_azure_quantum_client.py](projectq/backends/_azure/_azure_quantum_client.py)
- [projectq/backends/_azure/_exceptions.py](projectq/backends/_azure/_exceptions.py)
- [projectq/backends/_azure/_utils.py](projectq/backends/_azure/_utils.py)

</details>



## Purpose and Scope
This section covers the technical implementation of cloud hardware backends in ProjectQ, specifically targeting the Amazon Web Services (AWS) Braket and Microsoft Azure Quantum platforms. These backends allow ProjectQ circuits to be translated into cloud-native intermediate representations (IR) or QASM, submitted through provider SDKs (`boto3` and `azure-quantum`), executed on simulators or QPUs (such as Rigetti and IonQ devices), and polled for execution results.

---

## 1. AWS Braket Backend Architecture and Client (`projectq.backends._awsbraket`)

The AWS Braket integration consists of the compiler engine `AWSBraketBackend` (`[projectq/backends/_awsbraket/_awsbraket.py:51-124]()`), the Boto3 management client `AWSBraket` (`[projectq/backends/_awsbraket/_awsbraket_boto3_client.py:34-163]()`), and wrapper initializers (`[projectq/backends/_awsbraket/__init__.py:1-31]()`).

### `AWSBraketBackend` Implementation
`AWSBraketBackend` inherits from `BasicEngine` (`[projectq/backends/_awsbraket/_awsbraket.py:51]()`). During initialization (`[projectq/backends/_awsbraket/_awsbraket.py:59-108]()`), it configures whether to use real hardware or the State Vector Simulator (`SV1`), sets up credentials, S3 storage buckets, and establishes a gate translation dictionary (`_gationary`) mapping ProjectQ gates (`XGate`, `YGate`, `ZGate`, `HGate`, `R`, `Rx`, `Ry`, `Rz`, `SGate`, `TGate`, `SwapGate`, `SqrtXGate`) to Braket IR action types (`[projectq/backends/_awsbraket/_awsbraket.py:110-123]()`).

The `is_available` method (`[projectq/backends/_awsbraket/_awsbraket.py:134-176]()`) enforces hardware-specific connectivity constraints and native gate support for targets such as `Aspen-8`, `IonQ Device`, and `SV1`.

```mermaid
graph TD
    subgraph "MainEngine & Compiler Pipeline"
        ME["MainEngine"] --> BE["AWSBraketBackend"]
    end
    subgraph "projectq/backends/_awsbraket"
        BE --> GAT["_gationary Map"]
        BE --> CH["_awsbraket_boto3_client.py"]
    end
    subgraph "AWS Ecosystem"
        CH --> BOTO["boto3.client('braket')"]
        BOTO --> S3["Amazon S3 Bucket"]
    end
    
    classDef default stroke:#333,fill:none;
```
*Diagram 1: AWS Braket backend compilation and submission flow.*  
Sources: `[projectq/backends/_awsbraket/_awsbraket.py:51-176](), [projectq/backends/_awsbraket/_awsbraket_boto3_client.py:34-138]()`

### Boto3 Client & Device Discovery
The `AWSBraket` client class (`[projectq/backends/_awsbraket/_awsbraket_boto3_client.py:34-36]`) manages authentication (`[projectq/backends/_awsbraket/_awsbraket_boto3_client.py:44-55]()`), S3 folder retrieval (`[projectq/backends/_awsbraket/_awsbraket_boto3_client.py:57-70]()`), and device discovery via `boto3` (`[projectq/backends/_awsbraket/_awsbraket_boto3_client.py:71-138]()`). It queries `search_devices` across AWS regions (`us-west-1`, `us-east-1`) to gather qubit counts (`nq`), coupling graphs, and hardware constraints.

Sources: `[projectq/backends/_awsbraket/_awsbraket_boto3_client.py:34-163]()`

---

## 2. Azure Quantum Backend Architecture and Client (`projectq.backends._azure`)

The Azure Quantum backend provides integration for IonQ and Quantinuum targets (`[projectq/backends/_azure/_azure_quantum.py:48-51]()`).

### `AzureQuantumBackend` Implementation
`AzureQuantumBackend` initializes a connection via the `Workspace` class from the `azure-quantum` SDK (`[projectq/backends/_azure/_azure_quantum.py:53-111]()`). It maps target names to specific providers:
- `IONQ_PROVIDER_ID` (`[projectq/backends/_azure/_azure_quantum.py:86-87]`)
- `QUANTINUUM_PROVIDER_ID` (`[projectq/backends/_azure/_azure_quantum.py:88-89]`)

If `use_hardware` is disabled, it routes execution to default simulators (`ionq.simulator` or `quantinuum.hqs-lt-s1-apival`) (`[projectq/backends/_azure/_azure_quantum.py:93-104]()`).

The `_store` method (`[projectq/backends/_azure/_azure_quantum.py:133-183]()`) intercepts incoming commands, filters meta-instructions (`AllocateQubitGate`, `DeallocateQubitGate`), tracks measurement targets via `LogicalQubitIDTag`, and translates gates into JSON (for IonQ) or OpenQASM (for Quantinuum).

```mermaid
graph TD
    subgraph "ProjectQ Runtime"
        AQB["AzureQuantumBackend"] --> STORE["_store(cmd)"]
    end
    subgraph "Translation Layer"
        STORE -->|IonQ Provider| JSON["to_json(cmd)"]
        STORE -->|Quantinuum Provider| QASM["to_qasm(cmd)"]
    end
    subgraph "Azure Client and SDK"
        JSON --> CLN["_azure_quantum_client.send"]
        QASM --> CLN
        CLN --> TGT["azure.quantum.target.Target"]
    end

    classDef default stroke:#333,fill:none;
```
*Diagram 2: Azure Quantum translation and target submission architecture.*  
Sources: `[projectq/backends/_azure/_azure_quantum.py:48-183](), [projectq/backends/_azure/_azure_quantum_client.py:32-70]()`

### Client Submission and Polling
The helper module `_azure_quantum_client.py` handles job submission and status polling (`[projectq/backends/_azure/_azure_quantum_client.py:20-96]()`). `send(...)` validates device availability (`[projectq/backends/_azure/_azure_quantum_client.py:56-57]()`), invokes `target.submit(...)` (`[projectq/backends/_azure/_azure_quantum_client.py:62]()`), and polls `_get_results(...)` with configurable retries and intervals (`[projectq/backends/_azure/_azure_quantum_client.py:20-30]()`).

Sources: `[projectq/backends/_azure/_azure_quantum.py:48-183](), [projectq/backends/_azure/_azure_quantum_client.py:20-96]()`

---

## 3. Common Exceptions and Error Handling

Cloud-backed execution engines rely on specialized exceptions when hardware is offline, job limits are exceeded, requests time out, or invalid targets are specified:
- `DeviceOfflineError` (`[projectq/backends/_exceptions.py]()` / `[projectq/backends/_azure/_azure_quantum_client.py:56-57]()`): Raised when the remote QPU status is not available.
- `RequestTimeoutError` (`[projectq/backends/_exceptions.py]()` / `[projectq/backends/_azure/_azure_quantum_client.py:26-29]()`): Raised when polling exceeds `num_retries * interval`.
- `AzureQuantumTargetNotFoundError` (`[projectq/backends/_azure/_exceptions.py:18-19]()`): Raised when an invalid target string is supplied to `AzureQuantumBackend`.

Sources: `[projectq/backends/_azure/_exceptions.py:18-19](), [projectq/backends/_azure/_azure_quantum_client.py:24-29]()`

---

## 4. Test Fixtures and Verification Suite

The test suite for cloud backends uses extensive pytest fixtures to mock network interactions, job statuses, and boto3 streaming bodies without needing active cloud credentials.
- `_awsbraket_test.py` (`[projectq/backends/_awsbraket/_awsbraket_test.py:1-226]()`) exercises gate availability rules across `Aspen-8`, `IonQ Device`, and `SV1`.
- `_awsbraket_test_fixtures.py` (`[projectq/backends/_awsbraket/_awsbraket_test_fixtures.py:1-222]()`) and `_awsbraket_boto3_client_test_fixtures.py` (`[projectq/backends/_awsbraket/_awsbraket_boto3_client_test_fixtures.py:1-221]()`) provide mock S3 objects, task ARNs (`arntask`), device capabilities JSON strings, and completion dictionaries.

Sources: `[projectq/backends/_awsbraket/_awsbraket_test.py:1-226](), [projectq/backends/_awsbraket/_awsbraket_test_fixtures.py:1-185](), [projectq/backends/_awsbraket/_awsbraket_boto3_client_test_fixtures.py:1-221]()`

---

# Page: Libraries (projectq.libs)

# Libraries (projectq.libs)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [projectq/libs/__init__.py](projectq/libs/__init__.py)

</details>



The `projectq.libs` package provides add-on libraries that extend the core capabilities of the ProjectQ framework [projectq/libs/__init__.py:15](). These libraries offer higher-level functionality such as quantum arithmetic circuits, logic synthesis integrations via RevKit, and utilities for data visualization and histogram plotting. 

As a parent page, this section outlines the architecture of these extension libraries at a high level. For detailed technical specifications, gate definitions, and algorithm implementations, refer to the designated child pages.

```mermaid
graph TD
    A["MainEngine"] --> B["projectq.libs"]
    B --> C["Quantum Math Library (#6.1)"]
    B --> D["RevKit Integration (#6.2)"]
    B --> E["Histogram Plotting Utilities"]
    
    C --> C1["AddConstant"]
    C --> C2["MultiplyByConstantModN"]
    
    D --> D1["ControlFunctionOracle"]
    D --> D2["PhaseOracle"]
    D --> D3["PermutationOracle"]
```
*Sources: [projectq/libs/__init__.py:1-15]()*

---

## Quantum Math Library

The quantum math library offers a suite of high-level arithmetic gates and circuits designed to operate directly on quantum registers (`Qureg`). These components enable complex arithmetic logic—such as modular multiplication, additions, and subtractions—to be embedded natively into quantum circuits through standard decomposition rules and meta-instructions.

Rather than implementing low-level gate networks manually, users can leverage arithmetic gates that automatically decompose into primitive operations compatible with target compiler engines and backends. For comprehensive documentation on specific math gates, arithmetic circuits, and their default decomposition rules, see [Quantum Math Library](#6.1).

Sources: [projectq/libs/__init__.py:15]()

---

## RevKit Integration

The RevKit integration library bridges ProjectQ with RevKit, a widely used toolkit for reversible logic synthesis. This module provides specialized oracle classes—including `ControlFunctionOracle`, `PhaseOracle`, and `PermutationOracle`—which allow complex Boolean functions and permutations to be synthesized and injected into quantum circuits as unitary operations or phase oracles.

These utilities facilitate the automatic generation of optimized quantum circuits for custom truth tables and logic functions. For details on oracle construction, mapping strategies, and RevKit-specific utilities, see [RevKit Integration](#6.2).

Sources: [projectq/libs/__init__.py:15]()

---

## Histogram Plotting and Visualization

In addition to arithmetic and synthesis tools, `projectq.libs` supports data visualization workflows. By interfacing with execution results (such as measurement counts and probability distributions from simulators or hardware backends), these utilities assist in generating histograms and graphical representations of quantum states.

These plotting helpers work alongside analysis backends to parse simulation outcomes and render execution statistics, providing quick feedback loops during algorithm development and debugging.

Sources: [projectq/libs/__init__.py:15]()

---

# Page: Quantum Math Library

# Quantum Math Library

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [projectq/libs/math/__init__.py](projectq/libs/math/__init__.py)
- [projectq/libs/math/_constantmath.py](projectq/libs/math/_constantmath.py)
- [projectq/libs/math/_constantmath_test.py](projectq/libs/math/_constantmath_test.py)
- [projectq/libs/math/_default_rules.py](projectq/libs/math/_default_rules.py)
- [projectq/libs/math/_gates.py](projectq/libs/math/_gates.py)
- [projectq/libs/math/_gates_math_test.py](projectq/libs/math/_gates_math_test.py)
- [projectq/libs/math/_gates_test.py](projectq/libs/math/_gates_test.py)
- [projectq/libs/math/_quantummath.py](projectq/libs/math/_quantummath.py)
- [projectq/libs/math/_quantummath_test.py](projectq/libs/math/_quantummath_test.py)
- [projectq/setups/decompositions/_gates_test.py](projectq/setups/decompositions/_gates_test.py)
- [projectq/tests/_factoring_test.py](projectq/tests/_factoring_test.py)

</details>



## Purpose and Scope

The Quantum Math Library (`projectq.libs.math`) provides a collection of quantum arithmetic circuits, high-level math gates, and decomposition rules. These components enable complex quantum algorithms such as Shor's integer factorization algorithm by offering efficient routines for constant additions, modular arithmetic, quantum-quantum additions, subtractions, multiplications, divisions, and comparisons. 

---

## 1. Math Gate Hierarchy and Classes

The library defines specialized mathematical operations inheriting from `BasicMathGate` [projectq/libs/math/_gates.py:17] (which in turn inherits from standard ProjectQ gate structures). Each gate class encodes the mathematical function it performs, allowing the compiler or simulator to emulate it efficiently or decompose it into primitive gates.

### Constant Arithmetic Gates
* **`AddConstant`**: Adds a classical integer constant `a` to a quantum register stored from low- to high-bit [projectq/libs/math/_gates.py:20-46]. Its inverse returns a `SubConstant` gate [projectq/libs/math/_gates.py:48-50].
* **`SubConstant`**: Subroutine returning an `AddConstant(-a)` operation [projectq/libs/math/_gates.py:65-79].
* **`AddConstantModN`**: Adds a constant `a` modulo `N` to a quantum register [projectq/libs/math/_gates.py:82-117]. Its inverse is `SubConstantModN` [projectq/libs/math/_gates.py:123-125].
* **`MultiplyByConstantModN`**: Multiplies a quantum register by a constant `a` modulo `N` [projectq/libs/math/_gates.py:164-201], requiring $\text{gcd}(a, N) = 1$.

### Quantum-Quantum Arithmetic Gates
* **`AddQuantum`**: Adds two quantum registers (`quint_a` and `quint_b`), optionally incorporating a carry qubit [projectq/libs/math/_gates_test.py:63-67, projectq/libs/math/_default_rules.py:167].
* **`SubtractQuantum`**: Subtracts one quantum register from another [projectq/libs/math/_gates_test.py:70-74].
* **`ComparatorQuantum`**: Compares two quantum registers and flips a target comparison qubit if `a > b` [projectq/libs/math/_gates_test.py:77-82].
* **`DivideQuantum` / `MultiplyQuantum`**: Division and multiplication operations between quantum registers [projectq/libs/math/_gates_test.py:84-95].

```mermaid
graph TD
    BMG["BasicMathGate"] --> AC["AddConstant"]
    BMG --> ACM["AddConstantModN"]
    BMG --> MCM["MultiplyByConstantModN"]
    BMG --> AQ["AddQuantumGate"]
    BMG --> SQ["SubtractQuantumGate"]
    BMG --> CQ["ComparatorQuantumGate"]
    BMG --> DQ["DivideQuantumGate"]
    BMG --> MQ["MultiplyQuantumGate"]
    AC -->|get_inverse| SC["SubConstant"]
    ACM -->|get_inverse| SCM["SubConstantModN"]
```
*Sources: [projectq/libs/math/_gates.py:17-208](), [projectq/libs/math/_gates_test.py:38-108]()*

---

## 2. Constant Arithmetic Circuits

The implementation of constant arithmetic circuits resides in `projectq.libs.math._constantmath` [projectq/libs/math/_constantmath.py:15]. These functions build low-level gate sequences using meta-instructions like `Compute`, `Uncompute`, and `Control` [projectq/libs/math/_constantmath.py:24].

### Draper Addition by Constant (`add_constant`)
Implements the Fourier-transform adder from quant-ph/0008033 [projectq/libs/math/_constantmath.py:30-47]. It applies a Quantum Fourier Transform (`QFT`) to the target quantum register (`quint`), rotates individual qubits conditionally based on the binary representation of the constant, and uncomputes the `QFT`.

### Modular Adder (`add_constant_modN`)
Implements Beauregard's modular adder (quant-ph/0205095) [projectq/libs/math/_constantmath.py:49-77]. It combines standard additions, subtractions of modulus `N`, ancilla allocation, and controlled operations.

### Modular Multiplication (`mul_by_constant_modN`)
Multiplies a quantum register by `a` modulo `N` via controlled modular additions and bit-shifts, followed by uncomputation using the modular inverse `inv_mod_N` [projectq/libs/math/_constantmath.py:79-113]. The auxiliary function `inv_mod_N` computes the modular multiplicative inverse via the extended Euclidean algorithm [projectq/libs/math/_constantmath.py:115-131].

```mermaid
graph TD
    A[NatLangSpace: "ConstantArithmeticRequest"] --> B[CodeEntity: projectq.libs.math._constantmath.add_constant]
    A --> C[CodeEntity: projectq.libs.math._constantmath.add_constant_modN]
    A --> D[CodeEntity: projectq.libs.math._constantmath.mul_by_constant_modN]
    B --> E[CodeEntity: projectq.ops.QFT]
    C --> F[CodeEntity: projectq.libs.math._gates.AddConstant]
    D --> G[CodeEntity: projectq.libs.math._constantmath.inv_mod_N]
```
*Sources: [projectq/libs/math/_constantmath.py:30-130]()*

---

## 3. Quantum-Quantum Arithmetic Circuits

Quantum-quantum routines in `projectq.libs.math._quantummath` [projectq/libs/math/_quantummath.py:15] handle multi-register quantum operations.

* **`add_quantum`**: Implements ripple-carry quantum addition without ancillae (or with a single carry qubit) [projectq/libs/math/_quantummath.py:23-84] based on `https://arxiv.org/pdf/0910.2530.pdf`.
* **`subtract_quantum`**: Performs quantum subtraction by combining bitwise complementation (`All(X)`) with the quantum adder circuit [projectq/libs/math/_quantummath.py:85-144].
* **`comparator`**: Computes whether `a > b` by writing the high bit of `b - a` to a comparator qubit `comp` using partial addition/uncomputation phases [projectq/libs/math/_quantummath.py:169-211].

```mermaid
graph TD
    QQReq["Quantum-Quantum Arithmetic"] --> AQ["add_quantum"]
    QQReq --> SQ["subtract_quantum"]
    QQReq --> CMP["comparator"]
    QQReq --> INV["inverse_add_quantum_carry"]
    AQ -->|RippleCarry| CNOTOp["CNOT & Control X"]
    SQ -->|BitwiseComplement| XOp["All(X) & CNOT"]
    CMP -->|HighBitExtraction| CompOp["comparator qubit computation"]
```
*Sources: [projectq/libs/math/_quantummath.py:23-211]()*

---

## 4. Decomposition Rules and Rule Sets

To translate high-level mathematical operations into backend-compatible primitive gates (like CNOT, Rz, H), `projectq.libs.math._default_rules` defines a collection of decomposition rules [projectq/libs/math/_default_rules.py:15]. 

The `all_defined_decomposition_rules` list registers mappings from math gate instances to replacement functions [projectq/libs/math/_default_rules.py:163-175]:

| High-Level Gate / Class | Replacement Handler | Underlying Circuit Implementation |
| :--- | :--- | :--- |
| `AddConstant` | `_replace_addconstant` [projectq/libs/math/_default_rules.py:48] | `add_constant` [projectq/libs/math/_constantmath.py:30] |
| `AddConstantModN` | `_replace_addconstmodN` [projectq/libs/math/_default_rules.py:57] | `add_constant_modN` [projectq/libs/math/_constantmath.py:50] |
| `MultiplyByConstantModN` | `_replace_multiplybyconstantmodN` [projectq/libs/math/_default_rules.py:67] | `mul_by_constant_modN` [projectq/libs/math/_constantmath.py:81] |
| `AddQuantum` | `_replace_addquantum` [projectq/libs/math/_default_rules.py:77] | `add_quantum` / `quantum_conditional_add` [projectq/libs/math/_quantummath.py:23] |
| `ComparatorQuantum` | `_replace_comparator` [projectq/libs/math/_default_rules.py:113] | `comparator` [projectq/libs/math/_quantummath.py:169] |

```mermaid
graph TD
    RuleSetEngine[projectq.cengines.DecompositionRuleSet] -->|Contains| AutoReplacer[projectq.cengines.AutoReplacer]
    AutoReplacer -->|Matches| Rule[DecompositionRule]
    Rule -->|TargetGate| AC[AddConstant]
    Rule -->|Handler| Handler[_replace_addconstant]
    Handler -->|Invokes| Func[projectq.libs.math._constantmath.add_constant]
```
*Sources: [projectq/libs/math/_default_rules.py:48-175]()*

---

## 5. Integration and Emulation Flow

When executing code containing math gates within a `MainEngine` pipeline, users can choose between two modes:
1. **Emulation Mode**: By default, `BasicMathGate` defines a lambda function mapping integer states [projectq/libs/math/_gates.py:45], enabling state-vector simulators to evaluate math gates directly without decomposing them into primitives.
2. **Decomposition Mode**: Inserting `AutoReplacer(DecompositionRuleSet(modules=[projectq.libs.math, ...]))` into the engine list intercepts math gate commands and unfolds them into primitive quantum circuits [projectq/libs/math/_constantmath_test.py:44-52].

```mermaid
graph TD
    Cmd[Command: AddConstant(3) | qureg] --> Engine[MainEngine]
    Engine --> Replacer[AutoReplacer]
    Replacer --> Check{DecompositionRuleSet?}
    Check -->|Yes| RuleMatch[_replace_addconstant]
    RuleMatch --> LowLevel[Primitive Gates: QFT, R, CNOT]
    Check -->|No| Emulate[Simulator Emulation via BasicMathGate lambda]
```
*Sources: [projectq/libs/math/_constantmath_test.py:44-52](), [projectq/libs/math/_default_rules.py:48-55]() *

---

# Page: RevKit Integration

# RevKit Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/hws4.py](examples/hws4.py)
- [examples/hws6.py](examples/hws6.py)
- [projectq/libs/revkit/__init__.py](projectq/libs/revkit/__init__.py)
- [projectq/libs/revkit/_control_function.py](projectq/libs/revkit/_control_function.py)
- [projectq/libs/revkit/_permutation.py](projectq/libs/revkit/_permutation.py)
- [projectq/libs/revkit/_permutation_test.py](projectq/libs/revkit/_permutation_test.py)
- [projectq/libs/revkit/_phase.py](projectq/libs/revkit/_phase.py)
- [projectq/libs/revkit/_phase_test.py](projectq/libs/revkit/_phase_test.py)
- [projectq/libs/revkit/_utils.py](projectq/libs/revkit/_utils.py)

</details>



## Purpose and Scope

The `projectq.libs.revkit` package provides integration with RevKit, a design automation toolkit for reversible circuits. This integration allows quantum algorithms in ProjectQ to automatically synthesize and execute complex oracles, phase functions, and data permutations from high-level specifications (such as truth tables, integer representations, Python functions via `dormouse`, or explicit permutation arrays) using RevKit synthesis engines (`revkit.esopbs`, `revkit.esopps`, `revkit.tbs`, `revkit.dbs`) [projectq/libs/revkit/__init__.py:1-19](), [projectq/libs/revkit/_control_function.py:23-41](), [projectq/libs/revkit/_phase.py:22-41](), [projectq/libs/revkit._permutation.py:22-34]().

---

## 1. RevKit Module Structure and Components

The module exports three primary oracle classes and an execution helper utility [projectq/libs/revkit/__init__.py:15-19]():

```
projectq/libs/revkit/
├── __init__.py                # Package exports
├── _control_function.py       # ControlFunctionOracle implementation
├── _phase.py                  # PhaseOracle implementation
├── _permutation.py            # PermutationOracle implementation
└── _utils.py                  # _exec execution helper
```

### Natural Language Space to Code Entity Space

The following diagram bridges high-level reversible synthesis concepts (Natural Language Space) to their corresponding Python classes and functions in the codebase (Code Entity Space).

```mermaid
graph TD
    subgraph NaturalLanguageSpace["Natural Language Space"]
        CF["Arbitrary Control Function / Truth Table"]
        PO["Phase Inversion Oracle"]
        Perm["Qubit Permutation Mapping"]
        GenExec["Generated Python Code Execution"]
    end

    subgraph CodeEntitySpace["Code Entity Space"]
        CFO["ControlFunctionOracle <br> projectq/libs/revkit/_control_function.py:23-41"]
        PhO["PhaseOracle <br> projectq/libs/revkit/_phase.py:22-41"]
        PerO["PermutationOracle <br> projectq/libs/revkit/_permutation.py:22-34"]
        ExecUtil["_exec(code, qs) <br> projectq/libs/revkit/_utils.py:22-32"]
    end

    CF --> CFO
    PO --> PhO
    Perm --> PerO
    GenExec --> ExecUtil
```
*Sources: [projectq/libs/revkit/__init__.py:15-19](), [projectq/libs/revkit/_control_function.py:23-41](), [projectq/libs/revkit/_phase.py:22-41](), [projectq/libs/revkit/_permutation.py:22-34](), [projectq/libs/revkit/_utils.py:22-32]()*

---

## 2. Control Function Oracles (`ControlFunctionOracle`)

`ControlFunctionOracle` synthesizes a negation (NOT gate) controlled by an arbitrary Boolean function [projectq/libs/revkit/_control_function.py:23-41]().

### Implementation Details
* **Inputs**: Accepts an integer truth table representation (e.g., `0b11101000` or `0xe8`) or a Python function translated via `dormouse` [projectq/libs/revkit/_control_function.py:43-69]().
* **Keyword Arguments**: `synth` specifies the RevKit synthesis command (default: `revkit.esopbs`) [projectq/libs/revkit/_control_function.py:50-55]().
* **Application (`__or__`)**: 
  1. Flattens input qubits into a list `qs` [projectq/libs/revkit/_control_function.py:93-97]().
  2. Validates truth table size against control qubits [projectq/libs/revkit/_control_function.py:100-101]().
  3. Loads truth table into RevKit via `revkit.tt` [projectq/libs/revkit/_control_function.py:104-105]().
  4. Invokes the synthesis function (`self.kwargs.get("synth", revkit.esopbs)()`) [projectq/libs/revkit/_control_function.py:108]().
  5. Verifies circuit signature and executes generated ProjectQ instructions via `_exec` [projectq/libs/revkit/_control_function.py:111-115]().

```python
# Example usage:
ControlFunctionOracle(0x8E) | ([a, b, c], d)
```
*Sources: [projectq/libs/revkit/_control_function.py:23-122]()*

---

## 3. Phase Oracles (`PhaseOracle`)

`PhaseOracle` constructs a phase circuit from a Boolean function, inverting the phase of all computational basis states where the function evaluates to `1` [projectq/libs/revkit/_phase.py:22-41]().

### Implementation Details
* **Inputs**: Integer truth table or Python function processed via `dormouse` [projectq/libs/revkit/_phase.py:43-68]().
* **Keyword Arguments**: `synth` specifies the phase synthesis command (default: `revkit.esopps`) [projectq/libs/revkit/_phase.py:50-54]().
* **Application (`__or__`)**:
  1. Converts input qubits into a flat list `qs` [projectq/libs/revkit/_phase.py:89-93]().
  2. Sets truth table using `revkit.tt` [projectq/libs/revkit/_phase.py:99-101]().
  3. Synthesizes phase circuit using `revkit.esopps` [projectq/libs/revkit/_phase.py:103-104]().
  4. Translates the circuit to ProjectQ via `revkit.to_projectq(mct=True)` and executes it using `_exec` [projectq/libs/revkit/_phase.py:106-111]().

```python
# Example usage:
PhaseOracle(0x8E) | (a, b, c)
```
*Sources: [projectq/libs/revkit/_phase.py:22-118]()*

---

## 4. Permutation Oracles (`PermutationOracle`)

`PermutationOracle` realizes an arbitrary permutation over $2^q$ elements using reversible logic synthesis [projectq/libs/revkit/_permutation.py:22-34]().

### Implementation Details
* **Inputs**: A `list<int>` representing the permutation mapping starting from `0` [projectq/libs/revkit/_permutation.py:36-48]().
* **Keyword Arguments**: `synth` specifies the reversible truth table synthesis command (default: `revkit.tbs`, or `revkit.dbs`) [projectq/libs/revkit/_permutation.py:43-47]().
* **Application (`__or__`)**:
  1. Validates that permutation indices are consecutive, start from `0`, and contain no duplicates [projectq/libs/revkit/_permutation.py:87-92]().
  2. Formats permutation string and invokes `revkit.perm(...)` [projectq/libs/revkit/_permutation.py:78-79]().
  3. Synthesizes circuit via `synth` command [projectq/libs/revkit/_permutation.py:81-82]().
  4. Executes generated ProjectQ statements via `_exec` [projectq/libs/revkit/_permutation.py:84-85]().

```python
# Example usage:
PermutationOracle([0, 2, 1, 3]) | (a, b)
```
*Sources: [projectq/libs/revkit/_permutation.py:22-92]()*

---

## 5. Execution Utilities and Data Flow

The integration bridges RevKit's Python bindings and ProjectQ's execution engine through `_exec` [projectq/libs/revkit/_utils.py:22-32]().

```python
def _exec(code, qs):
    from projectq.ops import All, C, X, Z
    exec(code)
```
*Sources: [projectq/libs/revkit/_utils.py:22-32]()*

### Data Flow Pipeline

The following sequence diagram illustrates the data flow from an oracle instantiation to execution on ProjectQ engine lists.

```mermaid
sequenceDiagram
        participant User as "User Code"
        participant Oracle as "ControlFunctionOracle / PhaseOracle / PermutationOracle"
        participant RevKit as "revkit Python Module"
        participant Utils as "_exec (projectq/libs/revkit/_utils.py)"
        participant Eng as "MainEngine / Backend"

        User->>Oracle: "Oracle(func_or_perm) | qubits"
        Oracle->>RevKit: "revkit.tt() / revkit.perm()"
        RevKit-->>Oracle: "Truth Table / Permutation Registered"
        Oracle->>RevKit: "synth() (e.g. revkit.esopbs / revkit.tbs)"
        RevKit-->>Oracle: "revkit.to_projectq(mct=True)"
        Oracle->>Utils: "_exec(code, qs)"
        Utils->>Eng: "Execute ProjectQ Gates (X, C, Z, etc.)"
```
*Sources: [projectq/libs/revkit/_control_function.py:74-116](), [projectq/libs/revkit/_phase.py:73-112](), [projectq/libs/revkit/_permutation.py:54-86](), [projectq/libs/revkit/_utils.py:22-32]()*

---

# Page: Build, CI and Release Engineering

# Build, CI and Release Engineering

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.github/workflows/format.yml](.github/workflows/format.yml)
- [.github/workflows/pull_request.yml](.github/workflows/pull_request.yml)
- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [docs/tutorials.rst](docs/tutorials.rst)
- [pyproject.toml](pyproject.toml)
- [setup.cfg](setup.cfg)
- [setup.py](setup.py)

</details>



## Purpose and Scope

This page serves as the parent overview for ProjectQ's build infrastructure, packaging configuration, continuous integration (CI) pipelines, code quality tooling, release automation, and documentation generation. ProjectQ combines a Python eDSL and high-performance C++ simulator extensions [docs/tutorials.rst:32-37](), requiring a robust build system and automated testing framework across multiple operating systems and compiler toolchains [.github/workflows/ci.yml:20-34]().

For detailed technical guides, implementation specifics, and configuration files, refer to the child pages:
- [Build System and Packaging](#7.1) — Setup script compilation, pybind11 integration, OpenMP/SIMD detection, and pyproject configuration.
- [Continuous Integration and Code Quality](#7.2) — GitHub Actions matrix workflows, static analysis, formatting checks, pre-commit hooks, and coverage reporting.
- [Release Process and Changelog](#7.3) — Git-flow branching, `cibuildwheel` automation, PyPI publication, and changelog enforcement.
- [Documentation Generation](#7.4) — Sphinx configuration, package description generation, and ReadTheDocs hosting.

---

## 1. Build System and Packaging Overview

ProjectQ's build and packaging logic is rooted in `setup.py` [setup.py:38-54]() and modern Python packaging standards defined in `pyproject.toml` [pyproject.toml:1-10](). The build system manages compiling C++ simulation extensions via pybind11 [setup.py:162-179](), detecting compiler capabilities, and handling optional features (such as `braket`, `azure-quantum`, `revkit`, and `test` dependencies) [pyproject.toml:44-70]().

```mermaid
graph TD
    A["pyproject.toml"] -->|Defines metadata & deps| B["setup.py"]
    B -->|Pybind11Include| C["C++ Simulator Extension"]
    B -->|gen_reqfile command| D["requirements.txt"]
    
    subgraph "Code Entity Space"
        A
        B
        C
        D
    end
    
    style A fill:#none,stroke:#333,stroke-width:2px
    style B fill:#none,stroke:#333,stroke-width:2px
    style C fill:#none,stroke:#333,stroke-width:2px
    style D fill:#none,stroke:#333,stroke-width:2px
```

*Figure 1: Relationship between project configuration, setup execution, and extension compilation.*

For detailed information on custom build steps, platform-specific compilation flags, and requirement file generation, see [Build System and Packaging](#7.1).

**Sources:**
- `setup.py` [setup.py:38-179]()
- `pyproject.toml` [pyproject.toml:1-70]()
- `docs/tutorials.rst` [docs/tutorials.rst:32-50]()

---

## 2. Continuous Integration and Code Quality

ProjectQ enforces rigorous automated testing and formatting standards using GitHub Actions workflows and local pre-commit hooks [.pre-commit-config.yaml:1-126](). The CI suite covers multi-platform testing across Linux, macOS, and Windows with multiple Python versions [.github/workflows/ci.yml:20-34](), alongside dedicated static analysis and style checks [.github/workflows/format.yml:20-28]().

```mermaid
graph TD
    PR["Pull Request / Push"] --> CI["ci.yml (Matrix Jobs)"]
    PR --> Format["format.yml (Clang-Tidy)"]
    PR --> Changelog["pull_request.yml (Changelog Enforcer)"]
    
    CI --> Test["Pytest & Coveralls"]
    Format --> Lint["setup.py clang_tidy"]
    Changelog --> Check["CHANGELOG.md verification"]
    
    subgraph "Code Entity Space"
        CI
        Format
        Changelog
    end

    style PR fill:#none,stroke:#333,stroke-width:2px
    style CI fill:#none,stroke:#333,stroke-width:2px
    style Format fill:#none,stroke:#333,stroke-width:2px
    style Changelog fill:#none,stroke:#333,stroke-width:2px
```

*Figure 2: Overview of automated CI validation steps on pull requests and pushes.*

Key quality assurance mechanisms include:
- **Matrix Testing**: Validates Python versions 3.8 through 3.12 across Linux, macOS, and Windows [.github/workflows/ci.yml:20-31]().
- **Clang-Tidy Checks**: Statically analyzes C++ sources under containerized Clang environments [.github/workflows/format.yml:20-28]().
- **Changelog Enforcement**: Verifies that every pull request updates `CHANGELOG.md` unless explicitly exempted [.github/workflows/pull_request.yml:10-21]().
- **Pre-commit Hooks**: Enforces formatting (`black`, `isort`), style (`flake8`, `pylint`), and docstring conventions locally [.pre-commit-config.yaml:47-121]().

For detailed configuration parameters, matrix setups, and linter rules, see [Continuous Integration and Code Quality](#7.2).

**Sources:**
- `.github/workflows/ci.yml` [.github/workflows/ci.yml:1-111]()
- `.github/workflows/format.yml` [.github/workflows/format.yml:1-41]()
- `.github/workflows/pull_request.yml` [.github/workflows/pull_request.yml:1-21]()
- `.pre-commit-config.yaml` [.pre-commit-config.yaml:1-126]()

---

## 3. Release Process and Changelog Automation

Release engineering in ProjectQ relies on `cibuildwheel` for cross-platform binary wheel generation [pyproject.toml:190-207](), setuptools_scm for automated versioning [pyproject.toml:184-189](), and git-flow branching strategies. Releases are triggered upon pushing version tags (e.g., `v*`) or dispatching release workflows.

| Task | Tool / Mechanism | Configuration Source |
| :--- | :--- | :--- |
| Version Management | `setuptools_scm` | `pyproject.toml` [pyproject.toml:184-189]() |
| Wheel Building | `cibuildwheel` | `pyproject.toml` [pyproject.toml:190-207]() |
| Changelog Check | `dangoslen/changelog-enforcer` | `.github/workflows/pull_request.yml` [.github/workflows/pull_request.yml:17-21]() |

For detailed steps on staging releases, publishing to PyPI, and synchronizing development branches, see [Release Process and Changelog](#7.3).

**Sources:**
- `pyproject.toml` [pyproject.toml:184-207]()
- `.github/workflows/pull_request.yml` [.github/workflows/pull_request.yml:1-21]()

---

## 4. Documentation Generation

ProjectQ builds its documentation using Sphinx [pyproject.toml:67-70]() combined with ReadTheDocs integration. Source documents (such as `docs/tutorials.rst` [docs/tutorials.rst:1-300]()) utilize custom package description scripts to extract docstrings and generate API references automatically.

For instructions on configuring Sphinx extensions, building documentation locally, and hosting settings, see [Documentation Generation](#7.4).

**Sources:**
- `pyproject.toml` [pyproject.toml:67-70]()
- `docs/tutorials.rst` [docs/tutorials.rst:1-300]()

---

# Page: Build System and Packaging

# Build System and Packaging

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [LICENSE](LICENSE)
- [docs/tutorials.rst](docs/tutorials.rst)
- [pyproject.toml](pyproject.toml)
- [setup.cfg](setup.cfg)
- [setup.py](setup.py)

</details>



This page details the build system and packaging mechanisms used in ProjectQ. It covers the `setup.py` script, its integration with `pybind11` for C++ extensions, detection of OpenMP and SIMD intrinsics, the `pyproject.toml` configuration, `ClangTidy` for code quality, and the `gen_reqfile` command for dependency management.

## `setup.py` and C++ Extensions

The `setup.py` script is the core of ProjectQ's build and packaging process. It handles the compilation of C++ extensions, specifically the high-performance quantum simulator. The script is designed to be robust, attempting to build the C++ simulator and falling back to a pure Python implementation if compilation fails [docs/tutorials.rst:35-39]().

The build process leverages `setuptools` and `pybind11` to create Python bindings for the C++ code. The `BuildExt` class, which inherits from `setuptools.command.build_ext.build_ext`, is customized to manage the compilation of these extensions [setup.py:53-54, 200-201]().

### Pybind11 Integration

`pybind11` is used to expose C++ functions and classes to Python. The `Pybind11Include` helper class [setup.py:162-179]() ensures that `pybind11`'s include path is correctly identified during compilation. This class postpones the import of `pybind11` until it's actually needed, preventing issues if `pybind11` isn't yet installed [setup.py:166-168]().

### OpenMP and Intrinsics Detection

The `BuildExt` class includes sophisticated logic to detect and utilize compiler features like OpenMP and SIMD intrinsics (AVX, SSE) for performance optimization.

#### OpenMP Detection

The `_detect_openmp()` method [setup.py:390-419]() attempts to compile a small C++ program that uses OpenMP pragmas. If compilation and linking are successful, OpenMP support is enabled, and the `-fopenmp` flag (or equivalent for other compilers) is added to the compiler and linker arguments [setup.py:409-410, 416-417](). This allows the C++ simulator to utilize multi-threading for faster execution.

#### SIMD Intrinsics Detection

The build system also tries to detect available SIMD instruction sets (AVX2, SSE2, SSE3, SSE4_1, SSE4_2) and compile the C++ simulator with appropriate optimizations. The `_detect_intrinsics()` method [setup.py:421-470]() compiles test programs for each intrinsic set. If a test program compiles and runs successfully, the corresponding compiler flag (e.g., `-mavx2`) is added [setup.py:460-461](). By default, the build attempts to compile with `-march=native` to optimize for the host CPU architecture [setup.py:450](), but this can be disabled by setting the `PROJECTQ_DISABLE_ARCH_NATIVE` environment variable [pyproject.toml:196]().

### Build Process Flow

The `BuildExt` class overrides the `build_extension` method [setup.py:200-201]() to manage the compilation of each extension.

```mermaid
graph TD
    A[Start build_extension] --> B{Check if C++ extension is disabled?};
    B -- Yes --> C[Skip C++ extension build];
    B -- No --> D[Initialize compiler and linker flags];
    D --> E{Detect OpenMP support};
    E -- OpenMP detected --> F[Add OpenMP flags];
    E -- No OpenMP --> G[No OpenMP flags];
    F --> H{Detect SIMD intrinsics};
    G --> H;
    H -- Intrinsics detected --> I[Add intrinsics flags];
    H -- No intrinsics --> J[No intrinsics flags];
    I --> K[Compile C++ extension];
    J --> K;
    K --> L[Link C++ extension];
    L --> M[End build_extension];
    C --> M;
```
**Diagram: C++ Extension Build Process**

Sources:
* [setup.py:200-201]()
* [setup.py:390-419]()
* [setup.py:421-470]()
* [setup.py:409-410]()
* [setup.py:416-417]()
* [setup.py:450]()
* [pyproject.toml:196]()

### Fallback Mechanism

If the C++ extension compilation fails for any reason, the `BuildExt` class catches the `CompileError` or `LinkError` and prints a warning message, indicating that the pure Python simulator will be used instead [setup.py:260-267](). This ensures that ProjectQ can still be installed and used even if the C++ compiler setup is problematic. Users can also explicitly disable the C++ extension build by setting the `PROJECTQ_DISABLE_CEXT` environment variable [docs/tutorials.rst:40-41]().

## `pyproject.toml` Configuration

The `pyproject.toml` file defines the build system requirements and project metadata, adhering to PEP 517 and PEP 621 standards.

### Build System Requirements

The `[build-system]` table specifies the backend and its requirements:
* `requires`: Lists packages needed to build the project, including `setuptools`, `wheel`, `pybind11`, and `setuptools_scm` [pyproject.toml:2-7]().
* `build-backend`: Specifies `setuptools.build_meta` as the build backend [pyproject.toml:8]().

### Project Metadata

The `[project]` table contains essential project information:
* `name`: `projectq` [pyproject.toml:11]()
* `authors`: ProjectQ team [pyproject.toml:12-13]()
* `description`: A brief overview of the project [pyproject.toml:15]()
* `requires-python`: Minimum Python version, `3.8` or higher [pyproject.toml:16]()
* `license`: Apache License Version 2.0 [pyproject.toml:17]()
* `readme`: Points to `README.rst` [pyproject.toml:18]()
* `classifiers`: Standard PyPI classifiers [pyproject.toml:19-27]()
* `dynamic`: Specifies that the `version` is dynamically determined (by `setuptools_scm`) [pyproject.toml:29]()
* `dependencies`: Core runtime dependencies like `matplotlib`, `networkx`, `numpy`, `requests`, and `scipy` [pyproject.toml:31-36]()

### Optional Dependencies

The `[project.optional-dependencies]` table defines extra feature sets that can be installed. For example:
* `azure-quantum`: Requires `azure-quantum` [pyproject.toml:46-48]()
* `braket`: Requires `boto3` [pyproject.toml:50-52]()
* `revkit`: Requires `revkit` and `dormouse` [pyproject.toml:54-57]()
* `test`: Includes testing utilities like `pytest` and `mock` [pyproject.toml:59-65]()
* `docs`: For building documentation, requiring `sphinx` and `sphinx_rtd_theme` [pyproject.toml:67-70]()

### Tool-Specific Configurations

`pyproject.toml` also includes configurations for various development tools:
* `[tool.black]`: Black code formatter settings, including `line-length` and `target-version` [pyproject.toml:74-78]().
* `[tool.check-manifest]`: Specifies files to ignore during manifest checks [pyproject.toml:81-108]().
* `[tool.coverage]`: Coverage reporting settings [pyproject.toml:112-117]().
* `[tool.pylint]`: Pylint configuration, including ignored patterns, good names, and disabled messages [pyproject.toml:120-166]().
* `[tool.pytest.ini_options]`: Pytest configuration, such as `minversion` and `testpaths` [pyproject.toml:169-174]().
* `[tool.doc8]`: Doc8 documentation style checker settings [pyproject.toml:176-179]().
* `[tool.isort]`: Isort import sorter profile [pyproject.toml:181-182]().
* `[tool.setuptools_scm]`: Configuration for `setuptools_scm` to manage versioning [pyproject.toml:184-188]().
* `[tool.cibuildwheel]`: Settings for `cibuildwheel` to build wheels for various platforms, including environment variables and pre/post-test commands [pyproject.toml:190-207]().

Sources:
* [pyproject.toml:2-7]()
* [pyproject.toml:8]()
* [pyproject.toml:11]()
* [pyproject.toml:12-13]()
* [pyproject.toml:15]()
* [pyproject.toml:16]()
* [pyproject.toml:17]()
* [pyproject.toml:18]()
* [pyproject.toml:19-27]()
* [pyproject.toml:29]()
* [pyproject.toml:31-36]()
* [pyproject.toml:46-48]()
* [pyproject.toml:50-52]()
* [pyproject.toml:54-57]()
* [pyproject.toml:59-65]()
* [pyproject.toml:67-70]()
* [pyproject.toml:74-78]()
* [pyproject.toml:81-108]()
* [pyproject.toml:112-117]()
* [pyproject.toml:120-166]()
* [pyproject.toml:169-174]()
* [pyproject.toml:176-179]()
* [pyproject.toml:181-182]()
* [pyproject.toml:184-188]()
* [pyproject.toml:190-207]()

## `gen_reqfile` Command

The `setup.py` script defines a custom `gen_reqfile` command [setup.py:700-701]() that generates `requirements.txt` and `requirements_tests.txt` files based on the dependencies specified in `pyproject.toml`. This command is useful for development and CI environments to ensure consistent dependency installations.

The `gen_reqfile` command reads the `[project.dependencies]` and `[project.optional-dependencies]` sections from `pyproject.toml` [setup.py:710-711, 713-714](). It then writes these dependencies to the respective requirement files [setup.py:720-721, 724-725]().

```mermaid
graph TD
    A[Start gen_reqfile command] --> B[Parse pyproject.toml];
    B --> C[Extract core dependencies];
    B --> D[Extract test optional dependencies];
    C --> E[Write core dependencies to requirements.txt];
    D --> F[Write test dependencies to requirements_tests.txt];
    E --> G[End gen_reqfile];
    F --> G;
```
**Diagram: `gen_reqfile` Process**

Sources:
* [setup.py:700-701]()
* [setup.py:710-711]()
* [setup.py:713-714]()
* [setup.py:720-721]()
* [setup.py:724-725]()

## ClangTidy Integration

`ClangTidy` is a C++ linter and static analysis tool used to enforce coding standards and detect potential issues in the C++ codebase. While not directly part of `setup.py`, its configuration is typically managed through `.clang-format` and integrated into the CI/CD pipeline (e.g., via `format.yml` as mentioned in the table of contents). The `setup.py` script does not directly invoke `ClangTidy`, but its presence in the development workflow ensures code quality for the C++ extensions.

Sources:
* [pyproject.toml:101]() (mentions `.clang-format` in `check-manifest` ignore list)

## Pre-commit Hooks

ProjectQ utilizes `pre-commit` hooks to automate code quality checks before commits are made. The `.pre-commit-config.yaml` file defines a series of hooks that run various linters and formatters.

Key hooks include:
*   `check-added-large-files`, `check-ast`, `check-builtin-literals`, `check-case-conflict`, `check-merge-conflict`, `check-symlinks`, `check-toml`, `check-yaml`, `debug-statements`, `end-of-file-fixer`, `mixed-line-ending`, `trailing-whitespace`: General file and syntax checks [.pre-commit-config.yaml:28-39]().
*   `remove-tabs`: Ensures consistent use of spaces over tabs [.pre-commit-config.yaml:45-46]().
*   `pydocstyle`: Checks Python docstring conventions [.pre-commit-config.yaml:48-53]().
*   `doc8`: Checks reStructuredText documentation style [.pre-commit-config.yaml:55-60]().
*   `codespell`: Catches common spelling errors [.pre-commit-config.yaml:62-67]().
*   `yamllint`: Lints YAML files [.pre-commit-config.yaml:69-72]().
*   `pyupgrade`: Automatically upgrades Python syntax [.pre-commit-config.yaml:74-79]().
*   `isort`: Sorts Python imports [.pre-commit-config.yaml:81-85]().
*   `black`: Formats Python code [.pre-commit-config.yaml:87-91]().
*   `blacken-docs`: Formats code blocks within documentation [.pre-commit-config.yaml:93-98]().
*   `flake8`: A comprehensive Python linter [.pre-commit-config.yaml:100-114]().
*   `pylint`: Another Python linter with more extensive checks [.pre-commit-config.yaml:116-121]().
*   `check-manifest`: Verifies that all necessary files are included in the package manifest [.pre-commit-config.yaml:123-126]().

These hooks ensure that code committed to the repository adheres to ProjectQ's style guides and quality standards.

Sources:
* [.pre-commit-config.yaml:28-39]()
* [.pre-commit-config.yaml:45-46]()
* [.pre-commit-config.yaml:48-53]()
* [.pre-commit-config.yaml:55-60]()
* [.pre-commit-config.yaml:62-67]()
* [.pre-commit-config.yaml:69-72]()
* [.pre-commit-config.yaml:74-79]()
* [.pre-commit-config.yaml:81-85]()
* [.pre-commit-config.yaml:87-91]()
* [.pre-commit-config.yaml:93-98]()
* [.pre-commit-config.yaml:100-114]()
* [.pre-commit-config.yaml:116-121]()
* [.pre-commit-config.yaml:123-126]()

---

# Page: Continuous Integration and Code Quality

# Continuous Integration and Code Quality

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.codespell.allow](.codespell.allow)
- [.coveralls.yml](.coveralls.yml)
- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.github/workflows/format.yml](.github/workflows/format.yml)
- [.github/workflows/pull_request.yml](.github/workflows/pull_request.yml)
- [.readthedocs.yaml](.readthedocs.yaml)
- [.yamllint](.yamllint)

</details>



The Continuous Integration (CI) and code quality infrastructure for ProjectQ ensures cross-platform compatibility, rigorous testing across multiple Python versions and C++ compilers, automated static analysis via Clang-Tidy, code coverage tracking, and pull request validations. This page documents the underlying workflow definitions, matrix strategies, test runners, and auxiliary quality tools.

---

## 1. Continuous Integration Workflows (`ci.yml`)

The primary CI pipeline is defined in `[.github/workflows/ci.yml]()`. It triggers on pushes, pull requests, merge groups, and workflow dispatches [.github/workflows/ci.yml:3-14](). The pipeline is structured around concurrent jobs that test core compilation, Python extensions, and unit tests.

### The Standard Matrix Job
The `standard` job evaluates the framework across an extensive matrix of operating systems (`ubuntu-latest`, `windows-latest`, `macos-latest`) and Python versions (`3.8` through `3.12`) `[.github/workflows/ci.yml:20-31]()`. 

Key steps executed within this matrix include:
1. **Repository Checkouts & SCM Versioning**: Fetches git history and tags to support setuptools-scm versioning `[.github/workflows/ci.yml:36-43]()`.
2. **Dependency Management**: Generates requirement files dynamically using `setup.py gen_reqfile` with specified test and cloud extras `[.github/workflows/ci.yml:58-67]()`.
3. **Package Installation**: Installs the package in editable mode with optional dependencies (`azure-quantum`, `braket`, `revkit`, `test`) `[.github/workflows/ci.yml:79-85]().`
4. **Test Execution & Coverage**: Executes `pytest` with coverage tracking targeting `projectq` `[.github/workflows/ci.yml:87-90]()`.

```mermaid
graph TD
    A["Push/PRTrigger"] --> B["standardJob"]
    B --> C["SetupPythonVersions3.8to3.12"]
    C --> D["setup.pygen_reqfile"]
    D --> E["pipinstall-ve.[test,extras]"]
    E --> F["pytest--cov=projectq"]
    F --> G["CoverallsJob"]

    subgraph "CI Workflow Space"
    B
    C
    D
    E
    F
    G
    end
```
*Sources: [.github/workflows/ci.yml:20-98]()*

### Compiler and Container Jobs (`clang` and `gcc`)
To guarantee C++ extension stability and compiler-specific optimizations (such as SIMD kernels and pybind11 bindings), dedicated container jobs run under `clang` and `gcc` toolchains `[.github/workflows/ci.yml:112-215]()`. The `clang` job utilizes container images like `silkeh/clang` across multiple versions `[.github/workflows/ci.yml:117-126]()`, while the `gcc` job uses standard gcc containers `[.github/workflows/ci.yml:176-183]()`.

Sources: `[.github/workflows/ci.yml:1-215]()`

---

## 2. Code Quality and Formatting (`format.yml`)

Static code analysis and style enforcement for the C++ codebase are handled via `[.github/workflows/format.yml]().` The workflow targets formatting rules and static inspections using Clang-Tidy `[.github/workflows/format.yml:21-22]()`.

The `clang-tidy` job runs inside a controlled Linux container (`silkeh/clang:14`) with `clang` and `clang++` configured as environment compilers `[.github/workflows/ci.yml:23-27]()`. It invokes the custom setup command `python3 setup.py clang_tidy --warning-as-errors` to parse source files against project style definitions and catch potential memory, type, or performance issues in the C++ extensions `[.github/workflows/format.yml:40-41]()`.

```mermaid
graph TD
    A["FormatWorkflowTrigger"] --> B["clang-tidyJob"]
    B --> C["silkeh/clang:14Container"]
    C --> D["setup.pyclang_tidy"]
    D --> E["WarningAsErrorsEnforcement"]

    subgraph "Formatting Space"
    B
    C
    D
    E
    end
```
*Sources: [.github/workflows/format.yml:1-41]()*

---

## 3. Pull Request Validation & Changelog Enforcement (`pull_request.yml`)

Pull request validation workflows ensure that contributions adhere to project governance rules, specifically tracking modifications to release notes.

The `changelog` job runs on pull requests (excluding master branch) utilizing the `dangoslen/changelog-enforcer` action `[.github/workflows/pull_request.yml:10-18]()`. It checks whether `CHANGELOG.md` has been updated in the PR unless a specific label (`Skip-Changelog`) is applied `[.github/workflows/pull_request.yml:17-21]()`.

Sources: `[.github/workflows/pull_request.yml:1-21]()`

---

## 4. Linters, Code Quality, and Coverage Tools

ProjectQ integrates supplementary configuration files to govern style checks, spelling, and documentation generation across the repository.

### Coverage Reporting via Coveralls
Test coverage data collected during `pytest` execution is pushed using parallel flags in `ci.yml` (`COVERALLS_FLAG_NAME`, `COVERALLS_PARALLEL: true`) `[.github/workflows/ci.yml:92-98]()`. Once all matrix shards complete, the `finish` job aggregates and finalizes the Coveralls report `[.github/workflows/ci.yml:99-110]()`. Configuration parameters for Coveralls reside in `[.coveralls.yml:1]().`

### Linters and Auxiliary Checkers
* **YAML Linting (`.yamllint`)**: Enforces style rules across workflow and configuration YAML files, setting a strict maximum line length of 120 characters `[.yamllint:1-8]()`.
* **Spell Checking (`.codespell.allow`)**: Whitelists quantum computing terminology (such as `Braket`, `braket`, `Ket`, `ket`) to prevent false positives during automated spell-checking routines `[.codespell.allow:1-5]()`.
* **ReadTheDocs (`.readthedocs.yaml`)**: Defines the documentation build configuration, setting up Sphinx documentation generation under Python 3.8 with project dependencies `[.readthedocs.yaml:1-21]()`.

```mermaid
graph TD
    A["pytest--cov=projectq"] --> B["CoverallsService"]
    C[".yamllint"] --> D["YAMLStyleValidation"]
    E[".codespell.allow"] --> F["QuantumTerminologyWhitelist"]
    G[".readthedocs.yaml"] --> H["SphinxDocsBuild"]

    subgraph "Quality Tooling Space"
    B
    D
    F
    H
    end
```
*Sources: [.coveralls.yml:1](), [.yamllint:1-8](), [.codespell.allow:1-5](), [.readthedocs.yaml:1-21]()*

---

# Page: Release Process and Changelog

# Release Process and Changelog

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/draft_release.yml](.github/workflows/draft_release.yml)
- [.github/workflows/publish_release.yml](.github/workflows/publish_release.yml)
- [CHANGELOG.md](CHANGELOG.md)

</details>



This page details the release process for ProjectQ, covering the steps from drafting a new release using `git-flow` to packaging with `cibuildwheel`, creating a GitHub release, publishing to PyPI, and synchronizing branches. It also explains how the `CHANGELOG.md` file is maintained and updated.

## Git-Flow Drafting

The release process begins with drafting a new release using a `git-flow` branching model. This is automated via a GitHub Actions workflow defined in `.github/workflows/draft_release.yml` [`.github/workflows/draft_release.yml:1-79`]().

The `draft_release.yml` workflow is triggered manually via `workflow_dispatch` [`.github/workflows/draft_release.yml:6-10`](), requiring a `tag` input in the format `vXX.YY.ZZ`.

**Draft Release Workflow Steps:**
1.  **Install `git-flow`**: The workflow first installs `git-flow` on the Ubuntu runner [`.github/workflows/draft_release.yml:16-17`]().
2.  **Checkout Repository**: The repository is checked out [`.github/workflows/draft_release.yml:19`]().
3.  **Setup Python**: A Python environment is set up, typically using Python 3.11 [`.github/workflows/draft_release.yml:21-26`]().
4.  **Configure `git-flow`**: `git-flow` is initialized with default settings, fetching tags and the `master` and `develop` branches [`.github/workflows/draft_release.yml:28-32`]().
5.  **Create Release Branch**: A new release branch is started using `git flow release start <tag>` [`.github/workflows/draft_release.yml:34`]().
6.  **Initialize Git Config**: Git user name and email are configured for the commit [`.github/workflows/draft_release.yml:37-39`]().
7.  **Update `CHANGELOG.md`**:
    *   The `keepachangelog` tool is installed [`.github/workflows/draft_release.yml:43`]().
    *   The `CHANGELOG.md` file is updated using `keepachangelog release <tag>` [`.github/workflows/draft_release.yml:44`]().
    *   The `CHANGELOG.md` is then formatted using `mdformat` [`.github/workflows/draft_release.yml:45`]().
8.  **Commit Changelog**: The updated `CHANGELOG.md` is committed to the release branch [`.github/workflows/draft_release.yml:48-52`]().
9.  **Push New Branch**: The release branch is published to the remote repository [`.github/workflows/draft_release.yml:55`]().
10. **Create Pull Request**: A pull request is automatically created from the new release branch (`release/<tag>`) to the `master` branch [`.github/workflows/draft_release.yml:59-79`](). This PR serves as a review point for the release.

```mermaid
graph TD
    A[Manual Trigger: workflow_dispatch] --> B{Input: tag (vXX.YY.ZZ)};
    B --> C[Install git-flow];
    C --> D[Checkout Repository];
    D --> E[Setup Python];
    E --> F[Configure git-flow: init --default];
    F --> G[Create Release Branch: git flow release start <tag>];
    G --> H[Initialize Git Config: user.name, user.email];
    H --> I[Update CHANGELOG.md: keepachangelog release <tag>];
    I --> J[Format CHANGELOG.md: mdformat];
    J --> K[Commit CHANGELOG.md];
    K --> L[Push Release Branch: git flow release publish <tag>];
    L --> M[Create Pull Request: release/<tag> -> master];
```
**Diagram: Draft Release Workflow**

Sources:
- `.github/workflows/draft_release.yml`
- `CHANGELOG.md`

## Changelog Management

The `CHANGELOG.md` file [CHANGELOG.md:1-218]() adheres to the [Keep a Changelog](https://keepachangelog.com/en/1.0.0/) format and [Semantic Versioning](https://semver.org/spec/v2.0.0.html) [CHANGELOG.md:5-6](). It documents all notable changes for each release, categorized into "Added", "Changed", "Fixed", "Removed", "Deprecated", and "Repository" sections.

The `draft_release.yml` workflow automates the update of this file by using the `keepachangelog` tool [`.github/workflows/draft_release.yml:44`](). When a new release is drafted, the `[Unreleased]` section is moved to the new version tag, and a new `[Unreleased]` section is created.

Sources:
- `CHANGELOG.md`
- `.github/workflows/draft_release.yml`

## Cibuildwheel Packaging

Once a release PR is merged into `master` (or a tag is pushed, or `workflow_dispatch` is used), the `publish_release.yml` workflow is triggered [`.github/workflows/publish_release.yml:3-14`](). This workflow is responsible for building and packaging ProjectQ for various platforms.

The `packaging` job within `publish_release.yml` uses `cibuildwheel` to create Python wheels for different operating systems (`ubuntu-latest`, `windows-latest`, `macos-latest`) and architectures [`.github/workflows/publish_release.yml:17-29`]().

**Packaging Workflow Steps:**
1.  **Setup QEMU**: If building for `aarch64`, QEMU is set up [`.github/workflows/publish_release.yml:34-38`]().
2.  **Checkout Repository**: The repository is checked out. For `workflow_dispatch`, it checks out the `master` branch [`.github/workflows/publish_release.yml:41-47`]().
3.  **Get History and Tags**: This step ensures `setuptools-scm` can correctly determine the version [`.github/workflows/publish_release.yml:49-53`]().
4.  **Extract Version**: The release version is extracted from the Git tag or branch name, depending on the trigger event [`.github/workflows/publish_release.yml:56-96`]().
5.  **Setup Python**: A Python environment is set up [`.github/workflows/publish_release.yml:100-102`]().
6.  **Install Python Packages**: Essential packaging tools like `pip`, `setuptools`, `build`, `wheel`, `twine`, and `cibuildwheel` are installed [`.github/workflows/publish_release.yml:104-105`]().
7.  **Build Source Distribution**: A source distribution (`sdist`) is built on Linux [`.github/workflows/publish_release.yml:107-112`]().
8.  **Build Binary Wheels**: `cibuildwheel` is invoked to build binary wheels for the specified architectures and operating systems [`.github/workflows/publish_release.yml:114-122`]().
    *   If tests fail during `cibuildwheel`, a separate step attempts to build wheels without running tests, storing them in `failed_dist` [`.github/workflows/publish_release.yml:124-131`]().
9.  **Upload Artifacts**: The generated source distribution and binary wheels (both successful and failed test builds) are uploaded as GitHub Actions artifacts [`.github/workflows/publish_release.yml:133-152`]().

```mermaid
graph TD
    A[Trigger: Tag Push / PR Merge / workflow_dispatch] --> B{Packaging Job};
    B --> C[Setup QEMU (if aarch64)];
    C --> D[Checkout Code];
    D --> E[Get Git History & Tags];
    E --> F[Extract Release Version];
    F --> G[Setup Python Environment];
    G --> H[Install Packaging Tools: cibuildwheel, twine, etc.];
    H --> I[Build Source Distribution (sdist)];
    I --> J{Build Binary Wheels (cibuildwheel)};
    J -- "Success" --> K[Upload 'wheels' Artifact];
    J -- "Failure (tests)" --> L[Build Binary Wheels (skip tests)];
    L -- "Success" --> M[Upload 'failed_wheels' Artifact];
    I --> N[Upload 'pypy_wheels' Artifact];
```
**Diagram: Cibuildwheel Packaging Workflow**

Sources:
- `.github/workflows/publish_release.yml`

## GitHub Release and PyPI Publish

After the packaging job completes successfully, the `release` job in `publish_release.yml` takes over to publish the release.

**Release Workflow Steps:**
1.  **Extract Version**: Similar to the packaging job, the release version is extracted from the trigger event [`.github/workflows/publish_release.yml:160-190`]().
2.  **Checkout Repository**: The repository is checked out to access the `CHANGELOG.md` [`.github/workflows/publish_release.yml:195-201`]().
3.  **Download Artifacts**: The `pypy_wheels` and `wheels` artifacts (containing the `sdist` and binary wheels) are downloaded from the `packaging` job.
4.  **Create GitHub Release**: A GitHub release is created using the extracted version and the content from `CHANGELOG.md` for the release notes. The downloaded artifacts are attached to this release.
5.  **Publish to PyPI**: The `sdist` and binary wheels are then published to PyPI using `twine`. This step requires PyPI API tokens to be configured as GitHub secrets.
6.  **Master to Develop Sync**: After a successful release, a pull request is automatically created to merge the `master` branch back into the `develop` branch. This ensures that `develop` includes all changes from the released version.

```mermaid
graph TD
    A[Packaging Job Completed] --> B{Release Job};
    B --> C[Extract Release Version];
    C --> D[Checkout Code (for CHANGELOG)];
    D --> E[Download 'pypy_wheels' Artifact];
    E --> F[Download 'wheels' Artifact];
    F --> G[Create GitHub Release];
    G --> H[Upload Artifacts to GitHub Release];
    H --> I[Publish to PyPI (twine)];
    I --> J[Create PR: master -> develop (Sync)];
```
**Diagram: GitHub Release and PyPI Publish Workflow**

Sources:
- `.github/workflows/publish_release.yml`

---

# Page: Documentation Generation

# Documentation Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [MANIFEST.in](MANIFEST.in)
- [docs/README.rst](docs/README.rst)
- [docs/conf.py](docs/conf.py)
- [docs/package_description.py](docs/package_description.py)
- [docs/projectq.rst](docs/projectq.rst)
- [projectq/ops/_command.py](projectq/ops/_command.py)

</details>



This page details the process and configuration for generating ProjectQ's technical documentation. It covers the Sphinx configuration, the automated generation of reStructuredText (RST) files for Python packages using `package_description.py`, and the setup for Read the Docs.

## Sphinx Configuration

The core of ProjectQ's documentation generation relies on Sphinx, a documentation generator that converts reStructuredText files into various output formats, including HTML. The main configuration file for Sphinx is `docs/conf.py` [docs/conf.py:1-573]().

### Extensions

The `conf.py` file configures several Sphinx extensions to enhance the documentation capabilities [docs/conf.py:40-46]():
*   `sphinx.ext.autodoc`: Automatically extracts documentation from Python docstrings.
*   `sphinx.ext.napoleon`: Enables Sphinx to understand NumPy and Google style docstrings.
*   `sphinx.ext.mathjax`: Renders mathematical equations using MathJax.
*   `sphinx.ext.autosummary`: Generates summary tables for API documentation.
*   `sphinx.ext.linkcode`: Adds links to the source code from the documentation.

The `autosummary_generate = True` setting ensures that autosummary directives are processed to create summary tables [docs/conf.py:48]().

### Project Metadata

Basic project information such as the project name, copyright, and author are defined [docs/conf.py:67-69](). The version information is dynamically retrieved from the installed `projectq` package using `importlib.metadata.version` [docs/conf.py:77]().

### HTML Output

The documentation uses the `sphinx_rtd_theme` for its HTML output, providing a clean and responsive design [docs/conf.py:137]().

### Build Process

To build the documentation locally, users need to install Sphinx and the Read the Docs theme. The process involves navigating to the `docs/` directory and executing `make clean html` [docs/README.rst:19-29](). The generated HTML files are placed in the `_build/html/` directory [docs/README.rst:30]().

Sources:
*   [docs/conf.py:1-573]()
*   [docs/README.rst:19-29]()
*   [docs/README.rst:30]()

## Autodoc Generation with `package_description.py`

ProjectQ uses a custom script, `docs/package_description.py` [docs/package_description.py:1-181](), to automate the generation of reStructuredText (RST) files for its Python packages. This script helps in structuring the API documentation by automatically listing subpackages, submodules, and members within each module.

### `PackageDescription` Class

The `PackageDescription` class [docs/package_description.py:22-95]() is the central component of this script. It takes a package name and other optional parameters to define how its documentation should be generated.

#### Initialization (`__init__`)

When a `PackageDescription` object is initialized, it performs the following steps:
1.  Stores the package name, description, and special members to include for both the module and its submodules [docs/package_description.py:28-35]().
2.  Imports the specified Python module using `importlib.import_module` [docs/package_description.py:54]().
3.  Identifies subpackages and submodules within the given package using `pkgutil.iter_modules` [docs/package_description.py:63-70](). It filters out test modules and categorizes them into `self.subpackages` and `self.submodules` [docs/package_description.py:71-77]().
4.  Retrieves members (classes, functions, and certain data types) of the module using `inspect.getmembers` [docs/package_description.py:82-94]().

#### ReST Generation (`get_ReST`)

The `get_ReST` method [docs/package_description.py:96-171]() generates the reStructuredText content for the package. It constructs the RST file by:
1.  Adding the package name as a title [docs/package_description.py:99-101]().
2.  Including the package description if provided [docs/package_description.py:103-105]().
3.  Listing subpackages using a `toctree` directive, which creates a table of contents for them [docs/package_description.py:109-118]().
4.  If there are submodules, it adds a "Submodules" section [docs/package_description.py:133-135]() and uses `autosummary` to list them [docs/package_description.py:141-145]().
5.  For each submodule, it generates an `automodule` directive to include its members, special members, and undocumented members [docs/package_description.py:147-156]().
6.  Finally, it includes a "Module contents" section with an `automodule` directive for the main package, detailing its members, undocumented members, special members, and imported members [docs/package_description.py:158-166]().

### Data Flow

The `package_description.py` script is executed during the Sphinx build process. It dynamically generates RST files for each ProjectQ package, which are then processed by Sphinx to create the final documentation.

```mermaid
graph TD
    A[Sphinx Build Process] --> B{docs/conf.py};
    B --> C[sys.path modification];
    C --> D[Import docs/package_description.py];
    D --> E[Instantiate PackageDescription for each ProjectQ package];
    E --> F[Call PackageDescription.get_ReST()];
    F --> G[Generate .rst files in _doc_gen/];
    G --> H[Sphinx processes generated .rst files];
    H --> I[Final HTML Documentation];

    subgraph "docs/conf.py"
        B
        C
    end

    subgraph "docs/package_description.py"
        D
        E
        F
    end

    subgraph "ProjectQ Python Packages"
        E -- "Inspects" --> J[projectq.backends];
        E -- "Inspects" --> K[projectq.cengines];
        E -- "Inspects" --> L[projectq.libs];
        E -- "Inspects" --> M[...];
    end

    subgraph "Generated RST Files"
        G -- "e.g., _doc_gen/projectq.backends.rst" --> H;
        G -- "e.g., _doc_gen/projectq.cengines.rst" --> H;
    end
```
**Diagram: Documentation Generation Data Flow**

Sources:
*   [docs/package_description.py:1-181]()
*   [docs/package_description.py:22-95]()
*   [docs/package_description.py:28-35]()
*   [docs/package_description.py:54]()
*   [docs/package_description.py:63-70]()
*   [docs/package_description.py:71-77]()
*   [docs/package_description.py:82-94]()
*   [docs/package_description.py:96-171]()
*   [docs/package_description.py:99-101]()
*   [docs/package_description.py:103-105]()
*   [docs/package_description.py:109-118]()
*   [docs/package_description.py:133-135]()
*   [docs/package_description.py:141-145]()
*   [docs/package_description.py:147-156]()
*   [docs/package_description.py:158-166]()

## Read the Docs Setup

ProjectQ's documentation is hosted on Read the Docs, which automatically builds and publishes the documentation from the GitHub repository.

### Integration

Read the Docs integrates with the ProjectQ GitHub repository. Upon pushes to the main branch or creation of new tags, Read the Docs triggers a build process. This process essentially executes the Sphinx build commands (`make clean html`) in a controlled environment.

### Configuration

The `docs/conf.py` file contains settings relevant to Read the Docs, such as the theme `html_theme = 'sphinx_rtd_theme'` [docs/conf.py:137](). The `.gitignore` file also includes entries to ignore build artifacts generated by Sphinx, specifically `docs/_build/` and `docs/_doc_gen/`, preventing them from being committed to the repository [docs/.gitignore:73-74]().

### `projectq.rst`

The `docs/projectq.rst` file [docs/projectq.rst:1-21]() serves as the entry point for the API documentation. It includes a `toctree` directive that links to the automatically generated RST files for each ProjectQ subpackage (e.g., `_doc_gen/projectq.backends`, `_doc_gen/projectq.cengines`) [docs/projectq.rst:15-21](). These files are created by the `package_description.py` script.

```mermaid
graph TD
    A[GitHub Repository Push/Tag] --> B[Read the Docs Webhook];
    B --> C[Read the Docs Build Server];
    C --> D[Clone ProjectQ Repository];
    D --> E[Install Dependencies (pip install sphinx sphinx_rtd_theme)];
    E --> F[Execute 'make clean html' in docs/ directory];
    F --> G[Sphinx reads docs/conf.py];
    G --> H[Sphinx reads docs/projectq.rst];
    H --> I[docs/projectq.rst includes _doc_gen/*.rst];
    I --> J[package_description.py generates _doc_gen/*.rst];
    J --> K[Sphinx processes all .rst files];
    K --> L[Generate HTML Output in _build/html];
    L --> M[Read the Docs hosts HTML Documentation];

    subgraph "ProjectQ Repository"
        D
        G
        H
        I
        J
    end

    subgraph "Sphinx Build Process"
        F
        G
        H
        I
        J
        K
        L
    end
```
**Diagram: Read the Docs Build Process**

Sources:
*   [docs/conf.py:137]()
*   [docs/.gitignore:73-74]()
*   [docs/projectq.rst:1-21]()
*   [docs/projectq.rst:15-21]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.rst](README.rst)
- [docs/images/braket_notation.svg](docs/images/braket_notation.svg)
- [docs/index.rst](docs/index.rst)
- [examples/README.rst](examples/README.rst)
- [examples/mapper_tutorial.ipynb](examples/mapper_tutorial.ipynb)
- [projectq/backends/_sim/_cppkernels/simulator.hpp](projectq/backends/_sim/_cppkernels/simulator.hpp)
- [projectq/backends/_sim/_cppsim.cpp](projectq/backends/_sim/_cppsim.cpp)
- [projectq/backends/_sim/_pysim.py](projectq/backends/_sim/_pysim.py)
- [projectq/backends/_sim/_simulator.py](projectq/backends/_sim/_simulator.py)
- [projectq/backends/_sim/_simulator_test.py](projectq/backends/_sim/_simulator_test.py)
- [projectq/cengines/_main.py](projectq/cengines/_main.py)
- [projectq/cengines/_main_test.py](projectq/cengines/_main_test.py)
- [projectq/meta/_util.py](projectq/meta/_util.py)
- [projectq/meta/_util_test.py](projectq/meta/_util_test.py)
- [projectq/ops/_basics.py](projectq/ops/_basics.py)
- [projectq/ops/_basics_test.py](projectq/ops/_basics_test.py)
- [projectq/ops/_gates.py](projectq/ops/_gates.py)
- [projectq/ops/_gates_test.py](projectq/ops/_gates_test.py)

</details>


This page provides definitions for ProjectQ-specific terms and general quantum computing jargon used within the ProjectQ framework. It includes explanations of key classes, functions, and concepts, often with references to their implementation in the codebase.

## MainEngine
The `MainEngine` is the central component of the ProjectQ compiler engine pipeline. It manages the flow of quantum commands, allocates and deallocates qubits, and keeps track of measurement results. It acts as the entry point for quantum programs and orchestrates the execution of compiler engines and the backend.
[projectq/cengines/_main.py:53-69]()

When a `MainEngine` is initialized, it sets up a chain of compiler engines and a backend. If no backend is specified, it defaults to the `Simulator` backend.
[projectq/cengines/_main.py:71-125]()

```mermaid
graph TD
    A[User Code] --> B{MainEngine};
    B -- "allocate_qubit(), H | qubit, etc." --> C[Command Objects];
    C -- "send commands" --> D[Compiler Engine Chain];
    D -- "processed commands" --> E[Backend (e.g., Simulator)];
    E -- "measurement results" --> B;
    B -- "flush()" --> D;
```
**Sources:**
* [projectq/cengines/_main.py:53-69]()
* [projectq/cengines/_main.py:71-125]()
* [projectq/cengines/_main_test.py:25-43]()

## Qureg
A `Qureg` (Quantum Register) is a collection of `Qubit` objects. It allows operations to be applied to multiple qubits simultaneously or to treat a group of qubits as a single logical unit. While `Qubit` objects represent individual quantum bits, `Qureg` provides a convenient way to manage and operate on arrays of qubits.
[projectq/types.py]()

Operations can be applied to `Qureg` objects directly, as shown in the example: `H | qureg` applies a Hadamard gate to all qubits in the register.
[README.rst:95]()

## Command
A `Command` object encapsulates a quantum gate operation and the qubits it acts upon. When a gate is applied to a qubit (e.g., `H | qubit`), a `Command` object is created and sent through the `MainEngine`'s compiler pipeline.
[projectq/ops/_basics.py:166-184]()

A `Command` consists of:
*   The `MainEngine` instance.
*   The `Gate` object.
*   A tuple of quantum registers (`Qureg` or list of `Qubit` objects) representing the target qubits.
*   Optional control qubits and control state.
*   Optional tags.

```mermaid
classDiagram
    class Command {
        +MainEngine engine
        +Gate gate
        +tuple<Qureg> qubits
        +list<Qubit> control_qubits
        +str control_state
        +list<Tag> tags
    }
    class Gate {
        +generate_command(qubits)
        +__or__(qubits)
    }
    class Qubit {
        +int id
        +MainEngine engine
    }
    class Qureg {
        +list<Qubit> qubits
    }

    Gate --|> Command : creates
    Command --|> Qubit : acts on
    Command --|> Qureg : acts on
```
**Sources:**
* [projectq/ops/_basics.py:166-184]()
* [projectq/ops/_basics_test.py:65-75]()

## FlushGate
The `FlushGate` is a special gate that signals the end of a quantum circuit or a section of a circuit. When a `FlushGate` is encountered by the `MainEngine`, it triggers the processing of all pending commands in the compiler engine pipeline and sends them to the backend. This ensures that all operations are executed and any measurements are performed.
[projectq/ops/_gates.py:40]()
[projectq/cengines/_main.py:147-148]()

The `MainEngine.flush()` method explicitly sends a `FlushGate` through the pipeline.
[projectq/cengines/_main_test.py:148]()

## FastForwardingGate
`FastForwardingGate` is a base class for gates that do not represent a physical quantum operation but rather a compiler instruction or a logical operation that can be "fast-forwarded" or handled specially by the compiler. These gates typically do not have a matrix representation and are used for control flow or resource management within the framework.
[projectq/ops/_basics.py:18-19]()
[projectq/ops/_gates.py:55]()

Examples include `Allocate`, `Deallocate`, and `Measure` gates, which are handled directly by the `Simulator` backend without requiring matrix operations.
[projectq/backends/_sim/_simulator.py:103-106]()

## DecompositionRule
A `DecompositionRule` defines how a complex gate can be broken down into a sequence of simpler gates. These rules are used by the `AutoReplacer` engine to transform a quantum circuit into a form compatible with a target gate set or hardware architecture. A `DecompositionRule` typically consists of a gate type, a number of qubits, and a function that performs the decomposition.

## AutoReplacer
The `AutoReplacer` is a compiler engine responsible for applying `DecompositionRule`s. It inspects incoming commands and, if a matching decomposition rule exists for the gate, replaces the original command with a sequence of simpler commands. This process continues until all gates are decomposed into the target gate set.
[projectq/cengines/_main.py:123]()

## LocalOptimizer
The `LocalOptimizer` is a compiler engine that performs local optimizations on the quantum circuit. It identifies sequences of gates that can be simplified or merged, reducing the total number of gates and improving circuit efficiency. This often involves merging adjacent gates or removing identity operations.
[projectq/cengines/_main.py:123]()
[projectq/cengines/_main_test.py:21-22]()

## mapper
The term `mapper` refers to a `BasicMapperEngine` instance within the `MainEngine`'s compiler pipeline. A mapper is responsible for translating logical qubit IDs used in the quantum program to physical qubit IDs on a specific hardware architecture. This is crucial for hardware backends that have a fixed qubit topology or connectivity constraints.
[projectq/cengines/_main.py:154-170]()

## current_mapping
The `current_mapping` attribute, typically found in `BasicMapperEngine` implementations, stores the current mapping from logical qubit IDs to physical qubit IDs. This dictionary is updated as qubits are allocated, deallocated, or moved by mapping operations.
[projectq/backends/_sim/_simulator.py:129]()
[projectq/backends/_sim/_simulator_test.py:107]()

## gate fusion
Gate fusion is an optimization technique used by some simulators, particularly the C++ simulator, to improve performance. Instead of applying individual gates sequentially, the simulator caches gates and, when a certain gate-size (number of qubits involved) is reached, it calculates the Kronecker product of the gate matrices and applies a single, larger multi-qubit gate. This increases operational intensity and reduces the overhead of iterating through the state vector multiple times.
[projectq/backends/_sim/_simulator.py:62-70]()

## shots
`shots` (or `num_runs`) refers to the number of times a quantum circuit is executed on a backend to obtain measurement results. Due to the probabilistic nature of quantum mechanics, running a circuit multiple times and averaging the results is often necessary to estimate probabilities or expectation values. This parameter is commonly used in hardware backends and some simulators.
[README.rst:120]()
[README.rst:137]()

## coupling map
A `coupling map` (or connectivity graph) describes the physical connections between qubits on a quantum processor. It specifies which pairs of qubits can directly interact (e.g., through two-qubit gates like CNOT). Compiler engines, especially mappers, use the coupling map to determine valid gate placements and insert `Swap` gates when necessary to move qubits to adjacent positions for interaction.

## LogicalQubitIDTag
`LogicalQubitIDTag` is a tag used to associate a logical qubit ID with a physical qubit. This is particularly useful in scenarios where qubit mapping is involved, allowing the system to keep track of the original logical identity of a qubit even after it has been mapped to a different physical location.
[projectq/meta/_util.py:55]()
[projectq/backends/_sim/_simulator.py:26]()
[projectq/backends/_sim/_simulator_test.py:37]()

## QubitOperator
A `QubitOperator` represents a sum of products of Pauli operators acting on specified qubits. It is a fundamental data structure for defining Hamiltonians and other observables in quantum mechanics. `QubitOperator`s are used, for example, to calculate expectation values of observables.
[projectq/ops/_basics_test.py:48]()
[projectq/backends/_sim/_simulator.py:136-145]()

## TimeEvolution
`TimeEvolution` is a gate that represents the time evolution operator $e^{-iHt}$ for a given Hamiltonian $H$ and time $t$. It is typically used in algorithms like quantum phase estimation or variational quantum eigensolver (VQE) to simulate the dynamics of a quantum system.
[projectq/ops/_basics_test.py:53]()
[projectq/backends/_sim/_simulator.py:33-34]()

## cheat()
The `cheat()` method, available in simulator backends, allows direct access to the internal state of the simulator. It typically returns the current qubit mapping and the state vector (wavefunction) of the quantum system. This function is primarily used for debugging, testing, or for advanced emulation techniques where direct state access is required.
[projectq/backends/_sim/_simulator.py:195-218]()
[projectq/backends/_sim/_pysim.py:54-64]()

```mermaid
graph TD
    A[Simulator Backend] -- "cheat()" --> B{Tuple};
    B -- "Index to Bit Location Map" --> C[Dictionary<QubitID, BitPosition>];
    B -- "State Vector" --> D[Array<ComplexAmplitudes>];
```
**Sources:**
* [projectq/backends/_sim/_simulator.py:195-218]()
* [projectq/backends/_sim/_pysim.py:54-64]()
* [projectq/backends/_sim/_simulator_test.py:195-218]()

## eDSL
`eDSL` stands for "embedded Domain-Specific Language." In ProjectQ, the eDSL refers to the Pythonic syntax and constructs that allow users to write quantum programs in a way that closely resembles mathematical notation. This includes the use of the `|` operator to apply gates to qubits (e.g., `H | qubit`) and the definition of quantum types like `Qubit` and `Qureg`.
[README.rst:61-75]()

## BasicMathGate
`BasicMathGate` is a base class for gates that represent mathematical functions. These gates are typically used in quantum arithmetic circuits and can be emulated by simulators. They often operate on multiple qubits and can represent complex functions like addition, multiplication, or modular arithmetic.
[projectq/ops/_basics.py:18-19]()
[projectq/backends/_sim/_simulator.py:106]()
[projectq/backends/_sim/_pysim.py:188-194]()

## oracle
An `oracle` in quantum computing is a black-box function that performs a specific computation. In ProjectQ, oracles can be implemented using classes like `ControlFunctionOracle`, `PhaseOracle`, or `PermutationOracle` from the `projectq.libs.revkit` module. These classes allow users to define classical functions and automatically generate quantum circuits that implement them, often used in algorithms like Grover's search or quantum phase estimation.