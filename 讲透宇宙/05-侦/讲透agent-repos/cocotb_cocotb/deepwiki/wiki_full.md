# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/source/diagrams/svg/timing_model.svg](docs/source/diagrams/svg/timing_model.svg)
- [docs/source/glossary.rst](docs/source/glossary.rst)
- [docs/source/index.rst](docs/source/index.rst)
- [docs/source/library_reference.rst](docs/source/library_reference.rst)
- [docs/source/timing_model.rst](docs/source/timing_model.rst)
- [examples/simple_dff/.gitignore](examples/simple_dff/.gitignore)
- [examples/simple_dff/Makefile](examples/simple_dff/Makefile)
- [examples/simple_dff/dff.sv](examples/simple_dff/dff.sv)
- [examples/simple_dff/dff.vhdl](examples/simple_dff/dff.vhdl)
- [examples/simple_dff/test_dff.py](examples/simple_dff/test_dff.py)
- [src/cocotb/__init__.py](src/cocotb/__init__.py)
- [src/cocotb/_decorators.py](src/cocotb/_decorators.py)
- [src/cocotb/regression.py](src/cocotb/regression.py)

</details>



## Purpose and Scope

This document provides an overview of cocotb, a coroutine-based cosimulation framework for writing VHDL and Verilog testbenches in Python. It describes the high-level architecture, core components, execution model, and build systems that comprise the cocotb framework.

For detailed information about:
- Installing cocotb, see [Installation and Setup](#1.3)
- Writing tests and testbenches, see [Test Definition](#2)
- The scheduler and task system, see [Scheduler and Tasks](#3)
- Triggers for synchronization, see [Triggers](#4)
- Accessing and manipulating DUT signals, see [Handle System](#5)
- Simulator integration details, see [Simulator Integration](#7)
- Building and running tests, see [Building and Running Tests](#8)

**Sources**: [README.md:1-15](), [docs/source/index.rst:14-59]()

## What is cocotb?

cocotb is a Python framework that enables hardware verification engineers to test chip designs in Python instead of traditional HDL languages like VHDL or SystemVerilog [docs/source/index.rst:18-18](). The framework is built around Python's coroutine functionality, allowing engineers to write concurrent, event-driven testbenches using `async`/`await` syntax [docs/source/index.rst:51-56]().

Key characteristics:

- **Productivity**: Writing Python is fast and allows for massive code reuse [docs/source/index.rst:30-32]().
- **Interpreted**: Tests can be edited and re-run without recompiling the design or testbench [docs/source/index.rst:33-33]().
- **Integration**: Works with most popular simulators via procedural interfaces like VPI, VHPI, or FLI [docs/source/index.rst:53-54]().
- **License**: Provided under the Revised BSD License [docs/source/index.rst:43-44]().

**Sources**: [README.md:1-15](), [docs/source/index.rst:14-75]()

## System Architecture Overview

The following diagram bridges the high-level system components to the specific code entities used within the cocotb framework.

### Layered Architecture and Code Entities
```mermaid
graph TB
    subgraph "Python_Layer[Python Test Space]"
        TEST["@cocotb.test<br/>(src/cocotb/_decorators.py)"]
        DUT["dut handle<br/>(src/cocotb/handle.py)"]
        TRIG["await Trigger<br/>(src/cocotb/_base_triggers.py)"]
    end
    
    subgraph "Cocotb_Core[cocotb Core Engine]"
        REGMGR["RegressionManager<br/>(src/cocotb/regression.py)"]
        SCHED["EventLoop<br/>(src/cocotb/_event_loop.py)"]
        TASK["Task<br/>(src/cocotb/_test_manager.py)"]
    end
    
    subgraph "PyGPI_Bridge[PyGPI Bridge]"
        SIM_MOD["cocotb.simulator<br/>(C Extension)"]
    end
    
    subgraph "GPI_Abstraction[GPI - C/C++ Layer]"
        LIBGPI["libgpi<br/>(GPI Abstraction)"]
        VPI_IMPL["libcocotbvpi<br/>(Verilog)"]
        VHPI_IMPL["libcocotbvhpi<br/>(VHDL)"]
        FLI_IMPL["libcocotbfli<br/>(VHDL)"]
    end
    
    subgraph "Simulator_Space[HDL Simulator]"
        SIM_PROC["Simulator Process<br/>(Icarus/Questa/VCS/etc)"]
        DUT_RTL["Design Under Test"]
    end
    
    TEST --> REGMGR
    REGMGR --> SCHED
    SCHED --> TASK
    TASK --> TRIG
    DUT --> SIM_MOD
    TRIG --> SIM_MOD
    
    SIM_MOD --> LIBGPI
    LIBGPI --> VPI_IMPL
    LIBGPI --> VHPI_IMPL
    LIBGPI --> FLI_IMPL
    
    VPI_IMPL --> SIM_PROC
    VHPI_IMPL --> SIM_PROC
    FLI_IMPL --> SIM_PROC
    SIM_PROC --> DUT_RTL
```
**Sources**: [docs/source/index.rst:51-59](), [src/cocotb/regression.py:180-200](), [src/cocotb/__init__.py:11-37]()

## Core Python Components

The cocotb framework comprises several key modules that work together to provide the testing infrastructure:

| Module/Class | Purpose | Code Reference |
|--------------|---------|----------------|
| `RegressionManager` | Manages test discovery and execution order. | [src/cocotb/regression.py:180-226]() |
| `Test` | Represents a single cocotb test case and its metadata. | [src/cocotb/_decorators.py:24-87]() |
| `SimHandleBase` | Base class for all objects discovered in the HDL hierarchy. | [src/cocotb/handle.py:1-13]() |
| `Clock` | Utility class for driving clock signals on a DUT port. | [examples/simple_dff/test_dff.py:25-27]() |
| `Timer` | Trigger that expires after a specific simulation time. | [src/cocotb/regression.py:204-204]() |

For details, see [Key Concepts](#1.2).

**Sources**: [src/cocotb/regression.py:180-226](), [src/cocotb/_decorators.py:24-87](), [src/cocotb/__init__.py:102-109]()

## Test Execution Flow

The following sequence illustrates how cocotb initializes and executes a test, from simulator startup to test completion.

### Initialization and Execution Sequence
```mermaid
sequenceDiagram
    participant Sim as Simulator
    participant GPI as GPI Layer
    participant Reg as RegressionManager
    participant Loop as EventLoop
    participant Task as Task (User Test)

    Note over Sim: Loads cocotb libraries
    Sim->>GPI: Startup Bootstrap
    GPI->>Reg: Discover Tests (COCOTB_TEST_MODULES)
    Reg->>Reg: Filter Tests (COCOTB_TESTCASE)
    
    loop For each test
        Reg->>Loop: Schedule Test Task
        Loop->>Task: Start Coroutine
        Task->>GPI: Register Callback (await Trigger)
        GPI->>Sim: Arm Simulator Event
        Sim-->>GPI: Event Fired
        GPI-->>Loop: Callback Triggered
        Loop-->>Task: Resume Coroutine
        Task-->>Reg: Test Passed/Failed
    end
    
    Reg->>Reg: Write xUnit XML Results
```
**Sources**: [src/cocotb/regression.py:180-226](), [docs/source/timing_model.rst:27-38](), [docs/source/library_reference.rst:279-307]()

## Build and Execution Systems

cocotb supports two primary workflows for running simulations:

1.  **Makefile Build System**: The traditional approach using provided makefiles to compile HDL and launch the simulator [examples/simple_dff/Makefile:1-16]().
2.  **Python Runner**: A modern, programmatic API for building and testing designs directly from Python [examples/simple_dff/test_dff.py:45-63]().

### Example Python Runner Setup
The `get_runner` function is used to acquire a simulator-specific runner instance, which then handles the `build` and `test` phases [examples/simple_dff/test_dff.py:55-62]().

For details, see [Building and Running Tests](#8).

**Sources**: [examples/simple_dff/Makefile:1-16](), [examples/simple_dff/test_dff.py:45-66](), [docs/source/library_reference.rst:109-132]()

## Supported Simulators

cocotb interfaces with a wide variety of HDL simulators including:
- **Open Source**: Icarus Verilog, Verilator, GHDL, NVC.
- **Commercial**: Questa, Xcelium, VCS, Riviera-PRO, Active-HDL.

For details, see [Architecture](#1.1).

**Sources**: [docs/source/library_reference.rst:205-226](), [docs/source/index.rst:36-36]()

---

# Page: Architecture

# Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/library_reference_c.rst](docs/source/library_reference_c.rst)
- [docs/source/newsfragments/5207.change.rst](docs/source/newsfragments/5207.change.rst)
- [docs/source/newsfragments/5439.bugfix.rst](docs/source/newsfragments/5439.bugfix.rst)
- [src/cocotb/_init.py](src/cocotb/_init.py)
- [src/cocotb/share/include/gpi.h](src/cocotb/share/include/gpi.h)
- [src/cocotb/share/lib/gpi/GpiCbHdl.cpp](src/cocotb/share/lib/gpi/GpiCbHdl.cpp)
- [src/cocotb/share/lib/gpi/GpiCommon.cpp](src/cocotb/share/lib/gpi/GpiCommon.cpp)
- [src/cocotb/share/lib/gpi/dynload.cpp](src/cocotb/share/lib/gpi/dynload.cpp)
- [src/cocotb/share/lib/gpi/fli/FliCbHdl.cpp](src/cocotb/share/lib/gpi/fli/FliCbHdl.cpp)
- [src/cocotb/share/lib/gpi/fli/FliImpl.cpp](src/cocotb/share/lib/gpi/fli/FliImpl.cpp)
- [src/cocotb/share/lib/gpi/fli/FliImpl.hpp](src/cocotb/share/lib/gpi/fli/FliImpl.hpp)
- [src/cocotb/share/lib/gpi/gpi_priv.hpp](src/cocotb/share/lib/gpi/gpi_priv.hpp)
- [src/cocotb/share/lib/gpi/logging.cpp](src/cocotb/share/lib/gpi/logging.cpp)
- [src/cocotb/share/lib/gpi/vhpi/VhpiCbHdl.cpp](src/cocotb/share/lib/gpi/vhpi/VhpiCbHdl.cpp)
- [src/cocotb/share/lib/gpi/vhpi/VhpiImpl.hpp](src/cocotb/share/lib/gpi/vhpi/VhpiImpl.hpp)
- [src/cocotb/share/lib/gpi/vpi/VpiCbHdl.cpp](src/cocotb/share/lib/gpi/vpi/VpiCbHdl.cpp)
- [src/cocotb/share/lib/gpi/vpi/VpiImpl.cpp](src/cocotb/share/lib/gpi/vpi/VpiImpl.cpp)
- [src/cocotb/share/lib/gpi/vpi/VpiImpl.hpp](src/cocotb/share/lib/gpi/vpi/VpiImpl.hpp)
- [src/cocotb/share/lib/gpi/vpi/VpiSignal.cpp](src/cocotb/share/lib/gpi/vpi/VpiSignal.cpp)
- [src/cocotb/share/lib/pygpi/bind.cpp](src/cocotb/share/lib/pygpi/bind.cpp)
- [src/cocotb/share/lib/pygpi/embed.cpp](src/cocotb/share/lib/pygpi/embed.cpp)
- [src/cocotb/simulator.pyi](src/cocotb/simulator.pyi)
- [src/cocotb_tools/_coverage.py](src/cocotb_tools/_coverage.py)
- [src/cocotb_tools/pytest/_init.py](src/cocotb_tools/pytest/_init.py)
- [src/pygpi/entry.py](src/pygpi/entry.py)
- [tests/pytest/test_env.py](tests/pytest/test_env.py)

</details>



This page describes the high-level architecture of cocotb, explaining how Python testbenches interact with HDL simulators through various layers of abstraction. The architecture is designed to provide a consistent Python interface regardless of the simulator being used, while efficiently bridging between Python's coroutine-based concurrency model and hardware simulator event-driven execution.

## Core Architecture Overview

```mermaid
graph TD
    User["Python Testbench"] -->|uses| cocotb["cocotb Library"]
    cocotb -->|interacts with| HDL["HDL Simulator"]
    HDL -->|simulates| DUT["Design Under Test"]

    subgraph "cocotb Core Components"
        scheduler["Scheduler"]
        triggers["Trigger System"]
        handles["Handle System"]
        regression["Regression Manager"]
    end
    
    cocotb --- scheduler
    cocotb --- triggers
    cocotb --- handles
    cocotb --- regression

    subgraph "Simulator Interface (GPI)"
        GPI["Generic Programming Interface"]
        VPI["Verilog Procedural Interface (VPI)"]
        VHPI["VHDL Procedural Interface (VHPI)"]
        FLI["Foreign Language Interface (FLI)"]
    end
    
    cocotb -->|through PyGPI| GPI
    GPI --> VPI
    GPI --> VHPI
    GPI --> FLI
    
    VPI -->|connects to| HDL
    VHPI -->|connects to| HDL
    FLI -->|connects to| HDL
```

The architecture follows a layered approach:

1.  **User Layer**: Python testbenches written by users, using `async/await` coroutines and cocotb's API.
2.  **cocotb Core**: Provides the testing framework, including the `Scheduler`, `Trigger` system, and `Handle` system.
3.  **PyGPI Extension**: A Python extension module (often referred to as `simulator`) that provides the bridge between Python and the C++ GPI layer [src/cocotb/share/lib/pygpi/bind.cpp:25-25]().
4.  **GPI (Generic Programming Interface)**: A C++ abstraction layer that provides a unified interface for simulator-specific protocols [src/cocotb/share/include/gpi.h:10-32]().
5.  **Simulator-Specific Implementations**: Native implementations (VPI for Verilog, VHPI/FLI for VHDL) that communicate directly with the simulator's C API [src/cocotb/share/lib/gpi/GpiCommon.cpp:79-91]().

Sources:
- [src/cocotb/share/include/gpi.h:10-32]()
- [src/cocotb/share/lib/pygpi/bind.cpp:7-25]()
- [src/cocotb/share/lib/gpi/GpiCommon.cpp:142-183]()

## Initialization and Execution Flow

The initialization of cocotb is driven by the simulator. When the simulator starts, it loads the cocotb GPI implementation as a plugin.

```mermaid
sequenceDiagram
    participant Sim as HDL Simulator
    participant GPI as GPI (C++)
    participant PyGPI as PyGPI (Python Extension)
    participant Cocotb as cocotb (Python)
    
    Sim->>GPI: Load GPI Implementation
    GPI->>GPI: gpi_register_impl()
    GPI->>GPI: gpi_load_libs() (GPI_EXTRA)
    GPI->>GPI: gpi_load_users() (GPI_USERS)
    GPI->>PyGPI: Load PyGPI Entry Point
    PyGPI->>Cocotb: load_entry() (PYGPI_USERS)
    Cocotb->>Cocotb: init_package_from_simulation()
    Cocotb->>Cocotb: _setup_root_handle()
    Cocotb->>Cocotb: _run_regression()
```

### Key Initialization Functions
- `gpi_register_impl`: Registers a simulator-specific interface (e.g., VPI) with the GPI core [src/cocotb/share/lib/gpi/GpiCommon.cpp:79-91]().
- `load_entry`: Parses `PYGPI_USERS` to run Python initialization routines [src/pygpi/entry.py:10-43]().
- `init_package_from_simulation`: Sets up the global cocotb environment, including logging, random seeds, and the root DUT handle [src/cocotb/_init.py:30-63]().
- `_setup_root_handle`: Uses `cocotb.simulator.get_root_handle()` to find the top-level HDL module [src/cocotb/_init.py:201-216]().

Sources:
- [src/cocotb/_init.py:30-63]()
- [src/pygpi/entry.py:10-43]()
- [src/cocotb/share/lib/gpi/GpiCommon.cpp:185-215]()

## The GPI Abstraction Layer

The **Generic Programming Interface (GPI)** abstracts the differences between VPI (Verilog), VHPI (VHDL), and FLI (VHDL). It defines opaque handles for simulation objects and callbacks.

### GPI Data Structures
| C++ Entity | Role |
| :--- | :--- |
| `GpiObjHdl` | Base class for simulation objects (signals, modules) [src/cocotb/share/lib/gpi/gpi_priv.hpp:58-62](). |
| `GpiSignalObjHdl` | Extends `GpiObjHdl` with value get/set capabilities [src/cocotb/share/lib/gpi/gpi_priv.hpp:114-118](). |
| `GpiCbHdl` | Base class for simulator callbacks (timers, edges) [src/cocotb/share/lib/gpi/gpi_priv.hpp:145-148](). |
| `GpiIterator` | Interface for iterating over design hierarchy [src/cocotb/share/lib/gpi/gpi_priv.hpp:198-209](). |

### Simulator-to-Python Bridge
The bridge is implemented in `bind.cpp`, which defines the `simulator` Python module. It maps Python function calls to GPI C functions.

```mermaid
graph LR
    subgraph "Python (cocotb.simulator)"
        P_GET["get_root_handle()"]
        P_VAL["get_signal_val_binstr()"]
        P_CB["register_timed_callback()"]
    end

    subgraph "C++ (PyGPI / simulator module)"
        C_ROOT["get_root_handle()"]
        C_VAL["get_signal_val_binstr()"]
        C_CB["register_timed_callback()"]
    end

    subgraph "GPI (C++ API)"
        G_ROOT["gpi_get_root_handle()"]
        G_VAL["GpiSignalObjHdl::get_signal_value_binstr()"]
        G_CB["GpiCbHdl::arm()"]
    end

    P_GET --> C_ROOT --> G_ROOT
    P_VAL --> C_VAL --> G_VAL
    P_CB --> C_CB --> G_CB
```

Sources:
- [src/cocotb/share/lib/pygpi/bind.cpp:82-93]()
- [src/cocotb/share/lib/gpi/gpi_priv.hpp:58-140]()
- [src/cocotb/share/include/gpi.h:152-215]()

## Callback Mechanism

The interaction between the simulator and the Python scheduler relies on a callback mechanism. When a coroutine `awaits` a trigger, cocotb registers a callback with the simulator.

1.  **Trigger Priming**: A `Trigger` calls a `register_*_callback` function in the `simulator` module [src/cocotb/simulator.pyi:87-99]().
2.  **GPI Registration**: The GPI implementation (e.g., `VhpiCbHdl`) registers the event with the simulator API (e.g., `vhpi_register_cb`) [src/cocotb/share/lib/gpi/vhpi/VhpiCbHdl.cpp:69-88]().
3.  **Simulator Fire**: When the event occurs, the simulator calls the GPI's C handler (e.g., `handle_vhpi_callback`) [src/cocotb/share/lib/gpi/vhpi/VhpiCbHdl.cpp:14-38]().
4.  **Python React**: The GPI handler calls `handle_gpi_callback` in the PyGPI layer, which invokes the Python scheduler's react function [src/cocotb/share/lib/pygpi/bind.cpp:163-196]().

### Python Callback Management
The `PythonCallback` struct in C++ stores the Python function and arguments to be executed when a simulator event fires [src/cocotb/share/lib/pygpi/bind.cpp:28-44]().

Sources:
- [src/cocotb/share/lib/pygpi/bind.cpp:163-196]()
- [src/cocotb/share/lib/gpi/vhpi/VhpiCbHdl.cpp:14-38]()
- [src/cocotb/simulator.pyi:87-99]()

## Handle and Object Model

cocotb uses a proxy object model to represent HDL design elements in Python.

- **Handles**: Python objects (e.g., `HierarchyObject`, `LogicObject`) hold a reference to a `gpi_sim_hdl` [src/cocotb/simulator.pyi:50-76]().
- **Discovery**: Objects are discovered lazily or via iteration. The `GpiHandleStore` ensures that multiple requests for the same HDL object return the same pointer [src/cocotb/share/lib/gpi/GpiCommon.cpp:26-61]().
- **Values**: Reading a signal involves a call to `get_signal_val_binstr` (or similar), which traverses the layers down to the simulator's memory space [src/cocotb/simulator.pyi:62-65]().

Sources:
- [src/cocotb/share/lib/gpi/GpiCommon.cpp:26-61]()
- [src/cocotb/simulator.pyi:50-76]()
- [src/cocotb/_init.py:77-100]()

---

# Page: Key Concepts

# Key Concepts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/coroutines.rst](docs/source/coroutines.rst)
- [docs/source/developing.rst](docs/source/developing.rst)
- [docs/source/diagrams/svg/timing_model.svg](docs/source/diagrams/svg/timing_model.svg)
- [docs/source/glossary.rst](docs/source/glossary.rst)
- [docs/source/index.rst](docs/source/index.rst)
- [docs/source/newsfragments/5483.feature.rst](docs/source/newsfragments/5483.feature.rst)
- [docs/source/timing_model.rst](docs/source/timing_model.rst)
- [docs/source/troubleshooting.rst](docs/source/troubleshooting.rst)
- [src/cocotb/handle.py](src/cocotb/handle.py)
- [tests/designs/sample_module/sample_module.sv](tests/designs/sample_module/sample_module.sv)
- [tests/designs/sample_module/sample_module.vhdl](tests/designs/sample_module/sample_module.vhdl)
- [tests/designs/sample_module/sample_module_1.vhdl](tests/designs/sample_module/sample_module_1.vhdl)
- [tests/test_cases/test_cocotb/test_handle.py](tests/test_cases/test_cocotb/test_handle.py)
- [tests/test_cases/test_discovery/test_discovery.py](tests/test_cases/test_discovery/test_discovery.py)

</details>



This page defines the fundamental concepts and terminology used throughout cocotb. Understanding these concepts is essential for writing and debugging testbenches. For details on writing tests, see [Test Definition](#2). For details on the scheduler implementation, see [Scheduler and Tasks](#3). For simulator integration details, see [Simulator Integration](#7).

## Overview

cocotb is a **co**routine-based **co**simulation **t**estbench environment [docs/source/index.rst:51](). It is built around several core concepts:

- **DUT (Device Under Test)**: The HDL design being verified [docs/source/glossary.rst:37-38]().
- **Handles**: Python objects representing simulator objects such as signals, variables, and hierarchical blocks [src/cocotb/handle.py:64-77]().
- **Coroutines**: Async functions that can be suspended and resumed [docs/source/glossary.rst:23-28]().
- **Tasks**: Cocotb objects that wrap coroutines for concurrent execution [docs/source/coroutines.rst:12-14]().
- **Triggers**: Awaitable objects used to synchronize with simulation events [docs/source/glossary.rst:33-35]().
- **Simulation Phases**: Specific points in a simulation time step (e.g., ReadOnly, ReadWrite) [docs/source/coroutines.rst:71-77]().

## The Device Under Test (DUT)

The **DUT** (Device Under Test) or **DUV** (Design Under Verification) is the top-level HDL module or entity instantiated in the simulator [docs/source/glossary.rst:37-41](). cocotb provides access to the DUT through a special `dut` object passed to test functions decorated with `@cocotb.test`.

```mermaid
graph TB
    subgraph "Natural Language Space"
        DUT_NL["Device Under Test"]
        TOP_NL["Top-level HDL Module"]
    end

    subgraph "Code Entity Space"
        DECORATOR["@cocotb.test"]
        DUT_ARG["dut argument"]
        HANDLE_OBJ["HierarchyObject"]
        SIM_OBJ["cocotb.simulator.sim_obj"]
    end
    
    DECORATOR -->|"passes"| DUT_ARG
    DUT_ARG -->|"is instance of"| HANDLE_OBJ
    HANDLE_OBJ -->|"wraps"| SIM_OBJ
    DUT_NL --- TOP_NL
    TOP_NL --- SIM_OBJ
```

The `dut` object is a hierarchical handle (typically `HierarchyObject`) that allows traversing the design hierarchy using Python attribute access [src/cocotb/handle.py:205-220]().

**Sources:**
- [docs/source/glossary.rst:37-41]()
- [src/cocotb/handle.py:205-220]()
- [docs/source/index.rst:51-57]()

## Simulator Objects and Handles

A **simulator object** is an addressable element from the DUT, such as a signal, variable, or hierarchical element [docs/source/glossary.rst:100-102](). cocotb uses **handles** to provide a Pythonic interface to these objects.

### Handle Hierarchy

Handles are organized into a class hierarchy based on the capabilities of the underlying HDL object.

```mermaid
graph TB
    SimHandleBase["SimHandleBase<br/>(src/cocotb/handle.py)"]
    HierarchyObject["HierarchyObject<br/>(Scopes/Modules)"]
    HierarchyArrayObject["HierarchyArrayObject<br/>(Generate loops)"]
    ValueObjectBase["ValueObjectBase<br/>(Has .value)"]
    LogicObject["LogicObject<br/>(Single bit)"]
    LogicArrayObject["LogicArrayObject<br/>(Vectors)"]
    
    SimHandleBase --> HierarchyObject
    SimHandleBase --> HierarchyArrayObject
    SimHandleBase --> ValueObjectBase
    ValueObjectBase --> LogicObject
    ValueObjectBase --> LogicArrayObject
    
    subgraph "Key Properties"
        SimHandleBase --- P1["_name, _path, _type"]
        ValueObjectBase --- P2["value"]
    end
```

**Key Classes:**
- `SimHandleBase`: The abstract base class for all simulation objects [src/cocotb/handle.py:64]().
- `HierarchyObject`: Used for modules and named scopes [src/cocotb/handle.py:261]().
- `ValueObjectBase`: Base for objects with data values (signals/variables) [src/cocotb/handle.py:365]().
- `LogicObject`: Represents single-bit nets/regs, returning `Logic` types [src/cocotb/handle.py:461]().
- `LogicArrayObject`: Represents multi-bit vectors, returning `LogicArray` types [src/cocotb/handle.py:488]().

### Discovery and Access
Handles can be accessed via attribute access (`dut.mysignal`) or dictionary-style indexing (`dut["_underscore_name"]`) [tests/test_cases/test_cocotb/test_handle.py:183-199](). Accessing a missing signal raises an `AttributeError` [tests/test_cases/test_discovery/test_discovery.py:197-200]().

**Sources:**
- [src/cocotb/handle.py:64-500]()
- [docs/source/glossary.rst:100-102]()
- [tests/test_cases/test_cocotb/test_handle.py:183-199]()

## Coroutines, Tasks, and Triggers

cocotb uses Python's `async`/`await` syntax to manage simulation concurrency.

### Coroutines and Tasks
- **Coroutine Function**: An `async def` function that returns a coroutine object when called [docs/source/glossary.rst:18-21]().
- **Coroutine**: A suspendable object. It does not run immediately; it must be `await`ed or scheduled [docs/source/glossary.rst:23-28]().
- **Task**: A coroutine scheduled for concurrent execution via `cocotb.start_soon()` [docs/source/coroutines.rst:102-104]().

### Triggers
A **Trigger** is an awaitable object that blocks a task until a simulation event occurs [docs/source/glossary.rst:33-35]().

```mermaid
graph LR
    subgraph "Natural Language"
        WAIT_NL["Wait for clock"]
        ADV_NL["Advance time"]
    end

    subgraph "Code Entities"
        RE["RisingEdge(dut.clk)"]
        TM["Timer(10, 'ns')"]
        AWAIT["await keyword"]
        SCHED["cocotb.scheduler"]
    end

    WAIT_NL --- RE
    ADV_NL --- TM
    RE --> AWAIT
    TM --> AWAIT
    AWAIT -->|"yields to"| SCHED
```

| Trigger Type | Implementation | Description |
| :--- | :--- | :--- |
| **Edge** | `RisingEdge`, `FallingEdge` | Resume on signal transitions [docs/source/coroutines.rst:65-66](). |
| **Timing** | `Timer` | Resume after specific simulation time [docs/source/coroutines.rst:73](). |
| **Phase** | `ReadOnly`, `ReadWrite` | Resume in specific simulation phases [docs/source/coroutines.rst:74-75](). |
| **Sync** | `Event`, `Lock` | Inter-task synchronization [docs/source/coroutines.rst:90-91](). |

**Sources:**
- [docs/source/glossary.rst:18-35]()
- [docs/source/coroutines.rst:9-104]()

## Simulation Timing and Phases

Simulation time advances only when cocotb yields control back to the simulator.

### Time Steps and Evaluation Cycles
- **Time Step**: A discrete point in simulation time [docs/source/glossary.rst:74]().
- **Evaluation Cycle**: An iteration within a time step where HDL and cocotb code execute in response to events [docs/source/glossary.rst:77-80]().

### Read-Only and Read-Write Phases
- `ReadOnly`: A phase where signal values are stable and assignments are prohibited [docs/source/coroutines.rst:74]().
- `ReadWrite`: A phase where values can be modified before the next delta cycle or time step [docs/source/coroutines.rst:75]().

**Sources:**
- [docs/source/glossary.rst:74-80]()
- [docs/source/coroutines.rst:71-77]()

## Terminology: Driving vs. Depositing

cocotb distinguishes between different ways of updating HDL values:

- **Deposit**: Setting a value once. This can be **Inertial** (at the end of the delta cycle) or **No-delay** (immediate) [docs/source/glossary.rst:91-93]().
- **Force**: Overriding the HDL logic to lock a signal to a specific value [docs/source/glossary.rst:94-95]().
- **Release**: Removing a previous `Force` [docs/source/glossary.rst:97-98]().
- **Driving**: Continuous assignment (cocotb cannot "drive" in the HDL sense; it only deposits or forces) [docs/source/glossary.rst:88-90]().

**Implementation Classes (from [src/cocotb/handle.py]()):**
- `Deposit`: Standard assignment [src/cocotb/handle.py:643]().
- `Immediate`: No-delay deposit [src/cocotb/handle.py:649]().
- `Force`: Forcing a value [src/cocotb/handle.py:655]().
- `Release`: Releasing a force [src/cocotb/handle.py:661]().

**Sources:**
- [docs/source/glossary.rst:81-98]()
- [src/cocotb/handle.py:643-661]()

---

# Page: Installation and Setup

# Installation and Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.codecov.yml](.codecov.yml)
- [.devcontainer/Dockerfile](.devcontainer/Dockerfile)
- [.devcontainer/README.md](.devcontainer/README.md)
- [.devcontainer/devcontainer.json](.devcontainer/devcontainer.json)
- [.devcontainer/post-create.sh](.devcontainer/post-create.sh)
- [.github/generate-envs.py](.github/generate-envs.py)
- [LICENSE](LICENSE)
- [README.md](README.md)
- [docs/source/extensions.rst](docs/source/extensions.rst)
- [docs/source/install.rst](docs/source/install.rst)
- [docs/source/install_devel.rst](docs/source/install_devel.rst)
- [docs/source/newsfragments/5057.feature.rst](docs/source/newsfragments/5057.feature.rst)
- [docs/source/platform_support.rst](docs/source/platform_support.rst)
- [examples/adder/hdl/adder.sv](examples/adder/hdl/adder.sv)
- [examples/matrix_multiplier/hdl/matrix_multiplier.sv](examples/matrix_multiplier/hdl/matrix_multiplier.sv)
- [examples/matrix_multiplier/tests/Makefile](examples/matrix_multiplier/tests/Makefile)
- [examples/mixed_language/hdl/endian_swapper.sv](examples/mixed_language/hdl/endian_swapper.sv)
- [examples/mixed_language/hdl/endian_swapper.vhdl](examples/mixed_language/hdl/endian_swapper.vhdl)
- [examples/mixed_language/hdl/toplevel.vhdl](examples/mixed_language/hdl/toplevel.vhdl)
- [examples/mixed_signal/tests/vcsAD.init](examples/mixed_signal/tests/vcsAD.init)
- [examples/simple_dff/.gitignore](examples/simple_dff/.gitignore)
- [examples/simple_dff/Makefile](examples/simple_dff/Makefile)
- [examples/simple_dff/dff.sv](examples/simple_dff/dff.sv)
- [examples/simple_dff/dff.vhdl](examples/simple_dff/dff.vhdl)
- [examples/simple_dff/test_dff.py](examples/simple_dff/test_dff.py)
- [tests/designs/array_module/array_module.sv](tests/designs/array_module/array_module.sv)
- [tests/designs/array_module/array_module_pack.vhd](tests/designs/array_module/array_module_pack.vhd)
- [tests/designs/uart2bus/top/verilog_toplevel.sv](tests/designs/uart2bus/top/verilog_toplevel.sv)
- [tests/test_cases/test_iteration_verilog/endian_swapper.sv](tests/test_cases/test_iteration_verilog/endian_swapper.sv)

</details>



This page guides users through installing cocotb (both stable and development versions), verifying the installation, and performing initial configuration. cocotb is a framework for verifying VHDL and Verilog designs using Python.

---

## Prerequisites

cocotb requires different dependencies depending on whether you are installing the stable release or the development version. Only 64-bit Python and 64-bit simulators are officially supported [docs/source/platform_support.rst:105-135]().

### Stable Version Prerequisites

The stable version of cocotb requires:

| Component | Version | Notes |
|-----------|---------|-------|
| Python | 3.9+ | CPython only; PyPy/Jython not supported [docs/source/platform_support.rst:22-31]() |
| libpython | 3.9+ | Must match the Python version [docs/source/install.rst:27-28]() |
| GNU Make | 3+ | Required for Makefile-based projects [docs/source/install.rst:40-44]() |
| Simulator | Various | See [Simulator Support](#7.2) |

**Operating System Requirements:**
- **Linux**: Supported on RHEL 8/9/10 and Ubuntu 22.04/24.04 LTS [docs/source/platform_support.rst:47-60]().
- **Windows**: Windows 10/11 x86_64. Recommended to use WSL or Conda [docs/source/platform_support.rst:67-71]().
- **macOS**: macOS 14/15 (Sonoma/Sequoia) on both x86_64 and ARM64 [docs/source/platform_support.rst:73-79]().

### Development Version Prerequisites

Installing from source or the development branch requires building C++ extensions [docs/source/install_devel.rst:29-30]():

| Component | Version | Notes |
|-----------|---------|-------|
| Python Dev Headers | 3.9+ | `python3-dev` or `python3-devel` [docs/source/install_devel.rst:34-35]() |
| C++ Compiler | GCC 4.8.1+, Clang 3.3+, or MSVC 14.21+ [docs/source/install_devel.rst:35]() | |
| libstdc++-static | | Linux only (e.g., `libstdc++-static` on Red Hat) [docs/source/install_devel.rst:36-39]() |

**Sources:** [docs/source/install.rst:25-80](), [docs/source/install_devel.rst:29-95](), [docs/source/platform_support.rst:19-80]()

---

## Installation Paths

The following diagram maps the installation process to the corresponding system entities and requirements.

**Installation Flow and Entity Mapping**
```mermaid
flowchart TD
    START["User Installation Decision"]
    
    STABLE["Install Stable Version"]
    DEV["Install Development Version"]
    
    PIP_STABLE["pip install cocotb"]
    PKG["Package Manager<br/>(e.g., guix install python-cocotb)"]
    
    PREREQ_DEV["Install Build Tools<br/>(gcc, g++, python3-dev)"]
    CLONE["git clone cocotb/cocotb"]
    BUILD["pip install -e ."]
    
    VERIFY["Verify:<br/>cocotb-config --version"]
    
    RUNNER["cocotb_tools.runner<br/>(get_runner)"]
    MAKEFILE["Makefile.sim<br/>(cocotb-config --makefiles)"]
    
    START --> STABLE
    START --> DEV
    
    STABLE --> PIP_STABLE
    STABLE --> PKG
    
    DEV --> PREREQ_DEV
    PREREQ_DEV --> CLONE
    CLONE --> BUILD
    
    PIP_STABLE --> VERIFY
    PKG --> VERIFY
    BUILD --> VERIFY
    
    VERIFY --> RUNNER
    VERIFY --> MAKEFILE
```

**Sources:** [docs/source/install.rst:11-16](), [docs/source/install.rst:118-130](), [docs/source/install_devel.rst:97-118](), [examples/simple_dff/test_dff.py:12-12]()

---

## Installing the Stable Version

### Using pip

The officially recommended method for stable releases [docs/source/install.rst:11-13]():

```bash
# Install latest stable version
pip install cocotb

# Install specific version (e.g. 1.9.0)
pip install "cocotb~=1.9.0"
```

### Alternative Package Managers

cocotb is available via third-party package managers for specific environments [docs/source/install.rst:132-146]():

*   **Guix**: `guix install python-cocotb`
*   **Conda (Windows)**: `conda install -c msys2 m2-base m2-make` (for build tools)

**Sources:** [docs/source/install.rst:11-146]()

---

## Installing the Development Version

### Build Prerequisites by OS

**Linux (Debian/Ubuntu):**
```bash
sudo apt-get install make gcc g++ python3 python3-dev python3-pip
```
[docs/source/install_devel.rst:66-72]()

**Linux (Red Hat/RHEL):**
```bash
# RHEL 9 requires CodeReady Linux Builder for libstdc++-static
sudo subscription-manager repos --enable codeready-builder-for-rhel-9-$(arch)-rpms
sudo yum install make gcc gcc-c++ libstdc++-devel libstdc++-static python3 python3-devel python3-pip
```
[docs/source/install_devel.rst:74-88]()

### Installation Commands

You can install directly from the GitHub master branch or a local clone [docs/source/install_devel.rst:97-118]():

```bash
# Direct from GitHub
pip install git+https://github.com/cocotb/cocotb@master

# Local editable install (for development)
pip install -e ./path/to/cocotb
```

### Passing Compiler Flags

Additional flags for C++ libraries (VPI/VHPI/FLI) can be passed during the `pip install` process using environment variables [docs/source/install_devel.rst:132-146]():

```bash
CFLAGS="-O2 -g" LDFLAGS="-O2 -g" pip install git+https://github.com/cocotb/cocotb@master
```

**Sources:** [docs/source/install_devel.rst:66-146]()

---

## Post-Installation Verification

### The cocotb-config Utility

Verification is performed using the `cocotb-config` tool. If this command is not found, ensure your Python script directory is in your `PATH` [docs/source/install.rst:121-130]().

**Command Line Verification**
```bash
# Check version
cocotb-config --version

# Find Makefile directory
cocotb-config --makefiles

# Find Python executable path
cocotb-config --python-bin
```

### Initial Setup Example (D-Flip-Flop)

A standard "First Steps" example involves a simple D-Flip-Flop. This utilizes the `cocotb_tools.runner` to manage the simulation [examples/simple_dff/test_dff.py:45-63]().

**Code-to-System Mapping: Runner and Simulator Interaction**
```mermaid
graph LR
    subgraph "Python Space"
        TEST["test_dff.py"]
        RUNNER_API["cocotb_tools.runner.get_runner(sim)"]
        TEST_DECORATOR["@cocotb.test()"]
    end
    
    subgraph "HDL Space"
        DUT["dff.sv / dff.vhdl"]
    end
    
    subgraph "Simulator Space"
        SIM_EXE["iverilog / ghdl / verilator"]
        GPI["GPI (VPI/VHPI/FLI)"]
    end
    
    TEST --> RUNNER_API
    RUNNER_API -- "build/test" --> SIM_EXE
    SIM_EXE -- "loads" --> GPI
    GPI -- "triggers" --> TEST_DECORATOR
    TEST_DECORATOR -- "d.value = val" --> DUT
```

**Sources:** [examples/simple_dff/test_dff.py:9-12](), [examples/simple_dff/test_dff.py:45-63](), [examples/simple_dff/dff.sv:6-15]()

---

## Development Container Support

For a consistent environment, cocotb provides a Dev Container configuration [README.md:1-15]().

1.  **Prerequisites**: Docker and VS Code with "Remote - Containers" extension.
2.  **Usage**: Open the cocotb repository in VS Code; it will prompt to "Reopen in Container".
3.  **Content**: The container includes pre-installed dependencies (Python, compilers) and potentially free simulators like Icarus Verilog or GHDL for immediate testing.

**Sources:** [README.md:1-15](), [.github/generate-envs.py:39-181]() (describing CI environments similar to dev containers).

---

# Page: Test Definition

# Test Definition

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/library_reference.rst](docs/source/library_reference.rst)
- [docs/source/newsfragments/5357.feature.rst](docs/source/newsfragments/5357.feature.rst)
- [docs/source/newsfragments/5392.feature.rst](docs/source/newsfragments/5392.feature.rst)
- [src/cocotb/__init__.py](src/cocotb/__init__.py)
- [src/cocotb/_decorators.py](src/cocotb/_decorators.py)
- [src/cocotb/regression.py](src/cocotb/regression.py)
- [tests/pytest_plugin/test_end_test.py](tests/pytest_plugin/test_end_test.py)
- [tests/pytest_plugin/test_fixture.py](tests/pytest_plugin/test_fixture.py)
- [tests/pytest_plugin/test_sample_module.py](tests/pytest_plugin/test_sample_module.py)
- [tests/test_cases/test_cocotb/test_tests.py](tests/test_cases/test_cocotb/test_tests.py)
- [tests/test_cases/test_failure/Makefile](tests/test_cases/test_failure/Makefile)
- [tests/test_cases/test_failure/test_failure.py](tests/test_cases/test_failure/test_failure.py)

</details>



**Purpose and Scope:** This page explains how to define cocotb tests using the `@cocotb.test` decorator and related mechanisms. It covers the basic structure of tests, test classes, parametrization, and the relationship between test functions and their execution. For detailed information on decorator parameters (timeout, expect_fail, skip, etc.), see [Test Decorators](#2.1). For how tests are discovered, filtered, and executed, see [Test Execution and Regression](#2.2). For information on the scheduler and task execution, see [Scheduler and Tasks](#3).

---

## Basic Test Structure

A cocotb test is an asynchronous coroutine function decorated with `@cocotb.test`. Tests receive the Device Under Test (DUT) as their first parameter and use `await` to synchronize with simulation events.

**Minimal Test Example:**
```python
import cocotb
from cocotb.triggers import Timer

@cocotb.test()
async def my_first_test(dut):
    """Simple test that waits and writes a signal"""
    await Timer(10, "ns")
    dut.signal.value = 1
```

**Test Function Requirements:**
- Must be an `async def` function (coroutine) [src/cocotb/_decorators.py:73]()
- Must accept `dut` as the first positional parameter [src/cocotb/_decorators.py:66]()
- Must be decorated with `@cocotb.test` or `@cocotb.test()` [src/cocotb/_decorators.py:248-249]()
- Should return `None` (implicitly or explicitly) [tests/test_cases/test_cocotb/test_tests.py:37-39]()
- Can accept additional keyword arguments if using parametrization [src/cocotb/_decorators.py:178-180]()

**Sources:** [src/cocotb/_decorators.py:24-106](), [src/cocotb/_decorators.py:248-251](), [tests/test_cases/test_cocotb/test_tests.py:37-39]()

---

## The Test Decorator

The `@cocotb.test` decorator can be used in two forms:

**Form 1: Without Parameters**
```python
@cocotb.test
async def simple_test(dut):
    pass
```

**Form 2: With Parameters**
```python
@cocotb.test(timeout_time=100, timeout_unit="ns", expect_fail=False)
async def configured_test(dut):
    pass
```

When applied, the decorator creates a `Test` object that wraps the test function and stores its configuration.

**Sources:** [src/cocotb/_decorators.py:24-104](), [tests/test_cases/test_cocotb/test_tests.py:192-195]()

---

## Test Class Structure

The `Test` class is the core container for test metadata.

### Entity Relationship Diagram

```mermaid
classDiagram
    class Test {
        +func: Callable
        +name: str
        +module: str
        +doc: Optional~str~
        +timeout: Optional~tuple~
        +expect_fail: bool
        +expect_error: tuple
        +skip: bool
        +stage: int
        +fullname: str
    }
    
    class TestGenerator {
        +func: TestFuncType
        +options: list
        +generate_tests() Iterable~Test~
    }
    
    class RegressionManager {
        +total_tests: int
        +count: int
        +passed: int
        +failures: int
        +register_test(test)
        +discover_tests(modules)
    }
    
    TestGenerator --> Test : "yields multiple"
    RegressionManager --> Test : "manages"
```

**Test Class:** The `Test` class ([src/cocotb/_decorators.py:24-104]()) stores the following metadata:

| Field | Purpose |
|-------|---------|
| `func` | The actual test coroutine function |
| `name` | Test identifier (defaults to `__qualname__`) |
| `module` | Module containing the test |
| `timeout` | Simulation time duration before forced failure |
| `expect_fail` | Whether test failure indicates success |
| `expect_error` | Tuple of expected exception types |
| `skip` | Whether to skip this test in regression |
| `stage` | Execution ordering stage |
| `fullname` | Fully qualified name (`module.name`) |

**Sources:** [src/cocotb/_decorators.py:24-104](), [src/cocotb/regression.py:180-226]()

---

## Test Discovery and Registration

Tests are discovered through the `COCOTB_TEST_MODULES` environment variable, which specifies comma-separated Python module names.

**Test Discovery Flow:**

```mermaid
sequenceDiagram
    participant ENV as "Environment Variables"
    participant RM as "RegressionManager"
    participant Modules as "Python Modules"
    participant TG as "TestGenerator / Test"
    
    ENV->>RM: "COCOTB_TEST_MODULES=mod1,mod2"
    RM->>Modules: "import_module(name)"
    Modules->>TG: "@cocotb.test creates entities"
    RM->>RM: "discover_tests()"
    RM->>RM: "Apply COCOTB_TEST_FILTER"
    RM->>RM: "Sort by stage and definition order"
```

**Discovery Process:**
1. **Read COCOTB_TEST_MODULES** - Environment variable containing comma-separated module names [docs/source/library_reference.rst:279-289]()
2. **Import Modules** - Modules are loaded into the Python environment [src/cocotb/regression.py:21]()
3. **Collect Test Objects** - `RegressionManager` finds all `Test` and `TestGenerator` instances [src/cocotb/regression.py:180-196]()
4. **Apply Filters** - `COCOTB_TEST_FILTER` regex pattern filters the test list [src/cocotb/regression.py:224]()
5. **Sort Tests** - Tests are ordered by their `stage` attribute, then by definition order [src/cocotb/_decorators.py:86]()

**Sources:** [src/cocotb/regression.py:180-226](), [docs/source/library_reference.rst:279-304]()

---

## Test Parametrization

The `@cocotb.parametrize` decorator generates multiple test instances from a single test function by varying parameter values.

**Basic Parametrization:**
```python
@cocotb.test()
@cocotb.parametrize(
    width=[8, 16, 32],
    signed=[True, False]
)
async def test_arithmetic(dut, width, signed):
    # Test runs 6 times (3 widths × 2 signed values)
    pass
```

**Test Generation Logic:**
The `TestGenerator` class ([src/cocotb/_decorators.py:109-190]()) handles the Cartesian product of all provided options. It yields individual `Test` objects with unique names, such as `test_arithmetic/width=8/signed=True`.

**Sources:** [src/cocotb/_decorators.py:109-190](), [docs/source/library_reference.rst:250]()

---

## Test Lifecycle and Results

Tests can pass, fail, or be skipped. Cocotb also supports expected failures and errors.

**Outcome Handling:**
- **Pass:** Function returns or `cocotb.pass_test()` is called [src/cocotb/__init__.py:12]().
- **Fail:** An `AssertionError` is raised [src/cocotb/regression.py:59]().
- **Error:** An unhandled exception occurs [src/cocotb/regression.py:58]().
- **Timeout:** The simulation time exceeds the `timeout` parameter [src/cocotb/_decorators.py:46-50]().
- **Immediate End:** `cocotb.end_test()` terminates the test immediately without forcing a pass or fail [src/cocotb/__init__.py:12]().

**Special Result Markers:**
- `expect_fail`: Inverts the pass/fail result for functional checks [src/cocotb/_decorators.py:51-54]().
- `expect_error`: Pass only if specific exception types are raised [src/cocotb/_decorators.py:56-57]().
- `xfail`: Mark a test as an expected failure [src/cocotb/__init__.py:36]().
- `skipif`: Skip the test if a condition is met [src/cocotb/__init__.py:31]().

**Sources:** [src/cocotb/regression.py:58-61](), [src/cocotb/_decorators.py:46-66](), [src/cocotb/__init__.py:12-36](), [tests/test_cases/test_failure/test_failure.py:16-59]()

---

## Task Management Within Tests

Tests can spawn concurrent tasks using `cocotb.start_soon()` or `cocotb.create_task()`.

| Function | Purpose |
|----------|---------|
| `start_soon(coro)` | Schedules a coroutine to run as a task concurrently with the test [src/cocotb/__init__.py:33](). |
| `create_task(coro)` | Creates a task object without immediate scheduling [src/cocotb/__init__.py:23](). |

For more details on task management, see [Tasks and Coroutines](#3.1).

**Sources:** [src/cocotb/__init__.py:12-34](), [src/cocotb/_test_manager.py:12]()

---

## Child Pages
- [Test Decorators](#2.1) — Detailed reference for `@cocotb.test`, `@cocotb.parametrize`, and conditional markers.
- [Test Execution and Regression](#2.2) — Deep dive into `RegressionManager`, test discovery, and result reporting.

**Sources:** [src/cocotb/regression.py:180-226](), [src/cocotb/_decorators.py:24-104]()

---

# Page: Test Decorators

# Test Decorators

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/library_reference.rst](docs/source/library_reference.rst)
- [docs/source/newsfragments/5380.feature.rst](docs/source/newsfragments/5380.feature.rst)
- [examples/matrix_multiplier/tests/matrix_multiplier_tests.py](examples/matrix_multiplier/tests/matrix_multiplier_tests.py)
- [src/cocotb/__init__.py](src/cocotb/__init__.py)
- [src/cocotb/_decorators.py](src/cocotb/_decorators.py)
- [src/cocotb/_test_factory.py](src/cocotb/_test_factory.py)
- [src/cocotb/_utils.py](src/cocotb/_utils.py)
- [src/cocotb/regression.py](src/cocotb/regression.py)
- [src/cocotb/types/_range.py](src/cocotb/types/_range.py)
- [tests/pytest/test_parameterize.py](tests/pytest/test_parameterize.py)
- [tests/pytest/test_range.py](tests/pytest/test_range.py)
- [tests/test_cases/test_cocotb/test_queues.py](tests/test_cases/test_cocotb/test_queues.py)
- [tests/test_cases/test_cocotb/test_testfactory.py](tests/test_cases/test_cocotb/test_testfactory.py)
- [tests/test_cases/test_skip/Makefile](tests/test_cases/test_skip/Makefile)
- [tests/test_cases/test_skip/test_skip.py](tests/test_cases/test_skip/test_skip.py)
- [tests/test_cases/test_skipped_explicitly_run/Makefile](tests/test_cases/test_skipped_explicitly_run/Makefile)
- [tests/test_cases/test_skipped_explicitly_run/test_skipped_explicitly_run.py](tests/test_cases/test_skipped_explicitly_run/test_skipped_explicitly_run.py)
- [tests/test_cases/test_xfail/Makefile](tests/test_cases/test_xfail/Makefile)
- [tests/test_cases/test_xfail/test_xfail.py](tests/test_cases/test_xfail/test_xfail.py)

</details>



This page describes the decorator-based system for defining tests in cocotb. Test decorators transform ordinary Python async functions into test objects that can be discovered and executed by the `RegressionManager`.

## Overview

Cocotb provides several primary decorators for test definition and control. These decorators are used to mark coroutines as tests, generate multiple test variants, or conditionally skip tests.

| Decorator | Purpose | Result Type |
|-----------|---------|-------------|
| `@cocotb.test` | Mark a coroutine function as a test | `Test` object |
| `@cocotb.parametrize` | Generate multiple test variants with different parameters | `TestGenerator` object |
| `@cocotb.skipif` | Conditionally skip a test based on a boolean condition | Decorator |
| `@cocotb.xfail` | Mark a test as an "expected failure" | Decorator |

These decorators can be used alone or combined. When combined, `@cocotb.parametrize` is typically applied closest to the function, followed by `@cocotb.test`.

**Sources:** [src/cocotb/_decorators.py:24-103](), [src/cocotb/_decorators.py:109-190](), [src/cocotb/__init__.py:11-36]()

## The `@cocotb.test` Decorator

### Basic Usage

The `@cocotb.test` decorator marks an async function as a cocotb test. It can be used with or without parentheses:

```python
# Without parameters (uses defaults)
@cocotb.test
async def simple_test(dut):
    pass

# With parameters
@cocotb.test(timeout_time=100, timeout_unit="ns", expect_fail=True)
async def timed_test(dut):
    pass
```

**Sources:** [docs/source/library_reference.rst:248-249](), [src/cocotb/_decorators.py:25-66]()

### Decorator Parameters

The `@cocotb.test` decorator accepts the following parameters, which are stored in the `Test` class:

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `timeout_time` | `float | None` | `None` | Duration before the test is forced to fail with a `SimTimeoutError`. |
| `timeout_unit` | `str` | `"step"` | Unit for `timeout_time` (e.g., "ns", "ps", "step"). |
| `expect_fail` | `bool` | `False` | If `True`, the test passes if it fails a functional check (assertion). |
| `expect_error` | `Type[BaseException] | Tuple` | `()` | Test passes only if one of these exception types is raised. |
| `skip` | `bool` | `False` | If `True`, the test is not executed during regression but can be run via `COCOTB_TESTCASE`. |
| `stage` | `int` | `0` | Order tests logically into stages. Earlier stages run first. |
| `name` | `str | None` | `None` | Override the default test name. |

**Sources:** [src/cocotb/_decorators.py:70-98](), [src/cocotb/_decorators.py:25-66]()

### Test Object Creation

The decorator creates a `Test` object that wraps the original function.

```mermaid
graph LR
    A["async def my_test(dut)"] --> B["@cocotb.test()"]
    B --> C["Test object"]
    C --> D["Test.func"]
    C --> E["Test.name"]
    C --> F["Test.timeout"]
    C --> G["Test.expect_fail"]
    C --> H["Test.module"]
    C --> I["Test.fullname"]
```
**Diagram: Test Decorator Transformation**

The `Test` class stores metadata used by the `RegressionManager` during execution:
- `func`: The original coroutine. [src/cocotb/_decorators.py:88]()
- `fullname`: A combination of `module.name`. [src/cocotb/_decorators.py:102-103]()
- `doc`: The cleaned docstring of the function. [src/cocotb/_decorators.py:78]()

**Sources:** [src/cocotb/_decorators.py:24-103]()

## The `@cocotb.parametrize` Decorator

### Basic Usage

The `@cocotb.parametrize` decorator generates multiple test variants by taking the Cartesian product of parameter values. It replaces the deprecated `TestFactory`.

```python
@cocotb.test()
@cocotb.parametrize(
    arg1=["v1", "v2"],
    arg2=[1, 2]
)
async def my_parametrized_test(dut, arg1, arg2):
    # Generates 4 tests:
    # my_parametrized_test/arg1=v1/arg2=1
    # my_parametrized_test/arg1=v1/arg2=2
    # ...
    pass
```

**Sources:** [src/cocotb/_decorators.py:109-190](), [tests/test_cases/test_cocotb/test_testfactory.py:19-26]()

### Parameter Specification

Cocotb supports both keyword arguments and tuple-based grouped parameters:

1.  **Keyword Arguments**: `arg_name=[val1, val2]`
2.  **Grouped Parameters**: `(("arg1", "arg2"), [(val1a, val1b), (val2a, val2b)])`. This ensures specific values are always paired together.

**Sources:** [src/cocotb/_decorators.py:133-189](), [tests/test_cases/test_cocotb/test_testfactory.py:20-22]()

### Implementation: TestGenerator

The `@cocotb.parametrize` decorator creates a `TestGenerator` object. When the `RegressionManager` discovers this object, it calls `generate_tests()` to produce individual `Test` instances.

```mermaid
sequenceDiagram
    participant RM as "RegressionManager"
    participant TG as "TestGenerator"
    participant T as "Test Object"
    
    RM->>TG: "generate_tests()"
    loop "For each Cartesian combination"
        TG->>TG: "Bind kwargs to func"
        TG->>TG: "Generate name: func/arg=val"
        TG->>T: "Create Test instance"
        T-->>RM: "Yield Test"
    end
```
**Diagram: Parametrized Test Generation**

**Sources:** [src/cocotb/_decorators.py:109-190](), [src/cocotb/regression.py:223-230]()

## Conditional Decorators

### `@cocotb.skipif` and `@cocotb.xfail`

These decorators allow for dynamic control over test execution based on simulation environment or known issues.

*   **`@cocotb.skipif(condition, reason=None)`**: Skips the test if the condition is `True`.
*   **`@cocotb.xfail(condition, reason=None)`**: Marks the test as an expected failure if the condition is `True`. If the test passes, it is reported as an unexpected pass (XPASS).

**Sources:** [src/cocotb/__init__.py:11-36](), [docs/source/library_reference.rst:252-254]()

## Implementation Details

### Exception Handling in Tests

The `RegressionManager` and `Test` objects handle specific failure types defined in `cocotb.regression`.

*   **`_TestFailures`**: Includes `AssertionError` and `pytest.raises.Exception`. [src/cocotb/regression.py:58-61]()
*   **`SimFailure`**: A special exception indicating a simulator crash or failure, not to be raised by user code. [src/cocotb/regression.py:109-115]()
*   **`handle_pytest_exception_matchers`**: A helper function that filters `pytest.RaisesExc` and `pytest.RaisesGroup` to determine if an exception matches expected error criteria. [src/cocotb/regression.py:65-97]()

### Test Result Outcomes

Results are categorized using the `_TestOutcome` enum:
- `PASS`: Test succeeded.
- `FAIL`: Test failed (unexpectedly).
- `SKIP`: Test was skipped.
- `XFAIL`: Test failed as expected.

**Sources:** [src/cocotb/regression.py:155-160]()

## Deprecated: TestFactory

The `TestFactory` class is the predecessor to `@cocotb.parametrize`. While still available, it is deprecated in cocotb 2.0+.

```python
# Deprecated usage
tf = TestFactory(test_function=my_test)
tf.add_option("arg1", [1, 2])
tf.generate_tests()
```

The `TestFactory` internally uses the same Cartesian product logic but requires manual invocation to inject tests into the module namespace.

**Sources:** [src/cocotb/_test_factory.py:19-81](), [src/cocotb/_test_factory.py:89-93]()

## Summary Table: Decorator Metadata

| Feature | `Test` Object Attribute | Source |
| :--- | :--- | :--- |
| Original Function | `self.func` | [src/cocotb/_decorators.py:88]() |
| Full Name | `self.fullname` | [src/cocotb/_decorators.py:102]() |
| Timeout | `self.timeout` | [src/cocotb/_decorators.py:94]() |
| Expected Error | `self.expect_error` | [src/cocotb/_decorators.py:96]() |
| Stage | `self.stage` | [src/cocotb/_decorators.py:98]() |

**Sources:** [src/cocotb/_decorators.py:70-103]()

---

# Page: Test Execution and Regression

# Test Execution and Regression

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/library_reference.rst](docs/source/library_reference.rst)
- [docs/source/newsfragments/5395.removal.rst](docs/source/newsfragments/5395.removal.rst)
- [docs/source/upgrade-2.0.rst](docs/source/upgrade-2.0.rst)
- [src/cocotb/__init__.py](src/cocotb/__init__.py)
- [src/cocotb/_decorators.py](src/cocotb/_decorators.py)
- [src/cocotb/_test_manager.py](src/cocotb/_test_manager.py)
- [src/cocotb/_xunit_reporter.py](src/cocotb/_xunit_reporter.py)
- [src/cocotb/regression.py](src/cocotb/regression.py)
- [src/cocotb/result.py](src/cocotb/result.py)
- [src/cocotb_tools/pytest/_compat.py](src/cocotb_tools/pytest/_compat.py)
- [src/cocotb_tools/pytest/_fixture.py](src/cocotb_tools/pytest/_fixture.py)
- [src/cocotb_tools/pytest/_regression.py](src/cocotb_tools/pytest/_regression.py)
- [src/cocotb_tools/pytest/_test.py](src/cocotb_tools/pytest/_test.py)
- [tests/test_cases/test_dumpfile_verilator/test_dumpfile_verilator.py](tests/test_cases/test_dumpfile_verilator/test_dumpfile_verilator.py)
- [tests/test_cases/test_seed/.gitignore](tests/test_cases/test_seed/.gitignore)
- [tests/test_cases/test_seed/test_other.py](tests/test_cases/test_seed/test_other.py)
- [tests/test_cases/test_seed/test_seed.py](tests/test_cases/test_seed/test_seed.py)
- [tests/test_cases/test_select_testcase/Makefile](tests/test_cases/test_select_testcase/Makefile)
- [tests/test_cases/test_select_testcase/x_tests.py](tests/test_cases/test_select_testcase/x_tests.py)
- [tests/test_cases/test_select_testcase/y_tests.py](tests/test_cases/test_select_testcase/y_tests.py)
- [tests/test_cases/test_select_testcase/y_tests_again.py](tests/test_cases/test_select_testcase/y_tests_again.py)
- [tests/test_cases/test_select_testcase_error/Makefile](tests/test_cases/test_select_testcase_error/Makefile)
- [tests/test_cases/test_select_testcase_error/x_tests.py](tests/test_cases/test_select_testcase_error/x_tests.py)

</details>



This document describes how cocotb discovers, filters, and executes tests through the `RegressionManager`. It covers test discovery from Python modules, the `RegressionManager` lifecycle, execution flow from start to results, xUnit XML reporting, and seed management.

## RegressionManager Overview

The `RegressionManager` class is the central orchestrator for test execution. It uses a builder pattern where tests and filters are registered before calling `start_regression()`. It manages the test queue, tracks pass/fail statistics, and handles the transition between individual tests.

**RegressionManager: Test Discovery and Execution Flow**
```mermaid
graph TB
    subgraph "Builder Phase"
        DISCOVER["RegressionManager.discover_tests()"]
        REGISTER["RegressionManager.register_test()"]
        FILTER["RegressionManager.add_filters()"]
        MODE["RegressionManager.set_mode()"]
    end
    
    subgraph "Execution Phase"
        START["RegressionManager.start_regression()"]
        EXECUTE["RegressionManager._execute()"]
        SCORE["RegressionManager._score_test()"]
        RECORD["_record_test_passed()<br>_record_test_failed()<br>_record_test_skipped()"]
    end
    
    subgraph "Output Phase"
        SUMMARY["RegressionManager._log_test_summary()"]
        XUNIT["XUnitReporter.write()"]
    end
    
    DISCOVER --> REGISTER
    REGISTER --> FILTER
    FILTER --> MODE
    MODE --> START
    
    START --> EXECUTE
    EXECUTE --> SCORE
    SCORE --> RECORD
    
    RECORD --> |all tests done| SUMMARY
    SUMMARY --> XUNIT
```

Sources: [src/cocotb/regression.py:180-432]()

The `RegressionManager` maintains the following key state:
- `_test_queue`: A list of `Test` objects to be executed [src/cocotb/regression.py:223]().
- `_filters`: Regex patterns used to include/exclude tests [src/cocotb/regression.py:224]().
- `_test_results`: A list of `_TestResults` objects used for the final summary [src/cocotb/regression.py:211]().
- `passed`, `failures`, `skipped`: Counters for regression statistics [src/cocotb/regression.py:216-221]().

## Test Discovery

Tests are discovered through `RegressionManager.discover_tests()`, which imports Python modules and scans for `Test` and `TestGenerator` objects.

**Test Discovery Mechanism**
```mermaid
graph TB
    subgraph "Environment Setup"
        ENV["COCOTB_TEST_MODULES<br>='mod1,mod2'"]
    end
    
    subgraph "RegressionManager.discover_tests()"
        IMPORT["import_module(module_name)"]
        SCAN["Scan module vars()"]
        CHECK_TEST["isinstance(obj, Test)?"]
        CHECK_GEN["isinstance(obj, TestGenerator)?"]
        GEN["TestGenerator.generate_tests()"]
        REG["register_test(test)"]
    end
    
    subgraph "Test Objects"
        TEST_OBJ["cocotb.regression.Test<br>.func<br>.name<br>.module<br>.timeout<br>.expect_fail<br>.skip<br>.stage"]
    end
    
    ENV --> IMPORT
    IMPORT --> SCAN
    SCAN --> CHECK_TEST
    SCAN --> CHECK_GEN
    
    CHECK_TEST --> |Yes| REG
    CHECK_GEN --> |Yes| GEN
    GEN --> REG
    
    REG --> TEST_OBJ
```

Sources: [src/cocotb/regression.py:246-291](), [src/cocotb/_decorators.py:24-104](), [src/cocotb/_decorators.py:109-190]()

### Discovery Process
1. **Module Loading**: Modules specified in `COCOTB_TEST_MODULES` are imported via `import_module` [src/cocotb/regression.py:263]().
2. **Object Identification**: The manager iterates through module attributes looking for `cocotb.regression.Test` or `cocotb.regression.TestGenerator` instances [src/cocotb/regression.py:270-276]().
3. **Parametrization Expansion**: `TestGenerator` objects (created by `@cocotb.parametrize`) expand into multiple `Test` instances by calculating the Cartesian product of all provided options [src/cocotb/_decorators.py:133-189]().
4. **Registration**: Discovered tests are added to the internal queue via `register_test()` [src/cocotb/regression.py:257]().

## Test Filtering and Modes

Cocotb provides mechanisms to run a subset of discovered tests using environment variables.

| Variable | Description | Implementation |
|----------|-------------|----------------|
| `COCOTB_TEST_FILTER` | Regex pattern to match against test full names. | [src/cocotb/regression.py:296-307]() |
| `COCOTB_TESTCASE` | Comma-separated list of specific test names to run. | [src/cocotb/regression.py:309-316]() |

### Regression Modes
The `RegressionMode` enum defines how the manager treats tests marked as skipped [src/cocotb/regression.py:141-153]():
- `REGRESSION`: Respects the `skip` attribute of the `@cocotb.test` decorator.
- `TESTCASE`: Ignores the `skip` attribute, forcing the test to run (typically used when a user explicitly requests a specific test via `COCOTB_TESTCASE`).

## Execution Flow

The core execution loop is handled by `_execute()`, which runs until the `_test_queue` is exhausted or a termination condition (like `COCOTB_MAX_FAILURES`) is met.

**Test Lifecycle: RegressionManager to TestManager**
```mermaid
graph TD
    subgraph "RegressionManager Loop"
        POP["_execute(): Pop Test"]
        INIT["_init_test(): Setup Seed/Timeout"]
        RUN["_schedule_next_test(): Start TestManager"]
    end
    
    subgraph "TestManager Execution"
        TM_START["TestManager.start()"]
        TASK["Task(test_coro)"]
        LOOP["EventLoop.run()"]
        DONE["_test_done_callback()"]
    end
    
    subgraph "RegressionManager Completion"
        COMP["_test_complete()"]
        SCORE["_score_test()"]
        NEXT["_execute(): Next Test"]
    end
    
    POP --> INIT
    INIT --> RUN
    RUN --> TM_START
    TM_START --> TASK
    TASK --> LOOP
    LOOP --> DONE
    DONE --> COMP
    COMP --> SCORE
    SCORE --> NEXT
```

Sources: [src/cocotb/regression.py:326-449](), [src/cocotb/_test_manager.py:32-108]()

### Seed Management
Cocotb manages randomness at two levels:
1. **Global Seed**: Initialized from `COCOTB_RANDOM_SEED` or system time [src/cocotb/regression.py:280]().
2. **Test-Specific Seed**: For every test, a unique seed is generated by hashing the global seed with the test's full name [src/cocotb/regression.py:382-386](). This ensures that running a specific test in isolation results in the same random behavior as running it within a full regression.

### Test Scoring
The `_score_test` function evaluates the outcome of a test against user expectations [src/cocotb/regression.py:451-541]():
- **Expected Failures**: If `expect_fail` is `True`, an `AssertionError` results in a pass [src/cocotb/regression.py:488]().
- **Expected Errors**: If `expect_error` is defined, the test only passes if it raises one of the specified exception types [src/cocotb/regression.py:516]().
- **Simulator Failures**: If the simulator crashes, a `SimFailure` is recorded [src/cocotb/regression.py:109-115]().

## xUnit XML Reporting

Cocotb generates standard xUnit XML reports compatible with CI tools (Jenkins, GitHub Actions, etc.). This is handled by the `XUnitReporter` class.

**Reporting Data Flow**
```mermaid
graph LR
    subgraph "Data Sources"
        RES["_TestResults"]
        PROP["Regression Properties<br>(Seed, Simulator)"]
    end
    
    subgraph "XUnitReporter"
        ADD["add_testcase()"]
        WRITE["write(filename)"]
    end
    
    subgraph "XML Output"
        FILE["results.xml"]
    end
    
    RES --> ADD
    PROP --> ADD
    ADD --> WRITE
    WRITE --> FILE
```

Sources: [src/cocotb/_xunit_reporter.py:71-182](), [src/cocotb/regression.py:170-179]()

- **Properties**: The reporter includes metadata like `random_seed`, `cocotb_version`, and `simulator` in the XML [src/cocotb/regression.py:231]().
- **Test Cases**: Each test execution (including skips and failures) adds a `<testcase>` element with wall-clock time and simulation time [src/cocotb/_xunit_reporter.py:102-181]().
- **Failures**: Detailed stack traces are captured and embedded within `<failure>` or `<error>` tags [src/cocotb/_xunit_reporter.py:168-174]().

## Termination and Teardown

Regressions can be terminated early if the number of failures exceeds `COCOTB_MAX_FAILURES` [src/cocotb/regression.py:554-560]().

When the regression completes:
1. `_tear_down()` is called [src/cocotb/regression.py:406]().
2. A final summary table is logged to the console via `_log_test_summary()` [src/cocotb/regression.py:769-891]().
3. The xUnit XML file is written to disk [src/cocotb/regression.py:423]().
4. The simulator is stopped via `cocotb.simulator.stop_simulator()` [src/cocotb/regression.py:432]().

Sources: [src/cocotb/regression.py:406-432](), [src/cocotb/regression.py:769-891]()

---

# Page: Scheduler and Tasks

# Scheduler and Tasks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/cocotb/_event_loop.py](src/cocotb/_event_loop.py)
- [src/cocotb/task.py](src/cocotb/task.py)
- [src/cocotb/triggers.py](src/cocotb/triggers.py)
- [tests/test_cases/test_cocotb/Makefile](tests/test_cases/test_cocotb/Makefile)
- [tests/test_cases/test_cocotb/test_deprecated.py](tests/test_cases/test_cocotb/test_deprecated.py)
- [tests/test_cases/test_cocotb/test_edge_triggers.py](tests/test_cases/test_cocotb/test_edge_triggers.py)
- [tests/test_cases/test_cocotb/test_scheduler.py](tests/test_cases/test_cocotb/test_scheduler.py)
- [tests/test_cases/test_cocotb/test_timing_triggers.py](tests/test_cases/test_cocotb/test_timing_triggers.py)

</details>



This page provides an overview of cocotb's scheduler and task management system. The scheduler is the central event loop that coordinates concurrent task execution, while tasks are wrapped coroutines that can suspend and resume execution based on simulation events.

For detailed information about Task objects, coroutine patterns, and concurrent execution, see [Tasks and Coroutines](#3.1). For implementation details of the event loop, trigger priming, and scheduling algorithms, see [Scheduler Internals](#3.2). For information about triggers that tasks can await, see [Triggers](#4).

## Overview

The cocotb scheduler implements a cooperative multitasking system where user-written coroutines (wrapped as `Task` objects) execute concurrently by yielding control to each other at `await` statements. The scheduler manages when tasks run, suspends tasks waiting for simulation events, and resumes tasks when those events occur.

**Key Components:**

| Component | Module | Purpose |
|-----------|--------|---------|
| `EventLoop` | `cocotb._event_loop` | Main event loop, manages task queuing and execution cycles |
| `Task` | `cocotb.task` | Wrapper around coroutines, tracks state and outcome |
| `Trigger` | `cocotb._base_triggers`, `cocotb._gpi_triggers` | Events that tasks await (timers, edges, etc.) |
| `start_soon()` | `cocotb` | Schedule a coroutine to run as a Task |
| `create_task()` | `cocotb` | Create a Task without scheduling it |

Sources: [src/cocotb/_event_loop.py:35-43](), [src/cocotb/task.py:65-78](), [src/cocotb/triggers.py:1-30]()

## Scheduler and Task Architecture

```mermaid
graph TB
    subgraph "User Code"
        TEST["@cocotb.test<br/>async def my_test(dut)"]
        CORO["async def my_coro():<br/>    await Timer(10, 'ns')<br/>    await RisingEdge(dut.clk)"]
    end
    
    subgraph "Task Creation API"
        START_SOON["cocotb.start_soon(coro)"]
        CREATE_TASK["cocotb.create_task(coro)"]
    end
    
    subgraph "cocotb._event_loop.EventLoop"
        LOOP_RUN["run()"]
        SCHEDULE["schedule(func)"]
        CALLBACK_QUEUE["_callbacks: deque[ScheduledCallback]"]
    end
    
    subgraph "cocotb.task.Task"
        TASK_OBJ["Task Object"]
        TASK_STATE["_state: _TaskState"]
        TASK_CORO["_coro: Coroutine"]
        TASK_TRIGGER["_trigger: Trigger"]
        TASK_LOCALS["_locals: SimpleNamespace"]
        TASK_ADVANCE["_advance()"]
    end
    
    subgraph "Triggers"
        TIMER["Timer"]
        EDGE["RisingEdge/FallingEdge"]
        EVENT["Event"]
        TRIGGER_PRIME["_prime()"]
    end
    
    TEST --> START_SOON
    CORO --> START_SOON
    CORO --> CREATE_TASK
    
    START_SOON --> TASK_OBJ
    CREATE_TASK --> TASK_OBJ
    
    TASK_OBJ --> CALLBACK_QUEUE
    
    LOOP_RUN --> CALLBACK_QUEUE
    CALLBACK_QUEUE --> TASK_ADVANCE
    
    TASK_ADVANCE --> TIMER
    TASK_ADVANCE --> EDGE
    TASK_ADVANCE --> EVENT
    
    TIMER --> TRIGGER_PRIME
    EDGE --> TRIGGER_PRIME
    EVENT --> TRIGGER_PRIME
    
    TASK_STATE -.tracks.-> TASK_OBJ
    TASK_CORO -.wraps.-> TASK_OBJ
```

**Diagram: Scheduler and Task System Architecture**

This diagram shows how user coroutines are wrapped in `Task` objects and managed by the `EventLoop`. The loop maintains a queue of `ScheduledCallback` objects that advance tasks.

Sources: [src/cocotb/_event_loop.py:15-71](), [src/cocotb/task.py:65-116](), [src/cocotb/triggers.py:32-57]()

## Event Loop Model

The scheduler operates as a cooperative event loop. It processes callbacks until the queue is empty, at which point it may return control to the simulator bridge.

**1. Event Loop Execution ([src/cocotb/_event_loop.py:44-64]())**

The main loop runs whenever tasks are queued, processing them sequentially:

```mermaid
sequenceDiagram
    participant L as EventLoop.run()
    participant Q as _callbacks Queue
    participant C as ScheduledCallback
    participant T as Task._advance()
    
    loop While _callbacks not empty
        L->>Q: popleft()
        Q-->>L: cb
        L->>C: cb._run()
        C->>T: task._advance()
        Note over T: Coroutine resumes
    end
    
    Note over L: run_bridge_threads()
```

**Diagram: Event Loop Execution Sequence**

The event loop pops scheduled callbacks from the queue and runs them, which in turn advances the associated Task's coroutine.

Sources: [src/cocotb/_event_loop.py:44-64](), [src/cocotb/task.py:233-250]()

## Task Lifecycle and States

Tasks progress through several states during their lifetime, tracked by the `_TaskState` enum:

```mermaid
stateDiagram-v2
    [*] --> UNSTARTED: Task created via<br/>create_task()
    
    UNSTARTED --> SCHEDULED: start_soon() or<br/>await task
    UNSTARTED --> CANCELLED: task.cancel()
    
    SCHEDULED --> RUNNING: EventLoop runs<br/>ScheduledCallback
    
    RUNNING --> PENDING: Task yields<br/>Trigger
    RUNNING --> FINISHED: Task returns value
    RUNNING --> ERRORED: Task raises Exception
    RUNNING --> CANCELLED: task.cancel()
    
    PENDING --> SCHEDULED: Trigger fires
    PENDING --> CANCELLED: task.cancel()
    
    FINISHED --> [*]
    ERRORED --> [*]
    CANCELLED --> [*]
```

**Diagram: Task State Machine**

Tasks transition between states as they are created, scheduled, executed, suspended on triggers, and completed.

Sources: [src/cocotb/task.py:53-63](), [src/cocotb/task.py:233-300]()

**Task State Summary:**

| State | Description |
|-------|-------------|
| `UNSTARTED` | Task created, but never run and not scheduled. |
| `SCHEDULED` | Task queued to run soon in the `EventLoop`. |
| `PENDING` | Task waiting for a `Trigger` to fire. |
| `RUNNING` | Task is currently executing its coroutine. |
| `FINISHED` | Task has finished with a value. |
| `ERRORED` | Task has finished with an Exception. |
| `CANCELLED` | Task was cancelled before it finished. |

Sources: [src/cocotb/task.py:53-63]()

## Creating and Managing Tasks

cocotb provides two primary methods for task creation via the top-level API:

### cocotb.start_soon()

Immediately schedules a coroutine to run as a task. This is the most common way to fork concurrent execution in a test.

```python
# Example from test_scheduler.py
async def coro():
    await Timer(1000, "ns")

task = cocotb.start_soon(coro())
# Task is now in SCHEDULED state and will run in this or the next loop cycle
```

Sources: [src/cocotb/task.py:69-70](), [tests/test_cases/test_cocotb/test_scheduler.py:60]()

### cocotb.create_task()

Creates a `Task` object without scheduling it. The task will only begin execution when it is explicitly scheduled or awaited.

```python
# Example logic
task = cocotb.create_task(my_coro())
# task._state is UNSTARTED
await task # Task is now scheduled and the current task waits for it
```

Sources: [src/cocotb/task.py:68-69]()

### Task-Local Storage

Each `Task` provides a `locals` namespace for storing task-specific data, accessible via `current_task()`.

```python
# From src/cocotb/task.py:125-135
def get_rng() -> random.Random:
    try:
        return current_task().locals.rng
    except AttributeError:
        rng = random.Random()
        current_task().locals.rng = rng
        return rng
```

Sources: [src/cocotb/task.py:118-144]()

## Task Cancellation

Tasks can be cancelled using the `cancel()` method. Cancellation propagates a `CancelledError` into the coroutine.

```python
# From tests/test_cases/test_cocotb/test_scheduler.py:60-64
task = cocotb.start_soon(coro())
await Timer(1)
task.cancel()
```

- If a task is waiting on a trigger, it is removed from the trigger's listeners and scheduled to run immediately to handle the cancellation.
- Repeated calls to `cancel()` are safe and do not crash the scheduler.

Sources: [src/cocotb/task.py:388-429](), [tests/test_cases/test_cocotb/test_scheduler.py:151-163]()

## Trigger Interaction

The scheduler's primary job is to bridge simulation time and Python execution. When a task `await`s a trigger (like `Timer` or `RisingEdge`), the task is placed in the `PENDING` state.

1. **Priming**: The trigger is "primed", which often involves registering a callback with the simulator's GPI (General Programming Interface).
2. **Firing**: When the simulation event occurs, the GPI triggers a callback.
3. **Rescheduling**: The scheduler receives the callback and moves the associated task from `PENDING` back to `SCHEDULED`.

Sources: [src/cocotb/task.py:58-59](), [src/cocotb/triggers.py:18-29](), [tests/test_cases/test_cocotb/test_scheduler.py:167-184]()

## TaskManager

The `TaskManager` class provides a mechanism for managing groups of tasks, often used to ensure background tasks are cleaned up when a primary execution block finishes.

Sources: [src/cocotb/triggers.py:30](), [tests/test_cases/test_cocotb/Makefile:30]()

---

# Page: Tasks and Coroutines

# Tasks and Coroutines

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/newsfragments/5163.feature.rst](docs/source/newsfragments/5163.feature.rst)
- [docs/source/newsfragments/5165.feature.1.rst](docs/source/newsfragments/5165.feature.1.rst)
- [docs/source/newsfragments/5165.feature.2.rst](docs/source/newsfragments/5165.feature.2.rst)
- [docs/source/newsfragments/5165.feature.rst](docs/source/newsfragments/5165.feature.rst)
- [src/cocotb/_concurrent_waiters.py](src/cocotb/_concurrent_waiters.py)
- [src/cocotb/_task_manager.py](src/cocotb/_task_manager.py)
- [src/cocotb/task.py](src/cocotb/task.py)
- [src/cocotb/triggers.py](src/cocotb/triggers.py)
- [tests/test_cases/test_cocotb/Makefile](tests/test_cases/test_cocotb/Makefile)
- [tests/test_cases/test_cocotb/common.py](tests/test_cases/test_cocotb/common.py)
- [tests/test_cases/test_cocotb/test_async_coroutines.py](tests/test_cases/test_cocotb/test_async_coroutines.py)
- [tests/test_cases/test_cocotb/test_async_generators.py](tests/test_cases/test_cocotb/test_async_generators.py)
- [tests/test_cases/test_cocotb/test_deprecated.py](tests/test_cases/test_cocotb/test_deprecated.py)
- [tests/test_cases/test_cocotb/test_edge_triggers.py](tests/test_cases/test_cocotb/test_edge_triggers.py)
- [tests/test_cases/test_cocotb/test_scheduler.py](tests/test_cases/test_cocotb/test_scheduler.py)
- [tests/test_cases/test_cocotb/test_task_manager.py](tests/test_cases/test_cocotb/test_task_manager.py)
- [tests/test_cases/test_cocotb/test_timing_triggers.py](tests/test_cases/test_cocotb/test_timing_triggers.py)
- [tests/test_cases/test_cocotb/test_waiters.py](tests/test_cases/test_cocotb/test_waiters.py)

</details>



This page details the Task objects and coroutine execution model in cocotb. Cocotb uses Python's `async`/`await` syntax to manage concurrency and synchronization with the HDL simulator.

## Overview

In cocotb, testbenches are written using an asynchronous programming model where multiple threads of execution (Tasks) run concurrently but cooperatively.

1.  **Coroutines**: Functions defined with `async def` that can pause execution (yield) using the `await` keyword.
2.  **Tasks**: Runtime objects that wrap coroutines, tracking their state, results, and providing management capabilities like cancellation.

```mermaid
flowchart TD
    subgraph "Python Space"
        Coro["Coroutine (async def)"]
        TaskObj["Task Object (src/cocotb/task.py)"]
        TManager["TaskManager (src/cocotb/_task_manager.py)"]
    end

    subgraph "Runtime Control"
        Loop["Event Loop (src/cocotb/_event_loop.py)"]
        Bridge["Bridge (src/cocotb/_bridge.py)"]
    end

    Coro -->|wrapped by| TaskObj
    TaskObj -->|managed by| TManager
    TaskObj <-->|scheduled by| Loop
    Loop <-->|context switch| Bridge
```

Sources: [src/cocotb/task.py:65-83](), [src/cocotb/_task_manager.py:38-50](), [src/cocotb/_bridge.py:1-30]()

## The Task Object

The `Task` class is the central entity for concurrent execution. Users do not instantiate `Task` directly but use factory functions like `cocotb.start_soon` or `cocotb.create_task`.

### Task States
A Task progresses through several internal states defined in `_TaskState`:
*   `UNSTARTED`: Created but not yet scheduled.
*   `SCHEDULED`: Queued in the event loop to run.
*   `PENDING`: Awaiting a `Trigger` to fire.
*   `RUNNING`: Currently executing Python code.
*   `FINISHED`/`ERRORED`/`CANCELLED`: Terminal states.

Sources: [src/cocotb/task.py:53-63](), [src/cocotb/task.py:103-111]()

### Task-Local Storage
Each `Task` provides a `locals` property, which is a `SimpleNamespace`. This allows storing task-specific data that can be accessed via `cocotb.task.current_task()`.

```python
from cocotb.task import current_task
import random

def get_task_rng():
    t = current_task()
    if not hasattr(t.locals, "rng"):
        t.locals.rng = random.Random()
    return t.locals.rng
```

Sources: [src/cocotb/task.py:117-144]()

## Concurrent Execution Patterns

### start_soon vs. create_task
*   `cocotb.start_soon(coro)`: Creates a Task and schedules it to run as soon as the current coroutine yields control.
*   `cocotb.create_task(coro)`: Creates a Task but does not automatically schedule it.

Sources: [src/cocotb/task.py:69-71]()

### Concurrent Waiters
Cocotb provides utilities in `cocotb.triggers` to manage multiple awaitables:

| Function | Description |
| :--- | :--- |
| `gather(*aws)` | Waits for all awaitables to finish and returns a list of results. |
| `select(*aws)` | Waits for the first awaitable to finish; returns `(index, result)`. |
| `wait(*aws, return_when)` | Low-level control (e.g., `FIRST_COMPLETED`, `ALL_COMPLETED`). |
| `with_timeout(aw, time, unit)` | Wraps an awaitable with a simulation timer. |

Sources: [src/cocotb/_concurrent_waiters.py:79-106](), [src/cocotb/_concurrent_waiters.py:188-210](), [src/cocotb/_concurrent_waiters.py:232-245](), [src/cocotb/_extended_awaitables.py:304-315]()

## Task Cancellation

Tasks can be cancelled using the `cancel()` method. This raises an `asyncio.CancelledError` inside the coroutine at its next yield point.

### Cancellation Flow
1.  `task.cancel()` is called.
2.  The task's state is updated to reflect a pending cancellation.
3.  When the scheduler resumes the task, it throws `CancelledError` into the coroutine stack.
4.  The coroutine can use `try...finally` to perform cleanup.

Sources: [src/cocotb/task.py:270-300](), [tests/test_cases/test_cocotb/test_scheduler.py:45-76]()

## TaskManager

The `TaskManager` is an asynchronous context manager (introduced in cocotb 2.1) that provides a structured way to manage groups of tasks. It ensures that all tasks started within the block are completed or cancelled before exiting the block.

```python
from cocotb.triggers import TaskManager

async with TaskManager() as tm:
    tm.start_soon(driver())
    tm.start_soon(monitor())
    # Block exits only when driver and monitor finish
```

### Key Features
*   **Error Propagation**: If a task fails, the `TaskManager` can cancel remaining tasks and raise a `BaseExceptionGroup`.
*   **Structured Concurrency**: Prevents "leaking" background tasks after a test phase ends.
*   **fork decorator**: Allows decorating local functions to run concurrently within the manager's scope.

Sources: [src/cocotb/_task_manager.py:38-50](), [src/cocotb/_task_manager.py:125-167](), [src/cocotb/_task_manager.py:235-270]()

## Implementation Details

### The Bridge and Resume Mechanism
The interaction between Python coroutines and the C++ simulator boundary is handled via `bridge` and `resume`. When a Task awaits a `Trigger`, it uses `bridge` to yield control back to the simulator. When the trigger fires, the simulator calls back into Python, using `resume` to restart the Task.

```mermaid
sequenceDiagram
    participant T as Task (Python)
    participant E as EventLoop
    participant B as Bridge (C++)
    participant S as Simulator (GPI)

    T->>E: await Trigger
    E->>B: bridge()
    Note over B: Context switch to Simulator
    B->>S: Run Simulation
    S-->>B: Trigger Fired
    B->>E: resume(trigger)
    E->>T: task.send(result)
```

Sources: [src/cocotb/task.py:29-31](), [src/cocotb/task.py:440-460](), [src/cocotb/_event_loop.py:1-50]()

### Stack Management
To prevent stack overflows when many coroutines terminate without yielding to the simulator, cocotb's scheduler manages a queue of pending tasks rather than using deep recursion.

Sources: [tests/test_cases/test_cocotb/test_scheduler.py:187-215]()

---

# Page: Scheduler Internals

# Scheduler Internals

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/cocotb/_event_loop.py](src/cocotb/_event_loop.py)
- [src/cocotb/_outcomes.py](src/cocotb/_outcomes.py)
- [src/cocotb/task.py](src/cocotb/task.py)
- [src/cocotb/triggers.py](src/cocotb/triggers.py)
- [src/cocotb_tools/ipython_support.py](src/cocotb_tools/ipython_support.py)
- [tests/test_cases/test_async_bridge/test_async_bridge.py](tests/test_cases/test_async_bridge/test_async_bridge.py)
- [tests/test_cases/test_cocotb/Makefile](tests/test_cases/test_cocotb/Makefile)
- [tests/test_cases/test_cocotb/test_deprecated.py](tests/test_cases/test_cocotb/test_deprecated.py)
- [tests/test_cases/test_cocotb/test_edge_triggers.py](tests/test_cases/test_cocotb/test_edge_triggers.py)
- [tests/test_cases/test_cocotb/test_scheduler.py](tests/test_cases/test_cocotb/test_scheduler.py)
- [tests/test_cases/test_cocotb/test_timing_triggers.py](tests/test_cases/test_cocotb/test_timing_triggers.py)

</details>



This page describes the internal implementation of cocotb's scheduler, including the event loop, task scheduling mechanisms, trigger priming, and callback systems. This documentation is intended for developers working on cocotb internals or those who need a deep understanding of how concurrent execution works.

For information about using Tasks and coroutines from user code, see [Tasks and Coroutines](#3.1). For information about triggers themselves, see [Triggers](#4).

---

## Overview

The scheduler is responsible for managing the execution of concurrent Tasks in cocotb. It maintains queues of tasks, manages their lifecycle, coordinates with simulation triggers, and handles the transition between simulator phases.

The scheduler operates on a cooperative multitasking model where `Task` objects voluntarily yield control by awaiting `Trigger` objects. When a `Trigger` fires, all Tasks waiting on it are queued for execution. The scheduler runs these Tasks until they finish or await another `Trigger`, then repeats the process.

**Sources:** [src/cocotb/task.py:53-63](), [src/cocotb/_event_loop.py:35-43]()

---

## Event Loop Implementation

The core execution engine is the `EventLoop` class, which manages a queue of callbacks. Unlike generic Python event loops, this loop is tightly integrated with the simulator's time-stepping mechanism.

```mermaid
graph TB
    subgraph "EventLoop Core (src/cocotb/_event_loop.py)"
        EL_CLASS["EventLoop"]
        CB_QUEUE["_callbacks: deque[ScheduledCallback]"]
        RUN_METHOD["run()"]
        SCHED_METHOD["schedule(func)"]
    end

    subgraph "Task Execution (src/cocotb/task.py)"
        TASK_CLASS["Task"]
        ADVANCE["_advance(outcome)"]
        TASK_STATE["_state: _TaskState"]
    end

    subgraph "Bridge Mechanism (src/cocotb/_bridge.py)"
        BRIDGE_THREADS["run_bridge_threads()"]
    end

    SCHED_METHOD -->|Appends| CB_QUEUE
    RUN_METHOD -->|Pops| CB_QUEUE
    RUN_METHOD -->|Calls| ADVANCE
    RUN_METHOD -->|Synchronizes| BRIDGE_THREADS
    ADVANCE -->|Updates| TASK_STATE
```

**Event Loop Architecture Diagram:** The `EventLoop` manages a queue of `ScheduledCallback` objects. When `run()` is executed, it processes all pending callbacks and then yields to the bridge mechanism to handle external thread synchronization.

### The Run Cycle

The `EventLoop.run()` method executes a tight loop that continues as long as there are pending callbacks. To prevent simulator hangs, it includes a safety check that warns if the loop runs for 100,000 cycles without returning control to the simulator.

1. **Pop Callback:** Retrieve the next `ScheduledCallback` from the FIFO queue [src/cocotb/_event_loop.py:49]().
2. **Execute:** If the callback is not cancelled, call its `_run()` method [src/cocotb/_event_loop.py:53]().
3. **Bridge Sync:** Once the Python callback queue is exhausted, call `run_bridge_threads()` to handle async/thread interop [src/cocotb/_event_loop.py:64]().
4. **Return:** Control returns to the simulator once all immediate Python work is done.

**Sources:** [src/cocotb/_event_loop.py:35-71]()

---

## Task Scheduling and State

Tasks progress through a lifecycle defined by the `_TaskState` enum. The scheduler manages these transitions as tasks yield to triggers or finish execution.

### Task States

| State | Description |
| :--- | :--- |
| `UNSTARTED` | Task created, but never run and not scheduled [src/cocotb/task.py:56](). |
| `SCHEDULED` | Task queued in the `EventLoop` to run soon [src/cocotb/task.py:57](). |
| `PENDING` | Task waiting for a `Trigger` to fire [src/cocotb/task.py:58](). |
| `RUNNING` | Task is currently executing its coroutine body [src/cocotb/task.py:59](). |
| `FINISHED` | Task has finished and returned a value [src/cocotb/task.py:60](). |
| `ERRORED` | Task has finished with an unhandled Exception [src/cocotb/task.py:61](). |
| `CANCELLED` | Task was cancelled before completion [src/cocotb/task.py:62](). |

### Trigger Priming Mechanism

When a `Task` awaits a `Trigger`, it enters the `PENDING` state. The scheduler must "prime" the trigger to ensure the task is woken up when the event occurs.

1. **Await:** The coroutine yields a `Trigger` object.
2. **Prime:** The scheduler calls the trigger's `_prime()` method [tests/test_cases/test_cocotb/test_scheduler.py:174]().
3. **Callback:** A `TriggerCallback` is registered. When the simulator event occurs, this callback schedules the `Task` back onto the `EventLoop`.

**Sources:** [src/cocotb/task.py:107](), [tests/test_cases/test_cocotb/test_scheduler.py:167-184]()

---

## Bridge and Async Interop

Cocotb provides a bridge mechanism to allow blocking Python code (e.g., in external threads) to interact with the simulation.

### The `@bridge` and `@resume` Decorators

*   **`@bridge`**: Used to call a blocking function from a cocotb coroutine. It runs the function in a separate thread and awaits its completion [src/cocotb/task.py:40-47]().
*   **`@resume`**: Used to call a cocotb coroutine from a blocking function (running in a bridge thread). It schedules the coroutine on the main simulator thread and blocks the bridge thread until the coroutine returns [src/cocotb/task.py:40-47]().

```mermaid
sequenceDiagram
    participant Coro as Cocotb Coroutine
    participant Bridge as @bridge Thread
    participant Sim as Simulator (Main Thread)

    Coro->>Bridge: await bridge(func)
    Note over Bridge: execute_external()
    Bridge->>Sim: @resume coro()
    Sim->>Sim: Run Coroutine on EventLoop
    Sim-->>Bridge: Return Value
    Note over Bridge: func() finishes
    Bridge-->>Coro: Return to Coroutine
```

**Bridge Sequence Diagram:** Demonstrates the flow of control between the main simulation thread and external threads using the bridge mechanism.

**Sources:** [tests/test_cases/test_async_bridge/test_async_bridge.py:14-31](), [src/cocotb/_bridge.py:12]()

---

## IPython Integration

Cocotb supports an interactive shell via IPython, allowing users to `await` triggers dynamically from a terminal.

### Implementation Details

The `embed` function in `cocotb_tools.ipython_support` sets up a custom `loop_runner` for IPython. This runner uses `cocotb._bridge.queue_function` to execute `await` statements from the shell within the cocotb scheduler context [src/cocotb_tools/ipython_support.py:63-68]().

1. **Shell Launch:** The shell is started in a background thread using the `@bridge` decorator [src/cocotb_tools/ipython_support.py:87-91]().
2. **Custom Prompt:** The `SimTimePrompt` class is used to display the current simulation time after every command execution [src/cocotb_tools/ipython_support.py:21-34]().
3. **Auto-Await:** IPython's `autoawait` is enabled, configured to use the cocotb bridge to resolve awaitables [src/cocotb_tools/ipython_support.py:72-73]().

**Sources:** [src/cocotb_tools/ipython_support.py:37-93]()

---

## Key Scheduler Behaviors

### Stack Overflow Prevention
The scheduler is designed to handle a large number of coroutines yielding `NullTrigger` without exhausting the Python recursion limit. It does this by using the `EventLoop` queue rather than direct recursive calls [tests/test_cases/test_cocotb/test_scheduler.py:187-215]().

### Cancellation Handling
When a `Task` is cancelled, the scheduler must ensure that any triggers it was waiting on are unprimed if no other tasks are waiting on them. Killing a task will cause any pending `await` on that task to resume with a `CancelledError` [tests/test_cases/test_cocotb/test_scheduler.py:45-76]().

### NullTrigger Rescheduling
A `NullTrigger` does not immediately reschedule the coroutine. Instead, it places the task at the end of the current event loop's callback queue, allowing other tasks scheduled for the same "delta cycle" to run first [tests/test_cases/test_cocotb/test_scheduler.py:250-268]().

**Sources:** [tests/test_cases/test_cocotb/test_scheduler.py:45-268]()

---

# Page: Triggers

# Triggers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/cocotb/_base_triggers.py](src/cocotb/_base_triggers.py)
- [src/cocotb/_bridge.py](src/cocotb/_bridge.py)
- [src/cocotb/_extended_awaitables.py](src/cocotb/_extended_awaitables.py)
- [src/cocotb/_gpi_triggers.py](src/cocotb/_gpi_triggers.py)
- [src/cocotb/clock.py](src/cocotb/clock.py)
- [src/cocotb/task.py](src/cocotb/task.py)
- [src/cocotb/triggers.py](src/cocotb/triggers.py)
- [src/cocotb/utils.py](src/cocotb/utils.py)
- [tests/test_cases/test_cocotb/Makefile](tests/test_cases/test_cocotb/Makefile)
- [tests/test_cases/test_cocotb/test_clock.py](tests/test_cases/test_cocotb/test_clock.py)
- [tests/test_cases/test_cocotb/test_deprecated.py](tests/test_cases/test_cocotb/test_deprecated.py)
- [tests/test_cases/test_cocotb/test_edge_triggers.py](tests/test_cases/test_cocotb/test_edge_triggers.py)
- [tests/test_cases/test_cocotb/test_scheduler.py](tests/test_cases/test_cocotb/test_scheduler.py)
- [tests/test_cases/test_cocotb/test_synchronization_primitives.py](tests/test_cases/test_cocotb/test_synchronization_primitives.py)
- [tests/test_cases/test_cocotb/test_timing_triggers.py](tests/test_cases/test_cocotb/test_timing_triggers.py)

</details>



Triggers are awaitable objects that represent future simulation events in cocotb. They allow testbench code to synchronize with simulation time, signal changes, and other concurrent tasks. When a task `await`s a trigger, the scheduler suspends that task until the trigger fires, at which point the task resumes execution.

For information about the scheduler that manages trigger execution, see [Scheduler and Tasks](#3). For details on handle-based signal access that triggers often operate on, see [Handle System](#5).

## Trigger Architecture

The trigger system in cocotb is built on a hierarchy of classes that provide both simulation-based and Python-based synchronization mechanisms.

### Trigger Class Hierarchy

```mermaid
graph TB
    Trigger["Trigger<br/>(Base class)"]
    GPITrigger["GPITrigger<br/>(Simulator callbacks)"]
    Waitable["Waitable<br/>(Coroutine-based)"]
    
    Timer["Timer"]
    ReadOnly["ReadOnly"]
    ReadWrite["ReadWrite"]
    NextTimeStep["NextTimeStep"]
    EdgeBase["_EdgeBase"]
    RisingEdge["RisingEdge"]
    FallingEdge["FallingEdge"]
    ValueChange["ValueChange"]
    
    InternalEvent["_Event"]
    InternalEventTrigger["_InternalEvent"]
    LockTrigger["Lock"]
    NullTrigger["NullTrigger"]
    
    First["First"]
    Combine["Combine"]
    ClockCycles["ClockCycles"]
    
    Trigger --> GPITrigger
    Trigger --> InternalEvent
    Trigger --> InternalEventTrigger
    Trigger --> LockTrigger
    Trigger --> NullTrigger
    
    GPITrigger --> Timer
    GPITrigger --> ReadOnly
    GPITrigger --> ReadWrite
    GPITrigger --> NextTimeStep
    GPITrigger --> EdgeBase
    
    EdgeBase --> RisingEdge
    EdgeBase --> FallingEdge
    EdgeBase --> ValueChange
    
    Waitable --> First
    Waitable --> Combine
    Waitable --> ClockCycles
```

**Sources:** [src/cocotb/_base_triggers.py:51-114](), [src/cocotb/_gpi_triggers.py:18-29](), [src/cocotb/_extended_awaitables.py:10-17]()

### Base Trigger Class

The `Trigger` base class defines the fundamental interface for all triggers in cocotb. Triggers implement the `__await__` protocol, making them awaitable in async functions.

| Method | Purpose |
|--------|---------|
| `_prime()` | Called by the scheduler to enable the underlying mechanism for the Trigger to fire |
| `_unprime()` | Called by the scheduler to disable the underlying mechanism |
| `_react()` | Called when the trigger fires to execute registered callbacks |
| `__await__()` | Returns a generator that yields `self`, enabling `await` syntax |

The trigger lifecycle is managed by the scheduler through these methods. User code should never call `_prime` or `_unprime` directly.

**Sources:** [src/cocotb/_base_triggers.py:51-114](), [tests/test_cases/test_cocotb/test_scheduler.py:170-184]()

### GPITrigger Subclass

`GPITrigger` extends `Trigger` to interface with the simulator through the Generic Procedural Interface (GPI). It manages a `_cbhdl` (callback handle) that represents the registered simulator callback.

```mermaid
graph LR
    Task["Task<br/>await trigger"] --> Scheduler["EventLoop"]
    Scheduler --> Prime["trigger._prime()"]
    Prime --> Register["simulator.register_*_callback()"]
    Register --> GPI["GPI Layer"]
    GPI --> SimEvent["Simulator Event"]
    SimEvent --> React["trigger._react()"]
    React --> Scheduler2["EventLoop<br/>Resume Task"]
```

**Sources:** [src/cocotb/_gpi_triggers.py:18-29](), [src/cocotb/_base_triggers.py:90-114]()

## Timing Triggers

Timing triggers synchronize tasks with specific phases of simulation time. For deep technical details on time conversion and simulation precision, see [Timing Triggers](#4.1).

### Timer

`Timer` fires after a specified simulation time period has elapsed. It always advances simulation time.

```python
# Timer(time, unit="step", round_mode="error")
await Timer(100, "ns")           # Wait 100 nanoseconds
await Timer(Fraction(1, 10**9), unit="sec") # Wait 1ns using Fractions
await Timer(10)                  # Wait 10 simulation steps
```

**Sources:** [src/cocotb/_gpi_triggers.py:26-26](), [tests/test_cases/test_cocotb/test_timing_triggers.py:69-105]()

### ReadOnly

`ReadOnly` fires when the current simulation timestep moves to the read-only phase. In this phase, all signal values are stable, but no new events can be scheduled.

```python
await ReadOnly()
# Signal values are now stable, safe to sample
value = dut.signal.value
```

**Sources:** [src/cocotb/_gpi_triggers.py:23-23](), [tests/test_cases/test_cocotb/test_timing_triggers.py:113-118]()

### ReadWrite

`ReadWrite` fires when the read-write simulation phase is reached. Tasks can write to signals after this trigger fires.

```python
await ReadWrite()
dut.signal.value = 1  # Safe to write in read-write phase
```

**Sources:** [src/cocotb/_gpi_triggers.py:24-24](), [tests/test_cases/test_cocotb/test_timing_triggers.py:203-212]()

### NextTimeStep

`NextTimeStep` fires when the next time step is started. This advances to the next simulation time point.

```python
await NextTimeStep()
# Now at the beginning of the next time step
```

**Sources:** [src/cocotb/_gpi_triggers.py:22-22](), [tests/test_cases/test_cocotb/test_timing_triggers.py:215-223]()

## Edge and Value Change Triggers

Edge triggers fire when signals transition between specific values. For details on coincident trigger behavior and priming, see [Edge and Value Triggers](#4.2).

### RisingEdge, FallingEdge, and ValueChange

These triggers monitor signal transitions. They are often accessed via signal properties like `dut.clk.rising_edge`.

```python
await RisingEdge(dut.clk)   # Transition to 1
await FallingEdge(dut.clk)  # Transition to 0
await ValueChange(dut.sig)  # Any change
```

**Sources:** [src/cocotb/_gpi_triggers.py:25-27](), [tests/test_cases/test_cocotb/test_edge_triggers.py:65-118]()

## Synchronization Primitives

Synchronization primitives enable coordination between concurrent tasks. For details on `gather()` and extended awaitables, see [Synchronization Primitives](#4.3).

### Event and Lock

`Event` allows signaling between tasks, while `Lock` provides mutual exclusion.

```python
e = Event()
await e.wait() # Blocks until e.set()

lock = Lock()
async with lock:
    # Critical section
    pass
```

**Sources:** [src/cocotb/_base_triggers.py:142-230](), [src/cocotb/_base_triggers.py:311-430]()

### First and Combine

These primitives allow waiting on multiple triggers concurrently.

```python
# Wait for the first trigger to fire
res = await First(Timer(10, "ns"), RisingEdge(dut.clk))

# Wait for all triggers to fire
await Combine(task1, task2)
```

**Sources:** [src/cocotb/_extended_awaitables.py:12-13](), [tests/test_cases/test_cocotb/test_scheduler.py:31-33]()

## Clock Generation

The `Clock` class provides a high-level way to drive clock signals in the simulation. For implementation details and usage patterns, see [Clock Generation](#4.4).

```python
c = Clock(dut.clk, 10, "ns")
c.start() # Starts a background task driving the clock
# ... simulation ...
c.stop()
```

**Sources:** [src/cocotb/clock.py:53-148](), [tests/test_cases/test_cocotb/test_clock.py:35-70]()

## Time Conversion Utilities

Utilities for dealing with simulated time and simulator precision.

| Function | Purpose |
|----------|---------|
| `get_sim_steps` | Convert time to simulation steps based on precision |
| `get_sim_time` | Get current simulation time in specified units |
| `get_time_from_sim_steps` | Convert simulation steps back to time units |

**Sources:** [src/cocotb/utils.py:23-27](), [src/cocotb/simtime.py:15-21]()

---

# Page: Timing Triggers

# Timing Triggers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/cocotb/_base_triggers.py](src/cocotb/_base_triggers.py)
- [src/cocotb/_bridge.py](src/cocotb/_bridge.py)
- [src/cocotb/_extended_awaitables.py](src/cocotb/_extended_awaitables.py)
- [src/cocotb/_gpi_triggers.py](src/cocotb/_gpi_triggers.py)
- [src/cocotb/_shutdown.py](src/cocotb/_shutdown.py)
- [src/cocotb/clock.py](src/cocotb/clock.py)
- [src/cocotb/simtime.py](src/cocotb/simtime.py)
- [src/cocotb/task.py](src/cocotb/task.py)
- [src/cocotb/triggers.py](src/cocotb/triggers.py)
- [src/cocotb/utils.py](src/cocotb/utils.py)
- [tests/pytest/test_timescale.py](tests/pytest/test_timescale.py)
- [tests/test_cases/test_cocotb/Makefile](tests/test_cases/test_cocotb/Makefile)
- [tests/test_cases/test_cocotb/test_clock.py](tests/test_cases/test_cocotb/test_clock.py)
- [tests/test_cases/test_cocotb/test_deprecated.py](tests/test_cases/test_cocotb/test_deprecated.py)
- [tests/test_cases/test_cocotb/test_edge_triggers.py](tests/test_cases/test_cocotb/test_edge_triggers.py)
- [tests/test_cases/test_cocotb/test_scheduler.py](tests/test_cases/test_cocotb/test_scheduler.py)
- [tests/test_cases/test_cocotb/test_synchronization_primitives.py](tests/test_cases/test_cocotb/test_synchronization_primitives.py)
- [tests/test_cases/test_cocotb/test_timing_triggers.py](tests/test_cases/test_cocotb/test_timing_triggers.py)

</details>



Timing Triggers in cocotb are a specialized category of triggers used to synchronize Python coroutines with the simulator's internal time-wheel and execution phases. They provide the mechanism to wait for specific durations or to yield control until the simulator reaches a stable state (e.g., after all signal updates have settled).

## Overview of Timing Triggers

Timing triggers allow testbench code to coordinate with the simulator by suspending coroutine execution until a time-based event or a simulator phase transition occurs.

The relationship between cocotb timing triggers and the simulator execution flow is shown below:

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Wait for 10ns"]
        B["Wait for signals to settle"]
        C["Wait for next step"]
    end

    subgraph "Code Entity Space (cocotb.triggers)"
        A --> Timer["Timer(10, 'ns')"]
        B --> ReadOnly["ReadOnly()"]
        B --> ReadWrite["ReadWrite()"]
        C --> NextTimeStep["NextTimeStep()"]
    end

    subgraph "Simulator Phases (GPI/VPI/VHPI)"
        Timer --> SimTime["Simulation Time Advance"]
        ReadWrite --> RWPhase["ReadWrite / Post-Settled Phase"]
        ReadOnly --> ROPhase["ReadOnly / Post-Post-Settled Phase"]
        NextTimeStep --> NextStep["Next Discrete Timestep"]
    end
```

Sources: [src/cocotb/triggers.py:18-29](), [src/cocotb/_gpi_triggers.py:1-50]()

## Timer Trigger

The `Timer` trigger allows a coroutine to wait for a specific amount of simulation time.

### Implementation and Data Flow
`Timer` inherits from `GPITrigger`. When a `Timer` is awaited, it calculates the required simulation steps based on the provided unit and the simulator's precision.

```mermaid
sequenceDiagram
    participant T as Timer Object
    participant U as cocotb.simtime
    participant S as Simulator (GPI)
    
    T->>U: _get_sim_steps(time, unit)
    U-->>T: steps (int)
    T->>S: register_timer_callback(steps)
    Note over S: Simulator advances time...
    S-->>T: timer_fired()
    T-->>T: _react()
```

Sources: [src/cocotb/_gpi_triggers.py:228-268](), [src/cocotb/simtime.py:1-100]()

### Precision and Rounding
Simulation time is internally represented as integer "steps". Converting a floating-point time (like `1.5ns`) to steps depends on the simulator precision (e.g., `1ps`).

- **Units**: Supported units include `'step'`, `'fs'`, `'ps'`, `'ns'`, `'us'`, `'ms'`, and `'sec'`. [src/cocotb/simtime.py:30-45]()
- **Rounding Modes**: Defined in `cocotb.simtime.RoundMode`.
    - `"error"`: Raises `ValueError` if the time cannot be exactly represented.
    - `"round"`, `"ceil"`, `"floor"`: Uses standard rounding logic to find the nearest step.

```python
# Wait for exactly 10ns
await Timer(10, "ns")

# Round up to the next step if 1.2ns isn't exactly representable
await Timer(1.2, "ns", round_mode="ceil")
```

Sources: [src/cocotb/utils.py:65-112](), [tests/test_cases/test_cocotb/test_timing_triggers.py:69-93]()

## Simulation Phase Triggers

Simulators execute in discrete phases within a single time step to ensure deterministic behavior between RTL logic and the testbench.

### ReadWrite Trigger
The `ReadWrite` trigger fires when the simulator enters a phase where signal values have settled, but the simulation time has not yet advanced. This is the standard phase for testbench components to perform non-blocking assignments or check combinatorial logic results.
- **Class**: `cocotb.triggers.ReadWrite`
- **Behavior**: Fires after all current-event-queue logic has executed. [src/cocotb/_gpi_triggers.py:186-200]()

### ReadOnly Trigger
The `ReadOnly` trigger fires at the very end of a time step. As the name implies, signal writes are strictly forbidden during this phase to prevent "delta-cycle" loops or non-deterministic behavior.
- **Class**: `cocotb.triggers.ReadOnly`
- **Constraint**: Attempting to write to a handle (e.g., `dut.sig.value = 1`) during this phase will raise a `RuntimeError`. [tests/test_cases/test_cocotb/test_timing_triggers.py:113-118]()

### NextTimeStep Trigger
The `NextTimeStep` trigger fires when the simulator moves to the next time step, before any logic in that new time step executes.
- **Class**: `cocotb.triggers.NextTimeStep` [src/cocotb/_gpi_triggers.py:214-225]()

Sources: [src/cocotb/_gpi_triggers.py:186-225](), [tests/test_cases/test_cocotb/test_timing_triggers.py:203-223]()

## Time Conversion Utilities

Cocotb provides utilities in `cocotb.utils` and `cocotb.simtime` to manage the conversion between physical time and simulator steps.

| Function | Purpose |
| :--- | :--- |
| `get_sim_time(unit)` | Returns current simulation time in the specified unit. |
| `get_sim_steps(time, unit)` | Converts a physical time value to simulator integer steps. |
| `get_time_from_sim_steps(steps, unit)` | Converts integer steps back to a physical time value. |
| `cocotb.simulator.get_precision()` | Returns the simulator's time precision as a power of 10 (e.g., -12 for ps). |

Sources: [src/cocotb/utils.py:30-112](), [src/cocotb/simtime.py:102-145](), [tests/test_cases/test_cocotb/test_timing_triggers.py:28-30]()

## Timeout Management

The `with_timeout` utility allows wrapping any trigger (timing or otherwise) with a maximum duration.

```python
from cocotb.triggers import with_timeout, RisingEdge, SimTimeoutError

try:
    # Wait for a rising edge, but no longer than 100ns
    await with_timeout(RisingEdge(dut.clk), 100, "ns")
except SimTimeoutError:
    dut._log.error("Clock stopped!")
```

Sources: [src/cocotb/_extended_awaitables.py:180-230](), [tests/test_cases/test_cocotb/test_timing_triggers.py:151-201]()

## Practical Considerations

### Clock Generation
While `Timer` can be used to manually toggle signals, the `cocotb.clock.Clock` class provides a high-performance implementation that can use either a Python coroutine (using `Timer`) or a native C++ implementation (`gpi`) depending on the simulator's capabilities.

```python
from cocotb.clock import Clock
# 10ns period clock
clk = Clock(dut.clk, 10, "ns")
clk.start() # Starts a background task
```

Sources: [src/cocotb/clock.py:53-148](), [tests/test_cases/test_cocotb/test_clock.py:35-71]()

### Negative/Zero Time
- **Zero Time**: `Timer(0)` is generally forbidden or discouraged as it can lead to infinite loops in the scheduler. Use `cocotb.triggers.NullTrigger()` to yield to the scheduler without advancing time.
- **Negative Time**: Passing a negative value to `Timer` will raise a `ValueError`. [tests/test_cases/test_cocotb/test_timing_triggers.py:239-247]()

Sources: [tests/test_cases/test_cocotb/test_timing_triggers.py:239-253](), [src/cocotb/_base_triggers.py:250-270]()

---

# Page: Edge and Value Triggers

# Edge and Value Triggers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/cocotb/_base_triggers.py](src/cocotb/_base_triggers.py)
- [src/cocotb/_bridge.py](src/cocotb/_bridge.py)
- [src/cocotb/_extended_awaitables.py](src/cocotb/_extended_awaitables.py)
- [src/cocotb/_gpi_triggers.py](src/cocotb/_gpi_triggers.py)
- [src/cocotb/clock.py](src/cocotb/clock.py)
- [src/cocotb/task.py](src/cocotb/task.py)
- [src/cocotb/triggers.py](src/cocotb/triggers.py)
- [src/cocotb/utils.py](src/cocotb/utils.py)
- [tests/test_cases/test_cocotb/Makefile](tests/test_cases/test_cocotb/Makefile)
- [tests/test_cases/test_cocotb/test_clock.py](tests/test_cases/test_cocotb/test_clock.py)
- [tests/test_cases/test_cocotb/test_deprecated.py](tests/test_cases/test_cocotb/test_deprecated.py)
- [tests/test_cases/test_cocotb/test_edge_triggers.py](tests/test_cases/test_cocotb/test_edge_triggers.py)
- [tests/test_cases/test_cocotb/test_scheduler.py](tests/test_cases/test_cocotb/test_scheduler.py)
- [tests/test_cases/test_cocotb/test_synchronization_primitives.py](tests/test_cases/test_cocotb/test_synchronization_primitives.py)
- [tests/test_cases/test_cocotb/test_timing_triggers.py](tests/test_cases/test_cocotb/test_timing_triggers.py)
- [tests/test_cases/test_first_on_coincident_triggers/Makefile](tests/test_cases/test_first_on_coincident_triggers/Makefile)
- [tests/test_cases/test_first_on_coincident_triggers/test.sv](tests/test_cases/test_first_on_coincident_triggers/test.sv)
- [tests/test_cases/test_first_on_coincident_triggers/test.vhd](tests/test_cases/test_first_on_coincident_triggers/test.vhd)
- [tests/test_cases/test_first_on_coincident_triggers/test_first_on_coincident_triggers.py](tests/test_cases/test_first_on_coincident_triggers/test_first_on_coincident_triggers.py)

</details>



This page describes edge and value triggers in cocotb, which are triggers that fire when signals change state. These triggers enable synchronization with simulation events such as clock edges and data changes.

For timing-based triggers (Timer, ReadOnly, ReadWrite, NextTimeStep), see [Timing Triggers](#4.1). For synchronization primitives (Event, Lock), see [Synchronization Primitives](#4.3). For the overall trigger system architecture, see [Triggers](#4).

---

## Overview

Edge and value triggers monitor signal state changes in the simulator and fire when specific conditions are met. These triggers register callbacks with the simulator via the GPI layer and are implemented as singleton objects per signal to optimize memory usage.

**Key Trigger Types:**

| Trigger Class | Fires When | Signal Requirements |
|---------------|------------|---------------------|
| `RisingEdge` | Signal transitions to `1` | Scalar `LogicObject` only |
| `FallingEdge` | Signal transitions to `0` | Scalar `LogicObject` only |
| `ValueChange` | Signal value changes | Any `ValueObjectBase` |

Sources: [src/cocotb/_gpi_triggers.py:265-349](), [tests/test_cases/test_cocotb/test_edge_triggers.py:1-32]()

---

## Class Hierarchy

```mermaid
classDiagram
    class Trigger {
        +_callbacks: dict
        +_prime()
        +_unprime()
        +__await__()
    }
    
    class GPITrigger {
        -_cbhdl: gpi_cb_hdl
        +_unprime()
        +_cleanup()
    }
    
    class _EdgeBase~_SignalType~ {
        +signal: _SignalType
        +_edge_type: int
        +_prime(callback)
        +__repr__()
    }
    
    class RisingEdge {
        +_edge_type = RISING
        +__new__(signal)
    }
    
    class FallingEdge {
        +_edge_type = FALLING
        +__new__(signal)
    }
    
    class ValueChange {
        +_edge_type = VALUE_CHANGE
        +__new__(signal)
    }
    
    Trigger <|-- GPITrigger
    GPITrigger <|-- _EdgeBase
    _EdgeBase <|-- RisingEdge
    _EdgeBase <|-- FallingEdge
    _EdgeBase <|-- ValueChange
```

**Diagram: Edge Trigger Class Hierarchy**

All edge and value triggers inherit from `GPITrigger`, which manages interaction with the simulator through GPI callbacks. The `_EdgeBase` generic class provides common implementation for all edge-based triggers, with specific edge types differentiated by the `_edge_type` class variable.

Sources: [src/cocotb/_gpi_triggers.py:36-52](), [src/cocotb/_gpi_triggers.py:236-263](), [src/cocotb/_base_triggers.py:51-115]()

---

## RisingEdge Trigger

`RisingEdge` fires when a signal transitions to `1`. It only accepts scalar `LogicObject` signals (single-bit logic or bit types).

**Constructor:**
```python
RisingEdge(signal: cocotb.handle.LogicObject) -> RisingEdge
```

**Usage Example:**
```python
# Direct construction
await RisingEdge(dut.clk)

# Preferred style using signal property
await dut.clk.rising_edge
```

**Implementation Details:**

The `__new__` method at [src/cocotb/_gpi_triggers.py:286-291]() validates that the signal is a `LogicObject` and returns the signal's cached `rising_edge` property instead of creating a new instance. This singleton pattern ensures only one `RisingEdge` instance exists per signal.

The trigger registers with the simulator using `simulator.register_value_change_callback()` with `_edge_type = simulator.RISING` at [src/cocotb/_gpi_triggers.py:284]().

**Behavior Notes:**
- On many simulators, transitions from non-`0`/`1` values (like `X`, `Z`) to `1` also fire the trigger, not just `0` to `1` transitions.
- Attempting to use with multi-bit signals raises `TypeError`.

Sources: [src/cocotb/_gpi_triggers.py:265-292](), [tests/test_cases/test_cocotb/test_edge_triggers.py:65-75]()

---

## FallingEdge Trigger

`FallingEdge` fires when a signal transitions to `0`. Like `RisingEdge`, it only accepts scalar `LogicObject` signals.

**Constructor:**
```python
FallingEdge(signal: cocotb.handle.LogicObject) -> FallingEdge
```

**Usage Example:**
```python
# Direct construction
await FallingEdge(dut.clk)

# Preferred style using signal property
await dut.clk.falling_edge
```

**Implementation Details:**

Similar to `RisingEdge`, the `__new__` method at [src/cocotb/_gpi_triggers.py:315-320]() validates the signal type and returns the cached `falling_edge` property. The trigger uses `_edge_type = simulator.FALLING` at [src/cocotb/_gpi_triggers.py:313]().

**Behavior Notes:**
- Transitions from non-`0`/`1` values to `0` also fire the trigger on many simulators.
- Only valid for scalar logic/bit signals.

Sources: [src/cocotb/_gpi_triggers.py:294-321](), [tests/test_cases/test_cocotb/test_edge_triggers.py:78-88]()

---

## ValueChange Trigger

`ValueChange` fires on any value change of a signal, regardless of direction. It accepts any signal derived from `_NonIndexableValueObjectBase`, including multi-bit vectors and non-logic types.

**Constructor:**
```python
ValueChange(signal: cocotb.handle._NonIndexableValueObjectBase) -> ValueChange
```

**Usage Example:**
```python
# Direct construction
await ValueChange(dut.data_bus)

# Preferred style using signal property
await dut.data_bus.value_change
```

**Implementation Details:**

The `__new__` method at [src/cocotb/_gpi_triggers.py:340-348]() validates the signal type and returns the cached `value_change` property. The trigger uses `_edge_type = simulator.VALUE_CHANGE` at [src/cocotb/_gpi_triggers.py:338]().

**Vector Behavior:**

For multi-bit vectors, `ValueChange` fires when any bit in the vector changes. The test at [tests/test_cases/test_cocotb/test_edge_triggers.py:91-118]() demonstrates this behavior with varying values on a signal.

Sources: [src/cocotb/_gpi_triggers.py:323-349](), [tests/test_cases/test_cocotb/test_edge_triggers.py:91-118]()

---

## Preferred Usage Patterns

Cocotb provides signal properties that return the appropriate edge trigger, which is the preferred usage pattern.

```mermaid
graph LR
    subgraph "Deprecated Pattern"
        D1["await RisingEdge(dut.clk)"]
    end
    
    subgraph "Preferred Pattern"
        P1["await dut.clk.rising_edge"]
    end
    
    subgraph "Signal Properties"
        SP1["LogicObject.rising_edge"]
        SP2["LogicObject.falling_edge"]
        SP3["NonArrayValueObject.value_change"]
    end
    
    P1 --> SP1
    D1 -.legacy.-> SP1
```

**Diagram: Usage Pattern Comparison**

**Signal Property Access:**

| Signal Method | Equivalent Trigger | Availability |
|---------------|-------------------|--------------|
| `signal.rising_edge` | `RisingEdge(signal)` | `LogicObject` only |
| `signal.falling_edge` | `FallingEdge(signal)` | `LogicObject` only |
| `signal.value_change` | `ValueChange(signal)` | All `ValueObjectBase` |

The property-based approach is clearer and more Pythonic. All three trigger constructors now return the signal's cached trigger property, so both patterns are functionally identical.

Sources: [src/cocotb/_gpi_triggers.py:286-291](), [src/cocotb/_gpi_triggers.py:315-320](), [tests/test_cases/test_cocotb/test_edge_triggers.py:197-217]()

---

## Trigger Priming and Firing

```mermaid
sequenceDiagram
    participant Test as Test Coroutine (Task)
    participant Scheduler as cocotb.scheduler
    participant EdgeTrigger as GPITrigger Subclass
    participant GPI as simulator (GPI)
    
    Test->>EdgeTrigger: await trigger
    EdgeTrigger->>Scheduler: yield self
    Scheduler->>EdgeTrigger: _prime(callback)
    EdgeTrigger->>GPI: register_value_change_callback(handle, edge_type)
    
    Note over GPI: Simulator event occurs
    
    GPI->>EdgeTrigger: callback()
    EdgeTrigger->>EdgeTrigger: _react()
    EdgeTrigger->>Scheduler: TriggerCallback._run()
    Scheduler->>Test: Resume Task
```

**Diagram: Edge Trigger Execution Flow**

**Priming Process:**

1. When a task awaits an edge trigger, the scheduler calls `_prime(callback)` on the trigger [src/cocotb/_base_triggers.py:72]().
2. `_prime()` calls `simulator.register_value_change_callback()` with the signal handle and edge type [src/cocotb/_gpi_triggers.py:252-259]().
3. The GPI layer registers a callback with the simulator using VPI, VHPI, or FLI.
4. The simulator monitors the signal and fires the callback when the condition is met.

**Key Methods:**

- `_prime(callback)` at [src/cocotb/_gpi_triggers.py:252-259]() registers the callback.
- `_unprime()` at [src/cocotb/_gpi_triggers.py:43-47]() deregisters via `_cbhdl.deregister()`.
- `_cleanup()` at [src/cocotb/_gpi_triggers.py:49-51]() clears the callback handle.

Sources: [src/cocotb/_gpi_triggers.py:236-263](), [src/cocotb/_gpi_triggers.py:36-52](), [src/cocotb/_base_triggers.py:61-73]()

---

## Singleton Behavior

All edge and value triggers implement a singleton pattern per signal. When you create a trigger for a signal, you always get the same instance.

**Singleton Implementation:**

```mermaid
graph TB
    subgraph "Trigger Factory Logic"
        C1["RisingEdge(dut.clk)"]
        C1 --> N1["__new__ called"]
        N1 --> S1{"Cached in signal.rising_edge?"}
        S1 -- "No" --> M1["_make() creates instance"]
        M1 --> R1["Return new instance"]
        S1 -- "Yes" --> R2["Return cached instance"]
    end
    
    R1 -.same object.-> R2
```

**Diagram: Singleton Pattern for Edge Triggers**

The `__new__` methods for `RisingEdge`, `FallingEdge`, and `ValueChange` do not create new instances if one already exists for that signal. Instead, they return the signal's cached trigger property. This ensures:

1. Memory efficiency - only one trigger instance per signal.
2. Identity preservation - `RisingEdge(sig) is RisingEdge(sig)` is always `True`.
3. Callback management - only one GPI callback is registered per signal.

The test at [tests/test_cases/test_cocotb/test_edge_triggers.py:178-195]() verifies this behavior:

```python
re = RisingEdge(dut.clk)
fe = FallingEdge(dut.clk)
e = ValueChange(dut.clk)

assert re is RisingEdge(dut.clk)
assert fe is FallingEdge(dut.clk)
assert e is ValueChange(dut.clk)
```

Sources: [src/cocotb/_gpi_triggers.py:286-291](), [tests/test_cases/test_cocotb/test_edge_triggers.py:178-195]()

---

## ClockCycles Helper

The `ClockCycles` waitable uses edge triggers internally to wait for a specified number of clock transitions.

**Constructor:**
```python
ClockCycles(
    signal: LogicObject,
    num_cycles: int,
    edge_type: Type[RisingEdge] | Type[FallingEdge] | Type[ValueChange] = RisingEdge,
    *,
    rising: bool | None = None
) -> ClockCycles
```

**Usage Examples:**
```python
# Wait for 10 rising edges
await ClockCycles(dut.clk, 10)

# Wait for 5 falling edges
await ClockCycles(dut.clk, 5, FallingEdge)
```

**Implementation:**

The `_wait()` method at [src/cocotb/_extended_awaitables.py:292-296]() creates the appropriate edge trigger and awaits it in a loop:

```python
async def _wait(self) -> "ClockCycles":
    trigger = self._edge_type(self._signal)
    for _ in range(self._num_cycles):
        await trigger
    return self
```

Sources: [src/cocotb/_extended_awaitables.py:206-300](), [tests/test_cases/test_cocotb/test_edge_triggers.py:220-273]()

---

## Signal Type Requirements

Edge and value triggers have different requirements for the signals they accept.

**Trigger Requirements Table:**

| Trigger | Required Base Type | Additional Constraints | Example Valid Signals |
|---------|-------------------|------------------------|----------------------|
| `RisingEdge` | `LogicObject` | Must be scalar (1-bit) | `dut.clk`, `dut.reset` |
| `FallingEdge` | `LogicObject` | Must be scalar (1-bit) | `dut.clk`, `dut.enable` |
| `ValueChange` | `_NonIndexableValueObjectBase` | Any non-array value object | `dut.data_bus`, `dut.clk` |

**Type Check Locations:**
- `RisingEdge.__new__()` at [src/cocotb/_gpi_triggers.py:286-291]().
- `FallingEdge.__new__()` at [src/cocotb/_gpi_triggers.py:315-320]().
- `ValueChange.__new__()` at [src/cocotb/_gpi_triggers.py:340-348]().

Attempting to use `RisingEdge` on a multi-bit vector or non-logic signal raises `TypeError` [src/cocotb/_gpi_triggers.py:288]().

Sources: [src/cocotb/_gpi_triggers.py:286-320](), [src/cocotb/_gpi_triggers.py:340-348]()

---

## Deprecated Edge Trigger

The `Edge` class was deprecated in cocotb 2.0 in favor of `ValueChange`. It is functionally identical to `ValueChange` but returns a different internal property.

**Migration:**
```python
# Deprecated
await Edge(dut.signal)

# Replacement
await ValueChange(dut.signal)
# or preferably
await dut.signal.value_change
```

Sources: [src/cocotb/_gpi_triggers.py:351-375](), [tests/test_cases/test_cocotb/test_deprecated.py:166-171]()

---

# Page: Synchronization Primitives

# Synchronization Primitives

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/newsfragments/5163.feature.rst](docs/source/newsfragments/5163.feature.rst)
- [docs/source/newsfragments/5165.feature.1.rst](docs/source/newsfragments/5165.feature.1.rst)
- [docs/source/newsfragments/5165.feature.2.rst](docs/source/newsfragments/5165.feature.2.rst)
- [docs/source/newsfragments/5165.feature.rst](docs/source/newsfragments/5165.feature.rst)
- [src/cocotb/_base_triggers.py](src/cocotb/_base_triggers.py)
- [src/cocotb/_bridge.py](src/cocotb/_bridge.py)
- [src/cocotb/_concurrent_waiters.py](src/cocotb/_concurrent_waiters.py)
- [src/cocotb/_extended_awaitables.py](src/cocotb/_extended_awaitables.py)
- [src/cocotb/_gpi_triggers.py](src/cocotb/_gpi_triggers.py)
- [src/cocotb/_task_manager.py](src/cocotb/_task_manager.py)
- [src/cocotb/clock.py](src/cocotb/clock.py)
- [src/cocotb/task.py](src/cocotb/task.py)
- [src/cocotb/triggers.py](src/cocotb/triggers.py)
- [src/cocotb/utils.py](src/cocotb/utils.py)
- [tests/test_cases/test_cocotb/Makefile](tests/test_cases/test_cocotb/Makefile)
- [tests/test_cases/test_cocotb/test_clock.py](tests/test_cases/test_cocotb/test_clock.py)
- [tests/test_cases/test_cocotb/test_deprecated.py](tests/test_cases/test_cocotb/test_deprecated.py)
- [tests/test_cases/test_cocotb/test_edge_triggers.py](tests/test_cases/test_cocotb/test_edge_triggers.py)
- [tests/test_cases/test_cocotb/test_scheduler.py](tests/test_cases/test_cocotb/test_scheduler.py)
- [tests/test_cases/test_cocotb/test_synchronization_primitives.py](tests/test_cases/test_cocotb/test_synchronization_primitives.py)
- [tests/test_cases/test_cocotb/test_task_manager.py](tests/test_cases/test_cocotb/test_task_manager.py)
- [tests/test_cases/test_cocotb/test_timing_triggers.py](tests/test_cases/test_cocotb/test_timing_triggers.py)
- [tests/test_cases/test_cocotb/test_waiters.py](tests/test_cases/test_cocotb/test_waiters.py)

</details>



Synchronization primitives in cocotb provide mechanisms for coordinating execution between concurrent tasks. They enable tasks to communicate and synchronize their execution state, which is essential for building complex testbenches with multiple concurrent processes.

For information about timing-related triggers like `Timer` and `RisingEdge`, see [4.1 Timing Triggers]().

## Overview of Synchronization Primitives

Cocotb provides several synchronization primitives that coordinate the execution of concurrent tasks:

1.  **Event**: A mechanism to notify one or more waiting tasks when something occurs.
2.  **Lock**: A mutual exclusion mechanism to protect shared resources.
3.  **First**: A trigger that fires when any one of multiple specified events occurs.
4.  **Combine**: A trigger that fires when all of multiple specified events have occurred.
5.  **ClockCycles**: A specialized trigger that waits for a specific number of edges on a clock signal.
6.  **with_timeout**: A function that adds a timeout to any awaitable object.
7.  **gather**: A function that waits for multiple awaitables to complete and returns their results.

### Code Entity Mapping

The following diagram maps natural language concepts to the specific classes and functions in the cocotb codebase.

```mermaid
graph TD
    subgraph "cocotb.triggers"
        Event_C["Event (class)"]
        Lock_C["Lock (class)"]
        First_C["First (class)"]
        Combine_C["Combine (class)"]
        ClockCycles_C["ClockCycles (class)"]
        timeout_F["with_timeout (function)"]
        gather_F["gather (function)"]
    end

    Sync["Coordination Concepts"] --- Event_C
    Sync --- Lock_C
    
    Logic["Logic Combinators"] --- First_C
    Logic --- Combine_C
    Logic --- gather_F
    
    Timing["Timing Constraints"] --- ClockCycles_C
    Timing --- timeout_F
```
Sources: [src/cocotb/triggers.py:8-17](), [src/cocotb/triggers.py:32-57]()

## The Event Class

The `Event` class provides a way for one task to signal one or more waiting tasks. Unlike the `_Event` trigger which is a single-use object for the scheduler, the `Event` class is a high-level primitive that manages state.

### Implementation and Data Flow

When a task calls `wait()`, it receives an instance of `_Event` [src/cocotb/_base_triggers.py:142-172](). This internal trigger tracks whether the parent `Event` has been fired. If the event is already set, `_Event._prime()` immediately calls `_react()` to resume the task [src/cocotb/_base_triggers.py:129-133]().

| Method | Description | Implementation Detail |
| :--- | :--- | :--- |
| `set()` | Sets the event and unblocks all waiters. | Calls `_event._react()` which triggers all registered callbacks [src/cocotb/_base_triggers.py:218-228](). |
| `wait()` | Returns a trigger to block until set. | Creates a unique `_Event` instance to maintain task-to-trigger mapping [src/cocotb/_base_triggers.py:230-235](). |
| `clear()` | Resets the event state to unset. | Re-instantiates the internal `_event` trigger [src/cocotb/_base_triggers.py:237-241](). |
| `is_set()` | Returns the firing state. | Checks the internal `_fired` boolean [src/cocotb/_base_triggers.py:243-245](). |

**Warning:** Multiple tasks are not allowed to share a single `_Event` trigger instance returned by `wait()`; each task must call `wait()` to get its own trigger [tests/test_cases/test_cocotb/test_synchronization_primitives.py:230-241]().

Sources: [src/cocotb/_base_triggers.py:116-245](), [tests/test_cases/test_cocotb/test_synchronization_primitives.py:230-241]()

## The Lock Class

The `Lock` class provides mutual exclusion, ensuring only one task accesses a protected section. It implements the `AbstractAsyncContextManager` interface, allowing use with `async with` [src/cocotb/_base_triggers.py:287-290]().

### Lock Acquisition Flow

```mermaid
sequenceDiagram
    participant TaskA as "Task A"
    participant Lock as "Lock Object"
    participant TaskB as "Task B"
    
    TaskA->>Lock: acquire()
    Note over Lock: Lock free. Task A gains ownership.
    TaskA->>Lock: _react()
    
    TaskB->>Lock: acquire()
    Note over Lock: Lock busy. Task B added to _waiters.
    
    TaskA->>Lock: release()
    Note over Lock: Pops Task B from _waiters.
    Lock->>TaskB: _react()
```

### Order and Fairness
`Lock` guarantees fair scheduling by maintaining a `collections.deque` of waiters [src/cocotb/_base_triggers.py:302-304](). When `release()` is called, the lock is passed to the next waiter in FIFO order [src/cocotb/_base_triggers.py:381-396]().

Sources: [src/cocotb/_base_triggers.py:287-412](), [tests/test_cases/test_cocotb/test_synchronization_primitives.py:168-194]()

## Logic Combinators: First and Combine

These classes allow for complex trigger logic by wrapping multiple underlying triggers.

### First (Trigger OR)
`First` fires when the *first* of its input triggers fires.
- **Implementation**: It starts a helper task for each input trigger [src/cocotb/_extended_awaitables.py:116-120]().
- **Cleanup**: Once the first trigger fires, all other helper tasks are cancelled to prevent side effects [src/cocotb/_extended_awaitables.py:133-140]().
- **Result**: The `await First(...)` expression returns the result of the trigger that finished first [src/cocotb/_extended_awaitables.py:131-132]().

### Combine (Trigger AND)
`Combine` fires only after *all* input triggers have fired.
- **Implementation**: It waits for all internal tasks to complete using a mechanism similar to `Join` [src/cocotb/_extended_awaitables.py:186-206]().
- **Error Handling**: If any trigger raises an exception, the `Combine` object fails immediately and cancels remaining triggers [src/cocotb/_extended_awaitables.py:201-204]().

Sources: [src/cocotb/_extended_awaitables.py:78-206]()

## ClockCycles

`ClockCycles` is a specialized awaitable that blocks for a specific number of edges on a signal [src/cocotb/_extended_awaitables.py:215-220]().

- **Parameters**: It takes a `signal`, the `num_cycles`, and the `edge_type` (defaulting to `RisingEdge`) [src/cocotb/_extended_awaitables.py:240-244]().
- **Logic**: It iteratively awaits the specified edge type until the counter reaches zero [src/cocotb/_extended_awaitables.py:265-271]().

Sources: [src/cocotb/_extended_awaitables.py:215-271](), [tests/test_cases/test_cocotb/test_edge_triggers.py:220-257]()

## Timeouts and Gather

### with_timeout
The `with_timeout` function wraps an awaitable with a `Timer`. If the timer expires before the awaitable completes, it raises a `SimTimeoutError` [src/cocotb/_extended_awaitables.py:304-325](). It internally uses `First` to race the timer against the target awaitable [src/cocotb/_extended_awaitables.py:360-366]().

### gather
The `gather` function (and its alias `wait`) concurrently executes multiple awaitables and blocks until all are finished [src/cocotb/_concurrent_waiters.py:35-42]().
- It returns a list of results in the same order as the input awaitables [src/cocotb/_concurrent_waiters.py:101-103]().
- If any awaitable fails, the others are cancelled [src/cocotb/_concurrent_waiters.py:90-95]().

Sources: [src/cocotb/_extended_awaitables.py:304-370](), [src/cocotb/_concurrent_waiters.py:35-103]()

## Task Cancellation and Cleanup

Since cocotb 2.0, synchronization primitives interact heavily with the `Task` lifecycle. When a `Task` is cancelled, it may be waiting on a `Trigger`.

```mermaid
graph LR
    Task["Task Object"] -- "await" --> Trig["Trigger (Lock/Event/etc)"]
    Scheduler["Scheduler"] -- "cancel()" --> Task
    Task -- "Exception" --> Trig
    Trig -- "_deregister()" --> Trig
    Note over Trig: Cleans up internal callbacks
```

- **Cancellation**: If a task awaiting a `Lock` is cancelled, the `Lock` automatically removes that task from its internal `_waiters` queue during `_deregister()` to prevent deadlocks [src/cocotb/_base_triggers.py:339-341]().
- **Join/TaskComplete**: Awaiting a `Task` directly (or via `Join`) is a common synchronization pattern. If a task is already finished, awaiting it returns the cached result immediately [tests/test_cases/test_cocotb/test_scheduler.py:99-123]().

Sources: [src/cocotb/task.py:291-310](), [src/cocotb/_base_triggers.py:75-82](), [tests/test_cases/test_cocotb/test_scheduler.py:45-76]()

---

# Page: Clock Generation

# Clock Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [examples/simple_dff/.gitignore](examples/simple_dff/.gitignore)
- [examples/simple_dff/Makefile](examples/simple_dff/Makefile)
- [examples/simple_dff/dff.sv](examples/simple_dff/dff.sv)
- [examples/simple_dff/dff.vhdl](examples/simple_dff/dff.vhdl)
- [examples/simple_dff/test_dff.py](examples/simple_dff/test_dff.py)
- [src/cocotb/_base_triggers.py](src/cocotb/_base_triggers.py)
- [src/cocotb/_bridge.py](src/cocotb/_bridge.py)
- [src/cocotb/_extended_awaitables.py](src/cocotb/_extended_awaitables.py)
- [src/cocotb/_gpi_triggers.py](src/cocotb/_gpi_triggers.py)
- [src/cocotb/clock.py](src/cocotb/clock.py)
- [src/cocotb/utils.py](src/cocotb/utils.py)
- [tests/test_cases/test_cocotb/test_clock.py](tests/test_cases/test_cocotb/test_clock.py)
- [tests/test_cases/test_cocotb/test_synchronization_primitives.py](tests/test_cases/test_cocotb/test_synchronization_primitives.py)

</details>



This page documents cocotb's clock generation facilities, primarily the `Clock` class used to drive clock signals in simulations. Clock generation is a common requirement in hardware verification, and cocotb provides both high-level convenience classes and examples for custom implementations.

For information about waiting for clock edges, see [Edge and Value Triggers](#4.2).

## Purpose and Scope

The `Clock` class provides a simple way to drive periodic clock signals in HDL simulations. It supports:

- Configurable period and duty cycle.
- Multiple implementation backends: a high-performance GPI C implementation or a flexible Python coroutine implementation [src/cocotb/clock.py:75-81]().
- Different signal write actions: `Immediate`, `Deposit`, or `Force` [src/cocotb/clock.py:82-88]().
- Utility methods for waiting for a specific number of clock cycles [src/cocotb/clock.py:359-360]().

This page focuses on the `Clock` class and related clock generation utilities. For custom timing requirements beyond simple periodic clocks, users can implement their own clock generators using standard cocotb triggers [src/cocotb/clock.py:102-138]().

**Sources:** [src/cocotb/clock.py:7-148]()

## Clock Class Architecture

The `Clock` class supports two distinct implementations, selected via the `impl` parameter at instantiation [src/cocotb/clock.py:166-205]().

### Code Entity Mapping

The following diagram bridges the natural language concepts to the specific code entities in `src/cocotb/clock.py`.

**Clock Implementation Entities**
```mermaid
graph TB
    subgraph "Python Entry Point"
        Clock["Clock (class)"]
        Start["Clock.start() (method)"]
    end
    
    subgraph "Implementation Selection"
        ImplChoice{"_impl (attribute)"}
    end
    
    subgraph "C-Backend (GPI)"
        GPI_Lib["cocotb.simulator (module)"]
        GPI_Create["clock_create() (C-function)"]
        GPI_Obj["cpp_clock (C++ class)"]
    end
    
    subgraph "Python-Backend (PY)"
        PY_Drive["_drive() (async method)"]
        PY_Timer["Timer (trigger)"]
        PY_Set["signal.set() (handle method)"]
    end
    
    Clock -- "calls" --> Start
    Start -- "checks" --> ImplChoice
    ImplChoice -- "'gpi'" --> GPI_Lib
    GPI_Lib -- "invokes" --> GPI_Create
    GPI_Create -- "returns" --> GPI_Obj
    ImplChoice -- "'py'" --> PY_Drive
    PY_Drive -- "awaits" --> PY_Timer
    PY_Drive -- "updates" --> PY_Set
```
**Sources:** [src/cocotb/clock.py:53-420](), [src/cocotb/simulator.py:1-100]()

### Implementation Selection Logic

The implementation is chosen based on the `impl` parameter and the `COCOTB_TRUST_INERTIAL_WRITES` environment variable [src/cocotb/clock.py:96-100]():

| `impl` value | Selection Behavior |
|--------------|--------------------|
| `"gpi"`      | Explicitly uses the GPI C++ implementation [src/cocotb/clock.py:199-200](). |
| `"py"`       | Explicitly uses the Python coroutine implementation [src/cocotb/clock.py:199-200](). |
| `None` (default) | Automatically selects `"gpi"` if `_trust_inertial` is true (via environment variable), otherwise `"py"` [src/cocotb/clock.py:197-198](). |

The GPI implementation is generally faster as it offloads the toggling to the simulator's C++ layer, but it relies on the simulator's inertial write mechanism. The Python implementation uses explicit `Timer` triggers and provides more transparency within the cocotb scheduler [src/cocotb/clock.py:75-100]().

**Sources:** [src/cocotb/clock.py:197-205](), [src/cocotb/handle.py:28-29]()

## Basic Usage

### Creating and Starting a Clock

The standard pattern involves instantiating the `Clock` object and calling `.start()` [src/cocotb/clock.py:56-59]().

```python
from cocotb.clock import Clock
import cocotb

@cocotb.test()
async def test_example(dut):
    # Create a 10 MHz clock (100 ns period)
    clock = Clock(dut.clk, 100, unit="ns")
    
    # Start driving the clock. This returns a Task.
    clock.start()
    
    # Clock runs indefinitely in background. 
    # Use await to advance simulation time.
    await Timer(1000, "ns")
    
    # Stop the clock by canceling the internal task
    clock.stop()
```

The `start()` method automatically calls `cocotb.start_soon()` and stores the resulting `Task` object in `self._task` [src/cocotb/clock.py:281-342]().

**Sources:** [src/cocotb/clock.py:281-357](), [examples/simple_dff/test_dff.py:24-27]()

### Clock Parameters

| Parameter | Type | Description |
|-----------|------|-------------|
| `signal` | `LogicObject` | The clock handle to be driven [src/cocotb/clock.py:163](). |
| `period` | `float`, `Fraction`, `Decimal` | The total clock period [src/cocotb/clock.py:164](). |
| `unit` | `TimeUnit` | Time unit (e.g., `'ns'`, `'ps'`, or `'step'`) [src/cocotb/clock.py:165](). |
| `impl` | `'gpi'`, `'py'`, or `None` | Implementation backend selection [src/cocotb/clock.py:166](). |
| `set_action` | `Immediate`, `Deposit`, or `Force` | Action for setting signal value [src/cocotb/clock.py:169](). |
| `period_high` | `float`, `Fraction`, `Decimal` | Duration the clock remains at `1` [src/cocotb/clock.py:170](). |

**Sources:** [src/cocotb/clock.py:161-171]()

## Clock Properties and Methods

### Properties

The `Clock` class exposes several read-only properties for introspection [src/cocotb/clock.py:224-272]():

- `signal`: Returns the `LogicObject` handle [src/cocotb/clock.py:224-227]().
- `period`: Returns the period in user units [src/cocotb/clock.py:229-232]().
- `period_high`: Returns the high-time in user units [src/cocotb/clock.py:234-242]().
- `unit`: Returns the `TimeUnit` string [src/cocotb/clock.py:244-247]().
- `impl`: Returns the actual implementation used (`'gpi'` or `'py'`) [src/cocotb/clock.py:249-252]().
- `set_action`: Returns the class used for writes (`Immediate`, `Deposit`, or `Force`) [src/cocotb/clock.py:254-257]().

**Sources:** [src/cocotb/clock.py:224-272]()

### Methods

#### `start(start_high: bool = True) -> Task[None]`
Begins driving the signal. 
- `start_high`: If `True` (default), the clock starts at `1`. If `False`, starts at `0` [src/cocotb/clock.py:274-279]().
- Raises `RuntimeError` if the clock is already running [src/cocotb/clock.py:283-284]().

#### `stop() -> None`
Stops the clock by canceling the internal `Task` [src/cocotb/clock.py:344-357]().
- Raises `RuntimeError` if the clock is not running [src/cocotb/clock.py:346-347]().

#### `async cycles(num_cycles: int, edge_type: type[RisingEdge] | type[FallingEdge] | type[ValueChange] = RisingEdge) -> None`
Waits for a specified number of clock cycles [src/cocotb/clock.py:359-360]().
- This method optimizes long waits by calculating the required simulation steps and using a single `Timer` for the bulk of the wait [src/cocotb/clock.py:384-391]().

**Sources:** [src/cocotb/clock.py:274-403]()

## Implementation Details

### Execution Flow

The following sequence diagram illustrates the internal interaction between the `Clock` class, the cocotb `Scheduler`, and the `simulator` interface.

**Clock Start Sequence**
```mermaid
sequenceDiagram
    participant U as User Code
    participant C as Clock Instance
    participant S as cocotb.Scheduler
    participant G as simulator (GPI)
    
    U->>C: start(start_high=True)
    C->>C: Calculate period_steps
    
    alt impl == "gpi"
        C->>G: clock_create(signal_handle)
        G-->>C: cpp_clock_handle
        C->>G: cpp_clock_handle.start(...)
        C->>S: start_soon(_drive_gpi)
    else impl == "py"
        C->>S: start_soon(_drive_py)
    end
    
    Note over S: Task begins background execution
    S-->>C: Task object
    C-->>U: Task object
```
**Sources:** [src/cocotb/clock.py:281-342](), [src/cocotb/simulator.py:22-23]()

### Period and Time Step Calculation
Both implementations convert user-specified time to simulator steps using `get_sim_steps` [src/cocotb/clock.py:185]().
- If `period_high` is not provided, it defaults to half the period [src/cocotb/clock.py:218]().
- The implementation validates that the period and high-time are multiples of the simulator's time precision [src/cocotb/clock.py:185-187]().

**Sources:** [src/cocotb/clock.py:183-222](), [src/cocotb/utils.py:65-112]()

### Custom Clock Generators
For requirements like phase shifts or frequency hopping, users can implement custom generators using `async def` and `Timer` [src/cocotb/clock.py:107-117]().

```python
async def custom_clock(signal, high_ns, low_ns):
    while True:
        signal.value = 1
        await Timer(high_ns, unit="ns")
        signal.value = 0
        await Timer(low_ns, unit="ns")

cocotb.start_soon(custom_clock(dut.clk, 5, 5))
```

**Sources:** [src/cocotb/clock.py:102-138]()

## Configuration and Defaults

### Default Write Action
The `Clock` class uses `Deposit` as the default `set_action` [src/cocotb/clock.py:152-154](). This can be overridden globally by setting `Clock.default_set_action` or per-instance via the constructor [src/cocotb/clock.py:189-191]().

### Asymmetric Duty Cycles
By providing `period_high`, users can define asymmetric clocks. `period_high` must be strictly less than `period` [src/cocotb/clock.py:209-210]().

**Sources:** [src/cocotb/clock.py:152-159](), [src/cocotb/clock.py:207-222]()

---

# Page: Handle System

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

# Page: Handle Hierarchy

# Handle Hierarchy

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/newsfragments/5483.feature.rst](docs/source/newsfragments/5483.feature.rst)
- [src/cocotb/handle.py](src/cocotb/handle.py)
- [src/cocotb_tools/_vendor/README.md](src/cocotb_tools/_vendor/README.md)
- [src/cocotb_tools/_vendor/__init__.py](src/cocotb_tools/_vendor/__init__.py)
- [src/cocotb_tools/_vendor/distutils_version.py](src/cocotb_tools/_vendor/distutils_version.py)
- [tests/designs/sample_module/sample_module.sv](tests/designs/sample_module/sample_module.sv)
- [tests/designs/sample_module/sample_module.vhdl](tests/designs/sample_module/sample_module.vhdl)
- [tests/designs/sample_module/sample_module_1.vhdl](tests/designs/sample_module/sample_module_1.vhdl)
- [tests/test_cases/test_array/test_array.py](tests/test_cases/test_array/test_array.py)
- [tests/test_cases/test_array_simple/test_array_simple.py](tests/test_cases/test_array_simple/test_array_simple.py)
- [tests/test_cases/test_cocotb/test_handle.py](tests/test_cases/test_cocotb/test_handle.py)
- [tests/test_cases/test_compare/test_compare.py](tests/test_cases/test_compare/test_compare.py)
- [tests/test_cases/test_discovery/test_discovery.py](tests/test_cases/test_discovery/test_discovery.py)
- [tests/test_cases/test_iteration_mixedlang/test_iteration.py](tests/test_cases/test_iteration_mixedlang/test_iteration.py)
- [tests/test_cases/test_iteration_verilog/test_iteration_es.py](tests/test_cases/test_iteration_verilog/test_iteration_es.py)
- [tests/test_cases/test_iteration_vhdl/test_iteration.py](tests/test_cases/test_iteration_vhdl/test_iteration.py)
- [tests/test_cases/test_packed_union/test_packed_union.py](tests/test_cases/test_packed_union/test_packed_union.py)
- [tests/test_cases/test_struct/test_struct.py](tests/test_cases/test_struct/test_struct.py)
- [tests/test_cases/test_verilog_access/test_verilog_access.py](tests/test_cases/test_verilog_access/test_verilog_access.py)
- [tests/test_cases/test_vhdl_access/test_vhdl_access.py](tests/test_cases/test_vhdl_access/test_vhdl_access.py)

</details>



This page documents the handle hierarchy system in cocotb, which provides Python objects that represent simulator entities (signals, modules, arrays, etc.) in the Device Under Test (DUT). The handle hierarchy defines the class structure, inheritance relationships, and mechanisms for discovering and accessing simulator objects.

For information about reading and writing values to handles, see [Value Manipulation](#5.3). For details on the underlying simulator interface layer, see [Generic Programming Interface (GPI)](#7.1).

## Overview

The handle system provides a Python API to interact with HDL design hierarchy and signals. Every simulator object accessible from cocotb is represented by a handle class that inherits from `SimHandleBase`. The hierarchy is organized into two main categories:

- **Hierarchical objects**: Containers like modules, generate blocks, and arrays that hold other objects but have no value themselves.
- **Value objects**: Signals, registers, and variables that hold values and can be read or written.

**Class Hierarchy Diagram**

```mermaid
graph TB
    SimHandleBase["SimHandleBase<br/>(Abstract Base)"]
    
    HierarchyBase["_HierarchyObjectBase<br/>(Abstract)"]
    ValueBase["ValueObjectBase<br/>(Abstract)"]
    RangeableMixin["_RangeableObjectMixin"]
    
    HierarchyObject["HierarchyObject<br/>(Named children)"]
    HierarchyArrayObject["HierarchyArrayObject<br/>(Indexed children)"]
    
    ArrayObject["ArrayObject<br/>(Array of values)"]
    LogicObject["LogicObject"]
    LogicArrayObject["LogicArrayObject"]
    IntegerObject["IntegerObject"]
    RealObject["RealObject"]
    StringObject["StringObject"]
    EnumObject["EnumObject"]
    PackedObject["PackedObject"]
    
    SimHandleBase --> HierarchyBase
    SimHandleBase --> ValueBase
    SimHandleBase --> RangeableMixin
    
    HierarchyBase --> HierarchyObject
    HierarchyBase --> HierarchyArrayObject
    
    ValueBase --> ArrayObject
    ValueBase --> LogicObject
    ValueBase --> LogicArrayObject
    ValueBase --> IntegerObject
    ValueBase --> RealObject
    ValueBase --> StringObject
    ValueBase --> EnumObject
    ValueBase --> PackedObject
    
    RangeableMixin -.-> HierarchyArrayObject
    RangeableMixin -.-> ArrayObject
    RangeableMixin -.-> LogicArrayObject
```
Sources: [src/cocotb/handle.py:64-1894]()

## Base Classes

### SimHandleBase

`SimHandleBase` is the abstract base class for all simulator objects. It provides core functionality that is common to all handles, including caching metadata and identity-based hashing [src/cocotb/handle.py:64-138]().

| Property | Type | Description |
|----------|------|-------------|
| `_handle` | `sim_obj` | Raw simulator handle from the GPI layer [src/cocotb/handle.py:81-81]() |
| `_path` | `str` | Full hierarchical path to this object [src/cocotb/handle.py:82-86]() |
| `_name` | `str` | Name of this object, cached from `get_name_string()` [src/cocotb/handle.py:89-94]() |
| `_type` | `str` | Type string from simulator via `get_type_string()` [src/cocotb/handle.py:97-102]() |
| `_def_name` | `str` | Definition name (e.g., entity/module name) [src/cocotb/handle.py:109-118]() |
| `_def_file` | `str` | Source file defining this object [src/cocotb/handle.py:121-130]() |
| `_log` | `Logger` | Logger for this handle, named `cocotb.<name>` [src/cocotb/handle.py:105-106]() |

**Identity and Equality**
Handles are hashable and comparable by identity. Two handle objects referring to the same simulator object are equal because they wrap the same underlying GPI `_handle` [src/cocotb/handle.py:132-138]().

Sources: [src/cocotb/handle.py:64-157](), [tests/test_cases/test_compare/test_compare.py:29-51]()

## Hierarchical Objects

Hierarchical objects represent containers in the design hierarchy. They do not have values themselves but contain child objects that can be accessed by name or index.

### _HierarchyObjectBase

The `_HierarchyObjectBase` class provides the common infrastructure for discovering and caching child objects [src/cocotb/handle.py:205-220]().

**Discovery and Caching**

```mermaid
graph LR
    Access["User accesses<br/>dut.child_name"]
    CheckCache["Check<br/>_sub_handles cache"]
    ReturnCached["Return cached<br/>handle"]
    QueryGPI["Query GPI with<br/>_get_handle_by_key()"]
    CreateHandle["Create handle with<br/>_make_sim_object()"]
    CacheHandle["Cache in<br/>_sub_handles"]
    ReturnNew["Return new<br/>handle"]
    
    Access --> CheckCache
    CheckCache -->|Found| ReturnCached
    CheckCache -->|Not found| QueryGPI
    QueryGPI -->|Found| CreateHandle
    CreateHandle --> CacheHandle
    CacheHandle --> ReturnNew
    QueryGPI -->|Not found| ReturnNone["Return None"]
```
Sources: [src/cocotb/handle.py:229-402](), [tests/test_cases/test_discovery/test_discovery.py:142-153]()

### HierarchyObject

`HierarchyObject` represents named hierarchical structures like modules, entities, and generate blocks [src/cocotb/handle.py:404-411](). Children are accessed by name using attribute or index syntax. If a name starts with an underscore, it must be accessed via index syntax to avoid collision with cocotb internal attributes [tests/test_cases/test_cocotb/test_handle.py:183-199]().

```python
# Attribute syntax (preferred for simple names)
signal = dut.count

# Index syntax (required for special characters or underscores)
signal = dut["count"]
signal = dut["_underscore_signal"]
```

Sources: [src/cocotb/handle.py:404-538](), [tests/test_cases/test_discovery/test_discovery.py:196-200]()

### HierarchyArrayObject

`HierarchyArrayObject` represents generate loops and other indexed hierarchical structures [src/cocotb/handle.py:540-547](). Children are accessed by integer index.

**Key Translation**
The `_sub_handle_key()` method extracts the index from simulator-generated names using regex patterns to handle different simulator conventions like `name[X]`, `name(X)`, or `name__X` [src/cocotb/handle.py:575-603]().

**Range Support**
`HierarchyArrayObject` inherits from `_RangeableObjectMixin` which provides access to HDL range metadata [src/cocotb/handle.py:159-190]().

| Property | Description |
|----------|-------------|
| `range` | `Range` object with left, right, and direction [src/cocotb/handle.py:163-170]() |
| `left` | Leftmost index in the range [src/cocotb/handle.py:172-175]() |
| `right` | Rightmost index in the range [src/cocotb/handle.py:183-186]() |
| `direction` | `"to"` or `"downto"` [src/cocotb/handle.py:177-181]() |

Sources: [src/cocotb/handle.py:540-630](), [tests/test_cases/test_array/test_array.py:159-186]()

## Value Objects

Value objects represent HDL entities that hold values (signals, variables, registers, etc.). All value objects inherit from `ValueObjectBase` [src/cocotb/handle.py:844-845]().

### ValueObjectBase

Provides the `value` property for reading and writing [src/cocotb/handle.py:857-938](). Writes are scheduled through `_schedule_write()` [src/cocotb/handle.py:943-980]().

| Action | Behavior |
|--------|----------|
| `DEPOSIT` | Inertial write, scheduled for the ReadWrite phase [src/cocotb/handle.py:45-45]() |
| `FORCE` | Immediate force, overrides HDL drivers [src/cocotb/handle.py:47-47]() |
| `RELEASE` | Release previously forced value [src/cocotb/handle.py:57-57]() |
| `IMMEDIATE` | Immediate write without delay [src/cocotb/handle.py:52-52]() |

Sources: [src/cocotb/handle.py:844-980]()

### Type-Specific Value Objects

**Handle Class Mapping**

| HDL Type | Handle Class | Python Type |
|----------|--------------|-------------|
| `std_logic`, `bit` | `LogicObject` | `Logic` [src/cocotb/handle.py:1197]() |
| `std_logic_vector`, `bit vector` | `LogicArrayObject` | `LogicArray` [src/cocotb/handle.py:1300]() |
| `integer` | `IntegerObject` | `int` [src/cocotb/handle.py:1484]() |
| `real` | `RealObject` | `float` [src/cocotb/handle.py:1554]() |
| `string` | `StringObject` | `bytes` [src/cocotb/handle.py:1633]() |
| `enumeration` | `EnumObject` | `int` [src/cocotb/handle.py:1722]() |
| `packed struct` | `PackedObject` | `LogicArray` [src/cocotb/handle.py:1865]() |
| `unpacked array` | `ArrayObject` | `Array` [src/cocotb/handle.py:989]() |

**LogicArrayObject**
Represents multi-bit vectors. Supports slicing and indexing to return sub-handles [src/cocotb/handle.py:1300-1479]().

**ArrayObject**
Represents arrays of value objects. It can be iterated to access individual elements as handles or read/written as a whole `Array` object [src/cocotb/handle.py:989-1192]().

Sources: [src/cocotb/handle.py:989-1894](), [tests/test_cases/test_discovery/test_discovery.py:210-228]()

## Discovery Mechanisms

### GPIDiscovery Modes

The `GPIDiscovery` enum controls how child objects are discovered [src/cocotb/handle.py:198-202]():

- `AUTO`: Try all registered GPI interfaces (VPI, VHPI, FLI) to find objects across language boundaries [src/cocotb/handle.py:201-201]().
- `NATIVE`: Use only the parent's native interface [src/cocotb/handle.py:202-202]().

**Discovery Flow**

```mermaid
sequenceDiagram
    participant User
    participant HierarchyObj as "HierarchyObject"
    participant Cache as "_sub_handles"
    participant GPI as "GPI Layer"
    participant Sim as "Simulator"
    
    User->>HierarchyObj: dut.signal
    HierarchyObj->>Cache: Check cache
    
    alt Signal cached
        Cache-->>HierarchyObj: Return cached handle
        HierarchyObj-->>User: Return handle
    else Signal not cached
        HierarchyObj->>GPI: get_handle_by_name("signal", discovery_mode)
        
        alt AUTO mode
            GPI->>Sim: Try VPI, then VHPI, then FLI
        else NATIVE mode
            GPI->>Sim: Try parent's native interface only
        end
        
        Sim-->>GPI: Raw handle or None
        GPI-->>HierarchyObj: Raw handle or None
        
        alt Handle found
            HierarchyObj->>HierarchyObj: _make_sim_object(raw_handle)
            HierarchyObj->>Cache: Cache handle
            HierarchyObj-->>User: Return handle
        else Handle not found
            HierarchyObj-->>User: Raise AttributeError
        end
    end
```
Sources: [src/cocotb/handle.py:222-227](), [src/cocotb/handle.py:315-350](), [tests/test_cases/test_iteration_mixedlang/test_iteration.py:22-32]()

### Iteration and Discovery

The `_discover_all()` method populates the handle cache by iterating through all children via `_handle.iterate(simulator.OBJECTS)` [src/cocotb/handle.py:276-313](). This is triggered by methods like `__iter__()`, `__len__()`, or `_keys()` [src/cocotb/handle.py:246-274]().

Sources: [src/cocotb/handle.py:229-313](), [tests/test_cases/test_discovery/test_discovery.py:186-193]()

---

# Page: Discovery and Access

# Discovery and Access

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/newsfragments/5483.feature.rst](docs/source/newsfragments/5483.feature.rst)
- [src/cocotb/handle.py](src/cocotb/handle.py)
- [tests/designs/multi_dimension_array/cocotb_array.sv](tests/designs/multi_dimension_array/cocotb_array.sv)
- [tests/designs/multi_dimension_array/cocotb_array_pkg.sv](tests/designs/multi_dimension_array/cocotb_array_pkg.sv)
- [tests/designs/sample_module/sample_module.sv](tests/designs/sample_module/sample_module.sv)
- [tests/designs/sample_module/sample_module.vhdl](tests/designs/sample_module/sample_module.vhdl)
- [tests/designs/sample_module/sample_module_1.vhdl](tests/designs/sample_module/sample_module_1.vhdl)
- [tests/test_cases/test_array/Makefile](tests/test_cases/test_array/Makefile)
- [tests/test_cases/test_array/test_array.py](tests/test_cases/test_array/test_array.py)
- [tests/test_cases/test_cocotb/test_handle.py](tests/test_cases/test_cocotb/test_handle.py)
- [tests/test_cases/test_compare/test_compare.py](tests/test_cases/test_compare/test_compare.py)
- [tests/test_cases/test_discovery/test_discovery.py](tests/test_cases/test_discovery/test_discovery.py)
- [tests/test_cases/test_iteration_mixedlang/test_iteration.py](tests/test_cases/test_iteration_mixedlang/test_iteration.py)
- [tests/test_cases/test_iteration_verilog/test_iteration_es.py](tests/test_cases/test_iteration_verilog/test_iteration_es.py)
- [tests/test_cases/test_iteration_vhdl/test_iteration.py](tests/test_cases/test_iteration_vhdl/test_iteration.py)
- [tests/test_cases/test_multi_dimension_array/Makefile](tests/test_cases/test_multi_dimension_array/Makefile)
- [tests/test_cases/test_multi_dimension_array/test_cocotb_array.py](tests/test_cases/test_multi_dimension_array/test_cocotb_array.py)
- [tests/test_cases/test_verilog_access/test_verilog_access.py](tests/test_cases/test_verilog_access/test_verilog_access.py)
- [tests/test_cases/test_vhdl_access/test_vhdl_access.py](tests/test_cases/test_vhdl_access/test_vhdl_access.py)

</details>



This page describes the mechanisms for discovering and accessing simulator objects through cocotb's handle system. It covers discovery modes, iteration patterns, hierarchical traversal, handle caching, and language boundary handling.

## Purpose and Scope

The discovery and access system enables Python testbench code to find and retrieve handles to simulator objects (signals, modules, arrays, parameters, etc.). This page explains:

- **Discovery modes** (`GPIDiscovery.AUTO` vs `GPIDiscovery.NATIVE`)
- **Access methods** (attribute access, dictionary access, and internal `_get` methods)
- **Iteration** over hierarchical objects to discover children
- **Handle caching** to improve performance
- **Special cases** like extended identifiers and generate loops

## Discovery Modes

cocotb provides two discovery strategies through the `GPIDiscovery` enum, controlling how the GPI layer searches for objects, particularly in mixed-language designs.

### GPIDiscovery Enum

The `GPIDiscovery` class [src/cocotb/handle.py:198-203]() defines the strategy:

| Mode | Description | Use Case |
|------|-------------|----------|
| `GPIDiscovery.AUTO` | Automatic discovery using all registered interfaces (VPI, VHPI, FLI). | Standard mixed-language designs. |
| `GPIDiscovery.NATIVE` | Native discovery using only the parent's native interface. | Language-strict lookups or optimizing cached hits. |

**Discovery Mode Logic Flow**

```mermaid
graph TB
    Start["Access handle<br/>(e.g., dut.signal)"]
    CheckCache["Check handle cache<br/>(dut._sub_handles)"]
    CacheHit["Return cached handle"]
    Discovery["Call get_handle_by_name()"]
    DiscMode["Discovery mode"]
    Native["Try NATIVE interface<br/>(VPI/VHPI/FLI)"]
    Found1["Handle found"]
    NotFound1["Handle not found"]
    Auto["Mode is AUTO?"]
    OtherIntf["Try other interfaces"]
    Found2["Handle found"]
    NotFound2["Handle not found"]
    Cache["Cache handle in<br/>_sub_handles"]
    Return["Return handle"]
    ReturnNone["Return None/AttributeError"]
    
    Start --> CheckCache
    CheckCache -->|"Hit"| CacheHit
    CheckCache -->|"Miss"| Discovery
    Discovery --> DiscMode
    DiscMode --> Native
    Native --> Found1
    Native --> NotFound1
    Found1 --> Cache
    NotFound1 --> Auto
    Auto -->|"Yes"| OtherIntf
    Auto -->|"No"| ReturnNone
    OtherIntf --> Found2
    OtherIntf --> NotFound2
    Found2 --> Cache
    NotFound2 --> ReturnNone
    Cache --> Return
```

Sources: [src/cocotb/handle.py:198-203](), [tests/test_cases/test_iteration_mixedlang/test_iteration.py:24-33]()

### Example: Mixed-Language Discovery

In a Verilog toplevel with a VHDL submodule, `GPIDiscovery.AUTO` enables cross-language access by falling back to other registered GPI implementations if the native one fails [tests/test_cases/test_iteration_mixedlang/test_iteration.py:24-33]().

```python
# Verilog toplevel accessing VHDL submodule
assert dut._get("i_vhdl", GPIDiscovery.NATIVE) is None      # NATIVE fails (VPI can't find VHDL)
assert dut._get("i_vhdl", GPIDiscovery.AUTO) is not None    # AUTO succeeds (falls back to VHPI)
# After first AUTO access, handle is cached
assert dut._get("i_vhdl", GPIDiscovery.NATIVE) is not None  # Now NATIVE works (cached)
```

Sources: [tests/test_cases/test_iteration_mixedlang/test_iteration.py:29-33]()

## Accessing Handles

cocotb provides multiple ways to access simulator objects, primarily through `_HierarchyObjectBase` [src/cocotb/handle.py:205-220]().

### Direct Attribute Access

The most common access pattern uses Python's attribute syntax. This is implemented via `__getattr__` in the handle classes.

```python
signal = dut.stream_in_data              # Access signal
module = dut.isample_module1             # Access submodule
array_elem = dut.register_array[1]       # Access array element
nested = dut.cond_scope.scoped_sub       # Access nested hierarchy
```

This method:
- Uses `GPIDiscovery.AUTO` by default.
- Caches discovered handles in `_sub_handles`.
- Raises `AttributeError` if the object doesn't exist [tests/test_cases/test_cocotb/test_handle.py:36-38]().
- Does **not** work for names starting with `_` as they are reserved for cocotb internals [tests/test_cases/test_cocotb/test_handle.py:186-187]().

Sources: [src/cocotb/handle.py:205-220](), [tests/test_cases/test_cocotb/test_handle.py:36-46](), [tests/test_cases/test_cocotb/test_handle.py:183-199]()

### Dictionary-Style Access

For signals with special characters, reserved names, or identifiers starting with underscores, use dictionary indexing:

```python
# Access signals with names starting with underscore
dut["_underscore_name"].value = 1

# Access extended identifiers with special characters
signal = dut["\\weird.signal(1)\\"] 
```

This method bypasses attribute restrictions and is essential for names that are not valid Python identifiers [tests/test_cases/test_cocotb/test_handle.py:183-199]().

Sources: [tests/test_cases/test_cocotb/test_handle.py:190-198](), [tests/designs/sample_module/sample_module.vhdl:88-90]()

## Iteration and Traversal

Handles representing hierarchical objects (`HierarchyObject`, `HierarchyArrayObject`, `ArrayObject`) implement Python's iterator protocol [src/cocotb/handle.py:205-220]().

### Basic Iteration

Iterating over a handle returns its immediate children:

```python
@cocotb.test()
async def discover_module_values(dut):
    count = 0
    for child in dut:
        count += 1
        cocotb.log.info("Found %s", child._path)
    assert count >= 2
```

Sources: [tests/test_cases/test_discovery/test_discovery.py:188-193](), [tests/test_cases/test_iteration_vhdl/test_iteration.py:76-83]()

### Recursive Discovery

To discover the entire hierarchy, recursive traversal is used:

```python
def _discover(obj):
    if not isinstance(obj, (HierarchyObject, HierarchyArrayObject, ArrayObject)):
        return
    for thing in obj:
        cocotb.log.debug("Found %s", thing._name)
        _discover(thing)
```

Sources: [tests/test_cases/test_discovery/test_discovery.py:146-153](), [tests/test_cases/test_iteration_mixedlang/test_iteration.py:38-58]()

**Recursive Discovery Pattern**

```mermaid
graph TB
    Start["Start at parent handle"]
    IsIteratable{"Is handle<br/>HierarchyObject,<br/>HierarchyArrayObject,<br/>or ArrayObject?"}
    Iterate["for child in handle:"]
    ProcessChild["Process child<br/>(e.g., _path, _name)"]
    Recurse["Recurse into child"]
    Return["Finish current level"]
    Skip["Skip<br/>(leaf object)"]
    
    Start --> IsIteratable
    IsIteratable -->|"Yes"| Iterate
    IsIteratable -->|"No"| Skip
    Iterate --> ProcessChild
    ProcessChild --> Recurse
    Recurse --> IsIteratable
    Skip --> Return
```

Sources: [tests/test_cases/test_iteration_vhdl/test_iteration.py:53-68](), [tests/test_cases/test_iteration_mixedlang/test_iteration.py:38-58]()

## Handle Caching

To optimize performance, cocotb caches handles in the `_sub_handles` dictionary of the parent hierarchical object.

### Cache Behavior

1. **Lookup**: When an attribute is accessed, cocotb first checks `_sub_handles`.
2. **GPI Query**: If not found, it queries the simulator via the GPI layer.
3. **Storage**: Successfully found handles are stored in `_sub_handles` [tests/test_cases/test_discovery/test_discovery.py:52-53]().

**Handle Caching Mechanism**

```mermaid
sequenceDiagram
    participant Test as "Test Code"
    participant PyObj as "HierarchyObject (Python)"
    participant Cache as "_sub_handles (dict)"
    participant GPI as "GPI / Simulator"
    
    Test->>PyObj: dut.clk
    PyObj->>Cache: Check "clk"
    alt Not in Cache
        PyObj->>GPI: get_handle_by_name("clk")
        GPI-->>PyObj: Handle Object
        PyObj->>Cache: Store "clk": Handle
    else In Cache
        Cache-->>PyObj: Cached Handle
    end
    PyObj-->>Test: Return Handle
```

Sources: [tests/test_cases/test_discovery/test_discovery.py:52-53](), [tests/test_cases/test_iteration_mixedlang/test_iteration.py:24-33]()

## Special Cases and Limitations

### Generate Loops and Scopes

Generate loops create hierarchical arrays. Accessing signals inside them can be simulator-dependent:

- **GHDL**: Often unable to access signals in generate loops [tests/test_cases/test_discovery/test_discovery.py:36]().
- **Verilator**: Does not support `vpiGenScope` or `vpiGenScopeArray` [tests/test_cases/test_discovery/test_discovery.py:37]().
- **VCS**: Unable to access signals in generate loops through VPI [tests/test_cases/test_array/test_array.py:154-155]().

```python
# Accessing a specific instance in a generate loop
gen_inst = dut.arr[1].arr_sub
```

Sources: [tests/test_cases/test_discovery/test_discovery.py:36-38](), [tests/test_cases/test_discovery/test_discovery.py:86-88]()

### Extended Identifiers

HDL identifiers with special characters (like dots or parentheses) are supported using escaped strings in dictionary access [tests/designs/sample_module/sample_module.sv:220-222]().

```python
# Accessing weird names in SystemVerilog
val = dut["\\weird.signal[1] "]
# Accessing weird names in VHDL
val = dut["\\weird.signal(1)\\"]
```

Sources: [tests/designs/sample_module/sample_module.sv:220-222](), [tests/designs/sample_module/sample_module.vhdl:88-90]()

### Multi-Dimensional Arrays

Cocotb supports multi-dimensional arrays, which are returned as `ArrayObject` containing other `ArrayObject`s or `LogicArrayObject`s [tests/test_cases/test_multi_dimension_array/test_cocotb_array.py:87-96]().

```python
# Multi-dimensional access
element = dut.in_2d_vect_unpacked_unpacked[0][0]
assert isinstance(element, LogicObject)
```

Sources: [tests/test_cases/test_multi_dimension_array/test_cocotb_array.py:87-96](), [tests/test_cases/test_array/test_array.py:89-95]()

## Summary of Access Methods

| Method | Syntax | Use Case |
|--------|--------|----------|
| **Attribute** | `dut.name` | Standard HDL identifiers. |
| **Dictionary** | `dut["name"]` | Escaped identifiers, reserved names, `_` prefix. |
| **Integer Index** | `dut.arr[i]` | Arrays, generate loops. |
| **Iteration** | `for x in dut:` | Discovering all children at a level. |

Sources: [src/cocotb/handle.py:205-220](), [tests/test_cases/test_cocotb/test_handle.py:183-199](), [tests/test_cases/test_discovery/test_discovery.py:188-193]()

---

# Page: Value Manipulation

# Value Manipulation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/newsfragments/5483.feature.rst](docs/source/newsfragments/5483.feature.rst)
- [src/cocotb/handle.py](src/cocotb/handle.py)
- [src/cocotb/task.py](src/cocotb/task.py)
- [src/cocotb/triggers.py](src/cocotb/triggers.py)
- [tests/designs/sample_module/sample_module.sv](tests/designs/sample_module/sample_module.sv)
- [tests/designs/sample_module/sample_module.vhdl](tests/designs/sample_module/sample_module.vhdl)
- [tests/designs/sample_module/sample_module_1.vhdl](tests/designs/sample_module/sample_module_1.vhdl)
- [tests/test_cases/test_cocotb/Makefile](tests/test_cases/test_cocotb/Makefile)
- [tests/test_cases/test_cocotb/test_deprecated.py](tests/test_cases/test_cocotb/test_deprecated.py)
- [tests/test_cases/test_cocotb/test_edge_triggers.py](tests/test_cases/test_cocotb/test_edge_triggers.py)
- [tests/test_cases/test_cocotb/test_handle.py](tests/test_cases/test_cocotb/test_handle.py)
- [tests/test_cases/test_cocotb/test_scheduler.py](tests/test_cases/test_cocotb/test_scheduler.py)
- [tests/test_cases/test_cocotb/test_timing_triggers.py](tests/test_cases/test_cocotb/test_timing_triggers.py)
- [tests/test_cases/test_discovery/test_discovery.py](tests/test_cases/test_discovery/test_discovery.py)
- [tests/test_cases/test_force_release/test_force_release.py](tests/test_cases/test_force_release/test_force_release.py)
- [tests/test_cases/test_inertial_writes/inertial_writes_tests.py](tests/test_cases/test_inertial_writes/inertial_writes_tests.py)
- [tests/test_cases/test_sv_interface/Makefile](tests/test_cases/test_sv_interface/Makefile)
- [tests/test_cases/test_sv_interface/test_sv_if.py](tests/test_cases/test_sv_interface/test_sv_if.py)
- [tests/test_cases/test_sv_interface/top.sv](tests/test_cases/test_sv_interface/top.sv)

</details>



Value manipulation in cocotb is the process of reading and writing values from/to signals and other value-containing objects in your hardware design under test (DUT). This is one of the core capabilities that allows Python testbenches to interact with HDL simulators, enabling verification of hardware designs.

This page explains how to access and modify the values of signals, registers, and other objects in the simulator from your Python testbench code.

Sources: [src/cocotb/handle.py:64-620](), [tests/test_cases/test_discovery/test_discovery.py:203-208]()

## Handle Types for Value Objects

In cocotb, all objects in the simulation that can have a value inherit from the `ValueObjectBase` abstract class. This provides a common interface for reading and writing values.

### Value Object Hierarchy
The following diagram maps the Python handle classes to their respective roles in the value manipulation system.

```mermaid
classDiagram
    class SimHandleBase {
        <<abstract>>
        _handle: sim_obj
        _path: str
        _name() str
        _type() str
    }
    
    class ValueObjectBase {
        <<abstract>>
        value: Any
        get() Any
        set(value)
        _set_value(value)
    }
    
    class LogicObject {
        value: Logic
    }
    
    class LogicArrayObject {
        value: LogicArray
    }
    
    class IntegerObject {
        value: int
    }
    
    class RealObject {
        value: float
    }
    
    class StringObject {
        value: bytes
    }
    
    class ArrayObject {
        value: Array
        range: Range
        __getitem__(index)
        __setitem__(index, value)
    }
    
    SimHandleBase <|-- ValueObjectBase
    ValueObjectBase <|-- LogicObject
    ValueObjectBase <|-- LogicArrayObject
    ValueObjectBase <|-- IntegerObject
    ValueObjectBase <|-- RealObject
    ValueObjectBase <|-- StringObject
    ValueObjectBase <|-- ArrayObject
```

Sources: [src/cocotb/handle.py:64-158](), [src/cocotb/handle.py:804-998]()

### Handle Type Mapping

| Handle Type | Description | HDL Equivalents | Python Value Type |
|-------------|-------------|-----------------|-------------------|
| `LogicObject` | Single bit signal/net | VHDL: `std_logic`, `bit`<br>Verilog: `wire`, `reg`, `logic` | `Logic` |
| `LogicArrayObject` | Vector of bits | VHDL: `std_logic_vector`<br>Verilog: `wire [n:0]`, `reg [n:0]` | `LogicArray` |
| `IntegerObject` | Integer value | VHDL: `integer`<br>Verilog: `integer` | `int` |
| `RealObject` | Floating-point value | VHDL: `real`<br>Verilog: `real` | `float` |
| `StringObject` | String value | VHDL: `string`<br>Verilog: `string` | `bytes` |
| `ArrayObject` | Array of values | VHDL: `array`<br>Verilog: `array` | `Array[T]` |

Sources: [src/cocotb/handle.py:804-998](), [tests/test_cases/test_discovery/test_discovery.py:13-22]()

## Reading Values

The primary way to read a value from a handle is through the `.value` property or the `.get()` method.

```python
# Read a value using .value property
current_value = dut.my_signal.value

# Equivalent using .get() method
current_value = dut.my_signal.get()
```

The type of value returned depends on the handle type. For example, a `LogicObject` returns a `Logic` instance, while a `StringObject` returns `bytes`. In cocotb 2.0, legacy casting (e.g., `int(handle)`) is deprecated in favor of accessing `.value` and then performing the cast.

Sources: [src/cocotb/handle.py:811-832](), [tests/test_cases/test_cocotb/test_deprecated.py:72-81]()

## Writing Values

Values can be written to handle objects using either the `.value` property setter or the `.set()` method.

```python
# Write a value using .value property
dut.my_signal.value = 0x5

# Equivalent using .set() method
dut.my_signal.set(0x5)
```

Cocotb automatically converts Python values to appropriate HDL types. Writing to a `LogicArrayObject` accepts integers, strings (e.g., `"1010"`), or `LogicArray` objects.

Sources: [src/cocotb/handle.py:834-886](), [tests/test_cases/test_cocotb/test_handle.py:202-209]()

### Write Actions

Cocotb supports several write actions that control how the simulator applies the new value. These are implemented as wrapper classes in `cocotb.handle`.

| Action | Class | Behavior |
|--------|-------|----------|
| **Deposit** | `Deposit` | The default behavior. Sets the value; can be overwritten by HDL drivers. |
| **Force** | `Force` | Forces the value, overriding all HDL drivers until released. |
| **Freeze** | `Freeze` | Forces the current value of the signal, preventing further changes. |
| **Release** | `Release` | Stops forcing/freezing a signal, returning control to HDL drivers. |
| **Immediate** | `Immediate` | Bypasses the scheduler to apply the write immediately in the current phase. |

Sources: [src/cocotb/handle.py:608-720](), [tests/test_cases/test_cocotb/test_handle.py:108-120]()

### Write Scheduling and Inertial Behavior

By default, cocotb uses **Inertial Write** behavior. When a value is assigned, it is not applied immediately. Instead, it is queued and applied during the next `ReadWrite` phase of the simulator. This prevents race conditions between the testbench and the HDL logic.

### Data Flow: Python to Simulator

```mermaid
sequenceDiagram
    participant Test as Python Test (Coroutine)
    participant Handle as ValueObjectBase
    participant Scheduler as cocotb.scheduler
    participant GPI as PyGPI / GPI Layer
    participant Sim as HDL Simulator
    
    Test->>Handle: dut.sig.value = 1
    Handle->>Handle: _set_value(1)
    Handle->>Scheduler: _schedule_write(handle, 1)
    Note over Scheduler: Queue write for next ReadWrite phase
    
    Sim->>GPI: Trigger ReadWrite Phase
    GPI->>Scheduler: Callback
    Scheduler->>GPI: gpi_set_signal_value(handle, 1)
    GPI->>Sim: Update Net/Signal
```

Sources: [src/cocotb/handle.py:726-793](), [src/cocotb/_gpi_triggers.py:120-150]()

## Immediate Write Actions

If a write must happen without waiting for the next scheduler cycle, use the `Immediate` wrapper. This is useful for initialization or when the testbench needs to read back a value in the same delta cycle.

```python
from cocotb.handle import Immediate
dut.my_signal.value = Immediate(1)
# Value is readable immediately
assert dut.my_signal.value == 1
```

Sources: [src/cocotb/handle.py:710-720](), [tests/test_cases/test_cocotb/test_handle.py:21-23]()

## Force, Freeze, and Release

These actions allow the testbench to take absolute control over a signal, regardless of what the HDL code is driving.

```python
from cocotb.handle import Force, Release, Freeze

# Override the hardware driver
dut.control_logic.value = Force(1)

# Later, return control to the simulator
dut.control_logic.value = Release()

# Stop a signal from changing at its current value
dut.data_bus.value = Freeze()
```

Sources: [src/cocotb/handle.py:608-708](), [tests/test_cases/test_force_release/test_force_release.py:10-40]()

## Implementation Details

### The `_set_value` Method
The `ValueObjectBase._set_value` method is the internal entry point for all writes. It determines if the write is a simple value or a specialized action (like `Force`). If the simulator is currently in a `ReadOnly` phase, attempting a write will raise a `RuntimeError`.

Sources: [src/cocotb/handle.py:834-886](), [tests/test_cases/test_cocotb/test_timing_triggers.py:113-118]()

### Indexing and Slicing
For `ArrayObject` and `LogicArrayObject`, cocotb supports HDL-style indexing and slicing. The `Range` object associated with the handle defines whether the indexing is `to` or `downto`.

```python
# Slicing a LogicArrayObject
dut.bus.value[7:4] = 0xA
```

Sources: [src/cocotb/handle.py:162-190](), [src/cocotb/types/range.py:10-50]()

---

# Page: Data Types

# Data Types

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/cocotb/queue.py](src/cocotb/queue.py)
- [src/cocotb/types/__init__.py](src/cocotb/types/__init__.py)
- [src/cocotb/types/_abstract_array.py](src/cocotb/types/_abstract_array.py)
- [src/cocotb/types/_array.py](src/cocotb/types/_array.py)
- [src/cocotb/types/_logic.py](src/cocotb/types/_logic.py)
- [src/cocotb/types/_logic_array.py](src/cocotb/types/_logic_array.py)
- [tests/pytest/test_array.py](tests/pytest/test_array.py)
- [tests/pytest/test_logic.py](tests/pytest/test_logic.py)
- [tests/pytest/test_logic_array.py](tests/pytest/test_logic_array.py)

</details>



This document describes cocotb's type system for representing hardware description language (HDL) signal values in Python. These types provide HDL-accurate representation of digital signal values with proper semantics for multi-state logic, arbitrary indexing schemes, and bit-vector operations.

For information about accessing HDL signals through handles, see [Handle System](#5). For information about triggers and simulation timing, see [Triggers](#4).

## Purpose and Scope

The cocotb type system bridges Python and HDL simulators by providing types that accurately represent hardware signal values while offering Pythonic APIs. This includes:

- Multi-state logic values (`Logic`, `Bit`) supporting HDL's 9-state and 2-state logic systems.
- Fixed-size bit vectors (`LogicArray`) with bitwise operations and numeric conversions.
- Generic arrays (`Array`) with HDL-style indexing via `Range` objects.
- Asynchronous queue types (`Queue`, `LifoQueue`, `PriorityQueue`) for coordinating producer-consumer patterns in testbenches.

These types are primarily used when reading from or writing to DUT signals via the handle system, and when manipulating signal values in testbench code.

## Type System Overview

```mermaid
graph TB
    subgraph "Core Logic Types"
        Logic["Logic<br/>(9-state single bit)"]
        Bit["Bit<br/>(2-state, subclass of Logic)"]
    end
    
    subgraph "Array Types"
        LogicArray["LogicArray<br/>(fixed-size Logic vector)"]
        Array["Array[T]<br/>(generic fixed-size array)"]
        AbstractArray["AbstractArray[T]<br/>(base class)"]
        AbstractMutableArray["AbstractMutableArray[T]<br/>(mutable base)"]
    end
    
    subgraph "Indexing"
        Range["Range<br/>(HDL-style indexing scheme)"]
    end
    
    subgraph "Async Coordination"
        AbstractQueue["AbstractQueue[T]<br/>(base queue)"]
        Queue["Queue[T]<br/>(FIFO)"]
        LifoQueue["LifoQueue[T]<br/>(LIFO)"]
        PriorityQueue["PriorityQueue[T]<br/>(priority-ordered)"]
    end
    
    Bit --> Logic
    LogicArray --> AbstractMutableArray
    Array --> AbstractMutableArray
    AbstractMutableArray --> AbstractArray
    
    LogicArray -.uses.-> Logic
    LogicArray -.uses.-> Range
    Array -.uses.-> Range
    
    Queue --> AbstractQueue
    LifoQueue --> AbstractQueue
    PriorityQueue --> AbstractQueue
```

**Type Hierarchy Overview**

Sources: [src/cocotb/types/__init__.py:1-22](), [src/cocotb/types/_logic.py:62-110](), [src/cocotb/types/_logic_array.py:35-48](), [src/cocotb/types/_array.py:18-138](), [src/cocotb/queue.py:43-236]()

## Logic and LogicArray

For details, see [Logic and LogicArray](#6.1).

### Logic - 9-State Digital Signal Values

The `Logic` type represents single-bit HDL signal values using VHDL's 9-state `std_ulogic` model [src/cocotb/types/_logic.py:63-68](). It supports the values `U`, `X`, `0`, `1`, `Z`, `W`, `L`, `H`, and `-` [src/cocotb/types/_logic.py:66-66]().

- **Construction**: `Logic` objects are constructed from strings, integers, booleans, or other `Logic` instances [src/cocotb/types/_logic.py:126-147]().
- **Bitwise Operations**: Supports `&`, `|`, `^`, and `~` with HDL semantics [src/cocotb/types/_logic.py:149-214]().
- **Bit**: A subclass of `Logic` that only accepts `0` and `1` values, modeling 2-state logic [src/cocotb/types/_logic.py:307-310]().

### LogicArray - Fixed-Size Logic Vectors

`LogicArray` represents fixed-size bit vectors where each element is a `Logic` value [src/cocotb/types/_logic_array.py:36-38](). It provides HDL-accurate representation with bitwise operations and numeric conversions.

- **Internal Representation**: Uses a "triple representation" (string, integer, and array of `Logic`) for performance optimization [src/cocotb/types/_logic_array.py:194-204]().
- **Numeric Conversions**: Supports `to_unsigned()`, `to_signed()`, and `to_bytes()` [src/cocotb/types/_logic_array.py:444-486]().
- **Indexing**: Uses inclusive right bounds, common in HDLs [src/cocotb/types/_logic_array.py:684-722]().

Sources: [src/cocotb/types/_logic.py:62-334](), [src/cocotb/types/_logic_array.py:35-869](), [tests/pytest/test_logic.py:13-51](), [tests/pytest/test_logic_array.py:13-30]()

## Array and Range

For details, see [Array and Range](#6.2).

### Array - Generic Fixed-Size Arrays

`Array[T]` is a generic fixed-size, arbitrarily-indexed container [src/cocotb/types/_array.py:19-21](). Unlike Python lists, its size cannot change, and it supports non-zero-based indexing via `Range` [src/cocotb/types/_array.py:33-40]().

### Range - HDL-Style Indexing Schemes

`Range` defines the indexing scheme (left bound, direction, right bound) for `Array` and `LogicArray` [src/cocotb/types/_range.py:11-15]().

```mermaid
graph LR
    subgraph "HDL Range"
        HDLLeft["left"]
        HDLRight["right (inclusive)"]
        HDLDir["direction: 'to' or 'downto'"]
    end
    
    subgraph "Construction Forms"
        TwoArg["Range(left, right)<br/>direction inferred"]
        ThreeArg["Range(left, 'to'/'downto', right)<br/>explicit direction"]
    end
    
    TwoArg --> HDLLeft
    TwoArg --> HDLRight
    ThreeArg --> HDLDir
```

**Range Construction Mapping**

Sources: [src/cocotb/types/_array.py:18-138](), [src/cocotb/types/_range.py:11-198](), [src/cocotb/types/_abstract_array.py:16-132]()

## Queue Types

For details, see [Queue Types](#6.3).

cocotb provides async-aware queue types for coordinating producer and consumer coroutines in testbenches [src/cocotb/queue.py:44-49]().

- **Types**: Includes `Queue` (FIFO), `LifoQueue` (Stack), and `PriorityQueue` [src/cocotb/queue.py:172-236]().
- **Blocking**: `await put()` blocks if the queue is full, and `await get()` blocks if the queue is empty [src/cocotb/queue.py:126-157]().
- **Implementation**: Uses `cocotb.triggers.Event` and `cocotb.task.Task` to manage waiting coroutines [src/cocotb/queue.py:51-58]().

```mermaid
graph TB
    subgraph "Async Coordination"
        AwaitPut["await queue.put(item)<br/>blocks if full"]
        AwaitGet["await queue.get()<br/>blocks if empty"]
    end
    
    subgraph "Internal State"
        Getters["_getters: deque[tuple[Event, Task]]"]
        Putters["_putters: deque[tuple[Event, Task]]"]
    end
    
    AwaitPut --> Putters
    AwaitGet --> Getters
```

**Queue Async Coordination**

Sources: [src/cocotb/queue.py:1-236](), [src/cocotb/task.py:1-16]()

---

# Page: Logic and LogicArray

# Logic and LogicArray

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/newsfragments/5306.bugfix.rst](docs/source/newsfragments/5306.bugfix.rst)
- [docs/source/newsfragments/5306.change.rst](docs/source/newsfragments/5306.change.rst)
- [src/cocotb/_profiling.py](src/cocotb/_profiling.py)
- [src/cocotb/_py_compat.py](src/cocotb/_py_compat.py)
- [src/cocotb/queue.py](src/cocotb/queue.py)
- [src/cocotb/types/__init__.py](src/cocotb/types/__init__.py)
- [src/cocotb/types/_abstract_array.py](src/cocotb/types/_abstract_array.py)
- [src/cocotb/types/_array.py](src/cocotb/types/_array.py)
- [src/cocotb/types/_logic.py](src/cocotb/types/_logic.py)
- [src/cocotb/types/_logic_array.py](src/cocotb/types/_logic_array.py)
- [src/cocotb/types/_resolve.py](src/cocotb/types/_resolve.py)
- [tests/pytest/test_array.py](tests/pytest/test_array.py)
- [tests/pytest/test_logic.py](tests/pytest/test_logic.py)
- [tests/pytest/test_logic_array.py](tests/pytest/test_logic_array.py)

</details>



## Purpose and Scope

This page documents cocotb's type system for representing HDL signal values in Python. The `Logic` type represents 9-state single-bit values (modeled after VHDL's `std_ulogic`), while `LogicArray` represents fixed-size multi-bit vectors with arbitrary indexing. These types are the primary data representation used when reading from and writing to simulator signals through the Handle system.

For information about the generic `Array` type (which can hold arbitrary Python objects), see [Array and Range](#6.2). For information about how these types are used in the Handle system to access DUT signals, see [Value Manipulation](#5.3).

---

## Logic Type

### Overview

The `Logic` class represents a 9-state digital signal value, supporting the values: `U` (unassigned), `X` (unknown), `0`, `1`, `Z` (high impedance), `W` (weak unknown), `L` (weak 0), `H` (weak 1), and `-` (don't care). This is modeled after VHDL's `std_ulogic` type, while (System)Verilog's 4-state `logic` type is a subset using only `X`, `0`, `1`, and `Z`.

**Sources:** [src/cocotb/types/_logic.py:62-110]()

### Logic Value Representation

```mermaid
graph TB
    subgraph "Logic Class Structure"
        Logic["Logic<br/>Singleton Pattern"]
        Repr["_repr: int<br/>Internal State"]
        Singleton["_singleton(repr)<br/>@cache"]
    end
    
    subgraph "9-State Values"
        U["U (Unassigned)<br/>_repr=0"]
        X["X (Unknown)<br/>_repr=1"]
        Zero["0 (Logic Low)<br/>_repr=2"]
        One["1 (Logic High)<br/>_repr=3"]
        Z["Z (High Impedance)<br/>_repr=4"]
        W["W (Weak Unknown)<br/>_repr=5"]
        L["L (Weak 0)<br/>_repr=6"]
        H["H (Weak 1)<br/>_repr=7"]
        D["- (Don't Care)<br/>_repr=8"]
    end
    
    subgraph "Construction Methods"
        FromStr["Logic('X')"]
        FromInt["Logic(1)"]
        FromBool["Logic(True)"]
        FromLogic["Logic(Logic('0'))"]
    end
    
    Logic --> Repr
    Logic --> Singleton
    Singleton --> U
    Singleton --> X
    Singleton --> Zero
    Singleton --> One
    Singleton --> Z
    Singleton --> W
    Singleton --> L
    Singleton --> H
    Singleton --> D
    
    FromStr --> Singleton
    FromInt --> Singleton
    FromBool --> Singleton
    FromLogic --> Singleton
```

**Sources:** [src/cocotb/types/_logic.py:22-59](), [src/cocotb/types/_logic.py:118-147]()

### Logic Operations

The `Logic` type implements the full set of logical operations using truth tables that account for all 9 states. Operations always return `Logic` instances due to the singleton pattern.

| Operation | Method | Description |
|-----------|--------|-------------|
| `&` | `__and__` | Bitwise AND |
| `\|` | `__or__` | Bitwise OR |
| `^` | `__xor__` | Bitwise XOR |
| `~` | `__invert__` | Bitwise NOT |
| `==` | `__eq__` | Equality comparison |
| `bool()` | `__bool__` | Boolean conversion (0/1/L/H only) |
| `int()` | `__int__` | Integer conversion (0/1/L/H only) |
| `str()` | `__str__` | String representation |

**Sources:** [src/cocotb/types/_logic.py:149-219](), [src/cocotb/types/_logic.py:241-268]()

### Bit Type

The `Bit` class is a subclass of `Logic` restricted to 2-state values (`0` and `1` only). It can be used interchangeably with `Logic` in operations but restricts construction to resolvable values.

```mermaid
graph LR
    Logic["Logic<br/>9-state values"]
    Bit["Bit<br/>2-state values"]
    
    Bit -->|"inherits from"| Logic
    Bit -.->|"restricts _values<br/>to {_0, _1}"| Logic
```

**Sources:** [src/cocotb/types/_logic.py:320-338]()

---

## LogicArray Type

### Overview

`LogicArray` is a fixed-size, arbitrarily-indexed array of `Logic` values. It provides HDL-accurate multi-bit value representation with support for arbitrary indexing schemes (via `Range`), conversions to/from integers and bytes, and element-wise logical operations.

**Sources:** [src/cocotb/types/_logic_array.py:35-201]()

### Construction Pathways

```mermaid
graph TB
    subgraph "Constructor Inputs"
        StrLiteral["String Literal<br/>'1010'"]
        IntLiteral["Integer Literal<br/>0b1010 + range"]
        Iterable["Iterable[LogicConstructible]<br/>[0, 1, 'X', Logic('Z')]"]
    end
    
    subgraph "Factory Methods"
        FromUnsigned["LogicArray.from_unsigned(10, 4)"]
        FromSigned["LogicArray.from_signed(-2, 6)"]
        FromBytes["LogicArray.from_bytes(b'1n', byteorder='big')"]
        FromHandle["LogicArray._from_handle(value, range, warn)"]
    end
    
    subgraph "LogicArray.__init__"
        Constructor["__init__(value, range)"]
    end
    
    subgraph "Internal Initialization"
        SetStr["_value_as_str = value"]
        SetInt["_value_as_int = value"]
        SetArray["_value_as_array = [Logic(v) for v in value]"]
        SetRange["_range = Range(...)"]
    end
    
    StrLiteral --> Constructor
    IntLiteral --> Constructor
    Iterable --> Constructor
    FromUnsigned --> Constructor
    FromSigned --> Constructor
    FromBytes --> Constructor
    FromHandle -.->|"bypass __init__"| SetStr
    
    Constructor --> SetStr
    Constructor --> SetInt
    Constructor --> SetArray
    Constructor --> SetRange
```

**Sources:** [src/cocotb/types/_logic_array.py:218-269](), [src/cocotb/types/_logic_array.py:308-376](), [src/cocotb/types/_logic_array.py:378-412](), [src/cocotb/types/_logic_array.py:414-425]()

### Internal Representation System

`LogicArray` maintains three possible internal representations for performance optimization. Each representation can be present (`str`, `int`, or `List[Logic]`) or `None` if not computed or invalidated. Lazy conversion between representations minimizes overhead.

```mermaid
graph TB
    subgraph "Three Representations"
        AsStr["_value_as_str: str | None<br/>'1010'"]
        AsInt["_value_as_int: int | None<br/>10"]
        AsArray["_value_as_array: List[Logic] | None<br/>[Logic('1'), Logic('0'), ...]"]
    end
    
    subgraph "Conversion Methods"
        GetStr["_get_str()<br/>Returns str<br/>Converts from int or array"]
        GetInt["_get_int()<br/>Returns int<br/>Converts from str<br/>Resolves L/H to 0/1"]
        GetArray["_get_array()<br/>Returns List[Logic]<br/>Converts from str"]
    end
    
    subgraph "Operations"
        Read["Read Operations<br/>str(), int(), to_unsigned()"]
        Write["Write Operations<br/>__setitem__<br/>Invalidates str and int"]
        Iterate["Iteration<br/>for v in array"]
    end
    
    AsStr -.->|"lazy"| GetInt
    AsInt -.->|"lazy"| GetStr
    AsStr -.->|"lazy"| GetArray
    AsArray -.->|"lazy"| GetStr
    
    Read --> GetStr
    Read --> GetInt
    Iterate --> GetArray
    Write --> GetArray
    Write -.->|"sets to None"| AsStr
    Write -.->|"sets to None"| AsInt
```

**Sources:** [src/cocotb/types/_logic_array.py:199-216](), [src/cocotb/types/_logic_array.py:271-306](), [src/cocotb/types/_logic_array.py:738-768]()

### Indexing and Slicing

`LogicArray` uses HDL-style indexing with arbitrary bounds defined by a `Range` object. Slices use inclusive right bounds (unlike Python) and must respect the array's direction.

| Operation | Example | Returns | Notes |
|-----------|---------|---------|-------|
| Single Index | `array[3]` | `Logic` | Uses range bounds |
| Slice | `array[5:2]` | `LogicArray` | Inclusive right bound |
| Full Slice | `array[:]` | `LogicArray` | Infers left and right |
| Assignment | `array[3] = "X"` | `None` | Converts to `Logic` |
| Slice Assignment | `array[5:2] = "1010"` | `None` | Length must match |

```mermaid
graph LR
    subgraph "Example: LogicArray('10XZ', Range(7, 'downto', 4))"
        idx7["[7] = '1'"]
        idx6["[6] = '0'"]
        idx5["[5] = 'X'"]
        idx4["[4] = 'Z'"]
    end
    
    subgraph "Internal List Mapping"
        i0["_value[0] = Logic('1')"]
        i1["_value[1] = Logic('0')"]
        i2["_value[2] = Logic('X')"]
        i3["_value[3] = Logic('Z')"]
    end
    
    idx7 -->|"_translate_index(7) = 0"| i0
    idx6 -->|"_translate_index(6) = 1"| i1
    idx5 -->|"_translate_index(5) = 2"| i2
    idx4 -->|"_translate_index(4) = 3"| i3
```

**Sources:** [src/cocotb/types/_logic_array.py:689-728](), [src/cocotb/types/_logic_array.py:730-768](), [src/cocotb/types/_logic_array.py:769-773]()

### Bitwise Operations

Element-wise logical operations are supported between `LogicArray` instances of the same length. Operations return new `LogicArray` instances.

```python
# Element-wise operations
a = LogicArray("0110")
b = LogicArray("1010")

a & b  # LogicArray("0010")
a | b  # LogicArray("1110")
a ^ b  # LogicArray("1100")
~a     # LogicArray("1001")
```

**Sources:** [src/cocotb/types/_logic_array.py:787-822]()

---

## Type Conversions

### Conversion Methods Summary

```mermaid
graph TB
    subgraph "Python Types"
        Int["int"]
        Str["str"]
        Bytes["bytes/bytearray"]
        Bool["bool"]
    end
    
    subgraph "LogicArray Conversions"
        ToUnsigned["to_unsigned()<br/>Interprets as unsigned int"]
        ToSigned["to_signed()<br/>Two's complement int"]
        ToBytes["to_bytes(byteorder)<br/>Convert to bytes"]
        FromUnsigned["from_unsigned(value, range)<br/>Classmethod"]
        FromSigned["from_signed(value, range)<br/>Classmethod"]
        FromBytes["from_bytes(value, range, byteorder)<br/>Classmethod"]
        StrCast["str(array)"]
        IntCast["int(array)"]
        BoolCast["bool(array)"]
    end
    
    Int -->|"from_unsigned<br/>from_signed"| FromUnsigned
    Int -->|"from_unsigned<br/>from_signed"| FromSigned
    Bytes -->|"from_bytes"| FromBytes
    
    ToUnsigned --> Int
    ToSigned --> Int
    ToBytes --> Bytes
    StrCast --> Str
    IntCast -->|"calls to_unsigned()"| Int
    BoolCast -->|"raises ValueError<br/>if non-0/1"| Bool
```

**Sources:** [src/cocotb/types/_logic_array.py:308-332](), [src/cocotb/types/_logic_array.py:334-376](), [src/cocotb/types/_logic_array.py:378-412](), [src/cocotb/types/_logic_array.py:638-687]()

### Conversion Method Details

| Method | Direction | Description | Requirements |
|--------|-----------|-------------|--------------|
| `from_unsigned(value, range)` | int → LogicArray | Unsigned interpretation | value ≥ 0, fits in range |
| `from_signed(value, range)` | int → LogicArray | Two's complement | fits in range with sign bit |
| `from_bytes(value, range, byteorder)` | bytes → LogicArray | From byte sequence | len(value) * 8 == len(range) |
| `to_unsigned()` | LogicArray → int | Unsigned interpretation | All bits 0/1/L/H |
| `to_signed()` | LogicArray → int | Two's complement | All bits 0/1/L/H |
| `to_bytes(byteorder)` | LogicArray → bytes | To byte sequence | All bits 0/1/L/H |
| `str(array)` | LogicArray → str | String representation | Always succeeds |
| `int(array)` | LogicArray → int | Calls `to_unsigned()` | All bits 0/1/L/H |
| `bool(array)` | LogicArray → bool | True if non-zero | All bits 0/1/L/H |

**Sources:** [src/cocotb/types/_logic_array.py:638-687](), [src/cocotb/types/_logic_array.py:778-836]()

---

## Value Resolution

Both `Logic` and `LogicArray` support resolving non-0/1 values to 0/1 using the `resolve()` method. This is useful when you need a 2-state value but have metavalues (X/Z/etc.).

### Resolution Modes

| Mode | Description | Example Input → Output |
|------|-------------|----------------------|
| `"weak"` | Resolve weak values to strong | `"LWLH-"` → `"00X1-"` |
| `"zeros"` | Non-0/1 becomes 0 (except L/H) | `"UXZW-"` → `"00000"` |
| `"ones"` | Non-0/1 becomes 1 (except L/H) | `"UXZW-"` → `"11111"` |
| `"random"` | Non-0/1 random 0 or 1 | `"UXZW-"` → `"01010"` (varies) |

```python
Logic("X").resolve("zeros")      # Logic("0")
LogicArray("10XZ").resolve("ones")  # LogicArray("1011")
```

**Sources:** [src/cocotb/types/_logic.py:270-300](), [src/cocotb/types/_logic_array.py:837-867]()

---

## Integration with Handle System

`LogicArray` is the primary type returned when reading signal values from simulator handles. The Handle system uses the `_from_handle()` factory method to construct `LogicArray` instances directly from simulator-provided data.

```mermaid
graph TB
    subgraph "Handle Layer"
        LogicArrayObject["LogicArrayObject<br/>Handle to vector"]
        GetMethod[".value<br/>Reads from simulator"]
        SetMethod[".value = val<br/>Writes to simulator"]
    end
    
    subgraph "GPI Layer"
        GPIGetSignal["gpi_get_signal_value_str<br/>Returns string"]
        GPISetSignal["gpi_set_signal_value_str<br/>Accepts string/int"]
    end
    
    subgraph "LogicArray"
        FromHandle["_from_handle(val, range, warn)<br/>Fast construction"]
        GetStr["_get_str()<br/>Returns string"]
        GetInt["_get_int()<br/>Returns int"]
        Constructor["LogicArray(value, range)<br/>User construction"]
    end
    
    subgraph "User Code"
        Read["val = dut.signal.value"]
        Write["dut.signal.value = 0b1010"]
    end
    
    Read --> GetMethod
    GetMethod --> GPIGetSignal
    GPIGetSignal --> FromHandle
    FromHandle --> Read
    
    Write --> SetMethod
    Constructor --> SetMethod
    SetMethod --> GetStr
    SetMethod --> GetInt
    GetStr --> GPISetSignal
    GetInt --> GPISetSignal
```

**Sources:** [src/cocotb/types/_logic_array.py:414-425](), [src/cocotb/types/_logic_array.py:168-176]()

### Handle Value Flow Details

The `_from_handle()` method bypasses the normal constructor to efficiently create `LogicArray` instances from simulator values. It directly sets `_value_as_str` or `_value_as_array` based on the internal data provided by the GPI bridge.

**Sources:** [src/cocotb/types/_logic_array.py:414-425]()

---

## Deprecated APIs

Several properties exist for backward compatibility but are deprecated in cocotb 2.0:

| Deprecated | Replacement | Type |
|------------|-------------|------|
| `.binstr` (getter) | `str(array)` | LogicArray |
| `.binstr` (setter) | `array[:] = value` | LogicArray |
| `.integer` (getter) | `.to_unsigned()` | LogicArray |
| `.integer` (setter) | `array[:] = value` | LogicArray |
| `.signed_integer` (getter) | `.to_signed()` | LogicArray |
| `.signed_integer` (setter) | `array[:] = ...` | LogicArray |

**Sources:** [src/cocotb/types/_logic_array.py:506-636]()

---

## Class Hierarchy

```mermaid
graph TB
    AbstractMutableArray["AbstractMutableArray[Logic]<br/>from _abstract_array.py"]
    LogicArray["LogicArray<br/>from _logic_array.py"]
    Logic["Logic<br/>from _logic.py"]
    Bit["Bit<br/>from _logic.py"]
    
    LogicArray -->|"inherits from"| AbstractMutableArray
    LogicArray -->|"contains elements of"| Logic
    Bit -->|"inherits from"| Logic
    
    AbstractMutableArray -.->|"defines abstract methods<br/>__getitem__, __setitem__,<br/>range property"| LogicArray
```

**Sources:** [src/cocotb/types/_logic_array.py:35](), [src/cocotb/types/_logic.py:62](), [src/cocotb/types/_logic.py:320](), [src/cocotb/types/_abstract_array.py:133-150]()

---

## Performance Considerations

The three-representation system in `LogicArray` is designed for performance:

1. **String representation (`_value_as_str`)**: Fast for simulator I/O and string operations.
2. **Integer representation (`_value_as_int`)**: Fast for arithmetic and comparisons with integers.
3. **Array representation (`_value_as_array`)**: Required for iteration and element access.

Conversions are lazy and cached. Setting elements invalidates string and integer representations but preserves the array representation, minimizing conversion overhead during mutations.

**Sources:** [src/cocotb/types/_logic_array.py:199-216](), [src/cocotb/types/_logic_array.py:271-306]()

---

## Key Implementation Files

| File | Purpose |
|------|---------|
| [src/cocotb/types/_logic.py]() | `Logic` and `Bit` class implementations |
| [src/cocotb/types/_logic_array.py]() | `LogicArray` class implementation |
| [src/cocotb/types/_abstract_array.py]() | Abstract base classes for array types |
| [src/cocotb/types/_range.py]() | `Range` class for HDL-style indexing |
| [src/cocotb/types/__init__.py]() | Public exports |
| [tests/pytest/test_logic.py]() | Unit tests for `Logic` |
| [tests/pytest/test_logic_array.py]() | Unit tests for `LogicArray` |

**Sources:** [src/cocotb/types/__init__.py:1-22](), [tests/pytest/test_logic.py:1-11](), [tests/pytest/test_logic_array.py:1-11]()

---

# Page: Array and Range

# Array and Range

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/matrix_multiplier/tests/matrix_multiplier_tests.py](examples/matrix_multiplier/tests/matrix_multiplier_tests.py)
- [src/cocotb/_test_factory.py](src/cocotb/_test_factory.py)
- [src/cocotb/_utils.py](src/cocotb/_utils.py)
- [src/cocotb/queue.py](src/cocotb/queue.py)
- [src/cocotb/types/__init__.py](src/cocotb/types/__init__.py)
- [src/cocotb/types/_abstract_array.py](src/cocotb/types/_abstract_array.py)
- [src/cocotb/types/_array.py](src/cocotb/types/_array.py)
- [src/cocotb/types/_logic.py](src/cocotb/types/_logic.py)
- [src/cocotb/types/_logic_array.py](src/cocotb/types/_logic_array.py)
- [src/cocotb/types/_range.py](src/cocotb/types/_range.py)
- [tests/pytest/test_array.py](tests/pytest/test_array.py)
- [tests/pytest/test_logic.py](tests/pytest/test_logic.py)
- [tests/pytest/test_logic_array.py](tests/pytest/test_logic_array.py)
- [tests/pytest/test_range.py](tests/pytest/test_range.py)

</details>



## Purpose and Scope

This page documents cocotb's `Array` and `Range` types, which provide HDL-compatible collection and indexing abstractions for Python testbenches. The `Range` type implements VHDL/Verilog-style inclusive bounds with directional indexing, while `Array` provides a fixed-size, arbitrarily-indexed container type built on top of `Range`.

For information about `LogicArray`, which is a specialized `Array` subclass for HDL signal values, see [Logic and LogicArray](6.1). For queue-based producer-consumer patterns, see [Queue Types](6.3).

**Sources:** [src/cocotb/types/_array.py:1-138](), [src/cocotb/types/_range.py:1-69](), [src/cocotb/types/__init__.py:1-22]()

---

## Type System Overview

The `Array` and `Range` types form the foundation of cocotb's collection system, with `Range` defining indexing schemes and `Array` providing the container implementation.

### Class Hierarchy

```mermaid
graph TB
    subgraph "Abstract_Base_Classes"
        ["AbstractArray[T_co]"]
        ["AbstractMutableArray[T]"]
    end
    
    subgraph "Concrete_Implementations"
        ["Array[T]"]
        ["LogicArray"]
    end
    
    subgraph "Indexing_Support"
        ["Range"]
        ["Python_range"]
    end
    
    ["AbstractArray[T_co]"] --> ["AbstractMutableArray[T]"]
    ["AbstractMutableArray[T]"] --> ["Array[T]"]
    ["AbstractMutableArray[T]"] --> ["LogicArray"]
    
    ["Array[T]"] --> ["Range"]
    ["LogicArray"] --> ["Range"]
    
    ["Range"] -. "conversion" .-> ["Python_range"]
```

**Sources:** [src/cocotb/types/_abstract_array.py:6-151](), [src/cocotb/types/_array.py:18-138](), [src/cocotb/types/_logic_array.py:35-85](), [src/cocotb/types/_range.py:12-101]()

---

## Range Class

The `Range` class implements HDL-style indexing with inclusive right bounds and explicit directionality. Unlike Python's built-in `range`, which uses exclusive upper bounds, `Range` matches VHDL and Verilog semantics where both bounds are included in the range.

### Construction and Directionality

`Range` supports three construction modes defined in [src/cocotb/types/_range.py:80-101]():

| Constructor Form | Direction | Example | Result |
|-----------------|-----------|---------|--------|
| `Range(left, right)` | Inferred | `Range(0, 7)` | `Range(0, 'to', 7)` with 8 elements |
| `Range(left, "to", right)` | Ascending | `Range(0, "to", 7)` | 8 elements: 0, 1, ..., 7 |
| `Range(left, "downto", right)` | Descending | `Range(7, "downto", 0)` | 8 elements: 7, 6, ..., 0 |

Direction inference uses `_guess_step()` [src/cocotb/types/_range.py:186-189]() to determine if the range should be ascending (`"to"`) or descending (`"downto"`).

### Null Ranges

VHDL-style null ranges occur when the direction prevents reaching the right bound. These have zero length but preserve their specified bounds:

```python
# From tests/pytest/test_range.py:64-69
r = Range(1, "downto", 4)
assert len(r) == 0
assert r.left == 1
assert r.right == 4
```

**Sources:** [src/cocotb/types/_range.py:43-54](), [tests/pytest/test_range.py:64-78]()

### Properties and Methods

The `Range` class implements the `Sequence[int]` protocol [src/cocotb/types/_range.py:12]():

| Property/Method | Description | Implementation |
|----------------|-------------|----------------|
| `left` | Leftmost bound | `self._range.start` [src/cocotb/types/_range.py:115-118]() |
| `right` | Rightmost bound (inclusive) | `self._range.stop - self._range.step` [src/cocotb/types/_range.py:125-128]() |
| `direction` | `"to"` or `"downto"` | Derived from `_range.step` [src/cocotb/types/_range.py:120-123]() |
| `__len__()` | Number of elements | `len(self._range)` [src/cocotb/types/_range.py:130-131]() |
| `__contains__()` | Membership test | Delegates to internal `range` [src/cocotb/types/_range.py:148-149]() |
| `index()` | Find position | Wraps `self._range.index` [src/cocotb/types/_range.py:168-177]() |

### Python range Conversion

Bidirectional conversion between `Range` and Python `range`:

```mermaid
graph LR
    ["Range"] -->|"to_range()"| ["Python_range"]
    ["Python_range"] -->|"from_range()"| ["Range"]
    
    ["Range"] -. "internal" .-> ["_range:range"]
```

The internal `_range` attribute [src/cocotb/types/_range.py:100]() stores a Python `range` with adjusted `stop` value to account for inclusive bounds:
- For `"to"` direction: `stop = right + 1` [src/cocotb/types/_range.py:195-196]()
- For `"downto"` direction: `stop = right - 1` [src/cocotb/types/_range.py:197-198]()

**Sources:** [src/cocotb/types/_range.py:103-114]()

---

## Array Class

The `Array[T]` class provides a fixed-size, arbitrarily-indexed container type that uses `Range` for its indexing scheme. It is similar to Python's `list` but with HDL-compatible semantics.

### Construction

Arrays are constructed from any iterable, with optional `Range` specification [src/cocotb/types/_array.py:142-161]():

```python
# From docstring examples in src/cocotb/types/_array.py
Array([1, False, "example", None])
# Result: Array([1, False, 'example', None], Range(0, 'to', 3))

Array("Hello!")
# Result: Array(['H', 'e', 'l', 'l', 'o', '!'], Range(0, 'to', 5))
```

If `range` parameter is:
- `None`: Uses `Range(0, "to", len(value)-1)` [src/cocotb/types/_array.py:145-146]()
- `int`: Converts to `Range(0, "to", range-1)` [src/cocotb/types/_array.py:148-149]()
- `Range`: Uses directly, must match value length [src/cocotb/types/_array.py:157-161]()

**Sources:** [src/cocotb/types/_array.py:18-161]()

### Indexing and Slicing

Array indexing uses the indexing scheme defined by its `Range`, not Python's 0-based indexing:

```mermaid
graph TB
    subgraph "User_Access"
        ["array[idx]"]
    end
    
    subgraph "Translation_Layer"
        ["__getitem__"]
        ["_translate_index"]
        ["Range.index"]
    end
    
    subgraph "Internal_Storage"
        ["_value:list[T]"]
    end
    
    ["array[idx]"] --> ["__getitem__"]
    ["__getitem__"] --> ["_translate_index"]
    ["_translate_index"] --> ["Range.index"]
    ["Range.index"] --> ["_value:list[T]"]
```

Key indexing differences from Python lists [src/cocotb/types/_array.py:81-88]():
- **Inclusive slicing**: Slices use an inclusive right bound [src/cocotb/types/_array.py:57-58]().
- **No negative offset**: Negative indices are treated literally, not as offset from end [src/cocotb/types/_array.py:88]().
- **Direction checking**: Slice indices must match array direction [src/cocotb/types/_array.py:86]().
- **No step parameter**: Specifying a "step" raises an error [src/cocotb/types/_array.py:86]().

**Sources:** [src/cocotb/types/_array.py:18-138](), [tests/pytest/test_array.py:104-160]()

### Mutability and Equality

Arrays support element and slice assignment [src/cocotb/types/_array.py:252-278]():

- **Element Assignment**: Translates user index to internal list index.
- **Slice Assignment**: The new value must be an iterable of the same size as the slice [src/cocotb/types/_array.py:87]().

Equality comparison [src/cocotb/types/_array.py:197-204]() is structural:
- Compares element values only.
- Bounds and `Range` direction do not matter for equality [src/cocotb/types/_array.py:90-98]().

**Sources:** [src/cocotb/types/_array.py:18-138](), [tests/pytest/test_array.py:60-66]()

---

## Abstract Base Classes

The `AbstractArray` and `AbstractMutableArray` classes define the interface contract for all array-like types in cocotb.

### AbstractArray[T_co]

Defines the non-mutating interface [src/cocotb/types/_abstract_array.py:13-130]():
- `range` property (abstract).
- `left`, `right`, `direction` properties (delegated to `range`).
- `__getitem__`, `__len__`, `__iter__`, `__contains__`.
- Mixin methods: `index()`, `count()`.

### AbstractMutableArray[T]

Extends `AbstractArray` with mutation support [src/cocotb/types/_abstract_array.py:132-151]():
- `__setitem__` (abstract).
- `range` property setter (abstract).

**Sources:** [src/cocotb/types/_abstract_array.py:13-151]()

---

## Integration with LogicArray

`LogicArray` is a specialized `Array` subclass where elements are enforced to be `Logic` types [src/cocotb/types/_logic_array.py:35-40]().

### LogicArray Range Usage

From test cases [tests/pytest/test_logic_array.py:13-17]():
```python
# Construction with explicit Range
LogicArray("1010", Range(0, "to", 3))

# Construction with integer (Range(3, 'downto', 0))
LogicArray("1010", 4)
```

### Slice Range Calculation

When slicing a `LogicArray`, the result is a new `LogicArray` with a `Range` derived from the slice indices [src/cocotb/types/_logic_array.py:710-722]().

**Sources:** [src/cocotb/types/_logic_array.py:35-118](), [tests/pytest/test_logic_array.py:13-35]()

---

## Key Differences from Python Built-ins

### Range vs range

| Feature | Python `range` | cocotb `Range` |
|---------|---------------|----------------|
| Right bound | Exclusive | **Inclusive** [src/cocotb/types/_range.py:14-17]() |
| Direction | Implicit in step | **Explicit: "to"/"downto"** [src/cocotb/types/_range.py:21-23]() |
| Null ranges | Implicit (len 0) | **Explicitly supported** [src/cocotb/types/_range.py:43-54]() |

### Array vs list

| Feature | Python `list` | cocotb `Array` |
|---------|--------------|----------------|
| Size | Mutable | **Fixed** [src/cocotb/types/_array.py:33-35]() |
| Indexing | Always 0-based | **Arbitrary via Range** [src/cocotb/types/_array.py:36-40]() |
| Negative index | Offset from end | **Literal value** [src/cocotb/types/_array.py:88]() |
| Slicing | Exclusive right | **Inclusive right** [src/cocotb/types/_array.py:57-58]() |

**Sources:** [src/cocotb/types/_array.py:18-138](), [src/cocotb/types/_range.py:12-69]()

---

# Page: Queue Types

# Queue Types

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/cocotb/queue.py](src/cocotb/queue.py)
- [src/cocotb/types/__init__.py](src/cocotb/types/__init__.py)
- [src/cocotb/types/_abstract_array.py](src/cocotb/types/_abstract_array.py)
- [src/cocotb/types/_array.py](src/cocotb/types/_array.py)
- [src/cocotb/types/_logic.py](src/cocotb/types/_logic.py)
- [src/cocotb/types/_logic_array.py](src/cocotb/types/_logic_array.py)
- [tests/pytest/test_array.py](tests/pytest/test_array.py)
- [tests/pytest/test_logic.py](tests/pytest/test_logic.py)
- [tests/pytest/test_logic_array.py](tests/pytest/test_logic_array.py)
- [tests/pytest/test_parameterize.py](tests/pytest/test_parameterize.py)
- [tests/test_cases/test_cocotb/test_queues.py](tests/test_cases/test_cocotb/test_queues.py)
- [tests/test_cases/test_cocotb/test_testfactory.py](tests/test_cases/test_cocotb/test_testfactory.py)

</details>



This page documents cocotb's queue types used for coordinating producer and consumer coroutines in asynchronous testbenches. These queues provide thread-safe, async-aware data structures for inter-task communication.

For information about other data types in cocotb, see [Logic and LogicArray](#6.1) for HDL signal values and [Array and Range](#6.2) for fixed-size collections.

## Overview

Cocotb provides several queue implementations in [src/cocotb/queue.py]() that enable producer-consumer patterns in asynchronous tests. All queues inherit from `AbstractQueue` and support both blocking and non-blocking operations.

The queue types are:

| Queue Type | Retrieval Order | Use Case |
|------------|----------------|----------|
| `Queue` | FIFO (First In, First Out) | Standard producer-consumer pipelines |
| `LifoQueue` | LIFO (Last In, First Out) | Stack-like processing, depth-first traversal |
| `PriorityQueue` | Priority order (smallest first) | Task scheduling, priority-based processing |

**Sources:** [src/cocotb/queue.py:22-29]()

## Queue Class Hierarchy

The following diagram maps the Natural Language concepts of "Queues" to the specific code entities found in `src/cocotb/queue.py`.

```mermaid
classDiagram
    class AbstractQueue~T~ {
        <<abstract>>
        -_maxsize: int
        -_getters: Deque[Tuple[Event, Task]]
        -_putters: Deque[Tuple[Event, Task]]
        +put(item: T) async
        +put_nowait(item: T)
        +get() async T
        +get_nowait() T
        +qsize() int
        +empty() bool
        +full() bool
        +maxsize: int
        #_get()* T
        #_put(item: T)*
        #_size()* int
        #_repr()* str
    }
    
    class Queue~T~ {
        -_queue: Deque[T]
        #_get() T
        #_put(item: T)
        #_size() int
    }
    
    class LifoQueue~T~ {
        -_queue: Deque[T]
        #_get() T
        #_put(item: T)
        #_size() int
    }
    
    class PriorityQueue~T~ {
        -_queue: List[T]
        #_get() T
        #_put(item: T)
        #_size() int
    }
    
    class QueueEmpty {
        <<exception>>
    }
    
    class QueueFull {
        <<exception>>
    }
    
    AbstractQueue <|-- Queue
    AbstractQueue <|-- LifoQueue
    AbstractQueue <|-- PriorityQueue
    
    AbstractQueue ..> QueueEmpty : raises
    AbstractQueue ..> QueueFull : raises
```

**Queue Type Implementations**

The abstract class `AbstractQueue` at [src/cocotb/queue.py:43-170]() defines the common interface and coordination logic. Each concrete implementation provides four abstract methods that define the queue's behavior:

- `_get()` - Remove and return the next element.
- `_put(item)` - Place a new element on the queue.
- `_size()` - Return the number of elements.
- `_repr()` - Return string representation of queue state.

**Sources:** [src/cocotb/queue.py:43-236]()

## Queue Types

### Queue (FIFO)

The `Queue` class implements first-in, first-out ordering using a `collections.deque`.

```mermaid
graph LR
    subgraph "Queue_Internal_State"
        HEAD["HEAD_popleft"]
        D["deque_container"]
        TAIL["TAIL_append"]
    end
    
    PUT["put_nowait_item"]
    GET["get_nowait_item"]
    
    PUT -->|"_put"| TAIL
    HEAD -->|"_get"| GET
    
    TAIL -.-> D
    D -.-> HEAD
```

The implementation at [src/cocotb/queue.py:172-190]() uses `_queue.append()` for puts and `_queue.popleft()` for gets, providing O(1) operations for both ends.

**Sources:** [src/cocotb/queue.py:172-190]()

### LifoQueue (LIFO)

The `LifoQueue` class implements last-in, first-out (stack) ordering, also using `collections.deque`.

The implementation at [src/cocotb/queue.py:228-246]() uses `_queue.append()` for puts and `_queue.pop()` for gets, making it function as a stack.

**Sources:** [src/cocotb/queue.py:228-246]()

### PriorityQueue

The `PriorityQueue` class retrieves entries in priority order using a heap. Items are typically tuples of `(priority_number, data)`, where smaller priority numbers are retrieved first.

The implementation at [src/cocotb/queue.py:205-226]() uses `heapq.heappush()` and `heapq.heappop()` to maintain a min-heap structure. Items must support rich comparison operators (`__lt__`, `__le__`, etc.).

**Type Requirements:**

The generic type parameter for `PriorityQueue` is bounded by `SupportsRichComparison`, defined at [src/cocotb/queue.py:192-202]():

```python
class SupportsRichComparison(Protocol):
    def __eq__(self, other: object) -> bool: ...
    def __lt__(self, other: Self) -> bool: ...
    def __le__(self, other: Self) -> bool: ...
    def __gt__(self, other: Self) -> bool: ...
    def __ge__(self, other: Self) -> bool: ...
```

**Sources:** [src/cocotb/queue.py:192-202](), [src/cocotb/queue.py:205-226]()

## Producer-Consumer Coordination

Queues coordinate producer and consumer coroutines through event-based blocking. When a queue is full, producers wait; when empty, consumers wait.

### Asynchronous Put/Get Flow

```mermaid
sequenceDiagram
    participant P as Producer_Task
    participant Q as Queue_Instance
    participant E as cocotb_triggers_Event
    participant C as Consumer_Task
    
    Note over Q: Queue is empty
    
    C->>Q: await get()
    Q->>Q: empty() == True
    Q->>E: Create Event()
    Q->>Q: _getters.append(event, task)
    E-->>C: await event.wait()
    Note over C: Blocked in Scheduler
    
    P->>Q: await put(item)
    Q->>Q: put_nowait(item)
    Q->>Q: _put(item)
    Q->>Q: _wakeup_next(_getters)
    Q->>E: event.set()
    E-->>C: Event fires
    C->>Q: get_nowait()
    Q->>Q: _get() -> item
    Q-->>C: Return item
```

**Blocking Operations**

The `put()` method at [src/cocotb/queue.py:126-136]() blocks when the queue is full:

1. Checks `full()` in a `while` loop.
2. Creates a `cocotb.triggers.Event` instance.
3. Appends `(event, cocotb.task.current_task())` to the `_putters` deque.
4. Awaits `event.wait()`.
5. Once woken, calls `put_nowait(item)`.

The `get()` method at [src/cocotb/queue.py:148-157]() blocks when the queue is empty:

1. Checks `empty()` in a `while` loop.
2. Creates a `cocotb.triggers.Event` instance.
3. Appends `(event, cocotb.task.current_task())` to the `_getters` deque.
4. Awaits `event.wait()`.
5. Once woken, calls `get_nowait()`.

**Wakeup Mechanism**

The `_wakeup_next()` method at [src/cocotb/queue.py:76-83]() wakes the next waiting task:

1. Iterates through the `waiters` deque.
2. Pops waiters from the left.
3. Checks if the task is still running via `not task.done()`.
4. Sets the event (`event.set()`) to wake the task.
5. Breaks after waking one valid task to ensure fair scheduling.

**Sources:** [src/cocotb/queue.py:76-83](), [src/cocotb/queue.py:126-136](), [src/cocotb/queue.py:148-157]()

## Non-Blocking Operations

Queues provide `put_nowait()` and `get_nowait()` methods for non-blocking operations that raise exceptions when the queue is full or empty.

### Exception Types

| Exception | Raised When | Base Class |
|-----------|------------|------------|
| `QueueFull` | `put_nowait()` on full queue | `asyncio.queues.QueueFull` |
| `QueueEmpty` | `get_nowait()` on empty queue | `asyncio.queues.QueueEmpty` |

**Implementation:**

- `put_nowait()` at [src/cocotb/queue.py:138-146]() raises `QueueFull` if `full()` returns `True`, otherwise calls `_put()` and wakes waiting getters via `_wakeup_next(self._getters)`.
- `get_nowait()` at [src/cocotb/queue.py:159-169]() raises `QueueEmpty` if `empty()` returns `True`, otherwise calls `_get()` and wakes waiting putters via `_wakeup_next(self._putters)`.

**Sources:** [src/cocotb/queue.py:32-38](), [src/cocotb/queue.py:138-146](), [src/cocotb/queue.py:159-169]()

## Queue State and Properties

### Maxsize and Capacity

Queues can be bounded or unbounded based on the `maxsize` parameter:

- **Unbounded**: If `maxsize <= 0`, the queue size is infinite. `full()` always returns `False`.
- **Bounded**: If `maxsize > 0`, `put()` will block when `qsize()` reaches `maxsize`.

The `full()` method at [src/cocotb/queue.py:114-124]() implements this logic.

### State Inspection

| Property/Method | Description | Implementation |
|----------------|-------------|----------------|
| `qsize()` | Number of items in the queue | Calls `_size()` [src/cocotb/queue.py:101-103]() |
| `maxsize` | Maximum capacity | Returns `_maxsize` [src/cocotb/queue.py:105-108]() |
| `empty()` | Returns `True` if queue is empty | Checks `_size() == 0` [src/cocotb/queue.py:110-112]() |
| `full()` | Returns `True` if at capacity | Logic at [src/cocotb/queue.py:114-124]() |

**Sources:** [src/cocotb/queue.py:101-124]()

## Internal Queue State

### Waiter Management

Queues maintain two deques of waiting tasks to manage contention.

```mermaid
graph TB
    subgraph "Queue_Internal_State"
        Q["_queue_data"]
        MAX["_maxsize"]
        
        GETTERS["_getters_deque"]
        PUTTERS["_putters_deque"]
    end
    
    subgraph "Blocking_Logic"
        PUT["AbstractQueue.put"]
        GET["AbstractQueue.get"]
    end
    
    PUT -->|"if full"| PUTTERS
    GET -->|"if empty"| GETTERS
    
    PUTTERS -.->|"event.set() by"| GET
    GETTERS -.->|"event.set() by"| PUT
```

Each entry in the waiter deques is a tuple of `(Event, Task)`. The `Task` reference allows the queue to skip waiters that have been cancelled or finished before they were woken.

**Sources:** [src/cocotb/queue.py:51-59](), [src/cocotb/queue.py:76-83]()

## String Representation

Queues provide debugging-friendly string representations through `__repr__()` and `__str__()` methods at [src/cocotb/queue.py:85-99]().

The internal `_format()` method summarizes the state, including the number of waiting getters and putters, which is invaluable for debugging deadlocks in async code.

**Sources:** [src/cocotb/queue.py:85-99]()

## Relationship to asyncio.Queue

Cocotb's queue types are modeled after Python's `asyncio.Queue` but integrated with the cocotb scheduler and trigger system. The exception classes `QueueFull` and `QueueEmpty` inherit directly from their `asyncio` counterparts to maintain API familiarity.

**Sources:** [src/cocotb/queue.py:6-17](), [src/cocotb/queue.py:32-38]()

---

# Page: Simulator Integration

# Simulator Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cocotb_build_libs.py](cocotb_build_libs.py)
- [docs/source/building.rst](docs/source/building.rst)
- [docs/source/custom_flows.rst](docs/source/custom_flows.rst)
- [docs/source/library_reference_c.rst](docs/source/library_reference_c.rst)
- [docs/source/newsfragments/5207.change.rst](docs/source/newsfragments/5207.change.rst)
- [docs/source/newsfragments/5516.change.rst](docs/source/newsfragments/5516.change.rst)
- [docs/source/newsfragments/5516.removal.1.rst](docs/source/newsfragments/5516.removal.1.rst)
- [docs/source/newsfragments/5516.removal.rst](docs/source/newsfragments/5516.removal.rst)
- [docs/source/simulator_support.rst](docs/source/simulator_support.rst)
- [src/cocotb/share/include/gpi.h](src/cocotb/share/include/gpi.h)
- [src/cocotb/share/lib/gpi/GpiCbHdl.cpp](src/cocotb/share/lib/gpi/GpiCbHdl.cpp)
- [src/cocotb/share/lib/gpi/GpiCommon.cpp](src/cocotb/share/lib/gpi/GpiCommon.cpp)
- [src/cocotb/share/lib/gpi/dynload.cpp](src/cocotb/share/lib/gpi/dynload.cpp)
- [src/cocotb_tools/config.py](src/cocotb_tools/config.py)
- [src/cocotb_tools/runner.py](src/cocotb_tools/runner.py)

</details>



## Purpose and Scope

This page explains how cocotb interfaces with HDL simulators to enable Python-based testbenches. It covers the multi-layer architecture that bridges Python code to simulator internals through standardized procedural interfaces.

For detailed information about the Generic Procedural Interface (GPI) C/C++ implementation, see [Generic Programming Interface (GPI)](#7.1). For simulator-specific configurations and limitations, see [Simulator Support](#7.2).

## Overview

cocotb uses a layered architecture to communicate between Python testbenches and HDL simulators. The integration stack consists of:

1.  **Python API Layer** - User-facing interfaces (`dut.signal.value`, triggers, handles).
2.  **PyGPI Extension** - Python C extension module (`cocotb.simulator`).
3.  **GPI Core** - C/C++ abstraction layer (`libgpi`, `libgpilog`, `libcocotbutils`).
4.  **Interface Libraries** - Simulator-specific implementations (`libcocotbvpi_*`, `libcocotbvhpi_*`, `libcocotbfli_*`).
5.  **Standard Interfaces** - IEEE VPI/VHPI or proprietary FLI.
6.  **Simulator** - The HDL simulator executable.

This layered design allows cocotb to support 10+ simulators with a single Python API.

**Sources**: [docs/source/library_reference_c.rst:1-56](), [src/cocotb_tools/config.py:118-173]()

## Integration Architecture

The following diagram bridges the high-level Python concepts to the underlying C++ entities and simulator interfaces.

**Integration Stack Mapping**
```mermaid
graph TB
    subgraph "Python_Space"
        User["User Test Code<br/>@cocotb.test"]
        HandleAPI["Handle API<br/>SimHandleBase"]
        TriggerAPI["Trigger API<br/>GPITrigger"]
    end
    
    subgraph "PyGPI_Bridge"
        SimModule["cocotb.simulator<br/>(C Extension)"]
        EntryPoint["pygpi_entry_point()"]
    end
    
    subgraph "GPI_Core_C_CPP"
        LibGPI["libgpi<br/>GpiCommon.cpp"]
        LibGPILog["libgpilog<br/>logging.hpp"]
        GpiHdl["GpiHdl Base Class"]
    end
    
    subgraph "Simulator_Interface_Libraries"
        VPI_Lib["libcocotbvpi_sim<br/>VpiImpl.cpp"]
        VHPI_Lib["libcocotbvhpi_sim<br/>VhpiImpl.cpp"]
        FLI_Lib["libcocotbfli_sim<br/>FliImpl.cpp"]
    end
    
    subgraph "HDL_Simulators"
        Icarus["Icarus Verilog<br/>(VPI)"]
        Verilator["Verilator<br/>(VPI)"]
        Questa["Siemens Questa<br/>(VPI/VHPI/FLI)"]
        GHDL["GHDL<br/>(VPI/VHPI)"]
    end
    
    User --> HandleAPI
    HandleAPI --> SimModule
    TriggerAPI --> SimModule
    
    SimModule --> EntryPoint
    SimModule --> LibGPI
    
    LibGPI --> GpiHdl
    LibGPI --> LibGPILog
    
    GpiHdl --> VPI_Lib
    GpiHdl --> VHPI_Lib
    GpiHdl --> FLI_Lib
    
    VPI_Lib --> Icarus
    VPI_Lib --> Verilator
    VHPI_Lib --> GHDL
    FLI_Lib --> Questa
```

**Sources**: [docs/source/library_reference_c.rst:1-11](), [src/cocotb/share/lib/gpi/GpiCommon.cpp:21-91](), [src/cocotb_tools/config.py:112-115](), [src/cocotb/share/lib/gpi/GpiCbHdl.cpp:49-51]()

## Standard Simulator Interfaces

cocotb interfaces with simulators through industry-standard procedural interfaces and one proprietary interface:

### VPI (Verilog Procedural Interface)
VPI is the IEEE 1364 standard for accessing Verilog simulation internals. It provides object iteration, signal value access, and callback registration.
**Used by**: Icarus Verilog, Verilator, Synopsys VCS, and Verilog portions of mixed-language designs. [docs/source/simulator_support.rst:19-206]()

### VHPI (VHDL Procedural Interface)
VHPI is the IEEE 1076 standard for accessing VHDL simulation internals. It provides hierarchy traversal and signal manipulation for VHDL.
**Used by**: GHDL, NVC, and VHDL portions of mixed-language designs. [docs/source/simulator_support.rst:248-283]()

### FLI (Foreign Language Interface)
FLI is a proprietary Siemens EDA interface. cocotb uses FLI for VHDL designs in Questa/ModelSim where VHPI has limitations or for improved performance. [docs/source/custom_flows.rst:113-137]()

**Sources**: [docs/source/simulator_support.rst:1-12](), [src/cocotb/share/include/gpi.h:10-32]()

## Library Architecture

cocotb's C/C++ libraries are organized in a modular structure. Interface libraries follow a naming pattern: `libcocotb<interface>_<simulator>`.

| Interface | Simulator | Library Name | Native Extension |
| :--- | :--- | :--- | :--- |
| VPI | Icarus | `libcocotbvpi_icarus` | `.so` / `.dll` |
| VPI | Verilator | `libcocotbvpi_verilator` | `.so` / `.dll` |
| VHPI | NVC | `libcocotbvhpi_nvc` | `.so` / `.dll` |
| FLI | Questa | `libcocotbfli_questa` | `.so` / `.dll` |

The library path is determined by `lib_name_path(interface, simulator)` in `src/cocotb_tools/config.py`.

**Library Component Hierarchy**
```mermaid
graph LR
    subgraph "Core_Runtime"
        gpi_h["gpi.h<br/>(C API)"]
        gpi_common["GpiCommon.cpp<br/>(Implementation)"]
        gpi_priv["gpi_priv.hpp<br/>(Internal Classes)"]
    end
    
    subgraph "Object_Handles"
        GpiObjHdl["GpiObjHdl<br/>(Signal/Module)"]
        GpiCbHdl["GpiCbHdl<br/>(Callbacks)"]
        GpiIterator["GpiIterator<br/>(Discovery)"]
    end
    
    subgraph "Simulator_Backends"
        VpiImpl["VpiImpl<br/>(Verilog)"]
        VhpiImpl["VhpiImpl<br/>(VHDL)"]
        FliImpl["FliImpl<br/>(Questa)"]
    end
    
    gpi_h --> gpi_common
    gpi_common --> GpiObjHdl
    gpi_common --> GpiCbHdl
    
    GpiObjHdl --> VpiImpl
    GpiObjHdl --> VhpiImpl
    GpiObjHdl --> FliImpl
```

**Sources**: [src/cocotb/share/include/gpi.h:57-83](), [src/cocotb/share/lib/gpi/GpiCommon.cpp:142-183](), [src/cocotb_tools/config.py:118-173](), [src/cocotb/share/lib/gpi/GpiCbHdl.cpp:10-44]()

## Initialization and Entry Points

### Simulator Loading Process
When a simulator starts, it loads the cocotb interface library (e.g., via `-pli` or `-loadvhpi`). The library then:
1.  Registers the GPI implementation via `gpi_register_impl`. [src/cocotb/share/lib/gpi/GpiCommon.cpp:79-91]()
2.  Loads the Python interpreter using the path provided by `COCOTB_PYTHON_BIN`. [docs/source/custom_flows.rst:16-22]()
3.  Initializes the `cocotb.simulator` module.
4.  Executes the entry point defined in `GPI_USERS`. [src/cocotb/share/lib/gpi/GpiCommon.cpp:185-214]()

### Key Environment Variables
| Variable | Purpose | Source |
| :--- | :--- | :--- |
| `GPI_USERS` | List of native libraries/functions to load after GPI init. | [docs/source/library_reference_c.rst:15-40]() |
| `GPI_EXTRA` | Extra libraries to load (e.g., for mixed-language). | [docs/source/library_reference_c.rst:41-63]() |
| `PYGPI_PYTHON_BIN` | Path to the Python binary used for the test. | [src/cocotb_tools/config.py:104]() |

**Sources**: [src/cocotb/share/lib/gpi/GpiCommon.cpp:142-214](), [docs/source/building.rst:57-70](), [src/cocotb_tools/config.py:50-109]()

## Handle System Integration

The handle system provides Python access to simulator objects through an opaque handle `gpi_sim_hdl`.

### Handle Operations and GPI Calls
Python handle operations map to specific GPI C functions:
*   **Discovery**: `gpi_get_root_handle` and `gpi_get_handle_by_name`. [src/cocotb/share/include/gpi.h:157-175]()
*   **Properties**: `gpi_get_objtype` (e.g., `GPI_MODULE`, `GPI_LOGIC_ARRAY`). [src/cocotb/share/include/gpi.h:194-225]()
*   **Iteration**: `gpi_iterate` to traverse hierarchy. [src/cocotb/share/include/gpi.h:59-82]()

**Sources**: [src/cocotb/share/include/gpi.h:45-83](), [src/cocotb/share/lib/gpi/GpiCbHdl.cpp:10-44]()

## Mixed-Language Simulation

For designs containing both Verilog and VHDL, cocotb can load multiple interface libraries.
*   The primary interface is loaded by the simulator directly.
*   Secondary interfaces are loaded via the `GPI_EXTRA` environment variable. [docs/source/library_reference_c.rst:41-63]()
*   `VHDL_GPI_INTERFACE` can explicitly set whether to use `vpi`, `vhpi`, or `fli` for VHDL components. [docs/source/building.rst:63-70]()

**Sources**: [docs/source/custom_flows.rst:64-137](), [src/cocotb_tools/runner.py:178-208]()

## Summary

The simulator integration layer is a robust C++ abstraction that shields the Python framework from the complexities of various HDL simulator APIs. By providing a unified `gpi.h` interface, cocotb ensures that testbenches remain portable across Icarus, Verilator, Questa, VCS, and other supported tools.

For detailed implementation of these layers, see:
- [Generic Programming Interface (GPI)](#7.1)
- [Simulator Support](#7.2)

---

# Page: Generic Programming Interface (GPI)

# Generic Programming Interface (GPI)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/library_reference_c.rst](docs/source/library_reference_c.rst)
- [docs/source/newsfragments/5114.feature.rst](docs/source/newsfragments/5114.feature.rst)
- [docs/source/newsfragments/5207.change.rst](docs/source/newsfragments/5207.change.rst)
- [docs/source/newsfragments/5263.change.rst](docs/source/newsfragments/5263.change.rst)
- [docs/source/newsfragments/5439.bugfix.rst](docs/source/newsfragments/5439.bugfix.rst)
- [src/cocotb/_vendor/vpi/sv_vpi_user.h](src/cocotb/_vendor/vpi/sv_vpi_user.h)
- [src/cocotb/_vendor/vpi/vpi_compatibility.h](src/cocotb/_vendor/vpi/vpi_compatibility.h)
- [src/cocotb/_vendor/vpi/vpi_user.h](src/cocotb/_vendor/vpi/vpi_user.h)
- [src/cocotb/share/include/gpi.h](src/cocotb/share/include/gpi.h)
- [src/cocotb/share/include/vpi_user_ext.h](src/cocotb/share/include/vpi_user_ext.h)
- [src/cocotb/share/lib/gpi/GpiCbHdl.cpp](src/cocotb/share/lib/gpi/GpiCbHdl.cpp)
- [src/cocotb/share/lib/gpi/GpiCommon.cpp](src/cocotb/share/lib/gpi/GpiCommon.cpp)
- [src/cocotb/share/lib/gpi/dynload.cpp](src/cocotb/share/lib/gpi/dynload.cpp)
- [src/cocotb/share/lib/gpi/fli/FliCbHdl.cpp](src/cocotb/share/lib/gpi/fli/FliCbHdl.cpp)
- [src/cocotb/share/lib/gpi/fli/FliImpl.cpp](src/cocotb/share/lib/gpi/fli/FliImpl.cpp)
- [src/cocotb/share/lib/gpi/fli/FliImpl.hpp](src/cocotb/share/lib/gpi/fli/FliImpl.hpp)
- [src/cocotb/share/lib/gpi/fli/FliObjHdl.cpp](src/cocotb/share/lib/gpi/fli/FliObjHdl.cpp)
- [src/cocotb/share/lib/gpi/gpi_priv.hpp](src/cocotb/share/lib/gpi/gpi_priv.hpp)
- [src/cocotb/share/lib/gpi/logging.cpp](src/cocotb/share/lib/gpi/logging.cpp)
- [src/cocotb/share/lib/gpi/vhpi/VhpiCbHdl.cpp](src/cocotb/share/lib/gpi/vhpi/VhpiCbHdl.cpp)
- [src/cocotb/share/lib/gpi/vhpi/VhpiImpl.hpp](src/cocotb/share/lib/gpi/vhpi/VhpiImpl.hpp)
- [src/cocotb/share/lib/gpi/vpi/VpiCbHdl.cpp](src/cocotb/share/lib/gpi/vpi/VpiCbHdl.cpp)
- [src/cocotb/share/lib/gpi/vpi/VpiImpl.cpp](src/cocotb/share/lib/gpi/vpi/VpiImpl.cpp)
- [src/cocotb/share/lib/gpi/vpi/VpiImpl.hpp](src/cocotb/share/lib/gpi/vpi/VpiImpl.hpp)
- [src/cocotb/share/lib/gpi/vpi/VpiObj.cpp](src/cocotb/share/lib/gpi/vpi/VpiObj.cpp)
- [src/cocotb/share/lib/gpi/vpi/VpiSignal.cpp](src/cocotb/share/lib/gpi/vpi/VpiSignal.cpp)
- [src/cocotb/share/lib/pygpi/bind.cpp](src/cocotb/share/lib/pygpi/bind.cpp)
- [src/cocotb/share/lib/pygpi/embed.cpp](src/cocotb/share/lib/pygpi/embed.cpp)
- [src/cocotb/share/lib/verilator/verilator.cpp](src/cocotb/share/lib/verilator/verilator.cpp)
- [src/cocotb/simulator.pyi](src/cocotb/simulator.pyi)
- [src/cocotb_tools/sim_versions.py](src/cocotb_tools/sim_versions.py)
- [tests/test_cases/test_integers/Makefile](tests/test_cases/test_integers/Makefile)
- [tests/test_cases/test_integers/integer_tests.py](tests/test_cases/test_integers/integer_tests.py)
- [tests/test_cases/test_integers/integers.sv](tests/test_cases/test_integers/integers.sv)
- [tests/test_cases/test_integers/integers.vhdl](tests/test_cases/test_integers/integers.vhdl)
- [tests/test_cases/test_integers/test_integers.py](tests/test_cases/test_integers/test_integers.py)

</details>



The Generic Programming Interface (GPI) is the core abstraction layer in cocotb that enables interaction between Python testbenches and various HDL simulators. It provides a uniform C API that is implemented by simulator-specific backends, allowing cocotb tests to be portable across different simulators without changing the test code.

## Architecture Overview

GPI serves as the bridge between Python code and hardware simulators, defining a common interface that's implemented differently for each supported simulator technology. The interaction between cocotb's Python and GPI is mediated by a Python extension module called **PyGPI** [docs/source/library_reference_c.rst:10]().

```mermaid
graph TD
    subgraph "Python Space"
        Test["Python Testbench"] -->|uses| Cocotb["cocotb Library"]
        Cocotb -->|interfaces via| PyGPI["PyGPI (simulator.so)"]
    end
    
    subgraph "C/C++ Space (GPI)"
        PyGPI -->|calls| GPI_C["gpi.h Interface"]
        GPI_C -->|GpiImplInterface| VPI["VpiImpl (Verilog)"]
        GPI_C -->|GpiImplInterface| VHPI["VhpiImpl (VHDL)"]
        GPI_C -->|GpiImplInterface| FLI["FliImpl (VHDL/ModelSim)"]
    end
    
    subgraph "Simulator Space"
        VPI -->|vpi_user.h| VerilogSim["Verilog Simulators"]
        VHPI -->|vhpi_user.h| VHDLSim["VHDL Simulators"]
        FLI -->|mti.h| Questa["Questa/ModelSim"]
    end
```

Sources: [src/cocotb/share/include/gpi.h:15-32](), [docs/source/library_reference_c.rst:5-11]()

## Core Components

### GPI Interface Definition
The GPI interface is defined in `gpi.h` as a set of C-linkage functions that manage simulation control, object discovery, and callback registration [src/cocotb/share/include/gpi.h:86-88]().

| Category | Functions | Purpose |
|----------|-----------|---------|
| **Sim Control** | `gpi_get_sim_time`, `gpi_get_sim_precision` | Query time and precision [src/cocotb/share/include/gpi.h:114-122]() |
| **Object Query** | `gpi_get_root_handle`, `gpi_get_handle_by_name` | Traverse HDL hierarchy [src/cocotb/share/include/gpi.h:162-175]() |
| **Object Props** | `gpi_get_obj_type`, `gpi_get_name_string` | Query metadata of HDL handles [src/cocotb/share/include/gpi.h:224-235]() |
| **Value Access** | `gpi_get_signal_value_binstr`, `gpi_set_signal_val_int` | Read/Write HDL signals [src/cocotb/share/include/gpi.h:255-274]() |

### C++ Class Hierarchy
Internally, GPI uses a C++ class hierarchy to manage opaque handles.

```mermaid
classDiagram
    class GpiHdl {
        +GpiImplInterface* m_impl
        +void* m_obj_hdl
        +get_handle() T
    }
    class GpiObjHdl {
        +string m_name
        +string m_fullname
        +gpi_objtype m_type
        +get_type_str()
    }
    class GpiSignalObjHdl {
        +get_signal_value_binstr()*
        +set_signal_value()*
    }
    class GpiCbHdl {
        +arm()*
        +run()*
        +remove()*
    }

    GpiHdl <|-- GpiObjHdl
    GpiHdl <|-- GpiCbHdl
    GpiObjHdl <|-- GpiSignalObjHdl
```
Sources: [src/cocotb/share/lib/gpi/gpi_priv.hpp:28-145]()

## PyGPI Bridge and simulator.pyi
The `PyGPI` bridge (implemented in `bind.cpp`) exposes GPI to Python as the `simulator` module [src/cocotb/share/lib/pygpi/bind.cpp:25](). To provide static analysis and IDE support, cocotb includes a `simulator.pyi` stub file.

### Key Python-C Mappings
The bridge converts Python calls to GPI C++ operations and manages the Global Interpreter Lock (GIL) during callbacks.

*   **Handle Storage**: `GpiHandleStore` prevents duplicate handles for the same HDL object by caching them in a map [src/cocotb/share/lib/gpi/GpiCommon.cpp:26-61]().
*   **Callback Marshalling**: `PythonCallback` structs store references to Python functions and arguments to be executed when a simulator event fires [src/cocotb/share/lib/pygpi/bind.cpp:28-44]().
*   **Type Stubs**: `simulator.pyi` defines the `sim_obj` and `sim_callback` classes used by the Python scheduler [src/cocotb/simulator.pyi:37-77]().

Sources: [src/cocotb/share/lib/pygpi/bind.cpp:163-196](), [src/cocotb/simulator.pyi:1-114]()

## Implementation Details (VPI/VHPI/FLI)

Each simulator backend implements the `GpiImplInterface`. For example, the VHPI implementation maps VHDL-specific events to GPI callbacks.

| GPI Callback | VHPI Reason Code | Phase |
|--------------|------------------|-------|
| `ReadOnly` | `vhpiCbRepEndOfTimeStep` | Post-update [src/cocotb/share/lib/gpi/vhpi/VhpiCbHdl.cpp:199]() |
| `ReadWrite` | `vhpiCbRepLastKnownDeltaCycle` | During delta [src/cocotb/share/lib/gpi/vhpi/VhpiCbHdl.cpp:194]() |
| `NextPhase` | `vhpiCbRepNextTimeStep` | Pre-update [src/cocotb/share/lib/gpi/vhpi/VhpiCbHdl.cpp:205]() |
| `Timed` | `vhpiCbAfterDelay` | Future time [src/cocotb/share/lib/gpi/vhpi/VhpiCbHdl.cpp:188]() |

### Verilator Integration
Verilator requires a custom C++ wrapper (`verilator.cpp`) because it is a compiled simulator. It uses a `while` loop to manually advance time and trigger VPI callbacks via `VerilatedVpi::callCbs()` [src/cocotb/share/lib/verilator/verilator.cpp:151-208]().

Sources: [src/cocotb/share/lib/gpi/vhpi/VhpiCbHdl.cpp:175-207](), [src/cocotb/share/lib/verilator/verilator.cpp:46-58]()

## Initialization and Environment Variables

GPI initialization is controlled by environment variables that determine which libraries are loaded into the simulator's process space.

*   **`GPI_USERS`**: A ``;``-separated list of libraries to load after GPI is initialized. Usually includes `libpython` and the PyGPI entry point [docs/source/library_reference_c.rst:15-40]().
*   **`GPI_EXTRA`**: A comma-separated list of extra libraries (e.g., `libname.so:entry_func`) loaded prior to elaboration to register system functions [docs/source/library_reference_c.rst:41-63]().

### Data Flow during Initialization
```mermaid
sequenceDiagram
    participant Sim as Simulator
    participant GPI as GpiCommon.cpp
    participant Dyn as dynload.cpp
    participant Py as PyGPI (embed.cpp)

    Sim->>GPI: gpi_register_impl()
    Note over GPI: gpi_load_libs(GPI_EXTRA)
    GPI->>Dyn: utils_dyn_open()
    Note over GPI: gpi_load_users(GPI_USERS)
    GPI->>Py: embed_init_python()
    Py->>Py: Py_Initialize()
    Py->>GPI: gpi_embed_init()
```
Sources: [src/cocotb/share/lib/gpi/GpiCommon.cpp:142-183](), [src/cocotb/share/lib/gpi/GpiCommon.cpp:185-220]()

## Object Type System
GPI normalizes simulator-specific types into a generic set of `gpi_objtype` enums.

| Enum | Value | Description |
|------|-------|-------------|
| `GPI_MODULE` | 2 | Top-levels, instances, blocks [src/cocotb/share/include/gpi.h:199]() |
| `GPI_LOGIC` | 15 | Single bit signals [src/cocotb/share/include/gpi.h:212]() |
| `GPI_LOGIC_ARRAY` | 16 | Vectors/Buses [src/cocotb/share/include/gpi.h:213]() |
| `GPI_INTEGER` | 10 | HDL Integers [src/cocotb/share/include/gpi.h:207]() |
| `GPI_STRUCTURE` | 8 | VHDL Records / SV Structs [src/cocotb/share/include/gpi.h:205]() |

Sources: [src/cocotb/share/include/gpi.h:196-215](), [src/cocotb/share/lib/gpi/GpiCbHdl.cpp:16-44]()

---

# Page: Simulator Support

# Simulator Support

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.codecov.yml](.codecov.yml)
- [.github/generate-envs.py](.github/generate-envs.py)
- [cocotb_build_libs.py](cocotb_build_libs.py)
- [docs/source/building.rst](docs/source/building.rst)
- [docs/source/custom_flows.rst](docs/source/custom_flows.rst)
- [docs/source/extensions.rst](docs/source/extensions.rst)
- [docs/source/install.rst](docs/source/install.rst)
- [docs/source/install_devel.rst](docs/source/install_devel.rst)
- [docs/source/newsfragments/5057.feature.rst](docs/source/newsfragments/5057.feature.rst)
- [docs/source/newsfragments/5114.feature.rst](docs/source/newsfragments/5114.feature.rst)
- [docs/source/newsfragments/5263.change.rst](docs/source/newsfragments/5263.change.rst)
- [docs/source/newsfragments/5516.change.rst](docs/source/newsfragments/5516.change.rst)
- [docs/source/newsfragments/5516.removal.1.rst](docs/source/newsfragments/5516.removal.1.rst)
- [docs/source/newsfragments/5516.removal.rst](docs/source/newsfragments/5516.removal.rst)
- [docs/source/platform_support.rst](docs/source/platform_support.rst)
- [docs/source/simulator_support.rst](docs/source/simulator_support.rst)
- [src/cocotb/share/lib/gpi/fli/FliObjHdl.cpp](src/cocotb/share/lib/gpi/fli/FliObjHdl.cpp)
- [src/cocotb/share/lib/gpi/vpi/VpiObj.cpp](src/cocotb/share/lib/gpi/vpi/VpiObj.cpp)
- [src/cocotb/share/lib/verilator/verilator.cpp](src/cocotb/share/lib/verilator/verilator.cpp)
- [src/cocotb_tools/config.py](src/cocotb_tools/config.py)
- [src/cocotb_tools/runner.py](src/cocotb_tools/runner.py)
- [src/cocotb_tools/sim_versions.py](src/cocotb_tools/sim_versions.py)
- [tests/designs/vhdl_configurations/testbench.sv](tests/designs/vhdl_configurations/testbench.sv)
- [tests/designs/vhdl_configurations/testbench.vhd](tests/designs/vhdl_configurations/testbench.vhd)
- [tests/test_cases/test_configuration/test_configurations.py](tests/test_cases/test_configuration/test_configurations.py)
- [tests/test_cases/test_integers/Makefile](tests/test_cases/test_integers/Makefile)
- [tests/test_cases/test_integers/integer_tests.py](tests/test_cases/test_integers/integer_tests.py)
- [tests/test_cases/test_integers/integers.sv](tests/test_cases/test_integers/integers.sv)
- [tests/test_cases/test_integers/integers.vhdl](tests/test_cases/test_integers/integers.vhdl)
- [tests/test_cases/test_integers/test_integers.py](tests/test_cases/test_integers/test_integers.py)

</details>



This page lists the simulators that cocotb can be used with and documents specifics, configurations, limitations, and simulator-specific behavior differences. In general, cocotb can be used with any simulator supporting industry-standard VPI, VHPI, or FLI interfaces [docs/source/simulator_support.rst:7-11]().

## Simulator Interface Architecture

cocotb interfaces with HDL simulators using a layered approach. The Python testbench communicates with the cocotb core, which uses the **Generic Programming Interface (GPI)** to abstract simulator-specific implementations [docs/source/simulator_support.rst:10-11]().

### Data Flow and Layer Interaction

The following diagram illustrates the relationship between code entities across the stack, specifically mapping Python entry points to C++ implementation libraries.

**System Entity Mapping**
```mermaid
graph TD
    subgraph "Python Space (cocotb.simulator)"
        PY_INIT["initialize()"]
    end

    subgraph "Bridge Space (PyGPI)"
        LIB_PY["libpython"]
        PYGPI_EP["pygpi_entry_point"]
    end

    subgraph "C++ Abstraction (GPI)"
        GPI_LIB["libgpi.so/dll"]
        GPI_VPI["libcocotbvpi_..."]
        GPI_VHPI["libcocotbvhpi_..."]
        GPI_FLI["libcocotbfli_..."]
    end

    subgraph "Simulator Space"
        SIM_VPI["VPI (Verilog)"]
        SIM_VHPI["VHPI (VHDL)"]
        SIM_FLI["FLI (VHDL)"]
    end

    PY_INIT --> PYGPI_EP
    PYGPI_EP --> LIB_PY
    LIB_PY --> GPI_LIB
    GPI_LIB --> GPI_VPI & GPI_VHPI & GPI_FLI
    GPI_VPI --> SIM_VPI
    GPI_VHPI --> SIM_VHPI
    GPI_FLI --> SIM_FLI
```
Sources: [src/cocotb_tools/config.py:112-115](), [src/cocotb_tools/config.py:118-172](), [cocotb_build_libs.py:210-222]()

## Supported Simulators

The following simulators are actively supported and tested in the cocotb CI environment [.github/generate-envs.py:39-218]().

| Simulator | `SIM` Variable | Primary Language | Interfaces | Min. Version |
| :--- | :--- | :--- | :--- | :--- |
| **Icarus Verilog** | `icarus` | Verilog | VPI | 11.0 [docs/source/simulator_support.rst:24]() |
| **Verilator** | `verilator` | Verilog | VPI | 5.036 [docs/source/simulator_support.rst:76]() |
| **GHDL** | `ghdl` | VHDL | VPI | 2.0 [docs/source/simulator_support.rst:126]() |
| **NVC** | `nvc` | VHDL | VHPI | 1.19.3 [.github/generate-envs.py:152]() |
| **Questa** | `questa` | Mixed | VPI, VHPI, FLI | - |
| **VCS** | `vcs` | Verilog | VPI | - |
| **Riviera-PRO** | `riviera` | Mixed | VPI, VHPI | - |
| **Active-HDL** | `activehdl` | Mixed | VPI, VHPI | - |
| **Xcelium** | `xcelium` | Mixed | VPI, VHPI | - |

Sources: [.github/generate-envs.py:39-218](), [docs/source/simulator_support.rst:17-193]()

## Simulator-Specific Behavior and Configurations

### Icarus Verilog
- **Interface**: Uses VPI.
- **Waveforms**: Supports FST and VCD. Set `WAVES=1` to enable FST tracing [docs/source/simulator_support.rst:51-53]().
- **Custom Flow**: Use `-m $(cocotb-config --lib-name vpi icarus)` with the `vvp` executable [docs/source/custom_flows.rst:29]().

### Verilator
- **Interface**: Uses VPI via a custom C++ wrapper [src/cocotb/share/lib/verilator/verilator.cpp:11-13]().
- **Inertial Writes**: Re-implemented in version 2.0 for better performance [docs/source/simulator_support.rst:102-103]().
- **Evaluator Loop**: Verilator requires a manual evaluation loop to process events and callbacks [src/cocotb/share/lib/verilator/verilator.cpp:151-166]().

**Verilator Execution Loop Implementation**
```mermaid
flowchart TD
    START["main() Entry"] --> INIT["vlog_startup_routines_bootstrap()"]
    INIT --> LOOP{"While !gotFinish()"}
    LOOP --> EVAL["top->eval_step()"]
    EVAL --> VPI_INERTIAL["VerilatedVpi::doInertialPuts()"]
    VPI_INERTIAL --> SETTLE["settle_value_callbacks()"]
    SETTLE --> CB_RW["Call cbReadWriteSynch"]
    CB_RW --> CB_RO["Call cbReadOnlySynch"]
    CB_RO --> TIME["Advance main_time"]
    TIME --> CB_NEXT["Call cbNextSimTime"]
    CB_NEXT --> LOOP
```
Sources: [src/cocotb/share/lib/verilator/verilator.cpp:78-215]()

### Siemens Questa / ModelSim
- **VHDL Support**: Supports both FLI (default) and VHPI [docs/source/building.rst:63-68]().
- **Mixed Language**: To load a second interface, use `GPI_EXTRA`. For example, if `TOPLEVEL_LANG=vhdl`, use `GPI_EXTRA` to load the VPI library for Verilog modules [docs/source/custom_flows.rst:125-127]().

### GHDL
- **Interface**: Uses VPI despite being a VHDL-only simulator [docs/source/simulator_support.rst:322-376]().
- **Execution**: Run with `--vpi=$(cocotb-config --lib-name-path vpi ghdl)` [docs/source/custom_flows.rst:170]().

### NVC
- **Interface**: Uses VHPI [docs/source/custom_flows.rst:178]().
- **Version**: Requires 1.19.3+ for full stability [.github/generate-envs.py:152]().

## Configuration Variables

| Variable | Type | Description |
| :--- | :--- | :--- |
| `TOPLEVEL_LANG` | Make | `verilog` or `vhdl`. Determines initial GPI entry point [docs/source/building.rst:57-61](). |
| `VHDL_GPI_INTERFACE` | Make | Explicitly set `vpi`, `vhpi`, or `fli` for VHDL [docs/source/building.rst:63-68](). |
| `GPI_EXTRA` | Env | Comma-separated list of extra GPI libraries to load [src/cocotb_tools/config.py:97](). |
| `COCOTB_TRUST_INERTIAL_WRITES` | Env | Trust simulator's inertial write mechanism rather than using scheduler mocks [src/cocotb_tools/config.py:91-92](). |

Sources: [docs/source/building.rst:38-154](), [src/cocotb_tools/config.py:59-107]()

## Limitations and Workarounds

1. **VCS VHPI**: cocotb currently only supports VPI for Synopsys VCS; VHDL designs are not supported via VHPI [docs/source/simulator_support.rst:198]().
2. **Active-HDL Compatibility**: Versions 10.4a and 10.5a have known incompatibilities with cocotb's interface requirements [docs/source/simulator_support.rst:194-217]().
3. **Verilator Timing**: Verilator 5.0+ is required for timing-based testbenches (using `Timer` or `ReadOnly` triggers) [docs/source/simulator_support.rst:76]().
4. **Xcelium VHDL**: Designs with VHDL toplevels require the `-NEW_VHPI_PROPAGATE_DELAY` flag in Xcelium [docs/source/custom_flows.rst:161-163]().

Sources: [docs/source/simulator_support.rst:17-452](), [docs/source/custom_flows.rst:138-163]()

---

# Page: Building and Running Tests

# Building and Running Tests

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Makefile](Makefile)
- [cocotb_build_libs.py](cocotb_build_libs.py)
- [docs/source/building.rst](docs/source/building.rst)
- [docs/source/custom_flows.rst](docs/source/custom_flows.rst)
- [docs/source/diagrams/svg/counter.svg](docs/source/diagrams/svg/counter.svg)
- [docs/source/diagrams/xml/counter.drawio](docs/source/diagrams/xml/counter.drawio)
- [docs/source/first_steps.rst](docs/source/first_steps.rst)
- [docs/source/newsfragments/5516.change.rst](docs/source/newsfragments/5516.change.rst)
- [docs/source/newsfragments/5516.removal.1.rst](docs/source/newsfragments/5516.removal.1.rst)
- [docs/source/newsfragments/5516.removal.rst](docs/source/newsfragments/5516.removal.rst)
- [docs/source/runner.rst](docs/source/runner.rst)
- [docs/source/simulator_support.rst](docs/source/simulator_support.rst)
- [examples/Makefile](examples/Makefile)
- [src/cocotb_tools/check_results.py](src/cocotb_tools/check_results.py)
- [src/cocotb_tools/combine_results.py](src/cocotb_tools/combine_results.py)
- [src/cocotb_tools/config.py](src/cocotb_tools/config.py)
- [src/cocotb_tools/makefiles/Makefile.inc](src/cocotb_tools/makefiles/Makefile.inc)
- [src/cocotb_tools/makefiles/simulators/Makefile.activehdl](src/cocotb_tools/makefiles/simulators/Makefile.activehdl)
- [src/cocotb_tools/makefiles/simulators/Makefile.cvc](src/cocotb_tools/makefiles/simulators/Makefile.cvc)
- [src/cocotb_tools/makefiles/simulators/Makefile.ghdl](src/cocotb_tools/makefiles/simulators/Makefile.ghdl)
- [src/cocotb_tools/makefiles/simulators/Makefile.icarus](src/cocotb_tools/makefiles/simulators/Makefile.icarus)
- [src/cocotb_tools/makefiles/simulators/Makefile.ius](src/cocotb_tools/makefiles/simulators/Makefile.ius)
- [src/cocotb_tools/makefiles/simulators/Makefile.nvc](src/cocotb_tools/makefiles/simulators/Makefile.nvc)
- [src/cocotb_tools/makefiles/simulators/Makefile.questa](src/cocotb_tools/makefiles/simulators/Makefile.questa)
- [src/cocotb_tools/makefiles/simulators/Makefile.riviera](src/cocotb_tools/makefiles/simulators/Makefile.riviera)
- [src/cocotb_tools/makefiles/simulators/Makefile.vcs](src/cocotb_tools/makefiles/simulators/Makefile.vcs)
- [src/cocotb_tools/makefiles/simulators/Makefile.verilator](src/cocotb_tools/makefiles/simulators/Makefile.verilator)
- [src/cocotb_tools/makefiles/simulators/Makefile.xcelium](src/cocotb_tools/makefiles/simulators/Makefile.xcelium)
- [src/cocotb_tools/runner.py](src/cocotb_tools/runner.py)
- [tests/test_cases/test_inertial_writes/Makefile](tests/test_cases/test_inertial_writes/Makefile)

</details>



This page provides an overview of how to build HDL designs and execute cocotb tests. Cocotb offers two primary build system interfaces: the traditional Makefile-based flow and the programmatic Python Runner API. Both approaches ultimately invoke the same simulator commands and test execution mechanisms to link the HDL simulator with the cocotb Python framework.

For detailed information on specific build systems, see [Makefile Build System](#8.1) and [Python Runner](#8.2).

## Build System Overview

Cocotb provides two distinct interfaces for building HDL designs and running tests:

1.  **Makefile System**: Traditional build tool integration using Make variables and simulator-specific Makefiles.
2.  **Python Runner**: Programmatic Python API for building and testing, useful for `pytest` integration and automated CI workflows.

Title: Build Flow Architecture
```mermaid
graph TB
    subgraph "Makefile Flow [docs/source/building.rst]"
        MK_USER["User Makefile"]
        MK_VARS["Set Variables<br/>SIM, TOPLEVEL,<br/>VERILOG_SOURCES, etc."]
        MK_INCLUDE["include Makefile.sim"]
    end
    
    subgraph "Python Runner Flow [src/cocotb_tools/runner.py]"
        PY_IMPORT["from cocotb_tools.runner<br/>import get_runner"]
        PY_RUNNER["runner = get_runner(sim)"]
        PY_BUILD["runner.build(sources=...)"]
        PY_TEST["runner.test(test_module=...)"]
    end
    
    subgraph "Common Execution [src/cocotb_tools/runner.py]"
        COMPILE["HDL Compilation"]
        ENV_SETUP["Environment Setup<br/>COCOTB_TEST_MODULES<br/>COCOTB_RESULTS_FILE"]
        SIM_RUN["Simulator Execution<br/>(vsim/vvp/xrun/etc)"]
        TEST_EXEC["Test Discovery and Execution"]
        RESULTS["Generate results.xml"]
    end
    
    MK_USER --> MK_VARS
    MK_VARS --> MK_INCLUDE
    MK_INCLUDE --> COMPILE
    
    PY_IMPORT --> PY_RUNNER
    PY_RUNNER --> PY_BUILD
    PY_BUILD --> COMPILE
    PY_TEST --> ENV_SETUP
    
    COMPILE --> ENV_SETUP
    ENV_SETUP --> SIM_RUN
    SIM_RUN --> TEST_EXEC
    TEST_EXEC --> RESULTS
```
Sources: [src/cocotb_tools/runner.py:210-250](), [docs/source/building.rst:7-13]()

## HDL Compilation and Elaboration

Both build systems follow a common pattern for HDL compilation. The compilation step produces intermediate files specific to each simulator (e.g., `sim.vvp` for Icarus, or a C++ model for Verilator).

| Simulator | Compilation Command/Output | Elaboration Required |
|-----------|-------------------|---------------------|
| Icarus Verilog | `iverilog` -> `sim.vvp` | No [src/cocotb_tools/makefiles/simulators/Makefile.icarus:50-52]() |
| Verilator | `verilator` -> C++ Executable | No (compiled to executable) [src/cocotb_tools/makefiles/simulators/Makefile.verilator:60-65]() |
| Questa/ModelSim | `vlog`/`vcom` -> Work library | Yes (`vopt`) [docs/source/custom_flows.rst:113-137]() |
| Xcelium | `xrun` | Yes (often single-step) [docs/source/custom_flows.rst:140-163]() |
| VCS | `vcs` -> `simv` | Yes [src/cocotb_tools/makefiles/simulators/Makefile.vcs:49-54]() |
| GHDL | `ghdl -a` | No [docs/source/custom_flows.rst:165-171]() |
| NVC | `nvc -a` | Yes (`--elaborate`) [docs/source/custom_flows.rst:173-183]() |

Sources: [src/cocotb_tools/runner.py:210-235](), [docs/source/custom_flows.rst:24-190]()

## Test Execution and Result Reporting

Once HDL compilation completes, both build systems execute tests using the same underlying mechanism. The simulator loads cocotb's GPI libraries (VPI, VHPI, or FLI) which initialize the Python interpreter and execute the test modules.

Title: Bridging Python to Simulator Space
```mermaid
sequenceDiagram
    participant Runner as "Runner/Makefile [src/cocotb_tools/runner.py]"
    participant Env as "OS Environment [src/cocotb_tools/config.py]"
    participant Sim as "HDL Simulator [src/cocotb_tools/runner.py]"
    participant GPI as "libgpi [cocotb_build_libs.py]"
    participant PyGPI as "PyGPI Bridge [src/cocotb_tools/config.py]"
    
    Runner->>Env: Set COCOTB_TEST_MODULES
    Runner->>Env: Set GPI_USERS (libpython path)
    Runner->>Sim: Launch Process
    Sim->>GPI: Load Simulator Interface (VPI/VHPI/FLI)
    GPI->>PyGPI: pygpi_entry_point()
    PyGPI->>Runner: Execute @cocotb.test
    Runner->>Runner: Generate results.xml
```
Sources: [src/cocotb_tools/config.py:112-115](), [src/cocotb_tools/makefiles/Makefile.inc:106-122](), [src/cocotb_tools/runner.py:467-495]()

## Configuration Through Environment Variables

Cocotb is heavily configured via environment variables. These can be set manually in a shell, via a `Makefile`, or programmatically in the `Runner`.

**Essential Environment Variables**
*   `COCOTB_TEST_MODULES`: Comma-separated list of Python modules to search for tests [src/cocotb_tools/config.py:76-76]().
*   `COCOTB_TOPLEVEL`: The instance in the HDL hierarchy to use as the DUT [src/cocotb_tools/config.py:63-63]().
*   `TOPLEVEL_LANG`: The language of the toplevel (`verilog` or `vhdl`) [docs/source/building.rst:57-62]().
*   `COCOTB_RESULTS_FILE`: The filename for xUnit XML results (default: `results.xml`) [src/cocotb_tools/config.py:79-79]().

**Simulator Control Variables**
*   `GUI`: Set to `1` to enable simulator GUI mode [docs/source/building.rst:38-41]().
*   `WAVES`: Set to `1` to enable wave traces [docs/source/building.rst:52-55]().
*   `COCOTB_RANDOM_SEED`: Seed for the internal random number generator [src/cocotb_tools/config.py:64-64]().

Sources: [src/cocotb_tools/config.py:57-109](), [docs/source/building.rst:38-154]()

## The `cocotb-config` Utility

The `cocotb-config` script (implemented in `src/cocotb_tools/config.py`) is the central source of truth for locating cocotb assets. It is used by Makefiles and custom build flows to find the correct shared libraries.

*   `--makefiles`: Returns the path to the cocotb Makefile directory [src/cocotb_tools/config.py:185-188]().
*   `--lib-name-path <interface> <simulator>`: Returns the absolute path to a specific interface library (e.g., `libcocotbvpi_icarus.so`) [src/cocotb_tools/config.py:118-172]().
*   `--python-bin`: Returns the path to the Python executable associated with the cocotb installation [src/cocotb_tools/config.py:190-193]().
*   `--libpython`: Locates the `libpython` shared library required by the GPI [src/cocotb_tools/config.py:200-201]().

Sources: [src/cocotb_tools/config.py:118-210]()

## Platform-Specific Build Considerations

Cocotb's C++ libraries (GPI and simulator interfaces) are built using `cocotb_build_libs.py`. The build process varies significantly by platform:

*   **Windows (NT)**: Uses side-by-side (sxs) assembly manifests and application configurations to manage DLL dependencies [cocotb_build_libs.py:53-142](). It supports both `msvc` and `mingw` compilers [cocotb_build_libs.py:211-218]().
*   **Linux/macOS**: Uses standard shared object (`.so`) or dynamic library (`.dylib`) extensions [cocotb_build_libs.py:199-207]().
*   **Inertial Writes**: Some simulators (GHDL, NVC, Verilator) have `COCOTB_TRUST_INERTIAL_WRITES` enabled by default to improve performance [src/cocotb_tools/makefiles/Makefile.inc:141-147]().

Sources: [cocotb_build_libs.py:1-220](), [src/cocotb_tools/makefiles/Makefile.inc:141-147]()

---

# Page: Makefile Build System

# Makefile Build System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Makefile](Makefile)
- [docs/source/diagrams/svg/counter.svg](docs/source/diagrams/svg/counter.svg)
- [docs/source/diagrams/xml/counter.drawio](docs/source/diagrams/xml/counter.drawio)
- [docs/source/first_steps.rst](docs/source/first_steps.rst)
- [docs/source/runner.rst](docs/source/runner.rst)
- [examples/Makefile](examples/Makefile)
- [src/cocotb_tools/check_results.py](src/cocotb_tools/check_results.py)
- [src/cocotb_tools/combine_results.py](src/cocotb_tools/combine_results.py)
- [src/cocotb_tools/makefiles/Makefile.inc](src/cocotb_tools/makefiles/Makefile.inc)
- [src/cocotb_tools/makefiles/Makefile.sim](src/cocotb_tools/makefiles/Makefile.sim)
- [src/cocotb_tools/makefiles/simulators/Makefile.activehdl](src/cocotb_tools/makefiles/simulators/Makefile.activehdl)
- [src/cocotb_tools/makefiles/simulators/Makefile.cvc](src/cocotb_tools/makefiles/simulators/Makefile.cvc)
- [src/cocotb_tools/makefiles/simulators/Makefile.dsim](src/cocotb_tools/makefiles/simulators/Makefile.dsim)
- [src/cocotb_tools/makefiles/simulators/Makefile.ghdl](src/cocotb_tools/makefiles/simulators/Makefile.ghdl)
- [src/cocotb_tools/makefiles/simulators/Makefile.icarus](src/cocotb_tools/makefiles/simulators/Makefile.icarus)
- [src/cocotb_tools/makefiles/simulators/Makefile.ius](src/cocotb_tools/makefiles/simulators/Makefile.ius)
- [src/cocotb_tools/makefiles/simulators/Makefile.modelsim](src/cocotb_tools/makefiles/simulators/Makefile.modelsim)
- [src/cocotb_tools/makefiles/simulators/Makefile.nvc](src/cocotb_tools/makefiles/simulators/Makefile.nvc)
- [src/cocotb_tools/makefiles/simulators/Makefile.questa](src/cocotb_tools/makefiles/simulators/Makefile.questa)
- [src/cocotb_tools/makefiles/simulators/Makefile.questa-compat](src/cocotb_tools/makefiles/simulators/Makefile.questa-compat)
- [src/cocotb_tools/makefiles/simulators/Makefile.questa-qisqrun](src/cocotb_tools/makefiles/simulators/Makefile.questa-qisqrun)
- [src/cocotb_tools/makefiles/simulators/Makefile.riviera](src/cocotb_tools/makefiles/simulators/Makefile.riviera)
- [src/cocotb_tools/makefiles/simulators/Makefile.vcs](src/cocotb_tools/makefiles/simulators/Makefile.vcs)
- [src/cocotb_tools/makefiles/simulators/Makefile.verilator](src/cocotb_tools/makefiles/simulators/Makefile.verilator)
- [src/cocotb_tools/makefiles/simulators/Makefile.xcelium](src/cocotb_tools/makefiles/simulators/Makefile.xcelium)
- [tests/test_cases/test_inertial_writes/Makefile](tests/test_cases/test_inertial_writes/Makefile)

</details>



## Purpose and Scope

The Makefile Build System is the traditional method for compiling HDL designs and executing cocotb tests using GNU Make. This system provides a declarative interface where users define simulation parameters through Makefile variables and invoke standard make targets to build and run tests. The Makefile system automatically handles simulator-specific compilation commands, library paths, and environment setup.

This document covers the Makefile-based workflow, including Makefile structure, variables, targets, and simulator integration. For the programmatic Python-based alternative, see [Python Runner](#8.2). For runtime configuration and environment variables that apply to both build systems, see [Test Execution and Configuration](#8.3).

## Makefile Architecture

The cocotb Makefile system uses a hierarchical include structure where user Makefiles include cocotb-provided makefiles that contain simulator-agnostic and simulator-specific build logic.

### Makefile Inclusion Hierarchy

```mermaid
graph TB
    UserMakefile["User Makefile"]
    SharedMakefile["Makefile.sim"]
    IncMakefile["Makefile.inc"]
    SimMakefile["Makefile.{simulator}<br/>(Makefile.icarus,<br/>Makefile.verilator, etc.)"]
    DepMakefile["Makefile.deprecations"]
    
    UserMakefile -->|"include $(shell cocotb-config --makefiles)/Makefile.sim"| SharedMakefile
    SharedMakefile -->|"include"| IncMakefile
    IncMakefile -->|"include"| DepMakefile
    SharedMakefile -->|"include Makefile.$(SIM)"| SimMakefile
    
    UserMakefile -.->|"defines"| Variables["SIM<br/>TOPLEVEL<br/>VERILOG_SOURCES<br/>VHDL_SOURCES<br/>COCOTB_TEST_MODULES"]
    SimMakefile -.->|"uses"| Variables
    SimMakefile -->|"defines"| Targets["build target<br/>sim target<br/>clean target"]
```

**Sources:**
- [src/cocotb_tools/makefiles/Makefile.inc:33-35]()
- [src/cocotb_tools/makefiles/simulators/Makefile.icarus:1-10]()

### Directory Structure

The cocotb Makefile system is located in the `cocotb_tools/makefiles` directory. The `cocotb-config --makefiles` command returns this path [Makefile:37-37]().

```mermaid
graph TB
    subgraph "cocotb_tools/makefiles/"
        SimFile["Makefile.sim"]
        IncFile["Makefile.inc"]
        DepFile["Makefile.deprecations"]
        subgraph "simulators/"
            IcarusFile["Makefile.icarus"]
            VerilatorFile["Makefile.verilator"]
            VCSFile["Makefile.vcs"]
            GHDLFile["Makefile.ghdl"]
            QuestaFile["Makefile.questa"]
            NVCFile["Makefile.nvc"]
            OtherSims["..."]
        end
    end
    
    SimFile --> IncFile
    IncFile --> DepFile
    SimFile --> IcarusFile
    SimFile --> VerilatorFile
```

**Sources:**
- [Makefile:37-38]()
- [src/cocotb_tools/makefiles/Makefile.inc:33-35]()

## Core Makefile Variables

The build system relies on variables to configure the simulation environment and tool behavior.

### Primary Configuration Variables

| Variable | Purpose | Implementation Detail |
|----------|---------|-----------------------|
| `SIM` | Target simulator | Used to include `Makefile.$(SIM)` [Makefile:38-38]() |
| `TOPLEVEL` | HDL top-level module | Deprecated in favor of `COCOTB_TOPLEVEL` [src/cocotb_tools/makefiles/Makefile.inc:157-157]() |
| `TOPLEVEL_LANG` | Language of the top-level | Auto-detected if possible [src/cocotb_tools/makefiles/Makefile.inc:81-93]() |
| `VERILOG_SOURCES` | Verilog source files | Passed to `iverilog`, `vcs`, etc. [src/cocotb_tools/makefiles/simulators/Makefile.icarus:50-52]() |
| `VHDL_SOURCES` | VHDL source files | Passed to `ghdl`, `nvc`, etc. [src/cocotb_tools/makefiles/simulators/Makefile.ghdl:72-76]() |
| `COCOTB_TEST_MODULES`| Python test modules | Passed as env var to simulator [src/cocotb_tools/makefiles/Makefile.inc:154-154]() |
| `SIM_BUILD` | Output directory | Defaults to `sim_build` [src/cocotb_tools/makefiles/Makefile.inc:63-63]() |

### Time and Precision

The system uses `COCOTB_HDL_TIMEUNIT` and `COCOTB_HDL_TIMEPRECISION` to set simulator timescales [src/cocotb_tools/makefiles/Makefile.inc:67-68]().
- **Icarus:** Writes a `+timescale+` directive to a command file [src/cocotb_tools/makefiles/simulators/Makefile.icarus:51-51]().
- **Verilator:** Passed via `--timescale` flag [src/cocotb_tools/makefiles/simulators/Makefile.verilator:49-49]().
- **GHDL:** Mcode backend supports `--time-resolution` [src/cocotb_tools/makefiles/simulators/Makefile.ghdl:41-67]().

**Sources:**
- [src/cocotb_tools/makefiles/Makefile.inc:63-93]()
- [src/cocotb_tools/makefiles/simulators/Makefile.icarus:51-51]()

## Build Flow and Make Targets

The build process is split into an **Analysis/Compilation** phase and an **Execution** phase.

### Execution Flow

```mermaid
graph TD
    MakeSim["'make sim'"] --> RmResults["_rm_results<br/>(Delete results.xml)"]
    RmResults --> Regression["regression target"]
    Regression --> ResultsTarget["$(COCOTB_RESULTS_FILE)"]
    
    ResultsTarget --> Compile["Compilation Phase<br/>(e.g. iverilog -o sim.vvp)"]
    Compile --> Run["Execution Phase<br/>(e.g. vvp -m libcocotbvpi)"]
    
    Run --> Check["check_results<br/>(cocotb_tools.check_results)"]
```

1. **Clean/Setup:** The `sim` target first removes old results via `_rm_results` [src/cocotb_tools/makefiles/Makefile.inc:15-17]().
2. **Compilation:** Each simulator Makefile defines how to build the simulation executable (e.g., `sim.vvp` for Icarus [src/cocotb_tools/makefiles/simulators/Makefile.icarus:50-52]() or `Vtop` for Verilator [src/cocotb_tools/makefiles/simulators/Makefile.verilator:64-65]()).
3. **Environment Setup:** The `COCOTB_ENV` variable aggregates environment variables like `TOPLEVEL_LANG`, `COCOTB_RANDOM_SEED`, and `GPI_LOG_LEVEL` to be passed to the simulator process [src/cocotb_tools/makefiles/Makefile.inc:153-164]().
4. **Execution:** The simulator is launched, loading the appropriate GPI entry point library (VPI/VHPI/FLI) [src/cocotb_tools/makefiles/simulators/Makefile.icarus:68-68]().
5. **Validation:** After simulation, `check_results` is called to verify the XML output [src/cocotb_tools/makefiles/Makefile.inc:54-56]().

**Sources:**
- [src/cocotb_tools/makefiles/Makefile.inc:15-17]()
- [src/cocotb_tools/makefiles/Makefile.inc:153-164]()
- [src/cocotb_tools/makefiles/simulators/Makefile.icarus:64-70]()

## Result Combination Utilities

For large regressions involving multiple Makefile invocations, cocotb provides utilities to aggregate results.

### `combine_results.py`
This script searches directories for JUnit XML files (matching `results.*\.xml` by default) and merges them into a single `combined_results.xml` [src/cocotb_tools/combine_results.py:5-64]().

- **Testsuite Extension:** If a testsuite name already exists in the combined file, the script extends it with new testcases [src/cocotb_tools/combine_results.py:102-108]().
- **Failure Reporting:** It iterates through all testcases and prints a summary of failures including the file and line number [src/cocotb_tools/combine_results.py:122-151]().

### Regression Management
The top-level `Makefile` in the cocotb repository demonstrates how to run regressions across `examples` and `tests` directories and then combine the results [Makefile:20-35]().

```makefile
test:
	$(MAKE) do_tests; ret=$$?; python -m cocotb_tools.combine_results --repo-root $(REPO_ROOT) && exit $$ret
```

**Sources:**
- [src/cocotb_tools/combine_results.py:83-156]()
- [Makefile:33-35]()

## Simulator-Specific Implementations

### Verilator
Verilator requires a C++ wrapper. Cocotb provides `verilator.cpp` [src/cocotb_tools/makefiles/simulators/Makefile.verilator:58-58]().
- **Compilation:** Uses `verilator -cc --exe` to generate a Makefile, then runs that Makefile to build the binary `Vtop` [src/cocotb_tools/makefiles/simulators/Makefile.verilator:60-65]().
- **Library Linking:** Links against `lcocotbvpi_verilator` [src/cocotb_tools/makefiles/simulators/Makefile.verilator:52-52]().

### Icarus Verilog
- **Compilation:** Compiles sources into a `.vvp` file [src/cocotb_tools/makefiles/simulators/Makefile.icarus:50-52]().
- **Waveforms:** If `WAVES=1`, it generates a Verilog wrapper `cocotb_iverilog_dump.v` to call `$dumpfile` and `$dumpvars` [src/cocotb_tools/makefiles/simulators/Makefile.icarus:54-60]().

### Riviera-PRO
- **TCL Scripting:** Dynamically generates `runsim.tcl` to handle library mapping (`amap`), compilation (`alog`/`acom`), and simulation start (`asim`) [src/cocotb_tools/makefiles/simulators/Makefile.riviera:93-134]().
- **Mixed Language:** Handles `GPI_EXTRA` to load both VPI and VHPI if both Verilog and VHDL sources are present [src/cocotb_tools/makefiles/simulators/Makefile.riviera:68-83]().

**Sources:**
- [src/cocotb_tools/makefiles/simulators/Makefile.verilator:51-65]()
- [src/cocotb_tools/makefiles/simulators/Makefile.icarus:54-60]()
- [src/cocotb_tools/makefiles/simulators/Makefile.riviera:93-134]()

---

# Page: Python Runner

# Python Runner

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cocotb_build_libs.py](cocotb_build_libs.py)
- [docs/source/building.rst](docs/source/building.rst)
- [docs/source/custom_flows.rst](docs/source/custom_flows.rst)
- [docs/source/diagrams/svg/pytest_plugin_overview.svg](docs/source/diagrams/svg/pytest_plugin_overview.svg)
- [docs/source/diagrams/xml/pytest_plugin_overview.xml](docs/source/diagrams/xml/pytest_plugin_overview.xml)
- [docs/source/newsfragments/5395.removal.rst](docs/source/newsfragments/5395.removal.rst)
- [docs/source/newsfragments/5516.change.rst](docs/source/newsfragments/5516.change.rst)
- [docs/source/newsfragments/5516.removal.1.rst](docs/source/newsfragments/5516.removal.1.rst)
- [docs/source/newsfragments/5516.removal.rst](docs/source/newsfragments/5516.removal.rst)
- [docs/source/pytest.rst](docs/source/pytest.rst)
- [docs/source/simulator_support.rst](docs/source/simulator_support.rst)
- [docs/source/upgrade-2.0.rst](docs/source/upgrade-2.0.rst)
- [examples/adder/tests/test_adder.py](examples/adder/tests/test_adder.py)
- [examples/matrix_multiplier/tests/test_matrix_multiplier.py](examples/matrix_multiplier/tests/test_matrix_multiplier.py)
- [examples/mixed_language/tests/test_mixed_language.py](examples/mixed_language/tests/test_mixed_language.py)
- [src/cocotb/_test_manager.py](src/cocotb/_test_manager.py)
- [src/cocotb/result.py](src/cocotb/result.py)
- [src/cocotb_tools/config.py](src/cocotb_tools/config.py)
- [src/cocotb_tools/pytest/_compat.py](src/cocotb_tools/pytest/_compat.py)
- [src/cocotb_tools/pytest/_controller.py](src/cocotb_tools/pytest/_controller.py)
- [src/cocotb_tools/pytest/_fixture.py](src/cocotb_tools/pytest/_fixture.py)
- [src/cocotb_tools/pytest/_regression.py](src/cocotb_tools/pytest/_regression.py)
- [src/cocotb_tools/pytest/_test.py](src/cocotb_tools/pytest/_test.py)
- [src/cocotb_tools/pytest/hdl.py](src/cocotb_tools/pytest/hdl.py)
- [src/cocotb_tools/pytest/mark.py](src/cocotb_tools/pytest/mark.py)
- [src/cocotb_tools/pytest/plugin.py](src/cocotb_tools/pytest/plugin.py)
- [src/cocotb_tools/runner.py](src/cocotb_tools/runner.py)
- [tests/pytest/test_cocotb.py](tests/pytest/test_cocotb.py)
- [tests/pytest/test_parallel_cocotb.py](tests/pytest/test_parallel_cocotb.py)
- [tests/pytest/test_runner.py](tests/pytest/test_runner.py)
- [tests/pytest/test_vhdl_libraries_multiple.py](tests/pytest/test_vhdl_libraries_multiple.py)
- [tests/pytest_plugin/conftest.py](tests/pytest_plugin/conftest.py)

</details>



The Python Runner provides a programmatic API for building HDL designs and executing cocotb tests. It serves as an alternative to the traditional Makefile-based build system (see [Makefile Build System](#8.1)), offering more flexibility for integration with modern Python tooling, particularly pytest.

The Python Runner allows users to write Python scripts or pytest test functions that invoke simulator builds and test execution programmatically. This approach is especially useful for complex test scenarios, parametric testing, and CI/CD pipelines that prefer Python-based configuration over Makefiles.

For information about runtime configuration and environment variables used during test execution, see [Test Execution and Configuration](#8.3).

## Overview

The Python Runner is implemented in [src/cocotb_tools/runner.py](). Users interact with the system through the `get_runner()` function, which returns a simulator-specific `Runner` instance. This instance provides two primary methods:

- **`build()`**: Compiles HDL sources into a simulation binary [src/cocotb_tools/runner.py:217-333]()
- **`test()`**: Executes cocotb tests using the compiled design [src/cocotb_tools/runner.py:335-397]()

**Runner API Workflow**

```mermaid
sequenceDiagram
    participant User as "User Script/pytest"
    participant Factory as "get_runner()"
    participant Runner as "Runner Instance"
    participant Compiler as "HDL Compiler"
    participant Simulator as "Simulator Process"
    participant Cocotb as "cocotb Framework"
    
    User->>Factory: "get_runner('icarus')"
    Factory->>Runner: "Create Icarus() instance"
    Factory-->>User: "Return runner"
    
    User->>Runner: "runner.build(sources, ...)"
    Runner->>Runner: "_check_hdl_toplevel_lang()"
    Runner->>Runner: "_build_command()"
    Runner->>Compiler: "Execute iverilog/vlog/ghdl..."
    Compiler-->>Runner: "Build complete"
    Runner-->>User: "Build done"
    
    User->>Runner: "runner.test(test_module, ...)"
    Runner->>Runner: "_set_env()"
    Runner->>Runner: "_test_command()"
    Runner->>Simulator: "Execute vvp/vsim/ghdl..."
    Simulator->>Cocotb: "Load VPI/VHPI/FLI libs"
    Cocotb->>Cocotb: "Run tests"
    Cocotb-->>Simulator: "Generate results.xml"
    Simulator-->>Runner: "Exit with status"
    Runner->>Runner: "Check results.xml"
    Runner-->>User: "Return results path"
```

Sources: [src/cocotb_tools/runner.py:121-547]()

## Basic Usage

### Standalone Python Script

A minimal example demonstrating the Python Runner API:

```python
from cocotb_tools.runner import get_runner

# Get simulator-specific runner
runner = get_runner("icarus")

# Build the design
runner.build(
    sources=["rtl/dut.v"],
    hdl_toplevel="dut",
    build_dir="sim_build"
)

# Run tests
runner.test(
    hdl_toplevel="dut",
    test_module="test_dut"
)
```

The `build()` and `test()` methods can be called independently, allowing users to separate compilation from test execution. This is useful for running multiple test configurations against a single build.

Sources: [tests/pytest/test_cocotb.py:70-88](), [tests/pytest/test_runner.py:58-103]()

### Integration with pytest

The Python Runner integrates seamlessly with pytest, automatically detecting when running under pytest and adjusting behavior accordingly:

```python
import pytest
from cocotb_tools.runner import get_runner

@pytest.mark.compile
def test_build():
    runner = get_runner("icarus")
    runner.build(
        sources=["rtl/dut.v"],
        hdl_toplevel="dut",
        build_dir="sim_build"
    )

@pytest.mark.parametrize("seed", list(range(4)))
def test_simulation(seed):
    runner = get_runner("icarus")
    runner.test(
        seed=seed,
        hdl_toplevel="dut",
        test_module="test_dut",
        build_dir="sim_build"
    )
```

When running under pytest, the Runner automatically:
- Sets unique test directories based on `PYTEST_CURRENT_TEST` [src/cocotb_tools/runner.py:463-467]()
- Generates unique results XML files per test [src/cocotb_tools/runner.py:483-487]()
- Raises exceptions for test failures to integrate with pytest's reporting [src/cocotb_tools/runner.py:512-522]()
- Suppresses traceback details via `__tracebackhide__` [src/cocotb_tools/runner.py:440]()

Sources: [tests/pytest/test_parallel_cocotb.py:31-63](), [src/cocotb_tools/runner.py:459-522]()

## Runner Class Architecture

**Runner Class Hierarchy**

```mermaid
classDiagram
    class Runner {
        <<abstract>>
        +Dict[str, List[str]] supported_gpi_interfaces
        +build()
        +test()
        #_simulator_in_path()*
        #_build_command()*
        #_test_command()*
        #_get_include_options()*
        #_get_define_options()*
        #_get_parameter_options()*
        #_set_env()
        #_execute()
    }
    
    class Icarus {
        +supported_gpi_interfaces = {"verilog": ["vpi"]}
        +Path sim_file
        +Path iverilog_dump_file
        #_simulator_in_path()
        #_build_command()
        #_test_command()
        #_use_external_viewer()
        #_create_cmd_file()
    }
    
    class Questa {
        +supported_gpi_interfaces = {"verilog": ["vpi"], "vhdl": ["fli", "vhpi"]}
        #_simulator_in_path()
        #_build_command()
        #_build_vhdl_command()
        #_build_verilog_command()
        #_test_command()
    }
    
    class Ghdl {
        +supported_gpi_interfaces = {"vhdl": ["vpi"]}
        #_simulator_in_path()
        #_build_command()
        #_test_command()
        #_is_mcode_backend()
        #_use_external_viewer()
    }
    
    class Verilator {
        +supported_gpi_interfaces = {"verilog": ["vpi"]}
        #_simulator_in_path()
        #_build_command()
        #_test_command()
    }
    
    Runner <|-- Icarus
    Runner <|-- Questa
    Runner <|-- Ghdl
    Runner <|-- Verilator
```

The `Runner` base class [src/cocotb_tools/runner.py:210]() defines the abstract interface that all simulator-specific implementations must provide. Each simulator subclass implements methods for checking simulator availability, building commands, and running tests according to that simulator's specific requirements.

Sources: [src/cocotb_tools/runner.py:121-590]()

### Factory Function

**`get_runner(simulator_name: str) -> Runner`**

The `get_runner()` function is the primary entry point for obtaining a simulator-specific Runner instance. It maps simulator names to their corresponding Runner classes:

| Simulator Name | Runner Class | Supported Languages |
|----------------|--------------|---------------------|
| `"icarus"` | `Icarus` | Verilog only |
| `"verilator"` | `Verilator` | Verilog only |
| `"questa"`, `"modelsim"` | `Questa` | VHDL, Verilog, mixed |
| `"ghdl"` | `Ghdl` | VHDL only |
| `"nvc"` | `Nvc` | VHDL only |
| `"vcs"` | `Vcs` | VHDL, Verilog, mixed |
| `"xcelium"` | `Xcelium` | VHDL, Verilog, mixed |
| `"riviera"` | `Riviera` | VHDL, Verilog, mixed |
| `"activehdl"` | `Activehdl` | VHDL, Verilog, mixed |

The factory function checks that the simulator executable exists in `PATH` during initialization via the `_simulator_in_path()` method [src/cocotb_tools/runner.py:214]().

Sources: [src/cocotb_tools/runner.py:1916-1942]()

## Build Phase

The `build()` method compiles HDL sources into a simulation-ready format. It accepts numerous parameters for controlling the build process.

### Build Method Signature

```python
def build(
    self,
    hdl_library: str = "top",
    verilog_sources: Sequence[PathLike] = [],  # deprecated
    vhdl_sources: Sequence[PathLike] = [],     # deprecated
    sources: Sequence[Union[PathLike, VHDL, Verilog, VerilatorControlFile]] = [],
    includes: Sequence[PathLike] = [],
    defines: Mapping[str, object] = {},
    parameters: Mapping[str, object] = {},
    build_args: Sequence[Union[str, VHDL, Verilog]] = [],
    hdl_toplevel: Optional[str] = None,
    always: bool = False,
    build_dir: PathLike = "sim_build",
    clean: bool = False,
    verbose: bool = False,
    timescale: Optional[Tuple[str, str]] = None,
    waves: bool = False,
    log_file: Optional[PathLike] = None,
) -> None:
```

Sources: [src/cocotb_tools/runner.py:217-333]()

### Source File Handling

The Runner supports language-agnostic source specification through the `sources` parameter with automatic file type detection:

**File Type Detection**

```mermaid
flowchart TD
    Source["Source File"]
    IsTagged{"Is tagged with\nVHDL() or Verilog()?"}
    UseTag["Use tag type"]
    CheckExt{"Check extension"}
    IsVHDL{".vhd or .vhdl?"}
    IsVerilog{".v, .sv,\n.vh, .svh?"}
    SetVHDL["Treat as VHDL"]
    SetVerilog["Treat as Verilog"]
    RaiseError["Raise UnknownFileExtension"]
    
    Source --> IsTagged
    IsTagged -->|Yes| UseTag
    IsTagged -->|No| CheckExt
    CheckExt --> IsVHDL
    CheckExt --> IsVerilog
    IsVHDL -->|Yes| SetVHDL
    IsVHDL -->|No| IsVerilog
    IsVerilog -->|Yes| SetVerilog
    IsVerilog -->|No| RaiseError
```

**Source Tagging Classes**

For files with non-standard extensions, users can explicitly tag sources:

```python
from cocotb_tools.runner import VHDL, Verilog, VerilatorControlFile

runner.build(
    sources=[
        VHDL("my_file.is_actually_vhdl"),
        Verilog("other_file.verilog"),
        VerilatorControlFile("verilator.vlt"),
    ]
)
```

The `VHDL` [src/cocotb_tools/runner.py:178](), `Verilog` [src/cocotb_tools/runner.py:182](), and `VerilatorControlFile` [src/cocotb_tools/runner.py:186]() classes are simple string subclasses that tag files for proper handling by simulator-specific build commands.

Sources: [src/cocotb_tools/runner.py:109-119](), [src/cocotb_tools/runner.py:635-660](), [src/cocotb_tools/runner.py:236-263]()

### Build Arguments

Build arguments can also be language-tagged to apply only when compiling specific languages:

```python
runner.build(
    sources=[...],
    build_args=[
        "-Wall",                    # Applied to all languages
        VHDL("-v93"),              # Applied only to VHDL compilation
        Verilog("+lint=all"),      # Applied only to Verilog compilation
    ]
)
```

This is particularly useful for mixed-language designs where different compilers require different flags.

Sources: [src/cocotb_tools/runner.py:265-267](), [tests/pytest/test_runner.py:123]()

### Build Directory Management

The `build_dir` parameter specifies where build artifacts are stored. The `clean` parameter controls whether this directory is removed before building:

```python
runner.build(
    sources=sources,
    hdl_toplevel="dut",
    build_dir="sim_build/my_config",
    clean=True,  # Remove build_dir before building
    always=True,  # Force rebuild even if sources haven't changed
)
```

The `outdated()` function [src/cocotb_tools/runner.py:592-609]() checks modification times to skip rebuilds when source files haven't changed, unless `always=True`.

Sources: [src/cocotb_tools/runner.py:292-296](), [src/cocotb_tools/runner.py:586-590]()

## Test Phase

The `test()` method executes cocotb tests against a compiled design. It sets up the necessary environment variables, invokes the simulator, and processes results.

### Test Method Signature

```python
def test(
    self,
    test_module: Union[str, Sequence[str]],
    hdl_toplevel: str,
    hdl_toplevel_library: str = "top",
    hdl_toplevel_lang: Optional[str] = None,
    gpi_interfaces: Optional[List[str]] = None,
    testcase: Optional[Union[str, Sequence[str]]] = None,
    seed: Optional[Union[str, int]] = None,
    elab_args: Sequence[str] = [],
    test_args: Sequence[str] = [],
    plusargs: Sequence[str] = [],
    extra_env: Mapping[str, str] = {},
    waves: bool = False,
    gui: bool = False,
    parameters: Optional[Mapping[str, object]] = None,
    build_dir: Optional[PathLike] = None,
    test_dir: Optional[PathLike] = None,
    results_xml: Optional[str] = None,
    pre_cmd: Optional[List[str]] = None,
    verbose: bool = False,
    timescale: Optional[Tuple[str, str]] = None,
    log_file: Optional[PathLike] = None,
    test_filter: Optional[str] = None,
) -> Path:
```

Sources: [src/cocotb_tools/runner.py:335-397]()

### Environment Variable Configuration

**Environment Setup Flow**

```mermaid
flowchart TD
    Start["test() called"]
    SetEnv["_set_env()"]
    CopyOS["Copy os.environ"]
    FindLibPython["Find libpython path"]
    SetCocotbEnv["Set COCOTB_* variables"]
    BuildCmd["_test_command()"]
    Execute["_execute()"]
    
    Start --> SetEnv
    SetEnv --> CopyOS
    CopyOS --> FindLibPython
    FindLibPython --> SetCocotbEnv
    SetCocotbEnv --> BuildCmd
    BuildCmd --> Execute
    
    SetCocotbEnv -.-> EnvVars["LIBPYTHON_LOC\nPYTHONPATH\nPYGPI_PYTHON_BIN\nCOCOTB_TOPLEVEL\nCOCOTB_TEST_MODULES\nTOPLEVEL_LANG\nCOCOTB_TESTCASE\nCOCOTB_TEST_FILTER\nCOCOTB_RANDOM_SEED\nCOCOTB_RESULTS_FILE"]
```

The `_set_env()` method [src/cocotb_tools/runner.py:439]() configures critical environment variables that the cocotb framework requires:

| Environment Variable | Source | Purpose |
|---------------------|--------|---------|
| `LIBPYTHON_LOC` | `find_libpython.find_libpython()` | Path to Python shared library |
| `PYTHONPATH` | `sys.path` | Python module search paths |
| `PYGPI_PYTHON_BIN` | `sys.executable` | Python interpreter executable |
| `COCOTB_TOPLEVEL` | `hdl_toplevel` parameter | Name of HDL top module |
| `COCOTB_TEST_MODULES` | `test_module` parameter | Comma-separated test modules |
| `TOPLEVEL_LANG` | Auto-detected or explicit | Language of top module |
| `COCOTB_TESTCASE` | `testcase` parameter | Specific test(s) to run |
| `COCOTB_TEST_FILTER` | `test_filter` parameter | Regex filter for tests |
| `COCOTB_RANDOM_SEED` | `seed` parameter | Random seed value |
| `COCOTB_RESULTS_FILE` | Auto-generated | Path to results XML |

Sources: [src/cocotb_tools/runner.py:180-200](), [src/cocotb_tools/runner.py:439-494]()

### Results Processing

**Results Handling in Different Contexts**

```mermaid
flowchart TD
    TestComplete["Simulator execution complete"]
    IsPytest{"Running under pytest?"}
    ParseXML["get_results(results_xml_file)"]
    CheckFailed{"Tests failed?"}
    RaiseError["sys.exit(1)"]
    ReturnPath["Return results_xml_file path"]
    
    TestComplete --> IsPytest
    IsPytest -->|Yes| ParseXML
    IsPytest -->|No| ReturnPath
    ParseXML --> CheckFailed
    CheckFailed -->|Yes| RaiseError
    CheckFailed -->|No| ReturnPath
```

When running standalone, `test()` returns the path to the results XML file for user processing. When running under pytest (detected via `PYTEST_CURRENT_TEST` [src/cocotb_tools/runner.py:441]()), it automatically parses the results via `get_results()` [src/cocotb_tools/check_results.py]() and raises exceptions for failures.

Sources: [src/cocotb_tools/runner.py:505-522](), [src/cocotb_tools/runner.py:459-487]()

### GPI Interface Selection

The `gpi_interfaces` parameter controls which Generic Programming Interface libraries are loaded. The first interface in the list is the entry point, and additional interfaces are loaded via `GPI_EXTRA` [src/cocotb_tools/runner.py:427]():

```python
# Use FLI as primary interface, VPI as secondary
runner.test(
    hdl_toplevel="dut",
    test_module="test_dut",
    gpi_interfaces=["fli", "vpi"],  # FLI entry point, VPI extra
)
```

If not specified, defaults to the first interface in `supported_gpi_interfaces` for the simulator.

Sources: [src/cocotb_tools/runner.py:425-430](), [src/cocotb_tools/runner.py:928-937]()

## Simulator-Specific Implementations

Each simulator has unique requirements and capabilities reflected in its Runner implementation.

### Icarus Verilog

The `Icarus` runner [src/cocotb_tools/runner.py:662]() supports Verilog-only designs and has specific requirements:

- **HDL toplevel must be specified** in `build()` (required for `-s` flag) [src/cocotb_tools/runner.py:703]()
- **Waves must be enabled in `build()`** if needed in `test()` (generates dump module) [src/cocotb_tools/runner.py:706]()
- **Does not support `pre_cmd`** in `test()`
- **Uses external viewer** for waveforms (GTKWave/Surfer) [src/cocotb_tools/runner.py:785]()

```python
runner = get_runner("icarus")
runner.build(
    sources=["dut.v"],
    hdl_toplevel="dut",  # Required
    waves=True,          # Required for waveform generation
)
```

The Icarus runner generates a special Verilog module `cocotb_iverilog_dump` [src/cocotb_tools/runner.py:703-718]() that handles FST waveform dumping.

Sources: [src/cocotb_tools/runner.py:662-808](), [src/cocotb_tools/runner.py:703-718]()

### Questa/ModelSim

The `Questa` runner [src/cocotb_tools/runner.py:811]() supports mixed-language designs through multiple GPI interfaces:

```python
runner = get_runner("questa")
runner.build(
    sources=[
        "design.vhdl",
        "testbench.sv",
    ],
    hdl_toplevel="testbench",
)

runner.test(
    hdl_toplevel="testbench",
    hdl_toplevel_lang="verilog",
    gpi_interfaces=["vpi", "vhpi"],  # VPI entry, VHPI for VHDL access
    test_module="test_mixed",
    pre_cmd=["do setup.tcl"],  # Tcl commands executed before simulation
)
```

Questa separates compilation (`vlog`/`vcom`) from simulation (`vsim`), allowing incremental builds via the `-incr` flag [src/cocotb_tools/runner.py:853]().

Sources: [src/cocotb_tools/runner.py:811-939](), [src/cocotb_tools/runner.py:836-872](), [src/cocotb_tools/runner.py:874-939]()

### GHDL

The `Ghdl` runner [src/cocotb_tools/runner.py:942]() is VHDL-only and uses VPI for the GPI interface:

```python
runner = get_runner("ghdl")
runner.build(
    sources=["dut.vhdl"],
    hdl_toplevel="dut",
    build_args=["--std=08"],  # VHDL-2008 standard
)

runner.test(
    hdl_toplevel="dut",
    test_module="test_dut",
)
```

GHDL automatically sets `COCOTB_TRUST_INERTIAL_WRITES=1` [src/cocotb_tools/runner.py:952-955]() unless already defined, due to its inertial delay model.

Sources: [src/cocotb_tools/runner.py:942-1022](), [src/cocotb_tools/runner.py:952-955]()

### Verilator

The `Verilator` runner [src/cocotb_tools/runner.py:1025]() requires special handling due to Verilator's compilation model:

```python
from cocotb_tools.runner import VerilatorControlFile

runner = get_runner("verilator")
runner.build(
    sources=[
        "dut.sv",
        VerilatorControlFile("verilator.vlt"),  # Verilator configuration
    ],
    hdl_toplevel="dut",
    build_args=["--trace-fst"],  # Enable FST waveforms
)
```

Verilator compiles to C++ and then to an executable, making it fundamentally different from event-driven simulators. It uses multi-threading for performance and requires specific timing controls.

Sources: [src/cocotb_tools/runner.py:1025-1316]()

## Advanced Features

### Waveform Viewing

When `gui=True` and the simulator uses an external viewer, the Runner can launch GTKWave or Surfer after simulation [src/cocotb_tools/runner.py:524]():

```python
runner.test(
    hdl_toplevel="dut",
    test_module="test_dut",
    gui=True,  # Launch waveform viewer after simulation
    waves=True,
)
```

The viewer is selected via `COCOTB_WAVEFORM_VIEWER` environment variable, falling back to Surfer then GTKWave [src/cocotb_tools/runner.py:534-539](). This feature only activates when running under pytest.

Sources: [src/cocotb_tools/runner.py:524-544]()

### Parallel Testing

The Runner supports parallel test execution through pytest's `-n` option:

```python
# Compile once
@pytest.mark.compile
def test_build():
    runner = get_runner("icarus")
    runner.build(sources=sources, hdl_toplevel="dut")

# Run tests in parallel
@pytest.mark.parametrize("seed", list(range(4)))
def test_parallel(seed):
    runner = get_runner("icarus")
    runner.test(
        seed=seed,
        hdl_toplevel="dut",
        test_module="test_dut",
        build_dir="sim_build",  # Shared build directory
    )
```

Each parallel test gets a unique `test_dir` and `results_xml` based on `PYTEST_CURRENT_TEST` [src/cocotb_tools/runner.py:463-487](), preventing file conflicts.

Sources: [tests/pytest/test_parallel_cocotb.py:31-63](), [src/cocotb_tools/runner.py:459-487]()

### Multiple VHDL Libraries

Some simulators support building into multiple VHDL libraries:

```python
runner = get_runner("ghdl")

# Build dependencies into their own libraries
for lib_name in ["lib_c", "lib_b", "lib_a"]:
    runner.build(
        hdl_library=lib_name,
        sources=[f"{lib_name}.vhdl"],
        build_dir="sim_build",
    )

# Build and test main design
runner.build(
    hdl_library="top",
    sources=["top.vhdl"],
    hdl_toplevel="top",
    build_dir="sim_build",
)

runner.test(
    hdl_toplevel="top",
    hdl_toplevel_library="top",  # Specify which library contains toplevel
    test_module="test_top",
)
```

Sources: [tests/pytest/test_vhdl_libraries_multiple.py:31-66]()

### Logging and Debugging

Build and test logs can be redirected to files:

```python
runner.build(
    sources=sources,
    hdl_toplevel="dut",
    verbose=True,           # Enable verbose logging
    log_file="build.log",   # Redirect output to file
)

runner.test(
    hdl_toplevel="dut",
    test_module="test_dut",
    verbose=True,
    log_file="test.log",
)
```

The `verbose` parameter increases logging detail, while `log_file` [src/cocotb_tools/runner.py:324]() captures both stdout and stderr from simulator processes.

Sources: [src/cocotb_tools/runner.py:324-326](), [src/cocotb_tools/runner.py:451](), [src/cocotb_tools/runner.py:561-584]()

## Implementation Details

### Path Resolution

All paths are converted to absolute paths to ensure consistent behavior regardless of working directory:

**Path Conversion Functions**

```mermaid
flowchart LR
    PathInput["User-provided path"]
    get_abs_path["get_abs_path()"]
    IsAbsolute{"Is absolute?"}
    Resolve["path.resolve()"]
    MakeAbsolute["Path.cwd() / path"]
    Output["Absolute Path"]
    
    PathInput --> get_abs_path
    get_abs_path --> IsAbsolute
    IsAbsolute -->|Yes| Resolve
    IsAbsolute -->|No| MakeAbsolute
    Resolve --> Output
    MakeAbsolute --> Resolve
```

The `get_abs_path()` [src/cocotb_tools/runner.py:612]() and `get_abs_paths()` functions ensure all file references are absolute, preventing issues when changing directories during execution.

Sources: [src/cocotb_tools/runner.py:612-625]()

### Command Execution

The `_execute()` method [src/cocotb_tools/runner.py:561]() runs simulator commands with proper environment and error handling:

```python
def _execute(self, cmds: Sequence[_Command], cwd: PathLike) -> None:
    for cmd in cmds:
        self.log.info("Running command %s in directory %s", _shlex_join(cmd), cwd)
        subprocess.run(
            cmd, 
            cwd=cwd, 
            env=self.env,      # Configured environment
            check=True,        # Raise on non-zero exit
            stdout=stdout,     # Optional log file
            stderr=stderr
        )
```

The `__tracebackhide__` attribute [src/cocotb_tools/runner.py:440]() suppresses Runner internals from pytest tracebacks, showing only user-relevant errors.

Sources: [src/cocotb_tools/runner.py:561-584]()

### Special Value Formatting

Simulators require different escaping and formatting for values passed as arguments:

| Function | Purpose | Used For |
|----------|---------|----------|
| `_as_tcl_value()` | Escape Tcl special characters | Questa/ModelSim paths and arguments [src/cocotb_tools/runner.py:70]() |
| `as_sv_literal()` | Convert Python values to SystemVerilog literals | Icarus/VCS defines and parameters [src/cocotb_tools/runner.py:116]() |
| `as_vhdl_literal()` | Convert Python values to VHDL literals | GHDL/NVC defines and parameters [src/cocotb_tools/runner.py:135]() |

Sources: [src/cocotb_tools/runner.py:65-145]()

---

# Page: Test Execution and Configuration

# Test Execution and Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cocotb_build_libs.py](cocotb_build_libs.py)
- [docs/source/building.rst](docs/source/building.rst)
- [docs/source/custom_flows.rst](docs/source/custom_flows.rst)
- [docs/source/junit.rst](docs/source/junit.rst)
- [docs/source/junit_reference.rst](docs/source/junit_reference.rst)
- [docs/source/newsfragments/5219.bugfix.rst](docs/source/newsfragments/5219.bugfix.rst)
- [docs/source/newsfragments/5219.change.rst](docs/source/newsfragments/5219.change.rst)
- [docs/source/newsfragments/5219.feature.1.rst](docs/source/newsfragments/5219.feature.1.rst)
- [docs/source/newsfragments/5219.feature.2.rst](docs/source/newsfragments/5219.feature.2.rst)
- [docs/source/newsfragments/5219.feature.rst](docs/source/newsfragments/5219.feature.rst)
- [docs/source/newsfragments/5219.removal.1.rst](docs/source/newsfragments/5219.removal.1.rst)
- [docs/source/newsfragments/5219.removal.rst](docs/source/newsfragments/5219.removal.rst)
- [docs/source/newsfragments/5248.bugfix.rst](docs/source/newsfragments/5248.bugfix.rst)
- [docs/source/newsfragments/5516.change.rst](docs/source/newsfragments/5516.change.rst)
- [docs/source/newsfragments/5516.removal.1.rst](docs/source/newsfragments/5516.removal.1.rst)
- [docs/source/newsfragments/5516.removal.rst](docs/source/newsfragments/5516.removal.rst)
- [docs/source/simulator_support.rst](docs/source/simulator_support.rst)
- [src/cocotb/logging.py](src/cocotb/logging.py)
- [src/cocotb_tools/config.py](src/cocotb_tools/config.py)
- [src/cocotb_tools/runner.py](src/cocotb_tools/runner.py)
- [tests/pytest/test_logging_with_envs.py](tests/pytest/test_logging_with_envs.py)
- [tests/pytest/test_logs.py](tests/pytest/test_logs.py)
- [tests/pytest/test_plusargs.py](tests/pytest/test_plusargs.py)
- [tests/pytest/test_waves.py](tests/pytest/test_waves.py)
- [tests/test_cases/test_cocotb/test_logging.py](tests/test_cases/test_cocotb/test_logging.py)

</details>



This page explains how to configure cocotb test execution through environment variables, the `cocotb-config` utility, and runtime options. These configuration mechanisms control test discovery, filtering, logging, and other runtime behaviors.

## Overview

cocotb test execution is controlled through several configuration mechanisms:

1.  **Environment Variables**: Control test discovery, filtering, logging, and simulator interaction.
2.  **cocotb-config utility**: Query cocotb installation paths and configuration.
3.  **Runtime Options**: Configure waveforms, random seeds, results output, and other execution parameters via the `Runner` API or Makefiles.

These configuration options work with both the Makefile and Python Runner build systems described in sections 8.1 and 8.2.

## Environment Variables

cocotb uses environment variables to configure test execution. These variables control test discovery, filtering, logging, random seeds, and other runtime behaviors.

### Test Discovery and Execution

Test Discovery and Execution Flow

```mermaid
flowchart TB
    Start["Test Execution Begins"]
    LoadEnv["Load Environment Variables"]
    ParseModules["Parse COCOTB_TEST_MODULES"]
    DiscoverTests["Discover Tests in Modules"]
    FilterTestcase["Apply COCOTB_TESTCASE Filter"]
    FilterRegex["Apply COCOTB_TEST_FILTER Regex"]
    ExecuteTests["Execute Filtered Tests"]
    WriteResults["Write COCOTB_RESULTS_FILE"]
    
    Start --> LoadEnv
    LoadEnv --> ParseModules
    ParseModules --> DiscoverTests
    DiscoverTests --> FilterTestcase
    FilterTestcase --> FilterRegex
    FilterRegex --> ExecuteTests
    ExecuteTests --> WriteResults
```

Sources: [src/cocotb_tools/runner.py:413-447](), [src/cocotb_tools/config.py:73-87]()

| Environment Variable | Purpose | Example |
| :--- | :--- | :--- |
| `COCOTB_TEST_MODULES` | Comma-separated list of Python modules containing tests | `test_module1,test_module2` |
| `COCOTB_TESTCASE` | Comma-separated list of specific test names to run (Deprecated) | `test_basic,test_advanced` |
| `COCOTB_TEST_FILTER` | Regular expression used to match test function names | `test_feature.*` |
| `COCOTB_TOPLEVEL` | Instance in the hierarchy to use as the DUT | `my_design` |
| `COCOTB_RESULTS_FILE` | File name for xUnit XML tests results (default `results.xml`) | `results.xml` |
| `COCOTB_MAX_FAILURES` | Maximum number of test failures before aborting | `5` |

The `COCOTB_TEST_MODULES` variable is set automatically by the build systems but can be overridden. Each module listed will be searched for functions decorated with `@cocotb.test`.

Sources: [src/cocotb_tools/config.py:73-87](), [src/cocotb_tools/runner.py:439-446]()

### Random Seed Configuration

| Environment Variable | Purpose | Example |
| :--- | :--- | :--- |
| `COCOTB_RANDOM_SEED` | Random seed, to recreate a previous test stimulus | `12345` |
| `COCOTB_RANDOM_TEST_ORDER` | Enables randomizing the order of tests within each stage | `1` |

The random seed can be set to reproduce test runs. If not provided, cocotb generates a seed automatically.

Sources: [src/cocotb_tools/config.py:64-87](), [src/cocotb_tools/runner.py:448-449]()

### Results and Logging

cocotb's logging system is highly configurable via environment variables and the `cocotb.logging` module.

| Environment Variable | Purpose | Example |
| :--- | :--- | :--- |
| `COCOTB_LOG_LEVEL` | Default logging level for "cocotb" loggers (default INFO) | `DEBUG` |
| `GPI_LOG_LEVEL` | Default logging level for "gpi" loggers (default INFO) | `TRACE` |
| `COCOTB_REDUCED_LOG_FMT` | Display log lines shorter (removes file/line/func) | `1` |
| `COCOTB_LOG_PREFIX` | Set custom log prefix (f-string format) | `[{name}] ` |
| `COCOTB_ANSI_OUTPUT` | Force cocotb to print or not print in color | `1` |

Sources: [src/cocotb/logging.py:145-175](), [src/cocotb_tools/config.py:65-71]()

The `SimLogFormatter` class handles the actual string formatting, including ANSI stripping and multiline indentation.

Sources: [src/cocotb/logging.py:118-129](), [tests/test_cases/test_cocotb/test_logging.py:124-146]()

### Python and GPI Configuration

| Environment Variable | Purpose | Example |
| :--- | :--- | :--- |
| `GPI_EXTRA` | Extra libraries to load as part of GPI initialization | `libextra.so:entry_point` |
| `PYGPI_PYTHON_BIN` | Path to Python binary (set automatically by runner) | `/usr/bin/python3` |
| `PYGPI_USERS` | List of Python callables to start test environment | `pkg.mod:func` |

Sources: [src/cocotb_tools/config.py:96-105](), [docs/source/custom_flows.rst:16-20]()

## cocotb-config Utility

The `cocotb-config` utility provides information about the cocotb installation, including paths to libraries, makefiles, and Python executables.

### cocotb-config Usage

```mermaid
flowchart LR
    User["User/Build System"]
    Config["cocotb_tools.config.main"]
    ShareDir["--share"]
    Makefiles["--makefiles"]
    PythonBin["--python-bin"]
    LibPython["--libpython"]
    LibDir["--lib-dir"]
    
    User -->|Query| Config
    Config --> ShareDir
    Config --> Makefiles
    Config --> PythonBin
    Config --> LibPython
    Config --> LibDir
    
    ShareDir -->|Path| SharePath["cocotb/share"]
    Makefiles -->|Path| MakePath["cocotb_tools/makefiles"]
    PythonBin -->|Path| PyPath["sys.executable"]
    LibPython -->|Path| LibPyPath["libpython path"]
    LibDir -->|Path| LibsPath["cocotb/libs"]
```

Sources: [src/cocotb_tools/config.py:175-212](), [src/cocotb_tools/config.py:32-41]()

### Common cocotb-config Commands

| Command | Purpose |
| :--- | :--- |
| `cocotb-config --share` | Print the path to cocotb's share directory. |
| `cocotb-config --makefiles` | Print the path to cocotb's makefile directory. |
| `cocotb-config --lib-name-path vpi icarus` | Return the absolute path of the VPI library for Icarus. |
| `cocotb-config --help-vars` | Print help about supported environment variables. |

Sources: [src/cocotb_tools/config.py:118-172](), [src/cocotb_tools/config.py:175-212]()

## Waveform and Runtime Configuration

### Waveform Control

Waveform generation is controlled via the `waves` parameter in the `Runner` or the `WAVES` variable in Makefiles.

*   **Icarus/NVC**: Supports FST format. Enabled with `WAVES=1`.
*   **Verilator**: Supports VCD and FST. Use `EXTRA_ARGS += --trace` or `extra_build_args=["--trace"]`.
*   **Verilator SAIF**: Supported in v5.042+ for power estimation via `--trace-saif`.

Sources: [docs/source/simulator_support.rst:47-57](), [docs/source/simulator_support.rst:131-163](), [tests/pytest/test_waves.py:77-92]()

### Plusargs

Plusargs are passed to the simulator to configure HDL behavior at runtime. In the `Runner` API, these are passed as a list to `runner.test(plusargs=[...])`.

Sources: [tests/pytest/test_plusargs.py:52-58](), [src/cocotb_tools/runner.py:421]()

### xUnit Output

cocotb generates xUnit-compatible XML results (default `results.xml`). This is controlled by `COCOTB_RESULTS_FILE`. The `cocotb_tools.check_results` module can be used to parse these files programmatically.

Sources: [docs/source/building.rst:19-20](), [src/cocotb_tools/check_results.py:1-40](), [src/cocotb_tools/config.py:79]()

## Configuration Summary Table

| Category | Variable / Option | Code Entity |
| :--- | :--- | :--- |
| **Execution** | `COCOTB_TEST_FILTER` | `cocotb_tools.runner.Runner.test` |
| **Logging** | `COCOTB_LOG_LEVEL` | `cocotb.logging._init` |
| **Paths** | `--lib-dir` | `cocotb_tools.config.libs_dir` |
| **Waveforms** | `waves=True` | `cocotb_tools.runner.Runner.build` |
| **Interface** | `VHDL_GPI_INTERFACE` | `cocotb_tools.runner.Runner.test` |

Sources: [src/cocotb_tools/runner.py:210-224](), [src/cocotb/logging.py:136-177](), [src/cocotb_tools/config.py:40]()

---

# Page: Development and Contributing

# Development and Contributing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [docs/README.md](docs/README.md)
- [docs/source/contributing.rst](docs/source/contributing.rst)
- [docs/source/contributors.rst](docs/source/contributors.rst)
- [docs/source/maintaining.rst](docs/source/maintaining.rst)
- [noxfile.py](noxfile.py)
- [pyproject.toml](pyproject.toml)
- [src/cocotb/_deprecation.py](src/cocotb/_deprecation.py)
- [uv.lock](uv.lock)

</details>



This page provides an overview of the development and contribution process for cocotb itself. It covers the workflow for contributing code, the tools used to maintain code quality, and the infrastructure for testing and releasing cocotb.

**Scope**: This page focuses on contributing to the core cocotb project. For information about:
- Setting up a development environment, see [Development Setup](#9.1)
- Building C/C++ components, see [Build Pipeline](#9.2)
- Continuous integration details, see [Continuous Integration](#9.3)
- Creating releases, see [Release Process](#9.4)
- Writing testbenches with cocotb, see [Test Definition](#2)
- Using cocotb, see [Overview](#1)

---

## Development Workflow

The cocotb project follows a standard fork-and-pull-request workflow on GitHub. Contributors fork the repository, make changes in their fork, and submit pull requests for review.

### Development Workflow Diagram

```mermaid
graph TB
    FORK["Fork cocotb/cocotb<br/>on GitHub"]
    CLONE["git clone<br/>(your fork)"]
    INSTALL["uv sync --all-groups<br/>Install dev dependencies"]
    HOOKS["pre-commit install<br/>Setup hooks"]
    
    BRANCH["git checkout -b<br/>feature-branch"]
    CODE["Make code changes<br/>(Python, C++, docs)"]
    
    PRECOMMIT["Pre-commit hooks run<br/>ruff, clang-format, mypy"]
    NOX["nox -s dev_test<br/>Run tests locally"]
    
    PUSH["git push origin<br/>feature-branch"]
    PR["Create Pull Request<br/>to cocotb/cocotb"]
    
    CI["GitHub Actions CI<br/>runs test matrix"]
    REVIEW["Maintainer review<br/>and feedback"]
    NEWSFRAG["Add newsfragment<br/>towncrier"]
    
    MERGE["Merge to master"]
    
    FORK --> CLONE
    CLONE --> INSTALL
    INSTALL --> HOOKS
    HOOKS --> BRANCH
    BRANCH --> CODE
    
    CODE --> PRECOMMIT
    PRECOMMIT -->|Fail| CODE
    PRECOMMIT -->|Pass| NOX
    NOX -->|Fail| CODE
    NOX -->|Pass| PUSH
    
    PUSH --> PR
    PR --> CI
    CI --> REVIEW
    REVIEW -->|Changes needed| CODE
    REVIEW -->|Approved| NEWSFRAG
    NEWSFRAG --> MERGE
```

**Sources**: [CONTRIBUTING.md:1-5](), [docs/source/contributing.rst:1-127](), [noxfile.py:131-151]()

### Basic Workflow Steps

| Step | Command/Action | Configuration |
|------|----------------|---------------|
| Fork repository | GitHub web interface | - |
| Clone fork | `git clone https://github.com/YOUR_USERNAME/cocotb.git` | - |
| Install dev dependencies | `uv sync --all-groups` | [pyproject.toml:24-36](), [uv.lock:1-10]() |
| Setup pre-commit | `pre-commit install` | [.pre-commit-config.yaml:1-80]() |
| Create branch | `git checkout -b my-feature` | - |
| Run local tests | `nox -s dev_test` | [noxfile.py:131-151]() |
| Push changes | `git push origin my-feature` | - |
| Create PR | GitHub web interface | - |

**Sources**: [docs/source/contributing.rst:10-127](), [noxfile.py:131-151](), [uv.lock:1-10]()

---

## Code Quality Enforcement

cocotb uses multiple automated tools to enforce code quality standards. These tools run automatically before commits (via pre-commit hooks) and during continuous integration.

### Code Quality Pipeline Diagram

```mermaid
graph LR
    subgraph "Pre-commit Hooks"
        RUFF_LINT["ruff<br/>Python linter"]
        RUFF_FMT["ruff-format<br/>Python formatter"]
        CLANG["clang-format<br/>C++ formatter"]
        TRAIL["trailing-whitespace<br/>cleanup"]
        EOL["mixed-line-ending<br/>enforcement"]
        EOF["end-of-file-fixer"]
        MYPY["mypy<br/>Type checker"]
        SPELL["codespell<br/>Spell checker"]
        UV_LOCK["uv-lock<br/>Lockfile sync"]
    end
    
    COMMIT["git commit"]
    
    COMMIT --> RUFF_LINT
    RUFF_LINT --> RUFF_FMT
    RUFF_FMT --> CLANG
    CLANG --> TRAIL
    TRAIL --> EOL
    EOL --> EOF
    EOF --> SPELL
    SPELL --> MYPY
    MYPY --> UV_LOCK
    
    UV_LOCK -->|All pass| SUCCESS["Commit succeeds"]
    RUFF_LINT -->|Fail| REJECT["Commit rejected"]
    RUFF_FMT -->|Fail| REJECT
    CLANG -->|Fail| REJECT
    MYPY -->|Fail| REJECT
```

**Sources**: [.pre-commit-config.yaml:1-80]()

### Code Quality Tools

| Tool | Purpose | Configuration | Files Checked |
|------|---------|---------------|---------------|
| `ruff` | Python linting | [pyproject.toml:96-150]() | `src/cocotb/`, `src/pygpi/`, `noxfile.py` |
| `ruff-format` | Python formatting | [pyproject.toml:106-107]() | Same as ruff |
| `clang-format` | C++ formatting | [.pre-commit-config.yaml:19-24]() | C/C++ files, excluding vendor headers |
| `mypy` | Python type checking | [.pre-commit-config.yaml:58-71]() | `cocotb`, `pygpi` packages, `noxfile.py` |
| `codespell` | Spell checking | [.pre-commit-config.yaml:51-56]() | All files |
| `uv-lock` | Dependency locking | [.pre-commit-config.yaml:73-76]() | `uv.lock` |

**Sources**: [.pre-commit-config.yaml:1-80](), [pyproject.toml:96-160]()

### Pre-commit Hook Configuration

The pre-commit hooks are defined in [.pre-commit-config.yaml:1-80](). Key hooks include:

- **ruff** (lines 8-15): Runs the linter with `--fix` and `--exit-non-zero-on-fix` to automatically fix issues.
- **ruff-format** (line 17): Formats Python code according to project style.
- **clang-format** (lines 19-24): Formats C/C++ code, excluding vendor headers in `src/cocotb/share/include/`.
- **mypy** (lines 58-71): Type checks Python code with dependencies like `pytest` and `nox`.
- **uv-lock** (lines 73-76): Ensures `uv.lock` is up to date with `pyproject.toml`.

**Sources**: [.pre-commit-config.yaml:1-80]()

---

## Testing Infrastructure

cocotb uses `nox` with the `uv` backend to manage test environments and execute tests across different configurations.

### Nox Sessions Overview

```mermaid
graph TB
    subgraph "Development Sessions"
        DEV_TEST["dev_test<br/>Run all dev tests"]
        DEV_TEST_SIM["dev_test_sim<br/>Simulator-based tests"]
        DEV_TEST_NOSIM["dev_test_nosim<br/>Simulator-agnostic tests"]
        DEV_COV_COMBINE["dev_coverage_combine<br/>Combine coverage"]
    end
    
    subgraph "Documentation Sessions"
        DOCS["docs<br/>Build HTML docs"]
        DOCS_LINK["docs_linkcheck<br/>Check links"]
        DOCS_SPELL["docs_spelling<br/>Spell check"]
    end
    
    DEV_TEST --> DEV_TEST_SIM
    DEV_TEST --> DEV_TEST_NOSIM
    DEV_TEST --> DEV_COV_COMBINE
```

**Sources**: [noxfile.py:1-225](), [docs/README.md:14-17]()

### Test Execution Flow

```mermaid
sequenceDiagram
    participant Dev as Developer
    participant Nox as nox (uv backend)
    participant Build as Build System
    participant Pytest as pytest
    participant Sim as Simulator
    participant Cov as coverage
    
    Dev->>Nox: nox -s dev_test
    Nox->>Build: build_cocotb_for_dev_test
    Note over Build: Aggressive CFLAGS/CXXFLAGS<br/>(-Werror, --coverage)
    Build-->>Nox: cocotb installed (non-editable)
    
    Nox->>Pytest: dev_test_nosim
    Pytest-->>Nox: Results
    
    Nox->>Sim: dev_test_sim (make test)
    Sim-->>Nox: Results
    
    Nox->>Cov: dev_coverage_combine
    Cov-->>Dev: Combined .coverage
```

**Sources**: [noxfile.py:99-151]()

### Key Nox Sessions

| Session | Purpose | Coverage | Backend |
|---------|---------|----------|---------|
| `dev_test` | Run all dev tests | Yes | `uv` |
| `dev_test_sim` | Test with simulator | Yes | `uv` |
| `dev_test_nosim` | Test without simulator | Yes | `uv` |
| `docs` | Build documentation | No | `uv` |

**Sources**: [noxfile.py:16-19](), [noxfile.py:131-151]()

### Simulator Support Matrix

The simulator support matrix is defined in [noxfile.py:26-49]():

```python
def simulator_support_matrix() -> list[tuple[str, str, str]]:
    # Returns (simulator, toplevel_lang, gpi_interface)
```

Supported configurations include:
- **Standard**: activehdl, riviera, xcelium, vcs, questa (Verilog/VPI and VHDL/VHPI).
- **Special**: cvc, dsim, ghdl, icarus, nvc, questa (VHDL/FLI), verilator.

**Sources**: [noxfile.py:26-49]()

---

## Build System Architecture

cocotb's build system uses `setuptools` with a `setuptools-git-versioning` plugin. C/C++ extensions are optimized for simulation performance.

### Build Components Diagram

```mermaid
graph TB
    subgraph "Python Layer"
        PYPROJECT["pyproject.toml<br/>Build system config"]
        VERSION["VERSION file<br/>Source of truth"]
    end
    
    subgraph "Build System"
        SETUPTOOLS["setuptools.build_meta"]
        GIT_VER["setuptools-git-versioning"]
    end
    
    subgraph "Native Extensions"
        GPI["GPI Libraries<br/>VPI/VHPI/FLI"]
        PYGPI["PyGPI<br/>Python bridge"]
    end
    
    PYPROJECT --> SETUPTOOLS
    VERSION --> GIT_VER
    GIT_VER --> SETUPTOOLS
    SETUPTOOLS --> GPI
    SETUPTOOLS --> PYGPI
```

**Sources**: [pyproject.toml:1-4]() [pyproject.toml:54-60]()

### Compiler and Optimization Flags

For release builds via `cibuildwheel`, cocotb uses optimized flags (defined in [pyproject.toml:162-187]()):

| Platform | Flags | Purpose |
|----------|-------|---------|
| Linux/macOS | `-O2 -g -flto` | Optimization, Debug info, Link Time Optimization |
| Windows | `/O2 /Z7 /Zo /LTCG` | Optimization, Debug info, Whole Program Optimization |

**Sources**: [pyproject.toml:170-174](), [pyproject.toml:185-186]()

---

## Release Process

cocotb uses `towncrier` for changelog management and `cibuildwheel` for multi-platform binary distribution.

### Changelog Management

Newsfragments are stored in `docs/source/newsfragments` and categorized by type (defined in [pyproject.toml:61-94]()):
- `feature`: New functionality.
- `bugfix`: Bug fixes.
- `doc`: Documentation improvements.
- `removal`: Deprecations and removals.
- `change`: API changes.

**Sources**: [pyproject.toml:61-94]()

### Release Artifacts

| Artifact | Tool | Platform Support |
|----------|------|------------------|
| Binary Wheels | `cibuildwheel` | manylinux_x86_64, win_amd64, macosx_x86_64, macosx_arm64 |
| Source Dist | `setuptools` | Platform independent |

**Sources**: [pyproject.toml:162-168]()

---

## Common Development Tasks

### Running Tests Locally

```bash
# Run the default development test suite
nox

# Run tests for a specific simulator configuration
nox -s dev_test --sim=icarus --toplevel_lang=verilog --gpi_interface=vpi
```

**Sources**: [noxfile.py:19](), [noxfile.py:136-142]()

### Building Documentation

```bash
# Build HTML documentation using Sphinx and Doxygen
nox -e docs

# Check for broken links
nox -e docs_linkcheck
```

**Sources**: [docs/README.md:8-17]()

---

# Page: Development Setup

# Development Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.devcontainer/Dockerfile](.devcontainer/Dockerfile)
- [.devcontainer/README.md](.devcontainer/README.md)
- [.devcontainer/devcontainer.json](.devcontainer/devcontainer.json)
- [.devcontainer/post-create.sh](.devcontainer/post-create.sh)
- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [docs/README.md](docs/README.md)
- [docs/source/contributing.rst](docs/source/contributing.rst)
- [docs/source/contributors.rst](docs/source/contributors.rst)
- [docs/source/coroutines.rst](docs/source/coroutines.rst)
- [docs/source/developing.rst](docs/source/developing.rst)
- [docs/source/maintaining.rst](docs/source/maintaining.rst)
- [docs/source/troubleshooting.rst](docs/source/troubleshooting.rst)
- [noxfile.py](noxfile.py)
- [pyproject.toml](pyproject.toml)
- [src/cocotb/_deprecation.py](src/cocotb/_deprecation.py)
- [uv.lock](uv.lock)

</details>



This page describes how to set up a development environment for contributing to cocotb itself. This includes installing prerequisites, building cocotb from source, configuring development tools, and understanding the build system. For information about installing cocotb for use in your projects, see [Installation and Setup](#1.3). For information about the CI/CD pipeline and release process, see [Continuous Integration](#9.3) and [Release Process](#9.4).

## Purpose and Scope

This document covers:
- Installing development prerequisites (compilers, Python development headers, build tools)
- Forking, cloning, and building cocotb from source using `uv`
- Setting up development tools (`nox`, `pre-commit`)
- Understanding the build system architecture and library dependencies
- Using DevContainers for a pre-configured environment
- Static analysis tools and code quality enforcement

## Prerequisites

The development version of cocotb requires additional dependencies beyond the stable release version, as it must compile C/C++ extensions from source.

### Required Software

| Component | Version | Purpose |
|-----------|---------|---------|
| Python | 3.9+ | Runtime and build system [pyproject.toml:37]() |
| `uv` | Latest | Dependency management and venv orchestration [docs/source/developing.rst:20-23]() |
| C/C++ Compiler | GCC 4.8.1+, Clang 3.3+, or MSVC 14.21+ | Compiling GPI libraries [docs/source/developing.rst:8-9]() |
| GNU Make | 3+ | Build orchestration [docs/source/developing.rst:57-58]() |
| Doxygen | Latest | Documentation generation [docs/source/developing.rst:15-19]() |

**Sources:** [docs/source/developing.rst:8-23](), [pyproject.toml:37]()

## Development Workflow Overview

Cocotb uses `uv` for environment management and `nox` for task automation.

```mermaid
sequenceDiagram
    participant Dev as Developer
    participant Fork as GitHub Fork
    participant Local as Local Clone
    participant UV as uv (Venv)
    participant PreCommit as pre-commit
    participant Nox as nox
    
    Dev->>Fork: Fork cocotb/cocotb
    Dev->>Local: git clone <fork-url>
    Dev->>Local: cd cocotb
    
    Note over Local: Initialize Environment
    Dev->>UV: uv venv
    Dev->>UV: uv sync --dev
    
    Note over Local: Install Hooks
    Dev->>PreCommit: pre-commit install
    
    Note over Local: Development Cycle
    Dev->>Local: Make code changes
    Dev->>Local: git commit
    PreCommit->>PreCommit: Run ruff, clang-format, mypy
    PreCommit-->>Dev: Pass/Fail
    
    Dev->>Nox: nox -s dev_test
    Nox->>Nox: Build with coverage flags
    Nox->>Nox: Run tests (pytest + Make)
    Nox-->>Dev: Test results
```

**Sources:** [docs/source/developing.rst:12-42](), [noxfile.py:16-19]()

## Initial Repository Setup

### Fork and Clone

1. Fork the repository at https://github.com/cocotb/cocotb
2. Clone your fork:
   ```bash
   git clone https://github.com/<your-username>/cocotb.git
   cd cocotb
   ```

### Environment Initialization with `uv`

Cocotb recommends `uv` for managing virtual environments and dependencies.

```bash
uv venv
source .venv/bin/activate  # Or your shell's equivalent
uv sync --dev
```

This installs all dependencies defined in `pyproject.toml` and `uv.lock`, including development groups like `dev_test`.

**Sources:** [docs/source/developing.rst:20-35](), [uv.lock:1-11]()

## DevContainer Usage

For developers who prefer a containerized environment, cocotb provides a `Dockerfile` and `devcontainer.json`.

### Included Tools in DevContainer
The container is based on Ubuntu 24.04 and includes:
- **Simulators:** Verilator (v5.044), Icarus Verilog, GHDL, NVC (v1.18.2) [.devcontainer/Dockerfile:1-53]()
- **Compilers:** GCC, Clang, Build-essential [.devcontainer/Dockerfile:16-18]()
- **Debuggers:** GDB, LLDB, Valgrind [.devcontainer/Dockerfile:23-38]()
- **Python Tools:** `uv`, `pre-commit`, `python3-dev` [.devcontainer/Dockerfile:34-42]()

**Sources:** [.devcontainer/Dockerfile:1-60](), [.devcontainer/devcontainer.json:1-15]()

## Building from Source

### Development Build Process

Building cocotb from source involves compiling the C++ Generic Programming Interface (GPI) and the Python bridge (`pygpi`).

```mermaid
graph TB
    subgraph "Build System"
        PYPROJ["pyproject.toml"]
        NOX["noxfile.py"]
    end
    
    subgraph "C/C++ Extension Components"
        GPI["libgpi<br/>(Core Logic)"]
        VPI["libcocotbvpi<br/>(Verilog)"]
        VHPI["libcocotbvhpi<br/>(VHDL)"]
        FLI["libcocotbfli<br/>(VHDL - Questa)"]
    end
    
    subgraph "Python Layer"
        COCOTB_PKG["src/cocotb/"]
        PYGPI_PKG["src/pygpi/"]
    end
    
    PYPROJ -->|build-backend| NOX
    NOX -->|build_cocotb_for_dev_test| GPI
    GPI --> VPI
    GPI --> VHPI
    GPI --> FLI
    COCOTB_PKG -->|imports| PYGPI_PKG
    PYGPI_PKG -->|interfaces| GPI
```

**Sources:** [noxfile.py:99-128](), [pyproject.toml:1-3]()

### Customizing Build Flags

The `noxfile.py` defines a specific build function `build_cocotb_for_dev_test` that applies aggressive error checking for developers:

| Flag | Purpose |
|------|---------|
| `-Werror` | Treat warnings as errors [noxfile.py:108]() |
| `-Og` | Optimize for debugging [noxfile.py:111]() |
| `-g` | Generate debug symbols [noxfile.py:112]() |
| `--coverage` | Enable code coverage collection [noxfile.py:113]() |

**Sources:** [noxfile.py:105-119]()

## Static Analysis and Linting

Cocotb uses `pre-commit` to run several static analysis tools.

### Ruff
`ruff` is used for both linting and formatting Python code. Configuration is found in `pyproject.toml`.
- **Selected Rules:** `I` (isort), `UP` (pyupgrade), `PL` (pylint), `TC` (type-checking) [pyproject.toml:110-133]()
- **Target Version:** Python 3.9 [pyproject.toml:104]()

### Mypy
`mypy` performs static type checking on the codebase.
- **Target Files:** `src/cocotb/`, `src/pygpi/`, `noxfile.py` [.pre-commit-config.yaml:70]()
- **Dependencies:** Includes `pytest`, `coverage`, and `nox` [.pre-commit-config.yaml:65-68]()

### Clang-Format
C/C++ code is formatted using `clang-format`.
- **Exclusions:** Vendored headers like `sv_vpi.h` or `vhpi_user.h` [.pre-commit-config.yaml:23]()

### Hook Configuration

```mermaid
graph LR
    PC["pre-commit run"] --> RUFF["ruff --fix"]
    RUFF --> RF["ruff-format"]
    RF --> CF["clang-format"]
    CF --> MYPY["mypy"]
    MYPY --> CS["codespell"]
```

**Sources:** [.pre-commit-config.yaml:7-71](), [pyproject.toml:96-160]()

## Nox Sessions for Development

The `noxfile.py` orchestrates the development pipeline.

### Simulator Support Matrix
The `simulator_support_matrix()` function defines the combinations of simulators and interfaces tested during development [noxfile.py:26-49]().

| Simulator | Language | Interface |
|-----------|----------|-----------|
| Icarus | Verilog | VPI |
| GHDL | VHDL | VPI |
| Verilator | Verilog | VPI |
| Questa | VHDL | FLI/VHPI |
| NVC | VHDL | VHPI |

### Key Development Sessions

1. **`dev_test`**: The default session. It builds cocotb with coverage, runs agnostic tests, then runs simulator-specific tests [noxfile.py:137-151]().
2. **`dev_test_nosim`**: Runs tests that do not require an HDL simulator [docs/source/developing.rst:90]().
3. **`dev_coverage_combine`**: Merges `.coverage` files from multiple simulator runs into a single report [noxfile.py:150]().

**Sources:** [noxfile.py:131-151](), [docs/source/developing.rst:57-100]()

## Debugging cocotb

### C/C++ Debugging
Use `COCOTB_ATTACH` to pause simulation and attach `gdb` or `lldb` to the simulator process.
- **Variable:** `COCOTB_ATTACH=<seconds>` [docs/source/troubleshooting.rst:57-61]()

### Python Debugging
Because cocotb runs inside the simulator's process, standard debuggers like `pdb` can be difficult to use. Cocotb supports `remote_pdb`.
- **Implementation:** `from remote_pdb import RemotePdb; rpdb = RemotePdb("127.0.0.1", 4000)` [docs/source/troubleshooting.rst:103-107]()

### Scheduler Debugging
To debug the async event loop, set `COCOTB_SCHEDULER_DEBUG=1`. This is automatically enabled in nox test sessions [noxfile.py:77]().

**Sources:** [docs/source/troubleshooting.rst:14-118](), [noxfile.py:75-80]()

## Documentation Generation

Documentation is built using Sphinx and Doxygen.
- **Command:** `nox -e docs` [docs/source/developing.rst:128]()
- **Requirements:** Python 3.11+ and Doxygen [docs/source/developing.rst:10-15]()

**Sources:** [docs/source/developing.rst:114-131]()

---

# Page: Build Pipeline

# Build Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [MANIFEST.in](MANIFEST.in)
- [VERSION](VERSION)
- [cocotb_build_libs.py](cocotb_build_libs.py)
- [docs/source/building.rst](docs/source/building.rst)
- [docs/source/custom_flows.rst](docs/source/custom_flows.rst)
- [docs/source/newsfragments/5516.change.rst](docs/source/newsfragments/5516.change.rst)
- [docs/source/newsfragments/5516.removal.1.rst](docs/source/newsfragments/5516.removal.1.rst)
- [docs/source/newsfragments/5516.removal.rst](docs/source/newsfragments/5516.removal.rst)
- [docs/source/simulator_support.rst](docs/source/simulator_support.rst)
- [noxfile.py](noxfile.py)
- [pyproject.toml](pyproject.toml)
- [setup.py](setup.py)
- [src/cocotb/_deprecation.py](src/cocotb/_deprecation.py)
- [src/cocotb/_version.py](src/cocotb/_version.py)
- [src/cocotb/share/def/.gitignore](src/cocotb/share/def/.gitignore)
- [src/cocotb_tools/config.py](src/cocotb_tools/config.py)
- [src/cocotb_tools/runner.py](src/cocotb_tools/runner.py)
- [uv.lock](uv.lock)

</details>



## Purpose and Scope

This page documents cocotb's build pipeline, which compiles C/C++ extension libraries and packages them for distribution. The build pipeline handles platform-specific compilation, library linking, manifest generation, and packaging into wheels and source distributions via `cocotb_build_libs.py`.

## Build System Overview

cocotb uses `setuptools` as its build backend with a custom `build_ext` command. The build process compiles multiple C/C++ shared libraries that implement the Generic Programming Interface (GPI) and simulator-specific interfaces (VPI, VHPI, FLI).

The build system is invoked through several entry points:
- `setup.py`: Standard Python package build entry point [setup.py:54-67]().
- `nox` sessions: Development and test automation [noxfile.py:137-151]().
- `cibuildwheel`: Multi-platform wheel generation [pyproject.toml:162-190]().

### Build Entry Points

```mermaid
graph TB
    subgraph "User Actions"
        PIP_INSTALL["pip install ."]
        NOX_DEV["nox -s dev_test"]
        CIBUILDWHEEL["cibuildwheel"]
    end
    
    subgraph "Build System"
        SETUP["setup.py"]
        PYPROJECT["pyproject.toml"]
        BUILD_EXT["cocotb_build_libs.py<br/>class build_ext"]
        GET_EXT["cocotb_build_libs.py<br/>get_ext()"]
    end
    
    subgraph "Build Outputs"
        LIBS["C/C++ Libraries<br/>libgpi, libcocotb, etc."]
        SIMULATOR["simulator.so/.pyd<br/>Python extension"]
        WHEEL["Wheel Package<br/>.whl"]
    end
    
    PIP_INSTALL --> SETUP
    NOX_DEV --> SETUP
    CIBUILDWHEEL --> SETUP
    
    SETUP --> PYPROJECT
    SETUP --> BUILD_EXT
    SETUP --> GET_EXT
    
    BUILD_EXT --> LIBS
    BUILD_EXT --> SIMULATOR
    LIBS --> WHEEL
    SIMULATOR --> WHEEL
```
**Sources:** [setup.py:54-67](), [cocotb_build_libs.py:210-225](), [pyproject.toml:1-3]()

## Library Architecture and Dependencies

cocotb consists of a layered library architecture. The libraries are installed in `cocotb/libs/` and are loaded dynamically at runtime.

### Core Libraries and Components

| Library | Purpose | Source Reference |
|---------|---------|------------------|
| `libgpilog` | Logging infrastructure shared across all components | [cocotb_build_libs.py:487-495]() |
| `libpygpilog` | Python logging bridge for routing C++ logs to Python | [cocotb_build_libs.py:498-506]() |
| `libcocotbutils` | Utility functions (e.g., dynamic library loading) | [cocotb_build_libs.py:509-517]() |
| `libembed` | Python interpreter embedding support | [cocotb_build_libs.py:520-530]() |
| `libgpi` | GPI core abstraction layer | [cocotb_build_libs.py:533-556]() |
| `libcocotb` | Main cocotb library, GPI embedding | [cocotb_build_libs.py:559-583]() |
| `simulator` | Python C extension module | [cocotb_build_libs.py:586-618]() |

**Sources:** [cocotb_build_libs.py:487-618]()

### Simulator Interface Libraries

Each simulator requires specific interface libraries to bridge GPI to the simulator's native API (VPI/VHPI/FLI).

| Simulator | Key Class/Identifier | Interface Libraries |
|-----------|----------------------|---------------------|
| Icarus | `Icarus` | `libcocotbvpi_icarus` [cocotb_build_libs.py:621-630]() |
| Verilator | `Verilator` | `libcocotbvpi_verilator` [cocotb_build_libs.py:633-644]() |
| Questa | `Questa` | `libcocotbvpi_modelsim`, `libcocotbvhpi_modelsim`, `libcocotbfli_modelsim` [cocotb_build_libs.py:647-688]() |
| GHDL | `Ghdl` | `libcocotbvhpi_ghdl` [cocotb_build_libs.py:724-734]() |
| VCS | `Vcs` | `libcocotbvpi_vcs` [cocotb_build_libs.py:712-721]() |
| NVC | `Nvc` | `libcocotbvhpi_nvc` [cocotb_build_libs.py:821-831]() |

**Sources:** [cocotb_build_libs.py:621-843](), [src/cocotb_tools/runner.py:210-212]()

## Build Process Implementation

The build process is managed by the `build_ext` class in `cocotb_build_libs.py`.

### Platform-Specific Handling

#### Windows (MSVC/MinGW)
On Windows, cocotb generates Side-by-Side (SxS) assembly manifests to manage library dependencies without relying on standard search paths.
- `create_sxs_assembly_manifest`: Generates XML manifest [cocotb_build_libs.py:53-113]().
- `create_rc_file`: Creates a resource definition script to embed the manifest [cocotb_build_libs.py:144-197]().
- `_gen_import_libs`: Generates import libraries from `.def` files using `lib.exe` or `dlltool` [cocotb_build_libs.py:421-448]().

#### Linux/macOS
- **RPATH**: Uses `$ORIGIN/libs` (Linux) or `@loader_path/libs` (macOS) to ensure libraries find their dependencies within the package [cocotb_build_libs.py:296-328]().
- **Static Linking**: Statically links `libstdc++` on Linux to avoid conflicts with simulator-provided standard libraries [cocotb_build_libs.py:302-306]().

### Build Pipeline Data Flow

```mermaid
graph TD
    subgraph "Initialization"
        GET_EXT["get_ext()"]
        DEFINE_EXTS["Define Extension objects<br/>(VPI, VHPI, FLI)"]
    end
    
    subgraph "Compilation Phase (build_ext.build_extension)"
        PLATFORM{"os.name?"}
        WIN["Windows:<br/>Generate .rc and .def<br/>_gen_import_libs()"]
        UNIX["Unix:<br/>Set RPATH<br/>Set -fvisibility=hidden"]
        CC["Compile C++ Source"]
    end
    
    subgraph "Linking Phase"
        LINK["Link Shared Object"]
        RENAME["Rename via get_ext_filename()<br/>(Strip Python ABI tags)"]
    end
    
    GET_EXT --> DEFINE_EXTS
    DEFINE_EXTS --> PLATFORM
    PLATFORM -->|nt| WIN
    PLATFORM -->|posix| UNIX
    WIN --> CC
    UNIX --> CC
    CC --> LINK
    LINK --> RENAME
```
**Sources:** [cocotb_build_libs.py:210-448](), [cocotb_build_libs.py:668-843]()

## Development and Release Pipelines

### Development Pipeline (`nox`)
The `dev_test` session in `noxfile.py` builds cocotb with aggressive error checking and coverage flags.
- **Flags**: `-Werror`, `-Og`, `-g`, `--coverage` [noxfile.py:106-114]().
- **Coverage**: Collects both Python and C++ coverage (`COCOTB_LIBRARY_COVERAGE`) [noxfile.py:147-151]().

### Release Pipeline (`cibuildwheel`)
Configured in `pyproject.toml`, the release pipeline builds wheels for multiple platforms.
- **Optimization**: Uses `-O2 -flto` for Unix and `/O2 /LTCG` for Windows [pyproject.toml:174-186]().
- **Repair**: Uses `delocate-wheel` on macOS to bundle dependencies [pyproject.toml:189]().

### Code-to-System Mapping

```mermaid
graph LR
    subgraph "Code Entity Space"
        CB_BUILD["cocotb_build_libs.py"]
        RUNNER["src/cocotb_tools/runner.py"]
        CONFIG["src/cocotb_tools/config.py"]
    end
    
    subgraph "System/Pipeline Space"
        EXT_BUILD["Extension Compilation"]
        SIM_RUN["Simulator Execution"]
        CFG_QUERY["Configuration Querying"]
    end
    
    CB_BUILD -- "implements build_ext" --> EXT_BUILD
    RUNNER -- "invokes build/test" --> SIM_RUN
    CONFIG -- "provides share_dir/libs_dir" --> CFG_QUERY
    
    SIM_RUN -- "uses libs from" --> EXT_BUILD
    CFG_QUERY -- "locates" --> EXT_BUILD
```
**Sources:** [cocotb_build_libs.py:210-225](), [src/cocotb_tools/runner.py:210-224](), [src/cocotb_tools/config.py:32-41]()

## Packaging and Distribution

The build output is structured to ensure that the Python extension `simulator` can find the GPI libraries at runtime.
- **Package Data**: `setup.py` includes header files and simulator-specific scripts in the distribution [setup.py:58-65]().
- **Binary Naming**: `get_ext_filename` ensures that libraries like `libgpi` do not have Python-specific version tags, allowing them to be loaded by simulators [cocotb_build_libs.py:353-389]().

**Sources:** [setup.py:54-67](), [cocotb_build_libs.py:353-389](), [pyproject.toml:162-190]()

---

# Page: Continuous Integration

# Continuous Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.backportrc.json](.backportrc.json)
- [.codecov.yml](.codecov.yml)
- [.github/generate-envs.py](.github/generate-envs.py)
- [.github/workflows/backport.yml](.github/workflows/backport.yml)
- [.github/workflows/benchmark.yml](.github/workflows/benchmark.yml)
- [.github/workflows/build-test-dev.yml](.github/workflows/build-test-dev.yml)
- [.github/workflows/build-test-release.yml](.github/workflows/build-test-release.yml)
- [.github/workflows/ecosystem-compat.yml](.github/workflows/ecosystem-compat.yml)
- [.github/workflows/experimental.yml](.github/workflows/experimental.yml)
- [.github/workflows/extended.yml](.github/workflows/extended.yml)
- [.github/workflows/regression-tests.yml](.github/workflows/regression-tests.yml)
- [.github/workflows/stale.yml](.github/workflows/stale.yml)
- [docs/source/extensions.rst](docs/source/extensions.rst)
- [docs/source/install.rst](docs/source/install.rst)
- [docs/source/install_devel.rst](docs/source/install_devel.rst)
- [docs/source/newsfragments/5057.feature.rst](docs/source/newsfragments/5057.feature.rst)
- [docs/source/platform_support.rst](docs/source/platform_support.rst)
- [tests/benchmarks/test_matrix_multiplier.py](tests/benchmarks/test_matrix_multiplier.py)

</details>



This document describes cocotb's continuous integration (CI) infrastructure, which validates code changes through automated testing across multiple simulators, operating systems, and Python versions. The CI system is implemented using GitHub Actions workflows and custom Python scripts.

For information about the release build process and PyPI deployment, see [Release Process](#9.4). For development workflow and local testing with nox, see [Development Setup](#9.1).

## Purpose and Scope

The cocotb CI system serves several purposes:

- **Pull Request Validation**: Automatically test all changes before merge.
- **Regression Prevention**: Ensure changes don't break existing functionality across supported environments.
- **Multi-Simulator Coverage**: Validate compatibility with both free and commercial HDL simulators.
- **Cross-Platform Support**: Test on Ubuntu, macOS, and Windows.
- **Performance Tracking**: Monitor benchmark results over time via the `benchmark.yml` workflow [.github/workflows/benchmark.yml:1-84]().
- **Ecosystem Compatibility**: Ensure dependent projects like `pyuvm` and `forastero` continue to work [.github/workflows/ecosystem-compat.yml:1-149]().

## Workflow Architecture

The CI system consists of multiple GitHub Actions workflows, each serving a specific purpose.

**Workflow Organization**

```mermaid
graph TB
    subgraph "Entry Point Workflows"
        DEV["build-test-dev.yml<br/>Triggered: PR, push to master"]
        RELEASE["build-test-release.yml<br/>Triggered: tags, master, stable/*"]
        EXTENDED["extended.yml<br/>Triggered: Weekly"]
        EXPERIMENTAL["experimental.yml<br/>Triggered: Weekly"]
        ECOSYSTEM["ecosystem-compat.yml<br/>Triggered: Daily"]
        BENCHMARK["benchmark.yml<br/>Triggered: PR, push to master"]
    end
    
    subgraph "Shared Workflow"
        REGRESSION["regression-tests.yml<br/>(Reusable)"]
    end
    
    subgraph "Support Workflows"
        BACKPORT["backport.yml<br/>Triggered: PR labeled"]
        STALE["stale.yml<br/>Triggered: Daily"]
    end
    
    DEV -->|"calls with<br/>group=ci-free"| REGRESSION
    DEV -->|"calls with<br/>group=ci-licensed"| REGRESSION
    RELEASE -->|"calls with<br/>group=ci-free"| REGRESSION
    RELEASE -->|"calls with<br/>group=ci-licensed"| REGRESSION
    EXTENDED -->|"calls with<br/>group=extended"| REGRESSION
    EXPERIMENTAL -->|"calls with<br/>group=experimental"| REGRESSION
    
    style REGRESSION fill:#f9f9f9
```

**Sources**: [.github/workflows/build-test-dev.yml:50-67](), [.github/workflows/build-test-release.yml:65-82](), [.github/workflows/regression-tests.yml:4-35](), [.github/workflows/backport.yml:14-19](), [.github/workflows/stale.yml:5-9]()

### Workflow Inputs

The `regression-tests.yml` reusable workflow accepts the following inputs:

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `test_task` | string | `dev_test` | The nox task to execute |
| `collect_coverage` | boolean | `false` | Whether to collect and upload coverage |
| `download_artifacts` | boolean | `false` | Whether to download pre-built distribution artifacts |
| `group` | string | `ci-free` | Test environment group to run against |
| `max_parallel` | number | `0` | Maximum parallel jobs (0 = unlimited) |
| `setup_python` | string | `""` | Action to setup Python |

**Sources**: [.github/workflows/regression-tests.yml:7-35]()

## Test Matrix Generation

The CI system uses a Python script to generate test environment configurations dynamically. This approach allows for maintainable, centralized test definitions.

**Matrix Generation Flow**

```mermaid
sequenceDiagram
    participant Workflow as "regression-tests.yml"
    participant Job as "generate_envs Job"
    participant Script as "generate-envs.py"
    participant Output as "GITHUB_OUTPUT"
    
    Workflow->>Job: Trigger with group parameter
    Job->>Script: Execute with --group and --output-format=gha
    
    Note over Script: Filter ENVS list by group
    
    Script->>Script: For each env:<br/>- Set runs-on<br/>- Assemble job name
    
    Script->>Output: Write envs={json_array}
    
    Job->>Workflow: Output envs matrix
    Workflow->>Workflow: Execute tests job with matrix
```

**Sources**: [.github/workflows/regression-tests.yml:38-47](), [.github/generate-envs.py:1-40]()

### Environment Definition Structure

Each test environment in the `ENVS` list [.github/generate-envs.py:39]() contains:

- `lang`: The `TOPLEVEL_LANG` (e.g., `"verilog"`, `"vhdl"`) [.github/generate-envs.py:9]().
- `sim`: The `SIM` (e.g., `"icarus"`, `"ghdl"`, `"verilator"`) [.github/generate-envs.py:10]().
- `sim-version`: The version or git ref of the simulator [.github/generate-envs.py:11]().
- `os`: The GitHub Actions runner OS [.github/generate-envs.py:12]().
- `python-version`: Supported Python versions (3.9 to 3.14) [.github/generate-envs.py:13](), [docs/source/platform_support.rst:26-32]().
- `group`: Classification for the test run [.github/generate-envs.py:14]().

**Sources**: [.github/generate-envs.py:6-21](), [.github/generate-envs.py:39-219]()

### Test Groups

Tests are categorized into groups to balance coverage and resource usage:

| Group | Purpose | Schedule |
|-------|---------|----------|
| `ci-free` | Latest stable free simulators, all Python versions, all OS. | All PRs and master pushes [.github/generate-envs.py:23](). |
| `ci-licensed` | Latest stable commercial simulators. | PRs/master in official repo only [.github/generate-envs.py:24](). |
| `experimental` | Development HEAD for simulators and Python. | Weekly [.github/generate-envs.py:25](). |
| `extended` | Minimum supported and intermediate simulator versions. | Weekly [.github/generate-envs.py:26](). |

**Sources**: [.github/generate-envs.py:22-31]()

## Test Execution Flow

The `regression-tests.yml` workflow executes tests in a parallel matrix.

**Test Execution Steps**

```mermaid
graph TB
    subgraph "tests Job (Matrix)"
        CHECKOUT["Checkout (fetch-depth: 2)"]
        CCACHE["Setup ccache (Verilator only)"]
        APT["Update apt (Ubuntu)"]
        PYTHON["Set up Python"]
        
        subgraph "Simulator Installation"
            ICARUS["Install Icarus<br/>(apt or source)"]
            GHDL["Install GHDL<br/>(source)"]
            NVC["Install NVC<br/>(source)"]
            VERILATOR["Install Verilator<br/>(source)"]
        end
        
        NOX_DEPS["Install nox & nox-uv"]
        RUN_TESTS["Run nox -s test_task"]
    end
```

**Sources**: [.github/workflows/regression-tests.yml:48-133]()

### Simulator Installation from Source

When a specific version is required (not `apt`), simulators are built from source within the CI runner:

- **Icarus Verilog**: Clones `steveicarus/iverilog.git`, resets to `matrix.sim-version`, and runs `autoconf`, `configure`, and `make` [.github/workflows/regression-tests.yml:139-151]().
- **GHDL**: Clones `ghdl/ghdl.git`, resets to `matrix.sim-version`, and builds with `gnat` [.github/workflows/regression-tests.yml:188-202]().
- **NVC**: Clones `nickg/nvc.git`, builds with `llvm-dev` and `flex` [.github/workflows/benchmark.yml:40-52]().
- **Verilator**: Uses `ccache` to speed up the build process for the C++ based simulator [.github/workflows/regression-tests.yml:78-87]().

**Sources**: [.github/workflows/regression-tests.yml:135-210](), [.github/workflows/benchmark.yml:36-52]()

## Coverage Aggregation

Cocotb collects coverage for both Python code and C++ extensions.

1. **Collection**: Python coverage is gathered during test execution.
2. **Merging**: The `after_n_builds` parameter in `.codecov.yml` is set to `24` to ensure Codecov waits for all matrix jobs (ci-free and ci-licensed) before reporting status [.codecov.yml:6-23]().
3. **Threshold**: A CI failure is triggered if coverage drops by more than 1% [.codecov.yml:25-31]().
4. **Fetch Depth**: Checkout uses `fetch-depth: 2` to allow the Codecov uploader to identify the correct commit for PRs [.github/workflows/regression-tests.yml:71-76]().

**Sources**: [.codecov.yml:1-31](), [.github/workflows/regression-tests.yml:71-76]()

## Benchmarks

Performance is monitored using the `benchmark.yml` workflow.

- **Execution**: Runs `pytest` with `pytest-benchmark` on the `tests/benchmarks` directory [.github/workflows/benchmark.yml:53-58]().
- **Results**: Benchmark data is exported to `output.json` [.github/workflows/benchmark.yml:57]().
- **Tracking**: Results are pushed to the `cocotb/cocotb-benchmark-results` repository for long-term tracking [.github/workflows/benchmark.yml:72-84]().
- **Regression**: The workflow alerts if performance drops below a `120%` threshold [.github/workflows/benchmark.yml:79]().

**Sources**: [.github/workflows/benchmark.yml:1-84](), [tests/benchmarks/test_matrix_multiplier.py:1-42]()

## Ecosystem Compatibility

The `ecosystem-compat.yml` workflow runs daily to ensure that changes in cocotb's `master` branch do not break downstream projects.

- **cocotb-coverage**: Tested against cocotb development version [.github/workflows/ecosystem-compat.yml:23-63]().
- **pyuvm**: Validated with both Icarus (Verilog) and NVC (VHDL) [.github/workflows/ecosystem-compat.yml:65-109]().
- **Forastero**: Tested using Icarus Verilog [.github/workflows/ecosystem-compat.yml:111-149]().

**Sources**: [.github/workflows/ecosystem-compat.yml:1-149]()

---

# Page: Release Process

# Release Process

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/benchmark.yml](.github/workflows/benchmark.yml)
- [.github/workflows/build-test-release.yml](.github/workflows/build-test-release.yml)
- [.github/workflows/ecosystem-compat.yml](.github/workflows/ecosystem-compat.yml)
- [.github/workflows/regression-tests.yml](.github/workflows/regression-tests.yml)
- [.gitignore](.gitignore)
- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [MANIFEST.in](MANIFEST.in)
- [VERSION](VERSION)
- [noxfile.py](noxfile.py)
- [pyproject.toml](pyproject.toml)
- [setup.py](setup.py)
- [src/cocotb/_deprecation.py](src/cocotb/_deprecation.py)
- [src/cocotb/_version.py](src/cocotb/_version.py)
- [src/cocotb/share/def/.gitignore](src/cocotb/share/def/.gitignore)
- [tests/benchmarks/test_matrix_multiplier.py](tests/benchmarks/test_matrix_multiplier.py)
- [uv.lock](uv.lock)

</details>



This document describes the release process for cocotb, including how releases are versioned, built, tested, and published to PyPI. This covers the end-to-end automation that produces distributable artifacts from tagged commits.

For information about development workflows and continuous integration for pull requests, see [Continuous Integration](#9.3). For information about building cocotb from source during development, see [Build Pipeline](#9.2).

## Overview

The cocotb release process is fully automated through GitHub Actions workflows. When a version tag (e.g., `v2.0.0`) is pushed to the repository, the system:

1. Builds binary distributions (wheels) for multiple platforms via `cibuildwheel`.
2. Builds a source distribution (sdist).
3. Tests all distributions against multiple simulators and Python versions using `nox`.
4. Publishes successfully tested artifacts to PyPI using OIDC (Trusted Publishing).

The process ensures that every published release has been thoroughly tested across the supported matrix of platforms, Python versions, and simulators.

**Sources:** [.github/workflows/build-test-release.yml:12-106]()

## Versioning Strategy

### Version Definition and Dynamic Templates

The project versioning is managed via `setuptools-git-versioning` as defined in `pyproject.toml`. The version is derived from a `VERSION` file and git metadata.

```toml
[tool.setuptools-git-versioning]
enabled = true
version_file = "VERSION"
count_commits_from_version_file = true
dev_template = "{tag}.dev{ccount}+r{sha}"
dirty_template = "{tag}.dev{ccount}+r{sha}.dirty"
```

The `VERSION` file contains the base version string (e.g., `2.0.0`). During development, the template appends the commit count and SHA to ensure unique version strings for every commit.

**Sources:** [pyproject.toml:54-60](), [VERSION:1-1](), [setup.py:24-24]()

### Python Version Support Gate

Cocotb maintains a hard gate on supported Python versions within `setup.py`. If the environment attempts to build cocotb with a version newer than the defined maximum, a `RuntimeError` is raised unless explicitly ignored via `COCOTB_IGNORE_PYTHON_REQUIRES`.

**Sources:** [setup.py:26-35]()

## Build Process

### Build Workflow Trigger

The release build workflow is triggered on pushes to `master`, `stable/**` branches, or version tags.

```yaml
on:
  push:
    branches:
      - master
      - "stable/**"
    tags:
      - 'v*'
```

The workflow filename [.github/workflows/build-test-release.yml]() must not be changed, as PyPI's OIDC configuration is tied to this exact path.

**Sources:** [.github/workflows/build-test-release.yml:6-26]()

### Multi-Platform Build Matrix

Releases are built on four different platform runners to produce platform-specific wheels.

| OS Runner | Target Architecture |
| :--- | :--- |
| `ubuntu-22.04` | Linux x86_64 |
| `windows-2022` | Windows x86_64 |
| `macos-15-intel` | macOS x86_64 |
| `macos-14` | macOS ARM64 |

**Sources:** [.github/workflows/build-test-release.yml:34-38]()

### Binary Distribution (Wheels) via cibuildwheel

Binary distributions are built using `cibuildwheel`. This tool orchestrates the compilation of C/C++ extensions for each platform.

**Build Entities and Data Flow**

```mermaid
graph TB
    subgraph "CI Environment"
        GH["GitHub Action Runner"]
        UV["uv (Installer)"]
        NOX["nox (Orchestrator)"]
    end

    subgraph "Build Logic"
        R_BUILD["nox -s release_build"]
        CBW["cibuildwheel"]
        SETUP["setup.py"]
        BLIBS["cocotb_build_libs.py"]
    end

    GH --> UV
    UV --> NOX
    NOX --> R_BUILD
    R_BUILD --> CBW
    CBW --> SETUP
    SETUP --> BLIBS
    BLIBS --> COMP["C++ Compiler (gcc/msvc/clang)"]
    COMP --> WHL["*.whl (Wheel Artifact)"]
```

**Cibuildwheel Configuration**

The `pyproject.toml` file contains the `[tool.cibuildwheel]` section which specifies:
- **Build Targets**: `cp*-manylinux_x86_64`, `cp*-win_amd64`, `cp*-macosx_x86_64`, `cp*-macosx_arm64`.
- **Environment Flags**: Optimizations `-O2 -g -flto` for Unix and `/O2 /Z7 /Zo /LTCG` for Windows.
- **Linux Image**: `manylinux2014` for broad compatibility.

**Sources:** [pyproject.toml:162-187](), [.github/workflows/build-test-release.yml:52-55]()

### Source Distribution (sdist)

The source distribution is built using the `build` module (invoked via `nox`). The `MANIFEST.in` file ensures that non-Python assets, such as C++ headers in `src/cocotb/share/include` and makefiles in `src/cocotb_tools/makefiles`, are included.

**Sources:** [MANIFEST.in:1-7](), [setup.py:58-65]()

## Testing

### Release Testing Workflow

Once built, artifacts are uploaded and then downloaded by the `test_release` and `test_release_licensed` jobs. These jobs call the `regression-tests.yml` reusable workflow.

**Sources:** [.github/workflows/build-test-release.yml:65-82]()

### Regression Test Matrix

The `generate_envs` job runs `./.github/generate-envs.py` to create a dynamic matrix of environments. This script calculates combinations of simulators, languages, and OS platforms.

**Sources:** [.github/workflows/regression-tests.yml:38-46]()

### Test Execution via Nox

Testing is performed using `nox` with the `uv` backend for high-speed dependency resolution.

| Nox Session | Purpose |
| :--- | :--- |
| `dev_test` | Local development testing with coverage flags (`--coverage`) and aggressive warnings (`-Werror`). |
| `release_test` | Tests the actual produced artifacts (wheels/sdist) without instrumentation. |

**Sources:** [noxfile.py:16-19](), [noxfile.py:105-118](), [noxfile.py:137-151]()

## Publishing to PyPI

### OIDC Trusted Publishing

Cocotb uses OpenID Connect (OIDC) to authenticate with PyPI. This is a passwordless mechanism where PyPI trusts the GitHub Actions identity based on the repository and workflow path.

**Workflow Permissions**

The deployment job requires specific permissions to generate the OIDC token:
```yaml
permissions:
  id-token: write
```

**Deployment Logic**

The `deploy_pypi` job:
1. Only runs on tag pushes (`refs/tags/v*`).
2. Downloads all artifacts from the previous build jobs.
3. Uses `pypa/gh-action-pypi-publish` to upload all wheels and the sdist to PyPI.

**Sources:** [.github/workflows/build-test-release.yml:83-106]()

## Quality Gates and Pre-Release

### Pre-commit Hooks

Before code reaches the release stage, it must pass the quality gates defined in `.pre-commit-config.yaml`.

```mermaid
graph LR
    subgraph "Python Checks"
        RUFF["ruff (Lint/Format)"]
        MYPY["mypy (Typing)"]
        PYPROJ["validate-pyproject"]
    end

    subgraph "C++ Checks"
        CLANG["clang-format"]
    end

    subgraph "General Checks"
        SPELL["codespell"]
        EOF["end-of-file-fixer"]
    end

    RUFF --> MYPY
    CLANG --> MYPY
```

**Sources:** [.pre-commit-config.yaml:7-71]()

### Release Notes Generation

Cocotb uses `towncrier` to manage release notes. Fragments are stored in `docs/source/newsfragments` and compiled into `docs/source/release_notes.rst` during the release process.

**Sources:** [pyproject.toml:61-95]()

## Release Process Data Flow

```mermaid
sequenceDiagram
    participant Dev as Developer
    participant GH as GitHub Actions
    participant PyPI as PyPI.org

    Dev->>GH: Push Tag (vX.Y.Z)
    activate GH
    GH->>GH: Run build_release matrix (Linux, Win, Mac)
    Note over GH: nox -s release_build (cibuildwheel)
    GH->>GH: Upload artifacts (cocotb-dist-*)
    
    GH->>GH: Run test_release (Regression Tests)
    Note over GH: Install wheels from dist/
    
    GH->>GH: Run test_release_licensed (Commercial Simulators)
    
    GH->>GH: Run deploy_pypi (OIDC Auth)
    GH->>PyPI: Upload Wheels + Sdist
    deactivate GH
    PyPI-->>Dev: Release Available
```

**Sources:** [.github/workflows/build-test-release.yml:12-106](), [noxfile.py:131-151]()

---

# Page: Migration and Compatibility

# Migration and Compatibility

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/newsfragments/5395.removal.rst](docs/source/newsfragments/5395.removal.rst)
- [docs/source/upgrade-2.0.rst](docs/source/upgrade-2.0.rst)
- [src/cocotb/_test_manager.py](src/cocotb/_test_manager.py)
- [src/cocotb/result.py](src/cocotb/result.py)
- [src/cocotb_tools/pytest/_compat.py](src/cocotb_tools/pytest/_compat.py)
- [src/cocotb_tools/pytest/_fixture.py](src/cocotb_tools/pytest/_fixture.py)
- [src/cocotb_tools/pytest/_regression.py](src/cocotb_tools/pytest/_regression.py)
- [src/cocotb_tools/pytest/_test.py](src/cocotb_tools/pytest/_test.py)

</details>



## Purpose and Scope

This section provides resources for upgrading cocotb testbenches between major versions and understanding API compatibility. It covers the migration strategy, breaking changes, deprecation policies, and compatibility guarantees.

For step-by-step instructions on migrating to cocotb 2.0, see [Upgrading to cocotb 2.0](#10.1). For a comprehensive list of deprecated APIs and their replacements, see [Deprecated APIs](#10.2).

---

## Migration Philosophy

cocotb follows a two-phase deprecation strategy to minimize disruption:

1. **Gradual Migration Phase**: New APIs are introduced alongside existing ones (often starting in 1.x releases), with deprecation warnings guiding users to update code incrementally while maintaining full functionality [docs/source/upgrade-2.0.rst:13-28]().
2. **Breaking Release Phase**: Deprecated APIs are removed in the next major version (e.g., 2.0), requiring testbenches to use the new APIs [docs/source/upgrade-2.0.rst:29-40]().

This approach allows users to migrate at their own pace during minor version updates, then perform a final "flag-day" migration when moving to a new major version.

---

## Migration Path Overview

The following diagram illustrates the typical migration path from cocotb 1.x to 2.0:

```mermaid
graph TB
    V1_OLD["cocotb 1.x<br/>(Using deprecated APIs)"]
    V1_LATEST["cocotb 1.9<br/>(Latest 1.x release)"]
    V1_CLEAN["cocotb 1.9<br/>(All warnings resolved)"]
    V2_0["cocotb 2.0<br/>(No deprecated APIs)"]
    V2_STABLE["cocotb 2.x<br/>(Stable on 2.0)"]
    
    V1_OLD -->|"Upgrade to latest 1.x"| V1_LATEST
    V1_LATEST -->|"Fix DeprecationWarnings<br/>incrementally"| V1_CLEAN
    V1_CLEAN -->|"Upgrade to 2.0<br/>Replace removed APIs"| V2_0
    V2_0 -->|"Address new<br/>DeprecationWarnings"| V2_STABLE
```

**Sources**: [docs/source/upgrade-2.0.rst:9-48]()

---

## Breaking Changes by Category

The transition from cocotb 1.x to 2.0 involves several categories of breaking changes:

```mermaid
graph LR
    subgraph "Deprecated (1.x)"
        FORK["cocotb.fork()"]
        CORO["@cocotb.coroutine"]
        BV["BinaryValue"]
        TF["TestFactory"]
        JOIN_TRIG["Join trigger"]
        PASS_TEST["cocotb.pass_test"]
    end
    
    subgraph "New (2.0)"
        START_SOON["cocotb.start_soon()"]
        ASYNC_AWAIT["async/await"]
        LOGIC_ARRAY["LogicArray/Logic"]
        PARAMETRIZE["@cocotb.parametrize"]
        AWAIT_TASK["await task"]
        END_TEST["cocotb.end_test"]
    end
    
    FORK -.->|"replaced by"| START_SOON
    CORO -.->|"replaced by"| ASYNC_AWAIT
    BV -.->|"replaced by"| LOGIC_ARRAY
    TF -.->|"replaced by"| PARAMETRIZE
    JOIN_TRIG -.->|"replaced by"| AWAIT_TASK
    PASS_TEST -.->|"replaced by"| END_TEST
```

**Sources**: [docs/source/upgrade-2.0.rst:52-88](), [docs/source/upgrade-2.0.rst:174-218](), [docs/source/newsfragments/5395.removal.rst:1-2]()

---

## Major API Changes

### Concurrency and Scheduling

The `TestManager` handles the lifecycle of the current test, including timeouts and task cleanup [src/cocotb/_test_manager.py:32-51]().

| Deprecated API | New API | Key Difference |
|----------------|---------|----------------|
| `cocotb.fork(coro)` | `cocotb.start_soon(coro)` | Does not run immediately; prevents scheduler re-entrancy [docs/source/upgrade-2.0.rst:78-88]() |
| `@cocotb.coroutine` decorator | `async def` function | Native Python coroutines [docs/source/upgrade-2.0.rst:174-183]() |
| `yield trigger` | `await trigger` | Standard Python async syntax |
| `Join(task)` | `await task` | Simpler syntax; aligns with `asyncio.Task` [docs/source/upgrade-2.0.rst:824-835]() |
| `task.kill()` | `task.cancel()` | Schedules cancellation; allows cleanup [docs/source/upgrade-2.0.rst:950-960]() |

**Sources**: [docs/source/upgrade-2.0.rst:52-106](), [src/cocotb/_test_manager.py:198-218]()

### Test Definition and Control

Cocotb now integrates more deeply with `pytest` through the `RegressionManager` [src/cocotb_tools/pytest/_regression.py:86-120]().

| Deprecated API | New API | Key Difference |
|----------------|---------|----------------|
| `TestFactory` | `@cocotb.parametrize` | Decorator-based; descriptive test names [docs/source/upgrade-2.0.rst:710-725]() |
| `cocotb.pass_test` | `cocotb.end_test` or `pytest.skip` | More precise test ending/skipping [docs/source/newsfragments/5395.removal.rst:1-2]() |
| `TestSuccess` | `cocotb.end_test` | `TestSuccess` is deprecated in `cocotb.result` [src/cocotb/result.py:10-18]() |
| `SimTimeoutError` | `cocotb.triggers.SimTimeoutError` | Moved from `cocotb.result` to `cocotb.triggers` [src/cocotb/result.py:30-38]() |

**Sources**: [src/cocotb/result.py:9-40](), [src/cocotb_tools/pytest/_compat.py:24-62]()

---

## Handle Value Type Changes

A significant compatibility change in cocotb 2.0 is the type returned when accessing handle values. The `LogicArray` and `Logic` types replace `BinaryValue` for more robust HDL value representation.

```mermaid
graph TB
    subgraph "Value Retrieval Logic"
        HANDLE["SimHandle.value"]
        
        TYPE_CHECK{"HDL Type?"}
        
        LOGIC_ARRAY_RET["LogicArray"]
        LOGIC_RET["Logic"]
        ARRAY_RET["Array"]
        
        TYPE_CHECK -->|"Vector"| LOGIC_ARRAY_RET
        TYPE_CHECK -->|"Single Bit"| LOGIC_RET
        TYPE_CHECK -->|"Generic Array"| ARRAY_RET
    end
    
    subgraph "Operations Space"
        LA_OPS["LogicArray.to_unsigned()<br/>LogicArray.to_signed()"]
        L_OPS["Logic.to_unsigned()"]
        A_OPS["Array indexing"]
    end
    
    LOGIC_ARRAY_RET -.-> LA_OPS
    LOGIC_RET -.-> L_OPS
    ARRAY_RET -.-> A_OPS
```

**Sources**: [docs/source/upgrade-2.0.rst:220-300](), [src/cocotb_tools/pytest/_fixture.py:55-58]()

---

## Deprecation Testing and Warnings

Cocotb uses a central `_deprecation.py` mechanism to track and warn about outdated code. Users can detect these warnings during test execution to identify parts of their testbench that require updates.

### Detecting Deprecation Warnings

Run tests with warnings visible to identify deprecated API usage:

```bash
# Python warnings as errors
python -W error::DeprecationWarning -m pytest tests/

# Show all warnings
pytest -W default tests/
```

The `RegressionManager` in the `pytest` runner handles the reporting and capture of these outcomes during the simulation [src/cocotb_tools/pytest/_regression.py:123-145]().

**Sources**: [src/cocotb/result.py:9-40](), [src/cocotb_tools/pytest/_regression.py:71-83]()

---

## Additional Resources

- **Upgrading to cocotb 2.0**: See [Upgrading to cocotb 2.0](#10.1) for detailed instructions on `start_soon`, `LogicArray`, and `parametrize`.
- **Deprecated APIs**: See [Deprecated APIs](#10.2) for a comprehensive list of deprecated APIs with their replacements.
- **Pytest Integration**: Detailed overview of how `cocotb` decorators are mapped to `pytest` markers for modern test execution [src/cocotb_tools/pytest/_compat.py:24-62]().

**Sources**: [docs/source/upgrade-2.0.rst:1-48](), [src/cocotb_tools/pytest/_compat.py:84-116]()

---

# Page: Upgrading to cocotb 2.0

# Upgrading to cocotb 2.0

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/newsfragments/5076.feature.rst](docs/source/newsfragments/5076.feature.rst)
- [docs/source/newsfragments/5162.change.rst](docs/source/newsfragments/5162.change.rst)
- [docs/source/newsfragments/5179.change.rst](docs/source/newsfragments/5179.change.rst)
- [docs/source/newsfragments/5179.feature.1.rst](docs/source/newsfragments/5179.feature.1.rst)
- [docs/source/newsfragments/5179.feature.rst](docs/source/newsfragments/5179.feature.rst)
- [docs/source/newsfragments/5181.feature.rst](docs/source/newsfragments/5181.feature.rst)
- [docs/source/newsfragments/5182.feature.rst](docs/source/newsfragments/5182.feature.rst)
- [docs/source/newsfragments/5205.feature.rst](docs/source/newsfragments/5205.feature.rst)
- [docs/source/newsfragments/5220.feature.rst](docs/source/newsfragments/5220.feature.rst)
- [docs/source/newsfragments/5222.feature.rst](docs/source/newsfragments/5222.feature.rst)
- [docs/source/newsfragments/5395.removal.rst](docs/source/newsfragments/5395.removal.rst)
- [docs/source/upgrade-2.0.rst](docs/source/upgrade-2.0.rst)
- [src/cocotb/_test_manager.py](src/cocotb/_test_manager.py)
- [src/cocotb/result.py](src/cocotb/result.py)
- [src/cocotb_tools/pytest/_compat.py](src/cocotb_tools/pytest/_compat.py)
- [src/cocotb_tools/pytest/_fixture.py](src/cocotb_tools/pytest/_fixture.py)
- [src/cocotb_tools/pytest/_regression.py](src/cocotb_tools/pytest/_regression.py)
- [src/cocotb_tools/pytest/_test.py](src/cocotb_tools/pytest/_test.py)

</details>



## Purpose and Scope

This page provides a step-by-step migration guide for upgrading testbenches from cocotb 1.x to cocotb 2.0. cocotb 2.0 includes breaking API changes that improve testbench clarity, performance, and alignment with Python's `asyncio` library. This guide covers the required changes to your testbench code, including scheduler APIs, type system updates, and test parameterization.

For a complete list of deprecated APIs and their status, see [Deprecated APIs](#10.2). For general installation instructions, see [Installation and Setup](#1.3).

**Sources:** [docs/source/upgrade-2.0.rst:1-50]()

---

## Migration Strategy

cocotb 2.0 migration follows a two-step process: gradual preparation on cocotb 1.9, followed by a final upgrade to 2.0.

### Step-by-Step Migration Flow
Title: Migration Process Flow

```mermaid
graph TB
    subgraph "Step 1: Preparation (cocotb 1.9)"
        START["Current Code<br/>(cocotb 1.x)"]
        UPGRADE19["Upgrade to<br/>cocotb 1.9"]
        DEPRECATIONS["Resolve Deprecation<br/>Warnings"]
        READY["Ready for 2.0"]
        
        START --> UPGRADE19
        UPGRADE19 --> DEPRECATIONS
        DEPRECATIONS --> |"Iterative fixes"| DEPRECATIONS
        DEPRECATIONS --> |"All warnings resolved"| READY
    end
    
    subgraph "Step 2: Final Migration (cocotb 2.0)"
        UPGRADE20["Upgrade to<br/>cocotb 2.0"]
        FAILURES["Identify Failures"]
        FIXES["Apply Breaking<br/>Change Fixes"]
        COMPLETE["Migration Complete"]
        
        READY --> UPGRADE20
        UPGRADE20 --> FAILURES
        FAILURES --> FIXES
        FIXES --> |"Re-run tests"| FAILURES
        FIXES --> |"All tests pass"| COMPLETE
    end
```

### Step 1: Upgrade to cocotb 1.9 and Resolve Deprecation Warnings

1. **Upgrade to cocotb 1.9:** `pip install --upgrade cocotb~=1.9.0`
2. **Run your testbench** and identify all `DeprecationWarning` messages [src/cocotb/_deprecation.py:1-20]()
3. **Resolve warnings incrementally** - each resolved warning brings you closer to 2.0 compatibility [docs/source/upgrade-2.0.rst:17-27]()
4. **Verify tests continue to pass** after each set of changes

Many cocotb 2.0 features were introduced in 1.x releases as opt-in APIs, while deprecated functionality remained available. Addressing deprecation warnings ensures your code uses only 2.0-compatible APIs.

### Step 2: Move to cocotb 2.0

1. **Start from known-good state:** Commit all changes, ensure tests pass on 1.9 [docs/source/upgrade-2.0.rst:34-35]()
2. **Upgrade to cocotb 2.0:** `pip install --upgrade cocotb~=2.0.0`
3. **Run tests to identify failures** caused by removed APIs [docs/source/upgrade-2.0.rst:37-39]()
4. **Apply fixes** from the sections below
5. **Repeat** until all tests pass

**Sources:** [docs/source/upgrade-2.0.rst:10-49]()

---

## API Migration Overview

The following table maps removed APIs to their replacements:

| Removed API | Replacement | Migration Complexity |
|-------------|-------------|---------------------|
| `cocotb.fork()` | `cocotb.start_soon()` | Low (behavior change) |
| `@cocotb.coroutine` | `async`/`await` syntax | Medium |
| `BinaryValue` | `LogicArray` / `Logic` | High (API overhaul) |
| `TestFactory` | `@cocotb.parametrize` | Low |
| `Join(task)` | `await task` | Low |
| `Task.join()` | `await task` | Low |
| `Task.kill()` | `Task.cancel()` | Low (behavior change) |
| `Event.data` / `Event.name` | Adjacent variables | Low |

**Sources:** [docs/source/upgrade-2.0.rst:52-1007](), [src/cocotb/result.py:9-40]()

---

## Scheduler API Changes

### Replace `cocotb.fork` with `cocotb.start_soon`

Title: Fork vs Start Soon Scheduling

```mermaid
graph LR
    subgraph "Old API (cocotb 1.x)"
        FORK["cocotb.fork(coro)"]
        IMMEDIATE["Runs immediately<br/>until first await"]
    end
    
    subgraph "New API (cocotb 2.0)"
        START_SOON["cocotb.start_soon(coro)"]
        SCHEDULED["Scheduled to run<br/>'soon'"]
    end
    
    FORK -.replaced by.-> START_SOON
    FORK --> IMMEDIATE
    START_SOON --> SCHEDULED
```

#### Change Required

Replace all instances of `cocotb.fork()` with `cocotb.start_soon()`.

**Old code:**
```python
task = cocotb.fork(drive_clk())
```

**New code:**
```python
task = cocotb.start_soon(drive_clk())
```

#### Behavior Difference

`cocotb.fork()` ran the coroutine **immediately** until the first `await`, causing scheduler re-entrancy. `cocotb.start_soon()` **schedules** the coroutine to run soon, preventing re-entrancy bugs [docs/source/upgrade-2.0.rst:78-88]().

If your code depends on the coroutine running before the next line executes, add `await NullTrigger()` [docs/source/upgrade-2.0.rst:105-128]():

```python
cocotb.start_soon(hello_world())
await NullTrigger()  # Allow scheduled coroutines to run
```

#### Exception Handling Change

With `cocotb.fork()`, exceptions before the first `await` were thrown to the caller. With `cocotb.start_soon()`, exceptions are caught in the `Task` object [docs/source/upgrade-2.0.rst:141-171]():

**Old behavior:**
```python
try:
    task = cocotb.fork(has_exception())  # Exception thrown here
except NameError:
    pass  # Task object doesn't exist
```

**New behavior:**
```python
task = cocotb.start_soon(has_exception())  # No exception
try:
    await task  # Exception thrown here
except NameError:
    pass
```

**Sources:** [docs/source/upgrade-2.0.rst:52-172](), [src/cocotb/_test_manager.py:198-219]()

---

### Move from `@cocotb.coroutine` to `async`/`await`

Title: Coroutine Syntax Evolution

```mermaid
graph TB
    subgraph "Generator-based Coroutines (Removed)"
        DECO["@cocotb.coroutine"]
        DEF1["def function():"]
        YIELD["yield Trigger()"]
        YIELD_LIST["yield [Trigger1, Trigger2]"]
    end
    
    subgraph "Native Async Coroutines (Required)"
        ASYNC_DEF["async def function():"]
        AWAIT["await Trigger()"]
        FIRST["await First(Trigger1, Trigger2)"]
    end
    
    DECO -.remove.-> ASYNC_DEF
    DEF1 -.replace with.-> ASYNC_DEF
    YIELD -.replace with.-> AWAIT
    YIELD_LIST -.replace with.-> FIRST
```

#### Migration Steps

1. **Remove** `@cocotb.coroutine` decorator [docs/source/upgrade-2.0.rst:186]()
2. **Add** `async` keyword before `def` in function definition [docs/source/upgrade-2.0.rst:187]()
3. **Replace** `yield [triggers, ...]` with `await First(triggers, ...)` [docs/source/upgrade-2.0.rst:188]()
4. **Replace** all other `yield` with `await` [docs/source/upgrade-2.0.rst:189]()
5. **Remove** imports of `cocotb.coroutine`

**Old code:**
```python
@cocotb.coroutine
def my_driver():
    yield [RisingEdge(dut.clk), FallingEdge(dut.areset_n)]
    yield Timer(random.randint(10), 'ns')
```

**New code:**
```python
async def my_driver():
    await First(RisingEdge(dut.clk), FallingEdge(dut.areset_n))
    await Timer(random.randint(10), 'ns')
```

**Sources:** [docs/source/upgrade-2.0.rst:173-218]()

---

## Type System Changes

### Replace `BinaryValue` with `LogicArray` and `Logic`

The replacement of `BinaryValue` with `LogicArray` and `Logic` affects how signal values are read, written, and manipulated.

Title: Type System Mapping

```mermaid
graph TB
    subgraph "Old Type System (cocotb 1.x)"
        BV["BinaryValue"]
        BV_SINGLE["Single bit: BinaryValue"]
        BV_ARRAY["Multi-bit: BinaryValue"]
    end
    
    subgraph "New Type System (cocotb 2.0)"
        LOGIC["Logic<br/>(9-state single bit)"]
        LOGIC_ARRAY["LogicArray<br/>(fixed-size array)"]
    end
    
    BV_SINGLE -.replaced by.-> LOGIC
    BV_ARRAY -.replaced by.-> LOGIC_ARRAY
```

#### Construction Changes

| Old (BinaryValue) | New (LogicArray/Logic) |
|------------------|------------------------|
| `BinaryValue(10, 10)` | `LogicArray.from_unsigned(10, 10)` |
| `BinaryValue("1010", n_bits=4)` | `LogicArray("1010")` |
| `BinaryValue(-10, 8, binaryRepresentation=SIGNED)` | `LogicArray.from_signed(-10, 8)` |
| `BinaryValue(b"1234", bigEndian=True)` | `LogicArray.from_bytes(b"1234", byteorder="big")` |

#### Arithmetic Operations

`LogicArray` does **not** support arithmetic operations directly. Convert to `int` first [docs/source/upgrade-2.0.rst:412-428]():

**New code:**
```python
val = LogicArray.from_unsigned(12, 8)
val_int = val.to_unsigned()
result = 8 * val_int  # Convert first
val[:] = val_int * 3 # In-place update
```

**Sources:** [docs/source/upgrade-2.0.rst:220-611](), [docs/source/newsfragments/5222.feature.rst:1]()

---

### Handle Value Type Changes

Handles to simulator objects now return `LogicArray`, `Logic`, or `Array` instead of `BinaryValue`.

Title: Handle Return Type Evolution

```mermaid
graph TB
    subgraph "Simulator Handle Types"
        SCALAR["Scalar Logic<br/>(signal clk)"]
        ARRAY_LOGIC["Array of Logic<br/>(signal[7:0] data)"]
        PACKED["Packed Object<br/>(struct/union)"]
    end
    
    subgraph "cocotb 1.x (.value)"
        BV1["BinaryValue"]
        BV2["BinaryValue"]
        BV3["BinaryValue"]
    end
    
    subgraph "cocotb 2.0 (.value)"
        LOGIC["Logic"]
        LOGIC_ARRAY["LogicArray"]
        PACKED_OBJ["PackedObject"]
    end
    
    SCALAR --> BV1
    ARRAY_LOGIC --> BV2
    PACKED --> BV3
    
    BV1 -.replaced by.-> LOGIC
    BV2 -.replaced by.-> LOGIC_ARRAY
    BV3 -.replaced by.-> PACKED_OBJ
```

**Note:** Verilog packed vectors, structs, and unions now map to `PackedObject` instead of `LogicArrayObject` [docs/source/newsfragments/5179.change.rst:1]().

**Sources:** [docs/source/upgrade-2.0.rst:612-708](), [docs/source/newsfragments/5179.change.rst:1]()

---

## Test Definition and Runner Changes

### Replace `TestFactory` with `@cocotb.parametrize`

`TestFactory` was removed in favor of the `@cocotb.parametrize` decorator [docs/source/upgrade-2.0.rst:710-725]().

**New code:**
```python
@cocotb.test()
@cocotb.parametrize(
    param_a=[1, 2, 3],
    param_b=["sample", "text"]
)
async def my_test(param_a, param_b):
    ...
```

### Runner API Updates
The `Runner` class in `cocotb_tools` has received several updates:
* Added `cwd` argument to `Runner.build()` [docs/source/newsfragments/5076.feature.rst:1]().
* Added `gui` and `pre_cmd` support for Aldec Riviera-Pro in `Runner.test()` [docs/source/newsfragments/5182.feature.rst:1](), [docs/source/newsfragments/5181.feature.rst:1]().

**Sources:** [docs/source/upgrade-2.0.rst:710-771](), [docs/source/newsfragments/5076.feature.rst:1](), [docs/source/newsfragments/5182.feature.rst:1]()

---

## Task and Trigger Management

### Replace `Task.kill()` with `Task.cancel()`

`Task.cancel()` is now the preferred way to stop a task. Attempting to cancel the currently running task will throw a `RuntimeError` [docs/source/newsfragments/5162.change.rst:1]().

**New code:**
```python
task = cocotb.start_soon(my_coro())
task.cancel() # Schedules cancellation
await NullTrigger() # Task stops here
```

### Trigger Enhancements
* `with_timeout` now supports any `awaitable` [docs/source/newsfragments/5205.feature.rst:1]().
* `Join(task)` is removed; use `await task` or `await task.complete` [docs/source/upgrade-2.0.rst:824-840]().

**Sources:** [docs/source/upgrade-2.0.rst:909-1007](), [docs/source/newsfragments/5162.change.rst:1](), [docs/source/newsfragments/5205.feature.rst:1](), [src/cocotb/_test_manager.py:119-128]()

---

## Migration Checklist

- [ ] **Step 1 Preparation**
  - [ ] Upgrade to cocotb 1.9
  - [ ] Resolve all deprecation warnings [src/cocotb/_deprecation.py:1-20]()
- [ ] **Scheduler APIs**
  - [ ] Replace `cocotb.fork()` with `cocotb.start_soon()` [src/cocotb/_test_manager.py:198-219]()
  - [ ] Replace `@cocotb.coroutine` with `async def` [docs/source/upgrade-2.0.rst:186-187]()
- [ ] **Type System**
  - [ ] Replace `BinaryValue` with `LogicArray`/`Logic` [docs/source/upgrade-2.0.rst:220-611]()
  - [ ] Update Verilog packed structs to use `PackedObject` [docs/source/newsfragments/5179.change.rst:1]()
- [ ] **Test Definition**
  - [ ] Replace `TestFactory` with `@cocotb.parametrize` [docs/source/upgrade-2.0.rst:710-725]()
- [ ] **Task Management**
  - [ ] Replace `task.kill()` with `task.cancel()` [docs/source/newsfragments/5162.change.rst:1]()
  - [ ] Replace `Join(task)` with `await task` [docs/source/upgrade-2.0.rst:824-840]()

**Sources:** [docs/source/upgrade-2.0.rst:1-1700](), [src/cocotb/_test_manager.py:32-196]()

---

# Page: Deprecated APIs

# Deprecated APIs

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [docs/source/newsfragments/5395.removal.rst](docs/source/newsfragments/5395.removal.rst)
- [docs/source/upgrade-2.0.rst](docs/source/upgrade-2.0.rst)
- [noxfile.py](noxfile.py)
- [pyproject.toml](pyproject.toml)
- [src/cocotb/_deprecation.py](src/cocotb/_deprecation.py)
- [src/cocotb/_test_manager.py](src/cocotb/_test_manager.py)
- [src/cocotb/result.py](src/cocotb/result.py)
- [src/cocotb/task.py](src/cocotb/task.py)
- [src/cocotb/triggers.py](src/cocotb/triggers.py)
- [src/cocotb_tools/pytest/_compat.py](src/cocotb_tools/pytest/_compat.py)
- [src/cocotb_tools/pytest/_fixture.py](src/cocotb_tools/pytest/_fixture.py)
- [src/cocotb_tools/pytest/_regression.py](src/cocotb_tools/pytest/_regression.py)
- [src/cocotb_tools/pytest/_test.py](src/cocotb_tools/pytest/_test.py)
- [tests/test_cases/test_cocotb/Makefile](tests/test_cases/test_cocotb/Makefile)
- [tests/test_cases/test_cocotb/test_deprecated.py](tests/test_cases/test_cocotb/test_deprecated.py)
- [tests/test_cases/test_cocotb/test_edge_triggers.py](tests/test_cases/test_cocotb/test_edge_triggers.py)
- [tests/test_cases/test_cocotb/test_scheduler.py](tests/test_cases/test_cocotb/test_scheduler.py)
- [tests/test_cases/test_cocotb/test_timing_triggers.py](tests/test_cases/test_cocotb/test_timing_triggers.py)
- [uv.lock](uv.lock)

</details>



This page provides a comprehensive reference of deprecated APIs in cocotb, their replacements, and migration examples. Deprecated APIs are managed via the `_deprecation.py` mechanism and are removed in major version releases.

---

## Overview of Deprecation Mechanism

Cocotb uses a centralized deprecation mechanism defined in `src/cocotb/_deprecation.py` to notify users of outdated APIs. This mechanism ensures that:
1. Users receive a `DeprecationWarning` when calling an outdated function or accessing a deprecated attribute.
2. The warning includes the version in which the API was deprecated and the recommended replacement.
3. Tests in `tests/test_cases/test_cocotb/test_deprecated.py` verify that these warnings are emitted and that the APIs still function until their eventual removal.

### Version-Specific Behavior
*   **Cocotb 1.x**: APIs are marked as deprecated and emit warnings.
*   **Cocotb 2.0**: Major removal of APIs deprecated during the 1.x lifecycle (e.g., `cocotb.fork`, `TestFactory`, `BinaryValue`).

**Sources:** [src/cocotb/_deprecation.py:1-30](), [docs/source/upgrade-2.0.rst:17-47](), [tests/test_cases/test_cocotb/test_deprecated.py:1-10]()

---

## Task Management APIs

### `cocotb.fork()` → `cocotb.start_soon()`

**Deprecated in:** cocotb 1.6  
**Removed in:** cocotb 2.0

The `cocotb.fork()` function was replaced with `cocotb.start_soon()` to prevent scheduler re-entrancy issues. `fork()` executed the coroutine immediately until the first `await`, which could cause non-deterministic behavior and complex bugs.

**Migration Example:**

```python
# Old way (Removed in 2.0)
task = cocotb.fork(my_coro())

# New way
task = cocotb.start_soon(my_coro())
# If you need immediate execution of the first step:
await cocotb.triggers.NullTrigger() 
```

**Sources:** [docs/source/upgrade-2.0.rst:52-136](), [src/cocotb/task.py:75-78]()

---

### `Join()` Trigger and `Task.join()` → Await `Task` Directly

**Deprecated in:** cocotb 1.9  
**Removed in:** cocotb 2.0

The `Join` trigger and `Task.join()` method have been deprecated. Cocotb `Task` objects are now directly awaitable, returning the result of the coroutine.

```mermaid
graph LR
    subgraph "Natural Language Space"
        JoinTask["'Wait for a task to finish'"]
    end

    subgraph "Code Entity Space"
        direction TB
        OldJoin["cocotb.triggers.Join"]
        OldMethod["cocotb.task.Task.join()"]
        NewAwait["await cocotb.task.Task"]
    end

    JoinTask --> OldJoin
    JoinTask --> OldMethod
    OldJoin -. "deprecated" .-> NewAwait
    OldMethod -. "deprecated" .-> NewAwait
```

**Migration Example:**

```python
# Deprecated
from cocotb.triggers import Join
await Join(task)
# OR
await task.join()

# Recommended
await task
```

**Sources:** [src/cocotb/triggers.py:65-75](), [tests/test_cases/test_cocotb/test_deprecated.py:89-134](), [src/cocotb/task.py:36-43]()

---

## Type System APIs

### `BinaryValue` → `LogicArray` and `Logic`

**Deprecated in:** cocotb 1.8  
**Removed in:** cocotb 2.0

`BinaryValue` was the legacy way to handle multi-state logic. It has been replaced by the more robust `LogicArray` and `Logic` types in the `cocotb.types` module.

| Feature | `BinaryValue` (Deprecated) | `LogicArray` / `Logic` (Replacement) |
| :--- | :--- | :--- |
| **Unsigned** | `val.integer` | `val.to_unsigned()` |
| **Signed** | `val.signed_integer` | `val.to_signed()` |
| **String** | `val.binstr` | `str(val)` |
| **Bytes** | `val.buff` | `val.to_bytes()` |

**Sources:** [docs/source/upgrade-2.0.rst:220-610](), [tests/test_cases/test_cocotb/test_deprecated.py:72-80]()

---

### Handle Type Casting

**Deprecated in:** cocotb 2.0

Directly casting a simulator handle to `int()`, `str()`, or `float()` is deprecated. Users should access the `.value` attribute of the handle, which returns a cocotb type (like `LogicArray` or `float`), and then use the appropriate conversion method.

```python
# Deprecated
val = int(dut.my_signal)

# Recommended
val = dut.my_signal.value.to_unsigned()
```

**Sources:** [tests/test_cases/test_cocotb/test_deprecated.py:54-86](), [tests/test_cases/test_cocotb/test_deprecated.py:154-161]()

---

## Test Parametrization APIs

### `TestFactory` → `@cocotb.parametrize`

**Deprecated in:** cocotb 1.8  
**Removed in:** cocotb 2.0

`TestFactory` was used to programmatically generate tests. This is now handled by the `@cocotb.parametrize` decorator, which integrates better with test discovery and provides cleaner naming.

```mermaid
graph TB
    subgraph "Legacy Generation"
        TF["cocotb.regression.TestFactory"]
        TF_Add["add_option()"]
        TF_Gen["generate_tests()"]
    end

    subgraph "Modern Parametrization"
        P["cocotb.parametrize"]
        T["cocotb.test"]
    end

    TF --> TF_Add
    TF_Add --> TF_Gen
    TF_Gen -. "replaced by" .-> P
    P --> T
```

**Migration Example:**

```python
# Deprecated
tf = TestFactory(my_test)
tf.add_option("param", [1, 2])
tf.generate_tests()

# Recommended
@cocotb.test()
@cocotb.parametrize(param=[1, 2])
async def my_test(dut, param):
    ...
```

**Sources:** [tests/test_cases/test_cocotb/test_deprecated.py:30-52](), [docs/source/upgrade-2.0.rst:710-770]()

---

## Trigger and Synchronization APIs

### `Event.data` and `Event.set(data)`

**Deprecated in:** cocotb 1.9  
**Removed in:** cocotb 2.0

The ability to pass data through an `Event` has been removed to match the `asyncio.Event` API. Users should use a separate variable or a queue to pass data between coroutines.

**Sources:** [tests/test_cases/test_cocotb/test_deprecated.py:137-151](), [docs/source/upgrade-2.0.rst:772-822]()

### Time Units and Positional Arguments

**Deprecated in:** cocotb 1.9  
**Removed in:** cocotb 2.0

The `units` keyword argument in `Timer`, `Clock`, and simulation time utilities is deprecated. The unit should now be passed as a positional argument.

| Deprecated | Replacement |
| :--- | :--- |
| `Timer(10, units="ns")` | `Timer(10, "ns")` |
| `Clock(dut.clk, 10, units="ns")` | `Clock(dut.clk, 10, "ns")` |
| `get_sim_time(units="ps")` | `get_sim_time("ps")` |

**Sources:** [tests/test_cases/test_cocotb/test_deprecated.py:207-220](), [tests/test_cases/test_cocotb/test_timing_triggers.py:73-85]()

---

## Summary Table of Deprecations

| API | Replacement | Version Deprecated |
| :--- | :--- | :--- |
| `cocotb.fork()` | `cocotb.start_soon()` | 1.6 |
| `@cocotb.coroutine` | `async def` | 1.7 |
| `cocotb.triggers.Edge` | `RisingEdge` or `FallingEdge` | 1.7 |
| `cocotb.regression.TestFactory` | `@cocotb.parametrize` | 1.8 |
| `cocotb.triggers.Join` | `await task` | 1.9 |
| `cocotb.task.Task.kill()` | `cocotb.task.Task.cancel()` | 1.9 |
| `cocotb.result.TestSuccess` | Standard assertions | 1.9 |
| `dut.signal.setimmediatevalue()` | `dut.signal.value = Immediate(v)` | 2.0 |

**Sources:** [tests/test_cases/test_cocotb/test_deprecated.py:1-248](), [docs/source/upgrade-2.0.rst:1-1000](), [src/cocotb/task.py:72-78]()

---

# Page: Glossary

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