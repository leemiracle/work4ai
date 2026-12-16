<!-- source: DeepWiki mcp.deepwiki.com · repo CMU-SAFARI/ramulator2 · page 2 Getting Started · fetched 2026-11-22 -->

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

