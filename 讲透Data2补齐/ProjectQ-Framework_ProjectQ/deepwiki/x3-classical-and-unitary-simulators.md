<!-- source: DeepWiki mcp.deepwiki.com · repo ProjectQ-Framework/ProjectQ · extra page Classical and Unitary Simulators · fetched 2026-11-22 -->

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

