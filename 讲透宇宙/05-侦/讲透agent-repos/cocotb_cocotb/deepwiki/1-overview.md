<!-- source: DeepWiki mcp.deepwiki.com · repo cocotb/cocotb · page 1 Overview · fetched 2026-11-19 -->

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

