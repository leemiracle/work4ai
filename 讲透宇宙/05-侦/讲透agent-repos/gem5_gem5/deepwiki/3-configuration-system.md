<!-- source: DeepWiki mcp.deepwiki.com · repo gem5/gem5 · page 3 Configuration System · fetched 2026-11-19 -->

# Configuration System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [configs/common/Benchmarks.py](configs/common/Benchmarks.py)
- [configs/common/CacheConfig.py](configs/common/CacheConfig.py)
- [configs/common/Caches.py](configs/common/Caches.py)
- [configs/common/CpuConfig.py](configs/common/CpuConfig.py)
- [configs/common/FSConfig.py](configs/common/FSConfig.py)
- [configs/common/MemConfig.py](configs/common/MemConfig.py)
- [configs/common/ObjectList.py](configs/common/ObjectList.py)
- [configs/common/Options.py](configs/common/Options.py)
- [configs/common/Simulation.py](configs/common/Simulation.py)
- [configs/common/cores/__init__.py](configs/common/cores/__init__.py)
- [configs/common/cores/arm/__init__.py](configs/common/cores/arm/__init__.py)
- [configs/common/cpu2000.py](configs/common/cpu2000.py)
- [configs/deprecated/example/fs.py](configs/deprecated/example/fs.py)
- [configs/deprecated/example/se.py](configs/deprecated/example/se.py)
- [configs/dram/lat_mem_rd.py](configs/dram/lat_mem_rd.py)
- [configs/dram/low_power_sweep.py](configs/dram/low_power_sweep.py)
- [configs/dram/sweep.py](configs/dram/sweep.py)
- [configs/example/fs.py](configs/example/fs.py)
- [configs/example/memcheck.py](configs/example/memcheck.py)
- [configs/example/memtest.py](configs/example/memtest.py)
- [configs/example/ruby_direct_test.py](configs/example/ruby_direct_test.py)
- [configs/example/ruby_mem_test.py](configs/example/ruby_mem_test.py)
- [configs/example/ruby_random_test.py](configs/example/ruby_random_test.py)
- [configs/example/se.py](configs/example/se.py)
- [configs/splash2/cluster.py](configs/splash2/cluster.py)
- [configs/splash2/run.py](configs/splash2/run.py)

</details>



## Purpose and Scope

The Configuration System in gem5 provides the infrastructure for users to specify simulation parameters, construct simulated system topologies, and control simulation execution. It bridges user intent (expressed through command-line arguments and Python scripts) to instantiated C++ simulation objects and manages the simulation lifecycle.

This page presents a high-level overview of gem5’s configuration infrastructure:
- Command-line option parsing and configuration parameters
- Python configuration scripts that define system topology and simulation modes
- System builders for different platforms and execution modes
- Memory system configuration, including classic caches and Ruby coherence protocol
- Instantiation of the configuration and simulation control mechanisms
- The modern gem5 Standard Library for building modular configurations

For details on the SimObject framework and parameter system, see [SimObject Framework and Parameters](#2.3). For the embedded Python runtime and import system, see [Python Embedding and Import System](#2.2). Topics like CPU models, memory hierarchy, and ISAs are covered in [CPU Models](#4), [Memory System](#5), and [ISA Support](#6).

---

## Configuration Architecture Overview

The gem5 configuration system consists of multiple conceptual phases:

1. **User Specification Phase**: Users provide inputs via command-line arguments and Python configuration scripts. These specify the desired simulation parameters and system components.

2. **Configuration Construction Phase**: Python scripts instantiate a hierarchy of SimObjects representing CPUs, memories, caches, buses, and devices.

3. **Instantiation Phase**: The SimObject hierarchy is converted into C++ simulation objects, and inter-object connections (e.g., ports) are resolved.

4. **Simulation Phase**: The simulation event queue drives execution, responding to exit events such as checkpoints, CPU switches, or simulation end.

The following diagram illustrates these phases and how key modules map to them:

```mermaid
graph TB
    subgraph "User Input Phase"
        CLI["Command-Line Arguments"]
        ConfigScript["Python Config Script<br/>(e.g., se.py, fs.py)"]
        OptionsParsing["Options.py<br/>addCommonOptions()<br/>addSEOptions()<br/>addFSOptions()"]
        
        CLI --> OptionsParsing
        ConfigScript --> SystemBuilders
    end
    
    subgraph "System Builder Layer"
        SystemBuilders["System Configuration"]
        FSConfig["FSConfig.py<br/>makeArmSystem()<br/>makeX86System()"]
        CacheConfig["CacheConfig.py<br/>config_cache()"]
        RubyConfig["Ruby.py<br/>create_system()"]
        Simulation["Simulation.py<br/>setCPUClass()<br/>run()"]
        
        SystemBuilders --> FSConfig
        SystemBuilders --> CacheConfig
        SystemBuilders --> RubyConfig
        SystemBuilders --> Simulation
    end
    
    subgraph "Python Object Construction"
        RootObj["Root SimObject"]
        SystemObj["System SimObject<br/>system.cpu<br/>system.membus<br/>system.mem_ranges"]
        CPUObjs["CPU SimObjects<br/>AtomicSimpleCPU<br/>TimingSimpleCPU<br/>O3CPU"]
        MemObjs["Memory SimObjects<br/>Caches hierarchy<br/>or Ruby coherent system"]
        
        FSConfig --> SystemObj
        CacheConfig --> MemObjs
        RubyConfig --> MemObjs
        Simulation --> CPUObjs
        SystemObj --> RootObj
        CPUObjs --> SystemObj
        MemObjs --> SystemObj
    end
    
    subgraph "Instantiation Phase"
        Instantiate["m5.instantiate()"]
        CppObjects["C++ Simulation Objects"]
        PortConnect["Port Connections"]
        
        RootObj --> Instantiate
        Instantiate --> CppObjects
        Instantiate --> PortConnect
    end
    
    subgraph "Simulation Phase"
        SimLoop["m5.simulate()"]
        EventQueue["Event Queue Processing"]
        ExitEvents["Exit Events<br/>Checkpoint<br/>CPU switch<br/>Completion"]
        
        CppObjects --> SimLoop
        SimLoop --> EventQueue
        EventQueue --> ExitEvents
        ExitEvents -.->|loop back| SimLoop
    end
    
    OptionsParsing --> SystemBuilders
```

**Diagram: Configuration System Architecture Overview**

Sources: [configs/common/Options.py:39-108](), [configs/common/FSConfig.py:41-80](), [configs/common/Simulation.py:40-95](), [src/python/gem5/simulate/simulator.py:56-105]()

---

## Configuration Files and Options

The module `configs/common/Options.py` centralizes command-line argument parsing using Python's `argparse`. It organizes options for general use and for specific simulation modes (Syscall Emulation (SE), Full System (FS)). Options cover CPUs, memory types, caches, devices, voltage/clock domains, and other simulation parameters.

Several custom `argparse.Action` classes provide inline help and listings of available CPUs, branch predictors, memory types, etc. Options include flags such as `--cpu-type`, `--num-cpus`, memory configuration options like `--mem-type`, `--mem-size`, and cache enabling flags `--caches`, `--l2cache`.

Although usage is shifting towards the object-oriented gem5 Standard Library, legacy configuration scripts still use these global options for compatibility.

| Option Category | Example Options               | Purpose                                |
|-----------------|------------------------------|--------------------------------------|
| CPU             | `--cpu-type`, `--num-cpus`   | Select CPU model and count            |
| Memory          | `--mem-type`, `--mem-size`   | Configure memory controller and size |
| Cache           | `--caches`, `--l2cache`      | Enable and configure cache hierarchy |

For comprehensive detail, see [Configuration Files and Options](#3.1).

Sources: [configs/common/Options.py:113-200]()

---

## System and Component Configuration

System builders orchestrate construction of complete simulated platforms. The `configs/common/FSConfig.py` module provides platform-specific system constructors such as:

- `makeArmSystem()` for ARM full system platforms
- `makeX86System()` for x86 full system platforms
- `makeSparcSystem()` for SPARC systems

These builders create system-level SimObjects, define address maps, I/O devices, memory ranges, and workloads. They produce a configured `System` object connected to caches, CPUs, buses, and peripherals.

Memory hierarchy configuration is managed separately:

- `configs/common/CacheConfig.py` handles cache creation and setup, including L1/L2 cache sizes, associativity, and prefetchers.
- `configs/common/MemConfig.py` creates DRAM or NVM controllers based on the options, managing channel interleaving and memory ranks.

This layered separation allows reuse of memory and cache configuration across different platforms.

```mermaid
graph LR
    subgraph "Full-System Configuration (FSConfig.py)"
        makeArm["makeArmSystem()"]
        makeX86["makeX86System()"]
        makeSparc["makeSparcSystem()"]
    end

    subgraph "Component Configuration"
        CacheConfig["CacheConfig.py<br/>config_cache()"]
        MemConfig["MemConfig.py<br/>config_mem()"]
    end

    makeArm --> CacheConfig
    makeX86 --> MemConfig
```

**Diagram: System Building Infrastructure**

Sources: [configs/common/FSConfig.py:115-128](), [configs/common/CacheConfig.py:78-121](), [configs/common/MemConfig.py:114-147]()

---

## Checkpointing and Simulation Control

gem5 simulation control is centered on the event-driven simulation loop, primarily invoked via `m5.simulate()` in Python or C++ simulation driver code. Control features include:

- **Checkpointing:** Allows saving and restoring simulator state for long simulations or fast-forwarding. Triggered manually or automatically at defined simulation ticks.
- **CPU Switching:** Supports running initial simulation phases with one CPU model (e.g., AtomicSimpleCPU for fast-forwarding) and later switching to a detailed CPU model (e.g., O3CPU) to improve efficiency.
- **Exit Events:** The simulation loop monitors exit events like checkpoint creation, CPU switches, or simulation completion to determine next steps.

The `configs/common/Simulation.py` module provides auxiliary functions such as `setCPUClass()` and checkpoint directory management.

| Feature         | Code Entity             | Description                         |
|-----------------|-------------------------|-----------------------------------|
| CPU Switching   | `m5.switchCpus()`       | Dynamically swap CPU models       |
| Checkpointing   | `m5.checkpoint()`       | Save simulation state to disk     |
| Simulation Loop | `m5.simulate()`         | Run C++ event driven simulation   |

For extensive details, see [Checkpointing and Simulation Control](#3.3).

Sources: [configs/common/Simulation.py:57-95](), [src/python/gem5/simulate/simulator.py:56-105](), [src/sim/pseudo_inst.cc:177-185]()

---

## gem5 Standard Library

As gem5 evolved, a modern Python-based standard library was introduced (`src/python/gem5`) that allows modular and object-oriented configuration of simulated systems. This approach replaces monolithic scripts with composable components.

Key classes include:

- `Board`: Abstract base class defining overall system topology
- `Processor`: Encapsulates CPU core(s) and thread context
- `CacheHierarchy`: Defines cache and memory system organization
- `Memory`: Represents DRAM and NVM controllers
- `Simulator`: Manages the simulation lifecycle including instantiation and control

Users build configurations by assembling these objects, allowing reusable, extensible, and clearer simulation descriptions.

```mermaid
graph TD
    subgraph "gem5 Standard Library (src/python/gem5)"
        SimulatorClass["Simulator class<br/>Manages execution loop"]
        Board["AbstractBoard<br/>Defines system topology"]
        Processor["Processor<br/>Manages CPU cores"]
        CacheHier["CacheHierarchy<br/>Defines memory nesting"]
        Memory["Memory<br/>Defines DRAM/NVM controllers"]
    end

    Board --> Processor
    Board --> CacheHier
    Board --> Memory
    SimulatorClass --> Board
```

**Diagram: Standard Library Component Model**

Sources: [src/python/gem5/simulate/simulator.py:56-105](), [src/python/gem5/simulate/exit_event.py:30-45]()

---

# Summary

The gem5 Configuration System integrates command-line option parsing, flexible Python configuration scripts, system and component builders, and control logic to deliver a powerful yet extensible simulation setup infrastructure. Legacy global option approaches coexist with the modern object-oriented gem5 Standard Library, providing users multiple paths tailored to their use cases. Instantiation bridges Python descriptions to C++ simulation objects, executed within the event-driven simulation loop supporting checkpointing and dynamic CPU model switching.

For detailed usages and advanced topics, see the child pages:
- [Configuration Files and Options](#3.1)
- [System and Component Configuration](#3.2)
- [Checkpointing and Simulation Control](#3.3)
- [gem5 Standard Library](#3.4)

---

# References

- configs/common/Options.py : 39-108, 113-200
- configs/common/FSConfig.py : 41-80, 115-128
- configs/common/Simulation.py : 40-95
- configs/common/CacheConfig.py : 78-121
- configs/common/MemConfig.py : 114-147
- src/python/gem5/simulate/simulator.py : 56-105
- src/python/gem5/simulate/exit_event.py : 30-45
- src/sim/pseudo_inst.cc : 177-185

---

