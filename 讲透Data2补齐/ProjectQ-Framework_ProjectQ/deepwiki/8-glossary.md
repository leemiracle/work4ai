<!-- source: DeepWiki mcp.deepwiki.com · repo ProjectQ-Framework/ProjectQ · page 8 Glossary · fetched 2026-11-22 -->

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