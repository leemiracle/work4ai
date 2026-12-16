<!-- source: DeepWiki mcp.deepwiki.com · repo cocotb/cocotb · page 5 Handle System · fetched 2026-11-19 -->

# Handle System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/newsfragments/5483.feature.rst](docs/source/newsfragments/5483.feature.rst)
- [src/cocotb/handle.py](src/cocotb/handle.py)
- [tests/designs/sample_module/sample_module.sv](tests/designs/sample_module/sample_module.sv)
- [tests/designs/sample_module/sample_module.vhdl](tests/designs/sample_module/sample_module.vhdl)
- [tests/designs/sample_module/sample_module_1.vhdl](tests/designs/sample_module/sample_module_1.vhdl)
- [tests/test_cases/test_array/test_array.py](tests/test_cases/test_array/test_array.py)
- [tests/test_cases/test_cocotb/test_handle.py](tests/test_cases/test_cocotb/test_handle.py)
- [tests/test_cases/test_compare/test_compare.py](tests/test_cases/test_compare/test_compare.py)
- [tests/test_cases/test_discovery/test_discovery.py](tests/test_cases/test_discovery/test_discovery.py)
- [tests/test_cases/test_iteration_mixedlang/test_iteration.py](tests/test_cases/test_iteration_mixedlang/test_iteration.py)
- [tests/test_cases/test_iteration_verilog/test_iteration_es.py](tests/test_cases/test_iteration_verilog/test_iteration_es.py)
- [tests/test_cases/test_iteration_vhdl/test_iteration.py](tests/test_cases/test_iteration_vhdl/test_iteration.py)
- [tests/test_cases/test_verilog_access/test_verilog_access.py](tests/test_cases/test_verilog_access/test_verilog_access.py)
- [tests/test_cases/test_vhdl_access/test_vhdl_access.py](tests/test_cases/test_vhdl_access/test_vhdl_access.py)

</details>



The Handle System provides a way for Python testbenches to access and manipulate simulation objects within hardware designs. It forms a bridge between Python and HDL (Hardware Description Language) simulators, enabling object discovery, value access, and hierarchical navigation. The handle system allows cocotb users to interact with their design using a consistent Pythonic interface regardless of the underlying simulator.

For information about interacting with the simulator through simulator callbacks, see the [Triggers](#4).

## Overview

The Handle System consists of a hierarchical class structure that represents various simulation objects. These range from modules and interfaces to signals and parameters. The system allows users to:

1. Navigate the design hierarchy using attribute and index notation.
2. Read and write values to simulation objects.
3. Discover all objects within a given hierarchy.
4. Access metadata about simulation objects.

```mermaid
classDiagram
    class SimHandleBase {
        <<ABC>>
        +_handle: sim_obj
        +_path: str
        +_name: str
        +_type: str
        +_def_name: str
        +_def_file: str
    }
    
    class _HierarchyObjectBase {
        <<ABC>>
        +_sub_handles: dict
        +_discovered: bool
        +_discover_all()
        +_keys()
        +_values()
        +_items()
        +_get(name, GPIDiscovery)
    }
    
    class ValueObjectBase {
        <<ABC>>
        +value: Any
        +get_value()
        +set_value(value)
        +is_const: bool
    }
    
    class HierarchyObject {
        +__getattr__(name)
        +__getitem__(name)
    }
    
    class HierarchyArrayObject {
        +__getitem__(index)
        +range: Range
    }
    
    class ArrayObject {
        +__getitem__(index)
        +range: Range
    }
    
    SimHandleBase <|-- _HierarchyObjectBase
    SimHandleBase <|-- ValueObjectBase
    _HierarchyObjectBase <|-- HierarchyObject
    _HierarchyObjectBase <|-- HierarchyArrayObject
    ValueObjectBase <|-- ArrayObject
```

Sources: [src/cocotb/handle.py:64-158](), [src/cocotb/handle.py:205-379](), [src/cocotb/handle.py:381-505](), [src/cocotb/handle.py:508-595](), [src/cocotb/handle.py:804-937](), [src/cocotb/handle.py:947-1025]()

## Relationship to Simulator

The Handle System connects to the simulator through the Generic Programming Interface (GPI) layer. Each handle wraps a `cocotb.simulator.sim_obj` that uniquely identifies a simulation object.

```mermaid
graph TD
    subgraph "Python Layer"
        DUT["dut (HierarchyObject)"]
        Signal["signal (LogicObject)"]
    end

    subgraph "PyGPI / C++ Layer"
        PySimObj["cocotb.simulator.sim_obj"]
        GPI["GPI (Generic Programming Interface)"]
    end

    subgraph "Simulator Interface"
        VPI["VPI (Verilog)"]
        VHPI["VHPI (VHDL)"]
        FLI["FLI (VHDL)"]
    end

    DUT -- wraps --> PySimObj
    Signal -- wraps --> PySimObj
    PySimObj -- calls --> GPI
    GPI -- uses --> VPI
    GPI -- uses --> VHPI
    GPI -- uses --> FLI
```

Sources: [src/cocotb/handle.py:80-81](), [src/cocotb/handle.py:109-130]()

## Handle Hierarchy

The Handle System implements a class hierarchy that models structures found in hardware designs. For deep technical details on these classes, see **[Handle Hierarchy](#5.1)**.

1. **SimHandleBase**: The abstract base class for all simulation objects [src/cocotb/handle.py:64]().
2. **Hierarchy Objects**: Represent scope/namespace objects.
   - **HierarchyObject**: For named scopes like modules or blocks [src/cocotb/handle.py:381]().
   - **HierarchyArrayObject**: For indexed scopes like generate loops [src/cocotb/handle.py:508]().
3. **Value Objects**: Represent objects with values.
   - **ValueObjectBase**: Base class for all value-containing objects [src/cocotb/handle.py:804]().
   - **Specialized Types**: `LogicObject`, `LogicArrayObject`, `IntegerObject`, `StringObject`, etc.

Sources: [src/cocotb/handle.py:64-1025]()

## Discovery and Access

Cocotb uses a lazy-discovery mechanism to populate design hierarchies. When a user accesses `dut.my_signal`, cocotb queries the simulator and caches the resulting handle. For details on traversal and mixed-language boundaries, see **[Discovery and Access](#5.2)**.

### Access Methods
- **Attribute Access**: `dut.submodule.signal` via `HierarchyObject.__getattr__` [src/cocotb/handle.py:441-453]().
- **Index Access**: `dut["signal_name"]` or `dut["\\escaped_name\\"]` via `HierarchyObject.__getitem__` [src/cocotb/handle.py:455-459]().
- **Discovery Strategy**: Controlled by `GPIDiscovery.AUTO` or `GPIDiscovery.NATIVE` [src/cocotb/handle.py:198-204]().

Sources: [src/cocotb/handle.py:198-204](), [src/cocotb/handle.py:441-459](), [tests/test_cases/test_discovery/test_discovery.py:143-153]()

## Value Manipulation

Value objects allow reading from and writing to the simulator. Cocotb supports various write modes like `Deposit`, `Force`, and `Release`. For details on write scheduling and inertial behavior, see **[Value Manipulation](#5.3)**.

### Reading and Writing
- **Read**: Access the `.value` property [src/cocotb/handle.py:809-832]().
- **Write**: Assign to the `.value` property [src/cocotb/handle.py:842-884]().
- **Immediate Action**: Use the `Immediate` wrapper to bypass the scheduler's write-cycle [src/cocotb/handle.py:706-719]().

```python
from cocotb.handle import Force, Release, Immediate
dut.sig.value = Force(1)      # Force a value in the simulator
dut.sig.value = Release()     # Release the force
dut.sig.value = Immediate(0)  # Write immediately
```

Sources: [src/cocotb/handle.py:608-719](), [src/cocotb/handle.py:809-884](), [tests/test_cases/test_cocotb/test_handle.py:202-208]()

## Handle Properties

| Property | Description | Source |
|----------|-------------|--------|
| `_name` | The name of the object in the HDL. | [src/cocotb/handle.py:89]() |
| `_path` | The full hierarchical path to the object. | [src/cocotb/handle.py:82]() |
| `_type` | String representation of the GPI object type. | [src/cocotb/handle.py:97]() |
| `_def_name` | The definition name (e.g., module or entity name). | [src/cocotb/handle.py:109]() |
| `_def_file` | The source file where the object is defined. | [src/cocotb/handle.py:121]() |
| `range` | A `Range` object for array-like handles. | [src/cocotb/handle.py:163]() |

Sources: [src/cocotb/handle.py:82-163]()

---

