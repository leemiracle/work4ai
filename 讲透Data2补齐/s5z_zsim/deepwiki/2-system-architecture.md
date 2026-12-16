<!-- source: DeepWiki mcp.deepwiki.com · repo s5z/zsim · page 2 System Architecture · fetched 2026-11-22 -->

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

