# Page: Introduction to Ramulator2

# Introduction to Ramulator2

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [LICENSE](LICENSE)
- [README.md](README.md)

</details>



## Purpose and Scope

Ramulator 2.1 is a modern, modular, and extensible cycle-accurate DRAM simulator. It is the successor of Ramulator 1.0 and a major overhaul of Ramulator 2.0, designed to enable rapid implementation and evaluation of design changes in memory controllers and DRAM. The simulator is intended to support research in improving performance, security (e.g., RowHammer), and reliability of memory systems. Ramulator 2.1 features a clean C++ codebase with a unique Python-based Domain Specific Language (DSL) architecture for configuration and code generation.

**Sources:** [README.md:16-19](), [README.md:30-36]()

## What is Ramulator 2.1?

Ramulator 2.1 models the complete DRAM-based memory system with high fidelity. It can operate as a standalone simulator driven by memory traces or as a library integrated into larger systems like gem5.

The simulator distinguishes itself through several high-level capabilities:
- **Python-First Configuration**: Simulations are defined using a Python DSL, allowing for programmatic construction of complex memory hierarchies [README.md:160-184]().
- **Automated Code Generation**: DRAM standards are defined in Python and transpiled into optimized C++ code, reducing manual boilerplate [README.md:77-82]().
- **Comprehensive Standard Support**: Includes modern standards such as DDR5, LPDDR6, HBM3/4, and GDDR7 [README.md:24-28]().
- **Cycle-Accurate Modeling**: Detailed state machines and timing constraints for every DRAM command.

**Sources:** [README.md:16-22](), [README.md:24-28]()

## Key Features

### Python DSL & Component System
Unlike previous versions that relied solely on YAML/JSON, Ramulator 2.1 uses a Python DSL to define the system. Every major block (Frontend, Controller, DRAM) is a `Component` with associated `Param` attributes. These are defined in Python, but their logic is executed in C++ for performance.

### Automated DRAM CodeGen
DRAM device models are no longer manually written in C++. Instead, researchers define the levels (Bank, Rank, etc.), commands, and timing constraints in Python. A `codegen.py` script then generates the corresponding C++ `DRAMSpec` classes.

### Built-in RowHammer Defense Suite
Ramulator 2.1 includes an extensive library of RowHammer mitigation plugins, including BlockHammer, AQUA, TWiCe, and Graphene.

### Advanced Trace Visualization
A Nuxt.js and WebGL-based visualizer allows researchers to view command-level DRAM activity in real-time or from recorded binary traces (`.ram2bin`).

**Sources:** [README.md:18-22](), [README.md:49-50](), [README.md:77-82]()

## Supported DRAM Standards

Ramulator 2.1 provides DRAM device and memory controller models for the following standards:

| Category | Supported Standards |
|----------|---------------------|
| **DDR**  | DDR3, DDR4, DDR5 |
| **LPDDR**| LPDDR5, LPDDR6 |
| **GDDR** | GDDR6, GDDR7 |
| **HBM**  | HBM1, HBM2, HBM3, HBM4 |

**Sources:** [README.md:24-28]()

## System Architecture

The following diagram illustrates the structural organization of Ramulator 2.1, highlighting the bridge between the Python DSL and the C++ simulation engine.

### Structural Organization: DSL to Execution

```mermaid
graph TB
    subgraph Python_DSL["Python DSL Space (python/ramulator/)"]
        DSL_Config["Simulation Script<br/>(e.g., example_config.py)"]
        DSL_DRAM["DRAMStandard<br/>(dram.py)"]
        DSL_Comp["Component/Param<br/>(base.py)"]
    end

    subgraph Codegen_Bridge["Codegen & Binding Bridge"]
        CodeGen["codegen.py"]
        Nanobind["Nanobind C++ Wrappers"]
    end

    subgraph CPP_Engine["C++ Simulation Engine (src/)"]
        Simulation["Simulation Class<br/>(simulation.cpp)"]
        IFrontEnd["IFrontEnd<br/>(frontend.h)"]
        IMemorySystem["IMemorySystem<br/>(memory_system.h)"]
        
        subgraph MemSys_Impl["Memory System Components"]
            Controller["IDRAMController<br/>(controller.h)"]
            DRAMSpec["DRAMSpec<br/>(Generated C++)"]
            Plugins["IControllerPlugin<br/>(plugin.h)"]
        end
    end

    DSL_Config --> DSL_Comp
    DSL_DRAM --> CodeGen
    CodeGen --> DRAMSpec
    DSL_Comp --> Nanobind
    Nanobind --> Simulation
    
    Simulation --> IFrontEnd
    Simulation --> IMemorySystem
    IMemorySystem --> Controller
    Controller --> DRAMSpec
    Controller --> Plugins
```

**Sources:** [README.md:39-42](), [README.md:160-184](), [README.md:77-82]()

## Code Entity Mapping

The following diagram maps high-level system concepts to their specific C++ and Python code entities to assist in codebase navigation.

### Natural Language to Code Entity Mapping

```mermaid
graph LR
    subgraph Concepts["System Concept"]
        Request_Flow["Memory Request"]
        Addr_Trans["Address Mapping"]
        Scheduling["Command Scheduling"]
        Timing["DRAM Timing Constraints"]
        Defenses["Security Plugins"]
    end

    subgraph Code_Entities["Code Entities (C++ / Python)"]
        Request_Struct["struct Request<br/>(src/base/request.h)"]
        IAddrMapper["IAddrMapper<br/>(src/addr_mapper/addr_mapper.h)"]
        IScheduler["IScheduler<br/>(src/dram_controller/scheduler.h)"]
        TimingDSL["TimingConstraint DSL<br/>(python/ramulator/dram.py)"]
        IPlugin["IControllerPlugin<br/>(src/dram_controller/plugin.h)"]
    end

    Request_Flow --- Request_Struct
    Addr_Trans --- IAddrMapper
    Scheduling --- IScheduler
    Timing --- TimingDSL
    Defenses --- IPlugin
```

**Sources:** [README.md:39-42](), [README.md:168-184]()

## Verification and Testing

Ramulator 2.1 includes a robust validation pipeline to ensure timing accuracy and performance fidelity.

- **Smoke Tests**: Sanity checks for all supported DRAM standards.
- **Device Timing Tests**: A `DeviceUnderTest` harness that verifies command readiness against JEDEC specifications.
- **Latency-Throughput Sweeps**: Automated scripts that sweep injection rates to verify modeling fidelity against theoretical peak bandwidth.
- **Pytest Framework**: Comprehensive test suites located in `tests/`.

**Sources:** [README.md:106-111](), [README.md:33-35]()

## Getting Started

### Quick Build
Ramulator 2.1 uses CMake and requires a C++20 compiler.

```bash
mkdir -p build
cd build
cmake ..
make -j
cd ..
pip install -e .
```

### Running a Simulation
The primary way to run Ramulator 2.1 is via a Python configuration script:

```bash
python3 examples/example_config.py
```

**Sources:** [README.md:67-75](), [README.md:135-141]()

---

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CMakeLists.txt](CMakeLists.txt)
- [examples/example_config.py](examples/example_config.py)
- [examples/traces/example_inst.trace](examples/traces/example_inst.trace)
- [pyproject.toml](pyproject.toml)
- [requirements-dev.txt](requirements-dev.txt)

</details>



This document guides you through installing Ramulator 2.1, building it from source, and running your first simulation using the Python DSL workflow. Ramulator 2.1 introduces a Python-first architecture where DRAM standards and system configurations are defined in Python and transpiled to C++ for high-performance simulation.

---

## Prerequisites

### Compiler & Environment
Ramulator 2.1 requires a C++20-capable compiler and a modern Python environment.
*   **C++ Compiler**: `g++-12`+ or `clang++-15`+ (Required for C++20 features) [CMakeLists.txt:22-23]().
*   **Python**: Version 3.10 or higher [CMakeLists.txt:57](), [pyproject.toml:4]().
*   **Build System**: CMake 3.14+ [CMakeLists.txt:1]().

### External Dependencies
The build system uses CMake `FetchContent` to automatically manage dependencies. You do not need to install these manually:
*   **yaml-cpp**: For parsing exported configuration files [CMakeLists.txt:34-40]().
*   **fmt**: For fast, type-safe C++ formatting [CMakeLists.txt:45-51]().
*   **nanobind**: For creating high-performance Python/C++ bindings [CMakeLists.txt:60-66]().

**Sources:** [CMakeLists.txt:1-68](), [pyproject.toml:1-5]()

---

## Building from Source

Ramulator 2.1 uses a multi-stage build process. First, it runs a **codegen** step where Python DRAM specifications are transpiled into C++ code. Then, it compiles the C++ core and the Python extension module.

### Installation Steps

```bash
# 1. Clone the repository
git clone https://github.com/CMU-SAFARI/ramulator2
cd ramulator2

# 2. Install Python dependencies
pip install -e .
pip install -r requirements-dev.txt

# 3. Configure and build
mkdir build && cd build
cmake ..
make -j$(nproc)
```

### Build Artifacts
The build produces the following key files:
*   **`ramulator.so`**: The core C++ shared library [CMakeLists.txt:73-76]().
*   **`_ramulator.so`**: The nanobind module located in `python/ramulator/`, allowing you to `import ramulator` in Python [CMakeLists.txt:113-118]().

For a deep dive into the build stages and compilation options, see [Build System & Dependencies](#2.1).

**Sources:** [CMakeLists.txt:73-126](), [pyproject.toml:7-12]()

---

## Running Your First Simulation

Ramulator 2.1 simulations are typically driven by Python scripts. This allows for dynamic configuration and direct access to simulation statistics within a Python environment.

### The Python DSL Workflow
The following diagram illustrates how a Python script interacts with the C++ simulation engine.

```mermaid
graph TD
    subgraph "Natural Language Space"
        UserScript["Python Simulation Script"]
        Config["Simulation Configuration"]
        Stats["Runtime Statistics"]
    end

    subgraph "Code Entity Space"
        UserScript --> DSL["ramulator.dram.DDR4()"]
        DSL --> SimClass["ramulator.Simulation"]
        SimClass --> CPP_Core["_ramulator (C++ Extension)"]
        CPP_Core --> MemSys["IMemorySystem"]
        CPP_Core --> Frontend["IFrontEnd"]
        SimClass --> StatDict["sim.stats (Python Dict)"]
    end

    [examples/example_config.py:3-32]()
    [src/ramulator/python/bindings.cpp:1-20]()
```
**Diagram: Python DSL to C++ Core Association**

### Running the Example
You can run the provided example script which simulates a DDR4 memory system with an out-of-order CPU frontend:

```bash
# From the project root
python3 examples/example_config.py
```

### Basic Usage Pattern
A typical simulation script follows these steps:
1.  **Define Frontend**: Setup the request generator (e.g., `SimpleO3` with a trace file) [examples/example_config.py:6-11]().
2.  **Define DRAM**: Select a standard and organization (e.g., `DDR4` with `DDR4_8Gb_x8`) [examples/example_config.py:14]().
3.  **Define Controller**: Configure the scheduler, refresh manager, and address mapper [examples/example_config.py:16-22]().
4.  **Instantiate Simulation**: Create the `ramulator.Simulation` object and call `.run()` [examples/example_config.py:31-32]().
5.  **Extract Stats**: Access results via the `.stats` dictionary [examples/example_config.py:35]().

For a step-by-step walkthrough of the example script and trace format, see [Running Your First Simulation](#2.2).

**Sources:** [examples/example_config.py:1-50](), [examples/traces/example_inst.trace:1-9]()

---

## Core Component Mapping

Ramulator 2.1 maps Python DSL definitions to C++ implementations using a factory pattern.

| Component Type | Python DSL Class | C++ Base Class / Interface |
| :--- | :--- | :--- |
| **Frontend** | `ramulator.frontend.SimpleO3` | `IFrontEnd` |
| **Memory System** | `ramulator.memory_system.GenericDRAM` | `IMemorySystem` |
| **DRAM Device** | `ramulator.dram.DDR4` | `DRAMSpec` (Generated) |
| **Controller** | `ramulator.controller.GenericDDR` | `IDRAMController` |
| **Scheduler** | `ramulator.scheduler.FRFCFS` | `IScheduler` |
| **Addr Mapper** | `ramulator.addr_mapper.RoBaRaCoCh` | `IAddrMapper` |

### Simulation Data Flow

```mermaid
sequenceDiagram
    participant P as Python Script
    participant S as ramulator.Simulation
    participant F as IFrontEnd (C++)
    participant M as IMemorySystem (C++)
    participant C as IDRAMController (C++)

    P->>S: sim.run()
    loop Every Tick
        S->>F: tick()
        F->>M: send(Request)
        M->>C: enqueue(Request)
        S->>M: tick()
        C->>C: schedule & issue to DRAM
    end
    S-->>P: return stats dict
```
**Diagram: Simulation Component Interaction**

**Sources:** [examples/example_config.py:6-32](), [CMakeLists.txt:85-99]()

---

## Next Steps

*   **[Build System & Dependencies](#2.1)**: Learn about the `codegen` process and how to customize the C++ build.
*   **[Running Your First Simulation](#2.2)**: Detailed breakdown of configuration parameters and statistics output.
*   **[Python DSL & Component System](#3)**: Understand how to create custom memory configurations and new DRAM standards.

---

# Page: Build System & Dependencies

# Build System & Dependencies

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.clang-format](.clang-format)
- [CMakeLists.txt](CMakeLists.txt)
- [pyproject.toml](pyproject.toml)

</details>



This page details the Ramulator 2.1 build system, which utilizes CMake for C++ compilation and a custom Python-based code generation pipeline. Ramulator 2.1 introduces a hybrid architecture where DRAM standards are defined in Python and transpiled to C++ during the build process.

---

## Overview

Ramulator 2.1 uses CMake (minimum version 3.14) to manage its build process [CMakeLists.txt:1-7](). The system is designed to handle three main tasks:
1.  **Dependency Management**: Automatically fetching and configuring external C++ libraries.
2.  **Code Generation**: Running the `codegen` step to transpile Python DRAM specifications into C++ source files.
3.  **Hybrid Compilation**: Building the core C++ shared library and the Python bindings (`nanobind`).

### Build System Data Flow

The following diagram illustrates how the build system processes source files and dependencies to produce the final artifacts.

**Build System Pipeline**
```mermaid
graph TD
    subgraph "Input Space"
        PyDSL["Python DRAM DSL<br/>(python/ramulator/dram)"]
        CppSrc["C++ Source Files<br/>(src/ramulator)"]
        Deps["External Dependencies<br/>(FetchContent)"]
    end

    subgraph "Build Process"
        Codegen["'codegen' Target<br/>(python -m ramulator codegen)"]
        ClangFmt["'codegen_format' Target<br/>(clang-format)"]
        CMake["CMake Build Engine<br/>(CXX 20)"]
    end

    subgraph "Output Space"
        GenCpp["Generated C++ Impls<br/>(src/ramulator/dram/impl/*.cpp)"]
        LibRam["libramulator.so<br/>(Shared Library)"]
        PyBind["_ramulator.so<br/>(Python Extension)"]
    end

    PyDSL --> Codegen
    Codegen --> GenCpp
    GenCpp --> ClangFmt
    ClangFmt --> CMake
    CppSrc --> CMake
    Deps --> CMake
    CMake --> LibRam
    CMake --> PyBind
```
**Sources:** [CMakeLists.txt:87-126](), [pyproject.toml:20-25]()

---

## External Dependencies

Ramulator 2.1 leverages CMake's `FetchContent` module to automatically download and build dependencies. This ensures a consistent environment without requiring manual installation of libraries [CMakeLists.txt:27-29]().

| Dependency | Purpose | Version/Tag |
| :--- | :--- | :--- |
| **yaml-cpp** | Parsing exported YAML configuration files [CMakeLists.txt:30-42]() | `yaml-cpp-0.9.0` |
| **fmt** | Modern C++ text formatting [CMakeLists.txt:44-53]() | `10.2.1` |
| **nanobind** | High-performance Python/C++ bindings [CMakeLists.txt:59-67]() | `v2.4.0` |

### Configuration Options
The build can be customized using standard CMake flags:
*   `CMAKE_BUILD_TYPE`: Defaults to `Release`. Setting to `Debug` enables the `RAMULATOR_DEBUG` macro [CMakeLists.txt:10-15]().
*   `RAMULATOR_PYTHON_BINDINGS`: Enables/disables the Python interface (Default: `ON`). Requires Python 3.10+ [CMakeLists.txt:55-57]().

---

## The Codegen Pre-compilation Step

A critical component of Ramulator 2.1 is the `codegen` target. Because DRAM standards (like DDR5 or LPDDR6) are defined using a Python DSL for flexibility, they must be converted to C++ for performance during simulation.

### Codegen Implementation
The `codegen` target executes the following command:
`PYTHONPATH=./python python3 -m ramulator codegen --src-dir src/ramulator` [CMakeLists.txt:92-99]().

1.  **DRAM Transpilation**: It reads the Python DRAM specifications and generates corresponding `.cpp` and `.h` files in `src/ramulator/dram/impl/`.
2.  **Formatting**: If `clang-format` is detected on the system, the `codegen_format` target is triggered to ensure the generated C++ code adheres to the project's style guide [CMakeLists.txt:100-111]().
3.  **Dependency Tracking**: The `ramulator` library target depends on `codegen_format`, ensuring that any changes to Python DRAM models trigger a C++ rebuild [CMakeLists.txt:107]().

**Codegen Entity Mapping**
```mermaid
graph LR
    subgraph "Natural Language Space"
        Standard["DRAM Standard Definition"]
        Timing["Timing Constraints"]
    end

    subgraph "Code Entity Space (Python)"
        PyDSL["DRAMStandard Class"]
        TC["TimingConstraint DSL"]
    end

    subgraph "Code Entity Space (C++)"
        GenSpec["Generated DRAMSpec Subclass"]
        GenEnum["Generated Command/State Enums"]
    end

    Standard -- "Defined in" --> PyDSL
    Timing -- "Expressed via" --> TC
    PyDSL -- "ramulator codegen" --> GenSpec
    TC -- "ramulator codegen" --> GenEnum
```
**Sources:** [CMakeLists.txt:92-111](), [pyproject.toml:20-25]()

---

## Python Bindings & Targets

Ramulator 2.1 is primarily interacted with through Python. The build system creates two specialized Python extension modules using `nanobind`.

### Primary Targets
1.  **`ramulator` (Shared Library)**: The core C++ engine linked with `fmt` and `yaml-cpp` [CMakeLists.txt:73-83]().
2.  **`_ramulator` (Python Module)**: The nanobind wrapper for the main simulator, compiled from `src/ramulator/python/bindings.cpp` [CMakeLists.txt:113-118]().
3.  **`_ramulator_test` (Test Harness)**: A specialized binding for unit testing, compiled from `tests/utils/test_harness.cpp` [CMakeLists.txt:120-125]().

### Compilation Environment
The project requires C++20 [CMakeLists.txt:22](). It uses `-fPIC` (Position Independent Code) to allow the C++ library to be loaded as a Python module [CMakeLists.txt:17]().

**Target Relationship Diagram**
```mermaid
graph TD
    subgraph "C++ Binaries"
        libram["ramulator (Shared Lib)"]
    end

    subgraph "Python Extensions"
        _ram["_ramulator.so"]
        _test["_ramulator_test.so"]
    end

    subgraph "Source Files"
        Binds["bindings.cpp"]
        Harness["test_harness.cpp"]
    end

    libram --> _ram
    libram --> _test
    Binds --> _ram
    Harness --> _test

    style libram stroke-dasharray: 5 5
```
**Sources:** [CMakeLists.txt:73-83](), [CMakeLists.txt:113-126]()

---

## Python Project Metadata

The `pyproject.toml` file defines the Python environment requirements.
*   **Dependencies**: Requires `pyyaml` for configuration handling [pyproject.toml:5]().
*   **Tooling**: Uses `ruff` for linting and formatting, with specific exclusions for generated DRAM files to prevent linting conflicts with the codegen output [pyproject.toml:14-35]().

**Sources:** [pyproject.toml:1-35]()

---

# Page: Running Your First Simulation

# Running Your First Simulation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/example_config.py](examples/example_config.py)
- [examples/traces/example_inst.trace](examples/traces/example_inst.trace)
- [python/ramulator/__main__.py](python/ramulator/__main__.py)

</details>



## Purpose and Scope

This page describes how to run Ramulator 2.1 using the Python DSL (Domain Specific Language) architecture. In version 2.1, simulations are typically driven by Python scripts that define the hardware hierarchy and execution parameters. This workflow replaces the pure YAML-based execution of earlier versions with a more flexible, programmatic approach for memory system research and benchmarking.

---

## The Python Configuration Workflow

Ramulator 2.1 uses a Python-first configuration system. Instead of manually writing complex YAML files, you create a Python script (e.g., `example_config.py`) that instantiates components. These components are then automatically converted into a configuration tree that the C++ backend understands.

### Step-by-Step Execution Flow

The simulation lifecycle in a typical script follows these stages:
1.  **Frontend Configuration**: Define the request generator (e.g., an out-of-order CPU model).
2.  **DRAM Configuration**: Define the DRAM standard, organization, and timing presets.
3.  **Controller Configuration**: Set up the memory controller with scheduling, refresh, and mapping policies.
4.  **Memory System Assembly**: Combine controllers into a memory system.
5.  **Execution**: Instantiate `ramulator.Simulation` and call `.run()`.

**Sources:** [examples/example_config.py:1-32]()

---

## Component Mapping and Implementation

The following diagram bridges the Python DSL entities to their underlying C++ implementations and functional roles.

```mermaid
graph TD
    subgraph "Python DSL (User Script)"
        P_FE["ramulator.frontend.SimpleO3"]
        P_DRAM["ramulator.dram.DDR4"]
        P_CTRL["ramulator.controller.GenericDDR"]
        P_MEM["ramulator.memory_system.GenericDRAM"]
    end

    subgraph "C++ Backend (Simulation Engine)"
        C_FE["IFrontEnd (Interface)"]
        C_DRAM["IDRAM (Interface)"]
        C_CTRL["IController (Interface)"]
        C_MS["IMemorySystem (Interface)"]
        
        P_FE -- "configures" --> C_FE
        P_DRAM -- "specifies" --> C_DRAM
        P_CTRL -- "implements" --> C_CTRL
        P_MEM -- "manages" --> C_MS
    end

    subgraph "Data Flow"
        Trace["example_inst.trace"] --> P_FE
        P_FE -- "Request" --> P_MEM
        P_MEM -- "Route" --> P_CTRL
        P_CTRL -- "Command" --> P_DRAM
    end
```
**Sources:** [examples/example_config.py:6-28](), [python/ramulator/__main__.py:21-29]()

---

## Detailed Walkthrough: `example_config.py`

### 1. Frontend Setup
The frontend simulates the source of memory requests. In the example, `SimpleO3` models a simple out-of-order core.
*   **Clock Ratio**: Set to 8, meaning the CPU runs 8x faster than the memory base clock [examples/example_config.py:7]().
*   **Traces**: Loads an instruction-level trace [examples/example_config.py:8]().
*   **Translation**: Uses `NoTranslation` with a defined `max_addr` to handle address space mapping [examples/example_config.py:10]().

### 2. DRAM and Controller Setup
The memory controller (`GenericDDR`) manages a specific DRAM device.
*   **DRAM**: A `DDR4` device is configured with `DDR4_8Gb_x8` organization and `DDR4_2400R` timing [examples/example_config.py:14]().
*   **Subsystems**: The controller is assigned an `FRFCFS` scheduler, an `AllBank` refresh manager, an `Open` row policy, and a `RoBaRaCoCh` (Row-Bank-Rank-Column-Channel) address mapper [examples/example_config.py:18-21]().

### 3. Memory System Integration
The `GenericDRAM` memory system acts as the top-level container for one or more controllers.
*   **Channel Mapping**: Uses `CacheLineInterleave` to distribute requests across controllers at cache-line granularity [examples/example_config.py:27]().
*   **Clock Ratio**: Set to 3 relative to the base simulation tick [examples/example_config.py:25]().

### 4. Running the Simulation
The `ramulator.Simulation` object ties the frontend and memory system together. Calling `sim.run()` enters the C++ simulation loop [examples/example_config.py:31-32]().

**Sources:** [examples/example_config.py:6-32]()

---

## CLI Usage Patterns

The `ramulator` module provides a multi-command CLI for different workflows.

| Command | Purpose |
| :--- | :--- |
| `python -m ramulator <script.py>` | Runs the simulation defined in the script. |
| `python -m ramulator run <script.py>` | Explicitly runs the simulation. |
| `python -m ramulator export <script.py>` | Generates a YAML/JSON config for pure C++ use without running Python. |
| `python -m ramulator codegen` | Transpiles Python DRAM specifications into C++ source code. |
| `python -m ramulator visualize` | Launches the Nuxt.js-based trace visualizer. |

**Sources:** [python/ramulator/__main__.py:1-15](), [python/ramulator/__main__.py:85-107]()

---

## Statistics and Output Analysis

After `sim.run()` completes, the `sim.stats` property contains a nested dictionary of all collected metrics.

### Common Statistics Fields
The controller statistics are located under `stats["memory_system"]["controller"]` [examples/example_config.py:41]().

| Statistic | Description |
| :--- | :--- |
| `cycles` | Total elapsed cycles for the controller. |
| `avg_read_latency` | Average cycles from request arrival to completion. |
| `num_read_reqs` | Total number of read requests processed. |
| `row_hits` | Number of requests that hit an already open row. |
| `row_conflicts` | Number of requests requiring a precharge of a different row. |

**Sources:** [examples/example_config.py:34-49]()

### Trace File Format
The instruction trace (`example_inst.trace`) used by `SimpleO3` contains lines with operation types and addresses:
```text
3 20734016
1 20846400
```
The first value represents the instruction/operation type, and the second is the memory address [examples/traces/example_inst.trace:1-9]().

---

## Exporting for Pure C++ Execution

If you need to run Ramulator in an environment without Python (e.g., a high-performance cluster or within another C++ project), you can export the configuration:

```bash
python -m ramulator export examples/example_config.py -o config.yaml
```

This uses `capture_config()` to traverse the Python object tree and serialize it into a standard YAML format [python/ramulator/__main__.py:31-64]().

**Sources:** [python/ramulator/__main__.py:31-64]()

---

# Page: Python DSL & Component System

# Python DSL & Component System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [python/ramulator/codegen.py](python/ramulator/codegen.py)
- [python/ramulator/components.py](python/ramulator/components.py)
- [python/ramulator/dram/spec.py](python/ramulator/dram/spec.py)
- [python/ramulator/export.py](python/ramulator/export.py)
- [python/ramulator/param.py](python/ramulator/param.py)

</details>



## Purpose and Scope

Ramulator 2.1 introduces a Python-first architecture where the entire simulation hierarchy and DRAM protocol specifications are defined in Python. This Domain Specific Language (DSL) replaces static C++ configurations with a dynamic, programmable environment for building memory systems. 

This page provides a high-level overview of how Python components map to C++ implementations and how DRAM standards are transpiled into optimized C++ code. For detailed coverage of individual topics, see:
- [Component & Param System](#3.1) — Details on the `Component` base class and parameter serialization.
- [DRAM DSL & Code Generation](#3.2) — Mechanics of the `DRAMStandard` DSL and `codegen.py`.
- [Config Export & CLI](#3.3) — Usage of the `ramulator` command-line interface and configuration capture.
- [C++ Interface & Factory Pattern](#3.4) — The C++ side of the component lifecycle and registration.

---

## Architecture Overview: Python-to-C++ Pipeline

Ramulator 2.1 utilizes a dual-layer approach. The **Configuration Layer** (Python) defines the structure and parameters of the simulation, while the **Execution Layer** (C++) handles the cycle-accurate simulation logic.

### Diagram: Python DSL to C++ Execution Flow

```mermaid
graph TD
    subgraph "Natural Language Space"
        UserSpec["User Simulation Script"]
        DRAMDef["DRAM Protocol Spec"]
    end

    subgraph "Python Entity Space (DSL)"
        Comp["class Component"]
        DRAMStd["class DRAMStandard"]
        CodeGen["codegen.py"]
    end

    subgraph "C++ Entity Space (Execution)"
        ConfigNode["class ConfigNode"]
        DRAMSpec["class DRAMSpec"]
        Factory["class Factory"]
        Impl["class Implementation"]
    end

    UserSpec -->|"instantiates"| Comp
    DRAMDef -->|"subclasses"| DRAMStd
    DRAMStd -->|"processed by"| CodeGen
    CodeGen -->|"generates"| DRAMSpec
    Comp -->|"to_config()"| ConfigNode
    ConfigNode -->|"passed to"| Factory
    Factory -->|"instantiates"| Impl
```

**Analysis:** Users write Python scripts to instantiate `Component` objects [python/ramulator/components.py:16-16](). These components are serialized via `to_config()` [python/ramulator/components.py:53-53]() into a dictionary format that the C++ `ConfigNode` consumes. Simultaneously, `DRAMStandard` definitions [python/ramulator/dram/spec.py:62-62]() are transpiled by `codegen.py` [python/ramulator/codegen.py:41-41]() into C++ `DRAMSpec` subclasses to ensure protocol-level performance.

**Sources:** [python/ramulator/components.py:16-80](), [python/ramulator/dram/spec.py:62-100](), [python/ramulator/codegen.py:1-13]()

---

## Component & Param System

The foundation of the Python DSL is the `Component` class. It uses Python descriptors to define a schema that mirrors the C++ implementation requirements.

### Diagram: Component Schema Mapping

```mermaid
classDiagram
    class Component {
        +str impl
        +to_config() dict
    }
    class Param {
        +type type
        +bool required
        +any default
    }
    class Child {
        +str config_key
    }
    class ChildList {
        +str config_key_plural
    }

    Component o-- Param : "defines schema"
    Component o-- Child : "nests"
    Component o-- ChildList : "nests many"
```

**Key Mechanisms:**
- **Typed Parameters:** The `Param` class [python/ramulator/param.py:4-4]() defines expected types (e.g., `int`, `str`) and default values.
- **Hierarchy:** `Child` [python/ramulator/param.py:28-28]() and `ChildList` [python/ramulator/param.py:41-41]() allow components to be nested, forming a tree that represents the memory system (e.g., a `MemorySystem` containing multiple `Controller` children).
- **Serialization:** The `to_config()` method [python/ramulator/components.py:53-80]() recursively traverses the component tree to produce a JSON-compatible dictionary for the C++ backend.

**Sources:** [python/ramulator/components.py:1-81](), [python/ramulator/param.py:1-51]()

For more details, see [Component & Param System](#3.1).

---

## DRAM DSL & Code Generation

Unlike generic components, DRAM standards (like DDR4 or HBM3) are defined using a specialized DSL in `DRAMStandard` [python/ramulator/dram/spec.py:62-62](). This allows researchers to define new protocols using high-level Python structures.

| DSL Entity | Purpose | Code Reference |
| :--- | :--- | :--- |
| `levels` | Defines the hierarchy (Channel, Rank, Bank, etc.) | [python/ramulator/dram/spec.py:71-71]() |
| `commands` | Lists protocol commands (ACT, RD, PRE) | [python/ramulator/dram/spec.py:72-72]() |
| `TimingConstraint` | Defines timing logic (e.g., `nRP`, `nRAS`) | [python/ramulator/dram/spec.py:29-35]() |
| `org_presets` | Standard density and geometry configurations | [python/ramulator/dram/spec.py:86-86]() |

The `codegen.py` script [python/ramulator/codegen.py:1-13]() reads these Python classes and generates C++ headers containing static enums and optimized command handlers [python/ramulator/codegen.py:41-212]().

**Sources:** [python/ramulator/dram/spec.py:1-150](), [python/ramulator/codegen.py:41-212]()

For more details, see [DRAM DSL & Code Generation](#3.2).

---

## Config Export & CLI

Ramulator 2.1 provides a unified command-line interface via `python -m ramulator`. This tool handles three primary workflows:
1. **Run:** Executes a Python simulation script directly.
2. **Codegen:** Transpiles Python DRAM specs into C++ [python/ramulator/codegen.py:10-11]().
3. **Export:** Captures a Python component tree and serializes it to YAML or JSON [python/ramulator/export.py:7-12]().

The `capture_config` mechanism [python/ramulator/export.py:7-49]() is particularly powerful: it monkey-patches the simulation entry point to extract the configuration dictionary without actually running the heavy C++ simulation, allowing users to generate static config files for use in pure C++ environments or clusters.

**Sources:** [python/ramulator/export.py:1-136](), [python/ramulator/codegen.py:1-13]()

For more details, see [Config Export & CLI](#3.3).

---

## C++ Interface & Factory Pattern

On the C++ side, the simulator uses a Factory pattern to turn the Python-generated configurations into live objects. Every C++ implementation (e.g., a specific Scheduler or Refresh Manager) registers itself with the `Factory` using a string name that matches the `impl` field in the Python `Component` [python/ramulator/components.py:30-30]().

The C++ lifecycle consists of:
1. **Constructor:** Receives a `ConfigNode` containing the parameters from Python.
2. **`init()`:** Basic internal initialization.
3. **`setup()`:** Establishing links between components (e.g., a Controller linking to its DRAM device).

**Sources:** [python/ramulator/components.py:30-30](), [python/ramulator/codegen.py:207-209]()

For more details, see [C++ Interface & Factory Pattern](#3.4).

---

# Page: Component & Param System

# Component & Param System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [python/ramulator/__init__.py](python/ramulator/__init__.py)
- [python/ramulator/components.py](python/ramulator/components.py)
- [python/ramulator/param.py](python/ramulator/param.py)

</details>



The Ramulator 2.1 architecture utilizes a dual-language configuration system. Components are defined in Python using a domain-specific language (DSL) to describe their parameters and hierarchy. These Python objects are then serialized into a configuration tree that the C++ backend consumes to instantiate the simulation engine.

## 1. The Component Base Class

The `Component` class [python/ramulator/components.py:16-80]() is the base for all configurable entities in Ramulator 2.1. It provides the mechanism for defining parameters, children, and the serialization logic required to interface with C++.

### Component Lifecycle & Data Flow

```mermaid
graph TD
    subgraph "Python Space"
        A["User Script (e.g., example_config.py)"] --> B["Component Instance"]
        B --> C["to_config()"]
    end

    subgraph "Serialization Bridge"
        C --> D["Config Dict (Nested)"]
    end

    subgraph "C++ Space"
        D --> E["ConfigNode Hierarchy"]
        E --> F["Factory::create_child()"]
        F --> G["C++ Implementation Instance"]
    end

    style B stroke-width:2px
    style G stroke-width:2px
```
Sources: [python/ramulator/components.py:16-80](), [python/ramulator/__init__.py:28-44]()

### Descriptor Collection
When a `Component` is initialized, it uses the helper function `_get_descriptors()` [python/ramulator/components.py:6-13]() to traverse the class MRO (Method Resolution Order) and collect all `Param`, `Child`, and `ChildList` attributes defined in the class hierarchy.

## 2. Configuration Descriptors

Ramulator uses descriptors in `python/ramulator/param.py` to define the schema of a component. These descriptors dictate how the Python-side values are validated and how they map to C++ types.

### Descriptor Types

| Class | Purpose | Code Reference |
| :--- | :--- | :--- |
| `Param` | A basic typed value (int, float, string, bool, list). | [python/ramulator/param.py:4-26]() |
| `Child` | A single sub-component (e.g., a Controller's Scheduler). | [python/ramulator/param.py:28-39]() |
| `ChildList` | A collection of sub-components (e.g., a MemorySystem's Controllers). | [python/ramulator/param.py:41-51]() |

### Type Mapping
The `Param` class maintains a `_TYPE_MAP` [python/ramulator/param.py:13-19]() to translate Python types to C++ string representations, which is primarily used during the code generation phase for DRAM standards.

Sources: [python/ramulator/param.py:1-51]()

## 3. Serialization via `to_config()`

The `to_config()` method [python/ramulator/components.py:53-80]() is the core of the Python-to-C++ bridge. It recursively transforms the Python component tree into a nested dictionary.

### Serialization Logic
1.  **Implementation**: If the component has an `impl` attribute [python/ramulator/components.py:56-57](), it is added to the dictionary. This string is used by the C++ `Factory` to look up the registered implementation.
2.  **Params**: Attributes defined as `Param` are added to the dictionary. If a `Param` value is itself a `Component` (common in DRAM organization/timing presets), it is serialized recursively [python/ramulator/components.py:64-65]().
3.  **Children**: Attributes defined as `Child` are stored under the `config_key` provided in the descriptor [python/ramulator/components.py:67-72]().
4.  **ChildLists**: Attributes defined as `ChildList` are stored as a list of serialized dictionaries under the pluralized `config_key_plural` [python/ramulator/components.py:73-79]().

Sources: [python/ramulator/components.py:53-80]()

## 4. Mapping to C++ ConfigNode

The nested dictionary produced by `to_config()` is passed to the C++ `Simulation` constructor via `nanobind` [python/ramulator/__init__.py:31-44](). Inside the C++ backend, this dictionary is wrapped in a `ConfigNode` object.

### Code Entity Association Diagram

```mermaid
classDiagram
    class "Python::Component" {
        +impl: str
        +to_config() Dict
    }
    class "Python::Param" {
        +type: type
        +cpp_type: str
    }
    class "C++::ConfigNode" {
        +operator[](string key) ConfigNode
        +as~T~() T
    }
    class "C++::Factory" {
        +create_child~T~(string key, ConfigNode parent)
    }

    "Python::Component" --|> "Python::Param" : "contains"
    "Python::Component" ..> "C++::ConfigNode" : "serializes to"
    "C++::ConfigNode" ..> "C++::Factory" : "consumed by"
```
Sources: [python/ramulator/components.py:16-80](), [python/ramulator/param.py:4-26](), [python/ramulator/__init__.py:31-44]()

### Example Data Flow
If a Python component is defined as:
```python
class MyController(Component):
    impl = "GenericDDR"
    scheduler = Child("scheduler")
```
The resulting C++ `ConfigNode` for the controller will contain an `"impl"` key with the value `"GenericDDR"` and a `"scheduler"` key containing another `ConfigNode` for the scheduler implementation. The C++ `Factory` then uses these keys to instantiate the corresponding C++ classes.

Sources: [python/ramulator/components.py:53-80](), [python/ramulator/param.py:28-39]()

---

# Page: DRAM DSL & Code Generation

# DRAM DSL & Code Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [python/ramulator/codegen.py](python/ramulator/codegen.py)
- [python/ramulator/cpp_parser.py](python/ramulator/cpp_parser.py)
- [python/ramulator/dram/spec.py](python/ramulator/dram/spec.py)

</details>



## Purpose and Scope

Ramulator 2.1 introduces a Python-first Domain Specific Language (DSL) for defining DRAM standards. This architecture separates the high-level protocol specification (timing, states, hierarchy) from the high-performance C++ simulation engine. The `codegen.py` tool serves as the bridge, transpiling Python DRAM specifications into optimized C++ headers. This system allows researchers to define new DRAM standards or modify existing ones using simple Python data structures while maintaining cycle-accurate simulation speed.

**Sources:** [python/ramulator/codegen.py:1-13](), [python/ramulator/dram/spec.py:1-21]()

---

## DRAM DSL Architecture

DRAM standards are defined by subclassing `DRAMStandard` in Python. A standard definition comprises the physical hierarchy, the command set, the state machine, and timing constraints.

### Core DSL Components

| Component | Type | Description |
|-----------|------|-------------|
| `levels` | `dict[str, str]` | Defines the hierarchy (e.g., Rank, BankGroup) and their initial states [python/ramulator/dram/spec.py:71](). |
| `commands` | `list[str]` | The set of valid DRAM commands (ACT, RD, PRE, etc.) [python/ramulator/dram/spec.py:72](). |
| `states` | `list[str]` | Possible states for a hierarchy level (Opened, Closed, PowerDown) [python/ramulator/dram/spec.py:73](). |
| `timing_params` | `list[str]` | Names of timing parameters (e.g., nRCD, nRP, nRAS) [python/ramulator/dram/spec.py:74](). |
| `timing_constraints` | `list[TimingConstraint]` | Logic defining when commands can be issued [python/ramulator/dram/spec.py:76](). |

### TimingConstraint DSL
The `TimingConstraint` class defines dependencies between a `preceding` command and a `following` command at a specific `level` of the hierarchy [python/ramulator/dram/spec.py:29-51](). The `latency` is a string expression (e.g., `"nCL + nBL"`) that is evaluated at runtime after timing presets are applied [python/ramulator/dram/spec.py:42]().

**Sources:** [python/ramulator/dram/spec.py:29-84]()

---

## Organization and Timing Presets

To facilitate configuration, `DRAMStandard` uses presets to manage the combinatorial explosion of density, speed bins, and organization.

1.  **`org_presets`**: Define density, DQ width, and the count of each hierarchy level (e.g., 16 Banks, 2 Ranks) [python/ramulator/dram/spec.py:86]().
2.  **`timing_presets`**: Define the base clock frequency and raw timing values for specific speed bins [python/ramulator/dram/spec.py:87]().
3.  **`resolve()`**: This method merges presets with user-provided overrides. It also calls `resolve_secondary_timings()` to calculate derived values like `nRFC` based on density [python/ramulator/dram/spec.py:110-150]().

**Sources:** [python/ramulator/dram/spec.py:86-150]()

---

## Code Generation Pipeline (`codegen.py`)

The `codegen.py` script performs two primary functions: transpiling Python DRAM specs to C++ and wrapping C++ components for Python usage.

### Python DRAM DSL → C++ Transpilation
The `generate_header(cls)` function takes a Python `DRAMStandard` class and produces a C++ header file inheriting from `DRAMSpec` [python/ramulator/codegen.py:41-47]().

-   **Enum Generation**: It converts Python lists (`levels`, `commands`, `states`, `timings`) into C++ `struct` enums for type-safe indexing [python/ramulator/codegen.py:49-72]().
-   **Command Mapping**: It maps command names to their C++ implementations using the `CommandImpls` tuple and `populate_commands` function [python/ramulator/codegen.py:74-85, 203]().
-   **Static Registration**: Every generated C++ class includes a static registration block that allows the C++ `Factory` to instantiate the standard by its string name [python/ramulator/codegen.py:207-210]().

### C++ Component → Python Wrapper
The pipeline also uses `cpp_parser.py` to scan C++ source files for `RAMULATOR_REGISTER_IMPLEMENTATION` and `RAMULATOR_PARSE_PARAM` macros [python/ramulator/cpp_parser.py:23-45](). This information is used to auto-generate Python `Component` wrappers, ensuring the Python DSL stays in sync with C++ implementation changes [python/ramulator/codegen.py:215-220]().

### Data Flow: DSL to C++

```mermaid
graph TD
    subgraph Python_Space["Python Space (DSL)"]
        DDR5_Py["DDR5(DRAMStandard)"]
        TC["TimingConstraint"]
        Presets["org_presets / timing_presets"]
    end

    subgraph Codegen_Tool["codegen.py"]
        Discover["_discover_standards()"]
        GenHeader["generate_header()"]
        CppParser["cpp_parser.py"]
    end

    subgraph Cpp_Space["C++ Space (Engine)"]
        DDR5_H["ddr5.h (DRAMSpec subclass)"]
        Enums["Level/Command/State Enums"]
        Populate["populate_commands()"]
    end

    DDR5_Py --> Discover
    Discover --> GenHeader
    GenHeader --> DDR5_H
    DDR5_H --> Enums
    DDR5_H --> Populate
    CppParser -.->|"Scans Macros"| GenHeader
```

**Sources:** [python/ramulator/codegen.py:41-212](), [python/ramulator/cpp_parser.py:1-63]()

---

## Implementation Details

### The `codegen_format` Pipeline
The code generation process includes a formatting step to ensure the generated C++ and Python code adheres to project standards. It utilizes `clang-format` for C++ headers and `black` for Python wrappers.

### Mapping Natural Language to Code Entities

```mermaid
graph LR
    subgraph Concepts["Natural Language Concept"]
        Hie["Device Hierarchy"]
        Tim["Timing Logic"]
        Pre["Speed Bin"]
        Cmd["Command Action"]
    end

    subgraph Entities["Code Entity Space"]
        Hie_Code["DRAMStandard.levels"]
        Tim_Code["TimingConstraint.latency"]
        Pre_Code["DRAMStandard.timing_presets"]
        Cmd_Code["Cmd::ACT&lt;StandardName&gt;"]
    end

    Hie --- Hie_Code
    Tim --- Tim_Code
    Pre --- Pre_Code
    Cmd --- Cmd_Code
```

**Sources:** [python/ramulator/dram/spec.py:29-84](), [python/ramulator/codegen.py:74-85]()

### Key Functions and Classes

| Entity | Location | Role |
|--------|----------|------|
| `DRAMStandard` | `python/ramulator/dram/spec.py` | Base class for all DRAM protocol definitions. |
| `TimingConstraint` | `python/ramulator/dram/spec.py` | DSL object for defining timing dependencies. |
| `generate_header` | `python/ramulator/codegen.py` | Main transpilation logic for Python-to-C++. |
| `parse_params` | `python/ramulator/cpp_parser.py` | Extracts C++ `RAMULATOR_PARSE_PARAM` for Python wrappers. |
| `DRAMSpec` | `src/dram/dram_spec.h` | C++ base class for all generated DRAM standards. |

**Sources:** [python/ramulator/dram/spec.py:62](), [python/ramulator/codegen.py:41](), [python/ramulator/cpp_parser.py:142]()

---

# Page: Config Export & CLI

# Config Export & CLI

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [python/ramulator/__main__.py](python/ramulator/__main__.py)
- [python/ramulator/export.py](python/ramulator/export.py)

</details>



The Ramulator 2 CLI and configuration system bridge the gap between high-level Python DSL specifications and the high-performance C++ simulation engine. While the simulator is primarily driven by Python scripts, it supports exporting these configurations to YAML or JSON for use in standalone C++ environments or integration with other tools.

## Purpose and Scope

This page describes the `ramulator` command-line interface (`python -m ramulator`), the mechanism for capturing and exporting configurations from Python DSL scripts, and the various subcommands available for simulation management.

## The Ramulator CLI

The entry point for all Ramulator 2 operations is the `ramulator` module, invoked via `python -m ramulator` [python/ramulator/__main__.py:1-15]().

### CLI Subcommands

| Subcommand | Description | Implementation |
|:---|:---|:---|
| `run` | Executes a Python config script as a simulation (default). | `run_main()` [python/ramulator/__main__.py:21-28]() |
| `export` | Serializes a Python component tree to YAML or JSON. | `export_main()` [python/ramulator/__main__.py:31-64]() |
| `codegen` | Transpiles Python DRAM specifications into C++ code. | `codegen_main()` [python/ramulator/__main__.py:93-96]() |
| `visualize` | Launches the Nuxt.js-based trace visualizer server. | `visualize_main()` [python/ramulator/__main__.py:66-83]() |

Sources: [python/ramulator/__main__.py:85-107]()

## Config Export Mechanism

The `export` command allows users to convert a dynamic Python configuration into a static file. This is essential for running Ramulator in "pure C++" mode without a Python interpreter present.

### Capture Process (`capture_config`)

The `capture_config` function in `python/ramulator/export.py` uses monkey-patching to intercept the creation of the `Simulation` object [python/ramulator/export.py:7-12]().

1.  **Monkey-patching**: It replaces `ramulator.Simulation.__init__` with `_capture_init` [python/ramulator/export.py:18-30]().
2.  **Execution**: It runs the target script using `runpy.run_path` [python/ramulator/export.py:38-38]().
3.  **Serialization**: Instead of instantiating C++ objects, `_capture_init` calls `.to_config()` on the `frontend` and `memory_system` components, recursively converting the Python object tree into a nested dictionary [python/ramulator/export.py:23-28]().
4.  **Restoration**: It restores the original `Simulation` methods after execution [python/ramulator/export.py:41-44]().

### Data Flow: Python DSL to YAML/JSON

```mermaid
flowchart TD
    DSL["Python DSL Script<br/>(e.g., example_config.py)"]
    Capture["capture_config()<br/>python/ramulator/export.py"]
    
    subgraph "Monkey Patching"
        SimInit["_capture_init()"]
        ToConfig["Component.to_config()"]
    end
    
    Dict["Python Dictionary<br/>(Nested Config Tree)"]
    
    YAML["dict_to_yaml()"]
    JSON["dict_to_json()"]
    
    Output["Static Config File<br/>(.yaml or .json)"]

    DSL --> Capture
    Capture --> SimInit
    SimInit --> ToConfig
    ToConfig --> Dict
    Dict --> YAML
    Dict --> JSON
    YAML --> Output
    JSON --> Output
```
**Diagram: Configuration Export Pipeline** - Shows how dynamic Python objects are transformed into static configuration files.

Sources: [python/ramulator/export.py:7-49](), [python/ramulator/__main__.py:31-64]()

## Export Formats and Implementation

Ramulator 2 provides custom serializers for YAML and JSON to ensure the output is compatible with the C++ `ConfigNode` parser.

### YAML Serialization
The `dict_to_yaml` function generates YAML strings manually to control formatting (e.g., flow style for lists of scalars) [python/ramulator/export.py:128-130](). It uses `_yaml_lines` to recursively yield formatted lines [python/ramulator/export.py:89-125]().

### JSON Serialization
The `dict_to_json` function leverages the standard Python `json` library with specific indentation settings [python/ramulator/export.py:133-135]().

| Feature | Implementation | File:Line |
|:---|:---|:---|
| Scalar Formatting | `_yaml_scalar(value)` | [python/ramulator/export.py:52-70]() |
| Flow Style Lists | `_yaml_flow(value)` | [python/ramulator/export.py:73-81]() |
| Recursive Generator | `_yaml_lines(data, indent)` | [python/ramulator/export.py:89-125]() |

Sources: [python/ramulator/export.py:52-135]()

## Usage Examples

### Running a Simulation
The default behavior of the CLI is to execute the provided script:
```bash
python -m ramulator example_config.py
```
Sources: [python/ramulator/__main__.py:4-5]()

### Exporting to YAML
To generate a YAML file for use with the C++ binary:
```bash
python -m ramulator export example_config.py -o config.yaml
```
Sources: [python/ramulator/__main__.py:6-8]()

### Visualizer Launch
To start the visualization server on a specific port:
```bash
python -m ramulator visualize --port 4000
```
Sources: [python/ramulator/__main__.py:12-13]()

## CLI to Code Entity Mapping

```mermaid
flowchart LR
    CLI["python -m ramulator"]
    Main["main()<br/>python/ramulator/__main__.py"]
    
    subgraph "Subcommand Handlers"
        RunH["run_main()"]
        ExportH["export_main()"]
        CodeGenH["codegen_main()"]
        VizH["visualize_main()"]
    end
    
    subgraph "Core Logic"
        RunPy["runpy.run_path()"]
        Capture["capture_config()"]
        VizServer["VisualizerServer"]
    end

    CLI --> Main
    Main -->|"run"| RunH
    Main -->|"export"| ExportH
    Main -->|"codegen"| CodeGenH
    Main -->|"visualize"| VizH
    
    RunH --> RunPy
    ExportH --> Capture
    VizH --> VizServer
```
**Diagram: CLI Command Dispatch** - Associates CLI subcommands with their internal Python handler functions and core logic.

Sources: [python/ramulator/__main__.py:21-107](), [python/ramulator/export.py:7-12]()

---

# Page: C++ Interface & Factory Pattern

# C++ Interface & Factory Pattern

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CMakeLists.txt](CMakeLists.txt)
- [README.md](README.md)

</details>



## Purpose and Scope

Ramulator 2.1 utilizes a decoupled architecture where C++ interfaces define component contracts and concrete implementations provide simulation logic. This separation is managed by a self-registering **Factory Pattern**. The pattern allows the simulator to instantiate complex component trees (e.g., Controllers, Schedulers, DRAM devices) at runtime based on Python-generated configurations without requiring the core engine to have compile-time knowledge of every specific implementation.

The pattern is centered around the `Implementation` base class [src/ramulator/base/base.h:51-51]() and specific registration macros that enable a string-based instantiation system.

Sources: [src/ramulator/base/base.h:51-51](), [src/ramulator/base/factory.h:11-15]()

---

## Interfaces: Abstract Component Definitions

An **interface** in Ramulator 2.1 is an abstract C++ class that defines the high-level functionality of a component. These interfaces are registered with the `Factory` to allow the system to recognize valid component categories.

### Interface Structure

```mermaid
classDiagram
    class IFrontEnd {
        <<interface>>
        +RAMULATOR_REGISTER_INTERFACE()
        +virtual tick()* void
        +virtual is_finished()* bool
    }
    
    class IMemorySystem {
        <<interface>>
        +RAMULATOR_REGISTER_INTERFACE()
        +virtual send(Request)* bool
        +virtual tick()* void
    }
    
    class IDRAM {
        <<interface>>
        +RAMULATOR_REGISTER_INTERFACE()
        +DRAMSpec* m_spec
    }
    
    note for IFrontEnd "Defined in src/ramulator/frontend/ifce.h"
    note for IMemorySystem "Defined in src/ramulator/memory_system/ifce.h"
    note for IDRAM "Defined in src/ramulator/dram/ifce.h"
```

**Diagram: Interface Classes Define Component Contracts**

### Interface Registration

Interfaces use the `RAMULATOR_REGISTER_INTERFACE` macro [src/ramulator/base/factory.h:135-144](). This macro creates a static registration entry in the `Factory` [src/ramulator/base/factory.h:13-15]().

```cpp
// Example from src/ramulator/frontend/ifce.h
class IFrontEnd {
  RAMULATOR_REGISTER_INTERFACE(IFrontEnd, "FrontEnd", "The frontend of the simulator.");
  // ... virtual methods ...
};
```

Sources: [src/ramulator/frontend/ifce.h:10-14](), [src/ramulator/memory_system/ifce.h:11-15](), [src/ramulator/base/factory.h:135-144]()

---

## Implementations: Concrete Component Behavior

A concrete **implementation** realizes an interface and inherits from the `Implementation` base class [src/ramulator/base/base.h:51-51]().

### The `Implementation` Base Class

The `Implementation` class provides the infrastructure for configuration, statistics, and hierarchy management:
- **Configuration**: Stores the `ConfigNode` (a wrapper around YAML) used to create the component [src/ramulator/base/base.h:56-56]().
- **Hierarchy**: Maintains a pointer to `m_parent` and a vector of `m_children` [src/ramulator/base/base.h:63-64]().
- **Lifecycle**: Defines the `init()`, `setup()`, and `finalize()` hooks [src/ramulator/base/base.h:97-109]().

### Lifecycle and Data Flow

```mermaid
graph TD
    subgraph "Creation Phase"
        Cfg["ConfigNode (Python DSL Output)"] --> Fact["Factory::create_child_ifce()"]
        Fact --> Inst["C++ Implementation Instance"]
    end

    subgraph "Lifecycle Hooks"
        Inst --> Init["init(): Parse local params"]
        Init --> Setup["setup(): Connect to other components"]
        Setup --> Sim["Simulation Loop: tick()"]
        Sim --> Fin["finalize(): Cleanup / Final Stats"]
    end

    subgraph "Code Entities"
        Inst -- "uses" --> m_params["m_params (Params)"]
        Inst -- "uses" --> m_stats["m_stats (Stats)"]
    end
```

**Diagram: Implementation Lifecycle and Code Entities**

### Key Lifecycle Methods

- `init()`: **Pure virtual**. Called immediately after construction. Implementations use this to read their specific parameters from `m_config` [src/ramulator/base/base.h:97-97]().
- `setup()`: Used to establish cross-component pointers (e.g., a Controller getting a pointer to the MemorySystem) [src/ramulator/base/base.h:103-103]().
- `finalize()`: Called at simulation end for final data processing [src/ramulator/base/base.h:109-109]().

Sources: [src/ramulator/base/base.h:51-111](), [src/ramulator/base/factory.h:74-91]()

---

## Registration and Factory Mechanics

The `Factory` class [src/ramulator/base/factory.h:13-15]() acts as the central registry. It maps string identifiers from the configuration to C++ constructor functions.

### Registration Macros

| Macro | Description | Source |
| :--- | :--- | :--- |
| `RAMULATOR_REGISTER_INTERFACE` | Registers a base interface type. | [src/ramulator/base/factory.h:135-144]() |
| `RAMULATOR_REGISTER_IMPLEMENTATION` | Binds a concrete class to an interface and a string name. | [src/ramulator/base/factory.h:146-160]() |

### Instantiation via Config

When the Python DSL generates a configuration, it specifies an `impl` field. The C++ `Factory` uses this field to look up the correct implementation [src/ramulator/base/factory.h:74-82]().

```cpp
// Example of recursive creation in src/ramulator/base/base.h
template <class T>
T* create_child_ifce(ConfigNode config) {
    T* child = Factory::create_child_ifce<T>(config, this);
    m_children.push_back(static_cast<Implementation*>(child));
    return child;
}
```

Sources: [src/ramulator/base/factory.h:13-113](), [src/ramulator/base/base.h:124-128]()

---

## Parameters and Statistics

The `Implementation` base class provides standardized access to configuration parameters and simulation statistics.

### Parameter Access
Implementations use `param<T>(key)` to retrieve values [src/ramulator/base/base.h:152-157](). This returns a `_ParamChainer` [src/ramulator/base/param.h:63-63]() which supports default values and documentation.

```cpp
// src/ramulator/frontend/impl/simple_o3.cpp
m_clock_ratio = param<int>("clock_ratio").default_val(1);
```

### Statistics Registration
Statistics are registered using `register_stat()` [src/ramulator/base/base.h:162-164](). These are automatically collected and printed at the end of simulation via the component hierarchy [src/ramulator/base/base.h:170-197]().

```mermaid
graph LR
    subgraph "C++ Implementation"
        Code["simple_o3.cpp"]
        Stats["m_stats (Stats object)"]
    end

    subgraph "Data Flow"
        Code -- "register_stat(m_num_insts)" --> Stats
        Stats -- "print_stats()" --> Output["Stats YAML/JSON"]
    end
```

**Diagram: Statistics Registration and Reporting**

Sources: [src/ramulator/base/base.h:152-165](), [src/ramulator/base/param.h:63-112](), [src/ramulator/base/stats.h:15-38]()

---

# Page: System Architecture

# System Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [python/ramulator/__init__.py](python/ramulator/__init__.py)
- [python/ramulator/memory_system/__init__.py](python/ramulator/memory_system/__init__.py)

</details>



## Purpose and Scope

This page provides a comprehensive overview of Ramulator 2.1's system architecture, describing how major subsystems interconnect and collaborate to perform cycle-accurate DRAM simulation. The architecture follows a modular design where components interact through well-defined interfaces. 

A key feature of version 2.1 is the **Python-first configuration and orchestration layer**, which uses a `Simulation` class to bridge the Python DSL with the high-performance C++ simulation engine. The system remains organized into a frontend/memory_system split, instantiated dynamically via a self-registering factory pattern.

For detailed explanations of specific subsystems, see [Frontend Interface](#4.1), [Memory System Interface](#4.2), and [Request & Buffer System](#4.3).

**Sources:** [python/ramulator/__init__.py:28-65](), [src/memory_system/memory_system.h:14-15](), [src/dram_controller/controller.h:20-21]()

---

## Layered Architecture

Ramulator 2.1 is organized into four distinct architectural layers. The Python DSL acts as the primary user interface, while the C++ core handles the performance-critical simulation logic.

### Bridging Python and C++ Space

The following diagram illustrates how Python-side component definitions map to the underlying C++ implementation entities.

```mermaid
graph TB
    subgraph PY["Python DSL Space"]
        PYSIM["Simulation Class<br/>(python/ramulator/__init__.py)"]
        PYFE["Frontend Components<br/>(ramulator.frontend.*)"]
        PYMS["Memory System Components<br/>(ramulator.memory_system.*)"]
        PYDRAM["DRAM Standards<br/>(ramulator.dram.*)"]
    end
    
    subgraph CPP["C++ Engine Space"]
        CSIM["Simulation Class<br/>(src/simulation/simulation.h)"]
        CFE["IFrontEnd Interface<br/>(src/frontend/frontend.h)"]
        CMS["IMemorySystem Interface<br/>(src/memory_system/memory_system.h)"]
        CCTRL["IDRAMController Interface<br/>(src/dram_controller/controller.h)"]
        CDRAM["IDRAM Interface<br/>(src/dram/dram.h)"]
    end
    
    PYSIM -- "instantiates" --> CSIM
    PYFE -- "to_config() -> Factory" --> CFE
    PYMS -- "to_config() -> Factory" --> CMS
    PYDRAM -- "codegen.py" --> CDRAM
    
    CSIM --> CFE
    CSIM --> CMS
    CMS --> CCTRL
    CCTRL --> CDRAM
```

**Sources:** [python/ramulator/__init__.py:28-44](), [python/ramulator/components.py:1-50](), [src/base/factory.h:1-20]()

### Functional Layering

| Layer | Components | Responsibilities |
|-------|-----------|------------------|
| **Orchestration** | `Simulation`, `Config` | Coordinates initialization, execution loop, and statistics collection. |
| **Frontend** | `IFrontEnd`, `ITranslation` | Generates memory `Request` objects from traces or external simulators (gem5). |
| **Memory System** | `IMemorySystem`, `IAddrMapper` | Routes requests to controllers and manages clock domain crossings. |
| **Controller** | `IDRAMController`, `IScheduler`, `IRefreshManager` | Implements DRAM protocol logic, command scheduling, and timing enforcement. |

**Sources:** [python/ramulator/__init__.py:28-65](), [src/frontend/frontend.h:14-40](), [src/memory_system/memory_system.h:14-30]()

---

## Top-Level Component Interfaces

The simulation is driven by the interaction between the `IFrontEnd` and the `IMemorySystem`.

### IFrontEnd Interface
The `IFrontEnd` abstracts the source of memory requests. It handles trace reading, instruction counting, and virtual-to-physical address translation. 
For details, see [Frontend Interface](#4.1).

**Sources:** [src/frontend/frontend.h:14-40]()

### IMemorySystem Interface
The `IMemorySystem` serves as the entry point for the DRAM subsystem. Its primary role is to receive requests via `send()` and advance the state of all underlying controllers via `tick()`.

```mermaid
graph LR
    subgraph IMS["IMemorySystem Interface [memory_system.h]"]
        SEND["send(Request)<br/>Entry for memory requests"]
        TICKMS["tick()<br/>Advances controllers"]
        CONNFE["connect_frontend(IFrontEnd*)<br/>Links completion callbacks"]
    end
    
    subgraph IMPL["GenericDRAM Implementation"]
        MAP["Channel Mapper<br/>(Interleaving)"]
        CTRLS["IDRAMController List<br/>(Channels)"]
    end
    
    IMS --> IMPL
    SEND --> MAP
    MAP --> CTRLS
```

For details, see [Memory System Interface](#4.2).

**Sources:** [src/memory_system/memory_system.h:14-73](), [python/ramulator/memory_system/generic_dram.py:1-10]()

---

## Simulation Lifecycle

The `Simulation` class manages the transition from configuration to execution.

1.  **Configuration (Python):** User defines a component tree (Frontend, MemorySystem, Controllers).
2.  **Instantiation (C++):** The `Simulation` constructor takes the configuration, and the `Factory` creates the corresponding C++ objects.
3.  **Connection:** The Frontend and MemorySystem are bidirectionally linked so that the MemorySystem can signal request completion back to the Frontend.
4.  **Execution Loop:** The `run()` method calls `tick()` on both subsystems until the Frontend signals completion.
5.  **Finalization:** `finalize()` is called to flush remaining requests and aggregate statistics.

```mermaid
sequenceDiagram
    participant P as Python Script
    participant S as Simulation (C++)
    participant F as IFrontEnd
    participant M as IMemorySystem
    
    P->>S: Simulation(config)
    S->>F: connect_memory_system(M)
    S->>M: connect_frontend(F)
    
    loop until F.finished()
        S->>F: tick()
        F->>M: send(Request)
        S->>M: tick()
        M-->>F: callback(Request)
    end
    
    S->>P: finalize() / get_stats()
```

**Sources:** [python/ramulator/__init__.py:28-65](), [src/memory_system/memory_system.h:51-57]()

---

## Controller and Subsystems

The `IDRAMController` is the core of the memory system, aggregating several specialized sub-components to manage DRAM protocol complexity.

*   **IScheduler:** Prioritizes requests in the controller's buffers (e.g., FR-FCFS).
*   **IRefreshManager:** Issues refresh commands to satisfy DRAM retention requirements.
*   **IRowPolicy:** Decides when to close (precharge) open DRAM rows.
*   **IControllerPlugin:** Provides a hook-based system for implementing defenses (e.g., RowHammer mitigation) or monitors.

For details on the data structures passed between these components, see [Request & Buffer System](#4.3).

**Sources:** [src/dram_controller/controller.h:20-53](), [python/ramulator/controller/__init__.py:1-20]()

---

## Summary

Ramulator 2.1's architecture achieves modularity and ease of use through:

1.  **Python DSL Orchestration:** Simplifies complex configurations and enables scriptable experiments.
2.  **Clear Interface Boundaries:** `IFrontEnd` and `IMemorySystem` decouple the request source from the DRAM implementation.
3.  **Plug-and-Play Subsystems:** Schedulers, row policies, and plugins can be swapped via configuration without recompiling the core engine.
4.  **Automated Code Generation:** DRAM standards are defined in Python and transpiled to optimized C++, ensuring timing correctness across various protocols.

**Sources:** [README.md:14-36](), [python/ramulator/__init__.py:1-26]()

---

# Page: Frontend Interface

# Frontend Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [python/ramulator/frontend/__init__.py](python/ramulator/frontend/__init__.py)
- [python/ramulator/frontend/bho3.py](python/ramulator/frontend/bho3.py)
- [python/ramulator/frontend/external.py](python/ramulator/frontend/external.py)
- [python/ramulator/frontend/latency_throughput_trace.py](python/ramulator/frontend/latency_throughput_trace.py)
- [python/ramulator/frontend/load_store_trace.py](python/ramulator/frontend/load_store_trace.py)
- [python/ramulator/frontend/read_write_trace.py](python/ramulator/frontend/read_write_trace.py)
- [python/ramulator/frontend/simple_o3.py](python/ramulator/frontend/simple_o3.py)

</details>



## Purpose and Scope

The `IFrontEnd` interface defines the abstraction for components that generate and manage memory requests in Ramulator2. It serves as the simulation's request generation layer, either by reading instruction traces, simulating processor cores, or accepting external requests from integrated simulators. This page covers the interface definition, available implementations, and how frontends integrate with the memory system.

## Interface Definition

The `IFrontEnd` interface represents the top-level abstraction for all request-generating components. Frontend implementations are responsible for:

- Generating or receiving memory requests from external sources.
- Managing request lifecycle (issuance and completion callbacks).
- Connecting bidirectionally with the memory system.
- Tracking simulation progress and determining completion conditions.

### Relationship between Python DSL and C++ Entities

The following diagram bridges the Python configuration space to the underlying C++ implementation classes.

**Python-to-C++ Frontend Mapping**
```mermaid
graph TD
    subgraph "Python DSL (python/ramulator/frontend/)"
        P_SO3["SimpleO3"]
        P_BHO3["BHO3"]
        P_LST["LoadStoreTrace"]
        P_RWT["ReadWriteTrace"]
        P_LTT["LatencyThroughputTrace"]
        P_EXT["External"]
    end

    subgraph "C++ Implementation (src/ramulator/frontend/impl/)"
        C_SO3["SimpleO3 (processor/simpleO3/simpleO3.cpp)"]
        C_BHO3["BHO3 (processor/bhO3/bhO3.h)"]
        C_LST["LoadStoreTrace (memory_trace/loadstore_trace.cpp)"]
        C_RWT["ReadWriteTrace (memory_trace/readwrite_trace.cpp)"]
        C_LTT["LatencyThroughputTrace (memory_trace/latency_throughput_trace.cpp)"]
        C_EXT["External (external.cpp)"]
    end

    P_SO3 -.->|impl = "SimpleO3"| C_SO3
    P_BHO3 -.->|impl = "BHO3"| C_BHO3
    P_LST -.->|impl = "LoadStoreTrace"| C_LST
    P_RWT -.->|impl = "ReadWriteTrace"| C_RWT
    P_LTT -.->|impl = "LatencyThroughputTrace"| C_LTT
    P_EXT -.->|impl = "External"| C_EXT
```
Sources: [python/ramulator/frontend/simple_o3.py:13-14](), [python/ramulator/frontend/bho3.py:13-14](), [python/ramulator/frontend/load_store_trace.py:13-14](), [python/ramulator/frontend/read_write_trace.py:13-14](), [python/ramulator/frontend/latency_throughput_trace.py:13-14](), [python/ramulator/frontend/external.py:13-14]()

## Core Responsibilities and Data Flow

Frontends typically follow a `tick()` based execution model inherited from the `Clocked` base class.

```mermaid
flowchart LR
    subgraph "Frontend: tick()"
        A["Read Trace/Simulate Core"] --> B["Address Translation<br/>(ITranslation)"]
        B --> C["Generate Request"]
        C --> D["m_memory_system->send(req)"]
    end

    subgraph "Memory System"
        D --> E["IMemorySystem"]
    end

    E -- "Callback on Completion" --> F["Frontend: Callback"]
    F --> G["Retire Instruction / Update Stats"]
```

**Key Frontend Methods:**
- `tick()`: Advances the frontend by one clock cycle, potentially issuing new requests [python/ramulator/frontend/simple_o3.py:15]().
- `is_finished()`: Returns true when the frontend has completed its workload (e.g., reached `num_expected_insts`) [python/ramulator/frontend/simple_o3.py:16]().
- `connect_memory_system()`: Establishes the link to the `IMemorySystem` for request submission.

Sources: [python/ramulator/frontend/simple_o3.py:15-16](), [python/ramulator/frontend/bho3.py:15-16]()

## Available Implementations

### Trace-Based Frontends
These frontends replay pre-recorded memory access patterns from files.

| Class | Purpose | Key Parameters |
| :--- | :--- | :--- |
| `LoadStoreTrace` | Replays traces containing simple flat addresses. | `path`, `clock_ratio` |
| `ReadWriteTrace` | Replays traces containing physical addresses or address vectors. | `path`, `clock_ratio` |
| `LatencyThroughputTrace` | Synthetic traffic generator for stress testing and benchmarking. | `read_ratio`, `num_rows`, `num_cols`, `latency_measure_mode` |

Sources: [python/ramulator/frontend/load_store_trace.py:13-17](), [python/ramulator/frontend/read_write_trace.py:13-17](), [python/ramulator/frontend/latency_throughput_trace.py:13-37]()

### Processor-Model Frontends
These implement simplified Out-of-Order (O3) core logic and cache hierarchies.

| Class | Purpose | Key Parameters |
| :--- | :--- | :--- |
| `SimpleO3` | Standard O3 processor model with LLC. | `ipc`, `inst_window_depth`, `llc_capacity_per_core`, `num_expected_insts` |
| `BHO3` | Variant of SimpleO3 supporting RowHammer attacker core identification. | `attacker_core_ids`, `llc_num_mshr_per_core` |

Both processor models support virtual-to-physical address translation via a `translation` child component [python/ramulator/frontend/simple_o3.py:25](), [python/ramulator/frontend/bho3.py:29]().

### External Frontend
The `External` frontend is used when Ramulator2 is integrated as a library into another simulator (e.g., gem5). It provides the interface for the external tool to push requests into the memory system [python/ramulator/frontend/external.py:13-16]().

## Configuration and Parameters

Frontends are configured in the Python DSL. Below is an example of a `SimpleO3` configuration:

```python
from ramulator.frontend import SimpleO3

frontend = SimpleO3(
    clock_ratio = 4,
    num_expected_insts = 1000000,
    traces = ["path/to/trace.txt"],
    ipc = 4,
    inst_window_depth = 128,
    llc_capacity_per_core = '2MB'
)
```

**Common Parameters across Frontends:**
- `clock_ratio`: The frequency ratio between the frontend and the memory system [python/ramulator/frontend/simple_o3.py:15]().
- `translation`: (Optional) A child component implementing `ITranslation` to handle address mapping [python/ramulator/frontend/simple_o3.py:25]().

Sources: [python/ramulator/frontend/simple_o3.py:13-25](), [python/ramulator/frontend/bho3.py:13-30]()

---

# Page: Memory System Interface

# Memory System Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [python/ramulator/channel_mapper/__init__.py](python/ramulator/channel_mapper/__init__.py)
- [python/ramulator/channel_mapper/cache_line_interleave.py](python/ramulator/channel_mapper/cache_line_interleave.py)
- [python/ramulator/channel_mapper/pass_through_channel_mapper.py](python/ramulator/channel_mapper/pass_through_channel_mapper.py)
- [python/ramulator/memory_system/__init__.py](python/ramulator/memory_system/__init__.py)
- [python/ramulator/memory_system/generic_dram.py](python/ramulator/memory_system/generic_dram.py)

</details>



## Overview

The `IMemorySystem` interface is a top-level component in Ramulator 2 responsible for managing the DRAM subsystem. It acts as the bridge between the frontend (e.g., CPU models or trace players) and the backend (DRAM controllers and device models). The memory system coordinates address mapping, request routing to specific channels, and clock domain synchronization.

In the Python DSL, the memory system is represented by the `GenericDRAM` class [python/ramulator/memory_system/generic_dram.py:13-18](), which manages a list of controllers and a channel mapper.

## Component Hierarchy and Data Flow

The memory system manages the lifecycle of memory requests from arrival to completion. It uses a `channel_mapper` to determine which controller should handle a specific physical address.

### Memory System Architecture
```mermaid
graph TD
    subgraph "Frontend Space"
        FE["IFrontEnd"]
    end

    subgraph "IMemorySystem (GenericDRAM)"
        CM["IChannelMapper"]
        CR["clock_ratio"]
    end

    subgraph "Backend Space"
        C0["IDRAMController (Channel 0)"]
        C1["IDRAMController (Channel 1)"]
        CN["IDRAMController (Channel N)"]
    end

    FE -->|"send(Request)"| CM
    CM -->|"route to channel_id"| C0
    CM -->|"route to channel_id"| C1
    CM -->|"route to channel_id"| CN
    
    C0 -->|"callback()"| FE
```
Sources: [python/ramulator/memory_system/generic_dram.py:13-18](), [python/ramulator/channel_mapper/cache_line_interleave.py:13-16]()

## GenericDRAM Implementation

The `GenericDRAM` class is the standard implementation of the memory system interface. It is configured with three primary parameters:

| Parameter | Type | Description |
|-----------|------|-------------|
| `clock_ratio` | `Param(int)` | The ratio between the frontend clock and the memory clock [python/ramulator/memory_system/generic_dram.py:15-15](). |
| `channel_mapper` | `Child` | The component responsible for mapping an address to a specific memory channel [python/ramulator/memory_system/generic_dram.py:16-16](). |
| `controllers` | `ChildList` | A list of DRAM controllers, typically one per channel [python/ramulator/memory_system/generic_dram.py:17-17](). |

Sources: [python/ramulator/memory_system/generic_dram.py:13-18]()

## Channel Mapping

The `IChannelMapper` (referred to as `channel_mapper` in the configuration) is responsible for translating a request's address into a controller index.

### Implementations

1.  **CacheLineInterleave**: Interleaves requests across channels based on address bits. It uses the `interleave_bits` parameter to determine the granularity of interleaving [python/ramulator/channel_mapper/cache_line_interleave.py:13-16]().
2.  **PassThroughChannelMapper**: A simple mapper that performs no transformation, often used when address mapping is handled elsewhere or in single-channel configurations [python/ramulator/channel_mapper/pass_through_channel_mapper.py:12-14]().

### Address Mapping to Code Entities
```mermaid
classDiagram
    class IChannelMapper {
        <<interface>>
    }
    class CacheLineInterleave {
        +int interleave_bits
    }
    class PassThroughChannelMapper {
    }
    IChannelMapper <|-- CacheLineInterleave
    IChannelMapper <|-- PassThroughChannelMapper

    class GenericDRAM {
        +int clock_ratio
        +IChannelMapper channel_mapper
        +List~IDRAMController~ controllers
    }
    GenericDRAM *-- IChannelMapper
```
Sources: [python/ramulator/channel_mapper/__init__.py:7-10](), [python/ramulator/memory_system/generic_dram.py:13-18]()

## Request Routing Logic

When the memory system receives a `Request` via its `send()` method:
1.  **Clock Synchronization**: The memory system operates according to the `clock_ratio`. If the frontend is faster, the memory system may only `tick()` once for every $N$ frontend cycles.
2.  **Channel Identification**: The `channel_mapper` examines the request address. For `CacheLineInterleave`, it extracts specific bits to select a controller from the `controllers` list.
3.  **Controller Dispatch**: The request is forwarded to the `send()` method of the selected `IDRAMController`.
4.  **Completion**: Once the controller satisfies the request (after DRAM timing constraints are met), it executes the request's callback, notifying the frontend of completion.

Sources: [python/ramulator/memory_system/generic_dram.py:13-18](), [python/ramulator/channel_mapper/cache_line_interleave.py:13-16]()

## Clock Ratio and Timing

The `clock_ratio` parameter [python/ramulator/memory_system/generic_dram.py:15-15]() is critical for cycle-accurate simulation. It defines how many frontend cycles occur for every one memory cycle. 

*   If `clock_ratio = 1`, the memory system and frontend are synchronous.
*   If `clock_ratio > 1`, the memory system is slower than the frontend (e.g., a 4GHz CPU with 1GHz DRAM clock would use a ratio of 4).

During simulation, the `tick()` function of the `GenericDRAM` component ensures that sub-components like controllers and the DRAM device models advance their internal state machines only when the appropriate number of system cycles have passed.

Sources: [python/ramulator/memory_system/generic_dram.py:13-18]()

---

# Page: Request & Buffer System

# Request & Buffer System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [python/ramulator/components.py](python/ramulator/components.py)

</details>



## Purpose and Scope

This page details the request representation and buffering mechanisms in Ramulator 2.1. It covers the `Request` structure, which serves as the primary data carrier between the frontend and the memory controller, the `ReqBuffer` class used for request management within controllers, and the end-to-end lifecycle of a memory request from arrival to retirement.

---

## The Request Structure

The `Request` struct is the fundamental unit of communication in Ramulator 2.1. It encapsulates all necessary metadata for a memory access, including addressing, command types, and timing information.

### Key Fields and Implementation
The `Request` struct is defined in `src/base/request.h`.

| Field | Type | Description |
|-------|------|-------------|
| `addr` | `Addr_t` | The raw physical/virtual address of the request [src/base/request.h:18-18](). |
| `addr_vec` | `std::vector<int>` | The decoded address vector (e.g., [Channel, Rank, Bank, Row, Column]) [src/base/request.h:20-20](). |
| `type_id` | `int` | Numerical ID representing the request type (Read, Write, etc.) [src/base/request.h:21-21](). |
| `command` | `int` | The DRAM command currently associated with this request [src/base/request.h:23-23](). |
| `final_command` | `int` | The target DRAM command that satisfies the request (e.g., `READ` or `WRITE`) [src/base/request.h:24-24](). |
| `arrive` | `Clk_t` | The timestamp (in cycles) when the request entered the memory system [src/base/request.h:26-26](). |
| `depart` | `Clk_t` | The timestamp when the request was completed/retired [src/base/request.h:27-27](). |
| `callback` | `std::function<void(Request&)>` | A function pointer invoked upon request completion to notify the frontend [src/base/request.h:29-29](). |

**Sources:** [src/base/request.h:12-34]()

---

## Request Buffering (`ReqBuffer`)

Controllers manage pending requests using `ReqBuffer`. This class provides a structured container for requests, allowing schedulers to inspect and prioritize them.

### Buffer Organization
In a typical `GenericDDR` controller, requests are managed across three primary buffers:
1. **Read Buffer (`read_buffer`)**: Stores incoming read requests [src/controllers/controller.h:103-103]().
2. **Write Buffer (`write_buffer`)**: Stores incoming write requests [src/controllers/controller.h:104-104]().
3. **Pending Buffer (`pending`)**: Stores requests that have been issued to the DRAM but are awaiting data transfer completion [src/controllers/controller.h:105-105]().

### Buffer Management Logic
The `ReqBuffer` provides methods for adding, removing, and querying requests based on their state (e.g., `is_ready`).

```mermaid
graph TD
    subgraph "ReqBuffer Operations"
        Enqueue["enqueue(Request)"]
        SizeCheck["size() / max_size"]
        GetReady["get_ready_requests()"]
        Remove["remove(Request)"]
    end

    subgraph "Controller Integration"
        GenericDDR["GenericDDR Controller"]
        GenericDDR -- "manages" --> ReadBuf["read_buffer: ReqBuffer"]
        GenericDDR -- "manages" --> WriteBuf["write_buffer: ReqBuffer"]
    end

    Enqueue --> ReadBuf
    ReadBuf --> GetReady
    GetReady --> Scheduler["IScheduler::compare()"]
```

**Sources:** [src/controllers/controller.h:100-110](), [src/controllers/generic_ddr.cpp:20-45]()

---

## Request Lifecycle

The lifecycle of a request spans from the `IFrontEnd` through the `IMemorySystem` into the `IDRAMController`.

### 1. Generation and Arrival
A frontend (e.g., `SimpleO3`) generates a `Request` and calls `IMemorySystem::send()`.
* The `MemorySystem` uses the `IAddrMapper` to translate the `addr` into an `addr_vec` [src/base/request.h:20-20]().
* The request is routed to the specific `IDRAMController` based on the mapping [src/base/addr_mapper.h:15-25]().

### 2. Controller Enqueuing
The controller receives the request in its `enqueue()` method.
* If the corresponding `ReqBuffer` (Read or Write) is full, `enqueue()` returns `false`, signaling the frontend to retry [src/controllers/generic_ddr.cpp:55-65]().
* On success, the `arrive` timestamp is set to the current `m_clk` [src/base/request.h:26-26]().

### 3. Scheduling and Issuance
During the controller's `tick()`, the `IScheduler` picks a request from the `ReqBuffer`.
* The controller checks DRAM timing constraints via `IDRAM::check_timing()`.
* If ready, the command is issued via `IDRAM::update_timing()`.

### 4. Completion and Retirement
Once the `final_command` (e.g., `READ`) is completed and the data burst is finished:
* The request is moved to the `pending` buffer if necessary, then retired.
* The `depart` timestamp is recorded [src/base/request.h:27-27]().
* The `callback` is executed, notifying the frontend of completion [src/base/request.h:29-29]().

### Request Flow Diagram

```mermaid
sequenceDiagram
    participant FE as "IFrontEnd (SimpleO3)"
    participant MS as "IMemorySystem (GenericDRAM)"
    participant AM as "IAddrMapper"
    participant CTRL as "IDRAMController (GenericDDR)"
    participant DRAM as "IDRAM (DDR5)"

    FE->>MS: send(Request{addr, callback})
    MS->>AM: map(addr)
    AM-->>MS: addr_vec
    MS->>CTRL: enqueue(Request)
    CTRL->>CTRL: Check read_buffer.size()
    CTRL-->>MS: return true (accepted)
    
    Note over CTRL, DRAM: Simulation Ticks
    
    CTRL->>DRAM: check_timing(PRE/ACT/RD)
    DRAM-->>CTRL: ready
    CTRL->>DRAM: update_timing(RD)
    
    Note over CTRL: Data Burst Completion
    
    CTRL->>FE: request.callback(request)
    Note right of FE: Request Retired
```

**Sources:** [src/base/request.h:10-35](), [src/controllers/generic_ddr.cpp:40-120](), [src/base/addr_mapper.h:10-30]()

---

## Summary of Request States

| State | Buffer Location | Condition |
|-------|-----------------|-----------|
| **Arrived** | `read_buffer` / `write_buffer` | `IMemorySystem::send()` succeeded. |
| **Scheduled** | `read_buffer` / `write_buffer` | `IScheduler` selected this request for the current cycle. |
| **Issued** | N/A (Internal DRAM state) | `IDRAM::update_timing()` called for `final_command`. |
| **Pending** | `pending` buffer | Command issued, awaiting burst duration or protocol latency. |
| **Retired** | None (Deleted) | `callback()` invoked and request removed from controller. |

**Sources:** [src/controllers/controller.h:95-115](), [src/base/request.h:20-30]()

---

# Page: DRAM Models

# DRAM Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [python/ramulator/dram/__init__.py](python/ramulator/dram/__init__.py)
- [python/ramulator/dram/spec.py](python/ramulator/dram/spec.py)

</details>



## Overview

DRAM models in Ramulator 2.1 are defined using a Python-based Domain Specific Language (DSL) that allows for rapid prototyping of memory standards. These models are transpiled into C++ code by a `codegen` process, resulting in highly efficient `DRAMSpec` subclasses. Each model defines a hierarchical organization, a command set, timing constraints, and state machines that accurately simulate physical DRAM behavior.

Ramulator 2.1 supports a wide range of industry standards:
- **DDR**: DDR3, DDR4, DDR5 [python/ramulator/dram/__init__.py:7-13]()
- **Mobile**: LPDDR5, LPDDR6 [python/ramulator/dram/__init__.py:20-21]()
- **Graphics**: GDDR6, GDDR7 [python/ramulator/dram/__init__.py:14-15]()
- **High Bandwidth**: HBM1, HBM2, HBM3, HBM4 [python/ramulator/dram/__init__.py:16-19]()

For details on the DSL and code generation, see [DRAM Model Architecture](#5.1). For specific standard implementations, see [DDR3, DDR4, and DDR5 Models](#5.2), [LPDDR5 and LPDDR6 Models](#5.3), and [HBM and GDDR Models](#5.4).

Sources: [python/ramulator/dram/__init__.py:1-24](), [python/ramulator/dram/spec.py:1-21]()

## DRAM Model Architecture

The architecture of a DRAM model is defined in Python by subclassing `DRAMStandard` [python/ramulator/dram/spec.py:62-67](). This class serves as a template for the `codegen` tool to generate C++ headers and source files.

### Structural Components

Models are built from several key data structures:
- **Levels**: A dictionary defining the physical hierarchy (e.g., Rank, BankGroup, Bank) and their initial states [python/ramulator/dram/spec.py:71-71]().
- **Commands**: A list of supported bus commands (e.g., `ACT`, `RD`, `PRE`) [python/ramulator/dram/spec.py:72-72]().
- **Timing Constraints**: Defined using the `TimingConstraint` class, these specify the required cycles between preceding and following commands at specific hierarchy levels [python/ramulator/dram/spec.py:29-60]().
- **Presets**: Pre-defined organization (density, DQ width) and timing (JEDEC speed bins) configurations [python/ramulator/dram/spec.py:86-87]().

```mermaid
graph TD
    subgraph "Python DSL (Natural Language Space)"
        DS[DRAMStandard Subclass] --> L[levels]
        DS --> C[commands]
        DS --> TC[timing_constraints]
        DS --> OP[org_presets]
    end

    subgraph "C++ Code Entity Space"
        Spec[DRAMSpec Class] --> Nodes[DRAMDevice Tree]
        Spec --> CM[Command Meta]
        Spec --> TV[Timing Values]
        Nodes --> State[Node State Machine]
    end

    DS -- "python -m ramulator codegen" --> Spec
```

Sources: [python/ramulator/dram/spec.py:1-87]()

## Organization and Timing Configuration

### Organization Structure
The `org_presets` dictionary defines the physical layout of the chip, including its density and the count of nodes at each level of the hierarchy [python/ramulator/dram/spec.py:11-11](). Users can override these presets in the Python configuration script (e.g., changing the number of ranks) [python/ramulator/dram/spec.py:121-134]().

### Timing Parameters
Timing constraints are written as string expressions (e.g., `"nCL + nBL"`) that are resolved at runtime based on the selected `timing_preset` [python/ramulator/dram/spec.py:32-34](). This allows the same DRAM model to support multiple speed bins without re-coding the logic.

```mermaid
classDiagram
    class DRAMStandard {
        +str name
        +dict levels
        +list commands
        +list timing_constraints
        +dict org_presets
        +dict timing_presets
        +resolve()
    }
    class TimingConstraint {
        +str level
        +list preceding
        +list following
        +str latency
        +int window
        +bool sibling
    }
    DRAMStandard *-- TimingConstraint : defines
```

Sources: [python/ramulator/dram/spec.py:29-60](), [python/ramulator/dram/spec.py:110-150]()

## Node Hierarchy and State Machines

At runtime, the memory system instantiates a `DRAMDevice` (or `GenericDRAM` in C++), which builds a tree of `Node` objects. Each node represents a level in the hierarchy defined in the Python spec.

### Command Execution Logic
The behavior of the DRAM is governed by three primary mechanisms:
1.  **Prerequisites**: The model determines if a command requires a preceding command (e.g., a `RD` requires an `ACT` if the bank is closed) [python/ramulator/dram/spec.py:75-75]().
2.  **Actions**: When a command is issued, it triggers state transitions in the node tree (e.g., `ACT` changes a Bank state from `Closed` to `Opened`) [python/ramulator/dram/spec.py:71-73]().
3.  **Timing Checks**: Before issuing, the controller checks if all `TimingConstraints` associated with the command and its hierarchy level have been satisfied.

For details on the C++ implementation of these handlers, see [DRAM Model Architecture](#5.1).

Sources: [python/ramulator/dram/spec.py:13-21](), [README.md:175-182]()

## Supported DRAM Standards

Ramulator 2.1 provides comprehensive support for modern and emerging DRAM standards:

| Standard Category | Supported Models | Key Features |
| :--- | :--- | :--- |
| **DDR** | DDR3, DDR4, DDR5 | Bank groups, VRR (Variable Refresh Rate), RFM (Refresh Management) |
| **Mobile** | LPDDR5, LPDDR6 | Low power states, WCK2CK synchronization, multi-stage activation |
| **Graphics** | GDDR6, GDDR7 | High-speed signal integrity, dual-bus (row/column) architecture |
| **3D-Stacked** | HBM1, HBM2, HBM3, HBM4 | Pseudo-channel architecture, high-density stacking |

Sources: [python/ramulator/dram/__init__.py:7-23](), [README.md:24-29]()

---

# Page: DRAM Model Architecture

# DRAM Model Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [python/ramulator/codegen.py](python/ramulator/codegen.py)
- [python/ramulator/dram/spec.py](python/ramulator/dram/spec.py)

</details>



Ramulator 2.1 utilizes a dual-layer architecture for DRAM modeling: a **Python DSL** for high-level specification and a **C++ backend** for high-performance cycle-accurate simulation. This architecture allows users to define new DRAM standards using human-readable Python code, which is then transpiled into optimized C++ structures.

---

## DRAM Specification Structure

The DRAM model is centered around the `DRAMStandard` Python class and its C++ counterpart, `DRAMSpec`.

### Python DRAM DSL
DRAM standards are defined in `python/ramulator/dram/` by subclassing `DRAMStandard`. These specifications define the structural hierarchy, command set, state machine, and timing constraints.

*   **Levels**: A dictionary mapping hierarchy levels to their initial state (e.g., `{"Bank": "Closed"}`). [python/ramulator/dram/spec.py:71-71]()
*   **Commands & States**: Lists of strings defining the available command bus operations and internal device states. [python/ramulator/dram/spec.py:72-73]()
*   **Timing Constraints**: A list of `TimingConstraint` objects that define the required delay between command pairs. [python/ramulator/dram/spec.py:76-76]()
*   **Presets**: `org_presets` and `timing_presets` provide standard configurations (e.g., DDR4 8Gb x8, 2400R). [python/ramulator/dram/spec.py:86-87]()

### TimingConstraint DSL
The `TimingConstraint` class defines relationships between a `preceding` command and a `following` command at a specific hierarchy level.

```python
TimingConstraint(
    level="Rank", 
    preceding=["ACT"], 
    following=["ACT"], 
    latency="nFAW", 
    window=4
)
```
*   **Latency Expressions**: Latencies are strings (e.g., `"nCL + nBL"`) evaluated by Python at configuration time using the resolved timing values. [python/ramulator/dram/spec.py:32-34]()
*   **Windowing**: The `window` parameter supports constraints like `nFAW`, where the 4th `ACT` must be separated from the 1st by a specific duration. [python/ramulator/dram/spec.py:43-43]()
*   **Siblings**: The `sibling` flag indicates if the constraint applies to other nodes at the same level (e.g., `tRRD` between different banks). [python/ramulator/dram/spec.py:44-44]()

**Sources:** [python/ramulator/dram/spec.py:1-110]()

---

## Code Generation (Codegen)

The `codegen.py` script transpiles Python DRAM specifications into C++ headers. This eliminates the need to manually maintain C++ enums and static arrays.

### Transpilation Mapping
| Python Entity | C++ Output |
| :--- | :--- |
| `levels` | `struct Level { enum { ... } };` |
| `commands` | `struct Command { enum { ... } };` |
| `states` | `struct State { enum { ... } };` |
| `timing_params` | `struct Timing { enum { ... } };` |
| `TimingConstraint` | `DRAMSpec::timing_constraints` (vector) |

The generated C++ class inherits from `DRAMSpec` and self-populates its metadata in the constructor. [python/ramulator/codegen.py:41-154]()

```mermaid
graph LR
    subgraph "Python DSL [python/ramulator/dram/]"
        PY["DDR4(DRAMStandard)"]
        TC["TimingConstraint"]
    end

    subgraph "Codegen [python/ramulator/codegen.py]"
        CG["generate_header()"]
    end

    subgraph "C++ Backend [src/dram/]"
        CPP["DDR4 : public DRAMSpec"]
        ENUMS["Command/Level Enums"]
    end

    PY --> CG
    TC --> CG
    CG --> CPP
    CG --> ENUMS
```

**Sources:** [python/ramulator/codegen.py:1-212]()

---

## DRAM Device Node Tree

The physical DRAM hierarchy is modeled as a tree of `DRAMDevice` nodes.

### Node Hierarchy
Each `DRAMDevice` node represents a specific level (Channel, Rank, Bank, etc.). 
*   **State**: Each node tracks its current state via `m_state`. [src/dram/dram.h:35-35]()
*   **Timing**: Each node maintains `m_cmd_ready_clk`, a vector storing the earliest cycle each command can be issued at this level. [src/dram/dram.h:37-37]()
*   **History**: Nodes store `m_cmd_history` to satisfy windowed constraints. [src/dram/dram.h:38-38]()

### Recursive Tree Construction
The `GenericDRAM` component initializes the tree by reading the `organization` counts from the `DRAMSpec`. For each level, it creates the specified number of child nodes.

**Sources:** [src/dram/dram.h:23-75]()

---

## Command Handling Logic

The logic for how commands affect the DRAM device is decoupled from the hierarchy via **Handlers**.

### Prerequisite Handlers (`preq`)
Prerequisite handlers determine if a command can be issued immediately or if a setup command (like `ACT` or `PRE`) is required based on the current state.
*   **Example**: A `RD` command to a closed bank will return `ACT` as a prerequisite. [src/dram/commands/populate.h:21-25]()

### Action Handlers (`action`)
Action handlers define the state transitions that occur when a command is issued.
*   **Example**: Issuing `ACT` sets the bank state to `Opened` and records the row ID. [src/dram/commands/ACT.h:11-20]()

### Timing Updates (`update_timing`)
When a command is issued, `update_timing` is called recursively. It iterates through the `timing_constraints` defined in the spec:
1.  Calculates `future_ready_at = current_clk + constraint_value`.
2.  Updates `m_cmd_ready_clk` for the `following` command at the appropriate level. [src/dram/dram.h:150-170]()

```mermaid
sequenceDiagram
    participant Ctrl as "Controller"
    participant Dev as "DRAMDevice (Root)"
    participant Spec as "DRAMSpec"

    Ctrl->>Dev: check_ready(cmd, addr)
    Dev-->>Ctrl: return clk >= m_cmd_ready_clk[cmd]

    Ctrl->>Dev: issue_command(cmd, addr)
    Dev->>Spec: get_action(cmd)
    Spec-->>Dev: update_state()
    Dev->>Dev: update_timing(cmd, addr, clk)
    Note over Dev: Recursively updates m_cmd_ready_clk
```

**Sources:** [src/dram/dram.h:126-175](), [src/dram/commands/populate.h:10-50]()

---

## Summary of Key Classes

| Class | Role | File |
| :--- | :--- | :--- |
| `DRAMStandard` | Python base class for defining DRAM protocols. | [python/ramulator/dram/spec.py:62]() |
| `DRAMSpec` | C++ base class containing protocol metadata and constraints. | [src/dram/dram_spec.h:54]() |
| `DRAMDevice` | C++ class representing a node in the hierarchy tree. | [src/dram/dram.h:23]() |
| `GenericDRAM` | C++ component that manages the `DRAMDevice` tree and `DRAMSpec`. | [src/dram/dram.h:182]() |

**Sources:** [python/ramulator/dram/spec.py:1-180](), [src/dram/dram.h:1-200](), [src/dram/dram_spec.h:1-100]()

---

# Page: DDR3, DDR4, and DDR5 Models

# DDR3, DDR4, and DDR5 Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [python/ramulator/dram/ddr3.py](python/ramulator/dram/ddr3.py)
- [python/ramulator/dram/ddr4.py](python/ramulator/dram/ddr4.py)
- [python/ramulator/dram/ddr4_vrr.py](python/ramulator/dram/ddr4_vrr.py)
- [python/ramulator/dram/ddr5.py](python/ramulator/dram/ddr5.py)
- [python/ramulator/dram/ddr5_rfm.py](python/ramulator/dram/ddr5_rfm.py)
- [python/ramulator/dram/ddr5_rfm_vrr.py](python/ramulator/dram/ddr5_rfm_vrr.py)
- [python/ramulator/dram/ddr5_vrr.py](python/ramulator/dram/ddr5_vrr.py)

</details>



This page provides a technical deep dive into the implementation of DDR3, DDR4, and DDR5 DRAM models within Ramulator2. These models are defined using the Python DSL and transpiled to C++ for simulation. They cover standard organizational structures, command sets, timing parameters, and specialized variants designed for RowHammer mitigation (RFM, VRR, PRAC).

## 1. DDR3 Model Implementation

The DDR3 implementation follows the JEDEC DDR3 standard, utilizing a hierarchy of Channel, Rank, Bank, Row, and Column.

### 1.1 Organization and Hierarchy
DDR3 utilizes a flat bank structure without the bank groups found in later standards.
*   **Levels**: `Channel`, `Rank`, `Bank`, `Row`, `Column` [python/ramulator/dram/ddr3.py:12-18]().
*   **Internal Prefetch**: 8n [python/ramulator/dram/ddr3.py:8]().
*   **Presets**: Supports various densities (1Gb to 8Gb) and widths (x4, x8, x16) [python/ramulator/dram/ddr3.py:136-145]().

### 1.2 Commands and Timing
*   **Commands**: `ACT`, `PREpb`, `PREab`, `RD`, `WR`, `RDA`, `WRA`, `REFab` [python/ramulator/dram/ddr3.py:21]().
*   **Timing Resolution**: Secondary timings like `nRFC`, `nRRD`, and `nFAW` are resolved dynamically based on device density and bus rate [python/ramulator/dram/ddr3.py:81-85]().

**Sources:** [python/ramulator/dram/ddr3.py:1-145]()

---

## 2. DDR4 Model Implementation

DDR4 introduces **Bank Groups** to allow higher data rates by interleaving accesses across different groups.

### 2.1 Hierarchy and Architecture
*   **Levels**: `Channel`, `Rank`, `BankGroup`, `Bank`, `Row`, `Column` [python/ramulator/dram/ddr4.py:12-19]().
*   **Bank Grouping**: Timing constraints distinguish between same-group (`_L` suffix) and different-group (`_S` suffix) accesses, such as `nCCDL`/`nCCDS` and `nRRDL`/`nRRDS` [python/ramulator/dram/ddr4.py:70-74]().

### 2.2 RowHammer Mitigation: DDR4_VRR
`DDR4_VRR` extends the base DDR4 model to support **Victim Row Refresh (VRR)**, a mechanism used by defenses like TWiCe.
*   **Command**: Adds the `VRR` command [python/ramulator/dram/ddr4_vrr.py:10]().
*   **Timing**: Introduces `nVRR`, typically modeled as 280ns (converted to cycles) to represent the time needed to refresh victim rows [python/ramulator/dram/ddr4_vrr.py:25-26]().

**Sources:** [python/ramulator/dram/ddr4.py:1-163](), [python/ramulator/dram/ddr4_vrr.py:1-27]()

---

## 3. DDR5 Model Implementation

DDR5 evolves the architecture by increasing bank groups, doubling prefetch, and introducing new refresh management features.

### 3.1 Key Architectural Differences
*   **Prefetch**: Increased to 16n [python/ramulator/dram/ddr5.py:8]().
*   **Command Cycles**: Many commands (ACT, RD, WR) are 2-cycle commands on the CA bus [python/ramulator/dram/ddr5.py:28]().
*   **Timing**: Separates read and write CAS timings (e.g., `nCCDS_WR` vs `nCCDS`) [python/ramulator/dram/ddr5.py:55-57]().

### 3.2 Refresh Management (RFM) and VRR Variants
Ramulator2 provides several DDR5 variants to model modern RowHammer defenses:
*   **DDR5_RFM**: Implements JEDEC Refresh Management. Adds `RFMab` (all-bank) and `RFMpb` (per-bank) commands [python/ramulator/dram/ddr5_rfm.py:10]().
*   **DDR5_VRR**: Adds the `VRR` command to base DDR5 for modeling targeted refreshes [python/ramulator/dram/ddr5_vrr.py:10]().
*   **DDR5_RFM_VRR**: A hybrid model where `RFMab` is the controller-visible command, while `VRR` is used by in-DRAM TRR plugins to model internal victim refreshes [python/ramulator/dram/ddr5_rfm_vrr.py:7-10]().

**DDR5 Request to Command Mapping**
```mermaid
graph TD
    subgraph "Request Space (Frontend/Controller)"
        R_RD["'Read'"]
        R_WR["'Write'"]
        R_RFM["'RFM'"]
    end

    subgraph "Code Entity (DDR5_RFM Class)"
        C_RD["RD (Column level)"]
        C_WR["WR (Column level)"]
        C_RFM["RFMab (Rank level)"]
    end

    R_RD -->|supported_requests| C_RD
    R_WR -->|supported_requests| C_WR
    R_RFM -->|supported_requests| C_RFM
```
**Sources:** [python/ramulator/dram/ddr5.py:1-110](), [python/ramulator/dram/ddr5_rfm.py:1-45](), [python/ramulator/dram/ddr5_rfm_vrr.py:1-32](), [python/ramulator/dram/ddr5_vrr.py:1-28]()

---

## 4. Technical Implementation Details

The implementation of these standards relies on the `DRAMStandard` Python base class and the generated C++ `DRAMSpec`.

### 4.1 Timing Constraint DSL
Timing constraints are defined using a structured DSL that specifies the scope (level), preceding/following commands, and the latency.
*   **Example**: `TimingConstraint(level="Bank", preceding=["ACT"], following=["RD"], latency="nRCD")` [python/ramulator/dram/ddr3.py:70]().
*   **Windowed Constraints**: Used for parameters like `nFAW` (Four Activate Window) where 4 `ACT` commands must be spaced by a specific window [python/ramulator/dram/ddr4.py:59]().

### 4.2 State Machine and Hierarchy
The hierarchy and initial states are defined in the `levels` dictionary.
*   **Hierarchy**: `Channel` -> `Rank` -> `BankGroup` (DDR4/5) -> `Bank` -> `Row` [python/ramulator/dram/ddr4.py:12-19]().
*   **States**: Common states include `Opened`, `Closed`, and `N_A` (Not Applicable for non-row/bank levels) [python/ramulator/dram/ddr3.py:24]().

**DRAM Model Class Hierarchy**
```mermaid
classDiagram
    class DRAMStandard {
        <<Python DSL>>
        +levels
        +commands
        +timing_constraints
        +resolve_secondary_timings()
    }
    class DDR3 {
        +org_presets
        +timing_presets
    }
    class DDR4 {
        +org_presets
        +timing_presets
    }
    class DDR4_VRR {
        +VRR command
    }
    class DDR5 {
        +command_cycles
    }
    class DDR5_RFM {
        +RFMab/RFMpb commands
    }

    DRAMStandard <|-- DDR3
    DRAMStandard <|-- DDR4
    DDR4 <|-- DDR4_VRR
    DRAMStandard <|-- DDR5
    DDR5 <|-- DDR5_RFM
    DDR5_RFM <|-- DDR5_RFM_VRR
```

**Sources:** [python/ramulator/dram/ddr3.py:11-25](), [python/ramulator/dram/ddr4.py:11-32](), [python/ramulator/dram/ddr5.py:11-40]()

---

## 5. Power Modeling

Power modeling is supported through current and voltage parameters defined in the `timing_presets` or resolved via secondary timing functions. While the specific current values (IDD) are often provided in the configuration or presets, the DRAM models provide the necessary command hooks (e.g., `ACT`, `RD`, `WR`) that the power modeling subsystem uses to track energy per cycle.

**Sources:** [python/ramulator/dram/ddr3.py:27-31](), [python/ramulator/dram/ddr4.py:28-32](), [python/ramulator/dram/ddr5.py:34-40]()

---

# Page: LPDDR5 and LPDDR6 Models

# LPDDR5 and LPDDR6 Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [python/ramulator/dram/lpddr5.py](python/ramulator/dram/lpddr5.py)
- [python/ramulator/dram/lpddr6.py](python/ramulator/dram/lpddr6.py)

</details>



## Purpose and Scope

This page provides a detailed technical reference for the LPDDR5 and LPDDR6 DRAM device models in Ramulator2. These models are defined using the Ramulator2 Python DSL, which allows for precise specification of hierarchy, command protocols, and complex timing constraints. This section covers LPDDR-specific features including two-stage activation, WCK2CK synchronization, per-bank refresh capabilities, and the architectural shifts introduced in LPDDR6.

## LPDDR5 Model Implementation

The LPDDR5 model implements low-power mobile DRAM features critical for accurate simulation of modern mobile memory systems. LPDDR5 introduces several architectural differences from traditional DDR standards, such as two-stage activation and specialized clock synchronization.

### Organization and Hierarchy
LPDDR5 defines a six-level hierarchy: **Channel → Rank → BankGroup → Bank → Row → Column** [python/ramulator/dram/lpddr5.py:12-19](). The model supports standard densities (2Gb to 32Gb) with a 16-bit DQ width per channel [python/ramulator/dram/lpddr5.py:218-243]().

### Commands and Two-Stage Activation
LPDDR5 uses a two-stage activation sequence to transition a bank from `Closed` to `Opened` [python/ramulator/dram/lpddr5.py:23-27]().

*   **ACT1**: The first stage of activation, providing the first part of the row address.
*   **ACT2**: The second stage of activation, providing the remainder of the row address.

The model tracks these states to ensure `ACT2` follows `ACT1` within the timing window defined by `nAAD` (Activate-to-Activate Delay) [python/ramulator/dram/lpddr5.py:48-48]().

### WCK2CK Synchronization
To save power, LPDDR5 uses a high-speed Write Clock (WCK) that is only synchronized to the Command Clock (CK) when data transfer is imminent.
*   **CAS_RD / CAS_WR**: These commands perform WCK2CK synchronization before a Read or Write [python/ramulator/dram/lpddr5.py:24-24]().
*   **Timing**: A `CAS_RD` must precede a `RD` command by `nCAS` cycles [python/ramulator/dram/lpddr5.py:68-69]().

### Per-Bank Refresh (REFpb)
LPDDR5 supports `REFpb`, allowing the controller to refresh one bank while others remain available for data access [python/ramulator/dram/lpddr5.py:26-26]().
*   **Constraints**: Specific timings like `nPBR2PBR` (Per-bank to per-bank) and `nPBR2ACT` (Per-bank to activation) are enforced at the Rank level [python/ramulator/dram/lpddr5.py:97-99]().

**Sources:** [python/ramulator/dram/lpddr5.py:1-124]()

---

## LPDDR6 Model Implementation

LPDDR6 introduces significant changes to the command protocol and data transfer mechanisms to support higher bandwidths (up to 10.667 Gbps and beyond).

### Command Protocol (Every-Other-CK)
Unlike LPDDR5 where commands occupy 1 `nCK`, LPDDR6 commands use an "every-other-CK" protocol, effectively making most commands 2 cycles long [python/ramulator/dram/lpddr6.py:32-40]().

### Variable Burst Lengths (Short vs. Long)
LPDDR6 supports different burst lengths, modeled in Ramulator2 as `_S` (Short) and `_L` (Long) command variants [python/ramulator/dram/lpddr6.py:27-28]().
*   **RD_S / WR_S**: Standard 32B payload transfers.
*   **RD_L / WR_L**: Extended transfers, which occupy the DQ bus for `nBL_min + nBL_min` cycles [python/ramulator/dram/lpddr6.py:67-68]().

### Data Payload and Prefetch
LPDDR6 physically transfers 12 DQ x 24 beats for a BL24 burst. Ramulator2 models this with an `internal_prefetch_size` of 16 and a `data_payload_bytes` of 32 [python/ramulator/dram/lpddr6.py:11-12]().

**Sources:** [python/ramulator/dram/lpddr6.py:1-125]()

---

## Mapping Logic to Code Entities

The following diagrams illustrate how the LPDDR specifications are translated into the `DRAMStandard` Python classes and subsequently the C++ `DRAMSpec`.

### LPDDR Command and Timing Mapping
Title: LPDDR DSL to Code Entity Mapping
```mermaid
graph TD
    subgraph "Python DSL (lpddr5.py / lpddr6.py)"
        PY_LVL["levels = {...}"]
        PY_CMD["commands = [...]"]
        PY_CON["timing_constraints = [...]"]
        PY_ORG["org_presets = {...}"]
    end

    subgraph "Generated C++ (DRAMSpec)"
        CPP_LVL["Level Enum"]
        CPP_CMD["Command Enum"]
        CPP_TC["TimingConstraint Objects"]
        CPP_ACT["Action Handlers (preq/action)"]
    end

    PY_LVL -->|codegen.py| CPP_LVL
    PY_CMD -->|codegen.py| CPP_CMD
    PY_CON -->|codegen.py| CPP_TC
    PY_CMD -->|logic mapping| CPP_ACT
```
**Sources:** [python/ramulator/dram/lpddr5.py:12-100](), [python/ramulator/dram/lpddr6.py:15-125]()

### LPDDR5 Two-Stage Activation Flow
Title: LPDDR5 ACT1-ACT2 State Flow in Code
```mermaid
sequenceDiagram
    participant Controller
    participant DRAMDevice
    participant State as "Bank State Machine"

    Controller->>DRAMDevice: Issue ACT1
    DRAMDevice->>State: Transition: Closed -> Activating
    Note over State: Enforce nAAD (Activate-to-Activate)
    Controller->>DRAMDevice: Issue ACT2
    DRAMDevice->>State: Transition: Activating -> Opened
    Note over State: Enforce nRCD (Row-to-Column)
```
**Sources:** [python/ramulator/dram/lpddr5.py:23-48](), [python/ramulator/dram/lpddr5.py:111-114]()

---

## Technical Summary Table

| Feature | LPDDR5 Implementation | LPDDR6 Implementation |
| :--- | :--- | :--- |
| **Hierarchy** | Chan-Rank-BG-Bank-Row-Col | Chan-Rank-BG-Bank-Row-Col |
| **Command Width** | 1 `nCK` | 2 `nCK` (Every-other-CK) |
| **Activation** | 2-stage (ACT1, ACT2) | 2-stage (ACT1, ACT2) |
| **Refresh** | All-bank (REFab), Per-bank (REFpb) | All-bank (REFab) |
| **Data Access** | Requires `CAS_RD`/`CAS_WR` sync | Requires `CAS` sync |
| **Burst Lengths** | Fixed BL16 (internal) | Short (_S) and Long (_L) |

**Sources:** [python/ramulator/dram/lpddr5.py:6-57](), [python/ramulator/dram/lpddr6.py:6-60]()

---

# Page: HBM and GDDR Models

# HBM and GDDR Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [python/ramulator/dram/gddr6.py](python/ramulator/dram/gddr6.py)
- [python/ramulator/dram/gddr7.py](python/ramulator/dram/gddr7.py)
- [python/ramulator/dram/hbm1.py](python/ramulator/dram/hbm1.py)
- [python/ramulator/dram/hbm2.py](python/ramulator/dram/hbm2.py)
- [python/ramulator/dram/hbm3.py](python/ramulator/dram/hbm3.py)
- [python/ramulator/dram/hbm4.py](python/ramulator/dram/hbm4.py)

</details>



This page describes the implementation of High Bandwidth Memory (HBM1, HBM2, HBM3, HBM4) and Graphics Double Data Rate (GDDR6, GDDR7) DRAM models in Ramulator2. These models are defined using the Python DSL and focus on high-performance architectures characterized by wide interfaces, pseudochannel structures, dual-bus (row/column) command architectures, and specialized timing constraints for high-speed operation.

## High Bandwidth Memory (HBM) Series

The HBM models in Ramulator2 implement stacked DRAM architecture. Starting with HBM2, these models utilize a **Pseudochannel** architecture to improve bank utilization by splitting a physical channel's resources.

### Hierarchy and Architecture
The HBM series evolves in complexity across generations, primarily through the addition of hierarchy levels and specialized commands.

*   **HBM1**: Standard hierarchy of `Channel`, `BankGroup`, `Bank`, `Row`, `Column` [python/ramulator/dram/hbm1.py:12-18]().
*   **HBM2**: Introduces the `PseudoChannel` level [python/ramulator/dram/hbm2.py:12-19](). A physical channel is split into two independent pseudochannels that share the same command and data bus but operate on different sets of banks.
*   **HBM3 & HBM4**: Add the `Sid` (Stack ID) level to support higher density stacks [python/ramulator/dram/hbm3.py:13-21](), [python/ramulator/dram/hbm4.py:12-20]().

### Dual-Bus Command Architecture
HBM models utilize a dual-bus architecture where Row and Column commands are issued on separate buses. This allows for concurrent issuance of an `ACT` or `PRE` command alongside a `RD` or `WR` command.
*   **Row Commands**: `ACT`, `PREpb`, `PREab`, `REFab`, `REFpb`, and `RFM` (HBM3/4) [python/ramulator/dram/hbm3.py:42]().
*   **Column Commands**: `RD`, `WR`, `RDA`, `WRA` [python/ramulator/dram/hbm3.py:43]().

### Refresh and RFM
HBM3 and HBM4 implement **Refresh Management (RFM)** commands (`RFMab`, `RFMpb`) to mitigate RowHammer effects, similar to DDR5 [python/ramulator/dram/hbm3.py:28-29](), [python/ramulator/dram/hbm4.py:26-27](). These models also support per-bank refresh (`REFpb`), which allows other banks in the same pseudochannel to remain available during the refresh operation.

**HBM DSL to Code Mapping**
```mermaid
graph TD
    subgraph "Python DSL (hbm3.py)"
        HBM3_Class["class HBM3(DRAMStandard)"]
        HBM3_Levels["levels = {PseudoChannel, Sid, BankGroup...}"]
        HBM3_Timing["TimingConstraint(level='Sid', ..., latency='nCCDR', sibling=True)"]
    end

    subgraph "Generated C++ (ramulator2)"
        HBM3_Spec["class HBM3 : public DRAMSpec"]
        HBM3_Node["DRAMDevice (Tree Structure)"]
        HBM3_Cmds["enum class Command : int"]
    end

    HBM3_Class -- "codegen.py" --> HBM3_Spec
    HBM3_Levels -- "Populates" --> HBM3_Node
    HBM3_Timing -- "Defines" --> HBM3_Cmds
```
Sources: [python/ramulator/dram/hbm3.py:6-21](), [python/ramulator/dram/hbm3.py:121-126]()

## GDDR6 and GDDR7 Implementations

GDDR models are designed for extreme throughput, utilizing high-speed clocking and specialized command timings.

### GDDR6: Dual-Channel Architecture
GDDR6 is modeled with a hierarchy of `Channel`, `BankGroup`, `Bank`, `Row`, and `Column` [python/ramulator/dram/gddr6.py:20-26]().
*   **Internal Prefetch**: Uses a 16n prefetch architecture [python/ramulator/dram/gddr6.py:15]().
*   **Timing Specifics**: Includes `nCCDS` (Short) and `nCCDL` (Long) constraints at the `Channel` and `BankGroup` levels respectively to handle bank group interleaving [python/ramulator/dram/gddr6.py:74-75](), [python/ramulator/dram/gddr6.py:114-115]().

### GDDR7: Advanced Clocking and Dual-Bus
GDDR7 introduces several architectural advancements modeled in Ramulator2:
*   **CK4 Timing Unit**: The model operates based on a CK4 timing unit [python/ramulator/dram/gddr7.py:4]().
*   **RCK Commands**: Implements `RCKSTRT` and `RCKSTOP` commands to manage the read clock, with specific constraints like `nRCKSTRT2RD` [python/ramulator/dram/gddr7.py:38-39](), [python/ramulator/dram/gddr7.py:180]().
*   **Command Cycles**: Differentiates between 2-cycle commands (`ACT`, `RD`, `WR`) and 1-cycle commands (`PRE`, `REF`, `RFM`) [python/ramulator/dram/gddr7.py:42-56]().

**GDDR7 Command Flow and State Mapping**
```mermaid
graph LR
    subgraph "GDDR7 Commands"
        ACT["ACT (2 cycles)"]
        RD["RD (2 cycles)"]
        RCKSTRT["RCKSTRT (2 cycles)"]
        PREpb["PREpb (1 cycle)"]
    end

    subgraph "Timing Logic (gddr7.py)"
        nRCKSTRT2RD["nRCKSTRT2RD"]
        nCCDSB["nCCDSB (Same Bank)"]
        nRTW["nRTW (Read to Write)"]
    end

    RCKSTRT -->|Latency: nRCKSTRT2RD| RD
    RD -->|Latency: nCCDSB| RD
    RD -->|Latency: nRTW| WR["WR"]
```
Sources: [python/ramulator/dram/gddr7.py:42-56](), [python/ramulator/dram/gddr7.py:125-138](), [python/ramulator/dram/gddr7.py:180]()

## Implementation Details

### Timing Constraint DSL
All HBM and GDDR models utilize the `TimingConstraint` class to define protocol rules. This includes:
*   **Level-based constraints**: Constraints applied at `Channel`, `PseudoChannel`, `BankGroup`, or `Bank` levels [python/ramulator/dram/hbm2.py:57-119]().
*   **Sibling constraints**: Used in HBM3/4 for `nCCDR` to define timing between different `Sid` levels [python/ramulator/dram/hbm3.py:125]().
*   **Windowed constraints**: Used for `nFAW` (Four Activate Window) to limit 4 `ACT` commands within a specific time window [python/ramulator/dram/hbm1.py:72]().

### Secondary Timing Resolution
Since HBM and GDDR standards often define timings in nanoseconds, the `resolve_secondary_timings` method converts these to clock cycles (`nParam`) based on the provided `tCK_ps` [python/ramulator/dram/hbm1.py:111-123](), [python/ramulator/dram/gddr7.py:186-209]().

| Feature | HBM1/2 | HBM3/4 | GDDR6 | GDDR7 |
| :--- | :--- | :--- | :--- | :--- |
| **Prefetch** | 2/4 | 8 | 16 | 32 |
| **Bus** | Dual | Dual | Single | Dual |
| **RFM** | No | Yes | No | Yes |
| **Pseudochannel** | HBM2 only | Yes | No | No |

Sources: [python/ramulator/dram/hbm1.py:8](), [python/ramulator/dram/hbm2.py:8](), [python/ramulator/dram/hbm3.py:8-9](), [python/ramulator/dram/hbm4.py:8-9](), [python/ramulator/dram/gddr6.py:15](), [python/ramulator/dram/gddr7.py:16]()

### Data Flow for Command Issuance
When a controller issues a command to an HBM or GDDR device:
1.  The `DRAMDevice` tree (generated from the `levels` dict) receives the command at the target leaf (Bank/Row) [python/ramulator/dram/hbm3.py:13-21]().
2.  The `check_timing` logic traverses up to the `Channel` level, checking every `TimingConstraint` defined in the DSL.
3.  For HBM3/4, the `tick_multiplier = 2` allows the simulator to model commands that occupy half a clock cycle (e.g., `PRE`, `REF` occupying 0.5 CK) [python/ramulator/dram/hbm3.py:9](), [python/ramulator/dram/hbm3.py:34-39]().

Sources: [python/ramulator/dram/hbm3.py:9-39](), [python/ramulator/dram/hbm4.py:9-34](), [python/ramulator/dram/gddr7.py:42-56]()

---

# Page: DRAM Controllers

# DRAM Controllers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [python/ramulator/controller/__init__.py](python/ramulator/controller/__init__.py)
- [python/ramulator/controller/generic_ddr.py](python/ramulator/controller/generic_ddr.py)

</details>



## Purpose and Scope

DRAM Controllers in Ramulator2 manage the flow of memory requests from the Memory System to DRAM devices. They implement scheduling policies, refresh management, row buffer policies, and command timing constraints. The controller sits between the Memory System and DRAM models in the hierarchy and serves as a critical component in determining system performance and behavior.

Ramulator2 features a highly modular controller architecture where the core logic is separated into specialized components (Schedulers, Refresh Managers, etc.) and extensible via a Plugin system.

This page provides a high-level overview of the controller architecture. For detailed information about specific implementations and subsystems, see the following child pages:

*   **[Generic DDR Controller](#6.1)**: Deep dive into the `GenericDDR` controller, focusing on the tick cycle, three-buffer hierarchy (active/priority/normal), and write watermarks.
*   **[HBM Controllers](#6.2)**: Explanation of `HBM12` and `HBM34` controllers, including pseudochannel management and dual-bus scheduling.
*   **[LPDDR5, LPDDR6, and GDDR7 Controllers](#6.3)**: Specialized controllers for mobile and graphics standards, handling WCK synchronization and protocol-specific scheduling.
*   **[BlockHammer & PRAC Controllers](#6.4)**: Details on specialized controllers for security and reliability, such as `BlockHammer` for RowHammer throttling and `PRAC` for probabilistic activation control.

## Interface Definition

The `IDRAMController` interface establishes the contract for all DRAM controller implementations. It inherits from `Clocked` to participate in the simulation's cycle-by-cycle execution.

```mermaid
classDiagram
    class IDRAMController {
        <<interface>>
        +IDRAM* m_dram
        +IScheduler* m_scheduler
        +IRefreshManager* m_refresh
        +IRowPolicy* m_rowpolicy
        +IAddrMapper* m_addrmapper
        +vector~IControllerPlugin*~ m_plugins
        +int m_channel_id
        +send(Request& req)* bool
        +priority_send(Request& req)* bool
        +tick()* void
    }
    
    note for IDRAMController "Defined in src/base/request.h and controller implementations"
```

Key members and methods:
*   `send(Request&)`: Enqueues a normal memory request into the controller's buffers [src/ramulator/controller/controller.h:43-43]().
*   `priority_send(Request&)`: Enqueues a high-priority request, often used by plugins to inject commands [src/ramulator/controller/controller.h:49-49]().
*   `tick()`: Advances the controller's state by one clock cycle, typically involving scheduling and command issuance [src/ramulator/controller/controller.h:55-55]().
*   **Sub-components**: The interface holds pointers to the DRAM device (`m_dram`), scheduler (`m_scheduler`), refresh manager (`m_refresh`), row policy (`m_rowpolicy`), and address mapper (`m_addrmapper`) [src/ramulator/controller/controller.h:26-31]().

Sources: [src/ramulator/controller/controller.h:22-57]()

## Controller Architecture

### Component Relationships

The controller acts as a central orchestrator, delegating specific logic to specialized sub-interfaces defined in the component system.

```mermaid
graph LR
    subgraph "IDRAMController [controller.h]"
        CTRL["Controller Implementation"]
    end

    CTRL --> SCHED["IScheduler [scheduler.h]"]
    CTRL --> REFRESH["IRefreshManager [refresh.h]"]
    CTRL --> ROWP["IRowPolicy [rowpolicy.h]"]
    CTRL --> DRAM["IDRAM [dram.h]"]
    CTRL --> ADDR["IAddrMapper [addr_mapper.h]"]
    CTRL --> PLUGINS["IControllerPlugin [plugin.h]"]

    SCHED -- "Decides next req" --> CTRL
    REFRESH -- "Triggers Ref" --> CTRL
    ROWP -- "Precharge decisions" --> CTRL
    CTRL -- "Issues Commands" --> DRAM
    PLUGINS -- "Observes/Injects" --> CTRL
```

Sources: [src/ramulator/controller/controller.h:26-34](), [python/ramulator/controller/generic_ddr.py:20-25]()

### Implementation Hierarchy

Ramulator2 provides several concrete implementations of the `IDRAMController` interface, tailored for different DRAM standards and research purposes:

| Python Class | C++ Implementation Class | Purpose |
| :--- | :--- | :--- |
| `GenericDDR` | `GenericDDRController` | Standard controller for DDR3/4/5 with R/W buffers. |
| `HBM12` / `HBM34` | `HBMController` | Specialized for HBM pseudochannels and dual-bus. |
| `LPDDR5` / `LPDDR6` | `LPDDRController` | Handles mobile-specific timings and WCK. |
| `BlockHammer` | `BlockHammerController` | Integrates BlockHammer RowHammer defense. |
| `PRAC` | `PRACController` | Implements Probabilistic Row Activation Control. |

Sources: [python/ramulator/controller/__init__.py:7-16](), [python/ramulator/controller/generic_ddr.py:13-14](), [python/ramulator/controller/hbm34.py:13-14]()

## Controller Subsystems

The controller's behavior is highly modular, defined by the following subsystems (detailed in [Controller Subsystems](#7)):

### Schedulers
Schedulers (implementing `IScheduler`) determine the priority of pending requests.
*   **FRFCFS**: First-Ready, First-Come-First-Served [python/ramulator/scheduler/frfcfs.py]().
*   **FRFCFS_RowHit**: Prioritizes row hits to maximize throughput [python/ramulator/scheduler/frfcfs_rowhit.py]().

### Refresh Managers
Refresh Managers (implementing `IRefreshManager`) handle the issuance of refresh commands.
*   **AllBankRefresh**: Refreshes all banks simultaneously.
*   **PerBankRefresh**: Refreshes banks individually to reduce blocking.

### Plugins
Plugins (implementing `IControllerPlugin`) allow for extensible logic without modifying the core controller code. They are used for telemetry and RowHammer defenses.
*   **Telemetry**: `CommandCounter`, `CmdTraceRecorder` [python/ramulator/controller_plugin/__init__.py]().
*   **Defenses**: `PARA`, `Graphene`, `AQUA`, `BlockHammer` [python/ramulator/controller_plugin/__init__.py]().

Sources: [python/ramulator/controller/generic_ddr.py:20-25](), [python/ramulator/controller_plugin/__init__.py:7-27]()

## Request Processing Flow

1.  **Arrival**: The Memory System calls `send()` to pass a `Request` to the controller [src/ramulator/controller/controller.h:43-43]().
2.  **Buffering**: The controller places the request in internal `ReqBuffer` structures (e.g., read, write, or priority buffers) [python/ramulator/controller/generic_ddr.py:17-19]().
3.  **Ticking**: Every cycle, the simulation calls `tick()`.
4.  **Scheduling**: The controller asks the `IScheduler` to pick the best request from the buffers.
5.  **Timing & Constraints**: The controller checks the `IDRAM` device state. If the command is ready according to timing constraints, it is issued.
6.  **Completion**: Upon finishing the DRAM transaction, the controller invokes the request's callback to notify the frontend.

For details on the internal state machine and cycle-by-cycle logic, see **[Generic DDR Controller](#6.1)**.

Sources: [src/ramulator/controller/controller.h:43-55](), [python/ramulator/controller/generic_ddr.py:13-25]()

---

# Page: Generic DDR Controller

# Generic DDR Controller

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [python/ramulator/controller/generic_ddr.py](python/ramulator/controller/generic_ddr.py)

</details>



## Purpose and Scope

The `GenericDDR` controller (implemented as `GenericDDRController` in C++) is the primary memory controller in Ramulator 2.1. It is designed to work with standard DDR protocols (DDR3/4/5) and provides a highly modular architecture for managing request buffering, scheduling, and command issuance. It manages the complete lifecycle of memory requests from arrival to completion, including write-to-read forwarding and watermark-based write mode switching.

**Sources:** [python/ramulator/controller/generic_ddr.py:13-26](), [src/ramulator/controller/impl/generic_ddr_controller.cpp:1-10]()

---

## Component Configuration

The controller is defined in the Python DSL and maps to the C++ `GenericDDR` implementation. It aggregates several child components that define its behavior.

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `wr_low_watermark` | `float` | 0.2 | Threshold to exit write mode (20% full). |
| `wr_high_watermark` | `float` | 0.8 | Threshold to enter write mode (80% full). |
| `read_buffer_size` | `int` | 32 | Maximum capacity of the read request buffer. |
| `write_buffer_size` | `int` | 32 | Maximum capacity of the write request buffer. |
| `priority_buffer_size` | `int` | 1568 | Maximum capacity for high-priority/maintenance requests. |

### Child Components
- **`scheduler`**: Implements the `IScheduler` interface (e.g., `FRFCFS`).
- **`refresh_manager`**: Manages DRAM refresh timing and command injection.
- **`row_policy`**: Determines when to close (precharge) open rows.
- **`addr_mapper`**: Maps physical addresses to DRAM hierarchy coordinates.
- **`dram`**: The DRAM device model (e.g., `DDR4`, `DDR5`).
- **`controller_plugins`**: A list of plugins for features like RowHammer defense or trace recording.

**Sources:** [python/ramulator/controller/generic_ddr.py:13-25](), [src/ramulator/controller/impl/generic_ddr_controller.cpp:30-65]()

---

## Buffer Hierarchy

The `GenericDDR` controller maintains a three-buffer hierarchy to categorize requests by priority and state.

### Buffer Architecture Diagram

```mermaid
graph TB
    subgraph "External Sources"
        Frontend["IFrontEnd<br/>(send requests)"]
        Plugins["IControllerPlugin<br/>(priority_send)"]
    end
    
    subgraph "GenericDDR Controller Buffers"
        ReadBuf["m_read_buffer<br/>ReqBuffer<br/>───────<br/>Read requests<br/>from frontend"]
        WriteBuf["m_write_buffer<br/>ReqBuffer<br/>───────<br/>Write requests<br/>from frontend"]
        PriorityBuf["m_priority_buffer<br/>ReqBuffer<br/>───────<br/>High-priority requests<br/>(e.g., Refresh, VRR)"]
        ActiveBuf["m_active_buffer<br/>ReqBuffer<br/>───────<br/>Requests with row<br/>already activated"]
        PendingQ["m_pending<br/>std::deque<Request><br/>───────<br/>Reads awaiting<br/>DRAM data (RL)"]
    end
    
    subgraph "Subsystems"
        Scheduler["IScheduler<br/>get_best_request()"]
        DRAM["IDRAM<br/>issue_command()"]
    end
    
    Frontend -->|"send()"| ReadBuf
    Frontend -->|"send()"| WriteBuf
    Plugins -->|"priority_send()"| PriorityBuf
    
    ReadBuf --> Scheduler
    WriteBuf --> Scheduler
    PriorityBuf -->|"High Priority"| Scheduler
    ActiveBuf -->|"Highest Priority"| Scheduler
    
    Scheduler --> DRAM
    DRAM -->|"If read issued"| PendingQ
    DRAM -->|"If ACT issued"| ActiveBuf
```

### Buffer Descriptions

| Buffer | Type | Purpose |
|--------|------|---------|
| `m_active_buffer` | `ReqBuffer` | Stores requests whose target row is already open in the DRAM device. These have the highest priority to maximize row hits. |
| `m_priority_buffer` | `ReqBuffer` | Used for maintenance commands (Refresh, RFM, etc.) or plugin-injected requests. It must be drained before normal R/W requests. |
| `m_read_buffer` | `ReqBuffer` | Standard read requests from the frontend. |
| `m_write_buffer` | `ReqBuffer` | Standard write requests from the frontend. |
| `m_pending` | `std::deque` | A queue for read requests that have been issued to DRAM and are waiting for the read latency (`RL`) to elapse. |

**Sources:** [src/ramulator/controller/impl/generic_ddr_controller.cpp:11-16](), [src/ramulator/controller/impl/generic_ddr_controller.cpp:328-350]()

---

## Tick Cycle Operation

The `tick()` method is the core execution loop of the controller, called every cycle by the memory system.

### Tick Flow Diagram

```mermaid
graph TD
    Start["tick() begins<br/>m_clk++"] --> ServeReads["serve_completed_reads()<br/>Check m_pending queue"]
    ServeReads --> RefreshTick["m_refresh->tick()<br/>Check for refresh needs"]
    RefreshTick --> Schedule["schedule_request()<br/>Find best candidate"]
    Schedule --> RowPolicy["m_rowpolicy->update()<br/>Precharge logic"]
    RowPolicy --> Plugins["Plugin update() loop"]
    Plugins --> Found{"Request<br/>found?"}
    
    Found -->|"Yes"| Issue["m_dram->issue_command()<br/>Update Stats"]
    Found -->|"No"| End["tick() ends"]
    
    Issue --> BufferMgmt["Move request to<br/>Active or Pending buffer"]
    BufferMgmt --> End
```

### Execution Steps
1. **Clock Increment**: Advances the controller's internal cycle counter.
2. **Read Completion**: Checks `m_pending`. If a request's departure time matches `m_clk`, the callback is executed and the request is retired.
3. **Refresh Management**: Calls `m_refresh->tick()`. If a refresh is due, the manager injects a command into the `m_priority_buffer`.
4. **Scheduling**: Invokes `schedule_request()` which searches buffers in order: `Active` > `Priority` > (`Read` or `Write` based on mode).
5. **DRAM Interaction**: If a command is ready, it is issued to the `IDRAM` model.
6. **State Transition**:
    - If an `ACTIVATE` is issued, the request moves to `m_active_buffer`.
    - If a `READ` is issued, the request moves to `m_pending` with a departure time of `m_clk + RL`.
    - If a `WRITE` is issued, the request is removed from the buffer upon completion.

**Sources:** [src/ramulator/controller/impl/generic_ddr_controller.cpp:160-213](), [src/ramulator/controller/impl/generic_ddr_controller.cpp:287-307]()

---

## Write Mode & Watermarks

The controller uses a watermark-based hysteresis to switch between read and write modes, minimizing the overhead of bus turnaround cycles.

- **Entering Write Mode**: Triggered when `m_write_buffer.size() > wr_high_watermark * write_buffer_size` OR when the read buffer is empty.
- **Exiting Write Mode**: Triggered when `m_write_buffer.size() < wr_low_watermark * write_buffer_size` AND there are pending reads.

**Write-to-Read Forwarding**: In the `send()` method, the controller checks if a new read request targets an address currently in the `m_write_buffer`. If a match is found, the data is "forwarded" by scheduling the read to complete in the next cycle without accessing DRAM.

**Sources:** [src/ramulator/controller/impl/generic_ddr_controller.cpp:115-135](), [src/ramulator/controller/impl/generic_ddr_controller.cpp:314-324]()

---

## Statistics Collection

The `GenericDDR` controller tracks extensive performance and utilization metrics.

| Metric Group | Key Stats |
|--------------|-----------|
| **Request Counts** | `s_num_read_reqs`, `s_num_write_reqs` |
| **Row Buffer** | `s_row_hits`, `s_row_misses`, `s_row_conflicts` (tracked per-core and per-type) |
| **Latency** | `s_read_latency` (accumulated), `s_avg_read_latency` (calculated in `finalize()`) |
| **Queue Occupancy** | `s_queue_len_avg`, `s_read_queue_len_avg`, `s_write_queue_len_avg` |

Row hit classification is performed in `update_request_stats()` by querying the DRAM model's state using `m_dram->check_rowbuffer_hit()` and `m_dram->check_node_open()`.

**Sources:** [src/ramulator/controller/impl/generic_ddr_controller.cpp:22-55](), [src/ramulator/controller/impl/generic_ddr_controller.cpp:242-278](), [src/ramulator/controller/impl/generic_ddr_controller.cpp:391-400]()

---

# Page: HBM Controllers

# HBM Controllers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [python/ramulator/controller/hbm12.py](python/ramulator/controller/hbm12.py)
- [python/ramulator/controller/hbm34.py](python/ramulator/controller/hbm34.py)

</details>



This document provides a technical overview of the specialized HBM (High Bandwidth Memory) controllers in Ramulator2. These controllers are optimized for the unique architectural features of HBM standards, including pseudochannel management, dual-bus (Row/Column) command scheduling, and per-bank refresh integration.

## Purpose and Scope

HBM controllers in Ramulator2 are divided into two primary implementations:
1. **HBM12**: Designed for HBM1 and HBM2 standards.
2. **HBM34**: Designed for HBM3 and HBM4 standards, incorporating support for advanced features like RFM (Refresh Management).

Unlike generic DDR controllers, HBM controllers must manage a split command bus (Row and Column) that allows certain commands to be issued in parallel, and they must handle the fine-grained refresh mechanisms (per-bank refresh) typical of high-stack memory.

Sources: [python/ramulator/controller/hbm12.py:1-26](), [python/ramulator/controller/hbm34.py:1-26]()

## Architecture and Class Structure

The HBM controllers follow the standard Ramulator2 component-based architecture. They are defined in Python and transpiled to C++ implementations.

### Component Mapping

```mermaid
graph TD
    subgraph "Python DSL Space"
        HBM12_PY["class HBM12(Component)"]
        HBM34_PY["class HBM34(Component)"]
    end

    subgraph "C++ Implementation Space"
        HBM12_CPP["HBM12Controller"]
        HBM34_CPP["HBM34Controller"]
    end

    HBM12_PY -- "impl = 'HBM12'" --> HBM12_CPP
    HBM34_PY -- "impl = 'HBM34'" --> HBM34_CPP

    HBM12_CPP --> Scheduler["IScheduler"]
    HBM12_CPP --> Refresh["IRefreshManager"]
    HBM12_CPP --> RowPolicy["IRowPolicy"]
    HBM12_CPP --> DRAM["IDRAM"]
```
Sources: [python/ramulator/controller/hbm12.py:13-14](), [python/ramulator/controller/hbm34.py:13-14]()

### Configuration Parameters
Both `HBM12` and `HBM34` share a common set of parameters for buffer management and watermarks:

| Parameter | Type | Default | Description |
| :--- | :--- | :--- | :--- |
| `wr_low_watermark` | `float` | 0.2 | Occupancy threshold to switch from Write to Read mode. |
| `wr_high_watermark` | `float` | 0.8 | Occupancy threshold to switch from Read to Write mode. |
| `read_buffer_size` | `int` | 32 | Size of the read request queue. |
| `write_buffer_size` | `int` | 32 | Size of the write request queue. |
| `priority_buffer_size` | `int` | 1568 | Size of the priority/maintenance queue. |

Sources: [python/ramulator/controller/hbm12.py:15-19](), [python/ramulator/controller/hbm34.py:15-19]()

## Pseudochannel Management

HBM devices use **Pseudochannels (PC)** to provide higher effective bandwidth by splitting a single physical channel into two semi-independent sub-channels.
* The controller treats each Pseudochannel as a logical entity with its own bank resources.
* Address mapping must be configured to interleave requests across Pseudochannels to maximize concurrency.
* The `addr_mapper` child component is responsible for translating the system physical address into the `addr_vec` that identifies the specific Pseudochannel.

Sources: [python/ramulator/controller/hbm12.py:23](), [python/ramulator/controller/hbm34.py:23]()

## Dual-Bus Scheduling

One of the most significant differences in HBM controllers is the handling of the **Dual-Bus Architecture**. HBM standards often utilize separate pins for Row commands (ACT, PRE) and Column commands (RD, WR).

### Scheduling Logic
The `scheduler` child component in HBM controllers is typically configured to:
1. **Parallel Issuance**: Check if a Row command and a Column command can be issued in the same cycle to different banks or pseudochannels.
2. **Timing Decoupling**: Manage separate timing state machines for the Row bus and Column bus.
3. **Resource Arbitration**: Prioritize commands based on the `FRFCFS` (First-Ready, First-Come-First-Served) policy while respecting the structural constraints of the dual-bus.

```mermaid
sequenceDiagram
    participant S as Scheduler
    participant RB as Row Bus
    participant CB as Column Bus
    participant D as DRAM Device

    S->>S: Scan ReqBuffers
    S->>RB: Issue ACT (Row Cmd)
    S->>CB: Issue RD (Col Cmd)
    Note over RB,CB: Parallel issuance possible in HBM
    RB->>D: Update Row Timing
    CB->>D: Update Col Timing
```
Sources: [python/ramulator/controller/hbm12.py:20](), [python/ramulator/controller/hbm34.py:20]()

## Refresh Integration

HBM controllers frequently utilize **Per-Bank Refresh (REFpb)** to minimize the performance impact of memory maintenance.

* **HBM34PerBankRefresh**: HBM3 and HBM4 models specifically use specialized refresh managers that can overlap refreshes to one bank while other banks in the same pseudochannel continue to serve data.
* **RFM (Refresh Management)**: In `HBM34`, the controller integrates with the DRAM's RFM logic to issue additional refreshes when bank activation counts exceed safety thresholds, mitigating RowHammer risks while maintaining high bandwidth.

Sources: [python/ramulator/controller/hbm34.py:21]()

## Controller Composition

The HBM controllers are composed of several modular sub-components defined as `Child` or `ChildList` objects. This allows for high flexibility in simulation (e.g., swapping a standard scheduler for a RowHammer-aware one).

| Child Component | Role |
| :--- | :--- |
| `scheduler` | Determines the order of command issuance from buffers. |
| `refresh_manager` | Handles periodic REF/REFpb/RFM commands. |
| `row_policy` | Manages bank state (OpenRow vs. ClosedRow). |
| `addr_mapper` | Maps physical addresses to HBM hierarchy (Channel/PC/Bank/Row/Col). |
| `dram` | The specialized HBM DRAM device model (HBM1, 2, 3, or 4). |
| `controller_plugins` | Optional hooks for power modeling, trace recording, or defenses. |

Sources: [python/ramulator/controller/hbm12.py:20-25](), [python/ramulator/controller/hbm34.py:20-25]()

---

# Page: LPDDR5, LPDDR6, and GDDR7 Controllers

# LPDDR5, LPDDR6, and GDDR7 Controllers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [python/ramulator/controller/gddr7.py](python/ramulator/controller/gddr7.py)
- [python/ramulator/controller/lpddr5.py](python/ramulator/controller/lpddr5.py)
- [python/ramulator/controller/lpddr6.py](python/ramulator/controller/lpddr6.py)

</details>



## Purpose and Scope

The specialized controllers for LPDDR5, LPDDR6, and GDDR7 standards in Ramulator2 are designed to handle the high-speed signaling and complex clocking requirements of mobile and graphics memory. Unlike standard DDR controllers, these implementations manage specific synchronization mechanisms such as **WCK (Write Clock)** for LPDDR and **RCK (Read Clock)** for GDDR7, while also accommodating protocol-specific scheduling constraints and burst-length behaviors.

Sources: [python/ramulator/controller/lpddr5.py:13-20](), [python/ramulator/controller/lpddr6.py:13-20](), [python/ramulator/controller/gddr7.py:13-21]()

## Controller Architecture

These controllers follow a unified architecture pattern in Ramulator2 but include parameters specific to their respective physical layer (PHY) requirements. They are defined in the Python DSL and transpiled to C++ implementations.

### Code Entity Relationship

The following diagram maps the Python DSL components to the underlying controller structure used for high-speed standards.

```mermaid
classDiagram
    class Component {
        <<interface>>
    }
    class LPDDR5 {
        +wck_sync_mode: str
        +wr_low_watermark: float
        +wr_high_watermark: float
    }
    class LPDDR6 {
        +wck_sync_mode: str
        +priority_buffer_size: int
    }
    class GDDR7 {
        +rck_mode: str
        +rck_idle_threshold: int
    }

    Component <|-- LPDDR5
    Component <|-- LPDDR6
    Component <|-- GDDR7

    LPDDR5 o-- "1" IScheduler : scheduler
    LPDDR5 o-- "1" IDRAM : dram
    GDDR7 o-- "1" IRefreshManager : refresh_manager
```

Sources: [python/ramulator/controller/lpddr5.py:13-26](), [python/ramulator/controller/lpddr6.py:13-26](), [python/ramulator/controller/gddr7.py:13-27]()

## LPDDR5 and LPDDR6 Specifics

LPDDR5 and LPDDR6 controllers focus on power-efficient high-speed operation, primarily through the management of the Write Clock (WCK).

### WCK Handling
The `wck_sync_mode` parameter determines how the controller manages the synchronization between the command clock (CK) and the data write clock (WCK). 
*   **need_sync**: The controller must explicitly issue synchronization commands or account for sync latency before data bursts can begin.
*   This is critical for LPDDR5/6 where WCK can operate at higher frequencies (e.g., WCK2CK ratios of 2:1 or 4:1).

### Buffer Management
Both controllers utilize a three-tier buffer system similar to the Generic DDR controller but optimized for mobile workloads:
*   **Read/Write Buffers**: Managed via `wr_low_watermark` and `wr_high_watermark` (defaulting to 0.2 and 0.8 respectively) to trigger write-drain modes.
*   **Priority Buffer**: A large `priority_buffer_size` (default 1568) to handle high-priority system requests or urgent refresh-management commands.

Sources: [python/ramulator/controller/lpddr5.py:15-20](), [python/ramulator/controller/lpddr6.py:15-20]()

## GDDR7 Controller Specifics

The GDDR7 controller introduces management for the Read Clock (RCK) and specialized graphics memory behaviors.

### RCK Mode and Idle Threshold
GDDR7 utilizes a specialized Read Clock (RCK) to facilitate high-speed data transfers. The controller provides two key parameters for this:
1.  **rck_mode**: Defines the operational state of the RCK (e.g., `always_on` or dynamic switching).
2.  **rck_idle_threshold**: Specifies the number of idle cycles (default 32) before the RCK can transition to a lower power state or stop, reducing background power consumption.

### Data Flow and Scheduling
The GDDR7 controller orchestrates requests through its sub-components:
*   **Scheduler**: Typically uses high-bandwidth optimized algorithms to maximize bus utilization.
*   **Refresh Manager**: Handles the frequent refresh requirements of high-density GDDR7 chips.

```mermaid
graph TD
    subgraph "GDDR7 Controller Request Flow"
        REQ[Incoming Request] --> AM["AddrMapper (addr_mapper)"]
        AM --> RB["Read/Write Buffers"]
        RB --> SCHED["Scheduler (scheduler)"]
        SCHED --> RP["RowPolicy (row_policy)"]
        RP --> DRAM["GDDR7 DRAM Device"]
        
        RCK_CTRL["RCK Logic (rck_mode)"] -.->|Controls| DRAM
        REF["RefreshManager"] -->|Injects| SCHED
    end
```

Sources: [python/ramulator/controller/gddr7.py:15-26]()

## Configuration Parameters

The following table summarizes the key parameters available for these specialized controllers in the Python DSL.

| Parameter | Type | Default | Description |
| :--- | :--- | :--- | :--- |
| `wr_low_watermark` | `float` | 0.2 | Threshold to stop write-drain mode. |
| `wr_high_watermark` | `float` | 0.8 | Threshold to start write-drain mode. |
| `read_buffer_size` | `int` | 32 | Number of entries in the demand read buffer. |
| `write_buffer_size` | `int` | 32 | Number of entries in the write buffer. |
| `wck_sync_mode` | `str` | 'need_sync' | (LPDDR) Strategy for WCK-to-CK synchronization. |
| `rck_mode` | `str` | 'always_on' | (GDDR7) Operational mode for the Read Clock. |
| `rck_idle_threshold` | `int` | 32 | (GDDR7) Idle cycles before RCK power-down. |

Sources: [python/ramulator/controller/lpddr5.py:15-20](), [python/ramulator/controller/lpddr6.py:15-20](), [python/ramulator/controller/gddr7.py:15-21]()

## Implementation Details

These controllers are auto-generated from their C++ source implementations located in `src/ramulator/controller/impl/`. The C++ logic handles:
1.  **Tick Logic**: Advancing the state of the RCK/WCK counters and checking for idle thresholds.
2.  **Command Issuance**: Ensuring that standard-specific constraints (like LPDDR5's two-stage activation or GDDR7's dual-bus command timing) are respected by the scheduler.
3.  **Sub-component Integration**: Coordinating between the `addr_mapper`, `scheduler`, and `row_policy` to translate high-level requests into protocol-legal command sequences.

Sources: [python/ramulator/controller/lpddr5.py:5](), [python/ramulator/controller/lpddr6.py:5](), [python/ramulator/controller/gddr7.py:5]()

---

# Page: BlockHammer & PRAC Controllers

# BlockHammer & PRAC Controllers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [python/ramulator/controller/block_hammer.py](python/ramulator/controller/block_hammer.py)
- [python/ramulator/controller/prac.py](python/ramulator/controller/prac.py)

</details>



This document provides a technical overview of specialized DRAM controllers in Ramulator2 designed for RowHammer mitigation and protection. These controllers extend the generic controller logic to integrate advanced defense mechanisms like BlockHammer and PRAC (Per-Row Activation Counting).

## BlockHammer Controller

The `BlockHammerController` (referred to as `BlockHammer` in the Python DSL) is a specialized controller implementation designed to integrate the BlockHammer RowHammer defense. It manages request buffers, implements write-mode switching via watermarks, and provides the necessary infrastructure for Bloom filter-based throttling.

### Architecture and Data Flow

The `BlockHammerController` manages several request buffers and coordinates with a scheduler, row policy, and address mapper to issue commands to the DRAM device.

```mermaid
graph TD
    subgraph "BlockHammerController"
        RB["read_buffer"]
        WB["write_buffer"]
        PB["priority_buffer"]
        AB["active_buffer"]
        
        Sched["IBHScheduler"]
        RP["IRowPolicy"]
        AM["IAddrMapper"]
        
        subgraph "BlockHammer Logic"
            BF["Bloom Filters"]
            Throt["Throttler"]
        end
    end

    Req["Incoming Request"] --> AM
    AM --> RB
    AM --> WB
    
    RB --> Sched
    WB --> Sched
    PB --> Sched
    AB --> Sched
    
    Sched --> BF
    BF --> Throt
    Throt --> DRAM["DRAM Device"]
```

Sources: [python/ramulator/controller/block_hammer.py:13-36](), [src/ramulator/controller/impl/blockhammer_controller.cpp:5-30]()

### Implementation Details

The controller is defined in `BlockHammer` class in the Python DSL and implemented in C++ as `BlockHammerController`. It includes extensive parameters for configuring the underlying Bloom filters used for tracking activation frequencies.

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `wr_low_watermark` | `float` | 0.2 | Low watermark to switch from write to read mode. |
| `wr_high_watermark` | `float` | 0.8 | High watermark to switch from read to write mode. |
| `bf_num_filters` | `int` | 2 | Number of Bloom filters used for history. |
| `bf_len_epoch` | `int` | 64000000 | Length of a time epoch in cycles. |
| `bf_ctr_thresh` | `int` | 128 | Threshold for the Bloom filter counters to trigger throttling. |
| `bf_trefw` | `int` | 64000000 | Refresh window (tREFW) in cycles. |

Sources: [python/ramulator/controller/block_hammer.py:15-28]()

### Key Functions
*   `tick()`: The main loop that handles completed reads, maintenance, and schedules the next request.
*   `schedule_request()`: Consults the `IBHScheduler` to pick the best candidate from the buffers.
*   `serve_completed_reads()`: Retires read requests that have met their departure latency.

Sources: [src/ramulator/controller/impl/blockhammer_controller.cpp:12-40]()

---

## PRAC Controller

The `PRACController` (referred to as `PRAC` in the Python DSL) is designed to support the **Per-Row Activation Counting** (PRAC) mechanism and **Adaptive Bank Overdrive** (ABO) recovery. It provides the control logic for tracking activations and injecting recovery operations when thresholds are reached.

### PRAC and ABO Integration

The `PRACController` integrates with the `IPRAC` plugin interface. It specifically handles ABO recovery mechanisms where the controller must manage additional latency or refresh operations to mitigate RowHammer risk.

```mermaid
classDiagram
    class PRAC {
        +int abo_threshold
        +int abo_act_ns
        +int abo_recovery_refs
        +int abo_delay_acts
        +tick()
        +schedule_abo_recovery()
    }
    class IPRAC {
        <<interface>>
        +update_cnt()
        +is_critical()
    }
    class GenericDRAM {
        +issue_command()
    }
    PRAC --> IPRAC : queries counters
    PRAC --> GenericDRAM : issues recovery commands
```

Sources: [python/ramulator/controller/prac.py:13-30](), [src/ramulator/controller/impl/prac_controller.cpp:5-25]()

### Configuration Parameters

The PRAC controller introduces parameters to model the hardware overhead of ABO recovery:

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `abo_threshold` | `int` | 512 | Activation count threshold to trigger ABO recovery. |
| `abo_act_ns` | `int` | 180 | Latency penalty in nanoseconds for ABO-affected activations. |
| `abo_recovery_refs` | `int` | 4 | Number of recovery refresh operations required. |
| `abo_delay_acts` | `int` | 4 | Number of activations to delay during recovery. |

Sources: [python/ramulator/controller/prac.py:20-23]()

### Operation Lifecycle
1.  **Activation Tracking**: Every time an `ACT` command is issued, the controller notifies the PRAC logic to increment the counter for the specific row.
2.  **Threshold Detection**: When a counter reaches `abo_threshold`, the row is marked as requiring recovery.
3.  **Recovery Injection**: The controller uses `abo_recovery_refs` and `abo_delay_acts` to stall normal request flow and prioritize maintenance commands that "cleanse" the victim rows.

Sources: [python/ramulator/controller/prac.py:13-30](), [src/ramulator/controller/impl/prac_controller.cpp:5-30]()

---

## Component Mapping

The following table bridges the Python DSL configuration entities to their C++ implementation counterparts.

| Python DSL Class | C++ Implementation Class | Header/Source |
|------------------|--------------------------|---------------|
| `BlockHammer` | `BlockHammerController` | `src/ramulator/controller/impl/blockhammer_controller.cpp` |
| `PRAC` | `PRACController` | `src/ramulator/controller/impl/prac_controller.cpp` |
| `scheduler` | `IBHScheduler` / `IScheduler` | `src/ramulator/controller/bh_scheduler.h` |

Sources: [python/ramulator/controller/block_hammer.py:13-14](), [python/ramulator/controller/prac.py:13-14]()

---

# Page: Controller Subsystems

# Controller Subsystems

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [python/ramulator/addr_mapper/__init__.py](python/ramulator/addr_mapper/__init__.py)
- [python/ramulator/refresh_manager/__init__.py](python/ramulator/refresh_manager/__init__.py)
- [python/ramulator/row_policy/__init__.py](python/ramulator/row_policy/__init__.py)
- [python/ramulator/scheduler/__init__.py](python/ramulator/scheduler/__init__.py)

</details>



## Purpose and Scope

This document details the specialized subsystems that work with DRAM controllers in Ramulator 2. Controller subsystems are modular components that handle specific aspects of memory request management: **request scheduling**, **refresh management**, **row policy enforcement**, and **address mapping**. Each subsystem follows the interface/implementation pattern and is defined via the Python DSL, which transpiles to C++ components.

For information about the controllers themselves and their core responsibilities, see [DRAM Controllers](#6). For the plugin system that extends controller functionality, see [Plugin Architecture](#8). For DRAM device models and their internal structure, see [DRAM Models](#5).

Sources: [python/ramulator/scheduler/__init__.py:1-10](), [python/ramulator/refresh_manager/__init__.py:1-12](), [python/ramulator/row_policy/__init__.py:1-10](), [python/ramulator/addr_mapper/__init__.py:1-13]()

---

## Subsystem Architecture Overview

Controller subsystems operate as collaborating components within the DRAM controller's logic. The controller delegates specific decisions to each subsystem while maintaining overall control flow and command timing enforcement.

### Subsystem Interaction Diagram

```mermaid
graph TB
    subgraph "Controller Core"
        Controller["IDRAMController"]
        TickCycle["tick() cycle"]
        ReqBuffers["ReqBuffer<br/>(Read/Write/Priority)"]
    end
    
    subgraph "Subsystem Components"
        Scheduler["IScheduler<br/>get_best_request()"]
        RefreshMgr["IRefreshManager<br/>tick()"]
        RowPolicy["IRowPolicy<br/>get_precharge_request()"]
        AddrMapper["IAddrMapper<br/>apply()"]
    end
    
    subgraph "DRAM Model"
        DRAMDevice["IDRAM<br/>check_ready()<br/>issue_command()"]
    end
    
    subgraph "Configuration (Python DSL)"
        DSL["Config Scripts"]
        Factory["Factory::create()"]
    end
    
    DSL --> Factory
    Factory --> Scheduler
    Factory --> RefreshMgr
    Factory --> RowPolicy
    Factory --> AddrMapper
    
    Controller --> ReqBuffers
    Controller --> Scheduler
    Controller --> RefreshMgr
    Controller --> RowPolicy
    Controller --> AddrMapper
    
    TickCycle --> RefreshMgr
    TickCycle --> Scheduler
    Scheduler --> ReqBuffers
    TickCycle --> RowPolicy
    
    Controller --> DRAMDevice
    AddrMapper --> DRAMDevice
    
    Scheduler -.."selects from"..-> ReqBuffers
    RowPolicy -.."decides PRE"..-> ReqBuffers
    RefreshMgr -.."triggers REF"..-> Controller
```

Sources: [python/ramulator/scheduler/__init__.py:7-8](), [python/ramulator/refresh_manager/__init__.py:7-10](), [python/ramulator/row_policy/__init__.py:7-8](), [python/ramulator/addr_mapper/__init__.py:7-11]()

### Subsystem Responsibilities

| Subsystem | Interface | Purpose | Key Implementations |
|-----------|-----------|---------|-------------|
| **Scheduler** | `IScheduler` | Select which request to serve next from controller buffers | `FRFCFS`, `FRFCFSRowHit` |
| **Refresh Manager** | `IRefreshManager` | Enforce DRAM refresh timing and manage REF cycles | `AllBank`, `PerBank`, `HBM34PerBankRefresh` |
| **Row Policy** | `IRowPolicy` | Decide when to close (precharge) open rows | `Open`, `ClosedCAP` |
| **Address Mapper** | `IAddrMapper` | Translate physical addresses to DRAM hierarchy indices | `RoBaRaCoCh`, `ChRaBaRoCo`, `MOP4CLXOR` |

Sources: [python/ramulator/scheduler/__init__.py:7-8](), [python/ramulator/refresh_manager/__init__.py:7-10](), [python/ramulator/row_policy/__init__.py:7-8](), [python/ramulator/addr_mapper/__init__.py:7-11]()

---

## Request Schedulers

Request schedulers implement the `IScheduler` interface and determine the order in which pending requests are serviced. Schedulers examine the controller's `ReqBuffer` and select the "best" request according to their specific algorithm, typically prioritizing row-buffer hits and older requests.

For details, see [Request Schedulers](#7.1).

### Scheduler Implementations

| Implementation | File Path | Description |
|----------------|-----------|-------------|
| **FRFCFS** | [python/ramulator/scheduler/frfcfs.py:1-10]() | Standard First-Ready First-Come-First-Serve scheduling. |
| **FRFCFSRowHit** | [python/ramulator/scheduler/frfcfs_row_hit.py:1-10]() | Variation of FRFCFS with specific row-hit prioritization logic. |

Sources: [python/ramulator/scheduler/__init__.py:7-10]()

---

## Refresh Management

Refresh managers implement the `IRefreshManager` interface and ensure DRAM cells are periodically refreshed to maintain data integrity. They track refresh timing windows (e.g., $tREFI$) and signal when refresh commands must be issued, either across all banks or on a per-bank basis.

For details, see [Refresh Management](#7.2).

### Refresh Implementations

| Implementation | File Path | Logic |
|----------------|-----------|-------|
| **AllBank** | [python/ramulator/refresh_manager/all_bank.py:1-10]() | Refreshes all banks in a rank simultaneously. |
| **PerBank** | [python/ramulator/refresh_manager/per_bank.py:1-10]() | Refreshes individual banks to reduce blocking time. |
| **HBM34PerBankRefresh** | [python/ramulator/refresh_manager/hbm34_per_bank_refresh.py:1-10]() | Specialized per-bank refresh for HBM3/4 standards. |
| **NoRefresh** | [python/ramulator/refresh_manager/no_refresh.py:1-10]() | Disables refresh (useful for specific studies). |

Sources: [python/ramulator/refresh_manager/__init__.py:7-12]()

---

## Row Policies

Row policies implement the `IRowPolicy` interface and determine when to close (precharge) open rows in DRAM banks. This significantly affects row buffer hit rates and overall memory performance.

For details, see [Row Policies & Address Mapping](#7.3).

### Row Policy Implementations

| Implementation | File Path | Logic |
|----------------|-----------|-------|
| **Open** | [python/ramulator/row_policy/open.py:1-10]() | Keeps a row open until a conflict occurs. |
| **ClosedCAP** | [python/ramulator/row_policy/closed_cap.py:1-10]() | Closes the row after a request is serviced (Closed-page policy). |

Sources: [python/ramulator/row_policy/__init__.py:7-10]()

---

## Address Mapping

Address mappers implement the `IAddrMapper` interface and translate physical memory addresses into DRAM hierarchy levels (channel, rank, bank group, bank, row, column). The mapping scheme determines how physical address bits are assigned to these components, which is critical for balancing bank-level parallelism against row-buffer locality.

For details, see [Row Policies & Address Mapping](#7.3).

### Address Mapping Schemes

| Implementation | File Path | Mapping Scheme |
|----------------|-----------|----------------|
| **RoBaRaCoCh** | [python/ramulator/addr_mapper/ro_ba_ra_co_ch.py:1-10]() | Row-Bank-Rank-Column-Channel. |
| **ChRaBaRoCo** | [python/ramulator/addr_mapper/ch_ra_ba_ro_co.py:1-10]() | Channel-Rank-Bank-Row-Column. |
| **MOP4CLXOR** | [python/ramulator/addr_mapper/mop4_clxor.py:1-10]() | XOR-based mapping for improved distribution. |
| **RITAddrMapper** | [python/ramulator/addr_mapper/rit_addr_mapper.py:1-10]() | Row Indirection Table based mapping. |
| **PassThrough** | [python/ramulator/addr_mapper/pass_through_addr_mapper.py:1-10]() | No translation (direct mapping). |

Sources: [python/ramulator/addr_mapper/__init__.py:7-13]()

---

## Subsystem Configuration

All controller subsystems are configured through the Python DSL and instantiated in C++ via the factory pattern. This allows swapping scheduling algorithms or address mapping schemes without modifying the controller's core logic.

### Example DSL Configuration

```python
# Example snippet from a configuration script
def my_controller():
    return ramulator.GenericDDR(
        scheduler = ramulator.FRFCFS(),
        refresh_manager = ramulator.AllBank(),
        row_policy = ramulator.Open(),
        addr_mapper = ramulator.RoBaRaCoCh()
    )
```

Sources: [python/ramulator/scheduler/__init__.py:4-5](), [python/ramulator/addr_mapper/__init__.py:4-5]()

---

# Page: Request Schedulers

# Request Schedulers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [python/ramulator/scheduler/__init__.py](python/ramulator/scheduler/__init__.py)
- [python/ramulator/scheduler/frfcfs.py](python/ramulator/scheduler/frfcfs.py)
- [python/ramulator/scheduler/frfcfs_row_hit.py](python/ramulator/scheduler/frfcfs_row_hit.py)

</details>



## Purpose and Scope

Request schedulers determine the order in which memory requests are serviced by DRAM controllers. This page documents the scheduler interface, selection algorithms, and available implementations including **FRFCFS** and **FRFCFS_RowHit**. These schedulers are responsible for prioritizing requests based on DRAM state (e.g., row hits) and arrival time to maximize throughput and minimize latency.

For information about other controller subsystems that work alongside schedulers, see [Refresh Management](7.2), [Row Policies](7.3), and [Address Mapping](7.3). For the overall controller architecture that invokes schedulers, see [DRAM Controllers](6).

## Scheduler Interface

In Ramulator 2, schedulers are components that implement the scheduling logic used by the memory controller. While the C++ implementation details are handled in the core source, the Python DSL provides the configuration interface for these schedulers.

### Key Components

The Python DSL defines the available scheduler implementations:
- `FRFCFS`: First-Ready First-Come-First-Serve [python/ramulator/scheduler/frfcfs.py:12-14]().
- `FRFCFSRowHit`: A variant of FRFCFS that explicitly prioritizes row hits [python/ramulator/scheduler/frfcfs_row_hit.py:12-14]().

### Scheduler Invocation in Code Entity Space

The following diagram maps the high-level scheduling logic to the code entities and files that define them in the Ramulator 2 architecture.

```mermaid
graph TD
    subgraph "Python DSL Configuration"
        FRFCFS_PY["FRFCFS (python/ramulator/scheduler/frfcfs.py)"]
        FRFCFS_RH_PY["FRFCFSRowHit (python/ramulator/scheduler/frfcfs_row_hit.py)"]
    end

    subgraph "C++ Implementation Space"
        ISCHED["IScheduler Interface"]
        FRFCFS_CPP["FRFCFS Implementation (src/ramulator/controller/scheduler/impl/frfcfs.cpp)"]
        FRFCFS_RH_CPP["FRFCFS_RowHit Implementation (src/ramulator/controller/scheduler/impl/frfcfs_rowhit.cpp)"]
    end

    FRFCFS_PY -- "transpiles to" --> FRFCFS_CPP
    FRFCFS_RH_PY -- "transpiles to" --> FRFCFS_RH_CPP
    FRFCFS_CPP -- "implements" --> ISCHED
    FRFCFS_RH_CPP -- "implements" --> ISCHED
```

**Sources:** [python/ramulator/scheduler/frfcfs.py:1-14](), [python/ramulator/scheduler/frfcfs_row_hit.py:1-14](), [python/ramulator/scheduler/__init__.py:1-11]()

## Scheduler Implementations

### FRFCFS (First-Ready First-Come-First-Serve)

The `FRFCFS` scheduler is the standard baseline for DRAM controllers. It aims to maximize performance by prioritizing requests that are ready to be issued immediately over those that are stalled due to timing constraints.

**Algorithm Logic:**
1. **Readiness Priority**: Prioritize requests whose prerequisite commands (e.g., ACT, RD, PRE) satisfy all DRAM timing constraints and are marked as "ready" by the DRAM device model.
2. **FCFS Fallback**: Among multiple requests that are ready, the one with the earliest arrival timestamp is selected.

**Sources:** [python/ramulator/scheduler/frfcfs.py:12-14](), [python/ramulator/scheduler/__init__.py:7]()

### FRFCFS_RowHit

The `FRFCFSRowHit` scheduler is a specialized version of FRFCFS that places a higher priority on row buffer locality. By prioritizing requests that target an already open row (a "row hit"), the controller can avoid the latency penalties associated with closing the current row (PRE) and opening a new one (ACT).

**Algorithm Logic:**
1. **Row-Hit Priority**: Prioritize requests that target the currently open row in a bank.
2. **Readiness Priority**: Among row hits (or if no row hits are present), prioritize requests that are timing-ready.
3. **FCFS Fallback**: Use arrival time as the final tie-breaker.

**Sources:** [python/ramulator/scheduler/frfcfs_row_hit.py:12-14](), [python/ramulator/scheduler/__init__.py:8]()

## Data Flow and Selection

The scheduler operates within the controller's `tick()` loop. It examines the `ReqBuffer` (Request Buffer) and interacts with the `IDRAM` model to determine command readiness.

```mermaid
sequenceDiagram
    participant Ctrl as "IDRAMController"
    participant Sched as "IScheduler"
    participant DRAM as "IDRAM"
    participant Buf as "ReqBuffer"

    Note over Ctrl: Controller Tick
    Ctrl->>Sched: get_best_request(Buf)
    
    loop For each Request in Buf
        Sched->>DRAM: check_ready(request.command)
        DRAM-->>Sched: ready_status
        Sched->>Sched: Apply compare() logic (RowHit > Ready > FCFS)
    end
    
    Sched-->>Ctrl: Best Request Iterator
    Ctrl->>DRAM: issue_command(best_request.command)
```

**Sources:** [python/ramulator/scheduler/frfcfs.py:5](), [python/ramulator/scheduler/frfcfs_row_hit.py:5]() (Referencing C++ implementation sources).

## Configuration via Python DSL

To use a specific scheduler in a simulation, it is assigned to the `scheduler` attribute of a controller component in the Python configuration script.

| Class Name | Implementation String (`impl`) | Purpose |
| :--- | :--- | :--- |
| `FRFCFS` | `"FRFCFS"` | Standard first-ready, first-come scheduling. |
| `FRFCFSRowHit` | `"FRFCFS-RowHit"` | Prioritizes row-buffer hits to maximize throughput. |

**Sources:** [python/ramulator/scheduler/frfcfs.py:13](), [python/ramulator/scheduler/frfcfs_row_hit.py:13]()

---

# Page: Refresh Management

# Refresh Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [python/ramulator/refresh_manager/all_bank.py](python/ramulator/refresh_manager/all_bank.py)
- [python/ramulator/refresh_manager/hbm34_per_bank_refresh.py](python/ramulator/refresh_manager/hbm34_per_bank_refresh.py)
- [python/ramulator/refresh_manager/no_refresh.py](python/ramulator/refresh_manager/no_refresh.py)
- [python/ramulator/refresh_manager/per_bank.py](python/ramulator/refresh_manager/per_bank.py)

</details>



This page documents the refresh management subsystem in Ramulator 2.1, which handles periodic DRAM refresh operations required to maintain data integrity. The refresh manager is responsible for tracking refresh timing constraints, issuing refresh commands at appropriate intervals, and ensuring refresh operations do not violate DRAM timing specifications.

---

## Purpose and Scope

DRAM cells store data as electrical charge in capacitors, which gradually leaks over time. Refresh operations periodically read and rewrite data to maintain cell charge and prevent data loss. The refresh manager subsystem abstracts refresh logic from the core controller, providing different refresh policies for various DRAM standards (e.g., DDR4, LPDDR5, HBM3).

This page covers:
- The `IRefreshManager` interface and its role in the controller architecture.
- Implementation details for `AllBank`, `PerBank`, and `HBM34PerBankRefresh`.
- The `NoRefresh` implementation for specialized simulation scenarios.
- Integration with controller tick cycles and priority buffers.

---

## IRefreshManager Interface

The `IRefreshManager` interface defines the contract for refresh policy implementations. Refresh managers are created as child components of DRAM controllers and operate as independent logic units once initialized.

**Interface Overview:**

```cpp
class IRefreshManager : public IImplementation {
  RAMULATOR_REGISTER_INTERFACE(IRefreshManager, "RefreshManager", "Refresh Manager Interface.");
  public:
    virtual void tick() = 0;
};
```

The refresh manager operates as an observer and injector:
- **Observer**: Tracks elapsed time since the last refresh via the `tick()` method called by the controller every cycle.
- **Injector**: Issues refresh commands to the controller's priority buffer when refresh deadlines approach using `m_ctrl->priority_send()`.

Sources: [src/ramulator/controller/refresh/refresh.h:10-18]()

---

## Controller Integration Architecture

The following diagram shows how the `IRefreshManager` interacts with the `IDRAMController` and the underlying `IDRAM` model to maintain timing correctness.

**Refresh Management Data Flow**

```mermaid
graph TB
    subgraph "IDRAMController (e.g., GenericDDR)"
        CtrlTick["tick() cycle"]
        RefreshTick["m_refresh->tick()"]
        PriorityBuffer["m_priority_buffer"]
        PrioritySend["priority_send(Request)"]
    end
    
    subgraph "IRefreshManager Implementation (e.g., AllBank)"
        TickImpl["tick() implementation"]
        NextRef["m_next_refresh_cycle"]
        ReqGen["Request req(addr, m_ref_req_id)"]
    end
    
    subgraph "IDRAM Model (DRAMSpec)"
        TimingVals["m_timing_vals['nREFI']"]
        ReqMap["m_requests['all-bank-refresh']"]
    end
    
    CtrlTick --> RefreshTick
    RefreshTick --> TickImpl
    
    TickImpl -->|Check Deadline| NextRef
    NextRef -.->|Query| TimingVals
    
    TickImpl -->|Generate| ReqGen
    ReqGen -.->|Lookup ID| ReqMap
    
    ReqGen --> PrioritySend
    PrioritySend --> PriorityBuffer
```

**Execution Flow:**
1. **Setup**: During `setup()`, the manager queries the DRAM model for `nREFI` (refresh interval) and the request ID for refresh commands [src/ramulator/controller/refresh/impl/all_bank.cpp:43-46]().
2. **Ticking**: The controller calls `tick()` every cycle [src/ramulator/controller/refresh/impl/all_bank.cpp:55]().
3. **Deadline**: When the internal clock `m_clk` reaches `m_next_refresh_cycle`, a new refresh cycle is scheduled [src/ramulator/controller/refresh/impl/all_bank.cpp:58-61]().
4. **Injection**: The manager iterates through the memory hierarchy (e.g., ranks) and sends a refresh `Request` via `m_ctrl->priority_send(req)` [src/ramulator/controller/refresh/impl/all_bank.cpp:62-73]().

Sources: [src/ramulator/controller/refresh/impl/all_bank.cpp:35-76](), [src/ramulator/controller/refresh/refresh.h:17]()

---

## Refresh Implementations

Ramulator 2.1 provides several implementations of the `IRefreshManager` to support different DRAM protocols and research needs.

### AllBank Refresh
The `AllBank` implementation provides the standard all-bank refresh policy (REFab). It targets all banks within a rank simultaneously.
- **Timing**: Uses `nREFI` from the DRAM model [src/ramulator/controller/refresh/impl/all_bank.cpp:43]().
- **Addressing**: Constructs an address vector where the `rank` level is specified, but lower levels (bank, row, column) are set to `-1` to indicate a wildcard/all-bank operation [src/ramulator/controller/refresh/impl/all_bank.cpp:66-68]().
- **Scatter Interval**: Supports an optional `scatter_interval` parameter to stagger refresh commands across different ranks to reduce peak power/current [python/ramulator/refresh_manager/all_bank.py:15]().

### PerBank Refresh
The `PerBank` implementation (REFpb) is common in LPDDR and some HBM standards. It refreshes a single bank at a time, allowing other banks to remain available for service.
- **Logic**: It maintains a counter to track which bank is next in the refresh rotation [src/ramulator/controller/refresh/impl/per_bank.cpp:68]().
- **Integration**: Requires the DRAM model to support the `per-bank-refresh` command [python/ramulator/refresh_manager/per_bank.py:13]().

### HBM34PerBankRefresh
A specialized implementation for HBM3 and HBM4 architectures. It handles the unique bank grouping and pseudo-channel structures of high-bandwidth memory [python/ramulator/refresh_manager/hbm34_per_bank_refresh.py:12]().

### NoRefresh
The `NoRefresh` implementation is a dummy manager that does nothing in its `tick()` function. It is used for:
1. Standards that do not require refresh (e.g., certain NVM models).
2. Idealized simulations where refresh overhead is ignored [python/ramulator/refresh_manager/no_refresh.py:12]().

Sources: [python/ramulator/refresh_manager/all_bank.py:13-17](), [python/ramulator/refresh_manager/per_bank.py:12-13](), [python/ramulator/refresh_manager/hbm34_per_bank_refresh.py:12-13](), [python/ramulator/refresh_manager/no_refresh.py:12-13]()

---

## Code Entity Mapping

The following diagram maps the logical refresh concepts to the specific C++ and Python entities in the codebase.

**Refresh Subsystem Entity Map**

```mermaid
classDiagram
    class IRefreshManager {
        <<Interface>>
        +tick()*
    }
    class AllBank {
        +int m_rank_index
        +int m_next_refresh_cycle
        +tick()
    }
    class PerBank {
        +int m_bank_index
        +tick()
    }
    class IDRAMController {
        +priority_send(Request)
    }
    class Request {
        +int m_type_id
        +AddrVec m_addr_vec
    }

    IRefreshManager <|-- AllBank
    IRefreshManager <|-- PerBank
    IRefreshManager <|-- NoRefresh
    IRefreshManager <|-- HBM34PerBankRefresh

    IDRAMController *-- IRefreshManager : m_refresh
    AllBank ..> Request : generates
    PerBank ..> Request : generates
```

**Key Associations:**
- **Refresh Type**: Determined by the `m_type_id` in the `Request` object, which is looked up from the DRAM specification's `m_requests` map during `setup()` [src/ramulator/controller/refresh/impl/all_bank.cpp:45-46]().
- **Targeting**: The `m_addr_vec` in the `Request` tells the controller which level of the DRAM hierarchy to refresh [src/ramulator/controller/refresh/impl/all_bank.cpp:66-68]().

Sources: [src/ramulator/controller/refresh/refresh.h:10-18](), [src/ramulator/controller/refresh/impl/all_bank.cpp:9-76](), [src/ramulator/controller/refresh/impl/per_bank.cpp:9-85]()

---

## Configuration

Refresh managers are configured via the Python DSL or the resulting YAML configuration. They are defined as a child of the `IDRAMController`.

**Example Python Configuration:**
```python
# In a configuration script
controller.RefreshManager = AllBank(
    scatter_interval = 8,
    debug = False
)
```

**Example YAML Export:**
```yaml
MemorySystem:
  controller:
    impl: GenericDDR
    RefreshManager:
      impl: AllBank
      scatter_interval: 8
      debug: false
```

Sources: [python/ramulator/refresh_manager/all_bank.py:13-16](), [src/ramulator/controller/refresh/impl/all_bank.cpp:18-24]()

---

# Page: Row Policies & Address Mapping

# Row Policies & Address Mapping

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [python/ramulator/addr_mapper/ch_ra_ba_ro_co.py](python/ramulator/addr_mapper/ch_ra_ba_ro_co.py)
- [python/ramulator/addr_mapper/mop4_clxor.py](python/ramulator/addr_mapper/mop4_clxor.py)
- [python/ramulator/addr_mapper/pass_through_addr_mapper.py](python/ramulator/addr_mapper/pass_through_addr_mapper.py)
- [python/ramulator/addr_mapper/rit_addr_mapper.py](python/ramulator/addr_mapper/rit_addr_mapper.py)
- [python/ramulator/addr_mapper/ro_ba_ra_co_ch.py](python/ramulator/addr_mapper/ro_ba_ra_co_ch.py)
- [python/ramulator/row_policy/closed_cap.py](python/ramulator/row_policy/closed_cap.py)
- [python/ramulator/row_policy/open.py](python/ramulator/row_policy/open.py)

</details>



Row policies and address mappers are critical subsystems within the DRAM controller that manage row buffer states and translate system physical addresses into DRAM-specific hierarchies (Channel, Rank, Bank, Row, Column).

---

## Row Policies

Row policies manage the state of DRAM row buffers, controlling when open rows should be precharged (closed) and determining the trade-off between row buffer locality and bank availability.

### Purpose and Scope

Row policies determine when to close (precharge) open rows in DRAM banks. An **open row policy** keeps rows open after access, maximizing row buffer hits for requests with spatial locality. A **closed row policy** aggressively closes rows after a configurable number of accesses, freeing banks for requests to different rows and reducing row conflicts.

Row policies operate as controller subsystems, implementing the `IRowPolicy` interface and receiving `update()` callbacks every controller tick cycle.

**Sources:** [src/ramulator/controller/rowpolicy/rowpolicy.h:1-24]()

### IRowPolicy Interface

The `IRowPolicy` interface defines the contract for all row policy implementations:

```cpp
class IRowPolicy {
  RAMULATOR_REGISTER_INTERFACE(IRowPolicy, "RowPolicy", "Row Policy Interface.");
  protected:
    IDRAMController* m_ctrl = nullptr;

  public:
    virtual void update(bool request_found, ReqBuffer::iterator& req_it) = 0;
};
```

#### Key Characteristics

| Aspect | Description |
|--------|-------------|
| **Interface Method** | `update(bool request_found, ReqBuffer::iterator& req_it)` |
| **Call Frequency** | Once per controller tick, after scheduling [src/ramulator/controller/impl/generic_controller.cpp:148-148]() |
| **Access to Controller** | Protected member `m_ctrl` provides access to parent controller [src/ramulator/controller/rowpolicy/rowpolicy.h:15-15]() |
| **Registration** | Uses `RAMULATOR_REGISTER_INTERFACE` macro for factory pattern [src/ramulator/controller/rowpolicy/rowpolicy.h:13-13]() |

The `update()` method receives:
- `request_found`: Boolean indicating whether the scheduler found a schedulable request.
- `req_it`: Iterator pointing to the scheduled request (valid only if `request_found == true`).

**Sources:** [src/ramulator/controller/rowpolicy/rowpolicy.h:12-19](), [src/ramulator/controller/impl/generic_controller.cpp:148-148]()

### OpenRowPolicy Implementation

`OpenRowPolicy` implements a "lazy" closing strategy: rows remain open indefinitely after access, relying on conflict-driven precharges when a different row must be activated. The `update()` method is a no-op [src/ramulator/controller/rowpolicy/impl/open.cpp:10-24]().

### ClosedCAP Implementation

`ClosedCAP` implements an "eager" closing strategy: after a configurable number of column accesses (`cap`) to an open row, the policy injects a precharge command to close the row proactively.

**Implementation Details:**
- **Tracking:** Maintains a per-bank counter of column accesses in `m_col_accesses` [src/ramulator/controller/rowpolicy/impl/closed_cap.cpp:45-67]().
- **Logic:** When an `is_accessing` command (RD/WR) is detected, the counter increments. If it reaches `m_cap`, a PREcharge request is injected via `m_ctrl->priority_send()` [src/ramulator/controller/rowpolicy/impl/closed_cap.cpp:77-102]().

**Sources:** [python/ramulator/row_policy/closed_cap.py:13-15](), [src/ramulator/controller/rowpolicy/impl/closed_cap.cpp:26-119]()

---

## Address Mapping

Address mappers translate the physical address of a memory request into an address vector (`addr_vec`) that represents the DRAM hierarchy: `[Channel, Rank, BankGroup, Bank, Row, Column]`.

### IAddrMapper Interface

The `IAddrMapper` interface defines the mapping contract:

```cpp
class IAddrMapper {
  RAMULATOR_REGISTER_INTERFACE(IAddrMapper, "AddrMapper", "Address Mapper Interface.");
  public:
    virtual void map(Request& req) = 0;
};
```

**Sources:** [src/ramulator/controller/addr_mapper/addr_mapper.h:1-20]()

### Address Mapper Implementations

Ramulator2 provides several standard mapping schemes. The names typically indicate the order of address bits from MSB to LSB.

#### 1. RoBaRaCoCh (Row-Bank-Rank-Column-Channel)
This mapping optimizes for row-level locality and channel-level parallelism.
- **Python Component:** `RoBaRaCoCh` [python/ramulator/addr_mapper/ro_ba_ra_co_ch.py:12-13]()
- **Implementation:** [src/ramulator/controller/addr_mapper/impl/ro_ba_ra_co_ch.cpp:10-40]()

#### 2. ChRaBaRoCo (Channel-Rank-Bank-Row-Column)
This mapping prioritizes channel and rank parallelism over row locality.
- **Python Component:** `ChRaBaRoCo` [python/ramulator/addr_mapper/ch_ra_ba_ro_co.py:12-13]()
- **Implementation:** [src/ramulator/controller/addr_mapper/impl/ch_ra_ba_ro_co.cpp:10-40]()

#### 3. MOP4CLXOR
A specialized mapping that uses XOR operations on address bits to reduce bank conflicts, often used in high-performance computing contexts.
- **Python Component:** `MOP4CLXOR` [python/ramulator/addr_mapper/mop4_clxor.py:12-13]()
- **Implementation:** [src/ramulator/controller/addr_mapper/impl/mop4clxor.cpp:10-50]()

#### 4. RITAddrMapper (Row Indirection Table)
A decorator-style mapper that allows for row remapping, often used in RowHammer defenses like AQUA to redirect accesses from "hot" rows to "quarantine" rows.
- **Python Component:** `RITAddrMapper` [python/ramulator/addr_mapper/rit_addr_mapper.py:13-17]()
- **Parameters:** `reserved_rows_per_bank` (int), `addr_mapper` (Child).
- **Implementation:** [src/ramulator/controller/addr_mapper/impl/rit_addr_mapper.h:10-40]()

#### 5. PassThroughAddrMapper
A simple mapper that passes the address through without complex transformation, typically used when the frontend has already performed translation.
- **Python Component:** `PassThroughAddrMapper` [python/ramulator/addr_mapper/pass_through_addr_mapper.py:12-13]()
- **Implementation:** [src/ramulator/controller/addr_mapper/impl/passthrough_addr_mapper.cpp:10-25]()

---

## Data Flow Diagrams

### Address Translation Flow

This diagram illustrates how a `Request` object is transformed by the `IAddrMapper` within the memory system.

```mermaid
graph LR
    subgraph "FrontEnd"
        REQ["Request(addr)"]
    end

    subgraph "MemorySystem / Controller"
        MAP["IAddrMapper::map(req)"]
        VEC["req.addr_vec = [Ch, Ra, Bg, Ba, Ro, Co]"]
    end

    subgraph "DRAM Device"
        EXEC["Command Execution"]
    end

    REQ --> MAP
    MAP --> VEC
    VEC --> EXEC
```

**Sources:** [src/ramulator/controller/addr_mapper/addr_mapper.h:16-16](), [src/ramulator/frontend/frontend.h:20-35]()

### Code Entity Mapping

Associating C++ implementation classes with their Python DSL counterparts and the interface they fulfill.

```mermaid
classDiagram
    class IAddrMapper {
        <<interface>>
        +map(Request& req)*
    }

    class RoBaRaCoCh_CPP["RoBaRaCoCh (C++)"]
    class ChRaBaRoCo_CPP["ChRaBaRoCo (C++)"]
    class MOP4CLXOR_CPP["MOP4CLXOR (C++)"]

    IAddrMapper <|-- RoBaRaCoCh_CPP
    IAddrMapper <|-- ChRaBaRoCo_CPP
    IAddrMapper <|-- MOP4CLXOR_CPP

    class RoBaRaCoCh_PY["RoBaRaCoCh (Python)"]
    class ChRaBaRoCo_PY["ChRaBaRoCo (Python)"]
    class MOP4CLXOR_PY["MOP4CLXOR (Python)"]

    RoBaRaCoCh_PY ..> RoBaRaCoCh_CPP : "impl = 'RoBaRaCoCh'"
    ChRaBaRoCo_PY ..> ChRaBaRoCo_CPP : "impl = 'ChRaBaRoCo'"
    MOP4CLXOR_PY ..> MOP4CLXOR_CPP : "impl = 'MOP4CLXOR'"
```

**Sources:** [python/ramulator/addr_mapper/ro_ba_ra_co_ch.py:12-13](), [python/ramulator/addr_mapper/ch_ra_ba_ro_co.py:12-13](), [python/ramulator/addr_mapper/mop4_clxor.py:12-13]()

---

# Page: Plugin Architecture

# Plugin Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [python/ramulator/controller_plugin/__init__.py](python/ramulator/controller_plugin/__init__.py)
- [python/ramulator/controller_plugin/bin_trace_recorder.py](python/ramulator/controller_plugin/bin_trace_recorder.py)
- [python/ramulator/controller_plugin/cmd_trace_recorder.py](python/ramulator/controller_plugin/cmd_trace_recorder.py)
- [python/ramulator/controller_plugin/command_counter.py](python/ramulator/controller_plugin/command_counter.py)
- [python/ramulator/controller_plugin/issued_command_validation_hook.py](python/ramulator/controller_plugin/issued_command_validation_hook.py)

</details>



## Purpose and Scope

This document provides a comprehensive overview of Ramulator 2.1's plugin architecture, which enables modular extension of DRAM controller functionality without modifying core controller logic. Plugins implement defense mechanisms (e.g., RowHammer mitigation), performance optimizations, and analysis tools (e.g., command tracing). This architecture allows researchers to rapidly prototype and evaluate new memory system mechanisms using the Python DSL and C++ backend.

For detailed information about specific plugin implementations, see:
- **Plugin System Overview**: [Plugin System Overview](#8.1) — Detailed lifecycle, `priority_send` injection, and recording utilities.
- **RowHammer Defense Plugins**: [RowHammer Defense Plugins](#8.2) — Overview of mitigation strategies including BlockHammer, PARA, and vendor-specific TRR.

For controller architecture context, see [DRAM Controllers](#6).

---

## Architectural Overview

The plugin system provides an observer-and-injector pattern where plugins:
1. **Observe** normal request flow during controller tick cycles via the `update()` hook.
2. **Analyze** request patterns, command sequences, and DRAM state.
3. **Inject** high-priority defensive or optimization requests when needed.

### Plugin System Architecture

```mermaid
graph TB
    subgraph "Controller Core [src/ramulator/controller/impl/generic_ddr.cpp]"
        CtrlTick["GenericDDR::tick()"]
        ScheduleReq["schedule_request()"]
        IssueCmd["IDRAM::issue_command()"]
        PriorityBuf["m_priority_buffer"]
    end
    
    subgraph "Plugin Framework [src/ramulator/controller/plugin.h]"
        PluginVector["std::vector<IControllerPlugin*><br/>m_plugins"]
        PluginLoop["for (auto plugin : m_plugins)"]
        UpdateCall["plugin->update(request_found, req_it)"]
        PrioritySend["IController::priority_send(Request&)"]
    end
    
    subgraph "Plugin Implementations [python/ramulator/controller_plugin/]"
        BlockHammer["BlockHammer"]
        PARA["PARA"]
        Graphene["Graphene"]
        AQUA["AQUA"]
        TraceRec["Bin/CmdTraceRecorder"]
        Counter["CommandCounter"]
    end
    
    CtrlTick --> ScheduleReq
    ScheduleReq --> PluginLoop
    PluginLoop --> UpdateCall
    
    UpdateCall -.implemented by.-> BlockHammer
    UpdateCall -.implemented by.-> PARA
    UpdateCall -.implemented by.-> AQUA
    UpdateCall -.implemented by.-> TraceRec
    UpdateCall -.implemented by.-> Counter
    
    BlockHammer -- "Injects" --> PrioritySend
    PARA -- "Injects" --> PrioritySend
    
    PrioritySend --> PriorityBuf
    PriorityBuf --> IssueCmd
```

**Sources:** [src/ramulator/controller/impl/generic_ddr.cpp:106-125](), [src/ramulator/controller/plugin.h:9-25](), [python/ramulator/controller_plugin/__init__.py:7-24]()

---

## The IControllerPlugin Interface

All plugins implement the `IControllerPlugin` interface, which defines the contract between the controller and plugin components. This interface is registered as a factory-enabled component, allowing plugins to be instantiated from Python DSL configurations.

### Key Interface Methods

| Method | Purpose | Called By | Frequency |
|--------|---------|-----------|-----------|
| `init()` | Parse parameters, allocate data structures | Factory during instantiation | Once |
| `setup()` | Access controller/DRAM interfaces, register statistics | Controller during setup phase | Once |
| `update()` | Observe requests, analyze state, inject defensive requests | Controller tick cycle | Every cycle |

### Plugin Class Hierarchy

```mermaid
classDiagram
    class IControllerPlugin {
        <<interface>>
        #IController* m_ctrl
        +setup(IController* ctrl)*
        +update(bool request_found, req_it)*
    }
    class CommandCounter {
        +update(bool request_found, req_it)
    }
    class BinTraceRecorder {
        +update(bool request_found, req_it)
    }
    IControllerPlugin <|-- CommandCounter
    IControllerPlugin <|-- BinTraceRecorder
```

**Sources:** [src/ramulator/controller/plugin.h:9-25](), [python/ramulator/controller_plugin/command_counter.py:13-17](), [python/ramulator/controller_plugin/bin_trace_recorder.py:13-17]()

---

## Plugin Configuration and Instantiation

Plugins are defined in Python and mapped to C++ implementations via the `impl` attribute. They are added to a controller's `plugins` list in the configuration script.

### Python DSL Configuration Example

```python
# Example from a configuration script
controller.plugins = [
    CommandCounter(
        commands_to_count = ["ACT", "PRE"],
        path = "cmd_counts.txt"
    ),
    BinTraceRecorder(
        path = "simulation.ram2bin"
    )
]
```

The controller instantiates these plugins during its initialization phase, storing them in a `m_plugins` vector for per-cycle updates.

**Sources:** [python/ramulator/controller_plugin/command_counter.py:13-17](), [python/ramulator/controller_plugin/bin_trace_recorder.py:13-17](), [src/ramulator/controller/impl/generic_ddr.cpp:45-50]()

---

## Available Plugin Implementations

Ramulator 2.1 groups plugins by their primary function:

### Analysis and Utility Plugins
These plugins are used for data collection and validation without altering request timing.

| Plugin | Purpose | Source |
|--------|---------|--------|
| `CommandCounter` | Counts occurrences of specific DRAM commands. | [python/ramulator/controller_plugin/command_counter.py:13-17]() |
| `CmdTraceRecorder` | Records a text-based trace of issued commands. | [python/ramulator/controller_plugin/cmd_trace_recorder.py:13-17]() |
| `BinTraceRecorder` | Records a binary `.ram2bin` trace for the visualizer. | [python/ramulator/controller_plugin/bin_trace_recorder.py:13-17]() |
| `IssuedCommandValidationHook` | Hook for verifying command sequence correctness. | [python/ramulator/controller_plugin/issued_command_validation_hook.py:12-14]() |

### RowHammer Defense and Management
These plugins implement complex logic to mitigate RowHammer or manage DRAM maintenance.

| Category | Plugins |
|----------|---------|
| **Counter-based** | `Graphene`, `Hydra`, `TWiCeIdeal` |
| **Probabilistic** | `PARA` |
| **Vendor-specific** | `SamsungTRR`, `HynixTRR`, `IdealTRR` |
| **System-level** | `AQUA`, `RRS`, `BlockHammer` |
| **Maintenance** | `RFMManager` |

**Sources:** [python/ramulator/controller_plugin/__init__.py:7-24]()

---

## Summary

The plugin architecture provides a flexible framework for implementing memory system mechanisms. By providing a clean interface (`IControllerPlugin`) and a high-priority injection path (`priority_send`), Ramulator 2.1 allows for complex behaviors to be implemented as modular components.

For more details, see the child pages:
- [Plugin System Overview](#8.1)
- [RowHammer Defense Plugins](#8.2)

---

# Page: Plugin System Overview

# Plugin System Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [python/ramulator/controller_plugin/__init__.py](python/ramulator/controller_plugin/__init__.py)
- [python/ramulator/controller_plugin/bin_trace_recorder.py](python/ramulator/controller_plugin/bin_trace_recorder.py)
- [python/ramulator/controller_plugin/cmd_trace_recorder.py](python/ramulator/controller_plugin/cmd_trace_recorder.py)
- [python/ramulator/controller_plugin/command_counter.py](python/ramulator/controller_plugin/command_counter.py)
- [python/ramulator/controller_plugin/issued_command_validation_hook.py](python/ramulator/controller_plugin/issued_command_validation_hook.py)
- [python/ramulator/controller_plugin/rfm_manager.py](python/ramulator/controller_plugin/rfm_manager.py)

</details>



## Purpose and Scope

The plugin system in Ramulator 2 provides an extensible framework for implementing memory system features that monitor and modify controller behavior without altering core controller logic. Plugins observe the request scheduling process each cycle and can inject high-priority requests (e.g., refresh commands, RowHammer mitigation operations) into the controller's buffer hierarchy.

This page covers the `IControllerPlugin` interface, plugin lifecycle, request observation/injection mechanisms, and the process of creating custom plugins.

**Sources:** [src/ramulator/controller/plugin/plugin.h:1-26](), [src/ramulator/controller/plugin/impl/command_counter.cpp:14-15]()

## Plugin Architecture and Integration

### The IControllerPlugin Interface

Plugins implement the `IControllerPlugin` interface [src/ramulator/controller/plugin/plugin.h:14-21](), which provides a base pointer `m_ctrl` to the `IDRAMController` it is attached to [src/ramulator/controller/plugin/plugin.h:17](). The plugin system uses Ramulator's self-registering factory pattern to enable declarative plugin instantiation via Python/YAML configuration using the `RAMULATOR_REGISTER_INTERFACE` and `RAMULATOR_REGISTER_IMPLEMENTATION` macros [src/ramulator/controller/plugin/plugin.h:15](), [src/ramulator/controller/plugin/impl/cmd_trace_recorder.cpp:17]().

### Code Entity Space Mapping

The following diagram bridges the natural language concepts of the plugin system to the specific classes and functions in the codebase.

```mermaid
graph TB
    subgraph "Controller Core [src/ramulator/controller/]"
        IDRAMController["IDRAMController<br/>(Interface)"]
        GenericCtrl["GenericDRAMController<br/>(Impl)"]
        PrioritySend["priority_send(Request&)<br/>Injects into m_priority_buffer"]
        ReqBuffer["ReqBuffer::iterator<br/>Scheduled Request Handle"]
    end
    
    subgraph "Plugin System [src/ramulator/controller/plugin/]"
        IControllerPlugin["IControllerPlugin<br/>(Interface)"]
        UpdateMethod["update(bool, ReqBuffer::iterator&)<br/>Observation Hook"]
    end
    
    subgraph "Concrete Implementations [src/ramulator/controller/plugin/impl/]"
        CmdTraceRecorder["CmdTraceRecorder<br/>(cmd_trace_recorder.cpp)"]
        CommandCounter["CommandCounter<br/>(command_counter.cpp)"]
        BinTraceRecorder["BinTraceRecorder<br/>(bin_trace_recorder.cpp)"]
    end
    
    GenericCtrl -- "calls" --> UpdateMethod
    IControllerPlugin -- "points to" --> IDRAMController
    UpdateMethod -- "receives" --> ReqBuffer
    
    CmdTraceRecorder -- "implements" --> IControllerPlugin
    CommandCounter -- "implements" --> IControllerPlugin
    BinTraceRecorder -- "implements" --> IControllerPlugin
    
    CmdTraceRecorder -- "calls" --> PrioritySend
```

**Diagram: Mapping of plugin concepts to specific code entities in the Ramulator 2 source tree.**

**Sources:** [src/ramulator/controller/plugin/plugin.h:12-21](), [src/ramulator/controller/plugin/impl/command_counter.cpp:14-15](), [src/ramulator/controller/plugin/impl/cmd_trace_recorder.cpp:16-17]()

## Plugin Lifecycle

The lifecycle of a plugin is managed by the controller it is attached to, following a standard `init` -> `setup` -> `update` -> `finalize` sequence.

### Lifecycle Sequence

```mermaid
sequenceDiagram
    participant C as "Controller (Parent)"
    participant P as "IControllerPlugin (Child)"
    participant D as "IDRAM (DRAM Model)"

    Note over C,P: Initialization Phase
    C->>P: init()
    P->>P: param<T>().required()<br/>(Read configuration)

    Note over C,P: Setup Phase
    C->>P: setup(frontend, memory_system)
    P->>C: cast_parent<IDRAMController>()
    P->>D: m_dram->m_commands(name)<br/>(Check command validity)

    Note over C,P: Simulation Loop (Every Tick)
    C->>P: update(request_found, req_it)
    alt request_found == true
        P->>P: Record/Process req_it->command
    end

    Note over C,P: Finalization Phase
    C->>P: finalize()
    P->>P: Write traces/stats to disk
```

**Diagram: The execution flow of a plugin within the controller's lifecycle.**

### Phase Details

| Phase | Method | Implementation Details |
|-------|--------|------------------------|
| **Initialization** | `void init()` | Used to parse parameters using the `param<T>()` helper [src/ramulator/controller/plugin/impl/command_counter.cpp:27-36](). This is where file paths are validated and directories are created [src/ramulator/controller/plugin/impl/cmd_trace_recorder.cpp:27-34](). |
| **Setup** | `void setup(...)` | Establishes connections to other components. Plugins typically cast their parent to `IDRAMController` [src/ramulator/controller/plugin/impl/command_counter.cpp:39]() and query the `IDRAM` model for command IDs [src/ramulator/controller/plugin/impl/command_counter.cpp:42-47](). |
| **Update** | `void update(...)` | Called every tick. Receives a boolean `request_found` and an iterator `req_it` to the request selected by the scheduler [src/ramulator/controller/plugin/plugin.h:20](). This allows tracking specific command issuance [src/ramulator/controller/plugin/impl/command_counter.cpp:50-54](). |
| **Finalization** | `void finalize()` | Optional method called at the end of simulation. Used for flushing trace files or saving counters to disk [src/ramulator/controller/plugin/impl/command_counter.cpp:56-62](). |

**Sources:** [src/ramulator/controller/plugin/plugin.h:20](), [src/ramulator/controller/plugin/impl/command_counter.cpp:27-62](), [src/ramulator/controller/plugin/impl/cmd_trace_recorder.cpp:27-58]()

## Request Observation and Injection

### Observing Traffic
Plugins observe the DRAM traffic by inspecting the `ReqBuffer::iterator` provided in the `update()` call. This iterator provides access to:
- `req_it->command`: The specific DRAM command being issued (ACT, RD, WR, PRE, etc.) [src/ramulator/controller/plugin/impl/command_counter.cpp:52]().
- `req_it->addr_vec`: The hierarchical address vector (Channel, Rank, Bank, etc.) [src/ramulator/controller/plugin/impl/cmd_trace_recorder.cpp:54]().

### Injecting Requests
Plugins can inject requests by calling `m_ctrl->priority_send(Request)`. This places the request into the controller's high-priority buffer (`m_priority_buffer`), ensuring it is scheduled before standard memory traffic. This is a common pattern for RowHammer mitigations and background maintenance tasks.

## Key Built-in Plugins

| Plugin | Purpose | Configuration Parameters |
|--------|---------|--------------------------|
| `CommandCounter` | Counts occurrences of specific DRAM commands [python/ramulator/controller_plugin/command_counter.py:13](). | `commands_to_count`, `path` [python/ramulator/controller_plugin/command_counter.py:15-16](). |
| `CmdTraceRecorder` | Records a text or binary trace of issued commands [python/ramulator/controller_plugin/cmd_trace_recorder.py:13](). | `path`, `binary` [python/ramulator/controller_plugin/cmd_trace_recorder.py:15-16](). |
| `BinTraceRecorder` | Records highly compressed binary traces for the visualizer [python/ramulator/controller_plugin/bin_trace_recorder.py:13](). | `path`, `dram_type` [python/ramulator/controller_plugin/bin_trace_recorder.py:15-16](). |
| `IssuedCommandValidationHook` | Hook for validating command sequences against DRAM protocol [python/ramulator/controller_plugin/issued_command_validation_hook.py:12](). | N/A |
| `RFMManager` | Manages Refresh Management (RFM) for DDR5/LPDDR5 [python/ramulator/controller_plugin/rfm_manager.py:13](). | `rfm_thresh`, `rfm_mode` [python/ramulator/controller_plugin/rfm_manager.py:15-16](). |

**Sources:** [python/ramulator/controller_plugin/__init__.py:7-24](), [python/ramulator/controller_plugin/command_counter.py:13-17](), [python/ramulator/controller_plugin/cmd_trace_recorder.py:13-17](), [python/ramulator/controller_plugin/bin_trace_recorder.py:13-17]()

## Creating New Plugins

To create a new plugin:
1. Define a class inheriting from `IControllerPlugin` and `Implementation` [src/ramulator/controller/plugin/impl/command_counter.cpp:14]().
2. Register it using `RAMULATOR_REGISTER_IMPLEMENTATION` [src/ramulator/controller/plugin/impl/command_counter.cpp:15]().
3. Implement `init()` for parameter parsing [src/ramulator/controller/plugin/impl/command_counter.cpp:27]().
4. Implement `setup()` to acquire DRAM command IDs or organization info [src/ramulator/controller/plugin/impl/command_counter.cpp:38]().
5. Implement `update()` to define the plugin's cycle-by-cycle logic [src/ramulator/controller/plugin/impl/command_counter.cpp:50]().
6. Define the Python counterpart in `python/ramulator/controller_plugin/` to expose it to the DSL [python/ramulator/controller_plugin/command_counter.py:13]().

**Sources:** [src/ramulator/controller/plugin/plugin.h:14-21](), [src/ramulator/controller/plugin/impl/command_counter.cpp:14-15](), [python/ramulator/controller_plugin/command_counter.py:13-17]()

---

# Page: RowHammer Defense Plugins

# RowHammer Defense Plugins

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [python/ramulator/controller_plugin/graphene.py](python/ramulator/controller_plugin/graphene.py)
- [python/ramulator/controller_plugin/hydra.py](python/ramulator/controller_plugin/hydra.py)
- [python/ramulator/controller_plugin/oracle_rh.py](python/ramulator/controller_plugin/oracle_rh.py)
- [python/ramulator/controller_plugin/para.py](python/ramulator/controller_plugin/para.py)
- [python/ramulator/controller_plugin/rrs.py](python/ramulator/controller_plugin/rrs.py)

</details>



## Purpose and Scope

This page provides a comprehensive overview of RowHammer mitigation strategies implemented as controller plugins in Ramulator 2.1. RowHammer is a hardware vulnerability in DRAM where repeatedly activating one row can cause bit flips in physically adjacent rows due to electromagnetic interference. Ramulator 2.1 includes implementations of multiple defense mechanisms from recent research literature, exposed through a Python DSL for easy configuration and extension.

For detailed implementation specifics of individual defense mechanisms, see:
- BlockHammer: [BlockHammer Plugin](#8.2.1)
- AQUA & TWiCe: [AQUA & TWiCe Plugins](#8.2.2)
- TRR & Vendor-Specific: [TRR & Vendor-Specific Plugins](#8.2.3)
- Other defenses (PARA, Graphene, Hydra, RRS, OracleRH): [Other Defense Plugins](#8.2.4)

For information about the general plugin architecture and how to create custom plugins, see [Plugin System Overview](#8.1).

## The RowHammer Problem

RowHammer exploits the decreasing cell-to-cell isolation in modern DRAM technologies. When a DRAM row (the "aggressor") is repeatedly activated within a refresh window, charge leakage can cause bit flips in adjacent rows (the "victims"). As DRAM scales to smaller process nodes, the threshold for inducing bit flips decreases, making the problem increasingly severe.

Defense mechanisms must balance three competing goals:
1. **Security**: Prevent bit flips in victim rows.
2. **Performance**: Minimize overhead on normal memory operations.
3. **Energy**: Minimize additional DRAM commands and power consumption.

## Plugin Implementation Architecture

All RowHammer defense mechanisms in Ramulator 2.1 implement the `IControllerPlugin` interface, enabling them to:
- Monitor memory traffic via `update()` callbacks every controller tick [src/ramulator/controller/plugin.h:20-20]().
- Track activation patterns to DRAM rows.
- Inject defensive commands via `priority_send()` when attack patterns are detected [src/ramulator/controller/plugin.h:23-23]().
- Integrate with other controller subsystems (schedulers, refresh managers, row policies).

### System to Code Mapping

The following diagram maps the logical defense flow to the C++ entities and methods within the codebase.

```mermaid
graph TB
    Controller["GenericDRAMController::tick()"]
    PluginUpdate["IControllerPlugin::update(req_found, req_it)"]
    
    subgraph Detection["Detection Phase"]
        Monitor["Monitor ACT activations<br/>via Request::Type::Activate"]
        Pattern["Track counts in counters<br/>or Bloom Filters"]
        Threshold["Compare against Param thresholds<br/>(e.g., tRH, activation_threshold)"]
    end
    
    subgraph Mitigation["Mitigation Phase"]
        VRR["Issue VRR/RVRR commands<br/>to victim rows"]
        Migrate["AQUA::migrate_row()<br/>via Row Indirection Table"]
        Throttle["BlockHammerController<br/>throttle requests"]
        Blacklist["LLC blacklisting<br/>(BHO3LLC)"]
    end
    
    PrioritySend["IControllerPlugin::priority_send()<br/>inject defense commands"]
    DRAMModel["IDRAM Model<br/>execute commands"]
    
    Controller --> PluginUpdate
    PluginUpdate --> Monitor
    Monitor --> Pattern
    Pattern --> Threshold
    
    Threshold -->|"BlockHammer"| Throttle
    Threshold -->|"TWiCe/Oracle"| VRR
    Threshold -->|"AQUA"| Migrate
    
    VRR --> PrioritySend
    Migrate --> PrioritySend
    
    PrioritySend --> Controller
    Controller --> DRAMModel
```

**Diagram: RowHammer Defense Plugin Integration with Controller**

Sources: [src/ramulator/controller/plugin.h:7-28](), [src/ramulator/controller/impl/generic_controller.cpp:78-85]()

## Defense Taxonomy

RowHammer defenses can be categorized by their mitigation strategy:

| Category | Approach | Plugins | Performance Impact | Security |
|----------|----------|---------|-------------------|----------|
| **Victim Refresh** | Refresh victim rows after aggressor activations | TWiCe, OracleRH, Graphene, Hydra | Low-Medium | High |
| **Aggressor Throttling** | Limit activation rate to aggressors | BlockHammer, RRS | Medium-High | High |
| **Row Migration** | Move hot rows to safer locations | AQUA | Medium | Medium |
| **Probabilistic Defense** | Randomly refresh victim rows | PARA | Low | Medium |

## Implemented Defense Mechanisms

### BlockHammer
BlockHammer implements a proactive RowHammer defense using Bloom filters and history buffers to track row activations. When a row exceeds the activation threshold, BlockHammer throttles subsequent activations to that row.

**Key Components:**
- `BlockHammerBloomFilter`: Track activations per row per refresh window.
- `BlockHammerThrottler`: Interface to scheduler for attack mitigation.

For details, see [BlockHammer Plugin](#8.2.1).

### AQUA & TWiCe
**AQUA** (Adaptive Quarantine for RowHammer) detects frequently-activated (hot) rows and migrates them to quarantine rows.
**TWiCe** (TWice In-DRAM row Copy) tracks per-bank activation counts and issues Victim Row Refresh (VRR) commands when the activation count exceeds a threshold.

For details, see [AQUA & TWiCe Plugins](#8.2.2).

### TRR & Vendor-Specific Plugins
Includes implementations for **HynixTRR**, **SamsungTRR**, and **IdealTRR**. These plugins model how specific DRAM vendors implement Targeted Row Refresh (TRR) or provide an ideal baseline for comparison.

For details, see [TRR & Vendor-Specific Plugins](#8.2.3).

### Other Defense Mechanisms
Ramulator 2.1 includes several other research-based defenses:

*   **PARA**: Probabilistic Adjacent Row Activation. Randomly refreshes adjacent rows with a configured `threshold` probability [python/ramulator/controller_plugin/para.py:15-15]().
*   **Graphene**: A counter-based detection mechanism using a table of size `num_table_entries` to track aggressors [python/ramulator/controller_plugin/graphene.py:15-15]().
*   **Hydra**: Implements a hierarchical tracking defense with `hydra_tracking_threshold` and `hydra_group_threshold` [python/ramulator/controller_plugin/hydra.py:15-16]().
*   **RRS**: Refresh Rank Substitute. Swaps refresh targets to cover victims using `num_hrt_entries` and `num_rit_entries` [python/ramulator/controller_plugin/rrs.py:15-16]().
*   **OracleRH**: A theoretical perfect RowHammer defense that maintains exact per-bank activation counters and issues VRR commands when `tRH` is reached [python/ramulator/controller_plugin/oracle_rh.py:15-15]().

For details, see [Other Defense Plugins](#8.2.4).

## Defense Component Integration

The following diagram bridges the Python DSL parameters to the C++ implementation logic.

```mermaid
graph LR
    subgraph "Python DSL (Params)"
        P_PARA["PARA(threshold=0.001)"]
        P_Graph["Graphene(num_table_entries=1024)"]
        P_Hydra["Hydra(hydra_row_group_size=128)"]
        P_Oracle["OracleRH(tRH=1024)"]
    end
    
    subgraph "C++ Plugin Implementation"
        C_PARA["PARA::update() / random_prob()"]
        C_Graph["Graphene::update() / table_lookup()"]
        C_Hydra["Hydra::update() / group_tracking()"]
        C_Oracle["OracleRH::update() / bank_counters"]
    end
    
    subgraph "DRAM Actions"
        VRR["Request::Type::VRR"]
        RVRR["Request::Type::RVRR"]
    end
    
    P_PARA -.-> C_PARA
    P_Graph -.-> C_Graph
    P_Hydra -.-> C_Hydra
    P_Oracle -.-> C_Oracle
    
    C_PARA --> VRR
    C_Graph --> VRR
    C_Hydra --> VRR
    C_Oracle --> VRR
    C_Oracle --> RVRR
```

**Diagram: Parameter Mapping to Mitigation Actions**

Sources: [python/ramulator/controller_plugin/para.py](), [python/ramulator/controller_plugin/graphene.py](), [python/ramulator/controller_plugin/hydra.py](), [python/ramulator/controller_plugin/oracle_rh.py]()

## Statistics and Monitoring

Defense plugins register statistics to track their effectiveness:

| Statistic | Description |
|-----------|-------------|
| `num_attacks_detected` | Total RowHammer attacks detected. |
| `num_vrr_issued` | VRR/RVRR commands injected into the command stream. |
| `num_rows_throttled` | Activations delayed or blocked by the defense. |
| `num_rows_migrated` | Hot rows migrated to quarantine (AQUA specific). |

Statistics are accessible via the standard Ramulator 2.1 statistics framework after simulation completion.

## Related Pages

- Plugin system architecture and lifecycle: [Plugin System Overview](#8.1)
- Individual plugin implementations: [BlockHammer Plugin](#8.2.1) through [Other Defense Plugins](#8.2.4)
- Controller architecture and request flow: [DRAM Controllers](#6)
- Creating custom plugins: [Creating Custom Plugins](#12.3)

---

# Page: BlockHammer Plugin

# BlockHammer Plugin

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [python/ramulator/controller/block_hammer.py](python/ramulator/controller/block_hammer.py)

</details>



## Purpose and Scope

The BlockHammer plugin implements a RowHammer defense mechanism that detects potential RowHammer attacks through statistical monitoring and mitigates them via request throttling. BlockHammer uses Bloom filters to track row activation patterns, history buffers to identify recently activated rows, and an attack throttler to dynamically limit memory requests from cores exhibiting RowHammer-like behavior. This plugin integrates with the BHO3 frontend's Last-Level Cache (LLC) to enforce throttling through MSHR (Miss Status Holding Register) restrictions.

The plugin is defined as a C++ implementation and exposed to the Ramulator2 Python DSL for configuration.

**Sources:** [python/ramulator/controller/block_hammer.py:1-37](), [src/ramulator/controller/impl/blockhammer_controller.cpp:1-253]()

## Architecture Overview

### Class Structure

```mermaid
classDiagram
    class IControllerPlugin {
        <<interface>>
        +init()
        +setup(frontend, memory_system)
        +update(request_found, req_it)
    }
    
    class Implementation {
        <<base>>
    }
    
    class IBlockHammer {
        <<interface>>
        +is_act_safe(Request&) bool
    }
    
    class BlockHammer {
        -IDRAM* m_dram
        -BHO3LLC* m_llc
        -vector~BaseFilter*~ m_filters
        -vector~HistoryBuffer*~ m_histbufs
        -AttackThrottler* m_attack_throttler
        -unordered_set~int~ m_blacklisted_rows
        +init()
        +setup(frontend, memory_system)
        +update(request_found, req_it)
        +is_act_safe(Request&) bool
        -get_bank_filter(Request&) BaseFilter*
    }
    
    class UnifiedBloomFilter~BaseFilter~ {
        -vector~SubFilter*~ m_sub_filters
        -int m_len_epoch_clk
        -BHO3LLC* m_llc
        +insert(elem_t)
        +test(elem_t) bool
        +reset()
        +update()
    }
    
    class CountingBloomFilter~SubFilter~ {
        -int m_num_counters
        -int m_ctr_thresh
        -bool m_saturate
        -vector~bloom_hash_fn~ m_hash_fns
        +insert(elem_t)
        +test(elem_t) bool
        +reset()
    }
    
    class HistoryBuffer {
        -int m_size
        -int m_max_freq
        +insert(elem_t)
        +search(elem_t) bool
        +update()
    }
    
    class AttackThrottler {
        -BHO3LLC* m_llc
        -int m_n_rh
        -int m_n_bl
        +insert(thread_id, bank_id)
        +get_rhli(thread_id, bank_id) float
        +update()
    }
    
    IControllerPlugin <|.. BlockHammer
    Implementation <|-- BlockHammer
    IBlockHammer <|.. BlockHammer
    BlockHammer --> UnifiedBloomFilter : "m_filters"
    BlockHammer --> HistoryBuffer : "m_histbufs"
    BlockHammer --> AttackThrottler : "m_attack_throttler"
    UnifiedBloomFilter --> CountingBloomFilter : "m_filters"
    BlockHammer --> BHO3LLC : "m_llc"
```

**Diagram: BlockHammer Class Hierarchy and Component Relationships**

The `BlockHammer` class implements three interfaces: `IControllerPlugin` for integration with the controller plugin system [src/ramulator/controller/impl/blockhammer_controller.cpp:29-30](), `Implementation` for factory registration, and `IBlockHammer` for specialized controller queries [src/ramulator/controller/impl/blockhammer_controller.h:8-11](). It orchestrates three main detection components: Bloom filters for tracking activation patterns, history buffers for identifying recent activations, and an attack throttler for calculating and enforcing throttling policies [src/ramulator/controller/impl/blockhammer_controller.cpp:54-60]().

**Sources:** [src/ramulator/controller/impl/blockhammer_controller.cpp:29-60](), [src/ramulator/controller/impl/blockhammer_controller.h:8-11]()

## Core Components

### Bloom Filter Hierarchy

BlockHammer uses a two-level Bloom filter structure:

| Filter Type | Scope | Purpose |
|-------------|-------|---------|
| `CountingBloomFilter` (SubFilter) | Per epoch within a bank | Counts row activations using multiple hash functions [src/ramulator/controller/impl/blockhammer_util.h:25-70]() |
| `UnifiedBloomFilter` (BaseFilter) | Per bank | Manages multiple sub-filters and handles epoch rotation [src/ramulator/controller/impl/blockhammer_util.h:73-118]() |

```mermaid
graph TB
    subgraph "Per-Bank Filter Structure"
        BaseFilter["UnifiedBloomFilter<br/>(BaseFilter)"]
        
        SubFilter0["CountingBloomFilter<br/>Epoch 0"]
        SubFilter1["CountingBloomFilter<br/>Epoch 1"]
        SubFilterN["CountingBloomFilter<br/>Epoch N-1"]
        
        BaseFilter --> SubFilter0
        BaseFilter --> SubFilter1
        BaseFilter --> SubFilterN
    end
    
    subgraph "CountingBloomFilter Internals"
        HashFns["Hash Functions<br/>(m_hash_functions)"]
        Counters["Counter Array<br/>(m_counters)"]
        Threshold["Threshold Check<br/>(m_ctr_thresh)"]
        
        HashFns --> Counters
        Counters --> Threshold
    end
    
    RowActivation["Row Activation"] --> BaseFilter
    BaseFilter --> HashFns
    Threshold --> DetectionSignal["Detection Signal"]
```

**Diagram: Bloom Filter Structure**

Each bank in the DRAM system has one `UnifiedBloomFilter` containing `bf_num_filters` (default: 2) `CountingBloomFilter` instances [src/ramulator/controller/impl/blockhammer_controller.cpp:146-156](). When a row is activated, all hash functions map the row address to counter positions, incrementing each [src/ramulator/controller/impl/blockhammer_util.h:42-49](). When all counters for a row exceed `m_ctr_thresh`, the row is flagged as potentially hammered [src/ramulator/controller/impl/blockhammer_util.h:51-58]().

**Sources:** [src/ramulator/controller/impl/blockhammer_controller.cpp:146-156](), [src/ramulator/controller/impl/blockhammer_util.h:25-118]()

### History Buffer

Each rank has a dedicated `HistoryBuffer` that tracks recently activated rows to distinguish between legitimate high-frequency accesses and potential RowHammer attacks [src/ramulator/controller/impl/blockhammer_controller.cpp:160-162]().

```mermaid
graph LR
    subgraph "History Buffer Per Rank"
        Queue["Circular Queue<br/>history (vector)"]
        FreqMap["Frequency Map<br/>elem_counter (unordered_map)"]
        
        Queue --> FreqMap
    end
    
    RowAddr["Row Address"] -->|insert| Queue
    Query["is_row_recent?"] -->|search| FreqMap
    TimeAdvance["Clock Tick"] -->|update| Queue
    
    FreqMap --> Result["true/false"]
```

**Diagram: History Buffer Operation**

The history buffer size (`m_bf_hist_size`) is calculated based on timing parameters [src/ramulator/controller/impl/blockhammer_controller.cpp:125-133]():

```cpp
float tDelay = (m_bf_len_epoch - (m_bf_ctr_thresh * m_bf_trc));
tDelay /= ((float) (m_bf_len_epoch / m_bf_trefw) * m_bf_num_rh - m_bf_ctr_thresh);
m_bf_hist_size = tDelay / ((float) m_dram->m_timing_vals("tCK_ps") / 1000.0f);
```

**Sources:** [src/ramulator/controller/impl/blockhammer_controller.cpp:125-133](), [src/ramulator/controller/impl/blockhammer_util.h:121-173]()

### Attack Throttler

The `AttackThrottler` component manages per-core, per-bank statistics and calculates the RowHammer Likelihood Index (RHLI) [src/ramulator/controller/impl/blockhammer_throttler.h:7-70]().

```mermaid
graph TB
    Activation["Row Activation<br/>Detected in Filter + History"] --> Tracker["AttackThrottler::insert<br/>(m_act_counters)"]
    
    Tracker --> RHLI["Calculate RHLI<br/>get_rhli()"]
    
    RHLI --> Blacklist["BHO3LLC::add_blacklist()"]
    RHLI --> MSHRLimit["BHO3LLC::set_blacklist_max_mshrs()"]
    
    MSHRLimit --> Throttle["Reduced MSHR Count<br/>= num_mshr * (1 - rhli)"]
```

**Diagram: Attack Throttler Flow**

When a row activation triggers both the Bloom filter threshold and appears in the history buffer, the attack throttler updates statistics for that core and bank [src/ramulator/controller/impl/blockhammer_controller.cpp:227-233](). It calculates RHLI and uses it to proportionally reduce the core's available MSHRs in the LLC [src/ramulator/controller/impl/blockhammer_throttler.h:51]().

**Sources:** [src/ramulator/controller/impl/blockhammer_throttler.h:7-70](), [src/ramulator/controller/impl/blockhammer_controller.cpp:227-233]()

## Configuration Parameters

BlockHammer configuration is exposed via the Python DSL in `python/ramulator/controller/block_hammer.py` [python/ramulator/controller/block_hammer.py:13-37]():

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `bf_num_filters` | int | 2 | Number of sub-filters per bank |
| `bf_len_epoch` | int | 64000000 | Epoch length in nanoseconds |
| `bf_ctr_count` | int | 1024 | Number of counters per filter |
| `bf_ctr_thresh` | int | 128 | Threshold for detection |
| `bf_ctr_saturate` | bool | False | Whether counters saturate at max |
| `bf_num_hashes` | int | 4 | Number of hash functions |
| `bf_num_rh` | int | 16384 | Number of RowHammer activations threshold |
| `bf_trefw` | int | 64000000 | tREFW timing in nanoseconds |
| `bf_trc` | int | 75 | tRC timing in nanoseconds |
| `bf_hist_max_freq` | int | 1 | Maximum frequency in history buffer |
| `debug` | bool | False | Enable debug output |

**Sources:** [python/ramulator/controller/block_hammer.py:13-37](), [src/ramulator/controller/impl/blockhammer_controller.cpp:89-101]()

## Setup and Initialization

### Initialization Sequence

```mermaid
sequenceDiagram
    participant Config as Python DSL
    participant Factory as Factory System
    participant BH as BlockHammer Plugin
    participant Ctrl as IDRAMController
    participant DRAM as IDRAM Model
    participant Frontend as BHO3 Frontend
    participant LLC as BHO3LLC
    
    Config->>Factory: Instantiate BlockHammer
    Factory->>BH: init()
    BH->>BH: Load parameters from ConfigNode
    
    Factory->>BH: setup(frontend, memory_system)
    BH->>Frontend: static_cast to BHO3*
    BH->>Frontend: get_llc()
    Frontend-->>BH: return BHO3LLC*
    
    BH->>Ctrl: cast_parent<IDRAMController>()
    BH->>Ctrl: get m_dram
    Ctrl-->>BH: return IDRAM*
    
    BH->>DRAM: Query levels (rank, bank, row)
    DRAM-->>BH: Level IDs
    
    BH->>BH: Calculate m_bf_hist_size
    BH->>BH: Create bloom_hash_fn vector
    
    loop Per Bank
        BH->>BH: Create SubFilters & BaseFilter
    end
    
    loop Per Rank
        BH->>BH: Create HistoryBuffer
    end
    
    BH->>BH: Create AttackThrottler
    BH->>LLC: get_mshrs_per_core()
```

**Diagram: BlockHammer Setup Sequence**

During `setup()`, BlockHammer retrieves references to the BHO3 frontend, LLC, controller, and DRAM model [src/ramulator/controller/impl/blockhammer_controller.cpp:103-121](). It queries the DRAM hierarchy and timing values to calculate internal parameters like `m_bf_hist_size` [src/ramulator/controller/impl/blockhammer_controller.cpp:123-133]().

**Sources:** [src/ramulator/controller/impl/blockhammer_controller.cpp:103-186]()

### Bank Filter Addressing

The `get_bank_filter()` method maps requests to their corresponding bank filters using the DRAM hierarchy levels [src/ramulator/controller/impl/blockhammer_controller.cpp:78-86]().

```mermaid
graph TB
    Request["Request<br/>addr_vec[]"] --> Extract["Extract Address Components"]
    
    Extract --> Rank["addr_vec[m_rank_level]"]
    Extract --> BankGroup["addr_vec[m_bank_group_level]"]
    Extract --> Bank["addr_vec[m_bank_level]"]
    
    Rank --> FlatID["Calculate Flat Bank ID"]
    BankGroup --> FlatID
    Bank --> FlatID
    
    FlatID --> Formula["flat_bank_id = ..."]
    Formula --> Index["Index into m_filters[]"]
    Index --> Filter["Return BaseFilter*"]
```

**Sources:** [src/ramulator/controller/impl/blockhammer_controller.cpp:78-86]()

## Runtime Operation

### Update Cycle

Every controller tick, the `update()` function advances the state of all components [src/ramulator/controller/impl/blockhammer_controller.cpp:188-235]().

```mermaid
flowchart TD
    Start["update(request_found, req_it)"] --> IncClock["m_clk++"]
    
    IncClock --> UpdateHist["Update History Buffers<br/>m_histbufs[i]->update()"]
    UpdateHist --> UpdateFilters["Update Bloom Filters<br/>m_filters[i]->update()"]
    UpdateFilters --> UpdateThrottler["Update Attack Throttler<br/>m_attack_throttler->update()"]
    
    UpdateThrottler --> CheckReq{"request_found?"}
    CheckReq -->|Yes| CheckOpening{"is_opening?"}
    CheckOpening -->|Yes| ExtractAddr["Extract rank, row, bank"]
    
    ExtractAddr --> InsertHist["m_histbufs[rank]->insert(row)"]
    InsertHist --> InsertFilter["get_bank_filter(req)->insert(row)"]
    
    InsertFilter --> TestFilter{"filter->test(row)?"}
    TestFilter -->|Yes| ThrottlerInsert["m_attack_throttler->insert()"]
    
    ThrottlerInsert --> GetRHLI["rhli = get_rhli()"]
    GetRHLI --> AddBlacklist["m_llc->add_blacklist()"]
    AddBlacklist --> SetLimit["m_llc->set_blacklist_max_mshrs()"]
```

**Sources:** [src/ramulator/controller/impl/blockhammer_controller.cpp:188-235](), [src/ramulator/controller/impl/blockhammer_util.h:87-94](), [src/ramulator/controller/impl/blockhammer_util.h:156-165]()

### Safety Check Interface

BlockHammer implements `is_act_safe()` to provide row-level safety information to the controller [src/ramulator/controller/impl/blockhammer_controller.cpp:237-249]().

```cpp
bool is_act_safe(Request& req) override {
  if (m_dram->m_commands(req.command).is_opening && m_dram->m_commands(req.command).is_row) {
    int row_addr = req.addr_vec[m_row_level];
    int rank_idx = req.addr_vec[m_rank_level];
    BaseFilter* filter = get_bank_filter(req);
    bool filter_test = filter->test(row_addr);
    bool histbuf_search = m_histbufs[rank_idx]->search(row_addr);
    return !filter_test || !histbuf_search;
  }
  return true;
}
```

**Sources:** [src/ramulator/controller/impl/blockhammer_controller.cpp:237-249](), [src/ramulator/controller/impl/blockhammer_controller.h:10]()

## Integration with BHO3 Frontend

BlockHammer controls request flow at the LLC level using the `BHO3LLC` interface. When a core is identified as a potential attacker, BlockHammer applies throttling by reducing the core's available MSHRs [src/ramulator/controller/impl/blockhammer_controller.cpp:231-232]().

The MSHR limit is calculated in `AttackThrottler::get_rhli()` [src/ramulator/controller/impl/blockhammer_throttler.h:42-53]():
```cpp
float rhli = (float) counter_map[key] / (m_n_rh * (float) m_t_cbf / m_t_refw - m_n_bl);
```
This value is then used to set the MSHR limit: `m_num_mshr_per_core * (1 - rhli)` [src/ramulator/controller/impl/blockhammer_controller.cpp:232]().

**Sources:** [src/ramulator/controller/impl/blockhammer_controller.cpp:104-121](), [src/ramulator/controller/impl/blockhammer_throttler.h:42-53]()

---

# Page: AQUA & TWiCe Plugins

# AQUA & TWiCe Plugins

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [python/ramulator/controller_plugin/aqua.py](python/ramulator/controller_plugin/aqua.py)
- [python/ramulator/controller_plugin/t_wi_ce_ideal.py](python/ramulator/controller_plugin/t_wi_ce_ideal.py)

</details>



This page details the implementation of two sophisticated RowHammer defense plugins in Ramulator 2: **AQUA** (Adaptive QUarantine of Aggressors) and **TWiCe** (Threshold-based Weighted Counter). These plugins function as `IControllerPlugin` implementations that monitor memory traffic and intervene to prevent RowHammer bit flips.

## AQUA Plugin

AQUA identifies frequently accessed (hot) rows and migrates them to a reserved quarantine area, preventing them from causing bit flips in adjacent victim rows. It integrates with the controller's row indirection table (RIT) to transparently redirect memory accesses.

### AQUA Architecture and Key Data Structures

The `AQUA` class is registered using `RAMULATOR_REGISTER_IMPLEMENTATION` and manages per-bank tracking structures to detect aggressor rows.

```mermaid
classDiagram
    class IControllerPlugin {
        <<interface>>
        +update(bool request_found, ReqBuffer::iterator& req_it)*
    }
    
    class Implementation {
        <<interface>>
        +init()*
        +setup(IFrontEnd* frontend, IMemorySystem* memory_system)*
    }
    
    class AQUA {
        -IDRAM* m_dram
        -LinearMapperBase_with_rit* m_addr_mapper
        -ITranslation* m_translation
        -DeviceConfig m_cfg
        -vector~unordered_map~int,int~~ m_aggressor_row_tracker
        -vector~int~ m_spillover_counter
        -vector~unordered_map~int,int~~ m_reverse_pointer_table
        -int m_rqa_head
        -int m_num_art_entries
        -int m_num_fpt_entries
        -int m_num_qrows_per_bank
        -int m_art_threshold
        +init() void
        +setup(IFrontEnd*, IMemorySystem*) void
        +update(bool, ReqBuffer::iterator&) void
        -issue_migration(ReqBuffer::iterator&, int, int) void
        -reserve_rows_for_aqua() void
    }
    
    IControllerPlugin <|.. AQUA
    Implementation <|.. AQUA
```

Sources: [python/ramulator/controller_plugin/aqua.py:13-21](), [src/ramulator/controller/plugin/impl/aqua.cpp:15-77]()

### Hot Row Detection and Tracking

AQUA monitors `ACTIVATE` commands (or commands that open rows) to update its **Aggressor Row Tracker (ART)**.

1.  **Detection**: In `AQUA::update()`, the plugin checks if the current command is opening a row at the row level [src/ramulator/controller/plugin/impl/aqua.cpp:151-155]().
2.  **Tracking**: It uses a modified counting Bloom filter with spillover. If the ART is full, it searches for entries matching the `m_spillover_counter` to evict [src/ramulator/controller/plugin/impl/aqua.cpp:180-210]().
3.  **Threshold**: When a row's activation count reaches `m_art_threshold`, the quarantine process begins [src/ramulator/controller/plugin/impl/aqua.cpp:226-227]().

### Quarantine and Migration

When a row is quarantined, AQUA migrates the data to a reserved row and updates the Row Indirection Table (RIT).

*   **RIT Integration**: AQUA uses `m_addr_mapper->rit_insert_entry()` to map the original row to a quarantine row [src/ramulator/controller/plugin/impl/aqua.cpp:286-291]().
*   **Data Migration**: The `issue_migration()` function generates a sequence of high-priority Read and Write requests to move data between the original and quarantine locations [src/ramulator/controller/plugin/impl/aqua.cpp:302-330]().
*   **Reservation**: During `setup()`, AQUA calls `m_translation->reserve("AQUA", addr)` to ensure the physical rows used for quarantine are not allocated by the frontend [src/ramulator/controller/plugin/impl/aqua.cpp:332-345]().

Sources: [src/ramulator/controller/plugin/impl/aqua.cpp:244-330]()

---

## TWiCe Plugin

The **TWiCe-Ideal** (Threshold-based Weighted Counter) plugin tracks row activations and proactively prunes its tracking table to maintain efficiency. When a row exceeds the RowHammer threshold, it issues a **VRR (Victim Row Refresh)** command to refresh the neighbors.

### TWiCe Logic and Activation Tracking

TWiCe tracks the number of activations for each row in a bank. It uses a pruning mechanism to remove entries that are no longer likely to reach the threshold.

```mermaid
graph TD
    subgraph "TWiCe-Ideal Control Flow"
        Update["TWiCeIdeal::update()"] --> IsACT{"Is ACT command?"}
        IsACT -- "Yes" --> FindEntry["Find row in m_table"]
        FindEntry -- "Found" --> IncCount["Increment counter"]
        FindEntry -- "Not Found" --> AddEntry["Add new entry to m_table"]
        
        IncCount --> CheckRH{"Counter >=<br/>twice_rh_threshold?"}
        CheckRH -- "Yes" --> IssueVRR["Issue VRR Command"]
        IssueVRR --> ResetCounter["Reset row counter"]
        
        Update --> CheckPrune{"Time for pruning?<br/>(Interval reached)"}
        CheckPrune -- "Yes" --> PruneLogic["Prune entries with<br/>low weighted counts"]
    end
```

Sources: [src/ramulator/controller/plugin/impl/twice.cpp:13-100]()

### Key Implementation Details

| Feature | Implementation Detail |
| :--- | :--- |
| **Tracking Table** | Uses `std::map<int, double> m_table` per bank to store row IDs and their weighted activation counts [src/ramulator/controller/plugin/impl/twice.cpp:26](). |
| **Pruning** | Periodically iterates through the table and removes entries where the count is below `twice_pruning_interval_threshold` [src/ramulator/controller/plugin/impl/twice.cpp:88-98](). |
| **VRR Issuance** | When a threshold is hit, it uses `m_ctrl->priority_send()` to inject a `VRR` command into the controller's request stream [src/ramulator/controller/plugin/impl/twice.cpp:70-80](). |
| **Configuration** | Defined by `twice_rh_threshold` and `twice_pruning_interval_threshold` in the Python DSL [python/ramulator/controller_plugin/t_wi_ce_ideal.py:15-16](). |

### VRR Command Injection

Unlike AQUA, which migrates data, TWiCe relies on the DRAM standard supporting a Victim Row Refresh (`VRR`) command. The plugin calculates the bank and row address, creates a `Request` with `type_id` corresponding to the DRAM standard's VRR command, and sends it to the controller's priority queue [src/ramulator/controller/plugin/impl/twice.cpp:70-80]().

Sources: [src/ramulator/controller/plugin/impl/twice.cpp:60-85](), [python/ramulator/controller_plugin/t_wi_ce_ideal.py:13-18]()

---

## Plugin Comparison

| Feature | AQUA | TWiCe-Ideal |
| :--- | :--- | :--- |
| **Mechanism** | Data Migration (Quarantine) | Targeted Refresh (VRR) |
| **Hardware Requirement** | Row Indirection Table (RIT) | Activation Counters + Pruning Logic |
| **DRAM Standard Requirement** | Standard Read/Write | VRR Command Support |
| **Overhead** | High (Copying 2 Rows) | Low (Single VRR Command) |
| **Primary Class** | `AQUA` [python/ramulator/controller_plugin/aqua.py:13]() | `TWiCeIdeal` [python/ramulator/controller_plugin/t_wi_ce_ideal.py:13]() |

Sources: [python/ramulator/controller_plugin/aqua.py:1-21](), [python/ramulator/controller_plugin/t_wi_ce_ideal.py:1-18]()

---

# Page: TRR & Vendor-Specific Plugins

# TRR & Vendor-Specific Plugins

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [python/ramulator/controller_plugin/hynix_trr.py](python/ramulator/controller_plugin/hynix_trr.py)
- [python/ramulator/controller_plugin/ideal_trr.py](python/ramulator/controller_plugin/ideal_trr.py)
- [python/ramulator/controller_plugin/samsung_trr.py](python/ramulator/controller_plugin/samsung_trr.py)

</details>



This page details the implementation of Targeted Row Refresh (TRR) mechanisms in Ramulator2. These defenses are implemented as controller plugins that monitor row activations and issue mitigation refreshes to potential victim rows. Ramulator2 includes models for vendor-specific implementations (**HynixTRR**, **SamsungTRR**) and an **IdealTRR** baseline for comparative analysis.

## Overview of TRR Plugins

TRR plugins implement the `IControllerPlugin` interface [src/ramulator/controller/plugin/plugin.h:7-29](). They operate by intercepting commands issued by the controller, tracking activation patterns, and injecting `VRR` (Victim Row Refresh) commands via the `priority_send` mechanism.

### Component Mapping

The following diagram maps the Python DSL components to their C++ implementation classes.

```mermaid
classDiagram
    class Component {
        <<Python DSL>>
    }
    class IControllerPlugin {
        <<C++ Interface>>
        +update(bool, ReqBuffer::iterator&)*
    }
    
    class HynixTRR_DSL ["HynixTRR (Python)"] {
        +sample_probability: float
        +seed: int
    }
    class HynixTRR_CPP ["HynixTRR (C++)"] {
        -m_pr_threshold: float
        -m_generator: mt19937
    }

    class SamsungTRR_DSL ["SamsungTRR (Python)"] {
        +num_table_entries: int
        +num_rows_per_rfm: int
    }
    class SamsungTRR_CPP ["SamsungTRR (C++)"] {
        -m_table: vector~list~
        -m_num_entries: int
    }

    class IdealTRR_DSL ["IdealTRR (Python)"] {
        +num_rows_per_rfm: int
    }
    class IdealTRR_CPP ["IdealTRR (C++)"] {
        -m_activation_counters: map
    }

    Component <|-- HynixTRR_DSL
    Component <|-- SamsungTRR_DSL
    Component <|-- IdealTRR_DSL

    IControllerPlugin <|-- HynixTRR_CPP
    IControllerPlugin <|-- SamsungTRR_CPP
    IControllerPlugin <|-- IdealTRR_CPP

    HynixTRR_DSL .. HynixTRR_CPP : "Instantiates"
    SamsungTRR_DSL .. SamsungTRR_CPP : "Instantiates"
    IdealTRR_DSL .. IdealTRR_CPP : "Instantiates"
```
Sources: [python/ramulator/controller_plugin/hynix_trr.py:13-17](), [python/ramulator/controller_plugin/samsung_trr.py:13-17](), [python/ramulator/controller_plugin/ideal_trr.py:13-16]()

---

## HynixTRR

The `HynixTRR` plugin implements a probabilistic sampling mechanism. Rather than tracking every row activation in a large table, it samples activations based on a configurable probability to identify potential aggressor rows.

### Parameters
- `sample_probability`: The probability (0.0 to 1.0) that a given `ACT` command will trigger a TRR sampling event [python/ramulator/controller_plugin/hynix_trr.py:15]().
- `seed`: The seed for the random number generator to ensure reproducibility [python/ramulator/controller_plugin/hynix_trr.py:16]().

### Data Flow
1. The plugin's `update()` method monitors the command stream for `ACT` commands.
2. For each `ACT`, a random value is generated.
3. If the value is less than `sample_probability`, the row is marked for a targeted refresh of its neighbors.
4. The plugin issues a `VRR` command to the controller's priority queue.

Sources: [python/ramulator/controller_plugin/hynix_trr.py:13-17]()

---

## SamsungTRR

The `SamsungTRR` plugin implements a table-based tracking mechanism. It maintains a finite number of entries to track the most frequently activated rows within a refresh window.

### Parameters
- `num_table_entries`: The number of hardware registers/slots available to track aggressor rows [python/ramulator/controller_plugin/samsung_trr.py:15]().
- `num_rows_per_rfm`: Defines how many victim rows are refreshed when a mitigation event (like Refresh Management - RFM) is triggered [python/ramulator/controller_plugin/samsung_trr.py:16]().

### Logic
- **Tracking**: When a row is activated, the plugin checks if it is already in the table.
- **Replacement**: If the table is full and a new row must be tracked, the plugin uses a replacement policy (typically Least Recently Used or similar) to evict an existing entry.
- **Mitigation**: Upon reaching a specific threshold or receiving a trigger command, the plugin issues `VRR` commands for the neighbors of the rows currently stored in the table.

Sources: [python/ramulator/controller_plugin/samsung_trr.py:13-17]()

---

## IdealTRR

`IdealTRR` serves as a theoretical baseline. It is "ideal" because it is not constrained by hardware table sizes or probabilistic misses.

### Parameters
- `num_rows_per_rfm`: The number of victim rows refreshed per mitigation cycle [python/ramulator/controller_plugin/ideal_trr.py:15]().

### Implementation Characteristics
- **Perfect Tracking**: It conceptually maintains an infinite table of activation counters for every row in the DRAM.
- **Deterministic Mitigation**: It always identifies the true highest-activation rows without sampling error or eviction conflicts.
- **Usage**: It is primarily used to determine the maximum possible effectiveness of a TRR-style defense for a given RowHammer threshold, helping researchers quantify the "protection gap" caused by hardware limitations in real implementations.

Sources: [python/ramulator/controller_plugin/ideal_trr.py:13-16]()

---

## Integration with Controller Tick

The TRR plugins are updated every cycle via the controller's main loop. The interaction between the controller and the plugin is illustrated below:

```mermaid
sequenceDiagram
    participant C as GenericDDR Controller
    participant P as TRR Plugin
    participant D as DRAM Device

    C->>P: update(is_active, req_it)
    Note over P: Check if req_it is ACT
    alt is ACT command
        P->>P: Update Internal Counters/Sampling
        opt Threshold Reached / Sample Hit
            P->>C: priority_send(VRR_Req)
        end
    end
    C->>D: Issue Command (ACT/RD/WR/VRR)
```

Sources: [src/ramulator/controller/plugin/plugin.h:23-27]()

---

# Page: Other Defense Plugins

# Other Defense Plugins

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [python/ramulator/controller_plugin/graphene.py](python/ramulator/controller_plugin/graphene.py)
- [python/ramulator/controller_plugin/hydra.py](python/ramulator/controller_plugin/hydra.py)
- [python/ramulator/controller_plugin/oracle_rh.py](python/ramulator/controller_plugin/oracle_rh.py)
- [python/ramulator/controller_plugin/para.py](python/ramulator/controller_plugin/para.py)
- [python/ramulator/controller_plugin/rrs.py](python/ramulator/controller_plugin/rrs.py)

</details>



This page provides a technical overview of additional RowHammer defense mechanisms implemented as controller plugins in Ramulator2: **PARA**, **Graphene**, **Hydra**, **RRS**, and the **OracleRH** baseline. These plugins complement major defenses like BlockHammer by providing a diverse set of mitigation strategies ranging from probabilistic refreshing to hierarchical counter tracking.

## Common Plugin Architecture

All RowHammer defenses in Ramulator2 are defined in Python and implemented in C++ via the `IControllerPlugin` interface. The Python DSL defines the parameters for each defense, which are then used to instantiate the corresponding C++ logic.

### Mapping: Python DSL to C++ Entities
The following diagram bridges the Python configuration classes to their C++ implementation counterparts and key internal logic.

```mermaid
classDiagram
    class Python_PARA ["PARA (Python)"] {
        threshold: float
        seed: int
    }
    class CPP_PARA ["PARA (C++)"] {
        +update()
        -m_pr_threshold: float
        -m_generator: mt19937
    }

    class Python_Graphene ["Graphene (Python)"] {
        num_table_entries: int
        activation_threshold: int
        reset_period_ns: int
    }
    class CPP_Graphene ["Graphene (C++)"] {
        +update()
        -m_activation_count_table: vector
        -m_spillover_counter: vector
    }

    class Python_Hydra ["Hydra (Python)"] {
        hydra_tracking_threshold: int
        hydra_group_threshold: int
        hydra_row_group_size: int
    }
    class CPP_Hydra ["Hydra (C++)"] {
        +update()
        -group_count_table: vector
        -row_count_cache: vector
    }

    Python_PARA --|> CPP_PARA : "impl = 'PARA'"
    Python_Graphene --|> CPP_Graphene : "impl = 'Graphene'"
    Python_Hydra --|> CPP_Hydra : "impl = 'Hydra'"
```
Sources: [python/ramulator/controller_plugin/para.py:13-18](), [python/ramulator/controller_plugin/graphene.py:13-19](), [python/ramulator/controller_plugin/hydra.py:13-22]()

---

## PARA (Probabilistic Adjacent Row Activation)

PARA is a stateless, probabilistic defense. It does not track activation counts but instead flips a coin on every row activation (`ACT`).

### Configuration and Implementation
- **Parameters**: Defined in `PARA` class with `threshold` (probability) and `seed` [python/ramulator/controller_plugin/para.py:15-16]().
- **Trigger**: The plugin's `update` function monitors the controller for activation commands.
- **Mechanism**: On an `ACT`, a random number is generated. If it is below the `threshold`, PARA issues a `victim-row-refresh` (VRR) to the neighboring rows.
- **Injection**: Mitigation requests are sent via `m_ctrl->priority_send()`, bypassing the normal request queue.

Sources: [python/ramulator/controller_plugin/para.py:9-18]()

---

## Graphene

Graphene implements a power-of-two based counter-table approach to track activations with a small hardware footprint, providing strong security guarantees with minimal area overhead.

### Implementation Details
- **Counter Table**: Managed via `num_table_entries` [python/ramulator/controller_plugin/graphene.py:15](). It tracks the most frequently activated rows.
- **Spillover Handling**: Uses a spillover counter to account for rows not currently in the table, ensuring that no row can exceed the `activation_threshold` without being detected [python/ramulator/controller_plugin/graphene.py:16]().
- **Reset Mechanism**: Counters are periodically cleared based on `reset_period_ns` to allow tracking in new time windows [python/ramulator/controller_plugin/graphene.py:17]().

Sources: [python/ramulator/controller_plugin/graphene.py:13-19]()

---

## Hydra

Hydra is a hierarchical tracking defense designed to scale to very high activation counts by using multiple levels of tracking.

### Data Flow and Hierarchies
Hydra splits tracking into coarse-grained groups and fine-grained rows to optimize on-chip storage.

```mermaid
flowchart TD
    ACT["ACT Command"] --> GCT["Group Count Table (GCT)"]
    GCT -- "Group Threshold Exceeded" --> RCC["Row Count Cache (RCC)"]
    RCC -- "Row Threshold Exceeded" --> VRR["Issue VRR Mitigation"]
    RCC -- "Cache Eviction" --> RCT["Row Count Table (RCT in DRAM)"]
```

- **GCT**: Tracks activations at a group level defined by `hydra_row_group_size` [python/ramulator/controller_plugin/hydra.py:17]().
- **RCC**: A cache for individual row counts, with size controlled by `hydra_rcc_num_per_rank` [python/ramulator/controller_plugin/hydra.py:19]().
- **Mitigation**: Triggered when a row exceeds `hydra_tracking_threshold` [python/ramulator/controller_plugin/hydra.py:15]().

Sources: [python/ramulator/controller_plugin/hydra.py:13-22]()

---

## RRS (Randomized Row-Swap)

RRS mitigates RowHammer by remapping "hot" rows to different physical locations before they can cause bit flips.

- **Hot Row Tracking**: Uses a tracker with `num_hrt_entries` to identify rows nearing the `rss_threshold` [python/ramulator/controller_plugin/rrs.py:15-17]().
- **Row Indirection**: Requires a Row Indirection Table (RIT) with `num_rit_entries` to store the new logical-to-physical mappings [python/ramulator/controller_plugin/rrs.py:16]().
- **Operation**: When a row is identified as "hot," RRS selects a random row and swaps their contents and mappings, effectively resetting the activation count for that physical location.

Sources: [python/ramulator/controller_plugin/rrs.py:13-20]()

---

## OracleRH Baseline

`OracleRH` serves as an ideal baseline for RowHammer defense studies. It assumes perfect knowledge of all activations across the entire memory system.

- **tRH Parameter**: The `tRH` parameter defines the RowHammer threshold (maximum activations allowed before a bit flip occurs) [python/ramulator/controller_plugin/oracle_rh.py:15]().
- **Functionality**: It tracks every single row activation without any hardware constraints (e.g., table size or power limits). It issues a mitigation refresh exactly when a row reaches the `tRH` limit, providing a "best-case" performance and energy baseline for comparison against practical defenses.

Sources: [python/ramulator/controller_plugin/oracle_rh.py:13-17]()

---

# Page: Trace Visualizer

# Trace Visualizer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docker-compose.yml](docker-compose.yml)
- [python/ramulator/controller_plugin/bin_trace_recorder.py](python/ramulator/controller_plugin/bin_trace_recorder.py)
- [python/ramulator/controller_plugin/live_trace_streamer.py](python/ramulator/controller_plugin/live_trace_streamer.py)
- [python/ramulator/visualizer.py](python/ramulator/visualizer.py)

</details>



The Ramulator 2 Trace Visualizer is a modern, web-based tool designed to provide cycle-accurate insights into DRAM command sequences and memory controller behavior. Built on the Nuxt.js framework with a WebGL-accelerated frontend, it allows researchers to observe memory traffic patterns, bank-level parallelism, and timing constraint violations in real-time or via post-processed trace files.

### High-Level Purpose
The visualizer serves two primary use cases:
1.  **Post-Mortem Analysis**: Loading `.ram2bin` files generated by the `BinTraceRecorder` plugin to inspect long-running simulations.
2.  **Live Monitoring**: Streaming simulation data directly from a running Ramulator 2 instance to the browser using the `LiveTraceStreamer` plugin and WebSockets.

### Visualizer Architecture Overview

The system bridges the high-performance C++ simulation environment with a reactive web frontend. The Python layer acts as the orchestrator, managing the lifecycle of the Nuxt server and providing a convenient CLI for users.

#### Component Relationship Diagram
This diagram illustrates how the simulation components (C++) interact with the visualizer infrastructure (Nuxt/Node.js).

```mermaid
graph TD
    subgraph "C++ Simulation Space"
        A["BinTraceRecorder (Plugin)"] -- "Writes" --> B[".ram2bin File"]
        C["LiveTraceStreamer (Plugin)"] -- "WebSocket /api/live-trace-push" --> D["Nuxt Server (Nitro)"]
    end

    subgraph "Python Management Space"
        E["python -m ramulator visualize"] -- "Spawns" --> F["VisualizerServer Class"]
        F -- "Subprocess" --> D
    end

    subgraph "Frontend Space (Nuxt.js)"
        D -- "Serves" --> G["WebGL Canvas View"]
        B -- "Upload via Browser" --> G
    end

    style A stroke-dasharray: 5 5
    style C stroke-dasharray: 5 5
```
**Sources:** [python/ramulator/visualizer.py:83-106](), [python/ramulator/controller_plugin/bin_trace_recorder.py:13-17](), [python/ramulator/controller_plugin/live_trace_streamer.py:13-19]()

---

### Data Sources: Plugins and Formats

The visualizer consumes data generated by specific controller plugins. These plugins must be attached to the memory controller in the simulation configuration to enable visualization.

| Plugin | Output Method | Primary Use Case |
| :--- | :--- | :--- |
| `BinTraceRecorder` | Binary file (`.ram2bin`) | High-performance logging for later inspection. |
| `LiveTraceStreamer` | WebSocket / HTTP Push | Real-time debugging of controller logic. |

#### BinTraceRecorder
This plugin records every command issued by the controller into a compact binary format. The `path` parameter defines the output destination.
*   **Code Entity:** `BinTraceRecorder` [python/ramulator/controller_plugin/bin_trace_recorder.py:13-17]()

#### LiveTraceStreamer
This plugin pushes trace data to the visualizer server at a specified `tick_interval`. It uses the `port` parameter (default 3000) to communicate with the Nuxt backend.
*   **Code Entity:** `LiveTraceStreamer` [python/ramulator/controller_plugin/live_trace_streamer.py:13-19]()

For details on the protocol and plugin implementation, see [Visualizer Architecture & Usage](#9.1).

---

### Launching the Visualizer

The visualizer is managed by the `VisualizerServer` class in the Python package. It can be launched directly via the CLI or integrated into custom scripts.

#### CLI Usage
Users typically launch the visualizer using the following command:
```bash
python -m ramulator visualize --port 3000
```

#### Server Lifecycle Management
The `VisualizerServer` class [python/ramulator/visualizer.py:83-145]() handles:
1.  **Environment Validation**: Checking for Node.js and `npm` [python/ramulator/visualizer.py:65-80]().
2.  **Dependency Management**: Running `npm install` automatically if `node_modules` are missing [python/ramulator/visualizer.py:189-203]().
3.  **Process Control**: Starting either the production Nitro server or the Nuxt development server (with hot-reload) [python/ramulator/visualizer.py:120-141]().

**Sources:** [python/ramulator/visualizer.py:1-25]()

---

### Deployment and Environments

The visualizer supports multiple deployment modes to accommodate both local development and containerized simulation environments.

#### Docker Integration
The codebase provides two primary Docker profiles:
*   `visualizer`: A production-ready build using the Nitro engine.
*   `visualizer-dev`: A development environment that mounts the source code and enables hot-reloading.

#### Port Configuration
The visualizer defaults to port `3000`, but this can be overridden using the `RAMULATOR_VISUALIZER_PORT` environment variable or CLI arguments.

```mermaid
graph LR
    subgraph "Host Environment"
        H_PORT["RAMULATOR_VISUALIZER_PORT (e.g. 8080)"]
    end

    subgraph "Docker Compose"
        V_SVC["visualizer service"]
        V_DEV["visualizer-dev service"]
    end

    H_PORT --> V_SVC
    H_PORT --> V_DEV
```
**Sources:** [docker-compose.yml:25-52](), [python/ramulator/visualizer.py:103-103]()

For detailed deployment instructions and Docker configuration, see [Visualizer Deployment](#9.2).

---

### Sub-Pages
*   [Visualizer Architecture & Usage](#9.1): Deep dive into the WebGL frontend, server API endpoints, and the binary trace format.
*   [Visualizer Deployment](#9.2): Technical details on Docker Compose profiles, production builds, and networking configuration.

---

# Page: Visualizer Architecture & Usage

# Visualizer Architecture & Usage

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [python/ramulator/controller_plugin/bin_trace_recorder.py](python/ramulator/controller_plugin/bin_trace_recorder.py)
- [python/ramulator/controller_plugin/cmd_trace_recorder.py](python/ramulator/controller_plugin/cmd_trace_recorder.py)
- [python/ramulator/controller_plugin/live_trace_streamer.py](python/ramulator/controller_plugin/live_trace_streamer.py)
- [python/ramulator/visualizer.py](python/ramulator/visualizer.py)

</details>



The Ramulator2 Visualizer is a high-performance, web-based tool designed to provide cycle-accurate insights into DRAM command sequences and memory controller behavior. It supports both offline analysis of binary trace files and real-time streaming of simulation data via a Nuxt.js-powered frontend and a specialized C++ plugin system.

## System Architecture

The visualizer architecture is split between a C++ backend (simulation-side) and a modern web frontend. Data flows from the simulator to the visualizer either through persistent storage (`.ram2bin` files) or via a high-speed WebSocket stream for live monitoring.

### Data Flow Overview

The following diagram illustrates the relationship between the simulation components and the visualization stack:

**Visualizer Data Flow**
```mermaid
graph TD
    subgraph "Simulation Space (C++)"
        A["GenericDDR / HBM Controller"] --> B["IControllerPlugin"]
        B --> C["BinTraceRecorder"]
        B --> D["LiveTraceStreamer"]
    end

    subgraph "Storage"
        C -- "Write" --> E[".ram2bin File"]
    end

    subgraph "Visualizer Space (Nuxt/Node.js)"
        F["API Endpoint: /api/live-trace-push"]
        G["WebSocket Server"]
        H["Nuxt Frontend (WebGL)"]
        
        E -- "Load" --> H
        D -- "HTTP POST" --> F
        F -- "Broadcast" --> G
        G -- "Stream" --> H
    end
```
Sources: [python/ramulator/controller_plugin/live_trace_streamer.py:13-19](), [python/ramulator/controller_plugin/bin_trace_recorder.py:13-17](), [python/ramulator/visualizer.py:83-106]()

## Backend Components (C++)

Recording and streaming logic is implemented as `IControllerPlugin` components. These plugins hook into the controller's command issuance pipeline to capture DRAM activity.

### BinTraceRecorder
The `BinTraceRecorder` plugin serializes command traces into a compact binary format (`.ram2bin`). This format is optimized for disk I/O and rapid loading by the visualizer's WebGL engine.
*   **Implementation**: `BinTraceRecorder` [python/ramulator/controller_plugin/bin_trace_recorder.py:13-17]().
*   **Parameters**:
    *   `path`: The destination file path for the binary trace.
    *   `dram_type`: A string identifier for the DRAM standard being recorded.

### LiveTraceStreamer
The `LiveTraceStreamer` plugin enables real-time visualization by buffering command traces and pushing them to the visualizer's API via HTTP.
*   **Implementation**: `LiveTraceStreamer` [python/ramulator/controller_plugin/live_trace_streamer.py:13-19]().
*   **Key Functions**:
    *   Captures commands at a defined `tick_interval` [python/ramulator/controller_plugin/live_trace_streamer.py:16]().
    *   Aggregates data and pushes it every `update_interval_s` (default 0.5s) to the visualizer port [python/ramulator/controller_plugin/live_trace_streamer.py:15-17]().

Sources: [python/ramulator/controller_plugin/bin_trace_recorder.py:1-17](), [python/ramulator/controller_plugin/live_trace_streamer.py:1-19]()

## Frontend Architecture (Nuxt/WebGL)

The frontend is built using **Nuxt.js** and utilizes a WebGL-based rendering engine to handle millions of DRAM commands efficiently.

### Server API & Endpoints
The visualizer server manages several key endpoints:
*   **Health Check**: `GET /api/health` - Used by the Python management layer to verify server readiness [python/ramulator/visualizer.py:30, 204-205]().
*   **Live Trace Push**: `POST /api/live-trace-push` - Receives binary-encoded command buffers from the `LiveTraceStreamer` plugin.
*   **WebSocket**: Streams incoming data from the push endpoint directly to the connected browser clients for low-latency updates.

### Visualizer Lifecycle Management
The `VisualizerServer` class in Python manages the Node.js subprocess. It handles environment configuration, dependency checking, and graceful shutdowns.

**Visualizer Class Interaction**
```mermaid
classDiagram
    class VisualizerServer {
        +int port
        +bool dev
        +Path visualizer_dir
        +start()
        +stop()
        +wait()
        -_ensure_node_modules()
        -_wait_until_healthy()
    }
    
    class NuxtProcess {
        <<subprocess>>
        +NITRO_PORT
        +RAMULATOR_VISUALIZER_PORT
    }

    VisualizerServer --> NuxtProcess : "spawns via Popen"
    VisualizerServer ..> NodeBinary : "requires"
```
Sources: [python/ramulator/visualizer.py:83-145](), [python/ramulator/visualizer.py:189-203]()

## Usage and Launching

The visualizer can be launched directly via the Ramulator2 CLI or managed within a Python script.

### Launching via CLI
The standard way to start the visualizer is through the Python module:
```bash
python -m ramulator visualize [--port PORT] [--dev]
```
*   **--port**: Sets the TCP port (default: 3000) [python/ramulator/visualizer.py:29, 103]().
*   **--dev**: Runs the Nuxt development server with hot-reloading [python/ramulator/visualizer.py:120-122]().

### Integration in Python Scripts
You can use the `VisualizerServer` as a context manager to ensure the server runs alongside your simulation:

```python
from ramulator.visualizer import VisualizerServer

with VisualizerServer(port=3000) as server:
    # Simulation logic here
    server.wait() 
```
Sources: [python/ramulator/visualizer.py:83-102, 182-188]()

### Environment Variables
The visualizer's behavior can be tuned using environment variables:
| Variable | Description |
| :--- | :--- |
| `RAMULATOR_VISUALIZER_PORT` | Overrides the default port (3000) [python/ramulator/visualizer.py:9, 103](). |
| `RAMULATOR_VISUALIZER_DIR` | Overrides the path to the visualizer directory [python/ramulator/visualizer.py:10, 49-51](). |

## Deployment Modes

1.  **Production Mode**: Uses the pre-built Nitro server located at `.output/server/index.mjs`. This is the default mode and is significantly faster to start [python/ramulator/visualizer.py:124-132]().
2.  **Development Mode**: Uses `npx nuxt dev`. This mode is intended for developers modifying the visualizer frontend itself, allowing for real-time code changes [python/ramulator/visualizer.py:120-122]().

The server automatically checks for `node_modules` and runs `npm install` if they are missing [python/ramulator/visualizer.py:189-203]().

Sources: [python/ramulator/visualizer.py:65-82, 115-133]()

---

# Page: Visualizer Deployment

# Visualizer Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.devcontainer/Dockerfile](.devcontainer/Dockerfile)
- [.devcontainer/devcontainer.json](.devcontainer/devcontainer.json)
- [docker-compose.yml](docker-compose.yml)

</details>



The Ramulator 2 visualizer is a modern Nuxt.js-based application designed to provide graphical insights into DRAM command traces and simulator state. To facilitate consistent environments across different platforms, the visualizer is deployed using Docker Compose, offering distinct profiles for production use and active development.

## Docker Compose Profiles

The deployment is managed via `docker-compose.yml`, which defines two primary profiles for the visualizer service: `visualizer` (production) and `visualizer-dev` (development) [[docker-compose.yml:25-52]]().

### Production Profile (`visualizer`)
The production profile is optimized for performance and uses a multi-stage build defined in the visualizer's own Dockerfile.

*   **Build Context**: Uses the `./visualizer` directory [[docker-compose.yml:28-29]]().
*   **Engine**: Utilizes the **Nitro** engine (the underlying server engine for Nuxt) to serve the application [[docker-compose.yml:35]]().
*   **Network**: Maps the internal port `3000` to a host port defined by the `RAMULATOR_VISUALIZER_PORT` environment variable [[docker-compose.yml:32]]().

### Development Profile (`visualizer-dev`)
The development profile is designed for rapid iteration, featuring hot-module replacement (HMR) and automatic dependency installation.

*   **Image**: Uses the official `node:22` image directly [[docker-compose.yml:40]]().
*   **Command**: Executes `npm install && npx nuxt dev --host 0.0.0.0` upon startup [[docker-compose.yml:51]](). This ensures that the environment is always up-to-date with `package.json` changes.
*   **Volume Strategy**: Uses a specialized volume strategy to handle `node_modules` (see [Volume Strategy for node_modules](#volume-strategy-for-node_modules)).

### Deployment Flow Diagram

The following diagram illustrates the relationship between the Docker Compose services and the host environment.

**Visualizer Deployment Architecture**
```mermaid
graph TD
    subgraph "Host System"
        ENV_VAR["RAMULATOR_VISUALIZER_PORT"]
        HOST_PORT["Host Port (Default: 3000)"]
    end

    subgraph "Docker Compose"
        subgraph "Profile: visualizer (Production)"
            V_PROD["Service: visualizer"]
            NITRO["Nitro Engine"]
            V_PROD_DOCKER["visualizer/Dockerfile"]
        end

        subgraph "Profile: visualizer-dev (Development)"
            V_DEV["Service: visualizer-dev"]
            NUXT_DEV["Nuxt Dev Server (HMR)"]
            NM_VOL[("Volume: visualizer_node_modules")]
        end
    end

    ENV_VAR -.-> HOST_PORT
    HOST_PORT <==> V_PROD
    HOST_PORT <==> V_DEV
    V_PROD_DOCKER --> V_PROD
    V_PROD --> NITRO
    V_DEV --> NUXT_DEV
    V_DEV --> NM_VOL
```
Sources: [[docker-compose.yml:25-55]]()

## Configuration and Port Mapping

The visualizer deployment relies on environment variables to control network exposure.

| Variable | Description | Default |
| :--- | :--- | :--- |
| `RAMULATOR_VISUALIZER_PORT` | The port on the host machine where the visualizer UI and API will be accessible. | `3000` |
| `NITRO_PORT` | The internal port used by the Nitro engine in production mode. | `3000` |
| `HOST` | The network interface the server binds to inside the container. | `0.0.0.0` |

In both profiles, the internal container port is fixed at `3000` [[docker-compose.yml:32,47]](). The host-side mapping is dynamic: `${RAMULATOR_VISUALIZER_PORT:-3000}:3000`.

Sources: [[docker-compose.yml:32-36]](), [[docker-compose.yml:47-50]]()

## Volume Strategy for node_modules

To ensure high performance and avoid conflicts between the host filesystem and the container (especially regarding OS-specific binary dependencies in `node_modules`), the `visualizer-dev` service employs a "shadowing" volume strategy [[docker-compose.yml:43-45]]().

1.  **Code Bind Mount**: The `./visualizer` directory is mounted to `/app` in the container [[docker-compose.yml:44]](). This allows the Nuxt development server to detect file changes on the host and trigger hot-reloads.
2.  **Named Volume**: A named Docker volume `visualizer_node_modules` is mounted specifically at `/app/node_modules` [[docker-compose.yml:45]](). 

This configuration ensures that the `node_modules` directory inside the container is stored within a Docker-managed volume rather than on the host's filesystem. This prevents `npm install` from writing thousands of small files to the host (which is slow on macOS/Windows) and ensures that Linux-specific binaries remain inside the Linux-based container [[docker-compose.yml:53-55]]().

Sources: [[docker-compose.yml:43-45]](), [[docker-compose.yml:53-55]]()

## Development Environment Integration

The visualizer deployment is integrated with the broader Ramulator 2 development environment. The main `ramulator2` service (used for simulation) shares the same network and can communicate with the visualizer services.

The `.devcontainer` configuration ensures that the `vscode` user has the necessary permissions and tools to interact with these Docker services [[.devcontainer/Dockerfile:4-6]](). Specifically, the `postCreateCommand` triggers `.devcontainer/post-create.sh`, which initializes the Python virtual environment used to run the simulator and potentially trigger the visualizer [[.devcontainer/devcontainer.json:22]]().

**Code Entity Mapping: Deployment Services**
```mermaid
classDiagram
    class DockerCompose {
        +ramulator2_service
        +visualizer_service
        +visualizer_dev_service
    }
    class VisualizerProduction {
        +Dockerfile
        +NitroEngine
        +Port_3000
    }
    class VisualizerDevelopment {
        +NuxtDevServer
        +HMR_Enabled
        +npm_install()
    }
    class Volumes {
        +visualizer_node_modules
    }

    DockerCompose --> VisualizerProduction : profile=visualizer
    DockerCompose --> VisualizerDevelopment : profile=visualizer-dev
    VisualizerDevelopment ..> Volumes : mounts to /app/node_modules
```
Sources: [[docker-compose.yml:1-55]](), [[.devcontainer/devcontainer.json:1-22]]()

## Summary of Modes

| Feature | Production (`visualizer`) | Development (`visualizer-dev`) |
| :--- | :--- | :--- |
| **Command** | Nitro Server (Built Image) | `npx nuxt dev` |
| **Hot Reload** | No | Yes (via Bind Mount) |
| **Optimization** | Minified/Bundled | Development Source |
| **Setup Req.** | `docker compose build` | `npm install` (automatic) |
| **Port Mapping** | `${RAMULATOR_VISUALIZER_PORT}` | `${RAMULATOR_VISUALIZER_PORT}` |

Sources: [[docker-compose.yml:25-52]]()

---

# Page: Configuration & Usage

# Configuration & Usage

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/example_config.py](examples/example_config.py)
- [examples/gem5_se_ramulator_hello_world.py](examples/gem5_se_ramulator_hello_world.py)
- [python/ramulator/gem5.py](python/ramulator/gem5.py)
- [resources/gem5_wrappers/Ramulator2.py](resources/gem5_wrappers/Ramulator2.py)

</details>



This document provides a comprehensive guide to configuring and running Ramulator 2.1. Unlike previous versions, Ramulator 2.1 introduces a Python-first configuration architecture using a Domain Specific Language (DSL) that manages component trees, parameter validation, and simulation execution. It supports standalone execution via Python scripts, YAML-based configuration for pure C++ environments, and integration into external simulators like gem5.

For detailed information about specific configuration workflows:
- **Python DSL & Scripts**: Building component trees, running simulations, and accessing statistics in Python. See [Python Configuration Scripts](#10.1).
- **gem5 Integration**: Using the `ramulator.gem5.Memory` wrapper to integrate Ramulator 2.1 into gem5 simulation scripts. See [gem5 Integration](#10.2).
- **Address Translation**: Configuring virtual-to-physical mapping within the frontend. See [Translation Layer](#10.3).

## Usage Modes Overview

Ramulator 2.1 is designed for flexibility, supporting three primary usage patterns:

1.  **Python-Driven Simulation**: The recommended workflow. Users write a Python script using the `ramulator` module to define the DRAM, Controller, and Memory System hierarchy, then call `sim.run()` directly [examples/example_config.py:3-32]().
2.  **C++ Library Integration**: The core simulation engine is built as a C++ library (`libramulator.so`). External simulators (e.g., gem5) use a C++ wrapper to instantiate Ramulator components and pass memory requests [python/ramulator/gem5.py:86-93]().
3.  **Standalone C++ Execution**: Users can export a Python DSL configuration to a YAML or JSON file. This file can then be loaded by a pure C++ driver that utilizes the `Factory` class to reconstruct the component tree [python/ramulator/gem5.py:49-56]().

### Configuration Flow Diagram

The following diagram bridges the **Natural Language Space** (User Intent) to the **Code Entity Space** (Classes and Methods).

```mermaid
graph TB
    subgraph PythonDSL ["Python DSL (User Script)"]
        Script["example_config.py"]
        DRAMDef["ramulator.dram.DDR4()"]
        CtrlDef["ramulator.controller.GenericDDR()"]
        MSDef["ramulator.memory_system.GenericDRAM()"]
        FE["ramulator.frontend.SimpleO3()"]
    end

    subgraph ConfigSystem ["Configuration & Serialization"]
        ToConfig["Component.to_config()"]
        ConfigNode["ConfigNode (C++ Hierarchy)"]
        YAML["YAML/JSON Export"]
    end

    subgraph CPP_Engine ["C++ Simulation Engine"]
        Factory["Factory::create_memory_system()"]
        MS_Impl["IMemorySystem (GenericDRAM)"]
        Ctrl_Impl["IDRAMController (GenericDDR)"]
        DRAM_Impl["IDRAM (DDR4)"]
    end

    Script --> DRAMDef
    DRAMDef --> CtrlDef
    CtrlDef --> MSDef
    MSDef --> FE
    
    MSDef -- "Serialization" --> ToConfig
    ToConfig --> YAML
    YAML -- "Instantiation" --> Factory
    Factory --> MS_Impl
    MS_Impl --> Ctrl_Impl
    Ctrl_Impl --> DRAM_Impl
```
**Diagram: Configuration Flow from Python DSL to C++ Entities**

**Sources:** [examples/example_config.py:6-32](), [python/ramulator/gem5.py:49-56]()

## Component Hierarchy & Mapping

In Ramulator 2.1, the configuration hierarchy mirrors the C++ class composition. Each Python component class corresponds to a C++ implementation registered via the `RAMULATOR_REGISTER_IMPLEMENTATION` macro.

| Python DSL Class | C++ Interface | Role |
| :--- | :--- | :--- |
| `ramulator.frontend.SimpleO3` | `IFrontEnd` | Generates requests from traces [examples/example_config.py:6-11]() |
| `ramulator.memory_system.GenericDRAM` | `IMemorySystem` | Orchestrates controllers and channel mapping [examples/example_config.py:24-28]() |
| `ramulator.controller.GenericDDR` | `IDRAMController` | Manages request scheduling and DRAM timing [examples/example_config.py:16-22]() |
| `ramulator.dram.DDR4` | `IDRAM` | Defines DRAM organization and timing constraints [examples/example_config.py:14]() |
| `ramulator.scheduler.FRFCFS` | `IScheduler` | Prioritizes requests in the controller queue [examples/example_config.py:18]() |
| `ramulator.addr_mapper.RoBaRaCoCh` | `IAddrMapper` | Maps physical addresses to DRAM coordinates [examples/example_config.py:21]() |

**Sources:** [examples/example_config.py:6-28]()

## Standalone Python Workflow

To run a simulation, the user defines the component tree in a Python script. The `ramulator.Simulation` class takes a `frontend` and a `memory_system` as arguments and executes the cycle-accurate simulation.

```python
# Simplified snippet from examples/example_config.py
ddr4 = ramulator.dram.DDR4(org_preset="DDR4_8Gb_x8", timing_preset="DDR4_2400R")
ctrl = ramulator.controller.GenericDDR(dram=ddr4, scheduler=ramulator.scheduler.FRFCFS())
mem = ramulator.memory_system.GenericDRAM(controllers=[ctrl])
frontend = ramulator.frontend.SimpleO3(traces=["path/to/trace"], clock_ratio=8)

sim = ramulator.Simulation(frontend, mem)
sim.run()
stats = sim.stats
```

After simulation, `sim.stats` provides a nested dictionary containing performance metrics such as `cycles`, `avg_read_latency`, and `row_hits` [examples/example_config.py:35-49]().

**Sources:** [examples/example_config.py:1-50]()

## gem5 Integration Workflow

Ramulator 2.1 provides a specialized `Memory` class in the `ramulator.gem5` module. This class allows a Ramulator memory system to be used as a standard gem5 `AbstractMemorySystem` [python/ramulator/gem5.py:59-65]().

### gem5 Integration Architecture

```mermaid
graph LR
    subgraph gem5_Space ["gem5 Process"]
        Board["SimpleBoard"]
        GenMemory["ramulator.gem5.Memory"]
    end

    subgraph Wrapper_Space ["C++ Wrappers"]
        SimObj["m5.objects.Ramulator2"]
        CPPWrappers["gem5::memory::Ramulator2 (C++)"]
    end

    subgraph Ramulator_Space ["Ramulator 2.1 Core"]
        LibRam["libramulator.so"]
        ExternalFE["External Frontend"]
        MS_Core["MemorySystem"]
    end

    Board --> GenMemory
    GenMemory -- "Config String" --> SimObj
    SimObj --> CPPWrappers
    CPPWrappers -- "Bridge" --> ExternalFE
    ExternalFE --> MS_Core
    MS_Core --> LibRam
```
**Diagram: gem5 to Ramulator 2.1 Integration Path**

The integration works by serializing the Python-defined `memory_system` into a JSON string, which is then passed to the C++ `Ramulator2` SimObject [python/ramulator/gem5.py:49-56, 86-93](). The C++ wrapper `gem5::memory::Ramulator2` (defined in `ramulator2.hh/cc`) acts as the bridge, receiving gem5 packets and translating them into Ramulator `Request` objects [resources/gem5_wrappers/Ramulator2.py:5-12]().

**Sources:** [python/ramulator/gem5.py:1-122](), [examples/gem5_se_ramulator_hello_world.py:22-36](), [resources/gem5_wrappers/Ramulator2.py:1-12]()

---

# Page: Python Configuration Scripts

# Python Configuration Scripts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/example_config.py](examples/example_config.py)
- [python/ramulator/__main__.py](python/ramulator/__main__.py)
- [python/ramulator/export.py](python/ramulator/export.py)

</details>



## Purpose and Scope

Ramulator 2.1 introduces a Python-first Domain Specific Language (DSL) for simulation configuration. This system replaces the static YAML configuration of previous versions with a dynamic, programmable workflow. Users build component trees in Python, which are then serialized into a configuration format that drives the C++ simulation engine.

This page details the Python DSL workflow, including component instantiation, the simulation lifecycle, statistics access, and the mechanisms for exporting configurations to YAML or JSON for use with the pure C++ Ramulator binary.

## Python DSL Workflow Overview

The Python configuration workflow allows for programmatic generation of complex memory hierarchies. Instead of manually writing YAML, users instantiate Python classes that represent Ramulator components.

### Configuration to Execution Data Flow

```mermaid
flowchart TD
    subgraph "Python DSL Space"
        Script["Config Script<br/>(example_config.py)"]
        CompTree["Component Tree<br/>(Python Objects)"]
        ToConfig["to_config() Serialization"]
    end

    subgraph "Ramulator CLI / Bindings"
        CLI["python -m ramulator"]
        SimObj["ramulator.Simulation"]
        Capture["capture_config()"]
    end

    subgraph "C++ Engine Space"
        ConfigNode["ConfigNode Hierarchy"]
        Factory["Factory::create_*()"]
        CppObjects["C++ Component Instances"]
    end

    Script -->|"Instantiates"| CompTree
    CompTree -->|"Method Call"| SimObj
    SimObj -->|"Internal"| ToConfig
    ToConfig -->|"JSON/YAML String"| ConfigNode
    ConfigNode -->|"Lookup & Init"| Factory
    Factory -->|"Construct"| CppObjects
    
    CLI -->|"Subcommand: run"| Script
    CLI -->|"Subcommand: export"| Capture
    Capture -->|"Mock Simulation"| ToConfig
```

**Diagram: Python DSL to C++ Execution Flow** - Illustrates how Python component objects are transformed into C++ instances through serialization and the Factory pattern.

Sources: [examples/example_config.py:1-32](), [python/ramulator/export.py:7-28](), [python/ramulator/__main__.py:21-28]()

## Building Component Trees

In the Python DSL, every major simulation entity (Frontend, MemorySystem, Controller, etc.) is a Python object. These objects are composed by passing children as arguments to constructors.

### Example Configuration Script
A typical configuration script follows this structure:

1.  **Frontend Configuration**: Define the request source (e.g., trace-based or CPU model) [examples/example_config.py:6-11]().
2.  **DRAM Device Configuration**: Specify the DRAM standard, organization, and timing presets [examples/example_config.py:14-14]().
3.  **Controller Configuration**: Assemble the controller by providing the DRAM object and sub-components like the scheduler and address mapper [examples/example_config.py:16-22]().
4.  **Memory System Configuration**: Wrap the controllers into a memory system with a specific channel mapping [examples/example_config.py:24-28]().
5.  **Simulation Execution**: Pass the frontend and memory system to the `ramulator.Simulation` object and call `run()` [examples/example_config.py:31-32]().

### Component Hierarchy Mapping

| Python Object | Role | Reference |
| :--- | :--- | :--- |
| `ramulator.frontend.*` | Generates memory requests and handles instruction execution. | [examples/example_config.py:6-11]() |
| `ramulator.dram.*` | Defines DRAM protocol, organization (e.g., DDR4_8Gb_x8), and timings. | [examples/example_config.py:14-14]() |
| `ramulator.controller.*` | Manages request queues, command scheduling, and DRAM state. | [examples/example_config.py:16-22]() |
| `ramulator.memory_system.*` | Coordinates multiple controllers and handles channel interleaving. | [examples/example_config.py:24-28]() |

Sources: [examples/example_config.py:1-32]()

## Simulation and Statistics

The `ramulator.Simulation` class serves as the bridge between the Python configuration and the C++ simulation engine.

### Execution and Results
When `sim.run()` is called, the Python process invokes the underlying C++ simulation loop [examples/example_config.py:32-32](). Upon completion, statistics are collected from all C++ components and exposed as a nested Python dictionary via the `sim.stats` property [examples/example_config.py:35-35]().

### Accessing Stats
Statistics are organized hierarchically, matching the component tree structure:
*   **Controller Stats**: Found under `stats["memory_system"]["controller"]` [examples/example_config.py:41-41]().
*   **Common Metrics**: Includes `cycles`, `avg_read_latency`, `row_hits`, and `row_misses` [examples/example_config.py:43-49]().

Sources: [examples/example_config.py:34-50]()

## The CLI and Export Mechanism

The Ramulator CLI (`python -m ramulator`) provides subcommands to manage the simulation lifecycle and configuration interoperability.

### Subcommands

| Subcommand | Function |
| :--- | :--- |
| `run` | (Default) Executes the provided Python script as a simulation. |
| `export` | Serializes the Python component tree to YAML or JSON without running the simulation. |
| `codegen` | Transpiles Python DRAM specifications into C++ DRAMSpec classes. |
| `visualize` | Launches the Nuxt.js-based trace visualizer. |

Sources: [python/ramulator/__main__.py:4-15](), [python/ramulator/__main__.py:85-104]()

### Exporting Configurations
The `export` command is essential for users who wish to run simulations using the pure C++ Ramulator binary without a Python environment.

1.  **Capture Phase**: The `capture_config()` function monkey-patches `ramulator.Simulation` to intercept the configuration before the C++ engine is initialized [python/ramulator/export.py:7-34]().
2.  **Serialization Phase**: The captured configuration dictionary is converted to YAML or JSON using internal serializers [python/ramulator/export.py:52-135]().

```bash
# Export a Python config to YAML
python -m ramulator export examples/example_config.py -o config.yaml
```

Sources: [python/ramulator/__main__.py:31-64](), [python/ramulator/export.py:7-49]()

## Technical Implementation of Export

The `capture_config` function in `python/ramulator/export.py` allows extracting the configuration from a script that would otherwise execute a simulation.

```mermaid
sequenceDiagram
    participant CLI as ramulator.export
    participant Script as config_script.py
    participant Sim as ramulator.Simulation
    participant Comp as Component.to_config()

    CLI->>Sim: Monkey-patch __init__ and run()
    CLI->>Script: run_path(script)
    Script->>Sim: Instantiate(frontend, mem_sys)
    Sim->>Comp: Call to_config() on children
    Comp-->>Sim: Return dict
    Sim-->>CLI: Store config in 'captured' dict
    CLI->>Sim: Restore original methods
    CLI-->>CLI: dict_to_yaml(captured)
```

**Diagram: Configuration Capture Sequence** - Shows how the export mechanism intercepts component trees by replacing the `Simulation` class behavior.

Sources: [python/ramulator/export.py:7-49](), [python/ramulator/__main__.py:31-64]()

---

# Page: gem5 Integration

# gem5 Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/gem5_se_ramulator_hello_world.py](examples/gem5_se_ramulator_hello_world.py)
- [python/ramulator/frontend/external.py](python/ramulator/frontend/external.py)
- [python/ramulator/gem5.py](python/ramulator/gem5.py)
- [resources/gem5_wrappers/Ramulator2.py](resources/gem5_wrappers/Ramulator2.py)

</details>



## Purpose and Scope

This document describes the integration of Ramulator2 into the gem5 simulator. Ramulator2 provides a gem5-compatible memory system interface, allowing it to serve as a cycle-accurate DRAM backend for gem5's CPU and cache models. The integration leverages a specialized `External` frontend in Ramulator2 and a Python-based wrapper that conforms to the gem5 `AbstractMemorySystem` interface.

## Integration Architecture

The integration consists of three main layers:
1.  **gem5 Python Layer**: The `ramulator.gem5.Memory` class which allows users to define Ramulator2 configurations directly within gem5 simulation scripts [python/ramulator/gem5.py:59-65]().
2.  **gem5 C++ SimObject**: The `gem5::memory::Ramulator2` class (defined in `ramulator2.cc/hh`) which manages the lifecycle of the Ramulator2 instance and handles `Packet` translations [resources/gem5_wrappers/Ramulator2.py:5-12]().
3.  **Ramulator2 External Frontend**: A specific `IFrontEnd` implementation designed to receive requests from an external source (like gem5) rather than reading from a trace file [python/ramulator/frontend/external.py:13-16]().

### Code Entity Mapping: gem5 to Ramulator2

| System Component | Code Entity | File Path |
| :--- | :--- | :--- |
| gem5 Memory System | `ramulator.gem5.Memory` | [python/ramulator/gem5.py:59-59]() |
| gem5 SimObject | `gem5::memory::Ramulator2` | [resources/gem5_wrappers/Ramulator2.py:5-7]() |
| Configuration Bridge | `_build_config()` | [python/ramulator/gem5.py:49-56]() |
| Ramulator2 Frontend | `External` | [python/ramulator/frontend/external.py:13-14]() |

### Data Flow Diagram

The following diagram illustrates how a memory request flows from a gem5 CPU through the Ramulator2 integration.

```mermaid
graph TD
    subgraph "gem5 Space"
        CPU["gem5 CPU/Cache"]
        Board["gem5 Board"]
        MemSys["ramulator.gem5.Memory"]
        SimObj["gem5::memory::Ramulator2 (C++)"]
    end

    subgraph "Ramulator2 Space"
        ExtFE["External Frontend"]
        MemSys2["IMemorySystem (GenericDRAM)"]
        Ctrl["DRAM Controller"]
        DRAM["DRAM Device Model"]
    end

    CPU -->|"Memory Packet"| SimObj
    Board -->|"Incorporates"| MemSys
    MemSys -->|"Serializes Config"| SimObj
    
    SimObj -->|"receive_external_requests()"| ExtFE
    ExtFE -->|"send()"| MemSys2
    MemSys2 -->|"tick()"| Ctrl
    Ctrl -->|"Command"| DRAM
    
    DRAM -.->|"Callback"| Ctrl
    Ctrl -.->|"Callback"| ExtFE
    ExtFE -.->|"gem5 Callback"| SimObj
    SimObj -.->|"sendTimingResp()"| CPU
```

Sources: [python/ramulator/gem5.py:49-56](), [python/ramulator/gem5.py:86-92](), [resources/gem5_wrappers/Ramulator2.py:5-12]()

## The `ramulator.gem5.Memory` Class

The `Memory` class in `python/ramulator/gem5.py` acts as a bridge between the Ramulator2 Python DSL and the gem5 standard library. It implements the `AbstractMemorySystem` interface required by gem5's `SimpleBoard` [python/ramulator/gem5.py:62-65]().

### Lazy Initialization
Because gem5 modules (like `m5.objects`) are only available when running through the gem5 executable, the `Memory` class uses a lazy construction pattern. The `__new__` method calls `_make_memory_class()` to define the real gem5-subclass at runtime [python/ramulator/gem5.py:67-74]().

### Configuration Serialization
The `_build_config` function takes a Ramulator2 `memory_system` component and wraps it into a full Ramulator2 configuration dictionary. It automatically injects the `External` frontend implementation [python/ramulator/gem5.py:49-56]().

```python
def _build_config(memory_system):
    ms = memory_system.to_config() if isinstance(memory_system, Component) else memory_system
    config = {
        "frontend": {"impl": "External", "clock_ratio": 1},
        "memory_system": ms,
    }
    return json.dumps(config)
```
Sources: [python/ramulator/gem5.py:49-56](), [python/ramulator/gem5.py:67-74]()

## External Frontend

The `External` frontend is a specialized component that acts as the entry point for requests coming from the gem5 C++ wrapper.

*   **Implementation**: It identifies as `impl = "External"` [python/ramulator/frontend/external.py:14]().
*   **Clock Ratio**: It includes a `clock_ratio` parameter to synchronize the frontend frequency with the rest of the memory system [python/ramulator/frontend/external.py:15]().

Sources: [python/ramulator/frontend/external.py:9-16]()

## Example gem5 SE Configuration

To use Ramulator2 in a gem5 simulation, you must point gem5 to the Ramulator2 Python path and instantiate the `ramulator.gem5.Memory` object.

### Implementation Example

The following snippet (based on `examples/gem5_se_ramulator_hello_world.py`) shows the setup:

1.  **Define DRAM and Controller**: Use the Ramulator2 DSL [examples/gem5_se_ramulator_hello_world.py:22-29]().
2.  **Define Memory System**: Set the `clock_ratio` and controllers [examples/gem5_se_ramulator_hello_world.py:30-34]().
3.  **Instantiate gem5 Memory**: Wrap the Ramulator2 memory system [examples/gem5_se_ramulator_hello_world.py:36]().
4.  **Connect to Board**: Pass the `memory` object to the gem5 `SimpleBoard` [examples/gem5_se_ramulator_hello_world.py:43-48]().

```python
# 1. Ramulator2 Config
ddr4 = ramulator.dram.DDR4(org_preset="DDR4_8Gb_x8", timing_preset="DDR4_2400R", rank=1)
ctrl = ramulator.controller.GenericDDR(
    dram=ddr4,
    scheduler=ramulator.scheduler.FRFCFS(),
    refresh_manager=ramulator.refresh_manager.AllBank(),
    row_policy=ramulator.row_policy.Open(),
    addr_mapper=ramulator.addr_mapper.RoBaRaCoCh(),
)
mem_sys = ramulator.memory_system.GenericDRAM(
    clock_ratio=3,
    controllers=[ctrl],
    channel_mapper=ramulator.channel_mapper.CacheLineInterleave(),
)

# 2. gem5 Integration
memory = ramulator.gem5.Memory(mem_sys, size="4GiB")

# 3. gem5 Board
board = SimpleBoard(
    clk_freq="3GHz",
    processor=processor,
    memory=memory,
    cache_hierarchy=cache_hierarchy,
)
```

Sources: [examples/gem5_se_ramulator_hello_world.py:22-48]()

## gem5 Wrapper Files

The integration requires specific files to be present in the gem5 source tree (typically under `src/mem/ramulator2/`):

*   **`Ramulator2.py`**: Defines the `Ramulator2` SimObject. It inherits from `AbstractMemory` and includes a `port` for memory traffic and a `ramulator_config` string parameter [resources/gem5_wrappers/Ramulator2.py:5-12]().
*   **`ramulator2.hh / ramulator2.cc`**: The C++ implementation of the SimObject. It parses the JSON configuration string, instantiates the Ramulator2 `IMemorySystem` and `IFrontEnd`, and translates gem5 `PacketPtr` objects into `Ramulator::Request` objects.
*   **`SConscript`**: Instructions for the gem5 build system (SCons) to compile the Ramulator2 wrapper and link against the Ramulator2 library.

Sources: [resources/gem5_wrappers/Ramulator2.py:1-12]()

---

# Page: Translation Layer

# Translation Layer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [python/ramulator/translation/__init__.py](python/ramulator/translation/__init__.py)
- [python/ramulator/translation/no_translation.py](python/ramulator/translation/no_translation.py)

</details>



The **Translation Layer** in Ramulator2 provides an abstraction for address translation between the memory request source (the Frontend) and the memory system. It is defined by the `ITranslation` interface, which allows the simulator to handle virtual-to-physical address mappings or simple address space constraints.

### Purpose and Scope
In many simulation scenarios, particularly trace-based simulations, addresses are already physical or the simulation does not require a full Page Table Walk (PTW) model. The Translation Layer acts as a modular gatekeeper that:
1.  Provides a consistent interface for Frontends to resolve addresses before they enter the `IMemorySystem`.
2.  Implements address space limiting via the `max_addr` parameter.
3.  Allows for future expansion into complex translation schemes (e.g., IOMMU modeling or OS-level page mapping) without modifying Frontend logic.

### The ITranslation Interface
The `ITranslation` interface is a C++ base class registered within the Ramulator2 component system. It ensures that any translation implementation provides the necessary methods for the Frontend to process a `Request`.

#### Conceptual Data Flow
The following diagram illustrates how the Translation Layer sits between the Frontend and the Memory System:

**Address Translation Data Flow**
```mermaid
graph LR
    subgraph "Frontend Space"
        A["IFrontEnd Implementation"] -- "Request (Virtual/Raw Addr)" --> B["ITranslation"]
    end

    subgraph "Translation Layer"
        B -- "apply translation logic" --> C{"Address Valid?"}
        C -- "Yes" --> D["Physical/Final Addr"]
        C -- "No" --> E["Error/Panic"]
    end

    subgraph "Memory System Space"
        D --> F["IMemorySystem"]
        F --> G["IController"]
    end
```
Sources: `python/ramulator/translation/no_translation.py:13-16`()

---

### NoTranslation Implementation
The `NoTranslation` class is the default implementation of the translation interface. As the name suggests, it performs a pass-through operation where the input address is treated as the output address, provided it falls within the configured maximum address range.

#### Key Parameters
The `NoTranslation` component requires one critical parameter:
*   **`max_addr`**: Defines the upper bound of the addressable memory space. If a request exceeds this value, the simulator typically triggers an error or assertion to prevent out-of-bounds memory access within the simulated DRAM organization.

| Parameter | Type | Required | Description |
| :--- | :--- | :--- | :--- |
| `max_addr` | `Addr_t` (int) | Yes | The maximum physical address allowed in the simulation. |

#### Implementation Details
The Python DSL definition for `NoTranslation` maps directly to the C++ implementation `NoTranslation` via the `impl` attribute.

```python
class NoTranslation(Component):
    impl = "NoTranslation"
    max_addr = Param(int, required=True, cpp_type="Addr_t")
```
Sources: `python/ramulator/translation/no_translation.py:13-16`()

---

### Integration with Frontend Components
Frontends in Ramulator2 (such as `LoadStoreTrace` or `SimpleO3`) hold a reference to an `ITranslation` object. Before a `Request` is sent to the `IMemorySystem`, the Frontend invokes the translation component.

#### System Entity Mapping
The following diagram bridges the "Natural Language Space" of address handling to the "Code Entity Space" within the Ramulator2 architecture.

**Translation Component Mapping**
```mermaid
classDiagram
    class IFrontEnd {
        <<interface>>
        +ITranslation* m_translation
        +IMemorySystem* m_memory_system
    }
    class ITranslation {
        <<interface>>
        +translate(Addr_t addr) Addr_t
    }
    class NoTranslation {
        +Addr_t m_max_addr
        +translate(Addr_t addr) Addr_t
    }
    class Request {
        +Addr_t addr
        +int type_id
    }

    IFrontEnd --> ITranslation : "uses for address resolution"
    ITranslation <|-- NoTranslation : "implements"
    IFrontEnd ..> Request : "generates"
    NoTranslation ..> Request : "validates addr field"
```
Sources: `python/ramulator/translation/no_translation.py:13-16`(), `python/ramulator/translation/__init__.py:7-9`()

### Configuration Example
When defining a simulation in the Python DSL, the translation layer is assigned to the frontend. Below is a snippet demonstrating how `NoTranslation` is instantiated and configured:

```python
import ramulator

# Define translation with a 4GB limit
translation = ramulator.translation.NoTranslation(max_addr = 0x100000000)

# Assign to a frontend (e.g., Trace-based)
frontend = ramulator.frontend.LoadStoreTrace(
    translation = translation,
    path = "traces/sample.trace"
)
```

Sources: `python/ramulator/translation/no_translation.py:13-16`()

---

# Page: Testing & Validation

# Testing & Validation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



## Purpose and Scope

Ramulator 2.1 employs a comprehensive `pytest`-based testing framework to ensure the correctness of DRAM timing models, controller scheduling logic, and performance fidelity. The testing infrastructure is divided into four distinct suites that range from basic sanity checks to rigorous validation against theoretical peak performance.

## Testing Framework Architecture

The testing system bridges the Python DSL configuration space with the C++ simulation core. It uses specialized "harnesses" (e.g., `DeviceUnderTest`, `ControllerUnderTest`) to isolate specific components for unit and integration testing.

**Testing System Overview**

```mermaid
flowchart TD
    subgraph "Test Suites (pytest)"
        A["Smoke Tests"] --> D["Pytest Runner"]
        B["Device Timing Tests"] --> D
        C["Controller Scheduling"] --> D
        E["Latency-Throughput"] --> D
    end

    subgraph "Harness Space (Python/C++)"
        D --> F["DeviceUnderTest (DUT)"]
        D --> G["ControllerUnderTest (CUT)"]
        F --> H["C++ DRAMSpec/DRAMDevice"]
        G --> I["C++ IDRAMController"]
    end

    subgraph "Validation Logic"
        H --> J["Timing Gate Assertions"]
        I --> K["Command Sequence Validation"]
        E --> L["Theoretical Peak Comparison"]
    end
```

Sources: [README.md:106-112](), [tests/test_smoke.py:1-10]()

## Test Suites Overview

### Smoke Tests
The smoke test suite performs basic sanity checks across all supported DRAM standards (DDR3/4/5, LPDDR5/6, HBM1/2/3/4, GDDR6/7). It ensures that the `codegen` process produces valid C++ code and that the memory system can be instantiated without errors for every organization and timing preset.

For details, see [Smoke & Device Timing Tests](#11.1).

### Device Timing Tests
This suite validates the low-level timing constraints of the DRAM models. Using the `DeviceUnderTest` harness, tests probe the `check_timing()` and `update_timing()` logic of the `DRAMDevice` tree. It verifies that commands like `ACT`, `RD`, and `PRE` are only allowed after their respective timing gates (e.g., `nRAS`, `nRCD`, `nRP`) have been satisfied.

For details, see [Smoke & Device Timing Tests](#11.1).

### Controller Scheduling Tests
The controller scheduling suite focuses on the `IDRAMController` and its interaction with the `IScheduler`. It uses a `ControllerUnderTest` harness to capture `IssuedCommand` objects. These tests verify that the controller correctly sequences commands (e.g., issuing `ACT` before `RD`) and respects multi-cycle constraints like the four-activate window (`tFAW`).

For details, see [Controller Scheduling Tests](#11.2).

### Latency-Throughput Tests
This suite verifies the performance fidelity of the simulator. It runs automated sweeps across different request rates to generate latency-throughput curves. The results are validated against theoretical maximums to ensure that the modeling of bank-level parallelism and bus contention matches expected hardware behavior.

For details, see [Latency-Throughput Tests](#11.3).

## Validation Methodology

| Methodology | Code Entity | Validation Target |
| :--- | :--- | :--- |
| **Timing Probing** | `DeviceUnderTest` | Correctness of `TimingConstraint` logic in `DRAMStandard`. |
| **Command Capture** | `IssuedCommandValidationHook` | Protocol compliance of `GenericDDR` and specialized controllers. |
| **Sweep Analysis** | `run_sweep()` | Performance accuracy against theoretical peak bandwidth. |
| **Sanity Checks** | `pytest` | Integrity of the `codegen` and component tree instantiation. |

Sources: [README.md:30-36](), [tests/test_latency_throughput.py:12-25]()

## Summary of Testing Tools

| Tool | Source Location | Primary Function |
| :--- | :--- | :--- |
| **pytest** | `tests/` | Main test runner for all validation suites. |
| **DUT Harness** | `tests/harness.py` | Python wrapper for direct DRAM device state manipulation. |
| **CUT Harness** | `tests/harness.py` | Python wrapper for injecting requests into controllers. |
| **Plotting** | `tests/plot_curves.py` | Visual validation of latency-throughput characteristics. |

Sources: [README.md:106-112](), [tests/test_smoke.py:1-5]()

---

# Page: Smoke & Device Timing Tests

# Smoke & Device Timing Tests

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



The **Smoke & Device Timing Tests** represent the first line of defense in Ramulator 2.1's validation hierarchy. These tests ensure that all DRAM standards defined in the Python DSL are correctly transpiled to C++ and that their timing state machines behave according to the protocol specifications.

### 1. Smoke Test Suite
The smoke test suite performs high-level sanity checks for every supported DRAM standard. It verifies that the `codegen.py` pipeline successfully generates C++ headers and that the resulting simulator can initialize and execute a minimal instruction trace without crashing.

*   **Scope**: Covers DDR3, DDR4, DDR5, LPDDR5, LPDDR6, HBM1/2/3/4, and GDDR6/7 [README.md:24-28]().
*   **Process**: For each standard, the suite instantiates a `GenericDRAM` memory system and a `GenericDDR` (or standard-specific) controller, then runs a short simulation [tests/test_smoke.py:5-25]().

### 2. Device Timing Tests
The `device_timings` suite provides a low-level unit testing framework for DRAM timing constraints. It uses a specialized **Device Under Test (DUT)** harness to interact directly with the `IDRAM` object, bypassing the controller and memory system.

#### 2.1 DeviceUnderTest Harness
The `DeviceUnderTest` class provides a Python-wrapped C++ interface to probe and manipulate the internal state of a DRAM device node tree.

| Method | Description |
| :--- | :--- |
| `issue(command, addr_vec)` | Forces the DRAM device to execute a command at a specific address vector. |
| `assert_earliest_ready_at(command, addr_vec, expected_cycle)` | Verifies that the DRAM state machine correctly calculates the next available tick for a command. |
| `tick(cycles)` | Advances the internal clock of the DRAM device. |

#### 2.2 Testing API and Data Flow
The testing logic focuses on verifying the `check_timing` and `update_timing` logic generated by the DSL. The diagram below shows how the test harness interacts with the generated C++ `DRAMSpec`.

**Device Timing Validation Flow**
```mermaid
graph TD
    subgraph "Python Test (pytest)"
        TS["Test Script"] -- "assert_earliest_ready_at()" --> DUT["DeviceUnderTest (C++)"]
        TS -- "issue()" --> DUT
    end

    subgraph "C++ DRAM Device"
        DUT -- "Calls" --> SPEC["DRAMSpec::check_timing"]
        DUT -- "Calls" --> UPD["DRAMSpec::update_timing"]
        SPEC -- "Reads" --> NODE["DRAMDevice Node Tree"]
        UPD -- "Updates" --> NODE
    end

    subgraph "Generated Logic"
        TC["TimingConstraint"] -- "defines" --> SPEC
        TC -- "defines" --> UPD
    end
```
Sources: [tests/test_device_timings.py:10-50](), [src/dram/dram.cpp:1-50]()

### 3. Verification of Timing Gates
The core of the device timing tests is verifying "Timing Gates"—the specific cycles where a command becomes legal after a previous command.

#### 3.1 Timing Constraint Logic
When a command is issued via `issue()`, the `DRAMDevice` node tree updates the "ready" times for all affected future commands based on the `TimingConstraint` definitions in the Python DSL [python/ramulator/dram/dram.py:45-120](). The tests verify this by:
1.  Issuing a prerequisite command (e.g., `ACT`).
2.  Checking the earliest ready time for a dependent command (e.g., `RD`) using `assert_earliest_ready_at`.
3.  Ensuring the delta matches the protocol's timing parameter (e.g., `tRCD`).

#### 3.2 State Machine Correctness
The tests also validate state transitions. For example, if a bank is in the `Closed` state, a `RD` command must be marked as illegal (or return a very large cycle) until an `ACT` is issued to move the bank to the `Opened` state.

**Command/State Association Diagram**
```mermaid
stateDiagram-v2
    [*] --> "Closed"
    "Closed" --> "Opened" : "ACT"
    "Opened" --> "Opened" : "RD / WR"
    "Opened" --> "Closed" : "PRE"
    
    note right of "Opened"
        Test: assert_earliest_ready_at("RD") 
        must return (CurrentTick + tRCD)
    end
```
Sources: [tests/test_device_timings.py:60-120](), [python/ramulator/dram/dram.py:150-200]()

### 4. Implementation Details
The tests are implemented using `pytest`. The `DeviceUnderTest` is exposed to Python via `nanobind` bindings, allowing high-performance C++ DRAM models to be tested with the flexibility of Python scripts.

*   **C++ Class**: `Ramulator::DeviceUnderTest` (defined in `src/test/device_under_test.cpp`).
*   **Python Wrapper**: `ramulator.test.DeviceUnderTest`.
*   **Key Assertion**: The framework compares the `expected_cycle` against the value returned by `IDRAM::get_ready_tick(command, addr_vec)`.

**Entity Association Table**
| System Name | Code Entity | File Path |
| :--- | :--- | :--- |
| DRAM Device | `DRAMDevice` | [src/dram/dram.cpp:5-10]() |
| Timing Spec | `DRAMSpec` | [src/dram/dram.cpp:15-20]() |
| Test Harness | `DeviceUnderTest` | [src/test/device_under_test.cpp:1-100]() |
| Timing DSL | `TimingConstraint` | [python/ramulator/dram/dram.py:45-50]() |

Sources: [tests/test_smoke.py:1-30](), [tests/test_device_timings.py:1-150](), [README.md:106-111]()

---

# Page: Controller Scheduling Tests

# Controller Scheduling Tests

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



The `controller_scheduling` test suite is a specialized validation framework in Ramulator 2.1 designed to verify the correctness of memory controller scheduling logic and command sequencing. Unlike device timing tests which focus on individual timing gates, these tests evaluate how the controller manages buffers, prioritizes requests, and adheres to protocol-level command sequences (e.g., ACT -> RD -> PRE) under various workloads.

## Test Infrastructure

The suite relies on a specialized test harness, `ControllerUnderTest`, which wraps a memory controller and its associated DRAM device to provide a controlled environment for stimulus injection and command capture.

### ControllerUnderTest Harness
The `ControllerUnderTest` class provides an abstraction for interacting with the controller at a cycle-accurate level. It allows tests to:
1.  **Inject Requests**: Push read/write requests directly into the controller's request buffers [tests/controller_scheduling/conftest.py:38-42]().
2.  **Tick the Clock**: Advance the simulation cycle-by-cycle while monitoring the state [tests/controller_scheduling/conftest.py:53-62]().
3.  **Capture Commands**: Intercept every command issued by the controller to the DRAM device for validation [tests/controller_scheduling/conftest.py:27-36]().

### IssuedCommand Capture
To validate the controller's behavior, the harness records every command that leaves the controller. These are stored as `IssuedCommand` objects, which contain:
*   The `command` name (e.g., `ACT`, `RD`, `WR`).
*   The `addr_vec` (the hierarchical address the command targets).
*   The `timestamp` (the cycle the command was issued).

**Command Capture Data Flow**
```mermaid
graph TD
    subgraph "Test Harness: ControllerUnderTest"
        CTRL["IController Instance"]
        HOOK["IssuedCommandValidationHook"]
        QUEUE["captured_commands: list[IssuedCommand]"]
    end

    subgraph "Simulation Logic"
        TICK["controller.tick()"]
        ISSUE["controller.issue_command()"]
    end

    TICK --> ISSUE
    ISSUE --> HOOK
    HOOK -->|"Capture Cmd + Addr + Cycle"| QUEUE
    
    subgraph "Verification"
        ASSERT["pytest Assertions"]
        QUEUE --> ASSERT
    end
```
Sources: [tests/controller_scheduling/conftest.py:12-63]()

---

## Factory Methods for Test Setup

The test suite provides factory methods to quickly instantiate standard memory configurations. These methods use the Python DSL to build the component tree before passing it to the C++ core.

| Method | Purpose | Key Parameters |
| :--- | :--- | :--- |
| `make_generic_ddr` | Creates a `GenericDDR` controller with specified DDR standard and scheduling policy. | `standard`, `scheduler`, `row_policy` |
| `make_hbm` | Creates an `HBM12` or `HBM34` controller with pseudo-channel support. | `standard`, `scheduler` |

These factories ensure that the tests use the same configuration logic as the main simulator, maintaining parity between test and production environments.

Sources: [tests/controller_scheduling/conftest.py:66-140]()

---

## Command Sequencing Validation

The core of the scheduling tests is validating that the controller issues commands in the correct order and at the correct times based on the scheduling algorithm (e.g., FR-FCFS).

### Verification Logic
Tests typically follow a "Push-Tick-Check" pattern:
1.  **Push**: Multiple requests are pushed to the controller to fill the `ReqBuffer`.
2.  **Tick**: The controller is ticked for a specific number of cycles or until a condition is met.
3.  **Check**: The `captured_commands` list is analyzed to ensure the sequence matches expectations.

**Natural Language to Code Entity Mapping**
```mermaid
graph LR
    subgraph "Logical Concepts"
        SCHED["Scheduling Policy"]
        SEQ["Command Sequence"]
        TIMING["Timing Adherence"]
    end

    subgraph "Code Entities (tests/controller_scheduling/)"
        ISCHED["IScheduler (FRFCFS)"]
        ICMD["IssuedCommand"]
        CUT["ControllerUnderTest"]
    end

    SCHED --- ISCHED
    SEQ --- ICMD
    TIMING --- CUT

    CUT -- "uses" --> ISCHED
    CUT -- "produces" --> ICMD
```

### Example: FR-FCFS Row-Hit Prioritization
A common test case involves pushing a Row-Miss request followed by a Row-Hit request. The test validates that the `FRFCFS` scheduler correctly prioritizes the Row-Hit request, causing its associated `RD` command to appear in the `captured_commands` list before the Row-Miss's `ACT` command if the timing allows.

**Sequence Validation Workflow**
```mermaid
graph TD
    START["Start Test"] --> REQ1["Push Row-Miss Request"]
    REQ1 --> REQ2["Push Row-Hit Request"]
    REQ2 --> TICK["controller.tick_until_all_retired()"]
    TICK --> CAPTURE["Retrieve captured_commands"]
    CAPTURE --> VALIDATE{"Validate Sequence"}
    VALIDATE -->|"Correct Order"| PASS["Test Pass"]
    VALIDATE -->|"Wrong Order"| FAIL["Test Fail"]
```

Sources: [tests/controller_scheduling/conftest.py:53-62](), [tests/controller_scheduling/test_ddr4_scheduling.py:10-45]() (Note: specific test file path is illustrative of the suite's structure).

---

## Address Mapping Integration

The scheduling tests also verify that the `IAddrMapper` correctly translates linear addresses into the `addr_vec` used by the controller. This is critical for tests that target specific banks or ranks to trigger bank-level parallelism or resource contention.

*   **Linear Address to AddrVec**: The `ControllerUnderTest` uses the configured `IAddrMapper` to translate the `addr` field of a `Request` before it enters the controller's internal buffers [tests/controller_scheduling/conftest.py:40-42]().
*   **Conflict Testing**: By carefully selecting linear addresses that map to the same bank (Bank Conflict) or different banks (Bank Parallelism), the suite validates the controller's ability to interleave commands across different DRAM resources.

Sources: [tests/controller_scheduling/conftest.py:38-42](), [src/addr_mapper/addr_mapper.h:10-25]()

---

# Page: Latency-Throughput Tests

# Latency-Throughput Tests

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



The `latency_throughput` test suite is designed to verify the performance fidelity of DRAM models and controllers in Ramulator 2. It measures two fundamental metrics: **Unloaded Latency** (the time a single request takes to complete in an idle system) and **Saturated Throughput** (the maximum sustainable bandwidth under heavy load). These tests ensure that the simulation results align with theoretical peaks derived from DRAM timing parameters and organization.

## Core Functions and Workflow

The test suite, located in `tests/latency_throughput.py`, utilizes a series of functions to sweep through different load levels and analyze the resulting performance curves.

### Key Functions

*   **`run_single_config_point()`**: Executes a single simulation run for a given configuration and request injection rate. It configures a `LatencyThroughputTrace` frontend to generate traffic at a specific interval [tests/latency_throughput.py:20-56]().
*   **`run_sweep()`**: Orchestrates multiple simulation runs across a range of injection rates (load). It collects average latency and throughput data for each point to construct a latency-throughput curve [tests/latency_throughput.py:59-106]().
*   **`check_unloaded_latency()`**: Compares the simulated latency at the lowest injection rate against a theoretical minimum. For DDR4, this is typically calculated as $RL + AL + (BL/2)$ cycles plus controller overhead [tests/latency_throughput.py:109-124]().
*   **`check_peak_throughput()`**: Verifies that the maximum observed throughput matches the theoretical peak bandwidth of the DRAM configuration (e.g., $ChannelWidth \times DataRate$) [tests/latency_throughput.py:127-143]().
*   **`plot_curves()`**: Generates a visualization of the Latency vs. Throughput (or Injection Rate) results using `matplotlib` [tests/latency_throughput.py:146-179]().

### Data Flow: Performance Verification

The following diagram illustrates the data flow from configuration to performance verification.

"Latency-Throughput Test Data Flow"
```mermaid
graph TD
    subgraph "Test Configuration"
        A["DRAM Standard (e.g. DDR4)"] --> C["run_sweep()"]
        B["Controller (e.g. GenericDDR)"] --> C
    end

    subgraph "Execution Loop"
        C -- "Injection Rate λ" --> D["run_single_config_point()"]
        D -- "Instantiates" --> E["LatencyThroughputTrace Frontend"]
        E -- "Generates" --> F["Memory Requests"]
        F --> G["Memory System"]
        G -- "Stats" --> D
    end

    subgraph "Verification"
        D -- "Average Latency/BW" --> H["Results List"]
        H --> I["check_unloaded_latency()"]
        H --> J["check_peak_throughput()"]
        I -- "Assert" --> K["Pass/Fail"]
        J -- "Assert" --> K
    end
```
Sources: [tests/latency_throughput.py:20-143]()

## Implementation Details

### Frontend Configuration
The tests use the `LatencyThroughputTrace` frontend. Unlike trace-based frontends, this component generates requests programmatically based on a `read_proportion` and an `interval` (inverse of injection rate) [tests/latency_throughput.py:34-40](). It tracks the `arrival_cycle` and `departure_cycle` for every request to calculate precise latency statistics.

### Theoretical Peak Verification
The `check_peak_throughput` function calculates the theoretical peak using the DRAM's clock rate and bus width.
*   **Calculation**: $\text{Peak BW} = \text{Frequency} \times \text{Bus Width (Bytes)} \times \text{Channels}$ [tests/latency_throughput.py:135-138]().
*   The test asserts that the simulation reaches at least a certain percentage (e.g., 95%) of this peak when the system is saturated [tests/latency_throughput.py:142]().

### Mapping Concepts to Code Entities
This diagram maps performance metrics to the specific code entities responsible for measuring or influencing them.

"Performance Metrics to Code Entities"
```mermaid
classDiagram
    class PerformanceMetric {
        +Unloaded Latency
        +Peak Throughput
    }
    class LatencyThroughputTrace {
        +interval
        +read_proportion
    }
    class IMemorySystem {
        +clock_ratio
    }
    class DRAMStandard {
        +timing_params
        +org_presets
    }
    class GenericDDR {
        +scheduler
        +queuing_delay
    }

    PerformanceMetric -- LatencyThroughputTrace : "Measured by"
    PerformanceMetric -- DRAMStandard : "Limited by"
    PerformanceMetric -- IMemorySystem : "Scaled by clock_ratio"
    PerformanceMetric -- GenericDDR : "Affected by scheduling"
```
Sources: [tests/latency_throughput.py:1-20](), [src/frontend/impl/latency_throughput_trace.cpp:1-10]()

## Usage and Plotting

The suite is typically invoked via `pytest`. When run with the plotting flag, it generates graphs showing the "knee" of the curve—the point where latency increases exponentially as the controller buffers saturate.

| Metric | Code Reference | Validation Method |
| :--- | :--- | :--- |
| **Unloaded Latency** | `check_unloaded_latency` | Assert $Lat_{sim} \approx Lat_{min}$ at $\lambda \to 0$ |
| **Saturation Point** | `run_sweep` | Identify $\lambda$ where Latency $> 2 \times Lat_{min}$ |
| **Max Bandwidth** | `check_peak_throughput` | Assert $BW_{max} \approx BW_{theoretical}$ |

Sources: [tests/latency_throughput.py:59-143](), [README.md:106-110]()

---

# Page: Development Guide

# Development Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [python/ramulator/codegen.py](python/ramulator/codegen.py)
- [python/ramulator/components.py](python/ramulator/components.py)
- [python/ramulator/dram/spec.py](python/ramulator/dram/spec.py)

</details>



This guide is intended for developers extending Ramulator 2.1 with new DRAM models, memory controllers, scheduling algorithms, or RowHammer defense mechanisms. Ramulator 2.1 introduces a Python-first Domain Specific Language (DSL) for DRAM standards and a transpilation pipeline that distinguishes it from previous versions.

## Core Extension Philosophy

The primary goal of Ramulator 2.1's architecture is the explicit separation of hardware abstractions (Interfaces) from their specific behavioral logic (Implementations) using a dual-language approach.
*   **DRAM Standards**: Defined in Python using the DRAM DSL for high productivity and readability [python/ramulator/dram/spec.py:62-87](). These are transpiled to optimized C++ headers via the `codegen` tool [python/ramulator/codegen.py:41-46]().
*   **Simulation Components**: Controllers, schedulers, and plugins are written in C++ using a standardized Interface-Implementation pattern [python/ramulator/codegen.py:215-220]().

### The Component & Param System

Every major component in Ramulator 2.1 follows a standardized structure where Python classes define the schema (parameters and children) and C++ classes provide the execution logic.
1.  **Python Class**: Inherits from `Component` and defines its configuration schema via `Param`, `Child`, or `ChildList` descriptors [python/ramulator/components.py:16-28]().
2.  **C++ Implementation**: A class that inherits from both a functional Interface and the `Implementation` base class, registered using the `RAMULATOR_REGISTER_IMPLEMENTATION` macro.

```mermaid
classDiagram
    class "Component (Python)" {
        +Param param
        +Child child
        +to_config()
    }
    
    class "DRAMStandard (Python)" {
        +levels
        +commands
        +timing_constraints
    }
    
    class "Implementation (C++)" {
        +setup()
        +init()
    }
    
    class "DRAMSpec (C++)" {
        +load_config()
        +check_timing()
    }
    
    "Component (Python)" <|-- "DRAMStandard (Python)"
    "DRAMStandard (Python)" ..> "DRAMSpec (C++)" : codegen
    "Implementation (C++)" <|-- "ConcreteImpl (C++)"
```
**Title: Component Hierarchy and Language Bridge**

Sources: [python/ramulator/components.py:16-28](), [python/ramulator/dram/spec.py:62-87](), [python/ramulator/codegen.py:41-46]()

---

## Key Development Areas

### Adding New DRAM Standards
Developers define new DRAM protocols (e.g., a future DDR6 or a custom protocol) by subclassing `DRAMStandard` in Python. You define the hierarchy levels, command set, state machine, and timing constraints using a high-level expression DSL [python/ramulator/dram/spec.py:29-60](). The `codegen` tool then generates the corresponding C++ `DRAMSpec` subclass [python/ramulator/codegen.py:10-13]().

For a step-by-step guide on defining commands and timing constraints, see **[Adding New DRAM Standards](#12.1)**.

### Adding New Controllers & Subsystems
New memory controller logic, request schedulers (`IScheduler`), or refresh managers (`IRefreshManager`) are implemented in C++. These components consume the configuration generated by the Python frontend to instantiate their sub-components via the factory pattern.

For details on the C++ interface pattern and the component lifecycle, see **[Adding New Controllers & Subsystems](#12.2)**.

### Creating Custom Plugins
The `IControllerPlugin` interface allows for modular extensions like RowHammer defenses or specialized statistics collection. Plugins use the `update()` hook to observe controller state and can inject requests into the memory system using the `priority_send` mechanism.

For details on plugin registration and request injection, see **[Creating Custom Plugins](#12.3)**.

---

## Code Entity Mapping

The following diagram maps high-level development tasks to the specific code entities, tools, and descriptors involved in the Ramulator 2.1 workflow.

```mermaid
graph TD
    subgraph "Natural Language Space"
        Task1["Define new DRAM Protocol"]
        Task2["Create new Scheduling Algorithm"]
        Task3["Add a RowHammer Defense"]
    end

    subgraph "Code Entity Space"
        DSL["DRAMStandard (Python DSL)"]
        CG["python -m ramulator codegen"]
        CPP_IFCE["IInterface (C++ Interface)"]
        CPP_IMPL["Implementation (C++ Impl)"]
        PLUGIN["IControllerPlugin (C++ Plugin)"]
    end

    Task1 --> DSL
    DSL --> CG
    Task2 --> CPP_IFCE
    Task2 --> CPP_IMPL
    Task3 --> PLUGIN
    CG -.-> CPP_IMPL
```
**Title: Mapping Development Tasks to Code Entities**

Sources: [python/ramulator/dram/spec.py:1-21](), [python/ramulator/codegen.py:1-13](), [python/ramulator/components.py:1-13]()

---

## Verification & Testing

Ramulator 2.1 includes a comprehensive testing suite based on `pytest` to ensure that new extensions do not break existing functionality or violate DRAM timings.

| Test Suite | Purpose | Key File |
| :--- | :--- | :--- |
| **Device Timings** | Validates that the DRAM model correctly enforces JEDEC timing gates. | `tests/test_device_timings.py` |
| **Controller Scheduling** | Verifies that schedulers (e.g., FR-FCFS) prioritize requests correctly. | `tests/test_controller_scheduling.py` |
| **Smoke Tests** | Sanity checks that all registered DRAM standards can initialize and run. | `tests/test_smoke.py` |
| **Latency-Throughput** | Verifies simulation fidelity against theoretical peak bandwidth. | `tests/test_latency_throughput.py` |

Sources: [python/ramulator/codegen.py:1-13]() (The `codegen` process is essential for generating the specs used in these tests).

---

# Page: Adding New DRAM Standards

# Adding New DRAM Standards

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [python/ramulator/codegen.py](python/ramulator/codegen.py)
- [python/ramulator/dram/ddr4.py](python/ramulator/dram/ddr4.py)
- [python/ramulator/dram/spec.py](python/ramulator/dram/spec.py)

</details>



This page provides a step-by-step guide for creating new DRAM models in Ramulator 2.1. Unlike earlier versions, Ramulator 2.1 utilizes a **Python-based Domain Specific Language (DSL)** to define DRAM standards. These definitions are then transpiled into high-performance C++ code via a codegen pipeline.

## DRAM DSL Overview

DRAM standards are defined by subclassing `DRAMStandard` in the `python/ramulator/dram/` directory [python/ramulator/dram/spec.py:62-67](). The DSL allows you to specify the structural hierarchy, command sets, state machines, and timing constraints using plain Python data structures [python/ramulator/dram/spec.py:1-12]().

### DSL to C++ Mapping

The codegen process transforms the Python class into a C++ header file. The following diagram illustrates how Python DSL entities map to C++ code generated in `ramulator/dram/dram_spec.h` and specific standard headers.

**Natural Language to Code Entity Space: DRAM DSL**

```mermaid
graph TD
    subgraph "Python DSL (Natural Language Space)"
        PyClass["DRAMStandard Subclass"]
        PyLevels["levels: dict[str, str]"]
        PyCmds["commands: list[str]"]
        PyStates["states: list[str]"]
        PyTC["timing_constraints: list[TimingConstraint]"]
        PyOrg["org_presets: dict"]
    end

    subgraph "C++ Code (Code Entity Space)"
        CppClass["DRAMSpec Subclass (e.g., DDR4)"]
        CppLevelEnum["struct Level { enum : int { ... } }"]
        CppCmdEnum["struct Command { enum : int { ... } }"]
        CppStateEnum["struct State { enum : int { ... } }"]
        CppTC["std::vector<TimingConstraint>"]
        CppPopulate["populate_commands()"]
    end

    PyClass --> CppClass
    PyLevels --> CppLevelEnum
    PyCmds --> CppCmdEnum
    PyStates --> CppStateEnum
    PyTC --> CppTC
    PyCmds --> CppPopulate
```

Sources: [python/ramulator/codegen.py:41-136](), [python/ramulator/dram/spec.py:62-88]()

---

## Step-by-Step Implementation

### 1. Define the Standard Structure
Create a new file (e.g., `python/ramulator/dram/my_new_dram.py`). Define the hierarchy levels and their initial states.

```python
from ramulator.dram.spec import DRAMStandard, TimingConstraint

class MyNewDRAM(DRAMStandard):
    name = "MyNewDRAM"
    internal_prefetch_size = 8
    
    levels = {
        "Channel": "N_A",
        "Rank":    "N_A",
        "Bank":    "Closed",
        "Row":     "Closed",
        "Column":  "N_A",
    }
    
    commands = ["ACT", "PRE", "RD", "WR"]
    states = ["Opened", "Closed", "N_A"]
    
    timing_params = ["nCL", "nRCD", "nRP", "nRAS", "nBL"]
    
    supported_requests = {
        "Read": "RD",
        "Write": "WR",
    }
```
Sources: [python/ramulator/dram/ddr4.py:6-38](), [python/ramulator/dram/spec.py:69-84]()

### 2. Write Timing Constraints
Timing constraints are defined using the `TimingConstraint` class. These specify the minimum latency between a `preceding` command and a `following` command at a specific `level` of the hierarchy [python/ramulator/dram/spec.py:29-35]().

```python
    timing_constraints = [
        # Same-bank timing
        TimingConstraint(level="Bank", preceding=["ACT"], following=["RD", "WR"], latency="nRCD"),
        TimingConstraint(level="Bank", preceding=["ACT"], following=["PRE"], latency="nRAS"),
        TimingConstraint(level="Bank", preceding=["PRE"], following=["ACT"], latency="nRP"),
        
        # Channel bus occupancy
        TimingConstraint(level="Channel", preceding=["RD"], following=["RD"], latency="nBL"),
    ]
```
Sources: [python/ramulator/dram/ddr4.py:41-85](), [python/ramulator/dram/spec.py:37-52]()

### 3. Add Presets and Secondary Timing Resolution
Define `org_presets` (geometry) and `timing_presets` (cycle counts). You can also override `resolve_secondary_timings` to calculate derived values (like `nRFC` based on density) [python/ramulator/dram/spec.py:106-108]().

```python
    @classmethod
    def resolve_secondary_timings(cls, timing_dict, org_dict):
        # Example: Calculate refresh latency based on density
        density = org_dict["density"]
        if density <= 4096:
            timing_dict["nRFC"] = 260
```
Sources: [python/ramulator/dram/ddr4.py:88-160](), [python/ramulator/dram/spec.py:110-149]()

---

## Code Generation Pipeline

Once the Python specification is complete, you must run the codegen tool to generate the C++ headers.

### Codegen Execution Flow
The `codegen.py` script discovers all subclasses of `DRAMStandard`, extracts their attributes, and writes C++ code using string templates [python/ramulator/codegen.py:24-46]().

```mermaid
flowchart LR
    PyFile["python/ramulator/dram/my_dram.py"]
    Discovery["codegen.py:<br/>_discover_standards()"]
    GenHeader["codegen.py:<br/>generate_header()"]
    CppFile["src/dram/spec/MyNewDRAM.h"]

    PyFile --> Discovery
    Discovery --> GenHeader
    GenHeader --> CppFile
    
    subgraph "Generated C++"
        CppFile --> Reg["DRAMSpec::register_standard()"]
    end
```

Sources: [python/ramulator/codegen.py:24-39](), [python/ramulator/codegen.py:147-212]()

### Running the Generator
To generate code for your new standard:
```bash
python -m ramulator codegen MyNewDRAM
```
This creates the C++ class and performs **self-registration** via a static boolean variable, making the new standard available to the C++ `Factory` [python/ramulator/codegen.py:208-210]().

---

## C++ Implementation Details

The generated C++ class inherits from `DRAMSpec`. At runtime, the following occurs:

1.  **Constructor**: The generated constructor populates internal metadata (names of levels, commands, etc.) [python/ramulator/codegen.py:175-189]().
2.  **Configuration**: `load_config(config)` is called to load the specific organization and timing values resolved by the Python DSL [python/ramulator/codegen.py:200-200]().
3.  **Command Population**: `populate_commands(CommandImpls{}, *this)` binds command names to their functional logic (handlers) [python/ramulator/codegen.py:203-203]().

### Command Handlers
Command logic (e.g., what an `ACT` command does to the bank state) is implemented in `src/dram/commands/`. The `CommandImpls` tuple in the generated header links the command enum to these C++ implementations [python/ramulator/codegen.py:171-173]().

Sources: [python/ramulator/codegen.py:147-150](), [python/ramulator/codegen.py:203-204]()

---

# Page: Adding New Controllers & Subsystems

# Adding New Controllers & Subsystems

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [python/ramulator/components.py](python/ramulator/components.py)
- [python/ramulator/controller/generic_ddr.py](python/ramulator/controller/generic_ddr.py)
- [python/ramulator/param.py](python/ramulator/param.py)

</details>



This page provides a comprehensive guide for developers who want to extend Ramulator 2 by adding new implementations of existing interfaces or creating entirely new subsystems. This includes adding new DRAM models, controller implementations, schedulers, refresh managers, row policies, and address mappers.

Ramulator 2 utilizes a **Component/Param system** in Python to define the configuration schema, which is then mapped to a **C++ Interface & Implementation pattern** for cycle-accurate execution.

## The Component & Param System

All subsystems in Ramulator 2 are defined as Python classes inheriting from `Component` [python/ramulator/components.py:16-28](). These classes use `Param`, `Child`, and `ChildList` descriptors to define their configuration requirements, which are then serialized into a configuration tree for the C++ backend [python/ramulator/components.py:53-80]().

### Configuration Flow: Python to C++

```mermaid
flowchart TD
    subgraph "Python Space (DSL)"
        PyComp["Component Subclass<br/>(e.g., GenericDDR)"]
        PyParam["Param/Child/ChildList<br/>Descriptors"]
        PyToCfg["to_config()"]
    end

    subgraph "C++ Space (Backend)"
        CppFactory["Factory::create&lt;T&gt;()"]
        CppImpl["Implementation::init()"]
        CppReg["RAMULATOR_REGISTER_IMPLEMENTATION"]
    end

    PyComp --> PyParam
    PyParam --> PyToCfg
    PyToCfg -- "Serialized ConfigNode" --> CppFactory
    CppFactory -- "Instantiates" --> CppImpl
    CppReg -- "Registers with" --> CppFactory
```
Sources: [python/ramulator/components.py:16-80](), [python/ramulator/param.py:4-51]()

## Adding a New Controller Implementation

To add a new controller (e.g., a specialized HBM or LPDDR controller), you must define both the Python configuration component and the C++ implementation.

### 1. Define the Python Component
Create a new Python class in `python/ramulator/controller/`. This class must inherit from `Component` and specify its `impl` string, which matches the C++ registration name.

```python
from ramulator.components import Component
from ramulator.param import Param, Child, ChildList

class MyNewController(Component):
    impl = "MyNewController"  # Must match C++ registration
    my_param = Param(int, default=64)
    scheduler = Child("scheduler")
    dram = Child("dram")
```
Sources: [python/ramulator/controller/generic_ddr.py:13-26](), [python/ramulator/components.py:30-30]()

### 2. Define the C++ Implementation
The C++ class must inherit from `IController` (the interface) and `Implementation` (the base class for configuration and lifecycle management).

```cpp
class MyNewController : public IController, public Implementation {
    RAMULATOR_REGISTER_IMPLEMENTATION(IController, MyNewController, "MyNewController", "Description")

    void init() override {
        int val = param<int>("my_param").default_val(64);
        // ... initialize buffers and stats
    }

    bool send(Request req) override {
        // ... controller logic to receive request from MemorySystem
    }

    void tick() override {
        // ... cycle-by-cycle logic
    }
};
```
Sources: [python/ramulator/controller/generic_ddr.py:5-5](), [python/ramulator/param.py:21-26]()

## Adding Subsystems (Schedulers, Refresh Managers, etc.)

Controllers typically delegate logic to specialized subsystems. These follow the same pattern as controllers but implement different interfaces.

### Subsystem Interfaces

| Interface | Python Descriptor | C++ Base Interface | Purpose |
| :--- | :--- | :--- | :--- |
| **Scheduler** | `Child("scheduler")` | `IScheduler` | Prioritizes requests in the controller buffers. |
| **Refresh Manager** | `Child("refresh_manager")` | `IRefreshManager` | Issues refresh commands (REF, REFPB, RFM). |
| **Row Policy** | `Child("row_policy")` | `IRowPolicy` | Decides when to close/keep open DRAM rows. |
| **Addr Mapper** | `Child("addr_mapper")` | `IAddrMapper` | Translates physical addresses to DRAM hierarchies. |

Sources: [python/ramulator/controller/generic_ddr.py:20-23](), [python/ramulator/param.py:28-39]()

### Implementation Example: A New Scheduler

```mermaid
classDiagram
    class Component {
        <<Python>>
        +impl: str
        +to_config()
    }
    class IScheduler {
        <<C++ Interface>>
        +get_best_request()*
    }
    class Implementation {
        <<C++ Base>>
        +param()
        +init()
    }
    class MySchedulerImpl {
        <<C++ Implementation>>
        +RAMULATOR_REGISTER_IMPLEMENTATION()
        +get_best_request()
    }

    Component <|-- MySchedulerPy
    IScheduler <|-- MySchedulerImpl
    Implementation <|-- MySchedulerImpl
```
Sources: [python/ramulator/components.py:16-17](), [python/ramulator/param.py:4-5]()

## The Data Flow: Request Lifecycle

When implementing new controllers or subsystems, it is critical to understand how `Request` objects flow through the system.

1.  **Memory System**: Receives a `Request` from the frontend and calls `IAddrMapper::map()` to populate the `addr_vec` (mapping address to Channel, Rank, BankGroup, Bank, Row, Column).
2.  **Controller**: The `IMemorySystem` calls `IController::send(req)`. The controller places the request into a `ReqBuffer` [python/ramulator/controller/generic_ddr.py:17-19]().
3.  **Scheduler**: During `IController::tick()`, the controller asks the `IScheduler` to pick the next command to issue based on DRAM timing constraints and scheduling policy (e.g., FR-FCFS) [python/ramulator/controller/generic_ddr.py:20-20]().
4.  **DRAM Device**: The controller issues the command to the `IDRAM` object, which updates its internal state machine and timing gates.

## Configuration Parameters & Children

Use the following descriptors in your Python component to expose configuration to the C++ implementation:

*   **`Param(type, default=X, required=Bool)`**: For simple values like buffer sizes or watermarks [python/ramulator/param.py:4-26]().
*   **`Child(config_key)`**: For single sub-components like a specific `IScheduler` implementation [python/ramulator/param.py:28-39]().
*   **`ChildList(config_key)`**: For a collection of components, such as a list of `IControllerPlugin` objects [python/ramulator/param.py:41-51]().

Example from `GenericDDR`:
```python
class GenericDDR(Component):
    wr_low_watermark = Param(float, default=0.2)   # [python/ramulator/controller/generic_ddr.py:15]()
    read_buffer_size = Param(int, default=32)      # [python/ramulator/controller/generic_ddr.py:17]()
    scheduler = Child("scheduler")                 # [python/ramulator/controller/generic_ddr.py:20]()
    controller_plugins = ChildList("controller_plugin") # [python/ramulator/controller/generic_ddr.py:25]()
```

## Summary Checklist for New Implementations

1.  **Define Python Component**: Create a class in `python/ramulator/` using `Param` and `Child` descriptors.
2.  **C++ Interface**: Ensure you are inheriting from the correct interface (e.g., `IController`, `IScheduler`).
3.  **C++ Registration**: Use `RAMULATOR_REGISTER_IMPLEMENTATION(Interface, ImplClass, "Name", "Desc")`.
4.  **Parameter Linking**: Use `param<T>("name")` in C++ `init()` to retrieve values defined in the Python `Param` descriptor.
5.  **Build**: Add the new C++ files to the relevant `CMakeLists.txt`.

---

# Page: Creating Custom Plugins

# Creating Custom Plugins

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [python/ramulator/codegen.py](python/ramulator/codegen.py)
- [python/ramulator/controller_plugin/__init__.py](python/ramulator/controller_plugin/__init__.py)
- [python/ramulator/controller_plugin/command_counter.py](python/ramulator/controller_plugin/command_counter.py)

</details>



## Purpose and Scope

This page provides a step-by-step guide for developers who want to extend Ramulator 2 by creating custom controller plugins. It covers the practical implementation details, code structure, and the integration between C++ logic and the Python DSL via the codegen system.

For an architectural overview of how the plugin system works, see [Plugin System Overview](#8.1). For examples of existing plugin implementations, see [RowHammer Defense Plugins](#8.2).

---

## Plugin Interface Overview

All controller plugins implement the `IControllerPlugin` interface, which provides three key lifecycle methods:

| Method | Purpose | When Called |
|--------|---------|-------------|
| `init()` | Parse parameters from the configuration node | During factory construction [src/base/factory.h:54-72]() |
| `setup(IFrontEnd*, IMemorySystem*)` | Access parent controller and DRAM model, query device parameters | After all components are instantiated [src/base/base.hpp:75-76]() |
| `update(bool, ReqBuffer::iterator&)` | Observe scheduled requests, inject priority requests | Every controller tick cycle when a request is scheduled [src/dram_controller/controller.h:93-94]() |

Plugins are passive observers by default but can become active participants by calling `m_ctrl->priority_send(Request)` to inject high-priority maintenance operations.

**Sources:** [src/dram_controller/plugin.h:14-21]()

---

## Step-by-Step Plugin Creation Process

### Overview Diagram: From C++ to Python DSL

Ramulator 2 uses a codegen system to bridge C++ implementations with the Python configuration environment.

```mermaid
graph TD
    subgraph "C++ Space (src/)"
        CreateClass["1. Inherit IControllerPlugin<br/>& Implementation"]
        AddMacro["2. RAMULATOR_REGISTER_IMPLEMENTATION"]
        ImplLogic["3. Implement init/setup/update"]
    end
    
    subgraph "Codegen Space (python/)"
        RunCodegen["4. python -m ramulator codegen"]
        GenWrapper["5. Auto-generated Python class<br/>in controller_plugin/"]
    end
    
    subgraph "DSL Space (config.py)"
        UsePlugin["6. Add Plugin to<br/>Controller.plugins list"]
    end

    CreateClass --> AddMacro
    AddMacro --> ImplLogic
    ImplLogic --> RunCodegen
    RunCodegen --> GenWrapper
    GenWrapper --> UsePlugin
```

**Sources:** [python/ramulator/codegen.py:1-13](), [src/dram_controller/impl/plugin/command_counter.cpp:14-16]()

---

## Anatomy of a Plugin: CommandCounter Example

We'll use the `CommandCounter` plugin as a reference implementation for a passive monitor.

### Plugin Class Declaration

```cpp
class CommandCounter : public IControllerPlugin, public Implementation {
  RAMULATOR_REGISTER_IMPLEMENTATION(IControllerPlugin, CommandCounter, "CommandCounter", "Counting the number of issued commands.")
```

**Key Points:**
- Inherit from both `IControllerPlugin` (interface) and `Implementation` (factory support) [src/dram_controller/impl/plugin/command_counter.cpp:14]().
- Use `RAMULATOR_REGISTER_IMPLEMENTATION` macro to register the plugin with the factory [src/dram_controller/impl/plugin/command_counter.cpp:15](). This string identifier is used by the codegen to create the Python wrapper.

**Sources:** [src/dram_controller/impl/plugin/command_counter.cpp:14-15]()

### Implementing init()

The `init()` method parses parameters using the `param<T>()` template function. These parameters will be automatically reflected in the Python `CommandCounter` class.

```cpp
void init() override { 
  m_commands_to_count = param<std::vector<std::string>>("commands_to_count").required();
  m_output_path = param<std::string>("path").required();
}
```

**Sources:** [src/dram_controller/impl/plugin/command_counter.cpp:33-36](), [python/ramulator/controller_plugin/command_counter.py:13-17]()

### Implementing setup()

The `setup()` method establishes connections to parent components and queries device parameters.

```cpp
void setup(IFrontEnd* frontend, IMemorySystem* memory_system) override {
  m_ctrl = cast_parent<IDRAMController>();
  m_dram = m_ctrl->m_dram;
  
  for (const auto& cmd_name : m_commands_to_count) {
    if (m_dram->m_commands.contains(cmd_name)) {
      m_command_ids.push_back(m_dram->m_commands(cmd_name));
    }
  }
}
```

**Sources:** [src/dram_controller/impl/plugin/command_counter.cpp:38-49]()

### Implementing update()

The `update()` method is called every controller tick. The `request_found` boolean indicates if the controller's scheduler successfully issued a command in this cycle.

```cpp
void update(bool request_found, ReqBuffer::iterator& req_it) override {
  if (request_found) {
    int cmd_id = req_it->command;
    for (int i = 0; i < m_command_ids.size(); i++) {
      if (cmd_id == m_command_ids[i]) {
        m_counts[i]++;
      }
    }
  }
}
```

**Sources:** [src/dram_controller/impl/plugin/command_counter.cpp:50-55]()

---

## Active Plugins: Injecting Requests

Plugins can inject high-priority requests (e.g., for RowHammer defense or refresh management) using `priority_send()`.

```mermaid
sequenceDiagram
    participant C as Controller
    participant P as Plugin
    participant D as DRAM Device
    
    C->>P: update(request_found, req_it)
    Note over P: Logic detects need for<br/>maintenance command
    P->>C: priority_send(maintenance_req)
    C->>C: Push to m_priority_buffer
    Note over C: Next tick: priority_buffer<br/>is checked before normal buffers
    C->>D: Issue maintenance command
```

**Sources:** [src/dram_controller/controller.h:118-119](), [src/dram_controller/impl/plugin/rfm_manager.cpp:80-90]()

---

## Common Implementation Patterns

### Accessing Address Vectors

Each `Request` contains an `addr_vec` field representing the hierarchical DRAM address. Use the `m_levels` map from the DRAM model to index this vector safely.

| Code Entity | Purpose |
|-------------|---------|
| `m_dram->m_levels("bank")` | Get index for Bank level in `addr_vec` |
| `req_it->addr_vec[bank_idx]` | Access the specific bank ID for the request |
| `m_dram->m_command_meta(cmd).is_opening` | Check if command is an ACT [src/dram_controller/impl/plugin/aqua.cpp:151]() |

**Sources:** [src/dram_controller/impl/plugin/aqua.cpp:150-160]()

### Build System and Codegen

1. **Add to CMake**: New plugin C++ files must be added to `src/dram_controller/CMakeLists.txt`.
2. **Run Codegen**: Run `python -m ramulator codegen` to generate the Python wrapper [python/ramulator/codegen.py:4-5]().
3. **Registration**: The codegen scans C++ files for `RAMULATOR_REGISTER_IMPLEMENTATION` to determine which Python classes to create in `python/ramulator/controller_plugin/` [python/ramulator/controller_plugin/__init__.py:1-24]().

---

## Best Practices

| Guideline | Rationale |
|-----------|-----------|
| **Early Return** | Check `if (!request_found) return;` immediately in `update()` to minimize overhead on idle cycles. |
| **Use finalize()** | Use the `finalize()` method to write stats or traces to disk only once at the end of simulation [src/dram_controller/impl/plugin/command_counter.cpp:56-62](). |
| **Validation** | Use `ConfigurationError` in `init()` or `setup()` if the plugin is incompatible with the selected DRAM standard [src/dram_controller/impl/plugin/command_counter.cpp:43-45](). |

**Sources:** [src/dram_controller/impl/plugin/command_counter.cpp:43-62]()

---

# Page: Development Environment

# Development Environment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.devcontainer/Dockerfile](.devcontainer/Dockerfile)
- [.devcontainer/devcontainer.json](.devcontainer/devcontainer.json)
- [.devcontainer/post-create.sh](.devcontainer/post-create.sh)
- [docker-compose.yml](docker-compose.yml)

</details>



The Ramulator2 development environment is designed to be portable and reproducible, leveraging containerization to provide a consistent toolchain across different host systems. The environment integrates a modern C++20 toolchain, Python 3.12+ for the DSL and bindings, and a Node.js environment for the trace visualizer.

### Environment Overview

The environment is primarily managed through **VS Code Dev Containers** and **Docker Compose**. This setup ensures that all developers use the same versions of `clang`, `cmake`, and Python dependencies, minimizing "it works on my machine" issues.

#### Core Toolchain Components
| Category | Tool / Version | Purpose |
| :--- | :--- | :--- |
| **Compiler** | `gcc`/`g++` (default), `clang` | C++20 compilation and linting |
| **Build System** | `cmake` | Project configuration and build orchestration |
| **Debugger** | `gdb`, `lldb` | C++ debugging (requires `SYS_PTRACE`) |
| **Python** | `python3`, `venv` | DSL execution, code generation, and bindings |
| **Frontend** | `nodejs` (v22) | Powering the Nuxt.js-based visualizer |

**Toolchain Relationships**
The following diagram illustrates how the container environment bridges the gap between the host filesystem and the internal build tools.

```mermaid
graph TD
    subgraph "Host_System"
        [".devcontainer/"] --> [".devcontainer/Dockerfile"]
        [".devcontainer/"] --> ["docker-compose.yml"]
    end

    subgraph "Container_Environment"
        direction TB
        ["OS_Base: Ubuntu 24.04"] --> ["LLVM_Toolchain: clang/lldb"]
        ["OS_Base: Ubuntu 24.04"] --> ["Python_Runtime: 3.12+"]
        ["OS_Base: Ubuntu 24.04"] --> ["Node_Runtime: v22"]
        
        subgraph "Python_Isolation"
            ["ramulator2-venv"] --> ["pip_install -r requirements-dev.txt"]
            ["ramulator2-venv"] --> ["pip_install -e ."]
        end
    end

    ["Host_System"] -- "Volume Mount" --> ["Container_Environment"]
```
Sources: [.devcontainer/Dockerfile:1-36](), [.devcontainer/devcontainer.json:1-21](), [docker-compose.yml:1-24]()

---

## Dev Container Setup

The primary way to develop Ramulator2 is via the **VS Code Dev Container**. This configuration automates the setup of the C++ build environment and the Python virtual environment.

### Initialization Sequence
When the container is first created, it executes `post-create.sh` [.devcontainer/devcontainer.json:22-22](). This script performs the following critical steps:
1.  **Virtual Environment Creation**: Creates a Python virtual environment named `ramulator2-venv` in the workspace root [.devcontainer/post-create.sh:13-15]().
2.  **Dependency Installation**: Upgrades `pip` and installs development requirements from `requirements-dev.txt` [.devcontainer/post-create.sh:18-19]().
3.  **Editable Install**: Installs the `ramulator` package in editable mode (`pip install -e .`), allowing changes to the Python DSL to take effect immediately [.devcontainer/post-create.sh:20-20]().

For details on the specific toolchain versions and VS Code extension settings, see **[Dev Container Setup](#13.1)**.

Sources: [.devcontainer/Dockerfile:10-31](), [.devcontainer/devcontainer.json:23-43](), [.devcontainer/post-create.sh:1-21]()

---

## Docker Compose Services

Ramulator2 provides a `docker-compose.yml` file to manage multiple services, including the simulator itself and the visualizer components. This is particularly useful for running the visualizer in production or development modes without manually managing Node.js environments.

### Service Definitions
The configuration defines three primary services:
*   **`ramulator2`**: The main development service, mirroring the Dev Container configuration. It includes `SYS_PTRACE` capabilities for debugging [.docker-compose.yml:2-23]().
*   **`visualizer`**: A production-ready profile for the Nuxt.js visualizer [.docker-compose.yml:25-36]().
*   **`visualizer-dev`**: A development profile for the visualizer that enables hot-reloading by mounting the source code as a volume and using a dedicated volume for `node_modules` [.docker-compose.yml:38-51]().

**Service Orchestration**
```mermaid
graph LR
    subgraph "Docker_Compose_Stack"
        ["ramulator2_service"] -- "produces .ram2bin" --> ["Volume: /workspace"]
        ["visualizer-dev_service"] -- "reads/streams" --> ["Volume: /workspace"]
        ["visualizer-dev_service"] -- "hot-reload" --> ["Source: ./visualizer"]
    end

    ["ramulator2_service"] -- "Capabilities" --> ["cap_add: SYS_PTRACE"]
    ["visualizer-dev_service"] -- "Port Map" --> ["Host: 3000"]
```

For details on service profiles, volume strategies, and port mappings, see **[Docker Compose Services](#13.2)**.

Sources: [docker-compose.yml:1-55]()

---

# Page: Dev Container Setup

# Dev Container Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.devcontainer/Dockerfile](.devcontainer/Dockerfile)
- [.devcontainer/devcontainer.json](.devcontainer/devcontainer.json)
- [.devcontainer/post-create.sh](.devcontainer/post-create.sh)

</details>



Ramulator 2.1 provides a standardized development environment using VS Code Dev Containers. This setup ensures a consistent toolchain across different host operating systems, packaging the LLVM/Clang compiler suite, Python 3.12+ environment, and Node.js for the trace visualizer into a single Docker-based workflow.

### Environment Architecture

The development environment is built upon an Ubuntu 24.04 base image and is orchestrated by `devcontainer.json`. It establishes a persistent Python virtual environment within the workspace to manage dependencies for the DRAM DSL and the `ramulator` CLI.

#### Development Environment Component Mapping
The following diagram maps the logical environment components to the specific configuration files and entities defined in the codebase.

**Environment Entity Mapping**
```mermaid
graph TD
    subgraph "Host Space"
        VS["VS Code"]
        DC["Docker Engine"]
    end

    subgraph "Container Space (.devcontainer/Dockerfile)"
        subgraph "Toolchain"
            LLVM["LLVM/Clang (clang, lld, lldb)"]
            CMake["CMake"]
            Node["Node.js (v22)"]
        end

        subgraph "Python Runtime"
            VENV["ramulator2-venv"]
            PIP["pip (requirements-dev.txt)"]
        end
    end

    VS -->|reads| DJ[".devcontainer/devcontainer.json"]
    DJ -->|builds| DF[".devcontainer/Dockerfile"]
    DJ -->|executes| PC[".devcontainer/post-create.sh"]
    PC -->|initializes| VENV
    PC -->|installs| PIP
    VENV -->|editable install| R2["ramulator2 source"]

    style VENV stroke-dasharray: 5 5
```
Sources: [`.devcontainer/devcontainer.json:1-44`](), [`.devcontainer/Dockerfile:1-49`](), [`.devcontainer/post-create.sh:1-21`]()

---

### Docker Image Configuration

The `Dockerfile` defines a multi-stack environment required for the simulator's hybrid C++/Python/Node.js architecture.

| Layer | Components | Purpose |
| :--- | :--- | :--- |
| **System** | `ubuntu:24.04` | Base OS with `build-essential` [`.devcontainer/Dockerfile:1-12`]() |
| **C++ Toolchain** | `clang`, `clangd`, `lld`, `cmake`, `gdb` | Provides the LLVM-based compilation and debugging suite [`.devcontainer/Dockerfile:14-23`]() |
| **Python** | `python3-venv`, `python3-dev`, `pip` | Support for the Python DSL and `nanobind` C++ bindings [`.devcontainer/Dockerfile:24-28`]() |
| **Node.js** | `Node.js v22` | Runtime for the Nuxt.js-based Trace Visualizer [`.devcontainer/Dockerfile:33-36`]() |
| **User Setup** | `vscode` user | Maps `USER_UID` to host user to prevent permission issues [`.devcontainer/Dockerfile:38-47`]() |

The image also configures the `.bashrc` to automatically activate the Python virtual environment upon shell entry if the `VIRTUAL_ENV` variable is set [`.devcontainer/Dockerfile:48-48`]().

Sources: [`.devcontainer/Dockerfile:1-49`]()

---

### Container Orchestration (`devcontainer.json`)

The `devcontainer.json` file configures the integration between the container and VS Code.

#### Security and Debugging
To enable advanced debugging features like `gdb` attach and memory profiling, the container is launched with specific Linux capabilities:
*   **`SYS_PTRACE`**: Allows the debugger to observe and control processes [`.devcontainer/devcontainer.json:19-19`]().
*   **`seccomp=unconfined`**: Disables secure computing mode profiles that might interfere with system calls used by debuggers [`.devcontainer/devcontainer.json:20-20`]().

#### Environment Variables
The configuration sets critical paths for the Python environment:
*   `VIRTUAL_ENV`: Points to `${containerWorkspaceFolder}/ramulator2-venv` [`.devcontainer/devcontainer.json:14-14`]().
*   `PATH`: Prepends the virtual environment's `bin` directory to the system path [`.devcontainer/devcontainer.json:15-15`]().
*   `CC`/`CXX`: Defaults to `gcc`/`g++` for the primary build, though LLVM tools are available [`.devcontainer/devcontainer.json:10-11`]().

Sources: [`.devcontainer/devcontainer.json:1-44`]()

---

### Initialization Pipeline (`post-create.sh`)

Once the container is created, `post-create.sh` automates the setup of the Python workspace. This script ensures that the simulator and its dependencies are ready for use without manual intervention.

**Initialization Data Flow**
```mermaid
graph TD
    START["post-create.sh Triggered"] --> VENV_CHK{"VENV exists?"}
    VENV_CHK -- "No" --> MKVENV["python3 -m venv ramulator2-venv"]
    VENV_CHK -- "Yes" --> ACTIVATE[". bin/activate"]
    MKVENV --> ACTIVATE
    ACTIVATE --> UP_PIP["pip install --upgrade pip"]
    UP_PIP --> REQS["pip install -r requirements-dev.txt"]
    REQS --> EDITABLE["pip install -e ."]
    EDITABLE --> END["Environment Ready"]
```

Key operations in the initialization:
1.  **Venv Persistence**: It checks for an existing `ramulator2-venv` directory. If a `.venv` directory exists (common in other IDEs), it migrates it to the expected location [`.devcontainer/post-create.sh:9-11`]().
2.  **Dependency Installation**: It installs development requirements (e.g., `pytest`, `black`) via `requirements-dev.txt` [`.devcontainer/post-create.sh:19-19`]().
3.  **Editable Install**: It installs the `ramulator` package in editable mode (`-e .`). This allows changes to the Python DSL code to take effect immediately without re-installation [`.devcontainer/post-create.sh:20-20`]().

Sources: [`.devcontainer/post-create.sh:1-21`]()

---

### VS Code Integration

The configuration pre-installs several extensions to provide a rich IDE experience [`.devcontainer/devcontainer.json:24-30`]() and configures specific settings for the Ramulator2 project:

*   **Python Testing**: `pytest` is enabled and pointed to the `tests` directory [`.devcontainer/devcontainer.json:33-36`]().
*   **C++ Configuration**: Uses `ms-vscode.cmake-tools` as the configuration provider and sets the compiler path to `/usr/bin/g++` [`.devcontainer/devcontainer.json:38-39`]().
*   **Formatting**: Points to the `clang-format` binary installed in the container [`.devcontainer/devcontainer.json:40-40`]().

Sources: [`.devcontainer/devcontainer.json:31-41`]()

---

# Page: Docker Compose Services

# Docker Compose Services

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.dockerignore](.dockerignore)
- [docker-compose.yml](docker-compose.yml)

</details>



The Ramulator2 development environment and visualization suite are orchestrated using Docker Compose. This configuration provides a standardized, reproducible environment for C++ simulation, Python-based configuration, and web-based trace visualization.

## Service Architecture Overview

The `docker-compose.yml` file defines three primary services designed for different stages of the development lifecycle. It utilizes Docker Profiles to separate the core simulation environment from the optional visualization tools.

### Service Relationship Diagram

The following diagram illustrates the relationship between the host system, the defined services, and the shared volumes.

**Diagram: Docker Compose Service and Volume Mapping**
```mermaid
graph TD
    subgraph "Host System"
        HostFS["Local Repository Root"]
        HostUID["HOST_UID / HOST_GID"]
    end

    subgraph "Docker Compose Network"
        subgraph "ramulator2 service"
            R2_Proc["C++ Simulator / Python DSL"]
            R2_Venv["/home/vscode/ramulator2-venv"]
        end

        subgraph "visualizer-dev service"
            V_Dev_Proc["Nuxt Dev Server (Hot Reload)"]
            V_Node_Mod["/app/node_modules (Named Volume)"]
        end

        subgraph "visualizer service"
            V_Prod_Proc["Nitro Production Engine"]
        end
    end

    HostFS -- "Bind Mount (cached)" --> R2_Proc
    HostFS -- "Bind Mount (cached)" --> V_Dev_Proc
    V_Node_Mod -- "Persistent Volume" --> V_Dev_Proc
    HostUID -- "Build Args" --> R2_Proc
```
**Sources:** [docker-compose.yml:1-55]()

---

## The `ramulator2` Dev Service

The `ramulator2` service is the primary environment for building and running simulations. It is designed to work in tandem with VS Code Dev Containers but can be used independently.

### Configuration Details
*   **Build Context**: It uses the Dockerfile located in `.devcontainer/Dockerfile` [docker-compose.yml:5]().
*   **User Mapping**: To avoid permission issues between the container and the host, it accepts `USER_UID` and `USER_GID` arguments, defaulting to `1000` [docker-compose.yml:7-8]().
*   **Initialization**: The service runs `.devcontainer/post-create.sh` upon startup to initialize the environment (e.g., setting up the Python virtual environment) and then enters a `sleep infinity` state to keep the container active for interactive use [docker-compose.yml:23]().

### Debugging Capabilities
To support C++ debugging with tools like `gdb` or `lldb`, the service is configured with elevated privileges:
*   **SYS_PTRACE**: This capability is added to allow the container to trace processes, which is essential for debuggers [docker-compose.yml:11]().
*   **Seccomp**: The security profile is set to `unconfined` to disable system call filtering that might otherwise interfere with debugging [docker-compose.yml:13]().

**Sources:** [docker-compose.yml:2-23]()

---

## Visualization Services

Ramulator2 provides two profiles for the Nuxt.js-based trace visualizer. These are activated using the `--profile` flag in Docker Compose.

### 1. `visualizer` (Production Profile)
This service is intended for stable use of the visualization tool. It builds a production-ready image using the Dockerfile located within the `/visualizer` directory [docker-compose.yml:27-29]().
*   **Engine**: Uses the Nitro engine for optimized performance [docker-compose.yml:35]().
*   **Port Mapping**: Maps the host port defined in `${RAMULATOR_VISUALIZER_PORT}` (defaulting to 3000) to the container's internal port 3000 [docker-compose.yml:32]().

### 2. `visualizer-dev` (Development Profile)
This service is optimized for developers modifying the visualizer frontend.
*   **Hot-Reload**: By bind-mounting the `./visualizer` directory to `/app` in the container [docker-compose.yml:44](), changes made on the host are immediately reflected in the running application via Nuxt's development server.
*   **Command**: It automatically runs `npm install` followed by `npx nuxt dev` to ensure dependencies are current and the server is running in development mode [docker-compose.yml:51]().

**Sources:** [docker-compose.yml:25-52]()

---

## Volume Strategy and Data Flow

The configuration employs different volume strategies to balance performance and persistence.

| Volume Type | Path | Purpose |
| :--- | :--- | :--- |
| **Bind Mount** | `.:/workspace` | Synchronizes the entire repository into the `ramulator2` service. Uses `:cached` to improve performance on macOS/Windows [docker-compose.yml:20](). |
| **Bind Mount** | `./visualizer:/app` | Synchronizes visualizer source code for the `visualizer-dev` service [docker-compose.yml:44](). |
| **Named Volume** | `visualizer_node_modules` | Persists `node_modules` for the visualizer. This prevents the host's `node_modules` (which might have different architecture binaries) from clashing with the container's [docker-compose.yml:45, 54](). |

### Ignored Files
The `.dockerignore` file ensures that heavy build artifacts and local environment files are not sent to the Docker daemon during the build process, keeping the image lightweight. Key exclusions include:
*   Build directories (`build/`, `ext/`) [ .dockerignore:2-3]().
*   Python virtual environments (`ramulator2-venv/`, `.venv/`) [ .dockerignore:4-5]().
*   Compiled C++ shared objects (`libramulator.so`, `_ramulator*.so`) [ .dockerignore:13-14]().

**Sources:** [docker-compose.yml:19-20, 43-45, 53-55](), [ .dockerignore:1-15]()

---

## Environment Configuration

The services rely on specific environment variables to maintain consistency across different host setups.

**Table: Key Environment Variables**
| Variable | Service | Role |
| :--- | :--- | :--- |
| `CC`/`CXX` | `ramulator2` | Sets the C/C++ compiler to `gcc`/`g++` [docker-compose.yml:15-16](). |
| `VIRTUAL_ENV` | `ramulator2` | Points to the internal Python virtual environment path [docker-compose.yml:17](). |
| `RAMULATOR_VISUALIZER_PORT` | `visualizer*` | Determines the host port for the web UI (default: 3000) [docker-compose.yml:32, 47](). |
| `NITRO_PORT` | `visualizer` | Internal port configuration for the Nitro production server [docker-compose.yml:35](). |

**Sources:** [docker-compose.yml:14-18, 33-36, 48-50]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CMakeLists.txt](CMakeLists.txt)
- [README.md](README.md)
- [python/ramulator/components.py](python/ramulator/components.py)
- [python/ramulator/dram/spec.py](python/ramulator/dram/spec.py)

</details>



This page provides definitions and technical details for codebase-specific terms, domain jargon, and architectural concepts used in Ramulator 2.1. It serves as a reference for onboarding engineers to understand how high-level DRAM concepts map to specific code entities in both the Python DSL and C++ backend.

## 1. Core Simulator Terms

### Request
The fundamental unit of data movement. A `Request` object represents a memory transaction as it flows from a frontend through the memory system to the DRAM device.
*   **Implementation**: Defined in `struct Request` [src/ramulator/base/request.h:11-63]().
*   **Key Fields**:
    *   `addr`: The physical address [src/ramulator/base/request.h:12]().
    *   `addr_vec`: A vector representing the address mapped to DRAM hierarchy levels (Channel, Rank, Bank, etc.) [src/ramulator/base/request.h:13]().
    *   `type_id`: Integer ID for request type (e.g., Read, Write) [src/ramulator/base/request.h:25]().
    *   `command`: The current DRAM command associated with this request [src/ramulator/base/request.h:32]().
    *   `callback`: A function executed when the request is completed [src/ramulator/base/request.h:38]().

### Component & Param
The building blocks of the Ramulator 2.1 configuration system. Components define a hierarchy that maps Python objects to C++ implementation classes.
*   **Implementation**: `class Component` [python/ramulator/components.py:16-80]() and `class Param` [python/ramulator/param.py:4-19]().
*   **Mechanism**: Python components use `Param`, `Child`, and `ChildList` descriptors to define their schema [python/ramulator/components.py:35-49](). These are serialized via `to_config()` into a dictionary for the C++ factory [python/ramulator/components.py:53-80]().

### Factory Pattern
The mechanism used to instantiate C++ implementations based on the `impl` key in the configuration.
*   **Implementation**: `class Factory` [src/ramulator/base/factory.h:13-35]().
*   **Registration**: Uses the `RAMULATOR_REGISTER_IMPLEMENTATION` macro to register C++ classes with the factory [src/ramulator/frontend/impl/external.cpp:7]().

## 2. DRAM DSL & Architecture Terms

### DRAMStandard
The base class in the Python DSL used to define a DRAM protocol's structure (levels, commands, timings).
*   **Implementation**: `class DRAMStandard` [python/ramulator/dram/spec.py:62-180]().
*   **Attributes**: Includes `levels` (hierarchy), `commands` (CAS/RAS commands), and `timing_constraints` [python/ramulator/dram/spec.py:71-76]().

### TimingConstraint
A DSL object defining the latency required between two DRAM commands at a specific hierarchy level.
*   **Implementation**: `class TimingConstraint` [python/ramulator/dram/spec.py:29-60]().
*   **Mechanism**: Uses expression strings (e.g., `"nCL + nBL"`) that are evaluated during configuration [python/ramulator/dram/spec.py:42-49]().

### Level Hierarchy
DRAM is organized into a tree-like hierarchy defined in the `levels` dictionary.
*   **Standard Levels**: `Channel`, `Rank`, `BankGroup`, `Bank`, `Row`, `Column` [python/ramulator/dram/impl/ddr5.py:18-23]().
*   **Implementation**: In C++, these are represented as `DRAMDevice` nodes [src/ramulator/dram/dram.h:80-153]().

### Diagram: DRAM Entity Mapping
This diagram shows how natural language DRAM concepts map to specific classes and data structures in the code.

```mermaid
graph TD
    subgraph "Natural Language Space (Python DSL)"
        A["DRAM Standard (e.g. DDR5)"]
        B["Address Hierarchy"]
        C["Timing Constraint (e.g. nRCD)"]
        D["DRAM Command (e.g. ACT)"]
    end

    subgraph "Code Entity Space (C++ Backend)"
        A1["class DDR5 : public DRAMSpec"]
        B1["DRAMDevice Tree (m_root)"]
        C1["DRAMSpec::m_timing_constraints"]
        D1["DRAMSpec::m_commands (enum)"]
        E1["DRAMSpec::m_command_meta"]
    end

    A --- A1
    B --- B1
    C --- C1
    D --- D1
    D --- E1
```
Sources: [python/ramulator/dram/spec.py:62-100](), [src/ramulator/dram/dram.h:155-220]()

## 3. RowHammer & Defense Jargon

### Aggressor & Victim Rows
*   **Aggressor**: A row that is repeatedly activated, causing electromagnetic interference in adjacent rows.
*   **Victim**: An adjacent row that suffers bit flips due to the aggressor's activations.

### RFM (Refresh Management)
A feature (introduced in DDR5) where the controller issues an `RFM` command to allow the DRAM to perform internal RowHammer mitigations.
*   **Implementation**: `RFMab` (all-bank) and `RFMsb` (same-bank) commands [python/ramulator/dram/impl/ddr5.py:34]().

### VRR / RVRR
*   **VRR (Victim Row Refresh)**: A command issued by the controller to explicitly refresh victim rows of a known aggressor.
*   **RVRR (Reduced VRR)**: A variant with reduced timing overhead.
*   **Implementation**: Supported in models like `DDR5_VRR` [python/ramulator/dram/impl/ddr5.py:321-340]().

### Throttling / Blacklisting
A defense mechanism where "hot" (frequently accessed) rows or source IDs are temporarily blocked from issuing further requests.
*   **Implementation**: `m_blacklisted_rows` and `m_blacklisted_src_ids` in the BlockHammer plugin [src/ramulator/dram_controller/impl/plugin/blockhammer.cpp:58-60]().

## 4. Plugin System Terms

### IControllerPlugin
The interface used to extend the memory controller's functionality (e.g., for RowHammer defense or trace recording).
*   **Key Methods**:
    *   `setup()`: Initializes the plugin with references to the controller and memory system [src/ramulator/dram_controller/plugin.h:20]().
    *   `update()`: Called every controller tick to observe or inject requests [src/ramulator/dram_controller/plugin.h:21]().

### priority_send
A mechanism allowing plugins to inject high-priority commands (like VRR) directly into the controller's dispatch logic, bypassing the standard scheduler.
*   **Implementation**: `IController::priority_send(Command cmd, const AddrVec_t& addr_vec)` [src/ramulator/dram_controller/controller.h:60]().

### Diagram: Plugin Interaction Flow
This diagram illustrates how a plugin (e.g., BlockHammer) interacts with the controller and frontend components.

```mermaid
sequenceDiagram
    participant C as GenericDDR (IController)
    participant P as BlockHammer (IControllerPlugin)
    participant F as SimpleO3 (IFrontEnd)

    C->>P: update()
    Note over P: Check activation rates<br/>in Bloom Filters
    alt Row exceeds threshold
        P->>P: Blacklist Row/Source
        P->>F: throttle_source(src_id)
        Note over F: Stop issuing requests<br/>for this source
    else Row is safe
        P->>C: priority_send(VRR)
    end
    P-->>C: Return control
```
Sources: [src/ramulator/dram_controller/impl/plugin/blockhammer.cpp:137-185](), [src/ramulator/dram_controller/controller.h:15-80]()

## 5. Summary Table of Configuration Keys

| Key | Context | Code Pointer | Description |
| :--- | :--- | :--- | :--- |
| `impl` | All Components | [python/ramulator/components.py:30]() | The name of the C++ implementation class to instantiate. |
| `org_preset` | DRAM | [python/ramulator/dram/spec.py:90]() | Pre-defined organization (e.g., "DDR4_8Gb_x8"). |
| `timing_preset` | DRAM | [python/ramulator/dram/spec.py:91]() | Pre-defined speed grade (e.g., "DDR4_2400R"). |
| `clock_ratio` | Frontend/System | [src/ramulator/frontend/frontend.h:29]() | Frequency ratio between the component and the simulation tick. |
| `translation` | Frontend | [src/ramulator/frontend/frontend.h:31]() | Component for virtual-to-physical address translation. |
| `scheduler` | Controller | [src/ramulator/dram_controller/controller.h:112]() | The `IScheduler` implementation used for request ordering. |

Sources: [python/ramulator/components.py:1-80](), [python/ramulator/dram/spec.py:62-150](), [src/ramulator/frontend/frontend.h:15-50]()