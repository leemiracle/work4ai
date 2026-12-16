<!-- source: DeepWiki mcp.deepwiki.com · repo CMU-SAFARI/ramulator2 · page 1 Introduction to Ramulator2 · fetched 2026-11-22 -->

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

