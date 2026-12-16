<!-- source: DeepWiki mcp.deepwiki.com · repo s5z/zsim · page 1 Overview · fetched 2026-11-22 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [README.md](README.md)
- [SConstruct](SConstruct)
- [misc/Vagrantfile](misc/Vagrantfile)
- [src/zsim.cpp](src/zsim.cpp)

</details>



zsim is a fast and accurate x86-64 simulator designed to model modern computer architectures with a focus on memory hierarchies and large, heterogeneous systems. Originally developed to evaluate ZCache (hence the name), zsim has evolved into a comprehensive microarchitectural simulation platform capable of simulating thousand-core systems with high performance and accuracy.

This page provides a high-level overview of zsim's architecture, simulation methodology, and key components. For detailed information about specific subsystems, please refer to their dedicated wiki pages.

## Purpose and Key Features

zsim is built with three primary goals:
- **Speed**: Achieves hundreds of millions of instructions per second on modern multicore hosts
- **Simplicity**: Clean architecture with well-defined interfaces between components
- **Accuracy**: Validated against real systems, with configurable precision/performance tradeoffs

Key features that distinguish zsim from other simulators:

- **Parallel simulation**: Scales almost linearly with simulated core count
- **Dynamic Binary Translation (DBT)**: Uses Intel PIN for high-performance instruction instrumentation
- **Phase-based execution**: Alternates between application execution (bound phase) and contention simulation (weave phase)
- **Hardware-validated**: Core models and memory hierarchies validated against real systems

Sources: [README.md:4-11](), [README.md:13-14]()

## High-Level Architecture

The following diagram illustrates the main components of zsim and their relationships:

```mermaid
graph TD
    subgraph "User Interaction"
        UserInput["User Input"] -->|"Config File"| Harness
        UserInput -->|"Commands"| Apps["Applications"]
    end

    subgraph "Simulator Control"
        Harness["zsim Harness Process"]
        Harness -->|"Creates"| SharedMem["Shared Memory Segment"]
        Harness -->|"Launches"| PinProcesses["PIN Processes"]
        Harness -->|"Monitors"| Deadlocks["Deadlock Detection"]
    end

    subgraph "Simulation Core"
        PinProcesses -->|"Instruments"| Apps
        PinProcesses -->|"Loads"| LibZSim["libzsim.so"]
        LibZSim -->|"Core Logic"| ZSim["zsim.cpp Core Logic"]
        ZSim -->|"Uses"| SlabAlloc["Memory Allocation"]
        ZSim -->|"Uses"| EventRec["Event Recording"]
        ZSim -->|"Controls"| CoreModel["Core Models"]
        ZSim -->|"Manages"| CacheHier["Cache Hierarchy"]
    end

    subgraph "Key Subsystems"
        VirtSys["Virtualization System"]
        VirtSys -->|"Handles"| SyscallVirt["System Call Virtualization"]
        VirtSys -->|"Provides"| TimeVirt["Time Virtualization"]
        
        ProcTree["Process Tree"]
        ProcTree -->|"Manages"| Processes["Process Configuration"]
        
        ThreadSched["Thread Scheduler"]
        ThreadSched -->|"Schedules"| Threads["Thread Execution"]
        
        StatsSys["Statistics System"]
        StatsSys -->|"Exports"| HDF5["HDF5 Statistics"]
    end

    ZSim --> VirtSys
    ZSim --> ProcTree
    ZSim --> ThreadSched
    ZSim --> StatsSys
```

Sources: [src/zsim.cpp:27-28](), [README.md:172-176](), [src/zsim.cpp:96-98]()

## Simulation Execution Flow

zsim employs a phase-based simulation approach that separates application execution from contention simulation:

```mermaid
flowchart TD
    subgraph "Phase-Based Simulation"
        Start["Simulation Start"] --> Init["Initialize Simulator"]
        Init --> BoundPhase["Bound Phase\n(Application Execution)"]
        BoundPhase --> WeavePhase["Weave Phase\n(Contention Simulation)"]
        WeavePhase --> CheckTerm{"Check\nTermination"}
        CheckTerm -->|"Continue"| BoundPhase
        CheckTerm -->|"End"| Finish["Simulation End"]
    end

    subgraph "Bound Phase Details"
        BoundPhase -.- PIN["PIN Instrumentation"]
        PIN -->|"Instruments"| Instr["Application Instructions"]
        Instr -->|"Generate"| Events["Memory Access Events"]
        Events -->|"Record"| Queue["Event Queue"]
    end

    subgraph "Weave Phase Details"
        WeavePhase -.- ContentionSim["Contention Simulator"]
        Queue -->|"Process"| ContentionSim
        ContentionSim -->|"Update"| Timing["Component Timing Models"]
        ContentionSim -->|"Collect"| Stats["Statistics"]
    end
```

Sources: [src/zsim.cpp:470-496](), [README.md:142-150]()

## Key Components

### Harness Process

The zsim harness (`zsim`) is the main control process that sets up and manages the simulation:

- Creates shared memory segments for inter-process communication
- Launches PIN processes that perform the actual simulation
- Monitors for deadlocks and ensures proper termination
- Handles signal processing and cleanup

Sources: [README.md:172-176](), [src/zsim.cpp:69-83]()

### PIN Instrumentation

zsim uses Intel PIN as its dynamic binary instrumentation framework:

- Instruments application code at runtime without requiring recompilation
- Intercepts memory accesses, branches, and other relevant instructions
- Redirects execution to simulation handlers
- Supports system call virtualization and time manipulation

PIN instruments various types of instructions through specialized analysis functions:

| Instruction Type | Handler Function | Purpose |
|------------------|------------------|---------|
| Memory Loads | `IndirectLoadSingle` | Simulate cache accesses for reads |
| Memory Stores | `IndirectStoreSingle` | Simulate cache accesses for writes |
| Basic Blocks | `IndirectBasicBlock` | Track instruction execution |
| Branches | `IndirectRecordBranch` | Model branch prediction |
| System Calls | `SyscallEnter/Exit` | Virtualize system call behavior |

Sources: [src/zsim.cpp:533-617](), [src/zsim.cpp:167-192]()

### Core Models

zsim provides multiple core models with different performance/accuracy tradeoffs:

- **Simple Core**: Basic timing model with fixed IPC
- **Out-of-Order Core**: Detailed model with pipeline stages, reordering, and branch prediction

Core models handle instruction execution events and produce memory access events that feed into the memory hierarchy. For more details on core models, see [Core Models](#3).

Sources: [src/zsim.cpp:114-130]()

### Memory Hierarchy

The memory hierarchy simulation is one of zsim's strengths:

- **Cache Hierarchy**: Configurable multi-level cache hierarchy with coherence protocols
- **Memory Controllers**: Models DRAM timing and contention
- **Cache Coherence**: MESI protocol implementation

For more details on the memory hierarchy, see [Memory Hierarchy](#4).

Sources: [README.md:7-9]()

## Simulation Methodology

zsim employs a unique simulation methodology that separates execution into distinct phases:

### Bound Phase

During the bound phase:
- Application code executes natively through PIN instrumentation
- Memory events are recorded but not immediately simulated
- Event recording uses a fast, lock-free mechanism
- Application threads run in parallel, maximizing simulation speed

### Weave Phase

During the weave phase:
- Recorded events are processed to model timing effects
- Contention for shared resources is simulated
- Cache coherence is resolved
- Statistics are updated

This separation allows zsim to achieve high performance while maintaining accuracy. The bound and weave phases alternate throughout the simulation.

Sources: [src/zsim.cpp:470-496](), [README.md:142-150]()

## Process Management

zsim can simulate multiple processes and threads:

- **Process Tree**: Manages the hierarchy of simulated processes
- **Thread Scheduler**: Schedules threads across simulated cores
- **System Call Virtualization**: Intercepts and handles system calls

These components work together to provide a realistic simulation environment for multi-process, multi-threaded applications.

For more details on process management, see [Process Management](#5).

Sources: [src/zsim.cpp:805-951](), [README.md:156-170]()

## Memory Management

zsim implements a sophisticated memory management system for the simulator itself:

- **Global Heap**: Shared memory segment accessible by all simulator processes
- **Slab Allocator**: Efficient memory allocation for frequently-created objects
- **STL Containers**: Custom STL container implementations that use the global heap

This design enables efficient communication between simulator components while avoiding the overhead of traditional inter-process communication mechanisms.

Sources: [README.md:156-170]()

## Statistics Collection

zsim provides comprehensive statistics collection capabilities:

- Periodic statistics dumping during simulation
- End-of-simulation summary statistics
- HDF5 output format for post-processing
- Custom filters for focusing on specific metrics

For more details on statistics collection, see [Statistics Collection](#7).

Sources: [README.md:200-202]()

## Setup and Configuration

zsim is configured through a hierarchical configuration file system:

- System configuration (cores, caches, etc.)
- Simulation parameters (phase length, statistics collection, etc.)
- Process configuration (applications to run)

For detailed setup instructions and configuration options, see [Building and Running zsim](#8).

Sources: [README.md:44-96](), [README.md:204-226](), [SConstruct:3-231]()

## Extensibility

zsim's modular design makes it easy to extend with new features:

- Add new core models
- Implement alternative cache coherence protocols
- Develop custom memory controllers
- Create specialized statistics collectors

This extensibility has enabled researchers to use zsim for a wide range of computer architecture studies.

Sources: [README.md:228-246]()

---

