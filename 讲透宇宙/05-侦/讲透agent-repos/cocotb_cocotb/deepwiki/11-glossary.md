<!-- source: DeepWiki mcp.deepwiki.com · repo cocotb/cocotb · page 11 Glossary · fetched 2026-11-19 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cocotb_build_libs.py](cocotb_build_libs.py)
- [docs/source/building.rst](docs/source/building.rst)
- [docs/source/custom_flows.rst](docs/source/custom_flows.rst)
- [docs/source/diagrams/svg/timing_model.svg](docs/source/diagrams/svg/timing_model.svg)
- [docs/source/glossary.rst](docs/source/glossary.rst)
- [docs/source/index.rst](docs/source/index.rst)
- [docs/source/library_reference.rst](docs/source/library_reference.rst)
- [docs/source/library_reference_c.rst](docs/source/library_reference_c.rst)
- [docs/source/newsfragments/5207.change.rst](docs/source/newsfragments/5207.change.rst)
- [docs/source/newsfragments/5483.feature.rst](docs/source/newsfragments/5483.feature.rst)
- [docs/source/newsfragments/5516.change.rst](docs/source/newsfragments/5516.change.rst)
- [docs/source/newsfragments/5516.removal.1.rst](docs/source/newsfragments/5516.removal.1.rst)
- [docs/source/newsfragments/5516.removal.rst](docs/source/newsfragments/5516.removal.rst)
- [docs/source/simulator_support.rst](docs/source/simulator_support.rst)
- [docs/source/timing_model.rst](docs/source/timing_model.rst)
- [src/cocotb/__init__.py](src/cocotb/__init__.py)
- [src/cocotb/_decorators.py](src/cocotb/_decorators.py)
- [src/cocotb/handle.py](src/cocotb/handle.py)
- [src/cocotb/queue.py](src/cocotb/queue.py)
- [src/cocotb/regression.py](src/cocotb/regression.py)
- [src/cocotb/share/include/gpi.h](src/cocotb/share/include/gpi.h)
- [src/cocotb/share/lib/gpi/GpiCbHdl.cpp](src/cocotb/share/lib/gpi/GpiCbHdl.cpp)
- [src/cocotb/share/lib/gpi/GpiCommon.cpp](src/cocotb/share/lib/gpi/GpiCommon.cpp)
- [src/cocotb/share/lib/gpi/dynload.cpp](src/cocotb/share/lib/gpi/dynload.cpp)
- [src/cocotb/task.py](src/cocotb/task.py)
- [src/cocotb/triggers.py](src/cocotb/triggers.py)
- [src/cocotb/types/__init__.py](src/cocotb/types/__init__.py)
- [src/cocotb/types/_abstract_array.py](src/cocotb/types/_abstract_array.py)
- [src/cocotb/types/_array.py](src/cocotb/types/_array.py)
- [src/cocotb/types/_logic.py](src/cocotb/types/_logic.py)
- [src/cocotb/types/_logic_array.py](src/cocotb/types/_logic_array.py)
- [src/cocotb_tools/config.py](src/cocotb_tools/config.py)
- [src/cocotb_tools/runner.py](src/cocotb_tools/runner.py)
- [tests/designs/sample_module/sample_module.sv](tests/designs/sample_module/sample_module.sv)
- [tests/designs/sample_module/sample_module.vhdl](tests/designs/sample_module/sample_module.vhdl)
- [tests/designs/sample_module/sample_module_1.vhdl](tests/designs/sample_module/sample_module_1.vhdl)
- [tests/pytest/test_array.py](tests/pytest/test_array.py)
- [tests/pytest/test_logic.py](tests/pytest/test_logic.py)
- [tests/pytest/test_logic_array.py](tests/pytest/test_logic_array.py)
- [tests/test_cases/test_cocotb/Makefile](tests/test_cases/test_cocotb/Makefile)
- [tests/test_cases/test_cocotb/test_deprecated.py](tests/test_cases/test_cocotb/test_deprecated.py)
- [tests/test_cases/test_cocotb/test_edge_triggers.py](tests/test_cases/test_cocotb/test_edge_triggers.py)
- [tests/test_cases/test_cocotb/test_handle.py](tests/test_cases/test_cocotb/test_handle.py)
- [tests/test_cases/test_cocotb/test_scheduler.py](tests/test_cases/test_cocotb/test_scheduler.py)
- [tests/test_cases/test_cocotb/test_timing_triggers.py](tests/test_cases/test_cocotb/test_timing_triggers.py)
- [tests/test_cases/test_discovery/test_discovery.py](tests/test_cases/test_discovery/test_discovery.py)

</details>



This page provides definitions for codebase-specific terms, jargon, and abbreviations used within the cocotb project. It covers hardware verification concepts, cocotb-specific implementation details, and internal architecture.

## System Architecture Overview

The following diagram illustrates the relationship between the Python test space, the internal cocotb bridge, and the simulator's C-based interfaces.

### Code Entity Relationship
```mermaid
graph TD
    subgraph "Python Space"
        TEST["@cocotb.test"]
        SCHED["cocotb._event_loop.EventLoop"]
        TASK["cocotb.task.Task"]
    end

    subgraph "Bridge Layer (C++/Python)"
        PYGPI["PyGPI (simulatormodule.cpp)"]
        GPI["GPI Abstraction (gpi.h)"]
    end

    subgraph "Simulator Space"
        VPI["VPI (Verilog)"]
        VHPI["VHPI (VHDL)"]
        FLI["FLI (Questa VHDL)"]
        DUT["Hardware Design (DUT)"]
    end

    TEST --> TASK
    TASK --> SCHED
    SCHED -- "resume()" --> PYGPI
    PYGPI --> GPI
    GPI --> VPI
    GPI --> VHPI
    GPI --> FLI
    VPI --> DUT
    VHPI --> DUT
    FLI --> DUT
```
**Sources:** [src/cocotb/__init__.py:12-13](), [src/cocotb/task.py:26-30](), [src/cocotb/handle.py:25-36](), [src/cocotb/share/include/gpi.h:1-20]()

---

## Core Terminology

### DUT (Device Under Test)
The top-level hardware component being verified. In cocotb, a handle to this object is automatically passed to every function decorated with `@cocotb.test`. It is represented internally as a `HierarchyObject`.
*   **Code Pointer:** `cocotb.top` [src/cocotb/__init__.py:102-109](), `HierarchyObject` [src/cocotb/handle.py:51]()

### GPI (Generic Programming Interface)
A C/C++ abstraction layer that provides a unified interface to different simulator-native APIs (VPI, VHPI, FLI). It allows cocotb to be simulator-agnostic.
*   **Code Pointer:** `src/cocotb/share/include/gpi.h` [src/cocotb/share/include/gpi.h:1-20](), `GpiCommon.cpp` [src/cocotb/share/lib/gpi/GpiCommon.cpp:1-10]()

### Handle
A Python object that refers to a specific entity within the HDL design (signal, module, net, etc.). Handles allow reading and writing values and waiting for events.
*   **Base Class:** `SimHandleBase` [src/cocotb/handle.py:64-77]()
*   **Implementation:** `ValueObjectBase` [src/cocotb/handle.py:60](), `LogicObject` [src/cocotb/handle.py:55]()

### Coroutine
An `async def` function that can be paused (using `await`) to wait for a simulation event or a `Trigger`. In cocotb, these are wrapped in `Task` objects.
*   **Code Pointer:** `cocotb.task.Task` [src/cocotb/task.py:65-78]()

### Task
A scheduled instance of a coroutine. Tasks manage the execution state (PENDING, RUNNING, FINISHED) and provide mechanisms for joining or cancellation.
*   **States:** `_TaskState` [src/cocotb/task.py:53-63]()
*   **Management:** `cocotb.start_soon()` [src/cocotb/__init__.py:33](), `cocotb.create_task()` [src/cocotb/__init__.py:23]()

### Trigger
An object used to synchronize the cocotb scheduler with the simulator. When a task `await`s a trigger, it is paused until the simulator signals that the specific event has occurred.
*   **Base Class:** `Trigger` [src/cocotb/triggers.py:49]()
*   **Common Types:** `Timer`, `RisingEdge`, `ReadOnly`, `NextTimeStep`.

---

## Handle System and Value Discovery

The handle system maps the hierarchical HDL structure into a Pythonic object tree.

### Hierarchy Mapping
```mermaid
graph LR
    subgraph "HDL Hierarchy"
        TOP["top_module"]
        TOP --> SUB["sub_inst"]
        SUB --> SIG["data_signal"]
    end

    subgraph "Python Handle Space"
        DUT_H["HierarchyObject (dut)"]
        SUB_H["HierarchyObject (dut.sub_inst)"]
        SIG_H["LogicArrayObject (dut.sub_inst.data_signal)"]
    end

    DUT_H -- "getattr / __getitem__" --> SUB_H
    SUB_H -- "getattr / __getitem__" --> SIG_H
```
**Sources:** [src/cocotb/handle.py:205-220](), [src/cocotb/handle.py:54]()

### Glossary Table

| Term | Definition | Code Pointer |
| :--- | :--- | :--- |
| **FLI** | Foreign Language Interface. Mentor Graphics (Siemens) proprietary C interface for VHDL. | `src/cocotb/share/lib/gpi/GpiCommon.cpp` |
| **VHPI** | VHDL Procedural Interface. IEEE standard C interface for VHDL simulators. | `src/cocotb/handle.py:112]() |
| **VPI** | Verilog Procedural Interface. IEEE standard C interface for Verilog/SystemVerilog. | `src/cocotb/handle.py:112]() |
| **PyGPI** | The Python C-extension that bridges the Python interpreter with the GPI C++ library. | `src/cocotb/simulator.pyi` |
| **RegressionManager** | Internal class that manages the discovery and execution of multiple tests. | [src/cocotb/regression.py:180-196]() |
| **Plusargs** | Command-line arguments passed to the simulator (e.g., `+WIDTH=10`). | [src/cocotb/__init__.py:71-75]() |
| **Discovery** | The process of traversing the HDL hierarchy to create Python handles. | [src/cocotb/handle.py:198-203]() |
| **Immediate** | A write operation that occurs immediately in simulation time without scheduling. | [src/cocotb/handle.py:52]() |
| **LogicArray** | A cocotb-specific data type representing multi-bit 9-state (X, Z, 0, 1, etc.) values. | [src/cocotb/types/_logic_array.py:1-40]() |

---

## Internal Architecture Terms

### Scheduler / Event Loop
The core engine that manages `Task` execution. It yields control back to the simulator when all active tasks are blocked on triggers and resumes tasks when triggers fire.
*   **Implementation:** `cocotb._event_loop.EventLoop` [src/cocotb/regression.py:27]()

### Test Manager
Responsible for the lifecycle of a single test, including setup, execution of the decorated function, and result reporting.
*   **Code Pointer:** `cocotb._test_manager.TestManager` [src/cocotb/regression.py:36]()

### Runner
A modern Python-based API for building HDL and launching simulations, replacing the traditional Makefile-based flow.
*   **Base Class:** `cocotb_tools.runner.Runner` [src/cocotb_tools/runner.py:210-225]()
*   **Factory:** `get_runner` [src/cocotb_tools/runner.py:120]()

### XUnit Reporter
Generates XML reports in the xUnit format, typically used for CI/CD integration to track test results.
*   **Code Pointer:** `cocotb._xunit_reporter.XUnitReporter` [src/cocotb/regression.py:38]()

### Task-Local Storage
A namespace (`Task.locals`) unique to each `Task`, allowing data to be stored without using global variables, similar to `threading.local`.
*   **Code Pointer:** `Task.locals` [src/cocotb/task.py:118-143]()

**Sources:** [src/cocotb/regression.py:1-50](), [src/cocotb/task.py:1-110](), [src/cocotb_tools/runner.py:1-210](), [src/cocotb/handle.py:1-100]()