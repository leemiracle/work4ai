<!-- source: DeepWiki mcp.deepwiki.com · repo gem5/gem5 · page 1 Overview · fetched 2026-11-19 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/AGENTS.md](.github/AGENTS.md)
- [.github/copilot-instructions.md](.github/copilot-instructions.md)
- [AGENTS.md](AGENTS.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [RELEASE-NOTES.md](RELEASE-NOTES.md)
- [SConstruct](SConstruct)
- [TESTING.md](TESTING.md)
- [build_opts/NULL_ALL_RUBY](build_opts/NULL_ALL_RUBY)
- [build_tools/AGENTS.md](build_tools/AGENTS.md)
- [build_tools/marshal.py](build_tools/marshal.py)
- [configs/AGENTS.md](configs/AGENTS.md)
- [ext/testlib/__init__.py](ext/testlib/__init__.py)
- [ext/testlib/configuration.py](ext/testlib/configuration.py)
- [ext/testlib/fixture.py](ext/testlib/fixture.py)
- [ext/testlib/handlers.py](ext/testlib/handlers.py)
- [ext/testlib/helper.py](ext/testlib/helper.py)
- [ext/testlib/loader.py](ext/testlib/loader.py)
- [ext/testlib/log.py](ext/testlib/log.py)
- [ext/testlib/main.py](ext/testlib/main.py)
- [ext/testlib/query.py](ext/testlib/query.py)
- [ext/testlib/result.py](ext/testlib/result.py)
- [ext/testlib/runner.py](ext/testlib/runner.py)
- [ext/testlib/suite.py](ext/testlib/suite.py)
- [ext/testlib/terminal.py](ext/testlib/terminal.py)
- [ext/testlib/wrappers.py](ext/testlib/wrappers.py)
- [site_scons/AGENTS.md](site_scons/AGENTS.md)
- [site_scons/gem5_scons/__init__.py](site_scons/gem5_scons/__init__.py)
- [site_scons/gem5_scons/configure.py](site_scons/gem5_scons/configure.py)
- [site_scons/gem5_scons/defaults.py](site_scons/gem5_scons/defaults.py)
- [site_scons/gem5_scons/kconfig.py](site_scons/gem5_scons/kconfig.py)
- [src/Doxyfile](src/Doxyfile)
- [src/SConscript](src/SConscript)
- [src/arch/AGENTS.md](src/arch/AGENTS.md)
- [src/base/inet.cc](src/base/inet.cc)
- [src/base/inet.hh](src/base/inet.hh)
- [src/base/version.cc](src/base/version.cc)
- [src/cpu/AGENTS.md](src/cpu/AGENTS.md)
- [src/mem/AGENTS.md](src/mem/AGENTS.md)
- [src/mem/ruby/AGENTS.md](src/mem/ruby/AGENTS.md)
- [src/python/SConscript](src/python/SConscript)
- [src/python/embedded.cc](src/python/embedded.cc)
- [src/python/embedded.hh](src/python/embedded.hh)
- [src/python/gem5py.cc](src/python/gem5py.cc)
- [src/python/importer.cc](src/python/importer.cc)
- [src/python/importer.py](src/python/importer.py)
- [src/python/m5/SimObject.py](src/python/m5/SimObject.py)
- [src/python/m5/__init__.py](src/python/m5/__init__.py)
- [src/python/m5/event.py](src/python/m5/event.py)
- [src/python/m5/main.py](src/python/m5/main.py)
- [src/python/m5/objects/__init__.py](src/python/m5/objects/__init__.py)
- [src/python/m5/options.py](src/python/m5/options.py)
- [src/python/m5/proxy.py](src/python/m5/proxy.py)
- [src/python/m5/simulate.py](src/python/m5/simulate.py)
- [src/python/m5/ticks.py](src/python/m5/ticks.py)
- [src/python/m5/trace.py](src/python/m5/trace.py)
- [src/python/m5/util/__init__.py](src/python/m5/util/__init__.py)
- [src/python/m5/util/convert.py](src/python/m5/util/convert.py)
- [src/python/m5/util/dot_writer.py](src/python/m5/util/dot_writer.py)
- [src/python/m5/util/terminal.py](src/python/m5/util/terminal.py)
- [src/sim/drain.cc](src/sim/drain.cc)
- [src/sim/drain.hh](src/sim/drain.hh)
- [src/sim/init.cc](src/sim/init.cc)
- [src/sim/init.hh](src/sim/init.hh)
- [src/sim/main.cc](src/sim/main.cc)
- [src/sim/sim_object.cc](src/sim/sim_object.cc)
- [src/sim/sim_object.hh](src/sim/sim_object.hh)
- [src/sim/stat_register.hh](src/sim/stat_register.hh)
- [tests/.gitignore](tests/.gitignore)
- [tests/gem5/fixture.py](tests/gem5/fixture.py)
- [tests/gem5/suite.py](tests/gem5/suite.py)
- [tests/main.py](tests/main.py)
- [util/slicc](util/slicc)

</details>





## Purpose and Scope

gem5 is a modular, event-driven computer architecture simulator designed for computer architecture research and development. It enables flexible modeling of processors, memory systems, and system-on-chip (SoC) designs with detailed timing and behavior. As a cycle-accurate simulator, gem5 facilitates exploration of architectural trade-offs and performance evaluation across a wide array of hardware configurations.

This page provides a high-level introduction to gem5's architecture and core components, focusing on essential code entities that enable simulation. For detailed technical aspects and subsystem breakdowns, see the child pages:

- Build system and code generation: [Build System and Code Generation](#2)
- Configuration and setup: [Configuration System](#3)
- CPU models: [CPU Models](#4)
- Memory system: [Memory System](#5)
- ISA support: [ISA Support](#6)
- Execution modes: [Execution Modes](#7)

**Sources:** [SConstruct:43-67](), [src/sim/system.hh:74-75](), [src/python/m5/main.py:48-51]()

## Key Capabilities

gem5 offers broad computer architecture simulation features:

| Capability                  | Examples and Options                                                                                     |
|-----------------------------|--------------------------------------------------------------------------------------------------------|
| **Instruction Set Architectures (ISA)** | ARM (AArch32 and AArch64), x86-64, RISC-V, SPARC, MIPS, Power                                           |
| **CPU Models**               | AtomicSimpleCPU (functional model), TimingSimpleCPU (timing-accurate in-order), O3CPU (out-of-order), MinorCPU (in-order pipelined), KvmCPU (hardware virtualization) |
| **Memory Systems**           | Classic memory system (simple cache hierarchy), Ruby (detailed cache coherence protocols implementation) |
| **Cache Coherence Protocols** | MOESI, MESI, MI, CHI through Ruby protocol framework                                                      |
| **Execution Modes**          | Syscall Emulation (SE) for user-space applications, Full System (FS) for complete OS and hardware simulation |
| **Build Variants**           | Debug builds (full symbols, no optimization), Optimized builds (debug info with optimizations), Fast builds (fully optimized without debug) |

This flexibility allows users to simulate various processor designs, memory hierarchies, and system configurations with different levels of complexity and detail.

**Sources:** [SConstruct:111-155](), [src/python/SConscript:43-134](), [RELEASE-NOTES.md:13-82](), [src/base/version.cc:35-35]()

## System Architecture Overview

### Layered Architecture

gem5 bridges high-level Python configuration with low-level, performant C++ simulation infrastructure. Users interact via Python scripts that instantiate SimObject trees describing the system configuration. These configurations are compiled and embedded into the gem5 binary through the build process. The simulation proceeds as an event-driven loop querying the instantiated C++ objects.

```mermaid
graph TB
    subgraph "User Layer"
        ConfigScript["Python Configuration Script<br/>configs/example/*.py"]
        CLI["Command-line Arguments<br/>src/python/m5/options.py"]
    end
    
    subgraph "Configuration Layer"
        SimObjectDefs["SimObject Definitions<br/>m5.objects.*"]
        ParamSystem["Parameter System<br/>m5.params"]
        ConfigFile["Generated Config<br/>m5out/config.ini"]
    end
    
    subgraph "Build Layer"
        SCons["SCons Build System<br/>SConstruct"]
        CodeGen["Code Generation Pipeline<br/>marshal.py, sim_object_param_struct_hh.py, ISA parser"]
        Binary["gem5 Executable<br/>build/ARCH/gem5.opt"]
    end
    
    subgraph "Simulation Core"
        EventQueue["Event Queue<br/>src/python/m5/simulate.py"]
        SimObjectsCPP["C++ SimObject Instances<br/>src/sim/sim_object.cc"]
        Ports["Ports and Communication<br/>src/mem/port.hh"]
    end
    
    subgraph "Execution Subsystems"
        CPUs["CPU Models and Backends<br/>BaseCPU, O3CPU (src/cpu)"]
        MemoryHierarchy["Memory System<br/>PhysicalMemory, BaseCache"]
        ISA_Implementations["ISA Code<br/>src/arch/arm, x86, riscv, etc."]
        SystemLayer["System Abstraction<br/>src/sim/system.cc"]
    end
    
    ConfigScript --> SimObjectDefs
    CLI --> ParamSystem
    SimObjectDefs --> ConfigFile
    ParamSystem --> ConfigFile
    
    SCons --> CodeGen
    CodeGen --> Binary
    
    ConfigFile --> EventQueue
    Binary --> EventQueue
    EventQueue --> SimObjectsCPP
    SimObjectsCPP --> Ports
    
    Ports --> CPUs
    Ports --> MemoryHierarchy
    CPUs --> ISA_Implementations
    SystemLayer --> CPUs
    SystemLayer --> MemoryHierarchy
```

**Sources:** [SConstruct:1-155](), [src/SConscript:100-142](), [src/python/m5/SimObject.py:112-155](), [src/python/m5/main.py:67-180](), [src/sim/system.cc:167-210]()

### Core Component Mapping: Python Configuration to C++ Implementation

The following diagram illustrates the correspondence between Python-level configuration objects and their C++ simulation class implementations, emphasizing how configuration maps to simulation behavior.

```mermaid
graph LR
    subgraph "Configuration [Python]"
        Root_Py["Root Object<br/>m5.objects.Root"]
        System_Py["System<br/>m5.objects.System"]
        CPU_Py["CPU SimObjects<br/>AtomicSimpleCPU, O3CPU"]
        Mem_Py["Memory SimObjects<br/>PhysicalMemory, BaseCache"]
    end
    
    subgraph "Implementation [C++]"
        Root_CPP["Root Class<br/>src/sim/sim_object.cc"]
        System_CPP["System Class<br/>src/sim/system.cc"]
        BaseCPU_CPP["BaseCPU Abstract Class<br/>src/cpu/base.cc"]
        O3CPU_CPP["O3CPU Out-of-Order CPU<br/>src/cpu/o3/cpu.cc"]
        PhysMem_CPP["PhysicalMemory<br/>src/mem/physical.cc"]
        AbsMem_CPP["AbstractMemory<br/>src/mem/abstract_mem.cc"]
    end
    
    subgraph "Memory Transactions"
        Packet_CPP["Packet Class<br/>src/mem/packet.hh"]
        Request_CPP["Request Class<br/>src/mem/request.hh"]
    end
    
    Root_Py --> Root_CPP
    System_Py --> System_CPP
    CPU_Py --> BaseCPU_CPP
    CPU_Py --> O3CPU_CPP
    Mem_Py --> AbsMem_CPP
    AbsMem_CPP --> PhysMem_CPP
    
    BaseCPU_CPP --> Packet_CPP
    PhysMem_CPP --> Packet_CPP
    Packet_CPP --> Request_CPP
```

**Sources:** [src/python/m5/SimObject.py:112-130](), [src/sim/system.cc:167-210](), [src/mem/physical.cc:79-110](), [src/mem/abstract_mem.cc:1-50](), [src/sim/system.hh:167-210]()

## Build and Execution Flow

### Build Process

gem5 employs the **SCons** build system, orchestrated by the top-level `SConstruct` file, to compile C++ sources, generate simulation parameter code, and embed Python modules into the binary.

Key build aspects:

- **Python Embedding:** Python config scripts are marshalled into bytecode and embedded into C++ source files for tight integration [src/SConscript:123-139]().
- **SimObject Code Generation:** Python-defined SimObjects are analyzed to generate C++ header files describing parameters and ports [src/SConscript:160-180]().
- **ISA Parser and Binding Generation:** ISA descriptions are parsed to generate decoders and instruction microarchitecture classes.
- **Build Variants:** Release, debug, and other build variants support development and deployment needs.

This pipeline allows gem5 to deliver a single executable that combines C++ simulation engines with embedded Python-configured hardware components.

**Sources:** [SConstruct:1-155](), [src/SConscript:84-155](), [build_tools/marshal.py:1-50]()

### Simulation Execution Flow

1. **Initialization:** The Python `main.py` script parses command-line arguments and sets up the configuration environment for simulation [src/python/m5/main.py:67-180]().
2. **Configuration:** User Python scripts instantiate and configure SimObject hierarchies defining CPUs, caches, memories, and system properties.
3. **Instantiation:** Calling `m5.instantiate()` (in `simulate.py`) creates C++ simulation class instances and connects their ports [src/python/m5/simulate.py:161-166]().
4. **State Setup:** If restoring from a checkpoint, state is loaded via `loadState()`. Otherwise, initialization of all components occurs via `initState()` [src/python/m5/simulate.py:187-194]().
5. **Simulation Run:** The event-driven simulation kernel runs until completion or an exit event, servicing timer events, capturing statistics, and updating state [src/python/m5/simulate.py:53-62]().

**Sources:** [src/python/m5/main.py:39-225](), [src/python/m5/simulate.py:77-200](), [src/python/m5/SimObject.py:72-110]()

## Core Simulation Infrastructure

### SimObject Framework

The **SimObject** class hierarchy constitutes gem5's primary component model for CPU cores, caches, buses, devices, and other hardware elements.

- **Python Side:** The `MetaSimObject` metaclass controls SimObject class creation, enforcing parameter types and Python attribute mapping [src/python/m5/SimObject.py:132-155]().
- **C++ Side:** The `SimObject` C++ class implements simulation features such as initialization, statistics registration (`regStats`), checkpoint support, and deserialization [src/sim/sim_object.hh:1-50]() and [src/sim/sim_object.cc:1-50]() (not shown).
- **Parameterized Configuration:** Python attribute assignments on SimObject classes correspond directly to SimObject parameters checked at configuration time, providing a high-level, type-safe modeling interface for simulation components.

This framework enables a consistent and extensible method for defining new components and simulation entities with parameters, ports, and statistics.

**Sources:** [src/python/m5/SimObject.py:1-155](), [src/sim/sim_object.cc:1-50](), [src/SConscript:142-160]()

### System and Memory Management

The `System` SimObject represents the simulated computer system that includes CPUs, memory, devices, and interconnects.

- **Physical Memory:** The `PhysicalMemory` class implements simulated RAM, commonly using host memory mapped via `mmap()` for efficiency [src/mem/physical.cc:79-110]().
- **Thread Contexts:** `System::Threads` manages execution contexts for multiple CPUs, including activation, suspension, and scheduling [src/sim/system.cc:70-105]().
- **Memory Modes:** The system supports different memory modes like `Atomic` and `Timing`, which impact simulation fidelity by changing access abstractions [src/sim/system.hh:121-155]().

These layered abstractions enable gem5 to flexibly simulate architectures ranging from functional performance models to cycle-accurate systems with intricate memory hierarchies.

**Sources:** [src/sim/system.cc:167-210](), [src/sim/system.hh:121-155](), [src/mem/physical.cc:38-132]()

## Major Subsystems

### CPU and ISA

gem5 implements a modular CPU architecture supporting a variety of CPU models and instruction sets:

- A **decoupled CPU-ISA interface** separates generic CPU simulation logic (`BaseCPU`) from ISA-specific decoders and state implementations.
- Major CPU models include the simple timing/simple atomic models and detailed out-of-order microarchitectures.
- Recent additions include the **Arm Neoverse V2 CPU model**, a decoupled front-end with fetch-directed prefetching, and enhancements in branch predictors as noted in the recent release notes [RELEASE-NOTES.md:13-57]().

### Memory Hierarchy

The memory system revolves around **Packet** and **Request** abstractions, flowing through ports connecting caches, memory controllers, and devices:

- **Classic cache hierarchy** models caches and memory controllers with latency and coherence protocols.
- **Ruby memory system** supports detailed cache coherence protocols implemented via the SLICC language.
- **Walk caches** explicitly model page table walk caches to improve memory-level parallelism.

These components allow detailed timing simulation of complex memory systems matched to modern architectures.

**Sources:** [src/mem/physical.cc:1-132](), [RELEASE-NOTES.md:38-57](), [src/python/SConscript:71-126]()

---

This overview outlines gem5's fundamental structure, capabilities, and code entity mappings, providing context for exploring its extensive features through dedicated subsystem documentation.

For practical instructions on building and running gem5, see [Getting Started](#1.1).

For a detailed map of the source tree and external dependencies, see [Repository Layout and External Dependencies](#1.2).

---

