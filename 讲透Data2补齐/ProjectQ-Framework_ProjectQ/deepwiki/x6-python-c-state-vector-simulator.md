<!-- source: DeepWiki mcp.deepwiki.com · repo ProjectQ-Framework/ProjectQ · extra page Python/C++ State-Vector Simulator · fetched 2026-11-22 -->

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

