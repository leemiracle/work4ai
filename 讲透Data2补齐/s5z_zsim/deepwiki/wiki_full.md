# Page: Overview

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

# Page: System Architecture

# System Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/init.cpp](src/init.cpp)
- [src/str.h](src/str.h)
- [src/zsim.cpp](src/zsim.cpp)
- [src/zsim.h](src/zsim.h)
- [src/zsim_harness.cpp](src/zsim_harness.cpp)

</details>



This document provides an overview of the high-level architecture of zsim, explaining the core components that make up the simulator and how they interact with each other. It describes the main elements of the system's design, from the harness process to the PIN instrumentation framework, and how these components work together to enable accurate microarchitectural simulation.

For details on the core simulation loop and phase-based execution model, see [Core Simulation Loop](#2.1). For information about memory allocation and event recording, see [Memory Allocation and Event Recording](#2.2).

## Simulator Overview

zsim is a fast x86-64 microarchitectural simulator designed to evaluate memory hierarchies and large systems. It uses the PIN dynamic binary instrumentation framework to analyze application binaries at runtime, and employs a phase-based simulation approach to model timing accurately while maintaining high performance.

```mermaid
graph TD
    subgraph "zsim Structure"
        Harness["Harness Process<br>(zsim_harness.cpp)"] -->|"Creates"| SHM["Shared Memory"]
        Harness -->|"Launches"| PinProc["PIN Processes<br>(pin.H)"]
        Harness -->|"Monitors"| DeadDet["Deadlock Detection"]
        
        PinProc -->|"Loads"| LibZsim["libzsim.so<br>(zsim.cpp)"]
        PinProc -->|"Instruments"| AppCode["Application Code"]
        
        LibZsim -->|"Creates"| ZInfo["Global State<br>(GlobSimInfo)"]
        LibZsim -->|"Initializes"| System["System Components<br>(init.cpp)"]
        
        SHM -->|"Contains"| ZInfo
        
        System -->|"Contains"| Cores["Core Models"]
        System -->|"Contains"| MemHier["Memory Hierarchy"]
        System -->|"Contains"| ProcTree["Process Tree"]
        System -->|"Contains"| Sched["Scheduler"]
        System -->|"Contains"| Stats["Statistics"]
        System -->|"Contains"| VirtSys["Virtualization"]
    end
```

Sources: [src/zsim_harness.cpp:26-29](), [src/zsim.cpp:27-28](), [src/zsim.h:75-184]()

## Harness Process

The harness process is the main control process that manages the entire simulation. It is responsible for creating the shared memory segment, launching PIN processes, monitoring their execution, and handling process termination.

### Key Functions:

1. **Initialization**:
   - Processes command-line arguments and configuration file
   - Creates global shared memory segment used for inter-process communication
   - Sets up signal handlers for graceful termination

2. **Process Management**:
   - Launches child PIN processes that will instrument and execute applications
   - Monitors child processes for completion or abnormal termination
   - Handles process restart if configured to do so

3. **Simulation Control**:
   - Detects deadlocks in the simulation
   - Provides heartbeat status updates
   - Handles termination conditions

```mermaid
sequenceDiagram
    participant User
    participant Harness as "Harness Process"
    participant PIN as "PIN Process"
    participant App as "Application"
    
    User->>Harness: Run with config file
    activate Harness
    Harness->>Harness: Parse config
    Harness->>Harness: Create shared memory
    Harness->>+PIN: Launch with application
    PIN->>+App: Instrument and execute
    
    loop Simulation Progress
        Harness->>Harness: Monitor for deadlocks
        Harness->>Harness: Print heartbeat
        
        App->>PIN: Execute instructions
        PIN->>Harness: Update simulation state
    end
    
    App->>-PIN: Exit
    PIN->>-Harness: Child process done
    
    Harness->>Harness: Finalize statistics
    deactivate Harness
```

Sources: [src/zsim_harness.cpp:309-476](), [src/zsim_harness.cpp:200-230](), [src/zsim_harness.cpp:233-306]()

## PIN Instrumentation and Execution Flow

zsim uses PIN to instrument applications, injecting analysis routines that capture memory accesses, branch instructions, and basic blocks. The instrumented application communicates with the simulator through function pointers and shared memory.

### Instrumentation Process:

1. **PIN Tool Loading**: 
   - PIN loads the application binary and the zsim PIN tool
   - The zsim PIN tool initializes the simulation environment

2. **Instruction Instrumentation**:
   - PIN injects analysis calls before memory operations (loads/stores)
   - Basic block execution is captured for timing simulation
   - Special instructions (like CPUID, RDTSC) are intercepted and virtualized

3. **Analysis Routines**:
   - Function pointers are used to redirect analysis calls to appropriate handlers
   - Different function pointers are used depending on simulation state (normal, fast-forward, etc.)

```mermaid
flowchart TD
    PIN["PIN Process"] -->|"Loads"| App["Application Binary"]
    PIN -->|"Loads"| ZSimTool["zsim PIN Tool"]
    
    subgraph "Instrumentation"
        ZSimTool -->|"Instruments"| MemOps["Memory Operations"]
        ZSimTool -->|"Instruments"| BBLs["Basic Blocks"]
        ZSimTool -->|"Instruments"| Branches["Branch Instructions"]
        ZSimTool -->|"Instruments"| SpecialInst["Special Instructions<br>(CPUID, RDTSC)"]
    end
    
    subgraph "Analysis Routines"
        MemOps -->|"Invoke"| MemHandlers["Memory Access Handlers"]
        BBLs -->|"Invoke"| BBLHandler["Basic Block Handler"]
        Branches -->|"Invoke"| BranchHandler["Branch Recorder"]
        SpecialInst -->|"Invoke"| SpecialHandler["Special Instruction Handlers"]
    end
    
    subgraph "Simulation Core"
        MemHandlers -->|"Update"| CacheSim["Cache Simulation"]
        BBLHandler -->|"Update"| CoreModel["Core Model"]
        BranchHandler -->|"Update"| BPred["Branch Prediction"]
        SpecialHandler -->|"Virtual"| VirtSys["System Virtualization"]
        
        CoreModel -->|"Records"| Events["Event Recording"]
        Events -->|"Schedules"| EventQueue["Event Queue"]
    end
```

Sources: [src/zsim.cpp:533-617](), [src/zsim.cpp:166-246](), [src/zsim.cpp:619-802]()

## Global Simulation State

The global simulation state is maintained in a shared memory segment accessible by all processes. This state is encapsulated in the `GlobSimInfo` structure, which contains pointers to all major simulation components and configuration parameters.

Key components in the global state:

1. **System Configuration**:
   - Number of cores, line size, phase length
   - Frequency, termination conditions
   - Flags for various simulation options

2. **Component References**:
   - Pointers to core models
   - Event queue and scheduler
   - Contention simulation
   - Statistics collection infrastructure

3. **Simulation Progress**:
   - Current phase, cycle counts
   - Process and thread status
   - Synchronization locks

```mermaid
classDiagram
    class GlobSimInfo {
        uint32_t numCores
        uint32_t lineSize
        Core** cores
        EventQueue* eventQueue
        Scheduler* sched
        uint32_t numDomains
        ContentionSim* contentionSim
        EventRecorder** eventRecorders
        uint32_t phaseLength
        uint32_t statsPhaseInterval
        uint64_t numPhases
        uint64_t globPhaseCycles
        ProcessTreeNode* procTree
        ProcessTreeNode** procArray
        StatsBackend* periodicStatsBackend
        volatile uint32_t globalActiveProcs
    }
    
    GlobSimInfo "1" --> "many" Core
    GlobSimInfo "1" --> "1" EventQueue
    GlobSimInfo "1" --> "1" Scheduler
    GlobSimInfo "1" --> "1" ContentionSim
    GlobSimInfo "1" --> "many" EventRecorder
    GlobSimInfo "1" --> "1" ProcessTreeNode
```

Sources: [src/zsim.h:75-184](), [src/zsim.cpp:98]()

## Simulation Initialization

The simulation is initialized through a carefully structured process that builds the simulated system components according to the configuration file. This includes constructing the cache hierarchy, core models, memory controllers, and establishing connections between components.

### Initialization Process:

1. **Configuration Parsing**:
   - Read the configuration file
   - Extract system parameters (cores, caches, memory)

2. **Memory Structure Creation**:
   - Create global memory segment
   - Initialize memory allocation system

3. **Component Initialization**:
   - Build cache hierarchy (from LLC up to L1)
   - Create memory controllers
   - Instantiate core models
   - Connect cores to caches

4. **Statistics Setup**:
   - Initialize statistics collection
   - Set up periodic and eventual stats backends

```mermaid
flowchart TD
    subgraph "Initialization Sequence"
        Config["Parse Configuration File"]
        GlobalMem["Create Global Memory"]
        InitStats["Initialize Statistics"]
        
        Config --> GlobalMem
        GlobalMem --> CacheInit["Initialize Cache Hierarchy"]
        CacheInit --> MemCtrlInit["Initialize Memory Controllers"]
        MemCtrlInit --> CoreInit["Initialize Core Models"]
        CoreInit --> ConnectComponents["Connect Components"]
        ConnectComponents --> InitVirt["Initialize Virtualization"]
        InitVirt --> InitStats
    end
    
    subgraph "Cache Hierarchy Construction"
        LLC["Build LLC"]
        LLC --> L2["Build L2 Caches"]
        L2 --> L1["Build L1 Caches"]
        L1 --> CoreConn["Connect to Cores"]
    end
    
    CacheInit --> LLC
```

Sources: [src/init.cpp:422-779](), [src/init.cpp:80-370](), [src/zsim_harness.cpp:358-396]()

## Process and Thread Management

zsim simulates multiple processes and threads, maintaining a process tree structure and providing scheduling services. This enables accurate simulation of multi-process and multi-threaded applications.

### Process Structure:

1. **Process Tree**:
   - Hierarchical representation of processes
   - Tracks parent-child relationships
   - Manages process configuration

2. **Thread Management**:
   - Thread creation and termination handling
   - Thread-to-core mapping
   - Context switching simulation

3. **Scheduling**:
   - Core allocation to threads
   - Thread synchronization
   - Deadlock detection

```mermaid
graph TD
    subgraph "Process Management"
        ProcTree["Process Tree"] -->|"Contains"| ProcNodes["Process Nodes"]
        ProcNodes -->|"Has Children"| ChildProcs["Child Processes"]
        ProcNodes -->|"Maintains"| CoreMask["Core Mask"]
        ProcNodes -->|"Controls"| FFPolicy["Fast-Forward Policy"]
    end
    
    subgraph "Thread Management"
        Sched["Scheduler"] -->|"Manages"| RunQ["Run Queue"]
        Sched -->|"Manages"| SleepQ["Sleep Queue"]
        Sched -->|"Handles"| CtxSwitch["Context Switch"]
        Sched -->|"Detects"| Deadlock["Deadlock"]
    end
    
    subgraph "Core Assignment"
        Thread["Thread"] -->|"Assigned to"| Core["Core"]
        Core -->|"Has"| FilterCache["Filter Cache"]
        Core -->|"Executes"| BBL["Basic Blocks"]
    end
    
    ProcTree --> Sched
    Sched --> Thread
```

Sources: [src/zsim.cpp:807-951](), [src/zsim.cpp:138-521]()

## Phase-Based Simulation

zsim uses a phase-based simulation approach to achieve high performance while maintaining accuracy. The simulation alternates between bound and weave phases:

1. **Bound Phase**:
   - Application code executes at near-native speed
   - Memory accesses and basic blocks are recorded
   - Events are collected but not fully simulated

2. **Weave Phase**:
   - Collected events are processed
   - Contention is simulated
   - Timing models are updated

This approach allows zsim to parallelize the simulation across multiple cores, achieving high performance even when simulating many-core systems.

```mermaid
sequenceDiagram
    participant App as "Application"
    participant Core as "Core Model"
    participant EventRec as "Event Recorder"
    participant EventQ as "Event Queue"
    participant ContentionSim as "Contention Simulator"
    
    Note over App, ContentionSim: Bound Phase
    
    loop Bound Phase
        App->>Core: Execute Basic Block
        Core->>EventRec: Record Memory Access
        EventRec->>EventQ: Create Timing Event
    end
    
    Note over App, ContentionSim: Weave Phase
    
    loop Weave Phase
        EventQ->>ContentionSim: Process Events
        ContentionSim->>ContentionSim: Simulate Contention
        ContentionSim->>Core: Update Timing Model
    end
    
    Note over App, ContentionSim: End of Phase Actions
    ContentionSim->>ContentionSim: Check Termination
    ContentionSim->>EventQ: Tick
```

Sources: [src/zsim.cpp:472-496](), [src/zsim.cpp:499-521]()

## Virtualization Layer

zsim implements a virtualization layer to intercept and modify system calls and special instructions. This allows for deterministic execution and proper time virtualization.

### Virtualization Components:

1. **System Call Interception**:
   - Capture system calls before and after execution
   - Virtualize time-related system calls
   - Handle file system operations

2. **VDSO/VSYSCALL Interception**:
   - Intercept virtual dynamic shared object calls
   - Handle time-related functions (gettimeofday, clock_gettime)
   - Provide virtualized CPU information

3. **Special Instruction Handling**:
   - Intercept and virtualize CPUID instruction
   - Handle RDTSC for deterministic time readings

```mermaid
flowchart TD
    App["Application"] -->|"Executes"| SyscallInst["Syscall Instruction"]
    App -->|"Calls"| VdsoFunc["VDSO Function"]
    App -->|"Executes"| CpuId["CPUID/RDTSC"]
    
    SyscallInst -->|"Intercepted by"| SyscallEnter["SyscallEnter Handler"]
    SyscallEnter -->|"Virtualizes"| SyscallProcess["Process Syscall"]
    SyscallProcess -->|"Returns via"| SyscallExit["SyscallExit Handler"]
    
    VdsoFunc -->|"Instrumented by"| VdsoInstr["VdsoInstrument"]
    VdsoInstr -->|"Captures"| VdsoEntry["Entry Point"]
    VdsoEntry -->|"Virtualizes via"| VdsoRet["Return Point"]
    
    CpuId -->|"Intercepted by"| FakeCpuid["FakeCPUIDPre/Post"]
    
    subgraph "Virtualization Types"
        TimeVirt["Time Virtualization"]
        FSVirt["File System Virtualization"]
        CpuVirt["CPU Info Virtualization"]
    end
    
    SyscallProcess -->|"Uses"| TimeVirt
    SyscallProcess -->|"Uses"| FSVirt
    VdsoRet -->|"Uses"| TimeVirt
    FakeCpuid -->|"Uses"| CpuVirt
```

Sources: [src/zsim.cpp:619-802](), [src/zsim.cpp:585-598](), [src/zsim.cpp:889-951]()

## Fast-Forwarding and Instrumentation

zsim supports fast-forwarding, which allows parts of the simulation to execute without detailed modeling to speed up simulation. There are two main types of fast-forwarding:

1. **Basic Fast-Forwarding**:
   - Minimal instrumentation during fast-forward regions
   - Tracks basic blocks to detect end of fast-forward
   - No timing simulation during fast-forward

2. **Instruction-Based Fast-Forwarding (FFI)**:
   - Tracks instruction counts during fast-forward
   - Switches between normal and fast-forward modes based on instruction counts
   - Maintains consistent state across transitions

```mermaid
stateDiagram-v2
    [*] --> Normal
    
    state Normal {
        [*] --> DetailedSim
        DetailedSim --> BoundPhase
        BoundPhase --> WeavePhase
        WeavePhase --> BoundPhase
    }
    
    Normal --> FastForward: EnterFastForward()
    FastForward --> Normal: ExitFastForward()
    
    state FastForward {
        [*] --> FFICheck
        FFICheck --> FFIExecute: CountInstructions
        FFIExecute --> FFICheck
    }
    
    FastForward --> [*]: SimEnd()
    Normal --> [*]: SimEnd()
```

Sources: [src/zsim.cpp:380-408](), [src/zsim.cpp:249-378]()

## Statistics Collection

zsim includes a comprehensive statistics collection system to gather performance metrics and simulation results.

### Statistics Components:

1. **Statistics Hierarchy**:
   - Tree-based structure of statistics
   - Aggregation of counters across components
   - Filtering capabilities for specific metrics

2. **Statistics Backends**:
   - HDF5 format for efficient storage
   - Text output for human readability
   - Periodic and end-of-simulation dumps

3. **Performance Profiling**:
   - Breakdown of simulation time (bound, weave, etc.)
   - Heartbeat information for monitoring progress
   - Process-specific statistics

```mermaid
graph TD
    subgraph "Statistics Hierarchy"
        RootStat["Root Stat"] --> CoreStats["Core Stats"]
        RootStat --> CacheStats["Cache Stats"]
        RootStat --> MemStats["Memory Stats"]
        RootStat --> ProcStats["Process Stats"]
        RootStat --> SimStats["Simulator Stats"]
        
        CoreStats --> C0["Core 0"]
        CoreStats --> C1["Core 1...n"]
        
        CacheStats --> L1i["L1i Caches"]
        CacheStats --> L1d["L1d Caches"]
        CacheStats --> L2["L2 Caches"]
        CacheStats --> L3["L3 Cache"]
    end
    
    subgraph "Statistics Backends"
        RootStat --> PeriodicHDF5["Periodic HDF5"]
        RootStat --> EventualHDF5["Eventual HDF5"]
        RootStat --> CompactHDF5["Compact HDF5"]
        RootStat --> TextOutput["Text Output"]
    end
```

Sources: [src/init.cpp:780-855](), [src/zsim_harness.cpp:200-230]()

## Conclusion

zsim's architecture is designed to provide a balance between simulation accuracy and performance. Its key design elements:

1. **Process-Based Structure**: Separate harness and PIN processes for robustness
2. **Shared Memory**: Efficient communication between processes
3. **Phase-Based Simulation**: Bound/weave phases to enable parallelism
4. **Virtualization Layer**: Deterministic execution through system call interception
5. **Flexible Core Models**: Support for different levels of simulation detail

This architecture enables zsim to efficiently simulate complex systems with thousands of cores while providing accurate microarchitectural modeling.

Sources: [src/zsim.cpp:27-28](), [src/zsim_harness.cpp:26-29]()

---

# Page: Core Simulation Loop

# Core Simulation Loop

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/event_recorder.h](src/event_recorder.h)
- [src/profile_stats.h](src/profile_stats.h)
- [src/slab_alloc.h](src/slab_alloc.h)
- [src/timing_event.h](src/timing_event.h)
- [src/zsim.cpp](src/zsim.cpp)

</details>



This page describes the main simulation loop in zsim, explaining how the system alternates between application execution and timing simulation via its "bound-weave" approach. This is a key architectural pattern in zsim that enables efficient parallel simulation of large multi-core systems. For information about memory allocation and event management used by the loop, see [Memory Allocation and Event Recording](#2.2).

## Simulation Phases Overview

zsim employs a two-phase simulation approach to efficiently model system behavior. Each iteration of simulation switches between a "bound phase" where application instructions are executed and events are recorded, and a "weave phase" where timing and contention are simulated.

```mermaid
flowchart LR
    subgraph "Simulation Cycle"
        direction LR
        BoundPhase["Bound Phase
        (Application Execution)"]
        WeavePhase["Weave Phase
        (Contention Simulation)"]
        
        BoundPhase --> |"Record Events"| WeavePhase
        WeavePhase --> |"Next Phase"| BoundPhase
    end

    subgraph "Bound Phase Details"
        direction TB
        AppExecution["Application Instructions"]
        EventRecording["Event Recording"]
        
        AppExecution --> EventRecording
    end

    subgraph "Weave Phase Details"
        direction TB
        EventProcessing["Event Processing"]
        ContentionSim["Contention Simulation"]
        
        EventProcessing --> ContentionSim
    end

    BoundPhase -.-> AppExecution
    WeavePhase -.-> EventProcessing

    TermCheck["Termination Check"] -.-> Simulation["Simulation Cycle"]
```

Sources: [src/zsim.cpp:470-496]()

## Bound Phase: Application Execution

During the bound phase, application instructions are executed via PIN instrumentation. As the application runs, memory accesses and other relevant events are recorded but their timing effects are not immediately simulated. This approach allows for efficient parallel execution.

Key characteristics:
- Fast application execution with minimal synchronization
- Memory accesses, branches, and basic blocks are instrumented
- Events are recorded but not processed for timing/contention

When a thread executes an instruction during the bound phase, it's processed through function pointers (`fPtrs`) that record relevant events. These include loads, stores, branches, and basic block executions.

```mermaid
sequenceDiagram
    participant App as "Application Thread"
    participant PIN as "PIN Instrumentation"
    participant Core as "Core Model"
    participant ER as "Event Recorder"
    
    App->>PIN: Execute Instruction
    PIN->>Core: Indirect[Load/Store/BasicBlock]
    Core->>ER: Record Event
    ER-->>Core: Return
    Core-->>PIN: Return
    PIN-->>App: Continue Execution
    
    Note over App,ER: Events are recorded but not processed<br>for timing during Bound Phase
```

Sources: [src/zsim.cpp:166-246](), [src/event_recorder.h:36-98]()

## Weave Phase: Timing Simulation

After the bound phase completes, zsim transitions to the weave phase where all recorded events are processed to simulate timing and contention effects. During this phase:

1. The contention simulator processes events from all cores
2. The event queue plays back timing events in chronological order
3. Resource contention is modeled
4. Events may spawn new child events to model detailed timing effects

The weave phase is controlled by the `EndOfPhaseActions()` function, which:
1. Changes profiling state to WEAVE
2. Checks for termination conditions
3. Simulates contention for the phase
4. Processes events in the event queue
5. Returns to BOUND state for the next phase

Sources: [src/zsim.cpp:470-496](), [src/timing_event.h:62-304]()

## Event Recording and Processing

Events are recorded during the bound phase and processed during the weave phase. This separation is key to zsim's performance.

### Event Recording System

The `EventRecorder` manages timing records through a specialized slab allocator:

```mermaid
classDiagram
    class EventRecorder {
        -slabAlloc: SlabAlloc
        -tr: TimingRecord
        -crossingStack: CrossingStack
        -srcId: uint32_t
        +pushRecord(rec: TimingRecord)
        +popRecord(): TimingRecord
        +hasRecord(): size_t
    }
    
    class TimingRecord {
        +addr: Address
        +reqCycle: uint64_t
        +respCycle: uint64_t
        +type: AccessType
        +startEvent: TimingEvent*
        +endEvent: TimingEvent*
        +isValid(): bool
        +clear()
    }
    
    class SlabAlloc {
        -curSlab: Slab*
        -freeList: g_vector~Slab*~
        -liveSlabs: uint32_t
        +alloc(sz: size_t): void*
        +alloc~T~(): T*
    }
    
    EventRecorder --> SlabAlloc: uses
    EventRecorder --> TimingRecord: contains
```

Sources: [src/event_recorder.h:36-98](), [src/slab_alloc.h:26-171]()

### Event Hierarchy and Processing

Timing events form a directed acyclic graph (DAG) where parent-child relationships represent dependencies:

```mermaid
graph TD
    subgraph "Timing Event Flow"
        direction TB
        TE1["Parent TimingEvent"]
        TE2["Child TimingEvent 1"]
        TE3["Child TimingEvent 2"]
        DE["DelayEvent"]
        CE["CrossingEvent"]
        
        TE1 -->|"addChild()"| TE2
        TE1 -->|"addChild()"| TE3
        TE2 -->|"addChild()"| DE
        TE3 -->|"addChild()"| CE
    end
    
    subgraph "Event State Transitions"
        direction LR
        NONE["EV_NONE"]
        QUEUED["EV_QUEUED"]
        RUNNING["EV_RUNNING"]
        DONE["EV_DONE"]
        HELD["EV_HELD"]
        
        NONE -->|"queue()"| QUEUED
        QUEUED -->|"run()"| RUNNING
        RUNNING -->|"done()"| DONE
        RUNNING -->|"hold()"| HELD
        HELD -->|"release()"| RUNNING
        RUNNING -->|"requeue()"| QUEUED
    end
```

Sources: [src/timing_event.h:26-304]()

## Phase Transitions and Synchronization

Phase transitions are managed by the `EndOfPhaseActions()` function, which synchronizes all threads and transitions between bound and weave phases.

```mermaid
flowchart TD
    subgraph "EndOfPhaseActions()"
        direction TB
        ProfTransition1["profSimTime->transition(PROF_WEAVE)"]
        CheckTerm["CheckForTermination()"]
        SimulatePhase["contentionSim->simulatePhase()"]
        TickEvents["eventQueue->tick()"]
        ProfTransition2["profSimTime->transition(PROF_BOUND)"]
        
        ProfTransition1 --> CheckTerm
        CheckTerm --> SimulatePhase
        SimulatePhase --> TickEvents
        TickEvents --> ProfTransition2
    end
    
    subgraph "Thread Synchronization"
        direction TB
        TakeBarrier["TakeBarrier()"]
        SchedSync["sched->sync()"]
        ClearCid["clearCid()"]
        SetCid["setCid()"]
        
        TakeBarrier --> SchedSync
        SchedSync --> ClearCid
        ClearCid --> SetCid
    end
```

Sources: [src/zsim.cpp:470-496](), [src/zsim.cpp:499-521]()

## Termination Conditions

The simulation continues until one of the termination conditions is met, which is checked at the end of each phase:

| Termination Condition | Description |
|-----------------------|-------------|
| `maxPhases` | Maximum number of phases reached |
| `maxMinInstrs` | Minimum instructions across all cores reached threshold |
| `maxTotalInstrs` | Total instructions across all cores reached threshold |
| `maxSimTimeNs` | Maximum simulation time reached |
| `externalTermPending` | External termination signal received |

Sources: [src/zsim.cpp:417-468]()

## Fast-Forwarding System

zsim supports fast-forwarding, where detailed simulation is temporarily disabled to advance the execution quickly. Two forms are supported:

1. **Simple Fast-Forwarding**: Completely skips detailed simulation
2. **Instruction-based Fast-Forwarding (FFI)**: Alternates between detailed simulation and fast-forwarding based on instruction counts

```mermaid
stateDiagram-v2
    [*] --> NormalExecution
    NormalExecution --> FastForward: EnterFastForward()
    FastForward --> NormalExecution: ExitFastForward()
    
    state FastForward {
        [*] --> FF
        FF --> FFI: FFIAdvance()
        FFI --> FF: FFIBasicBlock()
    }
```

Fast-forwarding is typically used to skip initialization phases or focus simulation on specific regions of interest.

Sources: [src/zsim.cpp:255-379](), [src/zsim.cpp:380-408]()

## Instrumentation and Event Capture

The core simulation loop relies on PIN instrumentation to capture application behavior. Key instrumentation points include:

1. **Memory accesses**: Load and store operations
2. **Basic blocks**: Groups of instructions executed sequentially
3. **Branches**: Control flow changes
4. **System calls**: Operating system interactions

Each of these is instrumented by PIN and triggers appropriate functions in zsim's core simulation loop.

Sources: [src/zsim.cpp:533-617]()

## Profiling the Simulation

zsim profiles its own execution to help analyze simulation performance:

```mermaid
classDiagram
    class TimeBreakdownStat {
        -curState: uint32_t
        -startNs: uint64_t
        +transition(newState: uint32_t)
        +count(idx: uint32_t): uint64_t
    }
    
    class ClockStat {
        -startNs: uint64_t
        -totalNs: uint64_t
        +start()
        +end()
        +get(): uint64_t
    }
```

The profiling system tracks time spent in different simulation phases (BOUND, WEAVE, FAST-FORWARD), which helps diagnose simulation bottlenecks.

Sources: [src/profile_stats.h:26-115]()

## Complete Simulation Loop

The following diagram shows the complete simulation loop, integrating all components:

```mermaid
flowchart TD
    subgraph "Initialization"
        SimInit["SimInit()"] --> SetupPhase["Setup Simulation"]
    end
    
    subgraph "Main Simulation Loop"
        direction TB
        BoundPhase["Bound Phase"] --> EndOfPhase["EndOfPhaseActions()"]
        EndOfPhase --> TermCheck{"Termination\nCondition Met?"}
        TermCheck -->|"No"| WeavePhase["Weave Phase"]
        WeavePhase --> BoundPhase
        TermCheck -->|"Yes"| SimEnd["SimEnd()"]
    end
    
    subgraph "Bound Phase"
        direction TB
        PINInstr["PIN Instrumentation"]
        AppInstr["Application Instructions"]
        EventRec["Event Recording"]
        
        PINInstr --> AppInstr
        AppInstr --> EventRec
    end
    
    subgraph "Weave Phase"
        direction TB
        ContentionSim["contentionSim->simulatePhase()"]
        EventQueue["eventQueue->tick()"]
        
        ContentionSim --> EventQueue
    end
    
    SimInit --> BoundPhase
    
    class SimEnd emphasis
```

Sources: [src/zsim.cpp:470-496](), [src/zsim.cpp:499-521](), [src/zsim.cpp:417-468]()

## Core Simulation API

The following table summarizes key functions in the core simulation loop:

| Function | Description |
|----------|-------------|
| `EndOfPhaseActions()` | Handles phase transitions and checks termination conditions |
| `TakeBarrier()` | Synchronizes threads at phase boundaries |
| `CheckForTermination()` | Checks if any termination condition is met |
| `SimThreadStart()/SimThreadFini()` | Handles thread lifecycle in the simulation |
| `EnterFastForward()/ExitFastForward()` | Controls fast-forwarding |
| `queue()/requeue()` | Manages timing events in the event queue |

Sources: [src/zsim.cpp:470-496](), [src/zsim.cpp:380-408](), [src/timing_event.h:146-152]()

---

# Page: Memory Allocation and Event Recording

# Memory Allocation and Event Recording

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/event_recorder.h](src/event_recorder.h)
- [src/profile_stats.h](src/profile_stats.h)
- [src/slab_alloc.h](src/slab_alloc.h)
- [src/timing_event.h](src/timing_event.h)

</details>



## Purpose and Scope

This document describes zsim's memory allocation system and event recording infrastructure, which are fundamental components that enable efficient simulation of timing events. The memory allocation system uses a slab-based approach to reduce overhead for the many small objects created during simulation. The event recording infrastructure captures and manages timing events that model the behavior of simulated hardware components.

For information about how these components are used in the core simulation loop, see [Core Simulation Loop](#2.1). For details on how core models utilize the event recording system, see [Core Event Recording](#3.2).

## Memory Allocation System

### Slab Allocator Overview

zsim implements a custom slab allocator to efficiently manage memory for timing events. A slab allocator pre-allocates fixed-size chunks of memory (slabs) and then subdivides them for individual object allocations. This approach reduces fragmentation and allocation overhead compared to general-purpose allocators, which is critical for simulation performance.

```mermaid
graph TD
    subgraph "Slab Allocator System"
        SA["SlabAlloc Class"] -->|"manages"| CS["Current Slab"]
        SA -->|"maintains"| FL["Free List"]
        SA -->|"tracks"| LS["Live Slabs Count"]
        
        subgraph "Slab Structure"
            S["Slab"] -->|"contains"| SB["Slab Buffer"]
            S -->|"tracks"| LE["Live Elements"]
            S -->|"tracks"| UB["Used Bytes"]
            S -->|"references"| BA["Back-pointer to Allocator"]
        end
        
        CS -->|"is a"| S
        FL -->|"contains"| S
        
        A["alloc() method"] -->|"requests memory from"| CS
        A -->|"if full, gets new from"| FL
        A -->|"if empty, creates new"| NS["New Slab"]
        
        NS -->|"becomes"| CS
        
        F["freeElem() method"] -->|"decrements"| LE
        F -->|"if empty"| R["Return Slab to Free List"]
    end
```

Sources: [src/slab_alloc.h:29-169]()

### Implementation Details

The slab allocator consists of two main components:

1. **Slab Structure** - Defined in `struct Slab`:
   - Each slab is 64KB in size (`SLAB_SIZE = 1<<16`)
   - Contains a buffer for actual allocations
   - Tracks the number of live elements and used bytes
   - Maintains a back-pointer to its allocator

2. **SlabAlloc Class** - Manages slabs:
   - Maintains a current slab for new allocations
   - Keeps a free list of empty slabs for reuse
   - Tracks the number of live slabs
   - Provides methods for memory allocation

The allocator works by:
1. Allocating objects from the current slab
2. When the current slab is full, getting a new slab from the free list or creating one
3. When objects are freed, their slab's live element count is decremented
4. When a slab's live element count reaches zero, it's returned to the free list

```mermaid
sequenceDiagram
    participant Client as "Client Code"
    participant SlabAlloc as "SlabAlloc"
    participant CurrentSlab as "Current Slab"
    participant FreeList as "Free List"
    
    Client->>SlabAlloc: alloc(size)
    SlabAlloc->>CurrentSlab: alloc(size)
    
    alt Enough Space
        CurrentSlab-->>SlabAlloc: memory pointer
        SlabAlloc-->>Client: memory pointer
    else Not Enough Space
        CurrentSlab-->>SlabAlloc: nullptr
        
        alt Free List Not Empty
            SlabAlloc->>FreeList: pop_back()
            FreeList-->>SlabAlloc: slab
        else Free List Empty
            SlabAlloc->>SlabAlloc: gm_memalign<Slab>()
        end
        
        SlabAlloc->>SlabAlloc: curSlab = new slab
        SlabAlloc->>CurrentSlab: alloc(size)
        CurrentSlab-->>SlabAlloc: memory pointer
        SlabAlloc-->>Client: memory pointer
    end
    
    Note over Client,FreeList: Later, when object is freed
    
    Client->>SlabAlloc: freeElem(ptr)
    SlabAlloc->>CurrentSlab: freeElem()
    CurrentSlab->>CurrentSlab: liveElems--
    
    alt liveElems == 0 && not current slab
        CurrentSlab->>SlabAlloc: freeSlab(this)
        SlabAlloc->>FreeList: push_back(slab)
    end
```

Sources: [src/slab_alloc.h:52-169]()

## Event Recording Infrastructure

### Event Recorder

The `EventRecorder` class serves as the interface between the core simulation and the memory subsystem. It manages the allocation of timing events and records memory accesses.

```mermaid
classDiagram
    class EventRecorder {
        -SlabAlloc slabAlloc
        -TimingRecord tr
        -CrossingStack crossingStack
        -uint32_t srcId
        -uint64_t lastGapCycles
        -uint64_t lastStartSlack
        +alloc()
        +pushRecord()
        +popRecord()
        +hasRecord()
        +getSlack()
        +getGapCycles()
        +setGapCycles()
        +setStartSlack()
    }
    
    class TimingRecord {
        +Address addr
        +uint64_t reqCycle
        +uint64_t respCycle
        +AccessType type
        +TimingEvent* startEvent
        +TimingEvent* endEvent
        +isValid()
        +clear()
    }
    
    EventRecorder --> SlabAlloc: uses
    EventRecorder --> TimingRecord: manages
    EventRecorder --> "CrossingStack": maintains
```

Sources: [src/event_recorder.h:29-127]()

### Timing Records

The `TimingRecord` structure represents a memory access with:
- Memory address
- Request and response cycle information
- Access type
- Start and end events

Each core's recorder manages a single active `TimingRecord`, which is populated during simulation and processed during the weave phase. This design allows for efficient recording of memory accesses with minimal overhead.

Sources: [src/event_recorder.h:37-47]()

## Timing Events

### Event Types and Hierarchy

Timing events form the backbone of zsim's timing model. They represent various activities in the simulated system and their timing relationships.

```mermaid
graph TD
    subgraph "Timing Event Hierarchy"
        TE["TimingEvent"]
        DE["DelayEvent"]
        CE["CrossingEvent"]
        CSE["CrossingSrcEvent"]
        
        TE -->|"base class"| DE
        TE -->|"base class"| CE
        CE -->|"contains"| CSE
    end
    
    subgraph "Timing Event Structure"
        TE -->|"contains"| ST["State"]
        TE -->|"tracks"| CY["Cycle"]
        TE -->|"manages"| PC["Parent-Child Relationships"]
        TE -->|"defines"| DM["Domain"]
        TE -->|"has"| PD["Pre/Post Delays"]
    end
    
    subgraph "States"
        ST -->|"can be"| IS["INVALID"]
        ST -->|"can be"| NO["NONE"]
        ST -->|"can be"| QU["QUEUED"]
        ST -->|"can be"| RU["RUNNING"]
        ST -->|"can be"| HE["HELD"]
        ST -->|"can be"| DO["DONE"]
    end
```

Sources: [src/timing_event.h:63-360]()

### Event Lifecycle

Timing events follow a specific lifecycle through various states:

1. **Creation**: Events are created and initialized in the NONE state
2. **Queueing**: Events are queued with `queue()` and enter the QUEUED state
3. **Running**: The contention simulator runs events with `run()`, transitioning them to RUNNING
4. **Completion**: Events finish with `done()`, transition to DONE, and notify their children
5. **Requeuing**: Some events may be requeued with `requeue()` to simulate again later

```mermaid
stateDiagram-v2
    [*] --> NONE: Creation
    NONE --> QUEUED: queue()
    QUEUED --> RUNNING: run()
    RUNNING --> HELD: hold()
    HELD --> RUNNING: release()
    RUNNING --> DONE: done()
    RUNNING --> QUEUED: requeue()
    DONE --> [*]: Free
```

Sources: [src/timing_event.h:146-178]()

### Parent-Child Relationships

Events form a directed acyclic graph through parent-child relationships, modeling dependencies in the simulated system:

- A parent event can have multiple children
- When a parent completes, it notifies its children with `parentDone()`
- Children may wait for multiple parents before executing
- Events can be organized in blocks for memory efficiency via `TimingEventBlock`

Sources: [src/timing_event.h:106-143]()

### Domain Crossing

The `CrossingEvent` class handles transitions between different simulation domains (e.g., between cores):

- Created when an event in one domain needs to trigger events in another domain
- Uses the `CrossingSrcEvent` helper class in the source domain
- Manages timing information across domain boundaries
- Handles slack and synchronization between domains

Sources: [src/timing_event.h:306-360]()

## Memory Management for Events

### Allocation and Garbage Collection

Timing events are allocated from the slab allocator and automatically freed when completed:

1. Events are allocated through an `EventRecorder` using placement new
2. Memory is drawn from the current slab of the recorder's slab allocator
3. When an event completes, it decrements parent counts of children
4. When an event has no more uses, it's immediately freed
5. When a slab has no more live elements, it's returned to the free list

```mermaid
flowchart TD
    subgraph "Event Memory Lifecycle"
        C["Create Event\nusing EventRecorder"]
        A["Allocate Memory\nfrom SlabAlloc"]
        Q["Queue Event"]
        R["Run Event"]
        D["Event Done"]
        N["Notify Children"]
        F["Free Event\nUsing slab::freeElem()"]
        RS["Return Slab to FreeList\nif Empty"]
        
        C -->|"calls"| A
        A -->|"returns pointer"| Q
        Q --> R
        R --> D
        D --> N
        D -->|"calls"| F
        F -->|"may trigger"| RS
    end
```

Sources: [src/timing_event.h:179-188](), [src/timing_event.h:253-269]()

### Memory Optimization Techniques

The slab allocation system incorporates several optimizations:

1. **Slab alignment**: Slabs are aligned to their size boundaries, allowing quick identification of the owning slab from any object pointer
2. **Delayed reuse**: Empty slabs are kept in a free list rather than immediately released, reducing allocation overhead
3. **Block structure**: Child events are managed in blocks of 3 events to reduce metadata overhead
4. **Custom placement new**: Events use custom allocation operators that work with the slab allocator
5. **Immediate reclamation**: Events are freed as soon as they complete, ensuring minimal memory usage

Sources: [src/slab_alloc.h:29-36](), [src/timing_event.h:37-62]()

## Integration with Simulation

The memory allocation and event recording systems integrate with the larger simulation framework:

1. Each core's recorder allocates timing events for memory accesses
2. Events model the timing of operations through the memory hierarchy
3. The slab allocator provides efficient memory management for the many events created
4. The contention simulator processes events to determine timing
5. Domain crossing events synchronize timing between different parts of the system

This infrastructure allows zsim to efficiently simulate complex timing interactions with low overhead, which is essential for its ability to simulate large systems at high speed.

Sources: [src/event_recorder.h:52-127](), [src/timing_event.h:67-166]()

---

# Page: Global State and Configuration

# Global State and Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/config.cpp](src/config.cpp)
- [src/config.h](src/config.h)
- [src/init.cpp](src/init.cpp)
- [src/str.h](src/str.h)
- [src/zsim.h](src/zsim.h)

</details>



This page documents the global simulation state (GlobSimInfo) and the initialization process in zsim. It covers how the simulator maintains its global state, how configuration parameters are processed, and how the system is initialized from a configuration file.

## 1. Global Simulation State Overview

The zsim simulator maintains a single global state structure called `GlobSimInfo`, which is accessible through the global `zinfo` pointer. This structure serves as the central repository for all simulation-wide information, coordinating the various components of the system.

```mermaid
classDiagram
    class GlobSimInfo {
        numCores: uint32_t
        lineSize: uint32_t
        cores: Core**
        eventQueue: EventQueue*
        sched: Scheduler*
        numDomains: uint32_t
        contentionSim: ContentionSim*
        eventRecorders: EventRecorder**
        phaseLength: uint32_t
        statsPhaseInterval: uint32_t
        freqMHz: uint32_t
        maxPhases: uint64_t
        maxMinInstrs: uint64_t
        maxTotalInstrs: uint64_t
        maxSimTimeNs: uint64_t
        rootStat: AggregateStat*
        statsBackends: g_vector<StatsBackend*>*
        procTree: ProcessTreeNode*
        procArray: ProcessTreeNode**
        numProcs: uint32_t
        numProcGroups: uint32_t
    }

    GlobSimInfo --> "1..n" Core: contains
    GlobSimInfo --> "1" EventQueue: schedules events
    GlobSimInfo --> "1" Scheduler: manages threads
    GlobSimInfo --> "1" ContentionSim: models resource contention
    GlobSimInfo --> "1..n" EventRecorder: records timing events
    GlobSimInfo --> "1" AggregateStat: collects statistics
    GlobSimInfo --> "1..n" StatsBackend: outputs statistics
    GlobSimInfo --> "1" ProcessTreeNode: manages processes
```

Sources: [src/zsim.h:75-184]()

The global state is declared as an external variable in `zsim.h`:

```cpp
extern GlobSimInfo* zinfo;
```

This global pointer provides access to the entire simulation state from anywhere in the code.

## 2. Key Components of Global State

The `GlobSimInfo` structure contains several important groupings of state information:

### 2.1 System Configuration State

This includes read-only configuration parameters set during initialization:

| Parameter | Type | Description |
|-----------|------|-------------|
| `numCores` | uint32_t | Number of simulated cores |
| `lineSize` | uint32_t | Cache line size in bytes |
| `freqMHz` | uint32_t | System frequency in MHz |
| `phaseLength` | uint32_t | Length of simulation phases |
| `statsPhaseInterval` | uint32_t | Interval for statistics collection |
| `numDomains` | uint32_t | Number of timing domains |

Sources: [src/zsim.h:76-79](), [src/zsim.h:96-98]()

### 2.2 Simulation Components

References to the main simulation components:

| Component | Type | Description |
|-----------|------|-------------|
| `cores` | Core** | Array of simulated cores |
| `eventQueue` | EventQueue* | Global event queue for timing events |
| `sched` | Scheduler* | Thread scheduler |
| `contentionSim` | ContentionSim* | Models resource contention |
| `eventRecorders` | EventRecorder** | Per-core event recorders |
| `procTree` | ProcessTreeNode* | Process tree root |
| `procArray` | ProcessTreeNode** | Flat array of process nodes |

Sources: [src/zsim.h:80-92](), [src/zsim.h:148-149]()

### 2.3 Termination Conditions

Parameters that control when simulation ends:

| Condition | Type | Description |
|-----------|------|-------------|
| `maxPhases` | uint64_t | Maximum number of phases |
| `maxMinInstrs` | uint64_t | Minimum instructions across all threads |
| `maxTotalInstrs` | uint64_t | Maximum total instructions |
| `maxSimTimeNs` | uint64_t | Maximum simulation time in nanoseconds |
| `maxProcEventualDumps` | uint64_t | Maximum process dumps |

Sources: [src/zsim.h:100-105]()

### 2.4 Statistics Collection

Components for collecting and reporting statistics:

| Component | Type | Description |
|-----------|------|-------------|
| `rootStat` | AggregateStat* | Root of statistics tree |
| `statsBackends` | g_vector<StatsBackend*>* | Statistics output backends |
| `periodicStatsBackend` | StatsBackend* | For periodic statistics dumps |
| `eventualStatsBackend` | StatsBackend* | For end-of-simulation dumps |
| `processStats` | ProcessStats* | Per-process statistics |
| `procStats` | ProcStats* | Process statistics |

Sources: [src/zsim.h:136-141]()

## 3. Configuration System

zsim uses a sophisticated configuration system built on top of the libconfig library. This system handles reading input configuration files, validating parameters, and producing output configuration files with all used parameters and their values.

```mermaid
flowchart TB
    subgraph "Configuration Lifecycle"
        ConfigFile["Configuration File\n(.cfg)"] --> ConfigClass["Config Class"]
        ConfigClass --> InputConfig["Input Config\n(inCfg)"]
        ConfigClass --> OutputConfig["Output Config\n(outCfg)"]
        
        InputConfig --> Get["get<T>(key, [default])"]
        Get --> ComponentInit["Component Initialization"]
        ComponentInit --> TrackedValues["Tracked Parameter Values"]
        TrackedValues --> OutputConfig
        OutputConfig --> OutputFile["Output Config File\n(.cfg)"]
    end
    
    subgraph "Helper Functions"
        ParseMask["ParseMask()"] --> Get
        ParseList["ParseList<T>()"] --> Get
    end
```

Sources: [src/config.h:26-104](), [src/config.cpp:1-367]()

### 3.1 Configuration Class

The `Config` class wraps the libconfig library to provide a more convenient interface:

- Handles both input and output configuration files
- Provides type-safe access to configuration parameters
- Supports mandatory and optional parameters
- Tracks which parameters are used and raises warnings for unused ones

```cpp
Config(const char* inFile);  // Constructor takes input config file path
void writeAndClose(const char* outFile, bool strictCheck);  // Writes output config
template<typename T> T get(const char* key);  // Get mandatory parameter
template<typename T> T get(const char* key, T def);  // Get optional parameter with default
```

Sources: [src/config.h:46-79]()

### 3.2 Parameter Access

The configuration system supports several data types:

- `uint32_t`, `uint64_t` - Integer values
- `bool` - Boolean values
- `const char*` - String values
- `double` - Floating-point values

Example of accessing parameters:

```cpp
uint32_t lineSize = config.get<uint32_t>("sys.lineSize", 64);
const char* outputDir = config.get<const char*>("sys.outputDir");
bool traceDriven = config.get<bool>("sim.traceDriven", false);
```

Sources: [src/config.cpp:207-246]()

### 3.3 Configuration Parsing Utilities

The configuration system includes utilities for parsing complex parameter types:

- `ParseMask()` - Parses bitmasks from string representations
- `ParseList<T>()` - Parses delimiter-separated lists of values
- `Tokenize()` - Splits strings into tokens based on delimiters

Sources: [src/config.cpp:260-366]()

## 4. Initialization Process

The initialization process in zsim is responsible for setting up the entire simulation environment based on the configuration file.

```mermaid
flowchart TD
    subgraph "Initialization Flow"
        Config["Configuration File"] --> PreInit["PreInitStats()"]
        PreInit --> InitSystem["InitSystem(config)"]
        
        InitSystem --> BuildCaches["Build Cache Hierarchy"]
        InitSystem --> BuildMemCtrl["Build Memory Controllers"]
        InitSystem --> BuildCores["Build Cores"]
        InitSystem --> ConnectComponents["Connect Components"]
        InitSystem --> InitStats["Initialize Statistics"]
        
        BuildCaches --> CacheGroups["Create Cache Groups"]
        BuildCaches --> BuildBanks["Build Cache Banks"]
        
        BuildMemCtrl --> MemControllers["Create Memory Controllers"]
        
        BuildCores --> CoreGroups["Create Core Groups"]
        BuildCores --> AssignCaches["Assign Caches to Cores"]
        
        ConnectComponents --> LinkCaches["Link Caches Together"]
        ConnectComponents --> LinkCachesToMem["Link Caches to Memory"]
        
        InitStats --> CoreStats["Core Statistics"]
        InitStats --> CacheStats["Cache Statistics"]
        InitStats --> MemStats["Memory Statistics"]
        
        InitSystem --> PostInit["PostInitStats(config)"]
    end
```

Sources: [src/init.cpp:422-778]()

### 4.1 Main Initialization Function

The initialization happens through the `InitSystem()` function in `init.cpp`, which:

1. Builds the cache hierarchy
2. Creates memory controllers
3. Instantiates cores
4. Connects all components
5. Sets up statistics collection

The initialization follows a systematic approach:

```cpp
static void InitSystem(Config& config) {
    // Build cache hierarchy
    // Create memory controllers
    // Instantiate cores
    // Connect components
    // Initialize statistics
}
```

Sources: [src/init.cpp:422-779]()

### 4.2 Cache Hierarchy Construction

Caches are built in a hierarchical fashion:

1. Parse the cache group definitions from configuration
2. Identify parent-child relationships between cache groups
3. Build each cache group, starting with the LLC (Last-Level Cache)
4. Connect caches according to the hierarchy

The `BuildCacheGroup()` and `BuildCacheBank()` functions handle the creation of caches:

```cpp
CacheGroup* BuildCacheGroup(Config& config, const string& name, bool isTerminal);
BaseCache* BuildCacheBank(Config& config, const string& prefix, g_string& name, 
                          uint32_t bankSize, bool isTerminal, uint32_t domain);
```

Sources: [src/init.cpp:85-299](), [src/init.cpp:374-420]()

### 4.3 Memory Controller Initialization

Memory controllers are created using the `BuildMemoryController()` function:

```cpp
MemObject* BuildMemoryController(Config& config, uint32_t lineSize, 
                                uint32_t frequency, uint32_t domain, g_string& name);
```

The function supports different types of memory controllers:
- Simple
- MD1
- WeaveMD1
- WeaveSimple
- DDR
- DRAMSim
- Detailed

Sources: [src/init.cpp:326-370]()

### 4.4 Core Instantiation

Cores are instantiated based on the core group definitions in the configuration:

1. Parse core group definitions
2. For each core group, create the specified type of cores
3. Connect cores to their assigned instruction and data caches

The system supports different core types:
- Simple
- Timing
- OOO (Out-of-Order)
- Null (for testing)

Sources: [src/init.cpp:613-727]()

### 4.5 Statistics Initialization

Statistics are initialized in two steps:

1. `PreInitStats()` - Creates the root statistics node
2. `PostInitStats()` - Sets up statistics backends and schedules periodic dumps

The stats system is organized as a tree with `rootStat` as the root node:

```cpp
static void PreInitStats() {
    zinfo->rootStat = new AggregateStat();
    zinfo->rootStat->init("root", "Stats");
}
```

Sources: [src/init.cpp:781-784](), [src/init.cpp:786-843]()

## 5. Global Variables and Common Constants

Beyond the main `zinfo` global structure, zsim defines several other global variables and constants:

| Variable/Constant | Type | Description |
|-------------------|------|-------------|
| `cores` | Core*[MAX_THREADS] | Array mapping thread IDs to cores |
| `procIdx` | uint32_t | Current process index |
| `lineBits` | uint32_t | Log2 of line size for bit operations |
| `procMask` | uint64_t | Process mask for address space virtualization |

Sources: [src/zsim.h:188-191]()

## 6. Integration with Other Subsystems

The global state serves as the integration point for all zsim subsystems:

```mermaid
flowchart TB
    subgraph "Global State Interactions"
        GlobSimInfo["GlobSimInfo (zinfo)"]
        
        GlobSimInfo <--> CoreModels["Core Models\n(See page 3)"]
        GlobSimInfo <--> MemHier["Memory Hierarchy\n(See page 4)"]
        GlobSimInfo <--> ProcMgmt["Process Management\n(See page 5)"]
        GlobSimInfo <--> SyscallVirt["System Call Virtualization\n(See page 6)"]
        GlobSimInfo <--> Stats["Statistics Collection\n(See page 7)"]
        
        CoreModels -- "Uses" --> EventRecorders["Event Recorders\n(See page 2.2)"]
        MemHier -- "Models" --> ContentionSim["Contention Simulation"]
        ProcMgmt -- "Schedules" --> Scheduler["Thread Scheduler"]
        Scheduler -- "Controls" --> EventQueue["Event Queue"]
        Stats -- "Outputs" --> StatsBackends["Statistics Backends"]
    end
```

Sources: [src/zsim.h:75-184]()

### 6.1 Phase-Based Simulation Control

One key responsibility of the global state is coordinating the phase-based simulation:

- `phaseLength` determines the granularity of simulation
- `numPhases` tracks the current simulation progress
- `globPhaseCycles` maintains the global cycle count
- `eventQueue` schedules phase-related events

The simulation alternates between bound and weave phases:
1. **Bound phase**: Application execution is simulated
2. **Weave phase**: Timing events are processed to model contention

Sources: [src/zsim.h:96-97](), [src/zsim.h:115-116]()

### 6.2 Termination Control

The global state maintains several termination conditions:

- `maxPhases` - Maximum number of phases to simulate
- `maxMinInstrs` - Terminate when all threads reach this many instructions
- `maxTotalInstrs` - Terminate when total instructions across all cores reaches this value
- `maxSimTimeNs` - Terminate when simulation time exceeds this value
- `terminationConditionMet` - Flag indicating a termination condition has been met

Sources: [src/zsim.h:100-105](), [src/zsim.h:132]()

## Summary

The global state and configuration system form the backbone of the zsim simulator:

- The `GlobSimInfo` structure (`zinfo`) provides centralized access to simulation state
- The configuration system manages parameters and their validation
- The initialization process sets up the entire simulation environment
- These components work together to coordinate all simulator subsystems

The global state is the central point through which all major simulator components interact, making it critical to understand when working with the zsim codebase.

---

# Page: Core Models

# Core Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/core_recorder.cpp](src/core_recorder.cpp)
- [src/core_recorder.h](src/core_recorder.h)
- [src/ooo_core.cpp](src/ooo_core.cpp)
- [src/ooo_core.h](src/ooo_core.h)
- [src/ooo_core_recorder.cpp](src/ooo_core_recorder.cpp)
- [src/ooo_core_recorder.h](src/ooo_core_recorder.h)
- [src/timing_cache.cpp](src/timing_cache.cpp)

</details>



Core models in zsim simulate processor cores with varying levels of detail and complexity. This page provides an overview of the core model architecture, the available core types, and how they simulate processor execution in the zsim simulator. For information about how cores interact with the memory hierarchy, see [Memory Hierarchy](#4).

## Core Model Architecture Overview

In zsim, core models handle the simulation of instruction execution while maintaining accurate timing information. The core models use PIN instrumentation to intercept application instructions and simulate their execution within the architectural model.

```mermaid
flowchart TD
    subgraph "Core Base Architecture"
        Core["Core<br>(Abstract Base Class)"]
        Core -->|extends| SimpleCore["SimpleCore<br>In-order execution"]
        Core -->|extends| OOOCore["OOOCore<br>Out-of-order execution"]
        
        CoreRecorder["CoreRecorder<br>(Event timing for simple cores)"]
        OOOCoreRecorder["OOOCoreRecorder<br>(Event timing for OOO cores)"]
        
        SimpleCore -->|uses| CoreRecorder
        OOOCore -->|uses| OOOCoreRecorder
    end
    
    subgraph "Simulation Components"
        PIN["PIN Tool"]
        FilterCache["FilterCache<br>(L1 Cache)"]
        EventRec["EventRecorder"]
        
        PIN -->|instruments| Core
        Core -->|accesses| FilterCache
        CoreRecorder -->|records to| EventRec
        OOOCoreRecorder -->|records to| EventRec
    end
    
    subgraph "Core Instrumentation Functions"
        LoadFunc["LoadFunc()"]
        StoreFunc["StoreFunc()"] 
        BblFunc["BblFunc()"]
        BranchFunc["BranchFunc()"]
        
        PIN -->|calls| LoadFunc & StoreFunc & BblFunc & BranchFunc
        LoadFunc & StoreFunc & BblFunc & BranchFunc -->|invoke methods on| Core
    end
```

Sources: [src/ooo_core.h:362-486](), [src/core_recorder.h:34-97](), [src/ooo_core_recorder.h:38-122]()

Core models in zsim serve two primary roles:
1. **Functional Simulation**: Executing the application's instructions correctly
2. **Timing Simulation**: Recording and tracking events to model performance accurately

Each core model follows zsim's two-phase simulation approach:
1. **Bound Phase**: Fast functional simulation without contention
2. **Weave Phase**: Detailed timing simulation with contention

## Simple Core Model

The simple core model represents an in-order processor with a straightforward pipeline. While it has less detailed modeling than the out-of-order model, it offers faster simulation speeds.

Key characteristics:
- Single-issue in-order execution
- Sequential instruction processing
- Basic cache interaction
- Uses `CoreRecorder` for tracking timing events

### Core Recorder

The `CoreRecorder` manages timing events for simple cores through the following states:

```mermaid
stateDiagram-v2
    HALTED --> RUNNING: notifyJoin()
    RUNNING --> DRAINING: notifyLeave()
    DRAINING --> HALTED: last event simulated
    RUNNING --> RUNNING: record()
```

Sources: [src/core_recorder.h:36-40](), [src/core_recorder.cpp:52-241]()

The core recorder tracks:
- Core state (HALTED, RUNNING, DRAINING)
- Timing events for memory accesses
- Cycle accounting for accurate performance simulation
- Gap cycles between bound and weave phases

## Out-of-Order Core Model

The out-of-order core model (`OOOCore`) provides a detailed simulation of modern superscalar, out-of-order processors. It models key components like instruction scheduling, register renaming, and speculative execution.

```mermaid
flowchart TD
    subgraph "OOOCore Pipeline Model"
        Fetch["Fetch Stage<br>FETCH_BYTES_PER_CYCLE=16"]
        Decode["Decode Stage<br>DECODE_STAGE=4"]
        Issue["Issue Stage<br>ISSUES_PER_CYCLE=4<br>ISSUE_STAGE=7"]
        Dispatch["Dispatch Stage<br>DISPATCH_STAGE=13"]
        Execute["Execute Stage"]
        Memory["Memory Access<br>L1D_LAT=4"]
        Complete["Completion/Writeback"]
        Retire["Retire Stage"]
        
        Fetch -->|instruction bytes| Decode
        Decode -->|decoded uops| Issue
        Issue -->|scheduled uops| Dispatch
        Dispatch -->|dispatched uops| Execute
        Execute -->|executed uops| Complete
        Execute -.->|loads/stores| Memory
        Memory -.->|data| Complete
        Complete -->|completed uops| Retire
    end
    
    subgraph "OOOCore Components"
        BranchPred["BranchPredictorPAg<br>(Branch Prediction)"]
        InsWindow["WindowStructure<br>(Instruction Window)"]
        ROB["ReorderBuffer<br>(128 entries, width 4)"]
        LoadQ["Load Queue<br>(32 entries)"]
        StoreQ["Store Queue<br>(32 entries)"]
        RegScoreboard["Register Scoreboard"]
        
        Fetch -.->|predictions| BranchPred
        Issue -.->|scheduling| InsWindow
        Dispatch -.->|register tracking| RegScoreboard
        Memory -.->|load tracking| LoadQ
        Memory -.->|store tracking| StoreQ
        Complete -.->|reorder buffer| ROB
    end
```

Sources: [src/ooo_core.h:362-486](), [src/ooo_core.cpp:47-52](), [src/ooo_core.cpp:58-77]()

The OOO core model includes several key components:

### Branch Predictor

The branch predictor uses a two-level predictor with:
- Branch history shift registers (BHSR)
- Pattern history table (PHT) with 2-bit saturating counters
- XOR-based indexing for improved accuracy

### Instruction Window and Scheduling

The instruction window (`WindowStructure`) manages:
- Resource allocation for instructions
- Port-based scheduling (similar to real processors)
- Out-of-order issue while respecting dependencies

### Reorder Buffer and Queues

- `ReorderBuffer`: Tracks in-flight instructions (128 entries, retire width of 4)
- Load Queue: Manages pending loads (32 entries)
- Store Queue: Manages pending stores (32 entries)

### Register Dependency Tracking

The register scoreboard tracks register dependencies by storing the cycle when each register will be available:
- `regScoreboard`: Array of timestamps when registers will be available
- Used to enforce data dependencies between instructions

### Basic Block Processing

The core processes instructions in basic blocks (BBLs), which are straight-line code sequences:

```mermaid
flowchart LR
    PIN["PIN Tool"] -->|"BblFunc()"| OOOCore["OOOCore"]
    OOOCore -->|"bbl()"| SimulateBBL["Simulate previous BBL"]
    SimulateBBL -->|"for each uop"| ProcessUop["Process uop<br>- Calculate dependencies<br>- Schedule execution<br>- Update scoreboard"]
    OOOCore -->|"record()"| Recorder["OOOCoreRecorder"]
```

Sources: [src/ooo_core.cpp:161-446]()

## OOO Core Recorder

The `OOOCoreRecorder` is a specialized event recorder for out-of-order cores that manages more complex timing events:

```mermaid
flowchart TD
    subgraph "OOOCoreRecorder Events"
        OOOIssueEvent["OOOIssueEvent<br>(Beginning of instruction execution)"]
        OOODispatchEvent["OOODispatchEvent<br>(Dispatch to execution units)"]
        OOORespEvent["OOORespEvent<br>(Memory response events)"]
        FutureResponses["Future Responses Queue<br>(Pending memory operations)"]
        
        OOOIssueEvent -->|parent/child| OOODispatchEvent
        OOODispatchEvent -->|memory access| OOORespEvent
        OOORespEvent -->|tracks in| FutureResponses
    end
    
    subgraph "Core State Management"
        CoreState["Core State<br>(HALTED/RUNNING/DRAINING)"]
        SimPhases["Simulation Phases<br>(Bound/Weave)"]
        
        notifyJoin["notifyJoin()"]
        notifyLeave["notifyLeave()"]
        recordAccess["recordAccess()"]
        cSimStart["cSimStart()"]
        cSimEnd["cSimEnd()"]
        
        notifyJoin & notifyLeave -->|updates| CoreState
        recordAccess -->|creates events| OOOIssueEvent & OOODispatchEvent & OOORespEvent
        cSimStart & cSimEnd -->|synchronize| SimPhases
    end
```

Sources: [src/ooo_core_recorder.h:38-122](), [src/ooo_core_recorder.cpp:37-98](), [src/ooo_core_recorder.cpp:102-366]()

The OOO Core Recorder manages:
- Complex event dependencies for out-of-order execution
- Dispatch and response events for memory operations
- Event prioritization and scheduling
- Timing adjustments between simulation phases

### Event Recording and Timing Simulation

When a core performs operations (especially memory accesses), it creates timing records that are managed by the recorder:

1. `recordAccess()` captures memory operations
2. Events are created to model instruction issue, dispatch, and completion
3. Parent-child relationships between events are established
4. During weave phase, events are simulated to account for contention

## Core Model Configuration

Core models are configured through zsim's configuration file. Below is a sample configuration for an out-of-order core:

```
// Example OOO core configuration
sys = {
    cores = {
        nehalem = {
            type = "OOO";
            cores = 4;
            icache = "l1i";
            dcache = "l1d";
        };
    };
    
    l1d = {
        caches = 4;
        size = 32768;
        array = {
            type = "SetAssoc";
            ways = 8;
        };
    };
    
    l1i = {
        caches = 4;
        size = 32768;
        array = {
            type = "SetAssoc";
            ways = 4;
        };
    };
};
```

## Core Model Statistics

Core models collect detailed performance statistics:

| Statistic | Description |
|-----------|-------------|
| cycles | Unhalted cycles during simulation |
| cCycles | Cycles due to contention stalls |
| instrs | Total simulated instructions |
| uops | Total retired micro-operations |
| bbls | Basic blocks simulated |
| mispredBranches | Mispredicted branches |
| fetchStalls | Cycles stalled in fetch stage |
| decodeStalls | Cycles stalled in decode stage |
| issueStalls | Cycles stalled in issue stage |

Sources: [src/ooo_core.cpp:79-116]()

## Interaction with Memory Hierarchy

The core models interact with the memory hierarchy through L1 instruction and data caches:

```mermaid
flowchart TD
    Core["Core Model"] -->|"load(addr)"| L1D["L1 Data Cache"]
    Core -->|"bbl(addr)"| L1I["L1 Instruction Cache"]
    
    L1D -->|"miss"| L2["L2 Cache"]
    L1I -->|"miss"| L2
    
    L1D & L1I -->|"FilterCache::load()/store()"| Recorder["CoreRecorder"]
    Recorder -->|"record()"| Events["Timing Events"]
```

Sources: [src/ooo_core.cpp:136-148](), [src/ooo_core.cpp:254-294]()

When accessing memory:
1. Core calls `load()` or `store()` with memory address
2. `FilterCache` handles the access and reports timing
3. Core recorder creates timing events
4. Events are simulated during weave phase to model contention

For more details on memory hierarchy modeling, see [Cache System](#4.1).

---

# Page: Out-of-Order Core Model

# Out-of-Order Core Model

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/decoder.cpp](src/decoder.cpp)
- [src/ooo_core.cpp](src/ooo_core.cpp)
- [src/ooo_core.h](src/ooo_core.h)

</details>



## Purpose and Scope

This document details the out-of-order (OOO) core model implemented in zsim. The model simulates a modern superscalar processor with speculative execution, register renaming, and non-blocking memory access. It focuses on accurately modeling the timing behavior of instruction execution through various pipeline stages while tracking dependencies between instructions.

The OOO core model is specifically designed to represent processors similar to Intel's Nehalem microarchitecture, with appropriate pipeline depths, execution port distribution, and instruction scheduling policies. For information about simpler core models, see [Core Models](#3); for details about how core events are recorded, see [Core Event Recording](#3.2).

## Core Architecture Overview

```mermaid
graph TD
    subgraph "OOO Core Components"
        L1I["L1I Cache<br>(FilterCache)"]
        L1D["L1D Cache<br>(FilterCache)"]
        BranchPred["Branch Predictor<br>(BranchPredictorPAg)"]
        UopQueue["Uop Queue<br>(CycleQueue)"]
        InsWindow["Instruction Window<br>(WindowStructure)"]
        ROB["Reorder Buffer<br>(ReorderBuffer)"]
        LoadQueue["Load Queue<br>(ReorderBuffer)"]
        StoreQueue["Store Queue<br>(ReorderBuffer)"]
        RegScoreboard["Register Scoreboard"]
        FwdArray["Load-Store<br>Forwarding Array"]
    end

    subgraph "External Components"
        PIN["PIN Tool"]
        MemHier["Memory Hierarchy"]
        Recorder["Core Event Recorder<br>(OOOCoreRecorder)"]
    end

    PIN -->|"BBL, Load, Store, Branch"| OOOCore
    OOOCore -->|"Record Events"| Recorder

    L1I -->|"Instruction Fetch"| MemHier
    L1D -->|"Data Access"| MemHier

    OOOCore["OOOCore"] --> L1I
    OOOCore --> L1D
    OOOCore --> BranchPred
    OOOCore --> UopQueue
    OOOCore --> InsWindow
    OOOCore --> ROB
    OOOCore --> LoadQueue
    OOOCore --> StoreQueue
    OOOCore --> RegScoreboard
    OOOCore --> FwdArray
```

Sources: [src/ooo_core.h:362-486](), [src/ooo_core.cpp:26-79]()

## Pipeline and Timing Model

The OOO core models a multi-stage pipeline with specific latencies between stages. The model includes detailed simulation of fetch, decode, issue, dispatch, execute, and retire stages with appropriate resource constraints.

```mermaid
flowchart LR
    subgraph "Front-End"
        Fetch["Fetch<br>Stage 1"] -->|"16B/cycle"| Predecode
        Predecode["Predecode"] --> Decode["Decode<br>Stage 4"]
        Decode -->|"4 uops/cycle"| UopQueue["Uop Queue<br>(28 entries)"]
    end

    subgraph "Back-End"
        UopQueue -->|"RAT+ROB+RS"| Issue["Issue<br>Stage 7"]
        Issue -->|"4 uops/cycle<br>3 RF reads/cycle"| Dispatch["Dispatch<br>Stage 13"]
        Dispatch --> Execute["Execute"]
        Execute --> Retirement["Retirement<br>4 uops/cycle"]
    end

    subgraph "Memory Subsystem"
        Execute -->|"Loads"| LoadQueue["Load Queue<br>(32 entries)"]
        Execute -->|"Stores"| StoreQueue["Store Queue<br>(32 entries)"]
        LoadQueue --> L1D["L1D Cache"]
        StoreQueue --> L1D
    end

    subgraph "Tracking"
        Dispatch -->|"In-flight uops"| ROB["ROB<br>(128 entries)"]
        Execute -->|"Update"| RegScoreboard["Register<br>Scoreboard"]
        LoadQueue -.->|"Depends on"| StoreQueue
    end

    BranchPred["Branch<br>Predictor"] -.->|"Speculative<br>Execution"| Fetch
    Execute -.->|"Misprediction"| BranchPred
```

Sources: [src/ooo_core.cpp:47-54](), [src/ooo_core.h:397-399](), [src/ooo_core.h:387-388]()

### Pipeline Stages

The OOO core models distinct pipeline stages with defined latencies between them:

| Stage | Cycle | Description |
|-------|-------|-------------|
| Fetch | 1 | Fetching instructions from L1I cache at 16 bytes per cycle |
| Decode | 4 | Instruction decoding and conversion to micro-ops (uops) |
| Issue | 7 | Instruction scheduling and register renaming |
| Dispatch | 13 | Allocating resources and dispatching to execution units |

The pipeline stages are primarily used to model accurate timing relationships between different operations in the processor.

Sources: [src/ooo_core.cpp:47-52]()

### Fetch and Decode

The fetch stage retrieves instructions from the L1I cache at a rate of 16 bytes per cycle. The model accounts for instruction cache misses and predecoding delays. The decode stage converts instructions into micro-operations (uops) and can emit up to 4 uops per cycle. Complex instructions may decompose into multiple uops.

Branch prediction occurs at the fetch stage, using a 2-level predictor with pattern history tables. On a branch misprediction, the model simulates the fetching of instructions from the wrong path and the pipeline flush penalty.

Sources: [src/ooo_core.cpp:375-445](), [src/ooo_core.h:402-406]()

## Instruction Scheduling and Execution

```mermaid
flowchart TD
    subgraph "Instruction Scheduling"
        Uop["Micro-Operation (uop)"]
        IssueQueue["Issue Queue<br>(UopQueue)"]
        InsWindow["Instruction Window<br>36 entries"]
        Ports["Execution Ports<br>0-5"]
    end

    subgraph "Execution Resources"
        Port0["Port 0<br>ALU, Mul, Div"]
        Port1["Port 1<br>ALU, FP Ops"]
        Port2["Port 2<br>Load Unit"]
        Port3["Port 3<br>Store Address"]
        Port4["Port 4<br>Store Data"]
        Port5["Port 5<br>ALU, Shuffle"]
    end

    subgraph "Dependency Tracking"
        RegScoreboard["Register Scoreboard<br>Tracks next available cycle<br>for each register"]
    end

    Uop --> IssueQueue
    IssueQueue --> InsWindow
    InsWindow -->|"Schedule"| Ports
    Ports -->|"Port 0"| Port0
    Ports -->|"Port 1"| Port1
    Ports -->|"Port 2"| Port2
    Ports -->|"Port 3"| Port3
    Ports -->|"Port 4"| Port4
    Ports -->|"Port 5"| Port5

    Uop -.->|"Check Source Deps"| RegScoreboard
    Port0 & Port1 & Port2 & Port3 & Port4 & Port5 -.->|"Update Result Available"| RegScoreboard
```

Sources: [src/ooo_core.h:103-289](), [src/ooo_core.cpp:182-248]()

### Instruction Window and Scheduling

The OOO core features an instruction window (`WindowStructure`) with 36 entries that models out-of-order scheduling of operations. The window handles allocation of execution ports for each micro-operation based on its type. The scheduler respects data dependencies through the register scoreboard and structural hazards through the port occupancy tracking.

Key constraints modeled:
- Up to 4 micro-operations can be issued per cycle
- Up to 3 register file reads can be performed per cycle
- Each operation has a specific port mask indicating which execution ports it can use
- Instructions with multi-cycle latencies may occupy execution ports for multiple cycles

Sources: [src/ooo_core.h:103-289](), [src/ooo_core.cpp:202-248]()

### Register Dependency Tracking

The core uses a register scoreboard to track data dependencies between instructions. The scoreboard maintains the cycle at which each register will be available for use. When scheduling an instruction, the model examines the availability of source registers and ensures proper ordering.

Sources: [src/ooo_core.h:369-370](), [src/ooo_core.cpp:218-236]()

### Reorder Buffer

A 128-entry reorder buffer (ROB) with a retirement width of 4 instructions per cycle is modeled. The ROB ensures that while instructions may execute out of order, they commit their results in program order, maintaining architectural correctness.

Sources: [src/ooo_core.h:291-333](), [src/ooo_core.h:398]()

## Memory System Modeling

```mermaid
flowchart TD
    subgraph "Memory Operations"
        Load["Load Operation"]
        Store["Store Operation"]
        StoreAddr["Store Address<br>Computation"]
        StoreData["Store Data<br>Computation"]
    end

    subgraph "Memory Queues"
        LoadQueue["Load Queue<br>32 entries"]
        StoreQueue["Store Queue<br>32 entries"]
    end

    subgraph "Cache Access"
        L1D["L1D Cache<br>4-cycle latency"]
    end

    subgraph "Memory Ordering"
        FwdArray["Load-Store Forwarding<br>32 entries"]
        MemDeps["Memory Dependencies"]
    end

    Load --> LoadQueue --> L1D
    StoreAddr --> StoreQueue
    StoreData --> StoreQueue
    Store -->|"Split into"| StoreAddr
    Store -->|"Split into"| StoreData
    StoreQueue --> L1D

    LoadQueue -.->|"Check"| FwdArray
    StoreQueue -.->|"Update"| FwdArray
    MemDeps -.->|"Enforce Ordering"| LoadQueue
    MemDeps -.->|"Enforce Ordering"| StoreQueue
```

Sources: [src/ooo_core.cpp:257-332](), [src/ooo_core.h:422-432]()

### Load-Store Unit

The OOO core models a detailed load-store unit (LSU) with separate load and store queues (32 entries each). Memory operations are subject to several constraints:

1. Loads must wait for all previous store addresses to be resolved
2. Store operations are split into separate address computation and data storage operations
3. Loads check for potential store-to-load forwarding from earlier stores to the same address

The model implements load-store forwarding through a small (32-entry) direct-mapped array that tracks recently stored addresses and their completion cycles.

Sources: [src/ooo_core.cpp:250-336](), [src/ooo_core.h:422-432]()

### Memory Dependencies and Ordering

Memory dependencies are carefully modeled to ensure correctness:

- Load operations wait for all previous store address computations to complete
- Memory fences serialize operations as needed
- Store-to-load forwarding is modeled through the forwarding array
- The L1D cache latency is fixed at 4 cycles

The model maintains variables to track the cycles of the last store commit and last store address commit to enforce these dependencies.

Sources: [src/ooo_core.cpp:269-271](), [src/ooo_core.cpp:308-309](), [src/ooo_core.cpp:279-289]()

## Branch Prediction and Speculative Execution

The OOO core implements a sophisticated branch prediction mechanism that models both the predictor itself and the penalties associated with mispredictions.

### Branch Predictor Implementation

A 2-level PAg (Pattern History Table with Adaptive Gshare) branch predictor is modeled with:
- 11-bit indexed branch history shift registers (2048 entries)
- 18-bit history per entry
- 14-bit indexed pattern history table (16K entries) with 2-bit saturating counters

This configuration approximates the branch predictor in Intel's Nehalem microarchitecture.

Sources: [src/ooo_core.h:48-100](), [src/ooo_core.h:402-406]()

### Misprediction Handling

When a branch misprediction occurs, the model:
1. Simulates the fetching of instructions from the wrong path
2. Models the pipeline flush penalty
3. Resumes execution at the correct path
4. Accounts for the cycles wasted on executing and fetching wrong-path instructions

The model tracks branch-related information for each basic block, including the branch PC, whether it was taken, and the target addresses for both taken and not-taken paths.

Sources: [src/ooo_core.cpp:380-422](), [src/ooo_core.h:408-411]()

## Instruction Decoding

The OOO core relies on a detailed decoder module that translates x86 instructions into micro-operations (uops). The decoder implements:

1. Classification of instructions by type
2. Determination of execution port requirements
3. Assignment of latencies for each operation type
4. Decomposition of complex instructions into multiple uops

The decoder handles instruction fusion opportunities, where certain sequences of instructions (particularly compare-and-branch) can be executed as a single operation.

Sources: [src/decoder.cpp:541-1285]()

## Timing Simulation and Event Recording

```mermaid
flowchart LR
    subgraph "Simulation Time Management"
        CurCycle["Current Cycle"]
        PhaseEnd["Phase End Cycle"]
        DecodeCycle["Decode Cycle"]
    end

    subgraph "Event Recording"
        CoreRec["OOOCoreRecorder"]
        EventRec["Event Recorder"]
    end

    subgraph "Contention Simulation"
        Join["join()"]
        Leave["leave()"]
        CSimStart["cSimStart()"]
        CSimEnd["cSimEnd()"]
    end

    CurCycle -->|"Advances"| DecodeCycle
    CurCycle -->|"Check"| PhaseEnd
    
    Join -->|"Synchronize"| CurCycle
    Leave -->|"Record state"| CoreRec
    CSimStart --> CoreRec
    CSimEnd --> CoreRec
    
    CoreRec -->|"Records events"| EventRec
    CoreRec -->|"Timing feedback"| CurCycle
```

Sources: [src/ooo_core.cpp:448-486](), [src/ooo_core.h:435]()

The OOO core integrates with zsim's two-phase simulation approach through event recording and contention simulation:

1. **Bound Phase**: The core models instruction execution independently
2. **Weave Phase**: Recorded events are processed to account for contention

The core uses an `OOOCoreRecorder` to record memory accesses and their timing. The `join()`, `leave()`, `cSimStart()`, and `cSimEnd()` methods synchronize the core's local cycle with the global simulation.

Sources: [src/ooo_core.cpp:448-486]()

## Integration with PIN Instrumentation

The OOO core model integrates with PIN through a set of callback functions:
- `LoadFunc` and `StoreFunc` - Handle memory operations
- `PredLoadFunc` and `PredStoreFunc` - Handle predicated memory operations
- `BblFunc` - Process basic blocks
- `BranchFunc` - Record branch information

These callbacks are invoked by PIN during program execution and feed the core model with the information needed for simulation.

Sources: [src/ooo_core.cpp:489-527]()

## Performance Statistics

The OOO core collects various performance statistics:
- Instructions, micro-operations, and basic blocks executed
- Approximate instructions (those with simplified uop decoding)
- Mispredicted branches
- Unhalted cycles and contention cycles
- Optional stall statistics (fetch, decode, and issue stalls)

These statistics provide insights into the performance characteristics of applications running on the simulated core.

Sources: [src/ooo_core.cpp:79-117]()

---

# Page: Core Event Recording

# Core Event Recording

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/core_recorder.cpp](src/core_recorder.cpp)
- [src/core_recorder.h](src/core_recorder.h)
- [src/event_recorder.h](src/event_recorder.h)
- [src/ooo_core_recorder.cpp](src/ooo_core_recorder.cpp)
- [src/ooo_core_recorder.h](src/ooo_core_recorder.h)
- [src/profile_stats.h](src/profile_stats.h)
- [src/slab_alloc.h](src/slab_alloc.h)
- [src/timing_cache.cpp](src/timing_cache.cpp)
- [src/timing_event.h](src/timing_event.h)

</details>



## Purpose and Scope

The Core Event Recording system in zsim is responsible for tracking and managing timing events generated during core execution. It serves as a bridge between the core models and the contention simulation phase, recording memory accesses and their associated timing information. This document explains how timing events are recorded and managed, covering the event recording architecture, event types, core recorders, and memory management for events.

For information about the overall core models, see [Core Models](#3). For details about the memory allocation system that supports event recording, see [Memory Allocation and Event Recording](#2.2).

## Event Recording Architecture

The Core Event Recording system functions within zsim's phase-based simulation approach, recording events during the bound phase and processing them during the weave phase.

```mermaid
flowchart TD
    subgraph "Core Execution Phase"
        CoreModel["Core Model\n(OOOCore/SimpleCore)"] --> |"Executes Instructions"| MemAccess["Memory Access"]
        MemAccess --> |"Creates"| Record["TimingRecord"]
        Record --> |"Pushed to"| EventRec["EventRecorder"]
    end

    subgraph "Event Recording"
        EventRec --> |"Allocates Memory via"| SlabAlloc["Slab Allocator"]
        EventRec --> |"Creates"| TimingEvents["Timing Events"]
        TimingEvents --> |"Parent-Child\nRelationships"| EventTree["Event Tree"]
    end

    subgraph "Contention Simulation Phase"
        EventTree --> |"Processed by"| ContSim["Contention Simulator"]
        ContSim --> |"Schedules"| EvQueue["Event Queue"]
        EvQueue --> |"Executes"| Timing["Timing Model"]
        Timing --> |"Updates"| Cycles["Cycle Accounting"]
    end

    classDef primary stroke-width:2px;
    class EventRec,TimingEvents,EventTree primary;
```

Sources: [src/event_recorder.h:33-128](), [src/ooo_core_recorder.cpp:37-58](), [src/timing_event.h:26-161]()

### Event Recording Components

The core event recording system consists of several key components:

1. **EventRecorder**: Maintains timing records and provides memory allocation for events
2. **TimingRecord**: A data structure that encodes an event that needs to be captured for contention simulation
3. **Core Recorders**: Specialized recorders for different core types (CoreRecorder, OOOCoreRecorder)
4. **Timing Events**: Various event types representing different operations in the pipeline

When a core executes instructions that involve memory accesses, these accesses are recorded as timing events. These events capture all information needed to simulate accurate timing during the contention simulation phase.

| Component | Purpose | Key Attributes |
|-----------|---------|----------------|
| EventRecorder | Records timing events | SlabAlloc, TimingRecord, CrossingStack |
| TimingRecord | Stores access information | Address, reqCycle, respCycle, type, startEvent, endEvent |
| Core Recorders | Manages events for cores | State (HALTED/RUNNING/DRAINING), gapCycles, eventRecorder |
| Timing Events | Represents operations | Lifecycle: NONE→QUEUED→RUNNING→DONE, parent-child relationships |

Sources: [src/event_recorder.h:33-128](), [src/core_recorder.h:26-99](), [src/ooo_core_recorder.h:26-124]()

## Event Types and Relationships

The Core Event Recording system manages different types of events with complex parent-child relationships to accurately model timing dependencies.

```mermaid
classDiagram
    class TimingEvent {
        -EventState state
        -uint64_t cycle
        -uint64_t minStartCycle
        -int32_t domain
        +TimingEvent(preDelay, postDelay, domain)
        +addChild(TimingEvent*, EventRecorder*)
        +queue(uint64_t)
        +run(uint64_t)
        +simulate(uint64_t)
        +done(uint64_t)
    }
    
    class DelayEvent {
        +DelayEvent(uint32_t delay)
        +parentDone(uint64_t)
        +simulate(uint64_t)
    }
    
    class CoreEvents {
        +TimingCoreEvent
        +OOOIssueEvent
        +OOODispatchEvent
        +OOORespEvent
    }
    
    class CrossingEvent {
        -uint32_t srcDomain
        -EventRecorder* evRec
        -TimingEvent* parentEv
        +CrossingEvent(parent, child, minStartCycle, evRec)
        +simulate(uint64_t)
    }
    
    TimingEvent <|-- DelayEvent
    TimingEvent <|-- CoreEvents
    TimingEvent <|-- CrossingEvent
    
    TimingEvent --> TimingEvent : parent-child
```

Sources: [src/timing_event.h:63-286](), [src/ooo_core_recorder.cpp:37-95](), [src/core_recorder.cpp:33-50]()

### Event Lifecycle

Events in zsim go through a specific lifecycle:

1. **Creation**: Events are created and allocated memory from the EventRecorder's SlabAlloc
2. **Queuing**: Events are queued for execution with a specific start cycle
3. **Execution**: Events are simulated at their scheduled time
4. **Completion**: Events mark themselves as done and notify their children

Events form parent-child relationships that enforce timing dependencies. When a parent event is completed, it notifies its children, which may then become eligible for execution.

```mermaid
stateDiagram-v2
    direction LR
    [*] --> EV_NONE: Creation
    EV_NONE --> EV_QUEUED: queue()
    EV_QUEUED --> EV_RUNNING: run()
    EV_RUNNING --> EV_HELD: hold()
    EV_HELD --> EV_RUNNING: release()
    EV_RUNNING --> EV_DONE: done()
    EV_RUNNING --> EV_QUEUED: requeue()
    EV_DONE --> [*]: Memory Freed
```

Sources: [src/timing_event.h:63-286](), [src/timing_event.h:146-166]()

## Core Recorders

Zsim provides two specialized recorders for different core types:

1. **CoreRecorder**: For simple cores
2. **OOOCoreRecorder**: For out-of-order cores with more complex event handling

Both recorders maintain their own state (HALTED, RUNNING, or DRAINING) and manage the creation, recording, and simulation of timing events.

```mermaid
flowchart TD
    subgraph "Core Recorder State Machine"
        direction LR
        HALTED["HALTED\n(Initial State)"] -->|"notifyJoin()"| RUNNING["RUNNING\n(Active Simulation)"]
        RUNNING -->|"notifyLeave()"| DRAINING["DRAINING\n(Finishing Events)"]
        DRAINING -->|"Events Complete"| HALTED
        DRAINING -->|"notifyJoin()"| RUNNING
    end
    
    subgraph "Recording Process"
        Core["Core Model"] -->|"Executes\nInstructions"| Access["Memory Access"]
        Access -->|"record()"| Recorder["CoreRecorder/\nOOOCoreRecorder"]
        Recorder -->|"recordAccess()"| Events["Create Timing Events"]
        Events -->|"Store in"| EventRec["EventRecorder"]
    end
    
    subgraph "Phase Transitions"
        BOUND["Bound Phase"] -->|"cSimStart()"| Prepare["Prepare Events"]
        Prepare -->|"Phase Change"| WEAVE["Weave Phase"]
        WEAVE -->|"cSimEnd()"| Adjust["Adjust Timing"]
        Adjust -->|"Phase Change"| BOUND
    end
```

Sources: [src/core_recorder.cpp:52-241](), [src/ooo_core_recorder.cpp:102-163](), [src/ooo_core_recorder.cpp:195-218]()

### CoreRecorder vs OOOCoreRecorder

The two recorder types serve similar purposes but handle events differently to model the respective core architectures:

| Feature | CoreRecorder | OOOCoreRecorder |
|---------|--------------|-----------------|
| Event Creation | Simple, sequential event chain | Complex event scheduling with issue/dispatch/response events |
| Event Tracking | Tracks a single event chain | Manages futureResponses priority queue of upcoming events |
| Memory Access Handling | Linear access recording | Records cycle-accurate dispatch and response timings |
| State Management | Maintains simple state transitions | Manages more complex state with out-of-order execution |

Sources: [src/core_recorder.h:26-99](), [src/ooo_core_recorder.h:26-124](), [src/core_recorder.cpp:117-147](), [src/ooo_core_recorder.cpp:215-268]()

### Out-of-Order Event Recording

The OOOCoreRecorder manages a more complex sequence of events to model out-of-order execution:

1. **Issue Events**: Mark when instructions are issued
2. **Dispatch Events**: Mark when memory operations are dispatched
3. **Response Events**: Mark when responses from memory are received

These events are linked together with parent-child relationships to enforce proper timing dependencies. The recorder maintains a priority queue of future responses to handle out-of-order completions.

```mermaid
sequenceDiagram
    participant Core as OOO Core
    participant Rec as OOOCoreRecorder
    participant ER as EventRecorder
    participant Mem as Memory System
    
    Core->>Rec: record(curCycle, dispatchCycle, respCycle)
    Rec->>ER: hasRecord()?
    alt Has Record
        Rec->>Rec: recordAccess(curCycle, dispatchCycle, respCycle)
        Rec->>Rec: addIssueEvent(curCycle)
        Rec->>ER: Create OOOIssueEvent
        Rec->>ER: Create OOODispatchEvent
        Rec->>ER: Link with previous events
        
        alt GET Access
            Rec->>ER: Create OOORespEvent
            Rec->>Rec: Add to futureResponses queue
        else PUT Access
            Note over Rec: No response event needed
        end
    end
    
    Note over Core,Mem: Later, during weave phase...
    
    ER->>Rec: reportIssueEventSimulated(...)
    Rec->>Rec: Update lastEvSimulated information
```

Sources: [src/ooo_core_recorder.cpp:153-268](), [src/ooo_core_recorder.h:38-77]()

## Memory Management for Events

The Core Event Recording system uses a specialized memory management approach through the slab allocator to efficiently handle the large number of short-lived timing events.

### Slab Allocation

The `SlabAlloc` class provides efficient memory management for timing events:

1. Events are allocated in fixed-size slabs (64KB by default)
2. Slabs are garbage-collected when all events within them are completed
3. This approach reduces memory fragmentation and allocation overhead

```mermaid
flowchart TD
    subgraph "Slab Memory Management"
        EventRec["EventRecorder"] -->|"Contains"| SlabAlloc["SlabAlloc"]
        SlabAlloc -->|"Allocates"| Slab1["Slab 1"]
        SlabAlloc -->|"Allocates"| Slab2["Slab 2"]
        SlabAlloc -->|"Allocates"| SlabN["Slab N"]
        
        Slab1 -->|"Contains"| Events1["Timing Events"]
        Slab2 -->|"Contains"| Events2["Timing Events"]
        SlabN -->|"Contains"| EventsN["Timing Events"]
        
        Events1 -.->|"Free Event"| DecCount["Decrement liveElems"]
        DecCount -->|"liveElems == 0"| Free["Free Slab"]
        Free -->|"Return to"| FreeList["Free List"]
        FreeList -.->|"Reuse"| SlabAlloc
    end
```

Sources: [src/slab_alloc.h:26-171]()

### Memory Lifecycle

The memory lifecycle for events follows these steps:

1. `EventRecorder` requests memory from its `SlabAlloc`
2. Events are created in this memory and linked together
3. When an event is completed, it calls `done()` which notifies children
4. The event's memory is freed back to its slab
5. When all events in a slab are freed, the slab may be recycled

This specialized memory management is crucial for handling the millions of events that can be generated during simulation without running out of memory or suffering from excessive allocation overhead.

Sources: [src/slab_alloc.h:52-169](), [src/timing_event.h:191-269]()

## Phase-Based Execution

Core Event Recording operates within zsim's phase-based execution model:

### Bound Phase

During the bound phase:
1. Cores execute instructions functionally
2. Memory accesses are recorded through `record()` calls
3. TimingRecords are created and stored in EventRecorder
4. The simulation runs without contention modeling

```mermaid
flowchart LR
    subgraph "Bound Phase"
        Core["Core Model"] -->|"Execute Instructions"| MemAccess["Memory Access"]
        MemAccess -->|"record()"| Recorder["CoreRecorder"]
        Recorder -->|"recordAccess()"| Event["Create Events"]
        Event -->|"Store"| EVRec["EventRecorder"]
        
        Core -->|"notifyJoin()/notifyLeave()"| State["Update State"]
    end
```

Sources: [src/core_recorder.cpp:65-116](), [src/ooo_core_recorder.cpp:102-204]()

### Weave Phase

During the weave phase:
1. `cSimStart()` prepares events for contention simulation
2. Events are executed according to their timing dependencies
3. `cSimEnd()` adjusts timing to account for contention
4. Cycle accounting is updated

```mermaid
flowchart LR
    subgraph "Weave Phase"
        cSimStart["cSimStart()"] -->|"Prepare Events"| Queue["Event Queue"]
        Queue -->|"Process Events"| Simulate["simulate()"]
        Simulate -->|"Update Timing"| Contention["Model Contention"]
        Contention -->|"Complete Events"| done["done()"]
        done -->|"Notify Children"| ChildEvents["Child Events"]
        cSimEnd["cSimEnd()"] -->|"Adjust Timing"| Account["Cycle Accounting"]
    end
```

Sources: [src/core_recorder.cpp:150-219](), [src/ooo_core_recorder.cpp:276-358]()

### Cycle Accounting

Both recorders maintain careful cycle accounting:
1. `gapCycles` tracks the difference between phases
2. `totalHaltedCycles` tracks time when core is not executing
3. `totalGapCycles` tracks accumulated contention cycles

This accounting allows for accurate performance statistics and proper synchronization between the bound and weave phases.

Sources: [src/core_recorder.cpp:232-241](), [src/ooo_core_recorder.cpp:367-376]()

## Summary

The Core Event Recording system is a critical component of zsim that enables accurate timing simulation through:

1. Recording memory accesses and their timing during core execution
2. Creating a dependency graph of timing events
3. Efficiently managing memory for these events using slab allocation
4. Processing events during the contention simulation phase
5. Maintaining accurate cycle accounting across phases

This system bridges the functional simulation in the bound phase with the timing simulation in the weave phase, allowing zsim to achieve both high speed and accuracy.

---

# Page: Memory Hierarchy

# Memory Hierarchy

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/cache.cpp](src/cache.cpp)
- [src/init.cpp](src/init.cpp)
- [src/str.h](src/str.h)
- [src/zsim.h](src/zsim.h)

</details>



## Purpose and Scope

This document describes the memory hierarchy subsystem in zsim, which is responsible for simulating memory access operations, caches, and memory controllers. The memory hierarchy in zsim is highly configurable and can model various cache configurations, replacement policies, and memory controller types to support detailed simulation of modern computer systems.

This page covers the architecture of cache components, memory controllers, and how they interact within the simulation framework. For details about how cores interact with the memory subsystem, see [Core Models](#3). For information about how events are processed in the simulation loop, see [Core Simulation Loop](#2.1).

## Memory Hierarchy Overview

The memory hierarchy in zsim consists of a tree of memory objects connected through parent-child relationships. At the top level are the cores that generate memory requests. At the bottom level are memory controllers that service these requests. In between are various levels of caches organized in a hierarchical manner.

```mermaid
graph TD
    subgraph "Memory Hierarchy Structure"
        Cores["Cores"] -->|"Memory Requests"| L1["L1 Caches"]
        L1 -->|"Misses"| L2["L2 Caches"]
        L2 -->|"Misses"| LLC["Last-Level Cache (LLC)"]
        LLC -->|"Misses"| MEM["Memory Controllers"]
        
        L1 -.->|"coherence"| L1
        L2 -.->|"coherence"| L2
        LLC -.->|"coherence"| LLC
    end
```

Sources: [src/init.cpp:422-599]()

The memory hierarchy is built during initialization by a series of functions in `init.cpp` that construct caches and memory controllers according to the simulator configuration. The hierarchy is organized as a tree where each node is a "cache group" that can contain multiple banks and instances of caches.

## Cache Architecture

Caches in zsim are implemented as composite objects consisting of four main components:

1. **Cache Bank**: The basic unit of caching that contains cache lines
2. **Cache Array**: The data structure that stores and organizes cache lines
3. **Replacement Policy**: Determines which lines to evict when space is needed
4. **Coherence Controller (CC)**: Maintains cache coherence across the hierarchy

```mermaid
graph TD
    subgraph "Cache Architecture"
        CA["Cache"] -->|"contains"| CacheArray["Cache Array"]
        CA -->|"uses"| ReplPolicy["Replacement Policy"]
        CA -->|"controlled by"| CC["Coherence Controller"]
        
        CacheArray -->|"implements"| ArrayType["Array Type (SetAssoc, Z, IdealLRU)"]
        ReplPolicy -->|"implements"| ReplType["Policy Type (LRU, LFU, TreeLRU, etc.)"]
        CC -->|"implements"| CCType["CC Type (MESI, Terminal CC)"]
    end
```

Sources: [src/cache.cpp:33-46](), [src/init.cpp:85-299]()

### Cache Types

zsim supports several types of caches:

| Cache Type | Description |
|------------|-------------|
| Simple     | Basic cache implementation for non-terminal (not connected directly to cores) caches |
| Timing     | Advanced cache with timing models for latency simulation |
| Tracing    | Cache that records memory access traces |
| FilterCache | Optimized terminal cache (connected directly to cores) that filters memory requests |

Sources: [src/init.cpp:272-290]()

### Cache Arrays

The cache array is the data structure that stores and organizes cache lines. zsim supports several types:

| Array Type | Description |
|------------|-------------|
| SetAssoc   | Traditional set-associative cache organization |
| Z          | Z-Cache organization, supporting more replacement candidates |
| IdealLRU   | Ideal LRU implementation with perfect replacement |
| IdealLRUPart | Ideal LRU with partitioning support |

Sources: [src/init.cpp:234-251]()

### Cache Replacement Policies

The replacement policy determines which cache line to evict when a cache is full. zsim supports:

| Policy Type | Description |
|-------------|-------------|
| LRU         | Least Recently Used policy |
| LFU         | Least Frequently Used policy |
| TreeLRU     | LRU implemented with a tree structure |
| NRU         | Not Recently Used policy |
| Rand        | Random replacement policy |
| WayPart     | Way partitioning for shared caches |
| Vantage     | Scalable and efficient cache partitioning scheme |
| IdealLRUPart | Ideal LRU with explicit partitioning |

Sources: [src/init.cpp:145-227]()

## Memory Controller Architecture

Memory controllers in zsim represent the interface between the cache hierarchy and main memory. Different memory controller types are available to model various memory technologies and behaviors:

```mermaid
graph TD
    subgraph "Memory Controller Types"
        MC["Memory Controller"] --> Simple["Simple Memory"]
        MC --> MD1["MD1 Memory"]
        MC --> WeaveMD1["Weave MD1 Memory"]
        MC --> WeaveSimple["Weave Simple Memory"]
        MC --> DDR["DDR Memory"]
        MC --> DRAMSim["DRAMSim Memory"]
        MC --> Detailed["Detailed Memory"]
    end
```

Sources: [src/init.cpp:326-370]()

### Memory Controller Types

| Controller Type | Description |
|-----------------|-------------|
| Simple          | Basic memory controller with fixed latency |
| MD1             | Memory controller with bandwidth modeling |
| WeaveMD1        | MD1 with support for weaved simulation |
| WeaveSimple     | Simple with support for weaved simulation |
| DDR             | Detailed DDR memory model |
| DRAMSim         | Integration with DRAMSim memory simulator |
| Detailed        | Custom detailed memory controller |

Sources: [src/init.cpp:302-323](), [src/init.cpp:334-368]()

## Cache Coherence

zsim implements the MESI (Modified, Exclusive, Shared, Invalid) cache coherence protocol to maintain consistency across the cache hierarchy. Two types of coherence controllers are available:

1. **MESICC**: Used for non-terminal caches
2. **MESITerminalCC**: Used for terminal caches (connected directly to cores)

The coherence controllers handle operations such as:
- Handling memory requests (GETS, GETX) from higher level caches
- Sending invalidation requests to maintain coherence
- Managing cache line states according to the MESI protocol
- Coordinating with other caches in the hierarchy

```mermaid
graph LR
    subgraph "MESI State Transitions"
        I["Invalid"] -->|"GETS (no sharers)"| E["Exclusive"]
        I -->|"GETS (has sharers)"| S["Shared"]
        I -->|"GETX"| M["Modified"]
        E -->|"Write"| M
        E -->|"INV"| I
        S -->|"GETX"| M
        S -->|"INV"| I
        M -->|"GETS from other"| S
        M -->|"INV"| I
    end
```

Sources: [src/init.cpp:264-269]()

## Memory Hierarchy Configuration

The memory hierarchy in zsim is highly configurable through the configuration file. Each cache and memory controller can be customized with various parameters.

### Cache Configuration Example

```
sys.caches.l1d.size = 32768  # 32KB
sys.caches.l1d.banks = 1
sys.caches.l1d.type = "Simple"
sys.caches.l1d.array.type = "SetAssoc"
sys.caches.l1d.array.ways = 8
sys.caches.l1d.repl.type = "LRU"
sys.caches.l1d.latency = 4
```

Sources: [src/init.cpp:394-417]()

### Memory Controller Configuration Example

```
sys.mem.type = "DDR"
sys.mem.ranksPerChannel = 4
sys.mem.banksPerRank = 8
sys.mem.pageSize = 8192
sys.mem.tech = "DDR3-1333-CL10"
```

Sources: [src/init.cpp:302-324]()

## Memory Hierarchy Construction

During initialization, zsim builds the memory hierarchy by constructing the caches and memory controllers and connecting them according to the configuration. This process follows these steps:

1. Parse the configuration to identify cache groups and their relationships
2. Build the memory controllers
3. Build each cache group, starting from the LLC (Last-Level Cache)
4. Connect the caches and memory controllers according to the hierarchy

```mermaid
flowchart TD
    subgraph "Memory Hierarchy Construction"
        config["Parse Configuration"] --> parentMap["Build Parent-Child Maps"]
        parentMap --> llc["Identify LLC"]
        llc --> buildCaches["Build Cache Groups"]
        buildCaches --> buildMem["Build Memory Controllers"]
        buildMem --> connect["Connect Components"]
    end
```

Sources: [src/init.cpp:422-456](), [src/init.cpp:497-520](), [src/init.cpp:525-599]()

## Memory Access Flow

When a memory access is initiated by a core, it propagates through the memory hierarchy as follows:

1. Core generates a memory request (load/store)
2. Request is sent to the L1 cache
3. If hit, the request is serviced by the L1 cache
4. If miss, the request is forwarded to the next level cache
5. This process continues until a hit occurs or the request reaches main memory
6. Response travels back through the hierarchy to the core

```mermaid
sequenceDiagram
    participant Core
    participant L1 as L1 Cache
    participant L2 as L2 Cache
    participant LLC as Last-Level Cache
    participant Mem as Memory Controller
    
    Core->>L1: "Memory Request (addr)"
    alt Hit in L1
        L1->>Core: "Response (data)"
    else Miss in L1
        L1->>L2: "GETS/GETX Request"
        alt Hit in L2
            L2->>L1: "Response (data)"
            L1->>Core: "Response (data)"
        else Miss in L2
            L2->>LLC: "GETS/GETX Request"
            alt Hit in LLC
                LLC->>L2: "Response (data)"
                L2->>L1: "Response (data)"
                L1->>Core: "Response (data)"
            else Miss in LLC
                LLC->>Mem: "Memory Request"
                Mem->>LLC: "Response (data)"
                LLC->>L2: "Response (data)"
                L2->>L1: "Response (data)"
                L1->>Core: "Response (data)"
            end
        end
    end
```

Sources: [src/cache.cpp:61-126]()

## Event Recording and Timing

The memory hierarchy is integrated with zsim's event recording system to model timing accurately. When a memory access occurs, timing events are created to represent the latency of the operation. These events are then processed by the contention simulator to model resource contention accurately.

Key components of this process include:

1. **EventRecorder**: Records timing events generated by memory accesses
2. **TimingEvent**: Represents a timing-relevant operation with start and end cycles
3. **ContentionSim**: Simulates resource contention by processing timing events

Sources: [src/cache.cpp:82-118]()

## Relation to Other Subsystems

The memory hierarchy interacts with several other subsystems in zsim:

1. **Core Models**: Generate memory requests that are serviced by the memory hierarchy
2. **Event Recording**: Records timing events generated by memory accesses
3. **Statistics Collection**: Collects and reports statistics about the memory hierarchy
4. **Process Management**: Manages processes that use the memory hierarchy

These interactions are coordinated through global structures like `GlobSimInfo` in `zsim.h`, which contains pointers to the various components of the simulation.

Sources: [src/zsim.h:76-184]()

---

# Page: Cache System

# Cache System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/cache.cpp](src/cache.cpp)
- [src/hash.cpp](src/hash.cpp)
- [src/hash.h](src/hash.h)

</details>



## Purpose and Scope

This document details the cache system implementation in zsim, including cache hierarchy organization, cache coherence protocols, replacement policies, and access/invalidation handling. The cache system is a critical component of the memory hierarchy simulation, providing realistic modeling of cache behavior in modern processors. For related topics, see [Memory Hierarchy](#4) for a broader overview and [Memory Controller](#4.2) for DRAM modeling.

## Cache Architecture

The cache system in zsim is designed to be modular and flexible, supporting different cache configurations, coherence protocols, and replacement policies. Each cache consists of several key components, as illustrated below:

```mermaid
classDiagram
    class Cache {
        -CC* cc
        -CacheArray* array
        -ReplPolicy* rp
        -uint32_t numLines
        -uint32_t accLat
        -uint32_t invLat
        -g_string name
        +access(MemReq& req)
        +startInvalidate()
        +finishInvalidate(InvReq& req)
    }
    
    class CC {
        +startAccess(MemReq& req)
        +shouldAllocate(MemReq& req)
        +processEviction(...)
        +processAccess(...)
        +processInv(...)
    }
    
    class CacheArray {
        +lookup(Address lineAddr, MemReq* req, bool updateReplacement)
        +preinsert(Address lineAddr, MemReq* req, Address* wbLineAddr)
        +postinsert(Address lineAddr, MemReq* req, uint32_t lineId)
    }
    
    class ReplPolicy {
        +update(uint32_t id, const MemReq* req)
        +rank(const MemReq* req)
    }
    
    Cache --> "1" CC : coherence control
    Cache --> "1" CacheArray : storage
    Cache --> "1" ReplPolicy : replacement
```

Sources: [src/cache.cpp:33-34]()

The cache system consists of several key components:

1. **Cache**: The main component responsible for handling memory accesses and invalidations.
2. **Cache Coherence Controller (CC)**: Manages the coherence protocol, handling state transitions and ensuring memory consistency.
3. **Cache Array**: Provides the actual storage for cache lines and handles lookups and insertions.
4. **Replacement Policy**: Determines which lines to evict when the cache is full.

### Cache Hierarchy Organization

Cache objects can be organized into hierarchies to simulate multi-level cache systems like those found in modern processors. The hierarchy is established through parent-child relationships:

```mermaid
graph TD
    subgraph "Core 0"
        L1D0["L1 Data Cache"]
        L1I0["L1 Instruction Cache"]
    end
    
    subgraph "Core 1"
        L1D1["L1 Data Cache"]
        L1I1["L1 Instruction Cache"]
    end
    
    subgraph "Per-Core L2"
        L2_0["L2 Cache"]
        L2_1["L2 Cache"]
    end
    
    subgraph "Shared LLC"
        L3["L3 Cache"]
    end
    
    L1D0 --> L2_0
    L1I0 --> L2_0
    L1D1 --> L2_1
    L1I1 --> L2_1
    
    L2_0 --> L3
    L2_1 --> L3
    
    L3 --> Memory["Memory Controller"]
```

Sources: [src/cache.cpp:40-46]()

## Cache Operations

### Access Handling

The core of the cache system is the `access` method, which handles memory requests from higher levels of the hierarchy. The access flow is illustrated below:

```mermaid
sequenceDiagram
    participant Core
    participant Cache
    participant CC as CoherenceController
    participant Array as CacheArray
    participant RP as ReplacementPolicy
    
    Core->>Cache: access(MemReq)
    Cache->>CC: startAccess(req)
    
    alt skipAccess == false
        Cache->>Array: lookup(lineAddr, req, updateReplacement)
        
        alt lineId == -1 && shouldAllocate
            Cache->>Array: preinsert(lineAddr, req, wbLineAddr)
            Cache->>CC: processEviction(req, wbLineAddr, lineId)
            Cache->>Array: postinsert(lineAddr, req, lineId)
        end
        
        Cache->>CC: processAccess(req, lineId)
    end
    
    Cache->>CC: endAccess(req)
    Cache-->>Core: return respCycle
```

Sources: [src/cache.cpp:61-126]()

The key steps in cache access are:

1. The cache coherence controller checks if the access should proceed
2. The cache array looks up the requested line
3. If the line is not present and should be allocated:
   - Find a victim line to replace
   - Process any eviction (may involve communicating with other caches)
   - Insert the new line
4. Process the access according to the coherence protocol
5. Return the response cycle (when the access completes)

### Invalidation Handling

Cache invalidations occur when a cache line needs to be removed or downgraded due to coherence requirements. The invalidation process has two phases:

1. `startInvalidate()`: Initiates the invalidation process
2. `finishInvalidate(InvReq& req)`: Completes the invalidation, updating cache state

Sources: [src/cache.cpp:128-141]()

## Cache Coherence

Cache coherence ensures that multiple caches have a consistent view of memory. The zsim cache system supports coherence protocols through the CC (Cache Coherence) component.

The coherence controller is responsible for:

1. Managing state transitions based on access types
2. Handling evictions and invalidations
3. Coordinating with other caches in the hierarchy

The most common coherence protocol used is MESI (Modified, Exclusive, Shared, Invalid), which tracks the state of each cache line.

```mermaid
stateDiagram-v2
    [*] --> I: Initial State
    
    I --> E: Load/GetX (no other copies)
    I --> S: Load/GetS (other copies exist)
    
    E --> M: Store/GetX
    S --> M: Store/GetX
    
    M --> I: Invalidate/Eviction
    E --> I: Invalidate/Eviction
    S --> I: Invalidate/Eviction
    
    M --> S: Other Cache GetS
    E --> S: Other Cache GetS
    
    state I {
        description: "Invalid"
    }
    state M {
        description: "Modified"
    }
    state E {
        description: "Exclusive"
    }
    state S {
        description: "Shared"
    }
```

During cache operations, the coherence controller performs several key functions:

1. `startAccess`: Initial check to determine if access should proceed
2. `shouldAllocate`: Determines if a cache line should be allocated on miss
3. `processEviction`: Handles eviction of a cache line
4. `processAccess`: Processes access according to coherence protocol
5. `processInv`: Processes invalidations from other caches

Sources: [src/cache.cpp:63-77](), [src/cache.cpp:90](), [src/cache.cpp:137]()

## Cache Arrays and Indexing

The CacheArray component provides the actual storage for cache lines. It supports several operations:

- `lookup`: Find a cache line by address
- `preinsert`: Find a victim line to replace
- `postinsert`: Complete the insertion of a new line

Different types of cache arrays can be implemented, such as set-associative caches with different replacement policies.

### Cache Indexing through Hashing

Zsim uses hash functions to map addresses to cache sets, which helps reduce conflict misses and improve cache utilization. The hashing implementation is found in `hash.h` and `hash.cpp`.

```mermaid
graph TD
    addr["Memory Address"] --> hashFunc["Hash Function"]
    hashFunc --> index["Cache Set Index"]
    
    subgraph "Hash Function Types"
        h3["H3HashFamily"]
        sha1["SHA1HashFamily"]
        id["IdHashFamily"]
    end
    
    hashFunc --> h3
    hashFunc --> sha1
    hashFunc --> id
```

Three types of hash functions are available:

1. **H3HashFamily**: A matrix-based universal hash function that provides good distribution properties. It supports configurable output sizes (8, 16, 32, or 64 bits).

2. **SHA1HashFamily**: Uses the SHA-1 cryptographic hash function for address mapping. This provides very good distribution but is more computationally expensive.

3. **IdHashFamily**: A simple identity function that does not modify the input address. This is used when no hashing is desired.

Sources: [src/hash.h:32-69](), [src/hash.cpp:32-177]()

## Cache Replacement Policies

Replacement policies determine which cache line to evict when a new line needs to be inserted and the cache is full. Common replacement policies include:

| Policy | Description | Advantages | Disadvantages |
|--------|-------------|------------|--------------|
| LRU (Least Recently Used) | Evicts the line that hasn't been accessed for the longest time | Good performance for temporal locality | Requires tracking access order |
| Random | Randomly selects a line to evict | Simple to implement, low overhead | May evict recently used lines |
| RRIP (Re-Reference Interval Prediction) | Predicts re-reference intervals for cache lines | Good for scan-resistant workloads | More complex than LRU |
| NRU (Not Recently Used) | Simple approximation of LRU with single bit | Low implementation overhead | Less precise than full LRU |

The replacement policy is implemented through the ReplPolicy interface, which provides two main operations:

1. `update`: Updates the replacement state when a line is accessed
2. `rank`: Determines the relative priority of lines for replacement

## Timing and Event Processing

Cache operations are timed, with latencies specified for accesses (`accLat`) and invalidations (`invLat`). These latencies are used to calculate when an operation completes.

The cache system integrates with zsim's event recording system to track timing dependencies between events:

```mermaid
sequenceDiagram
    participant Core
    participant Cache
    participant EventRec as EventRecorder
    
    Core->>Cache: access(req)
    Cache->>EventRec: hasRecord()
    
    alt writeback access generated record
        Cache->>EventRec: popRecord()
        Note over Cache,EventRec: Store writeback record
    end
    
    Cache->>Cache: process access
    
    alt both writeback and access have records
        Cache->>EventRec: popRecord()
        Cache->>EventRec: new DelayEvent()
        Cache->>EventRec: connect events
        Cache->>EventRec: pushRecord(combined)
    end
    
    Cache-->>Core: return respCycle
```

Sources: [src/cache.cpp:81-118]()

## Cache System Configuration

Caches in zsim are configured through the configuration file. Key parameters include:

- Cache size and line size
- Associativity
- Access and invalidation latencies
- Coherence protocol
- Replacement policy
- Parent-child relationships to establish the hierarchy

Each cache in the hierarchy can have different parameters, allowing simulation of realistic memory hierarchies with different L1, L2, and L3 characteristics.

---

# Page: Memory Controller

# Memory Controller

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/detailed_mem.cpp](src/detailed_mem.cpp)
- [src/hdf5_stats.cpp](src/hdf5_stats.cpp)
- [src/init.cpp](src/init.cpp)
- [src/str.h](src/str.h)
- [src/zsim.h](src/zsim.h)

</details>



This document provides a detailed explanation of the memory controller subsystem in zsim. The memory controller is responsible for simulating DRAM memory behavior including timing constraints, power consumption, and command scheduling. It acts as the interface between the cache hierarchy and simulated main memory. For information about the overall cache hierarchy, see [Memory Hierarchy](#4).

## 1. Overview

The memory controller in zsim processes memory requests from the cache hierarchy and models DRAM timing parameters to accurately simulate memory access latencies. It supports various memory controller implementations with different levels of detail, from simple fixed-latency models to detailed DRAM timing models.

zsim offers several memory controller types:

| Type | Description |
|------|-------------|
| `SimpleMemory` | Basic model with fixed access latency |
| `MD1Memory` | Memory-dependent (MD1) queuing model with bandwidth constraints |
| `WeaveMD1Memory` | MD1 model with support for weave phase simulation |
| `WeaveSimpleMemory` | Simple model with weave phase support |
| `DDRMemory` | Detailed DDR DRAM model with timing parameters |
| `DRAMSimMemory` | Integration with DRAMSim external simulator |
| `MemControllerBase` | Detailed model with explicit channel, rank, and bank modeling |

Sources: [src/init.cpp:326-369]()

## 2. Architecture and Components

The memory controller models the hierarchical structure of DRAM memory systems:

```mermaid
graph TD
    MemCtrl["Memory Controller"]
    Channel1["Channel 0"]
    Channel2["Channel 1"]
    Rank1["Rank 0"]
    Rank2["Rank 1"]
    Bank1["Bank 0"]
    Bank2["Bank 1"]
    Bank3["Bank 2"]
    Bank4["Bank 3"]
    
    MemCtrl --> Channel1
    MemCtrl --> Channel2
    Channel1 --> Rank1
    Channel1 --> Rank2
    Rank1 --> Bank1
    Rank1 --> Bank2
    Rank2 --> Bank3
    Rank2 --> Bank4
```

Memory Controller Component Hierarchy

Sources: [src/detailed_mem.cpp:963-1005](), [src/detailed_mem.cpp:116-132](), [src/detailed_mem.cpp:31-73]()

### 2.1 Implementation Components

The detailed memory controller implementation consists of several key classes that model different aspects of DRAM memory:

```mermaid
classDiagram
    class MemControllerBase {
        -MemChannelBase[] chnls
        -MemSchedulerDefault[] sches
        -MemParam* mParam
        +access(MemReq& req)
        +enqueue(MemAccessEventBase* ev)
        +LatencySimulate(Address addr, uint64_t cycle, MemAccessType type)
        +ReturnChannel(Address addr)
    }
    
    class MemChannelBase {
        -MemRankBase[] ranks
        -MemParam* mParam
        +LatencySimulate(Address lineAddr, uint64_t cycle, MemAccessType type)
        +AddressMap(Address addr, row, col, rank, bank)
        +IsRowBufferHit(row, rank, bank)
        +UpdateRefreshNum(rank, cycle)
    }
    
    class MemRankBase {
        -bool[] bankinfo
        -uint32_t[] lastRow
        -uint64_t[] lastActCycle
        -uint64_t[] lastRdWrCycle
        -uint64_t[] lastPreCycle
        +access(cycle, issuedCycle, row, col, bank, type)
        +refresh(lastCycle)
        +GetActiveBankCount()
    }
    
    class MemSchedulerDefault {
        -g_vector~MemSchedQueueElem~ rdQueue
        -g_vector~MemSchedQueueElem~ wrQueue
        -g_vector~MemSchedQueueElem~ wrDoneQueue
        +CheckSetEvent(MemAccessEventBase* ev)
        +GetEvent(MemAccessEventBase*& ev, Address& addr, MemAccessType& type)
        +FindBestRequest(queue, idx)
    }
    
    MemControllerBase "1" --> "many" MemChannelBase : contains
    MemControllerBase "1" --> "many" MemSchedulerDefault : contains
    MemChannelBase "1" --> "many" MemRankBase : contains
    MemSchedulerDefault --> MemChannelBase : references
```

Implementation Classes of Memory Controller

Sources: [src/detailed_mem.cpp:963-1005](), [src/detailed_mem.cpp:116-132](), [src/detailed_mem.cpp:31-73](), [src/detailed_mem.cpp:845-959]()

## 3. Memory Access Flow

When a memory request arrives at the memory controller, it follows a complex path through the system:

```mermaid
sequenceDiagram
    participant LLC as "Last Level Cache"
    participant MemCtrl as "Memory Controller"
    participant MemChnl as "Memory Channel"
    participant Bank as "DRAM Bank"
    
    LLC->>MemCtrl: Memory Request
    MemCtrl->>MemCtrl: ReturnChannel(addr)
    MemCtrl->>MemChnl: LatencySimulate(addr, cycle, type)
    MemChnl->>MemChnl: AddressMap(addr, row, col, rank, bank)
    MemChnl->>MemChnl: IsRowBufferHit(row, rank, bank)
    
    alt Open Page Policy with Row Buffer Hit
        MemChnl->>Bank: Read/Write Command
    else Open Page Policy with Row Buffer Miss
        MemChnl->>Bank: Precharge Command
        MemChnl->>Bank: Activate Command
        MemChnl->>Bank: Read/Write Command
    else Closed Page Policy
        MemChnl->>Bank: Activate Command
        MemChnl->>Bank: Read/Write Command
        MemChnl->>Bank: Precharge Command
    end
    
    MemChnl->>MemCtrl: Return Latency
    MemCtrl->>LLC: Memory Response
```

Memory Access Processing Flow

Sources: [src/detailed_mem.cpp:349-440](), [src/detailed_mem.cpp:1102-1135]()

### 3.1 Request Scheduling

For detailed memory controller implementations that use the scheduler, memory requests are processed as follows:

1. The memory controller enqueues the request via `enqueue()`
2. The scheduler checks if the request can be satisfied from write queues (potential write-read forwarding)
3. The scheduler prioritizes requests based on:
   - Row buffer hits (prioritize accesses to open rows)
   - Read/write balance (switch priorities based on write queue occupancy)
4. The scheduler issues the request to the appropriate channel

Sources: [src/detailed_mem.cpp:1048-1073](), [src/detailed_mem.cpp:845-959]()

### 3.2 Address Mapping

The memory controller maps memory addresses to physical locations (channel, rank, bank, row, column) using configurable address mapping schemes:

```
| Address Mapping Schemes (interleaveType)                              |
|-----------------------------------------------------------------------|
| 0: | Row | ColH | Bank | Rank | Chnl | ColL | DataBus |               |
| 1: | Row | ColH | Rank | Bank | Chnl | ColL | DataBus |               |
| 2: | Row | Bank | ColH | Rank | Chnl | ColL | DataBus |               |
| 3: | Row | Rank | ColH | Bank | Chnl | ColL | DataBus |               |
| 4: | Row | Bank | Rank | ColH | Chnl | ColL | DataBus |               |
| 5: | Row | Rank | Bank | ColH | Chnl | ColL | DataBus |               |
| 6: | Row | Rank | Bank | Chnl | Column | DataBus |                    |
| 7: | Row | Rank | Chnl | Bank | Column | DataBus |                    |
| 8: | Row | Chnl | Rank | Bank | Column | DataBus |                    |
```

The choice of address mapping scheme affects memory performance by influencing spatial locality and bank parallelism.

Sources: [src/detailed_mem.cpp:601-721](), [src/detailed_mem.cpp:1238-1280]()

## 4. DRAM Command Timing

The memory controller models the detailed timing constraints of DRAM operations:

### 4.1 Key DRAM Commands

- **Activate (ACT)**: Opens a row in a bank, making it accessible for reads/writes
- **Precharge (PRE)**: Closes an open row in a bank
- **Read/Write (RD/WR)**: Transfers data to/from an open row
- **Refresh (REF)**: Periodically refreshes DRAM cells to prevent data loss

### 4.2 Timing Constraints

The memory controller enforces numerous timing constraints, including:

| Parameter | Description |
|-----------|-------------|
| tRCD | RAS to CAS Delay (time between Activate and Read/Write) |
| tRP | Row Precharge time (time to close a row) |
| tCAS/tCL | Column Access Strobe latency (Read command to data) |
| tRAS | Row Access Strobe active time (minimum time row must be open) |
| tRC | Row Cycle time (tRAS + tRP, full row access cycle) |
| tRRD | Rank-to-Rank Delay (minimum time between activates to different ranks) |
| tFAW | Four Activate Window (limits activates within a time window) |
| tWR | Write Recovery time (Write to Precharge delay) |
| tREFI | Refresh Interval (time between refresh commands) |
| tRFC | Refresh Cycle time (time to complete a refresh) |

Sources: [src/detailed_mem.cpp:273-333](), [src/detailed_mem.cpp:140-195]()

## 5. Row Buffer Management

zsim supports both open and closed row buffer policies:

- **Open Page Policy**: Keeps rows open after access. Beneficial for workloads with spatial locality (sequential access patterns), as subsequent accesses to the same row avoid activate latency.

- **Closed Page Policy**: Automatically precharges (closes) rows after each access. Better for random access patterns where consecutive accesses are unlikely to hit the same row.

The memory controller can also implement a hybrid policy with limited row hits (defined by `maxRowHits`), which balances throughput and fairness.

Sources: [src/detailed_mem.cpp:349-440](), [src/init.cpp:315-316]()

## 6. Power Modeling

The detailed memory controller includes DRAM power modeling capabilities:

```mermaid
graph TD
    subgraph "Power Components"
        A["Background Power"]
        B["Active/Precharge Power"]
        C["Burst Power"]
        D["Refresh Power"]
        E["DQ/Termination Power"]
    end
    
    subgraph "Power States"
        F["Active Standby"]
        G["Idle Standby"]
        H["Active Power-Down"]
        I["Idle Power-Down"]
    end
    
    A --> F
    A --> G
    A --> H
    A --> I
    B --> ACT["Activate Commands"]
    B --> PRE["Precharge Commands"]
    C --> RD["Read Commands"]
    C --> WR["Write Commands"]
    D --> REF["Refresh Commands"]
    E --> BUS["Data Bus Activity"]
```

DRAM Power Model Components

The power model accounts for:

1. **Background Power**: Power consumed in different states (active/idle standby, power-down)
2. **Active/Precharge Power**: Power for row activations and precharges
3. **Burst Power**: Power during data transfers (reads/writes)
4. **Refresh Power**: Power for periodic refresh operations
5. **DQ/Termination Power**: Power for data bus and signal termination

The memory controller tracks time spent in different power states and calculates both cumulative average power and current instantaneous power.

Sources: [src/detailed_mem.cpp:794-839](), [src/detailed_mem.cpp:1324-1403]()

## 7. Configuration Options

The memory controller is configured through the zsim configuration file. Key configuration options for the DDR memory controller include:

```
sys.mem.type = "DDR";                 # Memory controller type
sys.mem.ranksPerChannel = 4;          # Number of ranks per channel
sys.mem.banksPerRank = 8;             # Number of banks per rank
sys.mem.pageSize = 8192;              # Row buffer size in bytes
sys.mem.tech = "DDR3-1333-CL10";      # DRAM technology/timing parameters
sys.mem.addrMapping = "rank:col:bank"; # Address mapping scheme
sys.mem.deferWrites = true;           # Defer writes and burst them
sys.mem.closedPage = true;            # Use closed page policy
sys.mem.maxRowHits = 4;               # Maximum consecutive row hits
sys.mem.queueDepth = 16;              # Request queue depth
sys.mem.controllerLatency = 10;       # Additional controller latency
```

Sources: [src/init.cpp:301-324](), [src/init.cpp:326-369]()

## 8. Statistics Collection

The memory controller collects comprehensive statistics to analyze memory system behavior:

| Statistic Category | Metrics |
|--------------------|---------|
| Command Counts | Number of activates, precharges, reads, writes, refreshes |
| Latency | Average read/write latency, latency histograms |
| Power | Background, active, burst, refresh, and total power |
| Bandwidth | Average, current, maximum, and minimum bandwidth |

These statistics are reported periodically and at the end of simulation, providing insights into memory system performance and energy consumption.

Sources: [src/detailed_mem.cpp:1137-1205](), [src/detailed_mem.cpp:1324-1403](), [src/detailed_mem.cpp:1414-1436]()

## 9. Integration with zsim Core

The memory controller integrates with the rest of zsim through the event recording system. When a memory request is processed, the controller creates a `MemAccessEventBase` event that tracks the timing of the request through the memory system.

```mermaid
graph TD
    Core["Core"] --> LLC["Last-Level Cache"]
    LLC --> MemCtrl["Memory Controller"]
    MemCtrl --> EventRec["Event Recorder"]
    EventRec --> ContentionSim["Contention Simulator"]
    
    MemCtrl -- "creates" --> MemAccessEvent["MemAccessEventBase"]
    MemAccessEvent -- "scheduled in" --> EventQueue["Event Queue"]
    EventQueue -- "processed by" --> ContentionSim
```

Memory Controller Integration with zsim Event System

Sources: [src/init.cpp:1102-1135]()

The memory controller is a crucial component of zsim's memory hierarchy, providing accurate modeling of DRAM behavior for architectural simulation.

---

# Page: Process Management

# Process Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/log.h](src/log.h)
- [src/process_tree.cpp](src/process_tree.cpp)
- [src/process_tree.h](src/process_tree.h)
- [src/scheduler.cpp](src/scheduler.cpp)
- [src/virt/fs.cpp](src/virt/fs.cpp)

</details>



This page documents the process management subsystem in zsim, which is responsible for tracking and controlling the execution of simulated processes and threads. The system creates a hierarchical representation of processes, schedules thread execution, handles synchronization mechanisms, and manages process lifecycle events throughout the simulation.

For information about system call virtualization that interacts with this subsystem, see [System Call Virtualization](#6). For details about how process management fits into the overall simulation loop, see [Core Simulation Loop](#2.1).

## Process Tree

The Process Tree maintains a hierarchical representation of all simulated processes in zsim. Each process is represented by a `ProcessTreeNode` object that tracks its state, configuration, and relationship to other processes.

### Process Tree Structure

```mermaid
graph TD
    subgraph "Process Tree"
        Root["Root Node"] -->|"Child"| P0["Process 0"]
        Root -->|"Child"| P1["Process 1"]
        P0 -->|"Child"| P00["Process 0.0"]
        P0 -->|"Child"| P01["Process 0.1"]
        P1 -->|"Dynamic"| PX["..."]
    end
    
    subgraph "ProcessTreeNode"
        PNode["ProcessTreeNode"] 
        PNode -->|"Has"| ProcIdx["procIdx: Unique Process ID"]
        PNode -->|"Has"| GroupIdx["groupIdx: Statistics Group"]
        PNode -->|"Has"| State["State (started, inFastForward, inPause)"]
        PNode -->|"Has"| CoreMask["mask: Core Allocation"]
        PNode -->|"Has"| SyncFF["syncedFastForward Mode"]
        PNode -->|"Has"| Domains["clockDomain, portDomain"]
        PNode -->|"Has"| PatchRoot["patchRoot: FS Virtualization Path"]
    end
```

Sources: [src/process_tree.h:43-148](), [src/process_tree.cpp:41-148]()

The Process Tree is initialized during simulation startup using the `CreateProcessTree()` function, which recursively builds the hierarchy from the configuration file. Each `ProcessTreeNode` contains:

- **Process Identification**
  - `procIdx`: Unique index for the process
  - `groupIdx`: Group index for statistics collection

- **Process State**
  - `started`: Whether the process has started execution
  - `inFastForward`: Whether the process is in fast-forward mode
  - `inPause`: Whether the process is paused

- **Process Configuration**
  - `mask`: Bitmap of cores this process can use
  - `syncedFastForward`: Fast-forward synchronization mode (ALWAYS, MULTIPROCESS, NEVER)
  - `clockDomain`: Clock domain assignment
  - `portDomain`: Port domain assignment
  - `dumpHeartbeats`: Interval for statistics dumping
  - `patchRoot`: Root directory for file system virtualization

Processes can be added to the tree dynamically during simulation via the `getNextChild()` method, which creates a new `ProcessTreeNode` inheriting the parent's configuration.

## Thread Scheduling

The Scheduler manages thread execution across cores, handles thread synchronization, and prevents deadlocks. It maintains multiple queues to track thread states and provides mechanisms for proper synchronization between threads.

### Thread States and Scheduler Components

```mermaid
graph TD
    subgraph "Scheduler Core Components"
        Sched["Scheduler"] -->|"Maintains"| RunQ["runQueue: Ready Threads"]
        Sched -->|"Maintains"| OutQ["outQueue: Running Threads"]
        Sched -->|"Maintains"| SleepQ["sleepQueue: Sleeping Threads"]
        Sched -->|"Tracks"| FL["fakeLeaves: Threads in Syscalls"]
        Sched -->|"Runs"| WD["watchdogThread: Deadlock Prevention"]
    end
    
    subgraph "Thread State Transitions"
        READY["READY State"] -->|"schedule()"| RUNNING["RUNNING State"]
        RUNNING -->|"leave()"| SLEEPING["SLEEPING State"]
        RUNNING -->|"contextSwitch()"| READY
        SLEEPING -->|"join()"| READY
        RUNNING -->|"syscallLeave()"| FAKE["Fake Leave State"]
        FAKE -->|"finishFakeLeave()"| RUNNING
    end
```

Sources: [src/scheduler.cpp:38-270](), [src/scheduler.cpp:274-297]()

The Scheduler's main components include:

- **Thread Queues**
  - `runQueue`: Threads ready to be scheduled
  - `outQueue`: Threads currently running on cores
  - `sleepQueue`: Threads waiting to be woken up
  - `fakeLeaves`: Threads in system calls that haven't been descheduled

- **Watchdog Thread**
  - Runs periodically to check for simulation progress
  - Detects and resolves potential deadlocks
  - Advances simulation time when all threads are blocked
  - Cleans up state for processes that terminated abruptly

### Watchdog Thread Operation

The watchdog thread is a critical component that prevents deadlocks and ensures simulation progress:

1. It monitors threads in "fake leave" state (in system calls but not descheduled)
2. If a thread stays in fake leave state too long, it may be forcibly descheduled
3. It tracks system calls that cause blocking and adds them to a blacklist
4. It manages cleanup of processes that terminated unexpectedly

Sources: [src/scheduler.cpp:94-261]()

## Process Lifecycle

The process management system handles the complete lifecycle of simulated processes from creation to termination.

### Process Lifecycle Flow

```mermaid
sequenceDiagram
    participant App as "Application"
    participant PT as "ProcessTreeNode"
    participant Sched as "Scheduler"
    
    App->>PT: Process Creation
    PT->>PT: Initialize ProcessTreeNode
    App->>PT: Process Start
    PT->>PT: notifyStart()
    Note over PT: Increment activeProcs
    Note over PT: Set FastForward state
    
    App->>PT: Process Heartbeat
    PT->>PT: heartbeat()
    Note over PT: Track progress
    Note over PT: Dump stats if needed
    
    App->>Sched: Thread Execution
    Sched->>Sched: Schedule threads
    
    App->>PT: Process Termination
    PT->>PT: notifyEnd()
    Note over PT: Check for restarts
    Note over PT: Decrement activeProcs
    PT->>Sched: Clean up threads
```

Sources: [src/process_tree.cpp:60-100](), [src/process_tree.cpp:118-141]()

Key lifecycle functions:

- **Start**: `ProcessTreeNode::notifyStart()`
  - Sets the `started` flag
  - Increments global active process count
  - Updates fast-forward counters if needed

- **Heartbeat**: `ProcessTreeNode::heartbeat()`
  - Increments heartbeat counter
  - Triggers statistics dumps if configured threshold is reached
  - Used to track process progress

- **End**: `ProcessTreeNode::notifyEnd()`
  - Exits fast-forward mode if active
  - Handles process restart if configured
  - Decrements global active process count
  - Returns true if this was the last active process

### Fast-Forward Management

Processes can operate in "fast-forward" mode to skip detailed simulation of certain execution phases:

- `enterFastForward()`: Transitions to fast-forward mode
- `exitFastForward()`: Returns to detailed simulation
- `syncedFastForward`: Controls whether fast-forwarding is synchronized across processes

Sources: [src/process_tree.cpp:102-117](), [src/process_tree.h:111-120]()

## Thread Synchronization Mechanisms

The scheduler implements several mechanisms to synchronize threads, particularly around futex (fast userspace mutex) operations.

### Futex Synchronization Flow

```mermaid
graph TD
    subgraph "Futex Operations"
        Wake["Thread Waking Others"] -->|"notifyFutexWakeStart()"| MaxW["Record Max Wakeups"]
        MaxW -->|"notifyFutexWakeEnd()"| ActualW["Record Actual Wakeups"]
        ActualW -->|"futexWakeJoin()"| Match["Match Wake/Wait Operations"]
        
        Wait["Thread Being Woken"] -->|"notifyFutexWaitWoken()"| WaitMark["Mark Thread as Waited"]
        WaitMark -->|"futexWaitJoin()"| Match
    end
```

Sources: [src/scheduler.cpp:300-387]()

Key synchronization functions:

- `notifyFutexWakeStart()`: Called when a thread starts a futex wake operation
- `notifyFutexWakeEnd()`: Called when a thread completes a futex wake operation
- `notifyFutexWaitWoken()`: Called when a thread is woken from a futex wait
- `futexWakeJoin()`: Internal function to match wake operations with wait operations
- `futexWaitJoin()`: Internal function to record a thread being woken

This mechanism ensures that threads synchronize correctly in the simulated environment, accurately modeling real thread synchronization.

## System Call Handling

The process management system interacts with the system call virtualization layer to handle syscalls made by simulated processes.

### System Call Processing

```mermaid
graph TD
    subgraph "System Call Flow"
        SysCall["System Call"] -->|"Intercepted"| SyscallLeave["syscallLeave()"]
        SyscallLeave -->|"Check"| Decision["Blacklisted or markedForSleep?"]
        
        Decision -->|"Yes"| RealLeave["leave() - Deschedule Thread"]
        Decision -->|"No"| FakeLeave["Create Fake Leave Record"]
        
        FakeLeave -->|"Monitored"| Watchdog["Watchdog Thread"]
        Watchdog -->|"If stalled"| Force["Force leave() or Add to Blacklist"]
    end
```

Sources: [src/scheduler.cpp:274-297](), [src/scheduler.cpp:125-176]()

When a process makes a system call:

1. `syscallLeave()` is called with information about the system call
2. The system checks if the call is blacklisted or the thread is marked for sleep
3. If so, the thread is descheduled with `leave()`
4. Otherwise, a "fake leave" record is created to track the syscall
5. The watchdog thread monitors these fake leaves and may force descheduling if a thread is stalled

This approach allows non-blocking system calls to proceed without descheduling, improving simulation performance, while still correctly handling blocking calls.

## Process Configuration

Processes are configured in the simulation configuration file, which specifies the process hierarchy, core allocation, and various execution parameters.

### Configuration Example Structure

The process tree is built from a hierarchical configuration structure:

```
process0 {
  startFastForwarded = false;
  syncedFastForward = "Multiprocess";
  clockDomain = 0;
  portDomain = 0;
  mask = "0:4";  # Can use cores 0-3
  dumpHeartbeats = 1000000;
  restarts = 0;
  
  process0 {  # Child process
    startFastForwarded = true;
    mask = "4:8";  # Can use cores 4-7
  }
}

process1 {
  startFastForwarded = true;
  mask = "8:12";  # Can use cores 8-11
}
```

Sources: [src/process_tree.cpp:143-229]()

The configuration is processed by `PopulateLevel()`, which recursively builds the process tree. Each process can specify:

- Core allocation mask
- Fast-forward settings
- Clock and port domains
- Statistics collection intervals
- Restart behavior
- System call blacklist patterns

## Interaction with File System Virtualization

Each process can have a `patchRoot` directory that serves as the root for file system virtualization, redirecting file operations to process-specific paths.

```mermaid
graph TD
    subgraph "File System Virtualization"
        Open["SYS_open/SYS_openat"] -->|"Intercepted"| PatchOpen["PatchOpen()"]
        PatchOpen -->|"Check"| HasRoot["Process has patchRoot?"]
        HasRoot -->|"Yes"| CheckPath["Match against fakedPaths"]
        HasRoot -->|"No"| Original["Use original path"]
        
        CheckPath -->|"Match found"| Redirect["Redirect to patchRoot path"]
        CheckPath -->|"No match"| Original
        
        Redirect -->|"After syscall"| Restore["Restore original path"]
    end
```

Sources: [src/virt/fs.cpp:134-252]()

This mechanism allows simulating different file system views for different processes, essential for accurately modeling system behavior in a controlled environment.

## Conclusion

The Process Management system in zsim provides a comprehensive framework for:

1. Creating and maintaining a hierarchical representation of processes
2. Scheduling threads across simulated cores
3. Managing the complete process lifecycle
4. Handling thread synchronization
5. Interacting with system call and file system virtualization

These components work together to create a flexible and accurate simulation environment for multi-process, multi-threaded workloads on multicore systems.

---

# Page: Process Tree

# Process Tree

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/process_tree.cpp](src/process_tree.cpp)
- [src/process_tree.h](src/process_tree.h)

</details>



The Process Tree subsystem in zsim manages simulated processes and their hierarchical relationships. It tracks process states, controls execution modes like fast-forwarding, and configures per-process simulation parameters. This page describes the process tree's implementation, structure, and how it integrates with other zsim components. For information about thread scheduling within processes, see [Thread Scheduling](#5.2).

## Process Tree Structure

The Process Tree is a hierarchical structure composed of `ProcessTreeNode` objects organized in a parent-child relationship. Each node represents a simulated process with specific attributes and configuration parameters.

```mermaid
classDiagram
    class ProcessTreeNode {
        -g_vector~ProcessTreeNode*~ children
        -const char* patchRoot
        -uint32_t procIdx
        -const uint32_t groupIdx
        -volatile uint32_t curChildren
        -volatile uint64_t heartbeats
        -bool started
        -volatile bool inFastForward
        -volatile bool inPause
        -uint32_t restartsLeft
        -const SyncedFastForwardMode syncedFastForward
        -const uint32_t clockDomain
        -const uint32_t portDomain
        -const uint64_t dumpHeartbeats
        -const bool dumpsResetHeartbeats
        -const g_vector~bool~ mask
        -const g_vector~uint64_t~ ffiPoints
        -const g_string syscallBlacklistRegex
        +addChild(ProcessTreeNode*)
        +getNextChild()
        +notifyStart()
        +notifyEnd()
        +heartbeat()
        +enterFastForward()
        +exitFastForward()
        +exitPause()
        +getters()
    }
    
    ProcessTreeNode "1" --> "0..*" ProcessTreeNode: children
```

Sources: [src/process_tree.h:43-148](), [src/process_tree.cpp:60-146]()

### Node Attributes

Each `ProcessTreeNode` maintains several key attributes:

| Attribute | Type | Description |
|-----------|------|-------------|
| `procIdx` | uint32_t | Unique process identifier |
| `groupIdx` | uint32_t | Process group identifier for statistics |
| `children` | vector | Child processes |
| `curChildren` | uint32_t | Number of created children |
| `started` | bool | Whether the process has started |
| `inFastForward` | bool | Fast-forward execution mode flag |
| `inPause` | bool | Paused execution flag |
| `restartsLeft` | uint32_t | Number of restarts remaining |
| `mask` | g_vector\<bool\> | Core mask (which cores process can use) |
| `clockDomain` | uint32_t | Clock domain for the process |
| `portDomain` | uint32_t | Port domain for the process |
| `patchRoot` | const char* | Root directory for syscall patching |
| `heartbeats` | uint64_t | Counter for heartbeat-based stats |
| `dumpHeartbeats` | uint64_t | Heartbeat count for stats dumps |
| `ffiPoints` | g_vector\<uint64_t\> | Fast-forward instruction points |
| `syscallBlacklistRegex` | g_string | Regex for syscall blacklisting |

Sources: [src/process_tree.h:44-62](), [src/process_tree.h:65-69]()

## Process Management Lifecycle

The Process Tree manages the lifecycle of simulated processes through a series of state transitions:

```mermaid
stateDiagram-v2
    [*] --> NotStarted: Initial State
    NotStarted --> Running: notifyStart()
    Running --> FastForwarded: enterFastForward()
    FastForwarded --> Running: exitFastForward()
    Running --> Paused: Start with inPause=true
    Paused --> Running: exitPause()
    Running --> Restarting: notifyEnd() when restartsLeft > 0
    Running --> Exited: notifyEnd() when restartsLeft = 0
    Restarting --> NotStarted: Harness restarts process
    Exited --> [*]
```

Sources: [src/process_tree.cpp:61-100](), [src/process_tree.h:99-133]()

### Process State Management

The Process Tree implements several methods to manage process state:

1. **Start Notification**: `notifyStart()` marks a process as started and increments global counters:
   - Increments `zinfo->globalActiveProcs`
   - Updates fast-forward counters if needed
   - Returns true if this is the first start of the process

2. **End Notification**: `notifyEnd()` handles process termination:
   - Marks process as exited in `zinfo->procExited`
   - Decrements `zinfo->globalActiveProcs`
   - Handles process restarts if `restartsLeft > 0`
   - Returns true if all processes have terminated

3. **Fast-Forward Control**: 
   - `enterFastForward()`: Enters fast-forward mode, updating global counters
   - `exitFastForward()`: Exits fast-forward mode, updating global counters

4. **Heartbeat Mechanism**: `heartbeat()` increments the heartbeat counter and triggers statistics dumps when thresholds are reached

Sources: [src/process_tree.cpp:61-141]()

## Process Tree Creation and Configuration

The Process Tree is created during zsim initialization through the `CreateProcessTree()` function, which parses the configuration file to build the tree structure:

```mermaid
flowchart TD
    subgraph "Process Tree Creation"
        config["Config File"] --> createTree["CreateProcessTree()"]
        createTree --> root["Create Root Node"]
        root --> populate["PopulateLevel()\nRecursive Tree Building"]
        populate --> setGlobals["Set Global State\n- zinfo->procTree\n- zinfo->numProcs\n- zinfo->procArray"]
    end
    
    subgraph "Tree Population"
        populate --> parseConfig["Parse Process Configuration"]
        parseConfig --> newNode["Create ProcessTreeNode"]
        newNode --> addChild["Add Child to Parent"]
        parseConfig --> recurse["Recursively Process Children"]
    end
```

Sources: [src/process_tree.cpp:143-249]()

### Configuration Parameters

Processes are configured in the zsim configuration file with the following structure:

```
process0 {
    patchRoot = "/path/to/root"
    groupWithPrevious = false
    startFastForwarded = false
    syncedFastForward = "Multiprocess"  # "Always", "Multiprocess", or "Never"
    startPaused = false
    clockDomain = 0
    portDomain = 0
    dumpHeartbeats = 0
    dumpsResetHeartbeats = false
    restarts = 0
    mask = "0:32"  # Core mask, format: "startCore:numCores"
    ffiPoints = ""  # Fast-forward instruction points
    syscallBlacklistRegex = ".*"
    
    # Child processes
    process0 {
        # Child process configuration
    }
}
```

The configuration allows for a hierarchical structure of processes, with each process potentially having its own children.

Sources: [src/process_tree.cpp:143-229]()

## Fast-Forward Synchronization

The Process Tree supports three modes of synchronized fast-forwarding, controlled by the `syncedFastForward` parameter:

1. **Always (SFF_ALWAYS)**: Process is always synchronized in fast-forward
2. **Multiprocess (SFF_MULTIPROCESS)**: Process is synchronized in fast-forward only when multiple processes are active
3. **Never (SFF_NEVER)**: Process is never synchronized in fast-forward

Synchronized fast-forwarding is tracked through global counters:
- `zinfo->globalSyncedFFProcs`: Number of processes in synchronized fast-forward
- `zinfo->globalFFProcs`: Total number of processes in fast-forward

```mermaid
flowchart LR
    subgraph "Fast-Forward State Changes"
        enter["enterFastForward()"] -->|"inFastForward = true"| checkSync["Check Synced Mode"]
        checkSync -->|"if syncedFF"| incSynced["Increment globalSyncedFFProcs"]
        checkSync --> incFF["Increment globalFFProcs"]
        
        exit["exitFastForward()"] -->|"inFastForward = false"| checkSyncExit["Check Synced Mode"]
        checkSyncExit -->|"if syncedFF"| decSynced["Decrement globalSyncedFFProcs"]
        checkSyncExit --> decFF["Decrement globalFFProcs"]
    end
```

Sources: [src/process_tree.h:37-41](), [src/process_tree.h:113-115](), [src/process_tree.cpp:102-116]()

## Statistics and Heartbeats

The Process Tree includes a heartbeat mechanism for periodic statistics collection:

1. Each process has a heartbeat counter that increments on calls to `heartbeat()`
2. When the counter reaches `dumpHeartbeats`, it schedules a statistics dump
3. If `dumpsResetHeartbeats` is set, the counter resets for periodic dumps

Statistics dumps are scheduled as one-shot events through the event queue:

```mermaid
sequenceDiagram
    participant Process as "Process"
    participant PTN as "ProcessTreeNode"
    participant EventQueue as "Event Queue"
    participant Stats as "Statistics System"
    
    Process->>PTN: heartbeat()
    PTN->>PTN: Increment heartbeats counter
    alt heartbeats == dumpHeartbeats
        PTN->>EventQueue: insert(new EventualStatsDumpEvent())
        alt dumpsResetHeartbeats
            PTN->>PTN: Reset heartbeats counter
        end
        EventQueue-->>Stats: DumpEventualStats()
    end
```

Sources: [src/process_tree.cpp:118-141](), [src/process_tree.cpp:47-58]()

## Dynamic Process Creation

The Process Tree supports dynamic creation of new processes through the `getNextChild()` method. When a process forks and all pre-configured children have been used:

1. A new process index is allocated (`zinfo->numProcs`)
2. A new `ProcessTreeNode` is created, inheriting configuration from the parent
3. The new node is added to the parent's children and to `zinfo->procArray`

This allows the simulator to handle fork/exec patterns that exceed the statically configured number of processes.

Sources: [src/process_tree.h:75-94]()

## Integration with zsim

The Process Tree integrates with other zsim components through several mechanisms:

```mermaid
flowchart TB
    subgraph "Process Tree Integration"
        PT["Process Tree"] --> GlobSim["Global Simulation State\n(zinfo)"]
        PT -->|"Schedule Events"| EQ["Event Queue"]
        PT -->|"Export Stats"| Stats["Statistics System"]
        PT -->|"Configure"| Sched["Thread Scheduler"]
    end
    
    subgraph "Global State"
        GlobSim --> procTree["zinfo->procTree"]
        GlobSim --> procArray["zinfo->procArray"]
        GlobSim --> numProcs["zinfo->numProcs"]
        GlobSim --> procExited["zinfo->procExited"]
        GlobSim --> activeProcs["zinfo->globalActiveProcs"]
        GlobSim --> ffProcs["zinfo->globalFFProcs"]
        GlobSim --> syncedFFProcs["zinfo->globalSyncedFFProcs"]
    end
```

Key integration points include:

1. **Global State**: The Process Tree maintains global counters and arrays in `zinfo`
2. **Event Queue**: Scheduled events for statistics dumps
3. **Statistics System**: Provides process and group identifiers for stats
4. **Syscall Virtualization**: Supplies patch root and syscall blacklisting information

Sources: [src/process_tree.cpp:26-36](), [src/process_tree.cpp:47-58](), [src/process_tree.cpp:231-249]()

---

# Page: Thread Scheduling

# Thread Scheduling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/log.h](src/log.h)
- [src/proc_stats.cpp](src/proc_stats.cpp)
- [src/proc_stats.h](src/proc_stats.h)
- [src/scheduler.cpp](src/scheduler.cpp)
- [src/scheduler.h](src/scheduler.h)
- [src/stats_filter.cpp](src/stats_filter.cpp)
- [src/virt/fs.cpp](src/virt/fs.cpp)

</details>



## Purpose and Scope

This document describes the thread scheduling system in zsim, which manages the simulation of multiple threads across simulated cores. The scheduler is responsible for mapping application threads to core models, synchronizing their execution, handling thread blocking/unblocking, and preventing simulation deadlocks. This page focuses on the internal scheduling mechanism, state transitions, and core scheduling policies. For process management and process tree information, see [Process Tree](#5.1).

Sources: [src/scheduler.h:56-59]()

## Thread Scheduling Model

The zsim scheduler implements a phase-based simulation model with adaptive thread scheduling to handle both compute-bound and I/O-bound workloads. It orchestrates thread execution, ensuring proper synchronization between simulated threads and preventing deadlocks in the simulation.

### Thread and Context States

```mermaid
flowchart TD
    subgraph "Thread States"
        STARTED["STARTED
        Initial state"]
        RUNNING["RUNNING
        Has core assigned"]
        OUT["OUT
        Left in current phase"]
        BLOCKED["BLOCKED
        In system call"]
        SLEEPING["SLEEPING
        In sleep syscall"]
        QUEUED["QUEUED
        Waiting for core"]
    end

    subgraph "Context States"
        IDLE["IDLE
        No thread assigned"]
        USED["USED
        Thread is running"]
    end

    STARTED -->|"join()"| RUNNING
    RUNNING -->|"leave()"| OUT
    RUNNING -->|"syscall"| BLOCKED
    RUNNING -->|"sleep"| SLEEPING
    OUT -->|"join()"| RUNNING
    BLOCKED -->|"syscall end"| QUEUED
    QUEUED -->|"core available"| RUNNING
    SLEEPING -->|"wakeup deadline"| BLOCKED
    
    IDLE -->|"schedule()"| USED
    USED -->|"deschedule()"| IDLE
```

Thread states represent the current execution status of a simulated thread:

- **STARTED**: Transient initial state after thread creation
- **RUNNING**: Thread is assigned to a core and part of the barrier synchronization 
- **OUT**: Thread has called `leave()` but retains its core context for potential quick rejoining
- **BLOCKED**: Thread is inside a system call, has no assigned core
- **SLEEPING**: Thread is in a patched sleep syscall with a scheduled wakeup time
- **QUEUED**: Thread is waiting in the run queue for an available core

Context states represent the status of each simulated core:

- **IDLE**: Core is not being used by any thread
- **USED**: Core is currently assigned to a thread

Sources: [src/scheduler.h:64-77]()

### Thread Queues and Core Assignment

```mermaid
flowchart LR
    subgraph "Thread Scheduling System"
        direction TB
        Thread["Application Thread"] -->|"join()"| Scheduler
        Thread -->|"leave()"| Scheduler
        Thread -->|"sync()"| Scheduler
        
        subgraph "Scheduler Queues"
            RunQueue["Run Queue
            Waiting threads"]
            OutQueue["Out Queue
            Threads that left"]
            SleepQueue["Sleep Queue
            Ordered by wakeup time"]
        end
        
        subgraph "Core Management"
            FreeList["Free List
            Available cores"]
            Contexts["Core Contexts
            Array of all cores"]
        end
        
        Scheduler --> RunQueue
        Scheduler --> OutQueue
        Scheduler --> SleepQueue
        Scheduler --> FreeList
        Scheduler --> Contexts
        
        RunQueue -->|"schedule()"| Contexts
        OutQueue -->|"rejoin"| Contexts
        SleepQueue -->|"wakeup"| RunQueue
        Contexts -->|"deschedule()"| FreeList
    end
```

The scheduler maintains several queues to track thread states and manage execution:

- **Run Queue**: Contains threads waiting to be scheduled (QUEUED state)
- **Out Queue**: Contains threads that called `leave()` but retain their context (OUT state)
- **Sleep Queue**: Contains sleeping threads, ordered by wakeup time (SLEEPING state)
- **Free List**: Contains available core contexts (IDLE state)

When a thread needs to be scheduled, the scheduler follows this priority order:
1. Try to schedule the thread on the last core it was running on
2. Check the free list for an available core
3. Try to steal a core from a thread in the out queue

Sources: [src/scheduler.h:138-145](), [src/scheduler.h:639-685]()

## Scheduling Policy

The scheduler implements a round-robin policy with quantum-based preemption. Each thread specifies a core mask that determines which cores it can run on, allowing for affinity and heterogeneous system modeling.

### Core Selection and Thread Scheduling

When a thread needs to be scheduled:

1. The thread's last core is checked first (if it's available and allowed by the thread's mask)
2. If unavailable, the scheduler looks for any available core allowed by the mask
3. If no cores are available, the scheduler may preempt a thread from the outQueue
4. If no suitable core is found, the thread is placed in the runQueue

When a context becomes available, the scheduler selects a thread from the runQueue that can run on that core (as allowed by the thread's mask).

Sources: [src/scheduler.h:639-685]()

### Time Slicing and Preemption

```mermaid
sequenceDiagram
    participant P as Phase Transition
    participant S as Scheduler
    participant C as Core Contexts
    participant R as Run Queue
    
    P->>S: callback()
    S->>S: Update statistics
    alt Every schedQuantum phases
        S->>S: schedTick()
        S->>S: Randomize core order
        loop For each runnable thread
            S->>C: Find context to preempt
            C->>S: Return matching context
            alt Match found
                S->>C: Set handoffThread
                Note over S,C: Thread will be preempted at next sync()
            end
        end
    end
    S->>S: Process sleeping threads
    S->>S: Advance simulation time
```

The scheduler implements preemptive scheduling with a configurable quantum (in phases). When the quantum expires:

1. The scheduler randomizes the order of cores to avoid systematic bias
2. For each thread in the runQueue, it tries to find a suitable core to run on
3. If a suitable core is found, the current thread is marked for handoff
4. When the current thread calls `sync()`, it will detect the handoff and transfer its context

This ensures fair scheduling while maintaining phase-based synchronization.

Sources: [src/scheduler.cpp:423-461](), [src/scheduler.h:703-748]()

## Core Scheduling Operations

### Join, Leave, and Sync Operations

```mermaid
sequenceDiagram
    participant T as Thread
    participant S as Scheduler
    participant C as Core
    participant B as Barrier
    
    T->>S: join(pid, tid)
    alt Thread was OUT
        S->>C: join()
        S->>B: join(cid)
    else Thread was BLOCKED/STARTED
        S->>S: schedThread(th)
        alt Core available
            S->>S: schedule(th, ctx)
            S->>C: join()
            S->>B: join(cid)
        else No core available
            S->>S: Add to runQueue
            S->>S: waitForContext(th)
            Note over T,S: Thread blocks until scheduled
        end
    end
    
    T->>S: leave(pid, tid, cid)
    alt Thread marked for sleep
        S->>S: deschedule(th, ctx, SLEEPING)
        S->>S: Add to sleepQueue
        S->>S: schedContext(ctx)
        alt New thread available
            S->>S: schedule(inTh, ctx)
            S->>C: join()
            S->>S: wakeup(inTh)
        else No thread available
            S->>S: Add ctx to freeList
            S->>B: leave(cid)
        end
    else Normal leave
        S->>S: schedContext(ctx)
        alt New thread available
            S->>S: deschedule(th, ctx, BLOCKED)
            S->>S: schedule(inTh, ctx)
            S->>C: join()
            S->>S: wakeup(inTh)
        else No thread available
            S->>S: Set state to OUT
            S->>S: Add to outQueue
            S->>B: leave(cid)
        end
    end
    
    T->>S: sync(pid, tid, cid)
    S->>B: sync(cid)
    Note over S,B: May trigger phase end and callback()
    alt handoffThread not null
        S->>S: Perform context handoff
        S->>S: Try to schedule on another core
    end
```

These three operations form the core of the thread scheduling interface:

- **join()**: Called when a thread enters the simulation, attempting to acquire a core
- **leave()**: Called when a thread leaves the simulation (e.g., for a syscall)
- **sync()**: Called to synchronize with other threads at a barrier point

These operations manipulate thread and context states while maintaining proper synchronization between threads.

Sources: [src/scheduler.h:274-420]()

### Phase-Based Synchronization

The scheduler uses a barrier to synchronize all running threads at phase boundaries. The barrier ensures that all active threads transition between phases together, which is crucial for accurate timing models.

When all threads reach the barrier (by calling `sync()`), the scheduler's `callback()` method is invoked, which:

1. Updates statistics and histograms
2. Calls the simulator-defined `atSyncFunc` for global simulation actions
3. Advances the simulation phase counter
4. Processes sleeping threads whose deadlines have been reached
5. Performs rescheduling if needed (on quantum boundaries)

This phase-based approach allows zsim to efficiently interleave execution of simulated threads with contention simulation.

Sources: [src/scheduler.cpp:423-461]()

## Special Features

### Watchdog Thread

```mermaid
flowchart TD
    Start["Start Watchdog Thread"] --> Loop["Sleep for interval"]
    Loop --> Check["Check for stalls"]
    Check --> Cleanup["Process cleanup queue"]
    Cleanup --> Terminate{Terminate?}
    Terminate -->|Yes| End["End Watchdog Thread"]
    Terminate -->|No| Loop
    
    subgraph "Deadlock Prevention"
        CheckS["Check stalled fake leaves"] --> Blacklist["Blacklist blocking syscalls"]
        CheckS --> ForceLeave["Force leave() on stalled threads"]
        
        CheckT["Check sleep-dependent threads"] --> AdvanceTime["Drive time forward"]
    end
    
    Check --> CheckS
    Check --> CheckT
```

The watchdog thread monitors for potential deadlocks and ensures simulation progress, particularly when:

1. All threads are in syscalls or sleeping, preventing simulation progress
2. Threads are stuck in "fake leaves" (syscalls handled without actually leaving the scheduler)

The watchdog has several key functions:
- Force threads to leave simulation when potentially deadlocked
- Drive time forward when all threads are blocked or sleeping
- Clean up state from abruptly terminated processes
- Blacklist syscalls that frequently cause blocking

This mechanism is critical for preventing simulation deadlocks and allowing long-running applications to make progress.

Sources: [src/scheduler.cpp:94-261]()

### Accurate Join-Leave for Syscalls

```mermaid
flowchart LR
    subgraph "Syscall Handling"
        direction TB
        Syscall["Syscall Entry"] --> SyscallLeave["syscallLeave()"]
        SyscallLeave --> Blacklisted{"Blacklisted\nor marked\nfor sleep?"}
        Blacklisted -->|Yes| RealLeave["leave()
        Thread leaves simulation"]
        Blacklisted -->|No| FakeLeave["Create FakeLeaveInfo
        Thread stays in simulation"]
        
        SyscallReturn["Syscall Return"] --> Join["join()"]
        Join --> CheckFake{"Has\nfakeLeave?"}
        CheckFake -->|Yes| FinishFake["finishFakeLeave()
        Continue simulation"]
        CheckFake -->|No| NormalJoin["Normal join process"]
    end
```

The scheduler implements an adaptive approach to system call handling:

1. Instead of leaving simulation for every syscall, the scheduler initially keeps threads in the simulator ("fake leave")
2. The watchdog detects when a syscall is actually blocking and forces the thread to leave
3. Syscalls that frequently block are blacklisted and will always cause an immediate leave
4. This approach reduces unnecessary context switches while preventing deadlocks

This optimization is particularly important for system-intensive workloads where most syscalls complete quickly and don't actually block.

Sources: [src/scheduler.cpp:274-296](), [src/scheduler.h:783-797]()

### Futex Wait/Wake Matching

The scheduler implements special handling for futex operations to ensure correct synchronization between threads:

1. When a thread performs a `FUTEX_WAKE`, it notifies the scheduler of how many threads it will wake up
2. When threads are woken from `FUTEX_WAIT`, they notify the scheduler
3. The scheduler ensures that woken threads are properly synchronized with the waking thread

This mechanism prevents timing leakage across futex operations and ensures that threads don't miss wake-up signals during phase transitions.

Sources: [src/scheduler.cpp:299-387]()

## Statistics and Monitoring

The scheduler collects various statistics to help analyze system behavior:

- **Thread statistics**: Number of threads created and finished
- **Scheduling events**: Schedule, wait, handoff, and sleep events
- **Idle time**: Phases and periods with no active threads
- **Occupancy histogram**: Distribution of core utilization
- **Run queue histogram**: Distribution of run queue sizes

These statistics help identify scheduling bottlenecks and understand thread behavior in the simulation.

Sources: [src/scheduler.h:198-213]()

## Integration with Process Statistics

The scheduler interacts with the process statistics system to track per-process metrics:

1. When a thread is descheduled, it notifies the process statistics system
2. This allows accurate attribution of core utilization to specific processes
3. The scheduler exposes an interface to query which process is running on each core

This integration enables detailed performance analysis of multi-process workloads.

Sources: [src/proc_stats.cpp:169-208]()

---

# Page: System Call Virtualization

# System Call Virtualization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/core.h](src/core.h)
- [src/signum.h](src/signum.h)
- [src/virt/timeout.cpp](src/virt/timeout.cpp)
- [src/virt/virt.cpp](src/virt/virt.cpp)
- [src/virt/virt.h](src/virt/virt.h)

</details>



## Purpose and Overview

The System Call Virtualization layer in zsim intercepts and modifies system calls made by simulated applications to maintain accurate simulation behavior. This critical component ensures consistent timing behavior, manages blocking operations, and provides a unified view of system state across simulated processes.

This document describes the architecture and implementation of zsim's syscall virtualization framework. For specific details about time-related syscall virtualization, see [Time Virtualization](#6.1) and for the interception mechanisms, see [Syscall Interception](#6.2).

Sources: [src/virt/virt.h:30-54](), [src/virt/virt.cpp:27-114]()

## System Architecture

The syscall virtualization system in zsim uses the PIN instrumentation framework to intercept system calls and modify their behavior according to simulation requirements. It functions as a middleware layer between the application and the operating system.

```mermaid
graph TD
    subgraph "Application Layer"
        App["Simulated Application"]
    end

    subgraph "Interception Layer"
        PIN["PIN Tool"]
        VirtSysEnter["VirtSyscallEnter"]
        VirtSysExit["VirtSyscallExit"]
    end

    subgraph "Handler Layer"
        PrePatchers["Pre-Patch Functions"]
        PostPatchers["Post-Patch Functions"]
    end

    subgraph "Specialized Handlers"
        TimeoutHandler["Timeout Handler<br>PatchTimeoutSyscall()"]
        TimeVirt["Time Virtualization<br>VirtGettimeofday(), VirtTime()"]
        FSVirt["File System<br>Virtualization"]
    end

    subgraph "Execution Layer"
        OS["Operating System"]
    end
    
    subgraph "zsim Integration"
        Scheduler["Thread Scheduler"]
        ProcessTree["Process Tree"]
    end

    App -->|"Makes syscall"| PIN
    PIN -->|"Intercepts"| VirtSysEnter
    VirtSysEnter -->|"Selects handler"| PrePatchers
    PrePatchers -->|"Returns"| PostPatchers
    
    PrePatchers -->|"May modify args"| OS
    OS -->|"Executes syscall"| VirtSysExit
    VirtSysExit -->|"Calls"| PostPatchers
    PostPatchers -->|"May modify result"| App
    
    PrePatchers -.->|"Specialized handling"| TimeoutHandler
    PrePatchers -.->|"Specialized handling"| TimeVirt
    PrePatchers -.->|"Specialized handling"| FSVirt
    
    TimeoutHandler <-->|"Sleep/Wake notifications"| Scheduler
    PostPatchers -.->|"Integration"| ProcessTree
```

Sources: [src/virt/virt.cpp:75-114](), [src/virt/virt.h:34-42]()

## Core Components

### Patch Function System

The virtualization layer uses a two-stage patching mechanism:

1. **Pre-patch functions**: Executed before the syscall, they can modify arguments and determine the post-patch function
2. **Post-patch functions**: Executed after the syscall, they can modify results and determine next actions

This is implemented through function pointer arrays:

```mermaid
classDiagram
    class PrePatchFn {
        <<function pointer>>
        +Function(PrePatchArgs args) PostPatchFn
    }
    
    class PostPatchFn {
        <<function pointer>>
        +Function(PostPatchArgs args) PostPatchAction
    }
    
    class PostPatchAction {
        <<enum>>
        +PPA_NOTHING
        +PPA_USE_RETRY_PTRS
        +PPA_USE_JOIN_PTRS
    }
    
    PrePatchFn --> PostPatchFn : returns
    PostPatchFn --> PostPatchAction : returns
```

The system maintains arrays of these function pointers:
- `prePatchFunctions[MAX_SYSCALLS]`: Maps syscall numbers to pre-patch functions
- `postPatchFunctions[MAX_THREADS]`: Stores thread-specific post-patch functions

Sources: [src/virt/virt.cpp:36-44](), [src/virt/virt.h:34-38]()

### Initialization and Dispatch

The virtualization system is initialized by `VirtInit()`, which sets up patch functions for various syscalls. Most syscalls use `NullPatch`, while timing-sensitive syscalls use `WarnTimingRelated` or specialized handlers.

When a syscall is made:
1. `VirtSyscallEnter` is called with the syscall context
2. The appropriate pre-patch function is executed based on the syscall number
3. The syscall executes (possibly with modified arguments)
4. `VirtSyscallExit` calls the post-patch function for final processing

Sources: [src/virt/virt.cpp:57-71](), [src/virt/virt.cpp:75-114]()

## Timeout Syscall Handling

A critical function of the virtualization layer is handling syscalls that can block with timeouts, such as `futex`, `epoll_wait`, `epoll_pwait`, and `poll`.

```mermaid
flowchart TD
    Start["Timeout Syscall<br>(futex, epoll, poll)"] --> PrePatch["PrePatchTimeoutSyscall()"]
    
    PrePatch -->|"Check if timing virtualization needed"| Decision{"Skip virtualization?"}
    Decision -->|"Yes (NOP thread or<br>fast-forward)"| NoVirt["Standard execution"]
    
    Decision -->|"No"| ModifyTimeout["1. Reduce timeout (20ms)<br>2. Calculate simulated timeout<br>3. Mark thread for sleep"]
    ModifyTimeout --> Execute["Execute syscall with<br>reduced timeout"]
    
    Execute --> PostPatch["PostPatchTimeoutSyscall()"]
    
    PostPatch --> CheckResult{"Timed out?"}
    CheckResult -->|"No (event occurred)"| Finish["Finish syscall normally<br>Notify sleep end"]
    
    CheckResult -->|"Yes"| CheckSleeping{"Still sleeping?"}
    CheckSleeping -->|"No (simulated<br>timeout reached)"| Finish
    
    CheckSleeping -->|"Yes"| CheckFF{"In fast-forward?"}
    CheckFF -->|"Yes"| AbortRetry["Abort retry<br>Notify sleep end"]
    CheckFF -->|"No"| Retry["Retry syscall<br>with same timeout"]
    
    Retry --> Execute
```

Key aspects of timeout handling:

1. **Timeout Reduction**: The syscall's timeout is reduced to a small value (20ms) to allow periodic checking without long host blocking
2. **Sleep Marking**: The thread is marked for sleep in the scheduler with a calculated wakeup phase
3. **Retry Loop**: If the syscall times out but the simulated timeout hasn't elapsed, the syscall is retried
4. **Futex Operations**: Special handling for futex wait/wake operations with scheduler notifications

Sources: [src/virt/timeout.cpp:35-250]()

### Futex Handling

Futex operations require special attention as they're used for thread synchronization:

```mermaid
graph TD
    FutexSyscall["futex syscall"] --> OpCheck{"Operation type?"}
    
    OpCheck -->|"FUTEX_WAIT"| PreWait["PrePatchFutex()"]
    OpCheck -->|"FUTEX_WAKE"| PreWake["PreWake + notifyFutexWakeStart()"]
    
    PreWait --> Execute["Execute syscall"]
    PreWake --> Execute
    
    Execute --> PostCheck{"Success?"}
    
    PostCheck -->|"WAIT op succeeded"| NotifyWoken["notifyFutexWaitWoken()"]
    PostCheck -->|"WAKE op succeeded"| NotifyWakeEnd["notifyFutexWakeEnd()"]
    
    NotifyWoken --> Finish["Return to application"]
    NotifyWakeEnd --> Finish
```

The system tracks futex operations to properly coordinate thread scheduling:
- `notifyFutexWakeStart`: Called when a thread attempts to wake others
- `notifyFutexWaitWoken`: Called when a waiting thread is successfully woken
- `notifyFutexWakeEnd`: Called with the count of threads actually woken

Sources: [src/virt/timeout.cpp:182-217]()

## Special Case Handling

The system handles several special cases to ensure proper operation:

### Fast-Forward Mode

When a process enters fast-forward mode, timeout syscall virtualization is skipped. If a thread is already in a virtualized timeout loop when fast-forward begins, the virtualization is aborted and the thread is woken up.

### Timeout Modes

Two primary modes of timeout are supported:
1. **Relative timeouts**: Simple elapsed time (used by poll, epoll)
2. **Absolute timeouts**: Wall-clock time (used by futex with FUTEX_CLOCK_REALTIME)

Absolute timeouts require conversion from wall-clock time to simulation time using clock domain offsets.

### Modern Linux Compatibility

The system includes special handling for newer Linux features:
- `SYS_arch_prctl` with `ARCH_CET_STATUS (0x3001)`: Detected and bypassed to avoid PIN crashes
- `SYS_clone3`: Made to fail with `ENOSYS` for compatibility with glibc 2.34+

Sources: [src/virt/virt.cpp:78-102](), [src/virt/timeout.cpp:93-100]()

## Integration with zsim Components

The syscall virtualization system integrates with other zsim components:

```mermaid
graph TD
    subgraph "Syscall Virtualization"
        VirtSys["Virtualization System"]
        TimeoutHandler["Timeout Handler"]
        TimeVirt["Time Virtualization"]
    end
    
    subgraph "Scheduler System"
        Scheduler["Thread Scheduler"]
        SleepQueues["Sleep Queues"]
        RunQueues["Run Queues"]
    end
    
    subgraph "Process Management"
        ProcArray["Process Array"]
        ClockDomains["Clock Domains"]
    end
    
    subgraph "Core Simulation"
        CoreModel["Core Models"]
        PhaseCycles["Phase Cycles"]
    end
    
    VirtSys -->|"Uses"| ProcArray
    TimeoutHandler <-->|"markForSleep()<br>notifySleepEnd()"| Scheduler
    TimeoutHandler -->|"notifyFutexWake*()"| Scheduler
    TimeVirt -->|"Uses"| ClockDomains
    TimeVirt -->|"Uses"| PhaseCycles
    
    Scheduler -->|"Controls"| RunQueues
    Scheduler -->|"Controls"| SleepQueues
```

### Scheduler Integration

The timeout handling system interacts with the scheduler through several mechanisms:
- `markForSleep`: Registers a thread to sleep until a specific wakeup phase
- `notifySleepEnd`: Notifies when a thread should exit sleep state
- Futex notifications to coordinate thread wakeups

### Process Tree Integration

The virtualization system uses the process array to:
- Check if a process is in fast-forward mode
- Access process-specific clock domains for time virtualization
- Handle process-specific virtualization settings

Sources: [src/virt/timeout.cpp:123-124](), [src/virt/timeout.cpp:141-156]()

## Data Structures

The syscall virtualization system uses several key data structures:

| Data Structure | Purpose | Location |
|----------------|---------|----------|
| `prePatchFunctions[MAX_SYSCALLS]` | Maps syscall numbers to pre-patch functions | [src/virt/virt.cpp:36]() |
| `postPatchFunctions[MAX_THREADS]` | Stores post-patch functions for each thread | [src/virt/virt.cpp:37]() |
| `fakeTimeouts[MAX_THREADS]` | Stores fake timeout values for syscalls | [src/virt/timeout.cpp:35]() |
| `inFakeTimeoutMode[MAX_THREADS]` | Tracks if a thread is in timeout retry mode | [src/virt/timeout.cpp:36]() |
| `FutexInfo` struct | Stores information about futex operations | [src/virt/timeout.cpp:184-187]() |

Sources: [src/virt/virt.cpp:36-37](), [src/virt/timeout.cpp:35-36](), [src/virt/timeout.cpp:184-187]()

## Summary

The System Call Virtualization layer in zsim plays a critical role in maintaining accurate simulation behavior by intercepting and modifying syscalls. The two-stage patching mechanism provides flexibility in handling different syscalls, while specialized components manage timeout operations and time virtualization.

The integration with zsim's scheduler allows proper handling of blocking operations, ensuring that simulated applications behave consistently in the simulation environment. Special cases are handled to maintain compatibility with modern Linux features and support fast-forward mode transitions.

Understanding this system is essential for extending zsim with new virtualization capabilities or debugging issues related to system call behavior in simulations.

Sources: [src/virt/virt.h:30-54](), [src/virt/virt.cpp:27-114](), [src/virt/timeout.cpp:35-250]()

---

# Page: Time Virtualization

# Time Virtualization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/core.h](src/core.h)
- [src/pin_cmd.cpp](src/pin_cmd.cpp)
- [src/virt/time.cpp](src/virt/time.cpp)
- [src/virt/timeout.cpp](src/virt/timeout.cpp)
- [src/virt/virt.h](src/virt/virt.h)

</details>



## Overview

The Time Virtualization system in zsim provides accurate simulation timing by virtualizing time-related system calls made by simulated applications. This ensures that applications perceive the passage of time according to the simulated environment rather than the host machine's wall clock. 

Time virtualization is a critical component of the broader System Call Virtualization subsystem ([System Call Virtualization](#6)) and works alongside Syscall Interception ([Syscall Interception](#6.2)) to create a coherent simulated environment.

Sources: [src/virt/virt.h:40-52](), [src/virt/time.cpp:36-39]()

## Architecture

The time virtualization system intercepts and modifies time-related system calls to ensure the simulated applications experience time consistent with the simulation rather than the host system.

```mermaid
graph TD
    subgraph "Time Virtualization System"
        TimeVirt["Time Virtualization System"]
        -->|"Intercepts"| TimeSyscalls["Time-Related System Calls"]
        -->|"Includes"| Gettimeofday["gettimeofday()"]
        
        TimeSyscalls
        -->|"Includes"| ClockGettime["clock_gettime()"]
        
        TimeSyscalls
        -->|"Includes"| TimeCall["time()"]
        
        TimeVirt
        -->|"Intercepts"| SleepSyscalls["Sleep-Related System Calls"]
        -->|"Includes"| Nanosleep["nanosleep()"]
        
        SleepSyscalls
        -->|"Includes"| ClockNanosleep["clock_nanosleep()"]
        
        TimeVirt
        -->|"Intercepts"| TimeoutSyscalls["Timeout-Related System Calls"]
        -->|"Includes"| FutexWait["futex (WAIT)"]
        
        TimeoutSyscalls
        -->|"Includes"| EpollWait["epoll_wait()"]
        
        TimeoutSyscalls
        -->|"Includes"| Poll["poll()"]
        
        TimeVirt
        -->|"Manages"| ClockDomains["Clock Domains"]
        -->|"Contains"| Offsets["Time Offsets"]
        
        Offsets
        -->|"Types"| RealtimeOffset["realtimeOffsetNs"]
        
        Offsets
        -->|"Types"| MonotonicOffset["monotonicOffsetNs"]
        
        Offsets
        -->|"Types"| ProcessOffset["processOffsetNs"]
        
        Offsets
        -->|"Types"| RdtscOffset["rdtscOffset"]
    end

    subgraph "Related Components"
        Scheduler["Scheduler"]
        ProcArray["Process Array"]
        GlobalPhase["Global Phase Cycles (zinfo->globPhaseCycles)"]
    end

    TimeVirt-->|"Uses"| Scheduler
    TimeVirt-->|"Uses"| ProcArray
    TimeVirt-->|"Uses"| GlobalPhase
```

Sources: [src/virt/time.cpp:36-132](), [src/virt/timeout.cpp:35-127](), [src/virt/virt.h:44-52]()

## Time System Call Virtualization

### Basic Time Syscalls

The system virtualizes three primary time-related system calls:

1. **gettimeofday()**: Returns the current time in seconds and microseconds since the Unix epoch
2. **time()**: Returns the current time in seconds since the Unix epoch
3. **clock_gettime()**: Returns the current time for specified clock sources (REALTIME, MONOTONIC, etc.)

Each virtualized call:
1. Obtains the current simulation time from `zinfo->globPhaseCycles`
2. Converts cycles to nanoseconds based on simulation frequency
3. Adds appropriate time offsets based on the process's clock domain
4. Returns the adjusted time to the application

```mermaid
sequenceDiagram
    participant App as "Application"
    participant Pin as "PIN Tool"
    participant SyscallVirt as "Syscall Virtualization"
    participant TimeVirt as "Time Virtualization Functions"
    participant Sim as "Simulator (zinfo)"

    App->>Pin: Execute time syscall
    Pin->>SyscallVirt: Intercept syscall
    Note over SyscallVirt: Check if virtualization should be skipped
    SyscallVirt->>TimeVirt: Call appropriate patch function
    TimeVirt->>Sim: Get globPhaseCycles
    Sim-->>TimeVirt: Return simulation cycles
    TimeVirt->>Sim: Get process clock domain
    Sim-->>TimeVirt: Return domain info
    TimeVirt->>TimeVirt: Convert cycles to ns (cyclesToNs)
    TimeVirt->>TimeVirt: Add appropriate offset
    TimeVirt->>TimeVirt: Format time result
    TimeVirt-->>SyscallVirt: Return patched result
    SyscallVirt-->>Pin: Continue with patched result
    Pin-->>App: Return virtualized time
```

Sources: [src/virt/time.cpp:43-132](), [src/virt/time.cpp:136-167]()

### Time Patch Function Implementation

Each time syscall uses a specific patch function:

| System Call | Patch Function | Implementation Function |
|-------------|---------------|-------------------------|
| gettimeofday | PatchGettimeofday | VirtGettimeofday |
| time | PatchTime | VirtTime |
| clock_gettime | PatchClockGettime | VirtClockGettime |

These patch functions follow the standard pre-patch/post-patch pattern used in zsim's syscall virtualization. The post-patch functions intercept the original syscall result and replace it with a value appropriate for the simulation time.

Sources: [src/virt/time.cpp:136-167]()

## Sleep and Timeout Virtualization

Sleep and timeout syscalls are more complex to virtualize because they interact with the scheduler and affect thread execution.

### Sleep System Calls

The system virtualizes these sleep-related syscalls:

1. **nanosleep()**: Suspends execution for a specified time
2. **clock_nanosleep()**: Like nanosleep but supports different clock sources

The virtualization process:
1. Calculates how many simulation cycles to sleep based on requested time
2. Converts this to a "wakeup phase" in the simulator
3. Marks the thread for sleep in the scheduler
4. Converts the syscall into a FUTEX_WAIT with specific parameters
5. After sleep completes, restores the original syscall results

```mermaid
sequenceDiagram
    participant App as "Application"
    participant Syscall as "Syscall Virtualization"
    participant PatchNanosleep as "PatchNanosleep()"
    participant Scheduler as "zinfo->sched"
    
    App->>Syscall: nanosleep()/clock_nanosleep()
    Syscall->>PatchNanosleep: Pre-patch sleep syscall
    
    PatchNanosleep->>PatchNanosleep: Calculate waitNsec
    PatchNanosleep->>PatchNanosleep: Convert to waitCycles
    PatchNanosleep->>PatchNanosleep: Calculate wakeupPhase
    
    PatchNanosleep->>Scheduler: markForSleep(procIdx, tid, wakeupPhase)
    Scheduler-->>PatchNanosleep: Return futexWord address
    
    PatchNanosleep->>PatchNanosleep: Convert to FUTEX_WAIT syscall
    PatchNanosleep-->>Syscall: Return modified syscall
    
    Note over App,Scheduler: Application thread sleeps until wakeup phase
    
    Scheduler->>App: Wake up thread
    App->>Syscall: Syscall returns
    Syscall->>PatchNanosleep: Post-patch sleep syscall
    
    PatchNanosleep->>PatchNanosleep: Restore original syscall args
    PatchNanosleep->>PatchNanosleep: Set remaining time if needed
    PatchNanosleep-->>Syscall: Return post-patch status
    Syscall-->>App: Return from sleep syscall
```

Sources: [src/virt/time.cpp:169-269]()

### Timeout System Calls

The system also handles timeout-related syscalls:

1. **futex**: With FUTEX_WAIT operations that have timeouts
2. **poll**: With timeout parameter
3. **epoll_wait/epoll_pwait**: With timeout parameter

The virtualization process:
1. For FUTEX_WAIT operations, modifies the timeout value to allow more control
2. For poll and epoll operations, reduces timeout to a smaller value (e.g., 20ms)
3. Calculates appropriate wakeup phases based on requested timeout
4. Manages retrying the syscall if needed

This complex handling allows for accurate time perception while maintaining simulation control.

```mermaid
flowchart TD
    Start["Entry: PatchTimeoutSyscall()"]
    -->CheckSkip{"Skip\nVirtualization?"}
    
    CheckSkip-->|"Yes"| ReturnNull["Return NullPostPatch"]
    
    CheckSkip-->|"No"| GetSyscall["Get syscall number"]
    -->PrePatchFutex{"Is syscall\nfutex?"}
    
    PrePatchFutex-->|"Yes"| CallPreFutex["Call PrePatchFutex()"]
    PrePatchFutex-->|"No"| SkipPreFutex["Skip PrePatchFutex"]
    
    CallPreFutex-->PrePatchTimeout["Call PrePatchTimeoutSyscall()"]
    SkipPreFutex-->PrePatchTimeout
    
    PrePatchTimeout-->PrePatchResult{"PrePatch\nSuccessful?"}
    
    PrePatchResult-->|"No"| CheckFutex{"Is syscall\nfutex?"}
    -->|"Yes"| ReturnPostPatch["Return PostPatchFutex handler"]
    
    CheckFutex-->|"No"| ReturnNull
    
    PrePatchResult-->|"Yes"| SaveState["Save IP and timeout arg"]
    -->ReturnLambda["Return post-patch lambda"]
    
    subgraph "Post-patch execution"
        PostPatch["Post-patch lambda called"]
        -->CallPostTimeout["Call PostPatchTimeoutSyscall()"]
        -->Retry{"Need to\nretry syscall?"}
        
        Retry-->|"Yes"| SetRetry["Set PPA_USE_RETRY_PTRS"]
        Retry-->|"No"| IsFutex{"Is syscall\nfutex?"}
        
        IsFutex-->|"Yes"| CallPostFutex["Call PostPatchFutex()"]
        -->SetJoin["Set PPA_USE_JOIN_PTRS"]
        
        IsFutex-->|"No"| SetJoin
    end
```

Sources: [src/virt/timeout.cpp:35-250]()

## Clock Domain Management

The time virtualization system uses the concept of "clock domains" to manage different time spaces for different processes. Each domain has four offset values:

| Offset Type | Purpose |
|-------------|---------|
| realtimeOffsetNs | Offset for CLOCK_REALTIME |
| monotonicOffsetNs | Offset for CLOCK_MONOTONIC |
| processOffsetNs | Offset for CLOCK_PROCESS_CPUTIME_ID |
| rdtscOffset | Offset for RDTSC (Read Time-Stamp Counter) instruction |

These offsets are initialized and updated by the `VirtCaptureClocks()` function, which captures the current host system time values and calculates appropriate offsets based on the current simulation time.

### RDTSC Virtualization

The system also provides virtualization for the RDTSC (Read Time-Stamp Counter) instruction through the `VirtGetPhaseRDTSC()` function, which returns a virtualized timestamp consistent with the simulation time.

Sources: [src/virt/time.cpp:273-308]()

## Interaction with Other Components

The time virtualization system interacts with several other zsim components:

1. **Process Tree**: To determine which clock domain a process belongs to
2. **Scheduler**: To manage sleeping threads and wakeup events
3. **Core Models**: To obtain accurate cycle counts for time virtualization
4. **Global State**: To access the current simulation phase and cycles

```mermaid
graph TD
    subgraph "Time Virtualization"
        TimeVirt["Time Virtualization"]
        CaptureClocks["VirtCaptureClocks()"]
        TimeoutSyscall["PatchTimeoutSyscall()"]
        TimeSyscalls["Time Syscall Patches"]
        SleepSyscalls["Sleep Syscall Patches"]
    end
    
    subgraph "Process Management"
        ProcArray["zinfo->procArray"]
        ProcessTree["Process Tree"]
        ClockDomains["Clock Domains (zinfo->clockDomainInfo)"]
    end
    
    subgraph "Scheduler"
        Scheduler["zinfo->sched"]
        MarkSleep["markForSleep()"]
        NotifySleep["notifySleepEnd()"]
        NotifyFutex["notifyFutexWakeStart/End()"]
    end
    
    subgraph "Global State"
        ZSim["zinfo"]
        GlobalCycles["globPhaseCycles"]
        NumPhases["numPhases"]
        FreqMHz["freqMHz"]
    end
    
    TimeVirt-->TimeSyscalls
    TimeVirt-->SleepSyscalls
    TimeVirt-->TimeoutSyscall
    TimeVirt-->CaptureClocks
    
    ProcArray-->ProcessTree
    ProcessTree-->ClockDomains
    
    Scheduler-->MarkSleep
    Scheduler-->NotifySleep
    Scheduler-->NotifyFutex
    
    ZSim-->GlobalCycles
    ZSim-->NumPhases
    ZSim-->FreqMHz
    ZSim-->ProcArray
    ZSim-->Scheduler
    
    TimeVirt-->ZSim
    TimeVirt-->ProcArray
    SleepSyscalls-->Scheduler
    TimeoutSyscall-->Scheduler
    CaptureClocks-->ClockDomains
```

Sources: [src/virt/time.cpp:28-34](), [src/virt/timeout.cpp:26-34]()

## Fast-Forward Mode Handling

Time virtualization is skipped when a thread is in "NOP mode" or when the process is in fast-forward mode. This is handled by the `SkipTimeVirt()` and `SkipTimeoutVirt()` functions, which check the thread and process state before applying virtualization.

During fast-forward mode transitions, the `VirtCaptureClocks()` function is called to recalibrate the clock domain offsets to ensure that time advances smoothly even when simulation modes change.

Sources: [src/virt/time.cpp:36-39](), [src/virt/timeout.cpp:38-41](), [src/virt/time.cpp:273-303]()

## Conversion Functions

Time virtualization relies on conversion functions to translate between different time representations:

| Function | Purpose |
|----------|---------|
| cyclesToNs | Converts simulation cycles to nanoseconds |
| nsToTimeval | Converts nanoseconds to timeval structure |
| nsToTimespec | Converts nanoseconds to timespec structure |
| timespecToNs | Converts timespec structure to nanoseconds |
| nsToCycles | Converts nanoseconds to simulation cycles |

These functions are declared in `time_conv.h` and used throughout the time virtualization code.

Sources: [src/virt/time.cpp:52-53](), [src/virt/time.cpp:124-126](), [src/virt/time.cpp:202-206]()

---

# Page: Syscall Interception

# Syscall Interception

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [misc/list_syscalls.py](misc/list_syscalls.py)
- [src/SConscript](src/SConscript)
- [src/signum.h](src/signum.h)
- [src/virt/syscall_name.cpp.in](src/virt/syscall_name.cpp.in)
- [src/virt/virt.cpp](src/virt/virt.cpp)

</details>



## Purpose and Scope

This document explains zsim's mechanism for intercepting and modifying system calls made by simulated applications. The syscall interception system allows zsim to virtualize various operating system interfaces, maintain consistent behavior across host systems, and support timing-accurate simulation. For specific information about time-related syscall virtualization, see [Time Virtualization](#6.1).

The syscall interception mechanism forms a critical part of zsim's virtualization layer, enabling the simulation environment to provide a consistent interface to applications regardless of the underlying host system.

Sources: [src/virt/virt.cpp:27-114]()

## Architecture Overview

The syscall interception system in zsim intercepts system calls at entry, potentially modifies their behavior, and then handles their exit. This is achieved through PIN instrumentation that hooks into system call entry and exit points.

```mermaid
flowchart TD
    subgraph "Application Execution"
        App["Application Code"]
        Syscall["System Call Instruction"]
        App -->|Executes| Syscall
    end

    subgraph "PIN Instrumentation"
        PIN["PIN Tool"]
        Syscall -->|Intercepted by| PIN
    end

    subgraph "Syscall Interception"
        VirtSysEnter["VirtSyscallEnter()"]
        PrePatch["PrePatch Function"]
        SyscallExec["System Call Execution"]
        VirtSysExit["VirtSyscallExit()"]
        PostPatch["PostPatch Function"]
        
        PIN -->|Calls| VirtSysEnter
        VirtSysEnter -->|Selects| PrePatch
        PrePatch -->|Returns| PostPatch
        PrePatch -->|Allows| SyscallExec
        SyscallExec -->|Completes| VirtSysExit
        VirtSysExit -->|Calls| PostPatch
    end

    subgraph "Result"
        Result["Modified Result/State"]
        PostPatch -->|Produces| Result
        Result -->|Returns to| App
    end
```

The system call interception flow consists of these key steps:

1. When an application makes a system call, PIN intercepts it before execution
2. `VirtSyscallEnter()` is called with the thread ID, context, and syscall information
3. A pre-patch function is selected based on the syscall number and executed
4. The pre-patch function returns a post-patch function to be executed after syscall completion
5. The system call executes (or is emulated/modified)
6. `VirtSyscallExit()` is called after syscall completion
7. The previously stored post-patch function is executed to handle the syscall's results

Sources: [src/virt/virt.cpp:75-114]()

## Pre-patch and Post-patch Functions

The core of zsim's syscall interception mechanism is its patch function system. This system allows specific system calls to be handled in customized ways.

```mermaid
classDiagram
    class PrePatchArgs {
        +THREADID tid
        +CONTEXT* ctxt
        +SYSCALL_STANDARD std
        +const char* patchRoot
        +bool isNopThread
    }
    
    class PostPatchArgs {
        +THREADID tid
        +CONTEXT* ctxt
        +SYSCALL_STANDARD std
    }
    
    class PrePatchFn {
        <<function>>
        +PostPatchFn operator()(PrePatchArgs)
    }
    
    class PostPatchFn {
        <<function>>
        +PostPatchAction operator()(PostPatchArgs)
    }
    
    PrePatchFn --> PostPatchFn : returns
    PostPatchFn --> "PostPatchAction" : returns
    PrePatchFn ..> PrePatchArgs : consumes
    PostPatchFn ..> PostPatchArgs : consumes
```

The system is based on two main types of patch functions:

1. **Pre-patch functions** (`PrePatchFn`): Called before syscall execution, these functions can:
   - Modify syscall arguments
   - Skip syscall execution completely
   - Set up state for post-execution handling
   - Return a post-patch function to be called after syscall execution

2. **Post-patch functions** (`PostPatchFn`): Called after syscall execution, these functions can:
   - Modify syscall return values
   - Perform additional processing based on syscall results
   - Return a `PostPatchAction` value indicating further actions needed

zsim maintains an array of pre-patch functions indexed by syscall number and an array of post-patch functions indexed by thread ID:

```
PrePatchFn prePatchFunctions[MAX_SYSCALLS];  // MAX_SYSCALLS = 350
PostPatchFn postPatchFunctions[MAX_THREADS];
```

The default pre-patch function is `NullPatch`, which does nothing and returns `NullPostPatch`, which also does nothing. Time-sensitive syscalls are associated with the `WarnTimingRelated` pre-patch function that issues warnings when such syscalls are executed.

Sources: [src/virt/virt.cpp:34-70]()

## Syscall Name Resolution

To aid in debugging and logging, zsim builds a mapping of syscall numbers to their human-readable names at build time.

```mermaid
flowchart LR
    BuildScript["SConscript"] -->|Invokes| PythonScript["list_syscalls.py"]
    PythonScript -->|Parses| SyscallHeaders["/usr/include/asm/unistd.h"]
    SyscallHeaders -->|Extracts| SyscallDefs["Syscall Definitions"]
    SyscallDefs -->|Generates| NameArray["syscallNames[] Array"]
    NameArray -->|Compiled into| SyscallName["syscall_name.cpp"]
    SyscallName -->|Provides| GetSyscallName["GetSyscallName() Function"]
```

The process works as follows:

1. During build, `SConscript` invokes `list_syscalls.py`
2. The Python script extracts syscall definitions from system headers
3. It generates a C string array mapping syscall numbers to their names
4. This array is embedded in `syscall_name.cpp`
5. The `GetSyscallName()` function uses this array to look up syscall names

This mechanism allows zsim to provide meaningful diagnostic messages that identify syscalls by name rather than just number, making debugging and analysis easier.

Sources: [misc/list_syscalls.py:1-9](), [src/virt/syscall_name.cpp.in:26-35](), [src/SConscript:25-27]()

## Special Case Handling

The syscall interception system includes special handling for certain system calls that require unique treatment:

### arch_prctl Syscall

The `arch_prctl` syscall with the `ARCH_CET_STATUS` (0x3001) subfunction is handled specially:

```
if (syscall == SYS_arch_prctl && PIN_GetContextReg(ctxt, REG_RDI) == 0x3001) {
    PIN_SetContextReg(ctxt, REG_INST_PTR, PIN_GetContextReg(ctxt, REG_INST_PTR) + 2);
    PIN_SetContextReg(ctxt, REG_RAX, -1UL);
    return;
}
```

This handling is necessary because:
- Newer glibc versions (2.28+) with GCC's `-fcf-protection` call this nonexisting subfunction
- PIN v2.14 crashes when it encounters this unexpected arch_prctl subfunction
- zsim avoids the crash by skipping the syscall instruction and returning -1

### clone3 Syscall

The `clone3` syscall (introduced in newer systems) is handled specially:

```
if (syscall == 435/*SYS_clone3*/) {
    PIN_SetContextReg(ctxt, REG_RAX, -ENOSYS);
    PIN_SetContextReg(ctxt, REG_INST_PTR, PIN_GetContextReg(ctxt, REG_INST_PTR) + 2);
    return;
}
```

This handling:
- Forces glibc to fall back to the older `clone` syscall by returning `ENOSYS`
- Makes binaries portable across different system versions
- Is applied even when compiling on machines where `SYS_clone3` is undefined

Sources: [src/virt/virt.cpp:76-102]()

## Integration with System Call Virtualization

The syscall interception mechanism is part of zsim's broader system call virtualization infrastructure, which includes time virtualization, file system virtualization, and other virtualization components.

```mermaid
graph TD
    subgraph "System Call Virtualization"
        SyscallVirt["Syscall Virtualization"]
        
        subgraph "Syscall Interception"
            Intercept["Syscall Interception"]
            PrePatch["Pre-Patch Functions"]
            PostPatch["Post-Patch Functions"]
            SpecialCases["Special Case Handling"]
            
            Intercept -->|Uses| PrePatch
            Intercept -->|Uses| PostPatch
            Intercept -->|Includes| SpecialCases
        end
        
        subgraph "Specialized Virtualizers"
            TimeVirt["Time Virtualization"]
            FSVirt["File System Virtualization"]
            SyscallTimeout["Timeout Handling"]
        end
        
        SyscallVirt -->|Implements| Intercept
        SyscallVirt -->|Includes| TimeVirt
        SyscallVirt -->|Includes| FSVirt
        SyscallVirt -->|Includes| SyscallTimeout
    end
    
    VirtInit["VirtInit()"] -->|Initializes| SyscallVirt
    App["Application"] -->|Makes| Syscalls["System Calls"]
    Syscalls -->|Intercepted by| Intercept
    Intercept -->|May Delegate to| TimeVirt
    Intercept -->|May Delegate to| FSVirt
```

The system call interception mechanism is initialized by `VirtInit()`, which:
1. Sets up default pre-patch functions for all syscall numbers
2. Registers special warning handlers for timing-sensitive syscalls
3. Binds specific pre-patch functions to appropriate syscall numbers through `patchdefs.h`

Individual virtualization components (like time virtualization) can register their own pre-patch and post-patch functions to handle specific syscalls. This modular design allows different aspects of system behavior to be virtualized independently while sharing the common interception infrastructure.

Sources: [src/virt/virt.cpp:57-71]()

## Conclusion

zsim's syscall interception system provides a flexible and comprehensive mechanism for virtualizing system calls in the simulation environment. By intercepting syscalls at their entry and exit points, zsim can modify behavior to ensure consistent simulation results, handle time-sensitive operations appropriately, and adapt to differences in host system interfaces.

The pre-patch and post-patch function architecture allows for modular implementation of different virtualization components while sharing the common interception infrastructure. Special case handling ensures compatibility with newer system libraries and system call interfaces.

This infrastructure is critical for ensuring that applications running in the zsim environment behave consistently and accurately, regardless of the underlying host system's specific characteristics or version.

---

# Page: Statistics Collection

# Statistics Collection

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/detailed_mem.cpp](src/detailed_mem.cpp)
- [src/hdf5_stats.cpp](src/hdf5_stats.cpp)
- [src/proc_stats.cpp](src/proc_stats.cpp)
- [src/proc_stats.h](src/proc_stats.h)
- [src/scheduler.h](src/scheduler.h)
- [src/stats_filter.cpp](src/stats_filter.cpp)

</details>



This document describes the statistics collection system in zsim, which is responsible for gathering, aggregating, and exporting simulation metrics. The zsim statistics system provides infrastructure for collecting both hardware and software metrics during simulation, with support for hierarchical organization, flexible data types, and efficient export to HDF5 files.

Sources: [src/hdf5_stats.cpp](), [src/proc_stats.cpp](), [src/stats_filter.cpp]()

## System Architecture

The statistics collection system in zsim consists of several interconnected components that work together to gather metrics throughout the simulation and export them in a structured format.

### Statistics System Components

```mermaid
graph TD
    subgraph "Statistics Management"
        StatsSys["Statistics System"]
        StatsSys -->|Provides Base Classes| StatsHierarchy["Stats Class Hierarchy"]
        StatsSys -->|Manages| StatsExport["Stats Export"]
        StatsSys -->|Provides| StatUpdating["Stats Updating"]
    end

    subgraph "Stats Class Hierarchy"
        StatsHierarchy -->|Base| Stat["Stat"]
        Stat -->|Type| ScalarStat["ScalarStat"]
        Stat -->|Type| VectorStat["VectorStat"]
        Stat -->|Type| AggregateStat["AggregateStat"]
        ScalarStat -->|Implementation| Counter["Counter"]
        VectorStat -->|Implementation| VectorCounter["VectorCounter"]
    end

    subgraph "Process Statistics"
        ProcStats["ProcStats"]
        ProcStats -->|Uses| ProcessCounter["ProcessCounter"]
        ProcStats -->|Uses| ProcessVectorCounter["ProcessVectorCounter"]
        ProcStats -->|Tracks| PerProcMetrics["Per-Process Metrics"]
        ProcStats -->|Integrates with| Scheduler["Scheduler"]
    end

    subgraph "Stats Export"
        StatsExport -->|Backend| HDF5Backend["HDF5Backend"]
        HDF5Backend -->|Implements| HDF5BackendImpl["HDF5BackendImpl"]
        HDF5BackendImpl -->|Writes To| HDF5File["HDF5 File"]
        StatsExport -->|Utility| StatsFilter["StatsFilter"]
    end

    StatsSys -->|Creates| ProcStats
    ProcStats -.->|Reads| Stat
    StatsHierarchy -.->|Used By| StatsExport
```

Sources: [src/hdf5_stats.cpp:40-50](), [src/proc_stats.cpp:32-56](), [src/stats_filter.cpp:35-64]()

## Statistics Class Hierarchy

The zsim statistics system uses a hierarchical organization based on a few core class types:

```mermaid
classDiagram
    class Stat {
        +const char* name()
        +const char* desc()
        +virtual ~Stat()
    }
    
    class ScalarStat {
        +uint64_t get()
    }
    
    class VectorStat {
        +uint64_t size()
        +uint64_t count(uint32_t idx)
        +bool hasCounterNames()
    }
    
    class AggregateStat {
        +bool isRegular()
        +uint32_t size()
        +Stat* get(uint32_t idx)
        +void append(Stat* s)
    }
    
    class Counter {
        +void inc(uint64_t delta)
    }
    
    class VectorCounter {
        +void inc(uint32_t idx, uint64_t delta)
    }
    
    Stat <|-- ScalarStat
    Stat <|-- VectorStat
    Stat <|-- AggregateStat
    ScalarStat <|-- Counter
    VectorStat <|-- VectorCounter
```

- **Stat**: Base class for all statistics
- **ScalarStat**: Represents a single 64-bit counter
- **VectorStat**: Represents an array of 64-bit counters
- **AggregateStat**: Contains multiple child statistics (either regular or irregular)
- **Counter**: Mutable implementation of ScalarStat that can be incremented
- **VectorCounter**: Mutable implementation of VectorStat that can be incremented per index

Statistics are organized into a tree structure using `AggregateStat` objects as nodes and `ScalarStat` or `VectorStat` objects as leaves.

Sources: [src/proc_stats.cpp:58-70](), [src/proc_stats.cpp:72-87]()

## HDF5 Backend

Statistics are exported to HDF5 files using the HDF5 backend, which provides efficient storage and retrieval of structured data.

```mermaid
sequenceDiagram
    participant Simulator as "Simulation Code"
    participant Backend as "HDF5Backend"
    participant Impl as "HDF5BackendImpl"
    participant HDF5 as "HDF5 File"
    
    Simulator->>Backend: dump(buffered)
    Backend->>Impl: dump(buffered)
    Impl->>Impl: dumpWalk(rootStat)
    Note over Impl: Traverse statistics tree<br>copying values to buffer
    
    alt buffer full or !buffered
        Impl->>HDF5: H5Fopen(filename)
        Impl->>HDF5: H5TBappend_records()
        Impl->>HDF5: H5Fclose()
        Impl->>Impl: Reset buffer
    end
```

Key features of the HDF5 backend:
- Creates a large table in the HDF5 file with a row for each statistics dump
- Handles complex data types through the HDF5 type system
- Supports buffered writes to reduce I/O overhead
- Closes and reopens the file on each dump to allow reading mid-simulation
- Supports skipping vectors and summarizing regular aggregates for more compact output

Sources: [src/hdf5_stats.cpp:38-249](), [src/hdf5_stats.cpp:251-258]()

### Key Implementation Details

The HDF5 backend uses a recursive traversal of the statistics tree to collect values:

1. **Type Mapping**: Maps zsim statistic types to HDF5 types
2. **Data Collection**: Recursively traverses the tree, collecting values into a buffer
3. **Buffered Writing**: Can buffer multiple records before writing to the file
4. **Optimization**: Deduplicates HDF5 types to reduce memory usage

Sources: [src/hdf5_stats.cpp:60-93](), [src/hdf5_stats.cpp:126-169](), [src/hdf5_stats.cpp:226-248]()

## Process Statistics

The process statistics system (`ProcStats`) provides per-process aggregation of core-level statistics.

```mermaid
graph TD
    subgraph "Core-Process Mapping"
        CoreStats["Core Statistics"]
        ProcStats["Process Statistics"]
        Scheduler["Scheduler"]
        
        CoreStats -->|"Aggregated by Process"| ProcStats
        Scheduler -->|"Provides core-to-process mapping"| ProcStats
    end
    
    subgraph "Update Mechanism"
        ProcCounter["ProcessCounter"]
        ProcVCounter["ProcessVectorCounter"]
        UpdateMethod["update() method"]
        
        ProcCounter -->|"Calls on access"| UpdateMethod
        ProcVCounter -->|"Calls on access"| UpdateMethod
        UpdateMethod -->|"Copies values"| StatsBuffer["Statistics Buffer"]
    end
    
    ProcStats -->|"Uses"| ProcCounter
    ProcStats -->|"Uses"| ProcVCounter
```

The `ProcStats` class:
- Creates a mirror hierarchy of the core statistics for each process
- Uses custom counter classes that trigger updates when accessed
- Updates statistics on-demand to minimize overhead
- Tracks which cores are executing which processes using scheduler information
- Maintains buffers to efficiently compute differences between updates

Sources: [src/proc_stats.cpp:132-169](), [src/proc_stats.cpp:171-202](), [src/proc_stats.h:32-57]()

### Update Mechanism

The process statistics update mechanism is lazy and efficient:

1. When a process statistic is accessed, it triggers an update via `ProcessCounter` or `ProcessVectorCounter`
2. The update method dumps the current core statistics into a buffer
3. It calculates the difference between the current values and the previously saved values
4. The differences are then added to the corresponding process statistics

This approach ensures that:
- Statistics are only updated when needed
- Overhead is minimized
- Process statistics remain accurate even as processes move between cores

Sources: [src/proc_stats.cpp:32-56](), [src/proc_stats.cpp:171-202]()

## Statistics Filtering

The statistics system includes filtering capabilities to select a subset of statistics for export based on regular expressions.

```mermaid
graph TD
    subgraph "Filtering Process"
        RootStat["Root AggregateStat"]
        RegexFilter["Regex Filter"]
        FilterFunction["FilterStats()"]
        FilteredStat["Filtered AggregateStat"]
        
        RootStat -->|"Input"| FilterFunction
        RegexFilter -->|"Pattern"| FilterFunction
        FilterFunction -->|"Output"| FilteredStat
    end
    
    subgraph "Recursive Filtering"
        FilterStatsLevel["FilterStatsLevel()"]
        MatchCheck["Check regex match"]
        ChildFiltering["Filter children"]
        
        FilterFunction -->|"Calls"| FilterStatsLevel
        FilterStatsLevel -->|"For each stat"| MatchCheck
        MatchCheck -->|"For aggregates"| ChildFiltering
        ChildFiltering -->|"Recursive call"| FilterStatsLevel
    end
```

Key aspects of statistics filtering:
- Operates recursively on the statistics hierarchy
- Creates a new tree containing only statistics that match the filter
- Preserves the hierarchical structure of matched statistics
- Uses C++ standard regex for pattern matching

Sources: [src/stats_filter.cpp:35-64]()

## Adding New Statistics

To add new statistics to components in zsim:

1. **Define statistics**: Create `Counter`, `VectorCounter`, or `AggregateStat` objects in your class
2. **Initialize statistics**: In an `initStats` method, initialize the statistics with names and descriptions
3. **Update statistics**: Increment counters as events occur during simulation
4. **Append to parent**: Append your statistics to a parent aggregate statistic

Example pattern from various components:

```
// In class definition
Counter statName;

// In initStats method
statName.init("shortName", "Longer description");
parentStat->append(&statName);

// During simulation
statName.inc();  // Increment by 1
```

Sources: [src/detailed_mem.cpp:1138-1165]()

## Accessing Statistics in Configuration

zsim's statistics system is designed to be configurable through the simulation configuration file. Key configuration options include:

- **Dump frequency**: How often statistics are written to the HDF5 file
- **Output file**: Path where the HDF5 file will be written
- **Filter patterns**: Regular expressions to select which statistics to export
- **Buffering settings**: Controls for buffer size and flushing behavior

The statistics export typically happens at regular intervals during simulation and at the end of simulation.

## Integration with Other Systems

The statistics system is integrated with other zsim subsystems:

- **Scheduler**: Provides core-to-process mapping information for process statistics
- **Cores and Caches**: Report performance metrics through counters
- **Memory Controller**: Reports detailed memory access statistics
- **Process Tree**: Provides process information for per-process statistics

This integration ensures comprehensive and accurate statistics collection across the simulator.

Sources: [src/scheduler.h:198-213](), [src/detailed_mem.cpp:1138-1165]()

---

# Page: HDF5 Statistics

# HDF5 Statistics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/access_tracing.cpp](src/access_tracing.cpp)
- [src/detailed_mem.cpp](src/detailed_mem.cpp)
- [src/hdf5_stats.cpp](src/hdf5_stats.cpp)

</details>



## Purpose and Scope

This document describes the HDF5-based statistics export system in zsim. The system enables efficient and structured storage of simulation statistics in HDF5 format, which provides hierarchical organization and fast access to simulation data. This page covers the implementation of the HDF5 backend, how it handles different types of statistics, and how it interfaces with the overall statistics collection system. For information about the general statistics collection framework, see [Statistics Collection](#7).

Sources: [src/hdf5_stats.cpp:36-40]()

## Overview

The HDF5 Statistics system provides a backend implementation that stores zsim's collected statistics in HDF5 files. HDF5 (Hierarchical Data Format version 5) is a data model, library, and file format for storing and managing data. It supports complex data objects and metadata, making it well-suited for storing simulation statistics with varying structures.

```mermaid
flowchart TD
    subgraph "Statistics Collection"
        Stats["Statistics System"] -->|"Collects"| ScalarStat["Scalar Stats"]
        Stats -->|"Collects"| VectorStat["Vector Stats"]
        Stats -->|"Collects"| AggregateStat["Aggregate Stats"]
    end

    subgraph "HDF5 Backend"
        HDF5Backend["HDF5Backend Class"] -->|"Wraps"| HDF5BackendImpl["HDF5BackendImpl Class"]
        HDF5BackendImpl -->|"Creates"| HDF5File["HDF5 File"]
        HDF5BackendImpl -->|"Writes"| StatsTable["Stats Table"]
    end

    Stats -->|"Exports via"| HDF5Backend
    StatsTable -->|"Stores"| TableRows["Table Rows (1 per dump)"]
```

Sources: [src/hdf5_stats.cpp:41-254]()

## HDF5 Backend Implementation

The HDF5 backend is implemented in two main classes:

1. `HDF5Backend`: A wrapper class that provides a simple interface to the backend implementation
2. `HDF5BackendImpl`: The core implementation that handles the details of HDF5 file creation and data writing

### Backend Structure

The backend creates a single large table in the HDF5 file and writes one row per statistics dump. Each column in the table corresponds to a statistic in the simulator.

```mermaid
classDiagram
    class HDF5Backend {
        -HDF5BackendImpl* backend
        +HDF5Backend(filename, rootStat, bytesPerWrite, skipVectors, sumRegularAggregates)
        +dump(buffered)
    }
    
    class HDF5BackendImpl {
        -const char* filename
        -AggregateStat* rootStat
        -bool skipVectors
        -bool sumRegularAggregates
        -uint64_t* dataBuf
        -uint64_t* curPtr
        -uint64_t recordSize
        -uint32_t recordsPerWrite
        -uint32_t bufferedRecords
        -std::vector~hid_t~ uniqueTypes
        +HDF5BackendImpl(filename, rootStat, bytesPerWrite, skipVectors, sumRegularAggregates)
        +dump(buffered)
        -dumpWalk(stat)
        -getH5Type(stat)
        -getBaseH5Type(stat)
        -deduplicateH5Type(type)
        -skipStat(stat)
    }
    
    HDF5Backend --> HDF5BackendImpl : uses
```

Sources: [src/hdf5_stats.cpp:41-254]()

### File Structure

The HDF5 file created by the backend contains a single table named "stats" with a compound data structure that reflects the hierarchical organization of statistics in zsim. The table has a single row for each statistics dump during the simulation.

```mermaid
flowchart TD
    subgraph "HDF5 File"
        StatsTable["Stats Table"]
    end
    
    subgraph "Table Structure"
        StatsTable -->|"Contains"| Row1["Row 1 (Dump 1)"]
        StatsTable -->|"Contains"| Row2["Row 2 (Dump 2)"]
        StatsTable -->|"Contains"| Row3["..."]
        
        Row1 -->|"Has Fields"| Field1["Field 1 (Stat 1)"]
        Row1 -->|"Has Fields"| Field2["Field 2 (Stat 2)"]
        Row1 -->|"Has Fields"| Field3["..."]
    end
```

Sources: [src/hdf5_stats.cpp:190-223]()

### Data Buffering

To improve performance, the HDF5 backend buffers multiple rows before writing them to the file. This reduces the number of I/O operations and improves efficiency, especially for large simulations with frequent statistics dumps.

```mermaid
sequenceDiagram
    participant SimEngine as "Simulation Engine"
    participant HDF5Backend as "HDF5Backend"
    participant DataBuffer as "Data Buffer"
    participant HDF5File as "HDF5 File"
    
    SimEngine->>HDF5Backend: dump(buffered=true)
    HDF5Backend->>DataBuffer: Add statistics to buffer
    HDF5Backend->>HDF5Backend: Increment bufferedRecords
    
    alt bufferedRecords == recordsPerWrite
        HDF5Backend->>HDF5File: Write buffered records
        HDF5Backend->>DataBuffer: Reset buffer
        HDF5Backend->>HDF5Backend: bufferedRecords = 0
    end
    
    SimEngine->>HDF5Backend: dump(buffered=false)
    HDF5Backend->>DataBuffer: Add statistics to buffer
    HDF5Backend->>HDF5File: Write buffered records
    HDF5Backend->>DataBuffer: Reset buffer
    HDF5Backend->>HDF5Backend: bufferedRecords = 0
```

Sources: [src/hdf5_stats.cpp:228-248]()

## Handling Different Statistic Types

The HDF5 backend handles different types of statistics in zsim, including:

1. **Scalar Statistics**: Single numerical values
2. **Vector Statistics**: Arrays of numerical values
3. **Aggregate Statistics**: Groups of related statistics (can be regular or irregular)

### Type Conversion and Representation

The backend converts zsim's internal statistics types to appropriate HDF5 data types:

```mermaid
flowchart LR
    subgraph "zsim Statistics"
        ScalarStat["ScalarStat"]
        VectorStat["VectorStat"]
        AggregateStatRegular["AggregateStat (Regular)"]
        AggregateStatIrregular["AggregateStat (Irregular)"]
    end
    
    subgraph "HDF5 Types"
        H5T_NATIVE_ULONG["H5T_NATIVE_ULONG"]
        H5T_ARRAY["H5T_ARRAY"]
        H5T_COMPOUND["H5T_COMPOUND"]
    end
    
    ScalarStat -->|"Converted to"| H5T_NATIVE_ULONG
    VectorStat -->|"Converted to"| H5T_ARRAY
    AggregateStatRegular -->|"Converted to"| H5T_ARRAY
    AggregateStatIrregular -->|"Converted to"| H5T_COMPOUND
```

Sources: [src/hdf5_stats.cpp:126-188]()

### Type Deduplication

To optimize memory usage and file size, the HDF5 backend implements type deduplication. When creating HDF5 data types for statistics, it checks if an equivalent type already exists and reuses it if possible.

Sources: [src/hdf5_stats.cpp:104-123]()

## Writing Statistics to HDF5

### The Dump Process

When the `dump` method is called, the backend walks through the statistics tree and writes the current values to the data buffer. If the buffer is full or if `buffered=false`, the data is written to the HDF5 file.

```mermaid
flowchart TD
    DumpMethod["dump(buffered)"] -->|"Calls"| DumpWalk["dumpWalk(rootStat)"]
    DumpWalk -->|"Traverses"| StatTree["Statistics Tree"]
    DumpWalk -->|"Writes to"| DataBuffer["Data Buffer"]
    
    subgraph "Buffer Management"
        DataBuffer -->|"Full or buffered=false"| WriteToFile["Write to HDF5 File"]
        WriteToFile -->|"Reset"| DataBuffer
    end
```

Sources: [src/hdf5_stats.cpp:228-248]()

### The dumpWalk Method

The `dumpWalk` method performs an in-order traversal of the statistics tree and writes each statistic's value to the data buffer. It handles different statistic types appropriately:

- For scalar statistics, it simply writes the value
- For vector statistics, it writes each element of the vector
- For aggregate statistics, it recursively processes each child statistic

If `sumRegularAggregates` is enabled, regular aggregate statistics are summed up rather than storing each element separately.

Sources: [src/hdf5_stats.cpp:61-93]()

## Access Tracing with HDF5

In addition to general statistics, zsim uses HDF5 for access tracing, which records detailed information about memory accesses during simulation.

### Access Trace Structure

The access trace file contains a table of memory access records, each with fields for:

- Line address
- Cycle
- Latency
- Child ID
- Access type (GETS, GETX, PUTS, PUTX)

```mermaid
classDiagram
    class AccessTraceWriter {
        -g_string fname
        -PackedAccessRecord* buf
        -uint32_t cur
        -uint32_t max
        +AccessTraceWriter(fname, numChildren)
        +dump(cont)
    }
    
    class AccessTraceReader {
        -g_string fname
        -PackedAccessRecord* buf
        -uint64_t numRecords
        -uint32_t numChildren
        -uint64_t curFrameRecord
        -uint32_t cur
        -uint32_t max
        +AccessTraceReader(fname)
        +nextChunk()
    }
    
    class PackedAccessRecord {
        +uint64_t lineAddr
        +uint64_t cycle
        +uint32_t lat
        +uint16_t childId
        +uint16_t accType
    }
    
    AccessTraceWriter --> PackedAccessRecord : uses
    AccessTraceReader --> PackedAccessRecord : uses
```

Sources: [src/access_tracing.cpp:26-176]()

### Compression and Chunking

To minimize file size and improve I/O performance, the access trace implementation uses:

1. **Chunking**: Data is written in chunks rather than one record at a time
2. **Shuffle Filter**: Improves compression ratio by reordering data
3. **Deflate Compression**: Compresses data to reduce file size

Sources: [src/access_tracing.cpp:115-127]()

## Integration with zsim

The HDF5 statistics backend integrates with zsim's overall statistics collection system. When a statistics dump is triggered, the collected statistics are exported to the HDF5 file through the backend.

```mermaid
sequenceDiagram
    participant App as "Application"
    participant ZSim as "ZSim Harness"
    participant StatsSystem as "Statistics System"
    participant HDF5Backend as "HDF5 Backend"
    participant HDF5File as "HDF5 File"
    
    App->>ZSim: Run Simulation
    ZSim->>StatsSystem: Collect Statistics
    Note over ZSim,StatsSystem: During Simulation
    
    ZSim->>StatsSystem: Trigger Statistics Dump
    StatsSystem->>HDF5Backend: dump(buffered)
    HDF5Backend->>HDF5File: Write Statistics
    
    ZSim->>StatsSystem: End Simulation
    StatsSystem->>HDF5Backend: dump(buffered=false)
    HDF5Backend->>HDF5File: Write Final Statistics
```

## Using HDF5 Statistics

### Configuration

The HDF5 backend can be configured with several options:

- `filename`: The name of the HDF5 file to write statistics to
- `bytesPerWrite`: The size of the data buffer in bytes
- `skipVectors`: Whether to skip vector statistics in the output
- `sumRegularAggregates`: Whether to sum regular aggregate statistics

Sources: [src/hdf5_stats.cpp:190-223](), [src/hdf5_stats.cpp:252-254]()

### Performance Considerations

- **Buffer Size**: A larger buffer reduces I/O operations but increases memory usage
- **Skip Vectors**: Skipping vector statistics can significantly reduce file size for simulations with many vector statistics
- **Sum Regular Aggregates**: Summing regular aggregates reduces file size but loses individual element information

Sources: [src/hdf5_stats.cpp:228-248]()

## Detailed Memory Statistics in HDF5

The detailed memory controller simulation in zsim collects various statistics that can be exported to HDF5:

- Activate counts
- Precharge counts
- Read/write requests
- Refresh counts
- Power statistics
- Bandwidth statistics

```mermaid
flowchart TD
    subgraph "Memory Statistics"
        ActivateCounts["Activate Counts"]
        PrechargeCounts["Precharge Counts"]
        ReadRequests["Read Requests"]
        WriteRequests["Write Requests"]
        RefreshCounts["Refresh Counts"]
        PowerStats["Power Statistics"]
        BandwidthStats["Bandwidth Statistics"]
    end
    
    subgraph "Statistics Aggregation"
        MemStats["Memory Stats Aggregate"]
    end
    
    subgraph "HDF5 Export"
        HDF5Backend["HDF5 Backend"]
    end
    
    ActivateCounts & PrechargeCounts & ReadRequests & WriteRequests & RefreshCounts & PowerStats & BandwidthStats -->|"Grouped in"| MemStats
    MemStats -->|"Exported via"| HDF5Backend
```

Sources: [src/detailed_mem.cpp:1137-1205]()

## Summary

The HDF5 Statistics system in zsim provides a robust way to store and manage simulation statistics. By leveraging the HDF5 format, it enables efficient storage of hierarchical data with support for different statistic types and data compression. The system is well-integrated with zsim's overall statistics collection framework and provides options for customizing the output according to specific needs.

---

# Page: Process Statistics

# Process Statistics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/proc_stats.cpp](src/proc_stats.cpp)
- [src/proc_stats.h](src/proc_stats.h)
- [src/scheduler.h](src/scheduler.h)
- [src/stats_filter.cpp](src/stats_filter.cpp)

</details>



## Purpose and Overview

The Process Statistics subsystem in zsim provides a mechanism to collect, track, and export simulation statistics on a per-process basis. While most statistics in the simulator are collected on a per-core basis, this component redistributes those metrics to attribute them to their originating processes. This allows for analyzing the behavior and performance of individual applications in multi-programmed workloads.

Process Statistics works in conjunction with the Statistics Collection system (see [Statistics Collection](#7)) and is closely integrated with the Scheduler (see [Thread Scheduling](#5.2)) to track which processes are running on which cores throughout the simulation.

## Architecture and Components

The Process Statistics system takes core-level statistics and redistributes them to process-level statistics containers. This is achieved through a dynamic tracking mechanism that maps core statistics to the processes that were scheduled on those cores during each simulation phase.

### Process Statistics System Design

```mermaid
flowchart TD
    subgraph "Core Statistics"
        CoreStats["Core Statistics Hierarchy"] -->|"Contains"| CoreMetrics["Per-core Metrics"]
        CoreMetrics -->|"Collected by"| Cores["Simulation Cores"]
    end

    subgraph "Process Statistics"
        ProcStats["ProcStats Class"] -->|"Creates"| ProcessStats["Process Statistics Hierarchy"]
        ProcStats -->|"Uses"| ProcCounters["ProcessCounter/ProcessVectorCounter"]
        ProcessStats -->|"Contains"| PerProcMetrics["Per-process Metrics"]
        StatBuffer["Statistics Buffers\n(buf/lastBuf)"] -->|"Used by"| ProcStats
    end

    subgraph "Integration Points"
        Scheduler["Scheduler"] -->|"notifyDeschedule()"| ProcStats
        ProcessMapping["Process-Core Mapping"] -->|"Provides"| Scheduler
    end

    CoreStats -->|"Input"| ProcStats
    ProcStats -->|"update()"| StatRedistribution["Statistics Redistribution"]
    StatRedistribution -->|"Populates"| PerProcMetrics
```

Sources: [src/proc_stats.h:32-57](), [src/proc_stats.cpp:32-202]()

### Key Components

1. **ProcStats Class**: The main class responsible for managing process statistics
2. **Process Counters**: Special counter implementations that ensure statistics are updated before being accessed
3. **Statistics Buffers**: Temporary storage for statistics data during redistribution
4. **Update Mechanism**: Tracks phase changes and updates statistics accordingly

## Core Functionality

The Process Statistics system primarily functions by intercepting statistics access and redistributing core-level statistics to process-level containers.

### Statistics Collection and Redistribution

```mermaid
sequenceDiagram
    participant Core as "Core"
    participant Scheduler as "Scheduler"
    participant ProcStats as "ProcStats"
    participant Stats as "Statistics System"
    
    Note over Core,Stats: Simulation Phase Running
    Core->>Stats: Record statistics
    
    Note over Core,Stats: End of Phase
    Scheduler->>ProcStats: notifyDeschedule()
    activate ProcStats
    ProcStats->>ProcStats: update()
    ProcStats->>Stats: Dump core statistics
    ProcStats->>ProcStats: Calculate differences
    ProcStats->>Stats: Redistribute to process stats
    deactivate ProcStats
    
    Note over Core,Stats: Statistics Access
    Stats->>ProcStats: Access process counter
    activate ProcStats
    ProcStats->>ProcStats: update() if needed
    ProcStats->>Stats: Return value
    deactivate ProcStats
```

Sources: [src/proc_stats.cpp:171-202](), [src/proc_stats.cpp:32-55]()

### Process Counter Mechanism

Process Statistics uses two specialized counter classes that ensure statistics are up-to-date when accessed:

1. **ProcessCounter**: For scalar statistics
2. **ProcessVectorCounter**: For vector statistics

Both counter types override the `get()` and `count()` methods to call `update()` before returning values, ensuring that process statistics reflect the latest simulation state.

Sources: [src/proc_stats.cpp:32-55]()

## Implementation Details

### Statistics Redistribution Algorithm

The redistribution of statistics from cores to processes works as follows:

1. **Collection**: At the end of a simulation phase, core statistics are collected into a buffer
2. **Differential Analysis**: Differences between current and last phase values are calculated
3. **Attribution**: Changes are attributed to processes based on which process was running on each core
4. **Accumulation**: These changes are added to the appropriate process-level counters

This is primarily implemented in the `update()` method, which:

```mermaid
flowchart TD
    Start["Start update()"] --> CheckPhase["Check if update needed"]
    CheckPhase -->|"Already updated"| End["Return"]
    CheckPhase -->|"Update needed"| DumpStats["Dump core statistics to buffer"]
    DumpStats --> CalcDiffs["Calculate differences from last update"]
    CalcDiffs --> SwapBuffers["Swap current and last buffers"]
    SwapBuffers --> ProcessLoop["For each core statistic"]
    ProcessLoop --> GetProc["Get process ID scheduled on core"]
    GetProc --> FindProcStat["Find corresponding process stat"]
    FindProcStat --> IncrementStat["Increment process stat with difference"]
    IncrementStat --> NextStat["Next statistic"]
    NextStat -->|"More stats"| ProcessLoop
    NextStat -->|"Done"| UpdatePhase["Update lastUpdatePhase"]
    UpdatePhase --> End
```

Sources: [src/proc_stats.cpp:171-202]()

### Integration with Scheduler

The Process Statistics system is closely integrated with the Scheduler through two primary mechanisms:

1. **Descheduling Notification**: When a thread is descheduled, the scheduler calls `ProcStats::notifyDeschedule()` to ensure statistics are properly attributed
2. **Process Mapping**: The scheduler tracks which process is running on each core, which is used during redistribution

The `notifyDeschedule()` method is a critical synchronization point between the scheduler and process statistics, ensuring statistics are updated at scheduling boundaries.

Sources: [src/scheduler.h:575-584]()

### Statistics Replication

To create process-level statistics, the system replicates the structure of core-level statistics for each process. This is done through the `replStat()` method, which:

1. Creates a new statistic object of the appropriate type for each core statistic
2. Sets up the process counter variant that will call `update()` when accessed
3. Preserves the hierarchy and naming of the original statistics

Sources: [src/proc_stats.cpp:106-129]()

## Usage with Stats Filtering

Process statistics can be combined with the Stats Filtering system to focus on specific metrics or processes of interest. The filtering system uses regular expressions to select statistics from the full hierarchy.

To filter process statistics:

1. Access the complete statistics hierarchy, which includes process statistics
2. Apply a filter using the `FilterStats()` function
3. Use the resulting filtered hierarchy for analysis or export

The filtering capability is particularly useful for large-scale simulations with many processes and metrics, allowing users to focus on relevant data.

Sources: [src/stats_filter.cpp:35-64]()

## Summary

The Process Statistics subsystem provides a crucial capability for attributing performance metrics to specific processes in multi-programmed workloads. It works by intercepting statistics collection, tracking process scheduling, and redistributing core-level statistics to process-level containers. This enables detailed analysis of individual application behavior within complex system simulations.

---

# Page: Building and Running zsim

# Building and Running zsim

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [README.md](README.md)
- [SConstruct](SConstruct)
- [misc/Vagrantfile](misc/Vagrantfile)
- [tests/het.cfg](tests/het.cfg)
- [tests/simple.cfg](tests/simple.cfg)

</details>



This document provides detailed instructions for building zsim from source code and running simulations using the compiled simulator. For information about how to write configuration files for simulations, see [Configuration Files](#8.2). For details about the underlying build system, see [Build System](#8.1).

## 1. Prerequisites and Dependencies

Before building zsim, ensure you have the following prerequisites installed on your system:

- **Compiler**: gcc 4.6 or newer (C++11 support required)
- **Pin Tool**: Intel Pin 2.14 recommended (versions 2.8+ are supported)
- **Build System**: SCons
- **Libraries**: libconfig++, libhdf5, libelfg0

### Optional Dependencies
- **PolarSSL**: For SHA-1 hash function support
- **DRAMSim2**: For detailed DRAM simulation

### Environment Variables
The following environment variables must be set before building:

| Variable | Description | Required |
|----------|-------------|----------|
| PINPATH | Path to Intel Pin installation directory | Yes |
| LIBCONFIGPATH | Path to libconfig installation (if custom) | No |
| HDF5PATH | Path to HDF5 installation (if custom) | No |
| POLARSSLPATH | Path to PolarSSL installation (if using) | No |
| DRAMSIMPATH | Path to DRAMSim2 installation (if using) | No |

### Host Configuration
The host system requires specific configurations to support zsim's operation:

```bash
# Allow large shared memory segments
sudo sysctl -w kernel.shmmax=1073741824

# Enable process attachment (required for Pin)
sudo sysctl -w kernel.yama.ptrace_scope=0
```

Sources: [README.md:137-198](), [SConstruct:37-45]()

## 2. Building zsim

zsim uses SCons as its build system. The basic build command is:

```bash
scons -j<number of parallel jobs>
```

### Build Types

zsim supports several build configurations:

| Build Type | Flag | Description |
|------------|------|-------------|
| Optimized | --o (default) | Optimized build with assertions and symbols |
| Debug | --d | Debug build with minimal optimization |
| Release | --r | Highly optimized build without assertions or debug symbols |

For example, to build a debug version:

```bash
scons -j16 --d
```

### Advanced Build Options

#### Profile-Guided Optimization (PGO)

PGO builds improve performance by optimizing the code based on profiling data from representative workloads:

```bash
scons -j16 --p
```

This performs a three-step process:
1. Compiles an instrumented version of zsim
2. Runs test cases to gather profile data
3. Rebuilds zsim using the gathered profile data

#### Custom Build Directory

You can specify a custom build directory with:

```bash
scons --buildDir=<directory> -j16
```

Sources: [SConstruct:176-231](), [README.md:89-100]()

## 3. Running zsim

To run a simulation, use the zsim harness with a configuration file:

```bash
./build/opt/zsim path/to/config.cfg
```

Where:
- `build/opt/zsim` is the path to the compiled harness (may vary based on build type)
- `path/to/config.cfg` is the path to your configuration file

### Basic Simulation Flow

```mermaid
flowchart TD
    A["User provides config file"] --> B["zsim harness process starts"]
    B --> C["Harness creates shared memory segment"]
    C --> D["Harness launches Pin processes"]
    D --> E["Pin processes instrument application(s)"]
    E --> F["libzsim.so handles simulation"]
    F --> G["Simulation results written to output files"]
```

### Simulation Output

zsim produces several output files:

| File | Description |
|------|-------------|
| zsim.out | Main log file with simulation messages |
| zsim-ev.h5 | Event trace in HDF5 format (if enabled) |
| zsim-stats.h5 | Final statistics in HDF5 format |
| out.cfg | Complete configuration with all defaults shown |

Sources: [README.md:172-176](), [SConstruct:156-158]()

## 4. Example Simulation

A minimal example of running zsim with a simple configuration:

```bash
# Build zsim (optimized version)
scons -j16

# Run a simple test simulation
./build/opt/zsim tests/simple.cfg
```

The `simple.cfg` defines a basic single-core system with two short processes:

```
// Configuration snippet
sys = {
    cores = {
        simpleCore = {
            type = "Simple";
            dcache = "l1d";
            icache = "l1i";
        };
    };
    // ... cache configuration ...
};

process0 = {
    command = "ls -alh --color tests/";
};

process1 = {
    command = "cat tests/simple.cfg";
};
```

### Architecture of zsim Execution

```mermaid
flowchart LR
    subgraph "zsim Execution Flow"
        Config["Configuration File"] --> Harness["zsim Harness"]
        Harness --> SharedMem["Shared Memory"]
        Harness --> PinProc["PIN Processes"]
        PinProc --> LibZSim["libzsim.so"]
        PinProc --> App["Application"]
        LibZSim --> CoreModels["Core Models"]
        LibZSim --> CacheHier["Cache Hierarchy"]
        LibZSim --> VirtSys["Virtualization System"]
        App -->|"Instrumented"| LibZSim
        App --> |"System Calls"| VirtSys
    end
```

Sources: [tests/simple.cfg:1-44](), [README.md:176-227]()

## 5. Using a Virtual Machine

If you prefer not to modify your host system, you can run zsim in a virtual machine:

1. Copy the provided Vagrantfile to the zsim root directory:
   ```bash
   cp misc/Vagrantfile .
   ```

2. Start and provision the VM:
   ```bash
   vagrant up
   vagrant ssh
   ```

3. Inside the VM, navigate to the shared folder and build zsim:
   ```bash
   cd /vagrant/
   scons -j4
   ```

4. Run zsim simulations as described above.

Note that running zsim in a VM will be significantly slower than on bare metal due to the overhead of virtualization and the importance of fast context switching for zsim's performance.

Sources: [misc/Vagrantfile:1-41](), [README.md:109-134]()

## 6. Troubleshooting

### Common Build Issues

1. **Missing Pin Path**:
   - Error: "ERROR: You need to define the $PINPATH environment variable with Pin's path"
   - Solution: Set the PINPATH environment variable to your Pin installation directory

2. **Incompatible gcc Version**:
   - Error: C++11-related compiler errors
   - Solution: Ensure you're using gcc 4.6 or newer

3. **ABI Compatibility Issues**:
   - Error: Undefined references or segmentation faults when running
   - Solution: When using gcc-5 or newer, the libraries may need to be built with the older ABI. Add `-fabi-version=2 -D_GLIBCXX_USE_CXX11_ABI=0` to your compilation flags.

### Runtime Issues

1. **Shared Memory Errors**:
   - Error: "Failed to attach to shared memory segment"
   - Solution: Increase kernel.shmmax (`sudo sysctl -w kernel.shmmax=1073741824`)

2. **Pin Attachment Failures**:
   - Error: "Failed to attach to process"
   - Solution: Set kernel.yama.ptrace_scope to 0 (`sudo sysctl -w kernel.yama.ptrace_scope=0`)

3. **Deadlocks**:
   - Symptom: Simulation appears to hang
   - Solution: Check application behavior. Consider using the `sim.deadlockDetection` option in your configuration file.

Sources: [README.md:90-107](), [SConstruct:49-52]()

---

# Page: Build System

# Build System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [SConstruct](SConstruct)
- [src/SConscript](src/SConscript)
- [src/virt/syscall_name.cpp.in](src/virt/syscall_name.cpp.in)

</details>



## Overview

The zsim build system uses SCons, a Python-based build automation tool, to manage the compilation process. This page details the build system configuration, dependencies, and options for building zsim. For information about running zsim with configuration files, see [Configuration Files](#8.2).

The build system is designed to produce different build variants (debug, optimized, release) and supports Profile-Guided Optimization (PGO) for performance tuning. It also handles automatic generation of certain source files during the build process.

Sources: [SConstruct:1-5]()

## Build System Architecture

The zsim build system consists of the following key components:

```mermaid
flowchart TD
    subgraph "Root Directory"
        SConstruct["SConstruct"]
        SConstruct -->|"calls"| buildSim["buildSim() function"]
        SConstruct -->|"defines"| BuildOpts["Build Options\n--buildDir, --d, --o, --r, --p"]
        SConstruct -->|"invokes"| SrcSConscript["src/SConscript"]
    end

    subgraph "Source Directory"
        SrcSConscript -->|"compiles"| LibZSim["libzsim.so"]
        SrcSConscript -->|"compiles"| ZSimHarness["zsim executable"]
        SrcSConscript -->|"compiles"| Utils["Utilities\n(dumptrace, sorttrace, fftoggle)"]
        SrcSConscript -->|"generates"| SyscallName["syscall_name.cpp"]
    end

    subgraph "Dependencies"
        PinTool["PIN Tool"]
        LibConfig["libconfig++"]
        HDF5["HDF5"]
        PolarSSL["PolarSSL (optional)"]
        DRAMSim["DRAMSim (optional)"]
    end

    buildSim -->|"requires"| PinTool
    buildSim -->|"requires"| LibConfig
    buildSim -->|"requires"| HDF5
    buildSim -->|"optionally uses"| PolarSSL
    buildSim -->|"optionally uses"| DRAMSim
```

Sources: [SConstruct:7-172](), [src/SConscript:1-50]()

## Build Types

The build system supports three main build types with different optimization levels:

| Build Type | Flag | Compiler Options | Description |
|------------|------|------------------|-------------|
| Debug | `--d` | `-g -O0` | No optimization, includes debug symbols |
| Opt (Default) | `--o` | `-march=core2 -g -O3 -funroll-loops` | Optimized with debug symbols and assertions |
| Release | `--r` | `-march=core2 -O3 -DNASSERT -funroll-loops -fweb` | Fully optimized, no assertions, no debug symbols |

The default architecture target is `core2` to ensure compatibility across different systems, though this can be modified in the `SConstruct` file if needed.

Sources: [SConstruct:183-195]()

## Build Dependencies

### Required Dependencies

1. **PIN Tool**: The Intel PIN binary instrumentation framework
   - Environment variable: `PINPATH`
   - Used for dynamic binary instrumentation
   - Tested with PIN versions 2.9 through 2.14

2. **libconfig++**: Configuration file parsing library
   - Optional environment variable: `LIBCONFIGPATH` (if installed in non-standard location)

3. **HDF5**: Hierarchical Data Format library
   - Optional environment variable: `HDF5PATH` (if installed in non-standard location)
   - Used for statistics collection and output

### Optional Dependencies

1. **PolarSSL**: Cryptography library
   - Environment variable: `POLARSSLPATH`
   - Enabled with `-D_WITH_POLARSSL_=1` when available

2. **DRAMSim**: DRAM simulator
   - Environment variable: `DRAMSIMPATH`
   - Enabled with `-D_WITH_DRAMSIM_=1` when available

Sources: [SConstruct:36-154]()

## Build Process Workflow

```mermaid
flowchart TD
    subgraph "Build Initialization"
        ParseArgs["Parse Command Line Arguments"]
        SetEnv["Setup Environment Variables"]
        DetectDeps["Detect Dependencies"]
    end

    subgraph "Source Compilation"
        CompileCore["Compile Core Components"]
        GenVersion["Generate Version Information"]
        GenSyscall["Generate Syscall Names"]
        CompileLib["Compile libzsim.so"]
        CompileHarness["Compile zsim Harness"]
        CompileUtils["Compile Utilities"]
    end

    subgraph "PGO Build Process"
        GenProfile["Generate Profile\nCompile with -fprofile-generate"]
        RunTraining["Run Training Workloads\nExecute PGO configs"]
        UseProfile["Use Profile\nCompile with -fprofile-use"]
    end

    ParseArgs --> SetEnv
    SetEnv --> DetectDeps
    DetectDeps --> CompileCore
    CompileCore --> GenVersion
    CompileCore --> GenSyscall
    GenVersion --> CompileLib
    GenSyscall --> CompileLib
    CompileLib --> CompileHarness
    CompileLib --> CompileUtils

    ParseArgs -->|"if --p"| GenProfile
    GenProfile --> RunTraining
    RunTraining --> UseProfile
    UseProfile --> CompileLib
```

Sources: [SConstruct:183-231](), [src/SConscript:24-34]()

## Compiler Flags and Configuration

The build system configures the compilation environment with several important flags:

1. **Standard Compiler Flags**:
   - C++11 support: `-std=c++0x`
   - Warning flags: `-Wall -Wno-unknown-pragmas -Wno-deprecated -Wno-unused-function -Wno-catch-value`
   - Binary compatibility: `-fabi-version=2 -D_GLIBCXX_USE_CXX11_ABI=0`

2. **PIN-specific Flags**:
   - `-DBIGARRAY_MULTIPLIER=1 -DUSING_XED -DTARGET_IA32E -DHOST_IA32E -fPIC -DTARGET_LINUX`
   - Thread-safe logging: `-DMT_SAFE_LOG`

3. **Optional Debug Flags** (commented out by default):
   - Trace logging: `-D_LOG_TRACE_=1` 
   - Debug messages: `-DDEBUG=1`

Sources: [SConstruct:49-84]()

## Build Command-Line Options

The build system provides several command-line options to control the build process:

| Option | Description | Default |
|--------|-------------|---------|
| `--buildDir` | Specify base build directory | `build/` |
| `--d` | Enable debug build | False |
| `--o` | Enable optimized build | True (if no other build type specified) |
| `--r` | Enable release build | False |
| `--p` | Enable Profile-Guided Optimization | False |
| `--pgoPhase` | Specify PGO phase (generate/use) | `none` |

Example usage:
```
scons --buildDir=mybuild --d     # Debug build in mybuild/debug
scons --r                        # Release build in build/release
scons --p                        # PGO-optimized build
```

Sources: [SConstruct:176-195]()

## Profile-Guided Optimization

The build system supports Profile-Guided Optimization (PGO) to improve performance by optimizing the code based on actual runtime behavior. The PGO process involves:

1. **Generation Phase**: Compile the code with instrumentation
2. **Training**: Run representative workloads to collect profile data
3. **Use Phase**: Recompile using the collected profile data

When the `--p` option is specified, the build system:
1. Automatically builds an instrumented version
2. Runs all configurations in the `tests/` directory starting with "pgo"
3. Rebuilds using the collected profile data

The PGO build process can also be controlled manually with the `--pgoPhase` option:
- `--pgoPhase=generate-type`: Build an instrumented version
- `--pgoPhase=use-type`: Build using profile data

Sources: [SConstruct:198-228]()

## Build Outputs

The build system produces the following key artifacts:

1. **libzsim.so**: The main simulation library containing the core simulation logic
   - Located in `<buildDir>/<buildType>/libzsim.so`
   - Loaded by the PIN tool at runtime

2. **zsim**: The harness executable
   - Located in `<buildDir>/<buildType>/zsim`
   - Statically linked for portability
   - Launches and controls the simulation

3. **Utility Programs**:
   - `dumptrace`: Utility for dumping memory access traces
   - `sorttrace`: Utility for sorting memory access traces
   - `fftoggle`: Fast-forwarding toggle utility

Sources: [src/SConscript:34-49]()

## Automatically Generated Files

During the build process, some files are automatically generated:

1. **version.h**: Contains build date and version information
   - Generated from Git repository information when available
   - Used to identify specific builds

2. **virt/syscall_name.cpp**: Mapping of system call numbers to names
   - Generated by running `misc/list_syscalls.py`
   - Used for system call virtualization

Sources: [SConstruct:16-23](), [src/SConscript:24-28]()

---

# Page: Configuration Files

# Configuration Files

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/config.cpp](src/config.cpp)
- [src/config.h](src/config.h)
- [tests/het.cfg](tests/het.cfg)
- [tests/simple.cfg](tests/simple.cfg)

</details>



## Purpose and Scope

This document describes the configuration file system in zsim, which is used to define the simulation environment, hardware components, and workloads. The configuration system is implemented as a wrapper around the libconfig library, providing a streamlined interface for defining and accessing simulation parameters. For information about building the simulator, see [Build System](#8.1).

## Configuration System Overview

zsim's configuration system uses a hierarchical format to define simulation parameters. Configuration files are processed during initialization, and the system tracks which settings are used to identify unused or incorrect configurations.

```mermaid
flowchart TD
    subgraph "Configuration System"
        ConfigFile["Configuration File (.cfg)"] --> ConfigClass["Config Class"]
        ConfigClass --> |"Reads"| InputConfig[Input Configuration]
        ConfigClass --> |"Generates"| OutputConfig[Output Configuration]
        ConfigClass --> |"Verifies"| UnusedSettings[Unused Settings]
        
        ConfigClass --> |"Provides To"| Simulator["zsim Simulator"]
    end
    
    subgraph "Configuration Access"
        Simulator --> |"Uses"| CoreConfig["Core Configuration"]
        Simulator --> |"Uses"| CacheConfig["Cache Configuration"]
        Simulator --> |"Uses"| MemConfig["Memory Configuration"]
        Simulator --> |"Uses"| SimParams["Simulation Parameters"]
        Simulator --> |"Uses"| ProcessConfig["Process Configuration"]
    end
```

Sources: [src/config.h:26-104](), [src/config.cpp:26-58]()

## Configuration File Structure

zsim configuration files are organized into hierarchical sections that define the simulation environment. A typical configuration file includes these main sections:

1. **System Configuration (`sys`)**: Defines hardware components (cores, caches, memory)
2. **Simulation Parameters (`sim`)**: Controls simulation behavior
3. **Process Definitions (`process0`, `process1`, etc.)**: Specifies workloads to run

```mermaid
graph TD
    subgraph "zsim Configuration File"
        Root["Configuration Root"]
        
        Root --> Sys["sys: System Definition"]
        Root --> Sim["sim: Simulation Control"]
        Root --> Proc0["process0: First Workload"]
        Root --> Proc1["process1: Additional Workloads..."]
        
        Sys --> Cores["cores: Processor Definition"]
        Sys --> Caches["caches: Memory Hierarchy"]
        Sys --> Mem["mem: Memory Controllers"]
        
        Cores --> CoreTypes["Core Types (OOO, Simple)"]
        Cores --> CoreParams["Core Parameters"]
        
        Caches --> CacheParams["Cache Parameters"]
        Caches --> CacheArrays["array: Cache Arrays"]
        Caches --> CacheHierarchy["children: Cache Connectivity"]
        
        Sim --> SimParams["Simulation Parameters"]
        
        Proc0 --> Command["command: Program to Execute"]
        Proc0 --> ProcParams["Process Parameters"]
    end
```

Sources: [tests/simple.cfg:3-44](), [tests/het.cfg:2-114]()

### System Configuration Section (sys)

The `sys` section defines the hardware components to be simulated:

- **Cores**: CPU core definitions, including type, count, and associated caches
- **Caches**: Memory hierarchy components with properties like size, latency, and replacement policy
- **Memory**: Memory controller specifications

Example from configuration file:

```
sys = {
    cores = {
        simpleCore = {
            type = "Simple";
            dcache = "l1d";
            icache = "l1i";
        };
    };

    lineSize = 64;

    caches = {
        l1d = {
            size = 65536;
        };
        // Additional cache definitions...
    };
};
```

Sources: [tests/simple.cfg:3-27]()

### Simulation Control Section (sim)

The `sim` section controls how the simulation runs:

| Parameter | Description |
|------------|-------------|
| phaseLength | Length of simulation phases in instructions |
| maxTotalInstrs | Maximum number of instructions to simulate |
| schedQuantum | Thread scheduling quantum |
| statsPhaseInterval | Frequency of statistics collection |
| printHierarchy | Whether to print the memory hierarchy |
| procStatsFilter | Regular expression filter for process statistics |

Example:

```
sim = {
    phaseLength = 10000;
    schedQuantum = 50;
    procStatsFilter = "l1.*|l2.*";
};
```

Sources: [tests/simple.cfg:29-34](), [tests/het.cfg:98-104]()

### Process Definition Sections (process0, process1, etc.)

Process sections define the applications to run in the simulation:

| Parameter | Description |
|------------|-------------|
| command | Command to execute |
| startFastForwarded | Whether to start in fast-forward mode |
| ffipoint | Fast-forward instructions point |
| restarts | Number of times to restart the process |
| input | Input redirection for the process |

Example:

```
process0 = {
    command = "ls -alh --color tests/";
};

process1 = {
    command = "cat tests/simple.cfg";
};
```

Sources: [tests/simple.cfg:36-43](), [tests/het.cfg:106-113]()

## Configuration Interface

The `Config` class provides the interface for working with configuration files. It handles reading input files, validating parameters, and generating output configurations.

### Key Config Class Methods

| Method | Description |
|--------|-------------|
| Config(const char* inFile) | Constructor that reads the input configuration file |
| writeAndClose(outFile, strictCheck) | Writes the output configuration and checks for unused settings |
| exists(key) | Checks if a configuration key exists |
| get<T>(key) | Gets a mandatory configuration value |
| get<T>(key, default) | Gets an optional configuration value with a default |
| subgroups(key, groups) | Gets subgroups within a configuration key |

Sources: [src/config.h:45-79](), [src/config.cpp:49-65]()

### Configuration Reading and Writing Process

```mermaid
sequenceDiagram
    participant ZSim as "zsim Harness"
    participant Config as "Config Class"
    participant InFile as "Input Config File"
    participant OutFile as "Output Config File"
    
    ZSim->>Config: Create(inputFilePath)
    Config->>InFile: readFile()
    InFile-->>Config: Configuration Data
    
    loop For each parameter
        ZSim->>Config: get<Type>(key, [default])
        Config->>InFile: lookup(key)
        InFile-->>Config: value or not found
        Config->>Config: Record parameter usage
    end
    
    ZSim->>Config: writeAndClose(outputPath, strictCheck)
    Config->>Config: checkUnusedSettings()
    Config->>OutFile: write complete configuration
    Config-->>ZSim: Unused settings warnings/errors
```

Sources: [src/config.cpp:119-136](), [src/config.cpp:205-233]()

## Configuration Type System

The configuration system supports different data types:

| Type in Code | Type in Config File | Use Case |
|--------------|---------------------|----------|
| uint32_t | Integer | Core counts, cache sizes |
| uint64_t | Integer64 | Maximum instruction counts |
| bool | Boolean | Flags and switches |
| const char* | String | Names, commands |
| double | Float | Frequency values |

Additionally, the configuration system provides parsing functions for:

1. **Masks**: Parse string masks into boolean vectors
2. **Lists**: Parse delimiter-separated lists into vectors

Sources: [src/config.cpp:145-166](), [src/config.cpp:261-366]()

## Configuration Examples

### Simple Single-Core System

The `simple.cfg` example defines a minimal single-core system with a two-level cache hierarchy:

```
// As simple as it gets: 1-core system with 2 short processes
sys = {
    cores = {
        simpleCore = {
            type = "Simple";
            dcache = "l1d";
            icache = "l1i";
        };
    };

    lineSize = 64;

    caches = {
        l1d = { size = 65536; };
        l1i = { size = 32768; };
        l2 = {
            caches = 1;
            size = 2097152;
            children = "l1i|l1d";  // interleave
        };
    };
};

// Simulation and process definitions follow...
```

Sources: [tests/simple.cfg:1-27]()

### Heterogeneous Multi-Core System

The `het.cfg` example defines a heterogeneous system with both out-of-order and simple cores:

```mermaid
graph TD
    subgraph "Heterogeneous System Example"
        Cores["cores"]
        Cores --> Beefy["beefy: 6 OOO Cores"]
        Cores --> Wimpy["wimpy: 10 Simple Cores"]
        
        Caches["caches"]
        Caches --> L1D_Beefy["l1d_beefy: 6 × 32KB"]
        Caches --> L1I_Beefy["l1i_beefy: 6 × 32KB"]
        Caches --> L2_Beefy["l2_beefy: 6 × 256KB"]
        Caches --> L1D_Wimpy["l1d_wimpy: 10 × 8KB"]
        Caches --> L1I_Wimpy["l1i_wimpy: 10 × 16KB"]
        Caches --> L3["l3: 12MB Shared Last-Level Cache"]
        
        Mem["mem: DDR3-1066 Memory Controller"]
        
        L1D_Beefy --> L2_Beefy
        L1I_Beefy --> L2_Beefy
        L2_Beefy --> L3
        L1D_Wimpy --> L3
        L1I_Wimpy --> L3
        L3 --> Mem
    end
```

Sources: [tests/het.cfg:1-95]()

## Advanced Configuration Options

### Cache Configuration

Cache configurations support detailed settings:

| Parameter | Description |
|------------|-------------|
| size | Cache size in bytes |
| latency | Access latency in cycles |
| banks | Number of banks |
| array.type | Array type ("SetAssoc", etc.) |
| array.ways | Associativity |
| array.hash | Hash function for indexing |
| children | Child caches (pipe-separated) |

### Memory Controller Configuration

Memory controllers can be configured with:

```
mem = {
    type = "DDR";
    controllers = 4;
    tech = "DDR3-1066-CL8";
};
```

### Core Configuration

Core configurations vary by type:

- **Simple Core**: Basic in-order core model
- **OOO Core**: Out-of-order core with detailed pipeline model

Sources: [tests/het.cfg:6-19](), [tests/het.cfg:76-95]()

## Configuration Processing

When a configuration file is processed:

1. The `Config` constructor reads the input file
2. As simulation components are initialized, they access their configuration parameters
3. The system tracks which settings are used
4. At the end of initialization, `writeAndClose()` generates the output configuration file
5. Warnings or errors are issued for any unused settings

This strict checking helps identify typos or misconfigurations early.

Sources: [src/config.cpp:49-65](), [src/config.cpp:119-136]()

## Best Practices

1. **Start from examples**: Use existing configuration files as templates
2. **Check output configs**: Examine the output configuration file to verify settings
3. **Heed warnings**: Address warnings about unused settings to ensure configurations are correct
4. **Use comments**: Add comments in configuration files to document non-obvious settings
5. **Validate configurations**: Run simple tests to verify system behavior before long simulations

Sources: [tests/simple.cfg:1-45](), [tests/het.cfg:1-114]()