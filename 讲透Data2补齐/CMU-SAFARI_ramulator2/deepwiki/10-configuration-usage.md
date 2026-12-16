<!-- source: DeepWiki mcp.deepwiki.com · repo CMU-SAFARI/ramulator2 · page 10 Configuration & Usage · fetched 2026-11-22 -->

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

