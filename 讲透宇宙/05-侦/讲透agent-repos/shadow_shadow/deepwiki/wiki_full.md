# Page: Shadow Simulator Overview

# Shadow Simulator Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [CMakeLists.txt](CMakeLists.txt)
- [docs/shadow_config_overview.md](docs/shadow_config_overview.md)
- [docs/shadow_config_spec.md](docs/shadow_config_spec.md)
- [setup](setup)
- [src/main/build.rs](src/main/build.rs)
- [src/main/core/controller.rs](src/main/core/controller.rs)
- [src/main/core/manager.rs](src/main/core/manager.rs)
- [src/main/core/sim_config.rs](src/main/core/sim_config.rs)
- [src/main/core/worker.rs](src/main/core/worker.rs)
- [src/main/host/host.rs](src/main/host/host.rs)
- [src/main/host/process.c](src/main/host/process.c)
- [src/main/host/process.h](src/main/host/process.h)
- [src/main/host/process.rs](src/main/host/process.rs)
- [src/main/host/syscall/kernel_types.h](src/main/host/syscall/kernel_types.h)
- [src/main/main.c](src/main/main.c)
- [src/main/utility/status_bar.rs](src/main/utility/status_bar.rs)

</details>



## Purpose and Scope

This document provides an introduction to the Shadow discrete-event network simulator, covering its fundamental purpose, architecture, and key capabilities. Shadow is designed to execute real, unmodified applications within a controlled simulation environment that models network behavior and system resources.

For detailed information about specific subsystems, see [Core Simulation Architecture](#2), [System Call Interception](#3), [Network Simulation](#4), and [Build System and Language Integration](#5).

## What is Shadow?

Shadow is a discrete-event network simulator that directly executes real application code, enabling simulation of distributed systems with thousands of network-connected processes in realistic and scalable private network experiments. Unlike traditional network simulators that run application abstractions, or emulators that operate in real-time with limited scalability, Shadow combines the benefits of both approaches.

**Sources:** [README.md:17-47](), [docs/design_2x.md:3-11]()

### Key Characteristics

| Characteristic | Description |
|---|---|
| **Real Application Execution** | Directly executes unmodified, real application code using native Linux processes |
| **Discrete-Event Simulation** | Controls time and operates in simulated timescales for deterministic execution |
| **System Call Interposition** | Co-opts native processes by intercepting system calls at the API level |
| **Private Network Environment** | Constructs isolated, virtual networks with simulated protocols and routing |
| **Deterministic Replication** | Produces identical results across runs with the same inputs and seed |
| **Scalable Architecture** | Supports thousands of virtual hosts using multi-threaded execution |

**Sources:** [README.md:19-47](), [docs/design_2x.md:12-73]()

## High-Level System Architecture

Shadow's architecture consists of several interconnected subsystems that work together to provide application execution within a simulated network environment.

### Overall System Components

```mermaid
graph TB
    subgraph "User_Interface"["User Interface Layer"]
        CONFIG["shadow.yaml<br/>ConfigOptions"]
        SETUP["./setup<br/>Python Build Script"]
        SHADOW_BIN["shadow executable<br/>main()"]
    end
    
    subgraph "Core_Simulation"["Core Simulation Engine"]
        CONTROLLER["Controller<br/>SimController trait"]
        MANAGER["Manager::run()<br/>Orchestration"]
        WORKER["Worker<br/>Thread-local context"]
        WORKERSHARED["WorkerShared<br/>Global simulation state"]
        HOST["Host<br/>Simulated machine"]
        PROCESS["Process<br/>ProcessState enum"]
    end
    
    subgraph "Process_Management"["Process Lifecycle"]
        RUNNABLE["RunnableProcess<br/>Active state"]
        ZOMBIE["ZombieProcess<br/>Exited state"]
        THREAD["Thread<br/>Emulated thread"]
        MANAGED_THREAD["ManagedThread<br/>Native OS thread"]
    end
    
    subgraph "Syscall_Layer"["System Call Interception"]
        SHIM["libshadow_shim.so<br/>LD_PRELOAD library"]
        SYSCALL_HANDLER["SyscallHandler<br/>Dispatcher"]
        MEMORY_MGR["MemoryManager<br/>MemoryMapper/MemoryCopier"]
        SHARED_MEM["HostShmem<br/>ProcessShmem<br/>ThreadShmem"]
    end
    
    subgraph "Network_Layer"["Network Simulation"]
        NETWORK_NS["NetworkNamespace<br/>Interfaces"]
        ROUTER["Router<br/>Packet routing"]
        DESC_TABLE["DescriptorTable<br/>File descriptor map"]
        FILE_TYPES["File enum<br/>Socket/Pipe/EventFd"]
    end
    
    CONFIG --> CONTROLLER
    SETUP --> SHADOW_BIN
    SHADOW_BIN --> MANAGER
    CONTROLLER --> MANAGER
    
    MANAGER --> WORKER
    MANAGER --> WORKERSHARED
    WORKER --> HOST
    HOST --> PROCESS
    
    PROCESS --> RUNNABLE
    PROCESS --> ZOMBIE
    RUNNABLE --> THREAD
    THREAD --> MANAGED_THREAD
    
    MANAGED_THREAD --> SHIM
    SHIM --> SYSCALL_HANDLER
    SHIM --> SHARED_MEM
    SYSCALL_HANDLER --> MEMORY_MGR
    
    HOST --> NETWORK_NS
    NETWORK_NS --> ROUTER
    HOST --> DESC_TABLE
    DESC_TABLE --> FILE_TYPES
```

**Sources:** [src/main/main.c:11-18](), [src/main/core/controller.rs:18-77](), [src/main/core/manager.rs:42-264](), [src/main/core/worker.rs:56-81](), [src/main/host/host.rs:99-196](), [src/main/host/process.rs:139-288]()

### Simulation Component Hierarchy

Shadow's simulation engine is organized hierarchically, with each layer managing different aspects of the virtual execution environment.

```mermaid
graph TB
    subgraph "Simulation_Control"["Simulation Control Layer"]
        CONTROLLER["Controller<br/>Top-level orchestrator"]
        MANAGER["Manager<br/>Worker coordination"]
    end
    
    subgraph "Worker_Layer"["Worker Thread Layer"]
        WORKER1["Worker Thread 1<br/>WorkerThreadID(0)"]
        WORKER2["Worker Thread 2<br/>WorkerThreadID(1)"]
        WORKERN["Worker Thread N<br/>WorkerThreadID(N)"]
        SHARED["WorkerShared<br/>DNS, routing_info,<br/>ip_assignment"]
    end
    
    subgraph "Host_Layer"["Host Layer (Virtual Machines)"]
        HOST1["Host<br/>HostId, HostInfo"]
        HOST2["Host<br/>HostId, HostInfo"]
        HOSTN["Host<br/>HostId, HostInfo"]
        
        EQ["EventQueue<br/>Time-ordered events"]
        NET_NS["NetworkNamespace<br/>Interfaces, routing"]
        FUTEX["FutexTable<br/>Futex management"]
    end
    
    subgraph "Process_Layer"["Process Layer"]
        PROC_ENUM["Process<br/>RefCell&lt;ProcessState&gt;"]
        RUNNABLE["RunnableProcess<br/>Active execution"]
        ZOMBIE["ZombieProcess<br/>Exited state"]
        
        DESC_TABLE["DescriptorTable<br/>BTreeMap&lt;DescriptorHandle&gt;"]
        MEM_MGR["MemoryManager<br/>Memory access"]
        TIMER["Timer<br/>itimer_real"]
    end
    
    subgraph "Thread_Layer"["Thread Layer"]
        THREAD["Thread<br/>ThreadId"]
        MANAGED["ManagedThread<br/>Native Pid"]
        SYSCALL["SyscallHandler<br/>Syscall dispatcher"]
    end
    
    CONTROLLER --> MANAGER
    MANAGER --> WORKER1
    MANAGER --> WORKER2
    MANAGER --> WORKERN
    
    WORKER1 --> SHARED
    WORKER2 --> SHARED
    WORKERN --> SHARED
    
    WORKER1 --> HOST1
    WORKER2 --> HOST2
    WORKERN --> HOSTN
    
    HOST1 --> EQ
    HOST1 --> NET_NS
    HOST1 --> FUTEX
    
    HOST1 --> PROC_ENUM
    PROC_ENUM --> RUNNABLE
    PROC_ENUM --> ZOMBIE
    
    RUNNABLE --> DESC_TABLE
    RUNNABLE --> MEM_MGR
    RUNNABLE --> TIMER
    RUNNABLE --> THREAD
    
    THREAD --> MANAGED
    THREAD --> SYSCALL
```

**Sources:** [src/main/core/controller.rs:18-77](), [src/main/core/manager.rs:266-404](), [src/main/core/worker.rs:56-98](), [src/main/host/host.rs:99-196](), [src/main/host/process.rs:222-288](), [src/main/host/process.rs:818-859]()

### Process Execution and System Call Flow

Shadow executes real applications as native processes, intercepting their system calls to maintain simulation control and determinism.

```mermaid
sequenceDiagram
    participant App as "Application Binary<br/>(native process)"
    participant Seccomp as "seccomp filter<br/>(kernel-level trap)"
    participant Shim as "shim_syscall()<br/>(libshadow_shim.so)"
    participant IPC as "IPC Channel<br/>(ShimEventToShadow)"
    participant Handler as "SyscallHandler<br/>(Shadow process)"
    participant Host as "Host::resume()<br/>(simulation context)"
    participant File as "File enum<br/>(Socket/Pipe/etc)"
    
    App->>Seccomp: "syscall instruction"
    Seccomp->>Shim: "SIGSYS signal"
    
    alt "Handle locally (fast path)"
        Shim->>Shim: "shim_sys_handle_syscall_locally()<br/>(clock_gettime, etc)"
        Shim-->>App: "return result"
    else "Route to Shadow"
        Shim->>IPC: "ShimEventSyscall"
        IPC->>Handler: "syscallhandler_make_syscall()"
        Handler->>Host: "access simulation state"
        Handler->>File: "operate on descriptors"
        File-->>Handler: "SyscallResult"
        Handler-->>IPC: "ShimEventToShim<br/>(SyscallComplete)"
        IPC-->>Shim: "return values"
        Shim-->>App: "resume execution"
    else "Native execution"
        Shim->>Shim: "shim_native_syscallv()<br/>(unintercepted syscalls)"
        Shim-->>App: "return result"
    end
```

**Sources:** [src/main/host/process.rs:290-315](), [src/main/host/host.rs:446-517](), [docs/design_2x.md:23-56]()

## Core Execution Model

### Application Management

Shadow spawns real applications as native Linux processes through `ManagedThread::spawn()` [src/main/host/managed_thread.rs](), which uses standard process creation mechanisms. Applications are co-opted into the simulation through two primary mechanisms:

1. **Dynamic Library Injection**: The `libshadow_shim.so` library is injected via `LD_PRELOAD` environment variable
2. **Shared Memory Communication**: Established using `HostShmem`, `ProcessShmem`, and `ThreadShmem` structures for bidirectional communication

The shim library intercepts system calls through:
- **Function Preloading**: Overrides libc functions (e.g., `clock_gettime`) with simulation-aware implementations
- **seccomp BPF Filtering**: Traps system calls that cannot be preloaded, triggering `SIGSYS` signals handled by the shim

**Process State Management**

Each process exists in one of two states, represented by the `ProcessState` enum:

| State | Type | Description |
|-------|------|-------------|
| `Runnable` | `RunnableProcess` | Process is actively executing with threads, memory manager, and descriptor table |
| `Zombie` | `ZombieProcess` | Process has exited but not yet been reaped by parent |

**Sources:** [src/main/host/process.rs:818-859](), [src/main/host/process.rs:222-288](), [src/main/host/process.rs:691-702](), [docs/design_2x.md:14-46]()

### Memory Management

Shadow's `MemoryManager` provides efficient access to managed process memory through a dual-strategy architecture:

```mermaid
graph LR
    subgraph "Memory Access Strategies"
        MM["MemoryManager<br/>(Box&lt;RefCell&gt;)"]
        MAPPER["MemoryMapper<br/>(fast path)"]
        COPIER["MemoryCopier<br/>(fallback)"]
    end
    
    subgraph "MemoryMapper Internals"
        SHMFILE["ShmFile<br/>(memfd_create)"]
        REGIONS["IntervalMap<br/>(tracked regions)"]
    end
    
    subgraph "API Patterns"
        READ["read()/write()<br/>(copy data)"]
        REF["memory_ref()<br/>(direct access)"]
        STREAM["reader()/writer()<br/>(std::io traits)"]
    end
    
    MM --> MAPPER
    MM --> COPIER
    
    MAPPER --> SHMFILE
    MAPPER --> REGIONS
    
    MM --> READ
    MM --> REF
    MM --> STREAM
    
    REF --> PMR["ProcessMemoryRef<br/>(Deref to &[T])"]
    REF --> PMRM["ProcessMemoryRefMut<br/>(DerefMut to &mut [T])"]
```

The `MemoryMapper` remaps plugin memory pages into a shared `memfd` file accessible from Shadow's address space, enabling zero-copy access. When remapping is unavailable, `MemoryCopier` falls back to `process_vm_readv`/`process_vm_writev` system calls.

**Sources:** [src/main/host/process.rs:268-284](), [src/main/host/memory_manager.rs](), [docs/design_2x.md:74-87]()

### Time and Event Management

Shadow implements deterministic discrete-event simulation through several key abstractions:

| Component | Type | Purpose |
|-----------|------|---------|
| `EmulatedTime` | Opaque timestamp | Simulation clock independent of wall time |
| `SimulationTime` | Duration | Time intervals in the simulation |
| `EventQueue` | `Mutex<BinaryHeap>` | Time-ordered event processing per host |
| `TaskRef` | Closure wrapper | Executable work units scheduled at specific times |

Events are processed in strict temporal order within each worker thread, with synchronization barriers between rounds to maintain causality across hosts. The `Worker::execute()` function [src/main/host/host.rs:749-790]() processes events until the round boundary, applying CPU delays and updating simulation time.

**Sources:** [src/main/host/host.rs:749-790](), [src/main/core/worker.rs:262-277](), [docs/design_2x.md:67-73]()

## Network Simulation Capabilities

Shadow provides comprehensive network simulation including:

### Protocol Support
- **TCP and UDP**: Full transport protocol implementations
- **Socket Management**: Support for IP sockets, Unix sockets, pipes, and timers
- **Packet Processing**: Realistic routing, queuing, and bandwidth enforcement

### Network Topology
- **Graph-based Modeling**: Configurable network graphs using GML format
- **Path Characteristics**: Latency, jitter, packet loss, and bandwidth modeling
- **Routing**: Dijkstra's shortest path algorithm for packet forwarding

**Sources:** [README.md:39-47](), [docs/network_graph_overview.md:17-51](), [docs/design_2x.md:58-65]()

## Build System and Configuration

### Multi-Language Architecture

Shadow integrates Rust and C components through a hybrid build system coordinated by CMake and Cargo:

```mermaid
graph TB
    subgraph "Build_Entry"["Build Entry Points"]
        SETUP["./setup build<br/>(Python wrapper)"]
        CMAKE_ROOT["CMakeLists.txt<br/>(Root configuration)"]
    end
    
    subgraph "CMake_Layer"["CMake Build Layer"]
        CMAKE_SRC["src/CMakeLists.txt"]
        EXTERNAL_RUST["ExternalProject<br/>rust-workspace-project"]
        EXTERNAL_SHIM["ExternalProject<br/>rust-shadow-shim-project"]
    end
    
    subgraph "Rust_Workspace"["Cargo Workspace"]
        CARGO_WS["Cargo.toml<br/>(workspace root)"]
        SHADOW_RS["shadow-rs<br/>(main package)"]
        SHIM["shadow-shim<br/>(cdylib)"]
        SHIM_HELPER["shadow-shim-helper-rs<br/>(staticlib + rlib)"]
        LINUX_API["linux-api<br/>(syscall bindings)"]
        SHMEM["shadow_shmem<br/>(shared memory)"]
    end
    
    subgraph "FFI_Boundary"["FFI Binding Generation"]
        BINDGEN["bindgen<br/>(C → Rust)"]
        CBINDGEN["cbindgen<br/>(Rust → C)"]
        BUILD_COMMON["shadow-build-common<br/>(orchestration)"]
    end
    
    subgraph "Output_Artifacts"["Build Artifacts"]
        SHADOW_BIN["shadow<br/>(executable)"]
        SHIM_SO["libshadow_shim.so<br/>(LD_PRELOAD library)"]
        STATIC_LIBS["libshadow_rs.a<br/>liblogger.a<br/>(static libraries)"]
    end
    
    SETUP --> CMAKE_ROOT
    CMAKE_ROOT --> CMAKE_SRC
    CMAKE_SRC --> EXTERNAL_RUST
    CMAKE_SRC --> EXTERNAL_SHIM
    
    EXTERNAL_RUST --> CARGO_WS
    EXTERNAL_SHIM --> CARGO_WS
    
    CARGO_WS --> SHADOW_RS
    CARGO_WS --> SHIM
    SHADOW_RS --> SHIM_HELPER
    SHADOW_RS --> LINUX_API
    SHADOW_RS --> SHMEM
    SHIM --> SHIM_HELPER
    
    BUILD_COMMON --> BINDGEN
    BUILD_COMMON --> CBINDGEN
    
    SHADOW_RS --> STATIC_LIBS
    SHIM --> SHIM_SO
    CMAKE_SRC --> SHADOW_BIN
    STATIC_LIBS --> SHADOW_BIN
```

The build process uses `ExternalProject` [src/CMakeLists.txt]() to invoke `cargo build` for Rust components, producing static libraries that are linked with remaining C code. FFI bindings are generated automatically through `bindgen` (for importing C types into Rust) and `cbindgen` (for exporting Rust types to C), orchestrated by the `shadow-build-common` crate [src/main/build.rs:1-410]().

**Sources:** [CMakeLists.txt:1-189](), [setup:1-308](), [src/main/build.rs:1-410](), [src/main/main.c:11-18]()

### Configuration System

Shadow uses YAML-based configuration files (typically `shadow.yaml`) that are parsed into the `ConfigOptions` struct and then processed into `SimConfig`:

```mermaid
graph LR
    subgraph "Configuration_Input"["Configuration Input"]
        YAML["shadow.yaml<br/>(user configuration)"]
        CLI["Command-line args<br/>(overrides)"]
    end
    
    subgraph "Parsing_Layer"["Configuration Parsing"]
        CONFIG_OPTS["ConfigOptions<br/>(parsed YAML)"]
        GENERAL["general: {...}"]
        NETWORK["network: {graph: {...}}"]
        HOSTS["hosts: {&lt;hostname&gt;: {...}}"]
        EXPERIMENTAL["experimental: {...}"]
    end
    
    subgraph "Processing_Layer"["Configuration Processing"]
        SIM_CONFIG["SimConfig::new()"]
        GRAPH["NetworkGraph::parse()<br/>(GML parsing)"]
        IP_ASSIGN["assign_ips()<br/>(IpAssignment)"]
        ROUTING["generate_routing_info()<br/>(RoutingInfo)"]
    end
    
    subgraph "Runtime_Structures"["Runtime Structures"]
        HOST_INFO["Vec&lt;HostInfo&gt;<br/>(per-host config)"]
        PROC_INFO["Vec&lt;ProcessInfo&gt;<br/>(per-process config)"]
        IP_MAP["IpAssignment&lt;u32&gt;<br/>(IP to node mapping)"]
        ROUTE_INFO["RoutingInfo&lt;u32&gt;<br/>(path information)"]
    end
    
    YAML --> CONFIG_OPTS
    CLI --> CONFIG_OPTS
    
    CONFIG_OPTS --> GENERAL
    CONFIG_OPTS --> NETWORK
    CONFIG_OPTS --> HOSTS
    CONFIG_OPTS --> EXPERIMENTAL
    
    CONFIG_OPTS --> SIM_CONFIG
    NETWORK --> GRAPH
    HOSTS --> IP_ASSIGN
    GRAPH --> ROUTING
    
    SIM_CONFIG --> HOST_INFO
    SIM_CONFIG --> PROC_INFO
    SIM_CONFIG --> IP_MAP
    SIM_CONFIG --> ROUTE_INFO
```

Key configuration structures:

| Structure | Purpose | Location |
|-----------|---------|----------|
| `ConfigOptions` | Parsed YAML configuration | [src/main/core/configuration]() |
| `SimConfig` | Processed simulation config | [src/main/core/sim_config.rs:28-44]() |
| `HostInfo` | Per-host runtime config | [src/main/core/sim_config.rs:167-186]() |
| `ProcessInfo` | Per-process runtime config | [src/main/core/sim_config.rs:188-197]() |
| `NetworkGraph` | Parsed network topology | [src/main/network/graph.rs]() |

**Sources:** [docs/shadow_config_spec.md:1-119](), [src/main/core/sim_config.rs:28-164](), [docs/shadow_config_overview.md:1-18]()

## System Requirements and Limitations

Shadow implements over 150 system call functions but does not yet fully support all API features. Applications making basic use of supported system calls typically work without modification, while those using complex features may require adjustments.

The simulator is particularly well-suited for large-scale Tor network simulations and other distributed systems research, providing a balance between simulation control and application realism.

**Sources:** [README.md:65-76](), [docs/design_2x.md:108-121]()

---

# Page: Core Simulation Architecture

# Core Simulation Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [docs/shadow_config_spec.md](docs/shadow_config_spec.md)
- [src/main/build.rs](src/main/build.rs)
- [src/main/core/controller.rs](src/main/core/controller.rs)
- [src/main/core/manager.rs](src/main/core/manager.rs)
- [src/main/core/sim_config.rs](src/main/core/sim_config.rs)
- [src/main/core/work/event_queue.rs](src/main/core/work/event_queue.rs)
- [src/main/core/work/mod.rs](src/main/core/work/mod.rs)
- [src/main/core/worker.h](src/main/core/worker.h)
- [src/main/core/worker.rs](src/main/core/worker.rs)
- [src/main/host/host.rs](src/main/host/host.rs)
- [src/main/host/process.c](src/main/host/process.c)
- [src/main/host/process.h](src/main/host/process.h)
- [src/main/host/process.rs](src/main/host/process.rs)
- [src/main/utility/status_bar.rs](src/main/utility/status_bar.rs)

</details>



## Purpose and Scope

This document describes Shadow's core simulation execution architecture, focusing on the hierarchical control flow from the top-level `Controller` down through `Manager`, `Worker` threads, `Host` instances, and finally to the `Process` and `Thread` abstractions. It covers how the simulation executes in discrete time rounds, how events are scheduled and processed, and how multiple hosts are distributed across worker threads for parallel execution.

For details on process and thread management, see [Process, Host, and Worker Management](#2.1). For event scheduling specifics, see [Event Scheduling and Time Management](#2.3). For configuration processing, see [Configuration and Initialization](#2.4).

## Architectural Overview

Shadow's simulation architecture is organized as a hierarchy of execution contexts, from the single `Controller` at the top down to individual `Thread` instances at the bottom.

### Simulation Hierarchy

```mermaid
graph TB
    Controller["Controller<br/>(src/main/core/controller.rs)<br/>Top-level orchestrator"]
    Manager["Manager<br/>(src/main/core/manager.rs)<br/>Initializes and runs simulation"]
    Scheduler["Scheduler<br/>(ThreadPerHost or ThreadPerCore)<br/>Assigns hosts to workers"]
    
    Controller -->|"creates and runs"| Manager
    Manager -->|"creates"| Scheduler
    
    WorkerShared["WorkerShared<br/>(static global in worker.rs)<br/>DNS, routing, event queues"]
    Manager -->|"initializes"| WorkerShared
    
    W1["Worker Thread 1<br/>Thread-local context"]
    W2["Worker Thread 2<br/>Thread-local context"]
    WN["Worker Thread N<br/>Thread-local context"]
    
    Scheduler -->|"spawns"| W1
    Scheduler -->|"spawns"| W2
    Scheduler -->|"spawns"| WN
    
    H1["Host 1<br/>(Box&lt;Host&gt;)<br/>EventQueue, processes"]
    H2["Host 2<br/>(Box&lt;Host&gt;)<br/>EventQueue, processes"]
    HN["Host N<br/>(Box&lt;Host&gt;)<br/>EventQueue, processes"]
    
    W1 -->|"executes"| H1
    W2 -->|"executes"| H2
    WN -->|"executes"| HN
    
    P1["Process<br/>(RunnableProcess or ZombieProcess)"]
    P2["Process"]
    
    H1 --> P1
    H1 --> P2
    
    T1["Thread<br/>(wraps ManagedThread)"]
    T2["Thread"]
    
    P1 --> T1
    P1 --> T2
    
    style Controller fill:#f9f9f9
    style Manager fill:#f9f9f9
    style WorkerShared fill:#e8e8e8
    style W1 fill:#f0f0f0
    style H1 fill:#e8f4f8
    style P1 fill:#fff5e8
    style T1 fill:#ffe8f5
```

**Sources:** [src/main/core/controller.rs:18-113](), [src/main/core/manager.rs:42-264](), [src/main/core/worker.rs:46-82](), [src/main/host/host.rs:99-196](), [src/main/host/process.rs:874-878]()

## Controller: Top-Level Orchestration

The `Controller` is the top-level orchestrator for a Shadow simulation. It is created with a `SimConfig` and `ConfigOptions`, and its `run()` method drives the entire simulation to completion.

The `Controller` implements the `SimController` trait, which defines the interface for round-based coordination:

```mermaid
graph LR
    Controller["Controller::run()"]
    Manager["Manager::new()"]
    ManagerRun["Manager::run()"]
    Round["Execute round"]
    FinishedRound["manager_finished_current_round()"]
    NextWindow["Calculate next time window"]
    
    Controller -->|"1. creates"| Manager
    Controller -->|"2. calls"| ManagerRun
    ManagerRun -->|"3. loop"| Round
    Round -->|"4. after all workers finish"| FinishedRound
    FinishedRound -->|"5. returns"| NextWindow
    NextWindow -->|"6. if not done"| Round
```

The `manager_finished_current_round()` method calculates the next execution window based on the current runahead value:

- `new_start`: The minimum next event time across all hosts
- `new_end`: `new_start + runahead`, capped at the simulation end time
- Returns `Some((new_start, new_end))` if `new_start < new_end`, otherwise `None` to end the simulation

**Sources:** [src/main/core/controller.rs:18-113](), [src/main/core/controller.rs:80-113]()

## Manager: Initialization and Round Execution

The `Manager` handles simulation initialization and coordinates the execution of simulation rounds. It is created by the `Controller` and runs on the main thread.

### Manager Responsibilities

**Initialization Phase** ([src/main/core/manager.rs:63-264]()):

1. **CPU frequency detection**: Detects native TSC frequency for rdtsc emulation
2. **Preload library setup**: Collects paths for `LD_PRELOAD` (shim, libc, openssl libraries)
3. **Directory creation**: Creates data directory and host subdirectories
4. **Network graph loading**: Loads and parses the network topology graph
5. **Host construction**: Builds `Host` instances with assigned IPs and bandwidths
6. **DNS initialization**: Registers all hosts in the global DNS system
7. **Worker state setup**: Initializes the global `WORKER_SHARED` state
8. **Scheduler creation**: Creates either `ThreadPerHostSched` or `ThreadPerCoreSched`

**Execution Phase** ([src/main/core/manager.rs:424-576]()):

The `Manager::run()` method executes the main simulation loop:

```mermaid
graph TB
    Start["Start simulation"]
    InitRound["Initialize round<br/>window_start, window_end"]
    Schedule["scheduler.run_with_hosts()"]
    WorkerLoop["Each worker executes<br/>assigned hosts"]
    HostExecute["host.execute(window_end)"]
    Barrier["All workers wait at barrier"]
    MinEventTime["Collect min_next_event_time<br/>from all workers"]
    Controller["controller.manager_finished_current_round()"]
    NextWindow{"Continue?"}
    End["End simulation"]
    
    Start --> InitRound
    InitRound --> Schedule
    Schedule --> WorkerLoop
    WorkerLoop --> HostExecute
    HostExecute --> Barrier
    Barrier --> MinEventTime
    MinEventTime --> Controller
    Controller --> NextWindow
    NextWindow -->|"Some((start, end))"| InitRound
    NextWindow -->|"None"| End
```

The round-based execution ensures:
- **Causality preservation**: No host can process events beyond the current window end time
- **Synchronization**: All hosts must finish a round before the next begins
- **Runahead calculation**: The window size adapts based on network latency

**Sources:** [src/main/core/manager.rs:63-264](), [src/main/core/manager.rs:424-576]()

## Worker Thread Execution Model

Each worker thread has its own `Worker` context, stored in a thread-local variable. The `Worker` provides access to the currently-active `Host`, `Process`, and `Thread`, as well as simulation timing information.

### Worker Structure

```mermaid
graph TB
    subgraph "Thread-Local Storage"
        Worker["Worker<br/>(RefCell in thread_local)"]
        WorkerId["worker_id: WorkerThreadID"]
        SharedRef["shared: AtomicRef&lt;'static, WorkerShared&gt;"]
        ActiveHost["active_host: RefCell&lt;Option&lt;Box&lt;Host&gt;&gt;&gt;"]
        ActiveProcess["active_process: RefCell&lt;Option&lt;RootedRc&lt;Process&gt;&gt;&gt;"]
        ActiveThread["active_thread: RefCell&lt;Option&lt;RootedRc&lt;Thread&gt;&gt;&gt;"]
        Clock["clock: RefCell&lt;Clock&gt;<br/>now: Option&lt;EmulatedTime&gt;<br/>barrier: Option&lt;EmulatedTime&gt;"]
        
        Worker --> WorkerId
        Worker --> SharedRef
        Worker --> ActiveHost
        Worker --> ActiveProcess
        Worker --> ActiveThread
        Worker --> Clock
    end
    
    subgraph "Global Static State"
        WorkerSharedGlobal["WORKER_SHARED<br/>(AtomicRefCell&lt;Option&lt;WorkerShared&gt;&gt;)"]
        DNS["dns: Dns"]
        Routing["routing_info: RoutingInfo"]
        IPAssign["ip_assignment: IpAssignment"]
        Queues["event_queues: HashMap&lt;HostId, EventQueue&gt;"]
        Runahead["runahead: Runahead"]
        
        WorkerSharedGlobal --> DNS
        WorkerSharedGlobal --> Routing
        WorkerSharedGlobal --> IPAssign
        WorkerSharedGlobal --> Queues
        WorkerSharedGlobal --> Runahead
    end
    
    SharedRef -.->|"references"| WorkerSharedGlobal
```

### Worker Execution Flow

When a worker thread processes a host:

1. **Set active host**: `Worker::set_active_host(host)` stores the `Host` in thread-local storage
2. **Execute host**: `host.execute(window_end)` processes events until the window end time
3. **Clear active host**: `Worker::take_active_host()` removes the `Host` from thread-local storage

The active host/process/thread can be accessed from anywhere in the simulation code via static methods like `Worker::with_active_host()`, enabling components deep in the call stack to access simulation context without explicit parameter passing.

**Sources:** [src/main/core/worker.rs:56-100](), [src/main/core/worker.rs:182-213](), [src/main/core/manager.rs:461-517]()

## Host Execution and Event Processing

Each `Host` represents a simulated machine with its own event queue, network interfaces, and processes. The host's `execute()` method processes events in time order until the specified end time.

### Host Event Loop

```mermaid
graph TB
    Execute["host.execute(until)"]
    Lock["lock event_queue"]
    CheckTime{"next_event_time < until?"}
    Pop["event_queue.pop()"]
    CPUDelay{"cpu.delay() > 0?"}
    Reschedule["Reschedule event<br/>at time + cpu_delay"]
    SetTime["Worker::set_current_time(event.time())"]
    EventType{"event.data()"}
    PacketEvent["EventData::Packet<br/>router.route_incoming_packet()"]
    LocalEvent["EventData::Local<br/>task.execute(host)"]
    ClearTime["Worker::clear_current_time()"]
    NextLoop["Continue loop"]
    Done["Return"]
    
    Execute --> Lock
    Lock --> CheckTime
    CheckTime -->|"No"| Done
    CheckTime -->|"Yes"| Pop
    Pop --> CPUDelay
    CPUDelay -->|"Yes"| Reschedule
    Reschedule --> NextLoop
    CPUDelay -->|"No"| SetTime
    SetTime --> EventType
    EventType -->|"Packet"| PacketEvent
    EventType -->|"Local"| LocalEvent
    PacketEvent --> ClearTime
    LocalEvent --> ClearTime
    ClearTime --> NextLoop
    NextLoop --> Lock
```

The `execute()` method implements several key behaviors:

1. **Event ordering**: Events are popped from `EventQueue` (a `BinaryHeap`) in time order
2. **CPU delay modeling**: Events can be delayed by simulated CPU usage ([src/main/host/host.rs:760-774]())
3. **Time advancement**: The simulation clock (`Worker::current_time`) advances to each event's time
4. **Event dispatch**: Packet events go to the router; local events execute their task callbacks

**Sources:** [src/main/host/host.rs:749-790](), [src/main/core/work/event_queue.rs:1-106]()

## Process and Thread Execution

A `Host` contains multiple `Process` instances, each representing an emulated Linux process. Each `Process` contains one or more `Thread` instances.

### Process States

The `Process` type uses interior mutability to allow state transitions:

```mermaid
graph LR
    Process["Process<br/>(state: RefCell&lt;ProcessState&gt;)"]
    Runnable["ProcessState::Runnable<br/>(RunnableProcess)"]
    Zombie["ProcessState::Zombie<br/>(ZombieProcess)"]
    
    Process -->|"initial state"| Runnable
    Runnable -->|"process exits"| Zombie
    
    subgraph "RunnableProcess Contents"
        Threads["threads: BTreeMap&lt;ThreadId, Thread&gt;"]
        MemMgr["memory_manager: MemoryManager"]
        DescTable["descriptor_table: DescriptorTable"]
        ShmemBlock["shim_shared_mem_block: ProcessShmem"]
    end
    
    Runnable --> Threads
    Runnable --> MemMgr
    Runnable --> DescTable
    Runnable --> ShmemBlock
    
    subgraph "ZombieProcess Contents"
        ExitStatus["exit_status: ExitStatus"]
        Common["common: Common<br/>(pid, parent_pid, etc)"]
    end
    
    Zombie --> ExitStatus
    Zombie --> Common
```

### Thread Execution Flow

The `Host::resume()` method is called to run a specific thread:

1. **Fetch process**: Look up the `Process` by process ID
2. **Set active process**: Store process in `Worker` thread-local
3. **Call process.resume()**: The process resumes the specified thread
4. **Thread execution**: The thread runs via its `ManagedThread` wrapper
5. **Check exit**: If the thread exits and it was the last thread, transition to `ZombieProcess`
6. **Cleanup**: Clear active process from `Worker`

When a process becomes a zombie, it notifies its parent by sending a signal and triggering child event listeners.

**Sources:** [src/main/host/host.rs:446-517](), [src/main/host/process.rs:814-871](), [src/main/host/process.rs:691-702]()

## Event Scheduling and Time Management

Shadow uses a discrete-event simulation model where events are scheduled at specific emulated times and processed in chronological order.

### EventQueue Implementation

The `EventQueue` uses Rust's `BinaryHeap` to maintain events in time order:

```mermaid
graph TB
    EQ["EventQueue"]
    Heap["queue: BinaryHeap&lt;Reverse&lt;PanickingOrd&lt;Event&gt;&gt;&gt;"]
    LastTime["last_popped_event_time: EmulatedTime"]
    
    EQ --> Heap
    EQ --> LastTime
    
    Push["push(event)"]
    Pop["pop() → Option&lt;Event&gt;"]
    NextTime["next_event_time() → Option&lt;EmulatedTime&gt;"]
    
    Push -->|"inserts into"| Heap
    Pop -->|"removes minimum from"| Heap
    NextTime -->|"peeks at"| Heap
    
    Invariant1["Invariant: Events must be pushed<br/>with time >= last_popped_event_time"]
    Invariant2["Invariant: Popped events must have<br/>time >= last_popped_event_time"]
    
    Push -.->|"enforces"| Invariant1
    Pop -.->|"enforces"| Invariant2
```

The `EventQueue` enforces strict time ordering: it panics if an event is pushed or popped with a time earlier than the last popped event. This ensures time never moves backward within a host.

### Event Types

Events come in two types ([src/main/core/work/event.rs](), inferred):

1. **Packet Events**: Represent network packets arriving at a host's router
2. **Local Events**: Represent scheduled tasks (callbacks) to be executed on a host

**Sources:** [src/main/core/work/event_queue.rs:1-106](), [src/main/host/host.rs:690-709]()

## Parallel Execution and Synchronization

Shadow executes multiple hosts in parallel across worker threads while maintaining causality and determinism.

### Scheduling Strategies

The `Manager` supports two scheduling strategies ([src/main/core/manager.rs:402-421]()):

```mermaid
graph TB
    Scheduler["Scheduler enum"]
    TPH["ThreadPerHost<br/>Each worker executes one host<br/>at a time, switching between hosts"]
    TPC["ThreadPerCore<br/>Each worker can execute multiple<br/>hosts, dynamically scheduled"]
    
    Scheduler -->|"variant"| TPH
    Scheduler -->|"variant"| TPC
    
    TPHStorage["Requires thread-local storage<br/>SCHED_HOST_STORAGE"]
    TPCQueue["Uses work-stealing queue<br/>for load balancing"]
    
    TPH --> TPHStorage
    TPC --> TPCQueue
```

Both strategies ensure:
- Each host is only executed by one worker at a time
- Hosts don't interfere with each other's memory
- All workers synchronize at round boundaries

### Runahead and Round Windows

The simulation uses "runahead" to determine how far ahead in simulation time each round can progress:

- **Minimum latency**: The smallest network latency in the graph
- **Runahead value**: Initially set to minimum latency, can adapt dynamically
- **Round window**: `[window_start, window_end)` where `window_end = window_start + runahead`

This ensures that even if hosts process events at different rates, no host can violate causality by processing an event that depends on a packet not yet sent by another host.

**Sources:** [src/main/core/manager.rs:402-421](), [src/main/core/controller.rs:88-111](), [src/main/core/worker.rs:494-510]()

## Time Representation and Advancement

Shadow uses several time-related types to track different aspects of simulation time:

### Time Types

| Type | Purpose | Example Usage |
|------|---------|---------------|
| `EmulatedTime` | Absolute simulated time since epoch | Current simulation time, event times |
| `SimulationTime` | Relative time duration | Network latency, time deltas, runahead |
| `Duration` | Rust standard duration | Config file values, real-time intervals |

Time advancement follows this flow:

1. **Event time**: Each event has an `EmulatedTime` representing when it should execute
2. **Worker clock**: `Worker::set_current_time(event.time())` sets the current simulation time
3. **Host clock**: The host's shared memory (`HostShmem::sim_time`) is updated with the current time
4. **CPU time**: CPU delays can cause events to be rescheduled at a later time
5. **Round boundary**: At the end of a round, the next round starts at the minimum next event time

**Sources:** [src/main/host/host.rs:777-778](), [src/main/core/worker.rs:279-289](), [src/main/core/controller.rs:95-108]()

## Configuration Flow

The simulation configuration flows from YAML input through several processing stages:

```mermaid
graph LR
    YAML["shadow.yaml<br/>(user input)"]
    ConfigOptions["ConfigOptions<br/>(parsed config)"]
    SimConfig["SimConfig<br/>(processed config)"]
    ManagerConfig["ManagerConfig<br/>(runtime config)"]
    HostParams["HostParameters<br/>(per-host config)"]
    
    YAML -->|"serde_yaml"| ConfigOptions
    ConfigOptions -->|"SimConfig::new()"| SimConfig
    SimConfig -->|"split"| ManagerConfig
    ManagerConfig -->|"Manager::build_host()"| HostParams
    
    NetworkGraph["Network graph<br/>loading & parsing"]
    IPAssign["IP assignment<br/>to hosts & nodes"]
    Routing["Routing info<br/>calculation"]
    
    ConfigOptions --> NetworkGraph
    NetworkGraph --> IPAssign
    IPAssign --> Routing
    Routing --> SimConfig
```

The configuration processing involves:

1. **YAML parsing**: Configuration options are deserialized from YAML
2. **Graph processing**: Network graph is loaded, parsed, and validated
3. **IP assignment**: Hosts are assigned IP addresses based on graph topology
4. **Routing calculation**: Shortest paths between nodes are computed
5. **Host building**: Each host's parameters are assembled from multiple sources
6. **Manager initialization**: Runtime configuration is prepared for the Manager

**Sources:** [src/main/core/sim_config.rs:29-165](), [src/main/core/manager.rs:265-343]()

---

# Page: Process, Host, and Worker Management

# Process, Host, and Worker Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [docs/shadow_config_spec.md](docs/shadow_config_spec.md)
- [src/main/build.rs](src/main/build.rs)
- [src/main/core/controller.rs](src/main/core/controller.rs)
- [src/main/core/manager.rs](src/main/core/manager.rs)
- [src/main/core/sim_config.rs](src/main/core/sim_config.rs)
- [src/main/core/worker.rs](src/main/core/worker.rs)
- [src/main/host/host.rs](src/main/host/host.rs)
- [src/main/host/process.c](src/main/host/process.c)
- [src/main/host/process.h](src/main/host/process.h)
- [src/main/host/process.rs](src/main/host/process.rs)
- [src/main/utility/status_bar.rs](src/main/utility/status_bar.rs)

</details>



This document details the core execution abstractions in Shadow: `Process`, `Host`, and `Worker`. It explains how simulated Linux processes are represented, how they are organized into simulated machines (Hosts), and how these hosts are distributed across native worker threads for parallel execution. For information about thread management within processes, see page 2.2. For event scheduling mechanics, see page 2.3.

## Overview

Shadow's execution architecture follows a four-level hierarchy:

```mermaid
graph TD
    Manager["Manager<br/>Top-level orchestrator"]
    Worker1["Worker 1<br/>Thread-local context"]
    Worker2["Worker 2<br/>Thread-local context"]
    WorkerN["Worker N<br/>Thread-local context"]
    
    Manager --> Worker1
    Manager --> Worker2
    Manager --> WorkerN
    
    Host1["Host 1<br/>Simulated machine"]
    Host2["Host 2<br/>Simulated machine"]
    HostM["Host M<br/>Simulated machine"]
    
    Worker1 --> Host1
    Worker2 --> Host2
    WorkerN --> HostM
    
    Process1["Process 1<br/>RunnableProcess"]
    Process2["Process 2<br/>RunnableProcess"]
    ProcessZ["Process Z<br/>ZombieProcess"]
    
    Host1 --> Process1
    Host1 --> Process2
    Host1 --> ProcessZ
    
    Thread1["Thread 1"]
    Thread2["Thread 2"]
    
    Process1 --> Thread1
    Process1 --> Thread2
```

**Sources:** [src/main/core/manager.rs:42-61](), [src/main/core/worker.rs:56-81](), [src/main/host/host.rs:99-195](), [src/main/host/process.rs:873-878]()

The `Manager` creates and coordinates multiple `Worker` threads (typically one per physical CPU core). Each `Worker` executes one or more `Host` objects, which represent simulated Linux machines. Each `Host` contains multiple `Process` objects representing simulated processes, and each process contains multiple threads.

## Process Abstraction

### ProcessId and Common State

Processes are identified by a `ProcessId`, which is a newtype wrapper around `u32`:

```rust
pub struct ProcessId(u32);
```

The special `ProcessId::INIT` (value 1) represents Shadow itself, analogous to the init process in Linux. Processes spawned directly by Shadow have this as their parent PID.

All process states share a `Common` structure containing immutable or rarely-changing fields:

| Field | Type | Description |
|-------|------|-------------|
| `id` | `ProcessId` | The process's unique identifier |
| `host_id` | `HostId` | ID of the host running this process |
| `parent_pid` | `Cell<ProcessId>` | Parent process ID (can change if parent dies) |
| `group_id` | `Cell<ProcessId>` | Process group ID |
| `session_id` | `Cell<ProcessId>` | Session ID |
| `exit_signal` | `Option<Signal>` | Signal to send to parent on death |
| `name` | `CString` | Unique name for this process instance |
| `plugin_name` | `CString` | Original executable name from config |
| `working_dir` | `CString` | Absolute path to working directory |

**Sources:** [src/main/host/process.rs:58-167](), [src/main/host/process.rs:169-220]()

### ProcessState Enum

Processes exist in one of two states, represented by the `ProcessState` enum:

```mermaid
stateDiagram-v2
    [*] --> Runnable: spawn()
    Runnable --> Zombie: exit/signal
    Zombie --> [*]: reap_by_parent() or<br/>becomes_orphan()
    
    note right of Runnable
        RunnableProcess
        - Has threads
        - Can execute
        - Has memory manager
    end note
    
    note right of Zombie
        ZombieProcess
        - No threads
        - Cannot execute
        - Retains exit status
    end note
```

**Sources:** [src/main/host/process.rs:814-859]()

### RunnableProcess Structure

A `RunnableProcess` represents an active, potentially executing process. Key fields include:

| Field | Type | Description |
|-------|------|-------------|
| `common` | `Common` | Shared metadata |
| `shim_shared_mem_block` | `ShMemBlock<ProcessShmem>` | Shared memory with shim library |
| `strace_logging` | `Option<Arc<StraceLogging>>` | Strace log configuration |
| `native_pid` | `Pid` | Native OS PID of the managed process |
| `threads` | `RefCell<BTreeMap<ThreadId, RootedRc<RootedRefCell<Thread>>>>` | Map of thread IDs to thread objects |
| `memory_manager` | `Box<RefCell<MemoryManager>>` | Manages access to process memory |
| `itimer_real` | `RefCell<Timer>` | ITIMER_REAL timer implementation |
| `child_process_event_listeners` | `RefCell<StateEventSource>` | Notifies waiters when child exits |

**Sources:** [src/main/host/process.rs:222-288]()

The memory manager is boxed and placed after unsafe borrow tracking fields to ensure correct drop order.

### ZombieProcess Structure

When a process exits, it transitions to `ZombieProcess`:

```rust
pub struct ZombieProcess {
    common: Common,
    exit_status: ExitStatus,
}
```

The `ExitStatus` enum captures how the process terminated:

```rust
pub enum ExitStatus {
    Normal(i32),           // Exit code from exit()
    Signaled(Signal),      // Killed by signal
    StoppedByShadow,       // Simulation ended
}
```

Zombie processes remain in the host's process table until reaped by their parent via `waitpid()` or until they become orphans (parent dies or explicitly ignores the exit signal).

**Sources:** [src/main/host/process.rs:691-811]()

### Process Spawning

Process creation occurs through `Process::spawn()`:

```mermaid
sequenceDiagram
    participant Host
    participant Process
    participant ManagedThread
    participant Shim
    
    Host->>Process: spawn(plugin_path, args, envv)
    Process->>Process: allocate ProcessShmem
    Process->>Process: create DescriptorTable
    Process->>Process: create MemoryManager
    Process->>ManagedThread: ManagedThread::spawn()
    ManagedThread->>Shim: exec with LD_PRELOAD
    Shim-->>ManagedThread: StartReq
    ManagedThread-->>Process: native_pid
    Process->>Host: add to process table
    Host->>Host: schedule_task to resume
```

**Sources:** [src/main/host/process.rs:944-1041](), [src/main/host/host.rs:363-427]()

The spawn process:
1. Allocates shared memory (`ProcessShmem`) for IPC with the shim
2. Creates per-process resources (descriptor table, memory manager, timers)
3. Spawns a native thread via `ManagedThread::spawn()` which exec's the plugin with the shim preloaded
4. Waits for the shim to send a `StartReq` event
5. Adds the process to the host's process table
6. Schedules a task to resume execution

### Process Forking

Processes can fork via the `clone()` syscall. The `RunnableProcess::new_forked_process()` method creates a child:

```rust
pub fn new_forked_process(
    &self,
    host: &Host,
    flags: CloneFlags,
    exit_signal: Option<Signal>,
    new_thread_group_leader: RootedRc<RootedRefCell<Thread>>,
) -> RootedRc<RootedRefCell<Process>>
```

The child process:
- Inherits most parent state (strace logging, shimlog file, working directory)
- Gets a new `ProcessId` derived from the thread group leader's `ThreadId`
- Shares the strace log file with the parent (entries contain thread IDs)
- Optionally inherits the parent's parent (if `CLONE_PARENT` is set)
- Always inherits process group and session IDs
- Does **not** inherit timers (per `fork(2)` semantics)

**Sources:** [src/main/host/process.rs:580-671]()

### Process Exit and Reaping

Process exit flow:

```mermaid
graph TD
    ThreadExit["Last thread exits<br/>(Thread::handle_process_exit)"]
    ToZombie["Transition to ZombieProcess<br/>(Process::handle_exit)"]
    NotifyParent["Send exit signal to parent<br/>(ZombieProcess::notify_parent_of_exit)"]
    CheckReaper["Check for reaper<br/>(ZombieProcess::reaper)"]
    
    ThreadExit --> ToZombie
    ToZombie --> NotifyParent
    NotifyParent --> CheckReaper
    
    HasReaper{Has reaper?}
    CheckReaper --> HasReaper
    
    HasReaper -->|Yes| StayInTable["Remain in process table<br/>Wait for waitpid()"]
    HasReaper -->|No| RemoveFromTable["Remove from process table<br/>(Host::resume cleanup)"]
```

**Sources:** [src/main/host/process.rs:1043-1191](), [src/main/host/process.rs:698-777](), [src/main/host/host.rs:446-517]()

A process has a reaper (stays in the table) if:
1. Parent PID is not `ProcessId::INIT`, AND
2. Parent exists, AND  
3. Parent hasn't explicitly ignored the exit signal (e.g., set `SIGCHLD` to `SIG_IGN`)

Orphaned zombies are immediately removed from the process table during the `Host::resume()` cleanup phase.

## Host Abstraction

### Host Structure

A `Host` represents a simulated Linux machine. Key components:

| Field | Type | Description |
|-------|------|-------------|
| `info` | `OnceCell<Arc<HostInfo>>` | Immutable host information (ID, name, IP) |
| `root` | `Root` | Root for rooted reference counting |
| `event_queue` | `Arc<Mutex<EventQueue>>` | Time-ordered event queue |
| `router` | `RefCell<Router>` | Upstream network router |
| `relay_inet_out/in` | `Arc<Relay>` | Network packet relays |
| `futex_table` | `RefCell<FutexTable>` | Futex objects by physical address |
| `cpu` | `RefCell<Cpu>` | CPU emulation and latency tracking |
| `net_ns` | `NetworkNamespace` | Network interfaces (inet, localhost) |
| `processes` | `RefCell<BTreeMap<ProcessId, RootedRc<RootedRefCell<Process>>>>` | Process table |
| `shim_shmem` | `UnsafeCell<ShMemBlock<HostShmem>>` | Shared memory with shim |
| `shim_shmem_lock` | `RefCell<Option<...>>` | Cached lock for shim shared memory |

**Sources:** [src/main/host/host.rs:99-195]()

### HostInfo and HostParameters

Configuration flows through two structures:

**`HostInfo`** (from configuration processing):
```rust
pub struct HostInfo {
    pub name: String,
    pub processes: Vec<ProcessInfo>,
    pub seed: u64,
    pub network_node_id: u32,
    pub bandwidth_down_bits: Option<u64>,
    pub bandwidth_up_bits: Option<u64>,
    pub ip_addr: Option<std::net::IpAddr>,
    pub log_level: Option<LogLevel>,
    pub pcap_config: Option<PcapConfig>,
    // ... socket buffer sizes, etc
}
```

**`HostParameters`** (runtime parameters):
```rust
pub struct HostParameters {
    pub id: HostId,
    pub hostname: CString,
    pub ip_addr: libc::in_addr_t,
    pub cpu_frequency: u64,
    pub cpu_threshold: Option<SimulationTime>,
    pub requested_bw_down_bits: u64,
    pub requested_bw_up_bits: u64,
    pub strace_logging_options: Option<FmtOptions>,
    // ... many more runtime configuration options
}
```

**Sources:** [src/main/core/sim_config.rs:167-186](), [src/main/host/host.rs:53-84]()

### Host Lifecycle

Host creation and execution:

```mermaid
sequenceDiagram
    participant Manager
    participant Host
    participant EventQueue
    participant Process
    
    Manager->>Host: new(params, ...)
    Host->>Host: initialize NetworkNamespace
    Host->>Host: initialize Router/Relays
    Host->>Host: allocate HostShmem
    
    Manager->>Host: add_application(...)
    Host->>EventQueue: schedule_task(spawn process)
    
    loop Each simulation round
        Manager->>Host: execute(until_time)
        Host->>EventQueue: pop events
        Host->>Process: resume(pid, tid)
        Process-->>Host: may exit
        Host->>Host: reap zombies if orphaned
    end
    
    Manager->>Host: free_all_applications()
    Host->>Process: stop() all processes
    Manager->>Host: shutdown()
```

**Sources:** [src/main/host/host.rs:210-344](), [src/main/host/host.rs:363-427](), [src/main/host/host.rs:749-790]()

The `Host::execute()` method processes events until the specified time, handling:
- Packet arrival events
- Local task execution events  
- CPU delay rescheduling

## Worker Threading Model

### Worker Structure

Each worker thread has a thread-local `Worker` context:

```rust
pub struct Worker {
    worker_id: WorkerThreadID,
    shared: AtomicRef<'static, WorkerShared>,
    
    active_host: RefCell<Option<Box<Host>>>,
    active_process: RefCell<Option<RootedRc<RootedRefCell<Process>>>>,
    active_thread: RefCell<Option<RootedRc<RootedRefCell<Thread>>>>,
    
    clock: RefCell<Clock>,
    min_latency_cache: Cell<Option<SimulationTime>>,
    sim_stats: LocalSimStats,
    next_event_time: Cell<Option<EmulatedTime>>,
}
```

**Sources:** [src/main/core/worker.rs:56-81]()

Thread-local storage pattern:
```rust
thread_local! {
    static WORKER: once_cell::unsync::OnceCell<RefCell<Worker>> = 
        const { once_cell::unsync::OnceCell::new() };
}
```

Workers access their context via `Worker::with(|w| ...)` which returns `None` if called from a non-worker thread.

### WorkerShared State

Global state shared across all workers:

```rust
pub struct WorkerShared {
    pub ip_assignment: IpAssignment<u32>,
    pub routing_info: RoutingInfo<u32>,
    pub host_bandwidths: HashMap<std::net::IpAddr, Bandwidth>,
    pub dns: Dns,
    pub num_plugin_errors: AtomicU32,
    pub runahead: Runahead,
    pub child_pid_watcher: ChildPidWatcher,
    pub event_queues: HashMap<HostId, Arc<Mutex<EventQueue>>>,
    pub bootstrap_end_time: EmulatedTime,
    pub sim_end_time: EmulatedTime,
}
```

**Sources:** [src/main/core/worker.rs:493-510]()

Stored in a global static:
```rust
pub static WORKER_SHARED: AtomicRefCell<Option<WorkerShared>> = 
    AtomicRefCell::new(None);
```

This allows workers to access shared routing information, DNS, and push packets to other hosts' event queues without acquiring locks on the host objects.

### Active Context Tracking

Workers maintain stack-like context during execution:

```mermaid
graph LR
    SetHost["Worker::set_active_host(host)"]
    SetProcess["Worker::set_active_process(proc)"]
    SetThread["Worker::set_active_thread(thread)"]
    Execute["Execute syscall/event"]
    ClearThread["Worker::clear_active_thread()"]
    ClearProcess["Worker::clear_active_process()"]
    ClearHost["Worker::take_active_host()"]
    
    SetHost --> SetProcess
    SetProcess --> SetThread
    SetThread --> Execute
    Execute --> ClearThread
    ClearThread --> ClearProcess
    ClearProcess --> ClearHost
```

**Sources:** [src/main/core/worker.rs:182-234]()

This allows code deep in the call stack (e.g., syscall handlers, logging) to access context via:
- `Worker::with_active_host(|h| ...)`
- `Worker::with_active_process(|p| ...)`  
- `Worker::with_active_thread(|t| ...)`

## Manager and Scheduling

### Manager Role

The `Manager` is the top-level orchestrator:

```rust
pub struct Manager<'a> {
    manager_config: Option<ManagerConfig>,
    controller: &'a Controller<'a>,
    config: &'a ConfigOptions,
    // ... configuration and system state
}
```

The manager:
1. Initializes shared state (`WorkerShared`)
2. Creates and shuffles hosts
3. Instantiates a `Scheduler` (thread-per-host or thread-per-core)
4. Executes simulation rounds until completion
5. Collects statistics from workers

**Sources:** [src/main/core/manager.rs:42-264]()

### Scheduler Types

Two scheduler implementations distribute hosts to workers:

**Thread-Per-Host Scheduler:**
```rust
Scheduler::ThreadPerHost(ThreadPerHostSched::new(
    &cpus,
    &SCHED_HOST_STORAGE,  // Thread-local storage
    hosts,
))
```
- Assigns one host per worker thread
- Best for simulations with many hosts
- Each thread manages a single host's full execution

**Thread-Per-Core Scheduler:**
```rust
Scheduler::ThreadPerCore(ThreadPerCoreSched::new(
    &cpus,
    hosts,
    use_worker_spinning,
))
```
- Dynamically assigns hosts to worker threads
- Uses work-stealing for load balancing
- Better for simulations with fewer hosts than cores

**Sources:** [src/main/core/manager.rs:402-421]()

### Round-Based Execution

The manager runs the simulation in discrete rounds:

```mermaid
graph TD
    Start["Manager::run()"]
    InitWorkers["Initialize workers<br/>(Worker::new_for_this_thread)"]
    BuildHosts["Build hosts from config"]
    CreateScheduler["Create scheduler"]
    
    Start --> InitWorkers
    InitWorkers --> BuildHosts
    BuildHosts --> CreateScheduler
    
    RoundStart["Round start"]
    CreateScheduler --> RoundStart
    
    SetBarrier["Set round end time<br/>(Worker::set_round_end_time)"]
    RoundStart --> SetBarrier
    
    ParallelExec["Parallel host execution<br/>(scheduler.run)"]
    SetBarrier --> ParallelExec
    
    WorkerLoop["Each worker:<br/>Host::execute(until_time)"]
    ParallelExec --> WorkerLoop
    
    SyncPoint["Synchronization point<br/>(barrier.wait)"]
    WorkerLoop --> SyncPoint
    
    CalcRunahead["Calculate next runahead<br/>(Controller::manager_finished_current_round)"]
    SyncPoint --> CalcRunahead
    
    CheckEnd{Simulation<br/>complete?}
    CalcRunahead --> CheckEnd
    
    CheckEnd -->|No| RoundStart
    CheckEnd -->|Yes| Cleanup["Cleanup and exit"]
```

**Sources:** [src/main/core/manager.rs:266-556](), [src/main/core/controller.rs:86-113]()

Each round:
1. Workers execute hosts until `window_end` time
2. Synchronize at a barrier
3. Manager calculates next runahead window based on minimum next event time
4. Repeat until simulation end time

### CPU Pinning

When `use_cpu_pinning` is enabled, each worker is pinned to a specific physical CPU core:

```c
// Called during worker creation for each worker
int cpu_id = affinity_getGoodWorkerAffinity();
```

This reduces cache thrashing and improves performance for CPU-bound simulations.

**Sources:** [src/main/core/manager.rs:348-372]()

## Process Memory Access

The `MemoryManager` provides Shadow with access to managed process memory. Key operations on `RunnableProcess`:

```rust
impl RunnableProcess {
    pub fn memory_borrow(&self) -> impl Deref<Target = MemoryManager> + '_;
    pub fn memory_borrow_mut(&self) -> impl DerefMut<Target = MemoryManager> + '_;
    
    // Legacy C API support - marked for removal
    pub fn free_unsafe_borrows_flush(&self) -> Result<(), Errno>;
    pub fn free_unsafe_borrows_noflush(&self);
}
```

The memory manager is documented in detail in page 2.2.

**Sources:** [src/main/host/process.rs:354-386]()

## Thread Management

Each `RunnableProcess` maintains a map of threads:

```rust
threads: RefCell<BTreeMap<ThreadId, RootedRc<RootedRefCell<Thread>>>>
```

Key operations:

| Method | Description |
|--------|-------------|
| `add_thread()` | Add a new thread and schedule it to run |
| `thread_borrow()` | Get reference to specific thread by ID |
| `first_live_thread_borrow()` | Get reference to any live thread (for memory manager) |
| `reap_thread()` | Remove thread after exit, handle `clear_child_tid` |

**Sources:** [src/main/host/process.rs:318-439]()

The thread group leader's TID equals the process ID:

```rust
pub fn thread_group_leader_id(&self) -> ThreadId {
    ThreadId::from(self.id())
}
```

This relationship is enforced during process creation.

## Signal Delivery

Processes handle signal delivery through shared memory and interrupt mechanisms:

```rust
pub fn signal(&self, host: &Host, current_thread: Option<&Thread>, siginfo_t: &siginfo_t)
```

Signal delivery logic:
1. Check signal handler disposition (ignore, default, handler)
2. Add signal to process's pending signal set in shared memory
3. If current thread belongs to this process and hasn't blocked the signal, deliver synchronously
4. Otherwise, call `interrupt_with_signal()` to wake a thread blocked on a syscall

**Sources:** [src/main/host/process.rs:502-562]()

The `interrupt_with_signal()` method finds a thread that hasn't blocked the signal and wakes its syscall condition, allowing the signal to be delivered when the syscall returns.

## Shared Memory with Shim

Each `RunnableProcess` has a shared memory block (`ProcessShmem`) accessible from both Shadow and the shim:

```rust
shim_shared_mem_block: ShMemBlock<'static, ProcessShmem>
```

The `ProcessShmem` structure (defined in `shadow-shim-helper-rs`) contains:
- Signal actions for each signal number
- Pending process-directed signals
- Standard signal info structures

Hosts also have `HostShmem` containing per-host configuration (simulation time, TSC frequency, latency settings).

**Sources:** [src/main/host/process.rs:234-236](), [src/main/host/host.rs:176-189]()

---

# Page: Thread and Memory Management

# Thread and Memory Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/lib/shadow-shim-helper-rs/src/syscall_types.rs](src/lib/shadow-shim-helper-rs/src/syscall_types.rs)
- [src/main/host/context.rs](src/main/host/context.rs)
- [src/main/host/memory_manager/memory_copier.rs](src/main/host/memory_manager/memory_copier.rs)
- [src/main/host/memory_manager/memory_mapper.rs](src/main/host/memory_manager/memory_mapper.rs)
- [src/main/host/memory_manager/mod.rs](src/main/host/memory_manager/mod.rs)
- [src/main/host/syscall/formatter.rs](src/main/host/syscall/formatter.rs)
- [src/main/host/syscall/handler/uio.rs](src/main/host/syscall/handler/uio.rs)
- [src/main/host/syscall/io.rs](src/main/host/syscall/io.rs)
- [src/main/host/syscall/type_formatting.rs](src/main/host/syscall/type_formatting.rs)
- [src/main/host/thread.rs](src/main/host/thread.rs)

</details>



This document covers Shadow's thread lifecycle management and memory access systems that enable the simulator to safely interact with plugin process memory. This includes the `Thread` abstraction for emulated Linux threads, the `MemoryManager` for accessing plugin memory, and the shared memory allocator for cross-process data sharing.

For information about process and host management, see [Process, Host, and Worker Management](#2.1). For system call interception mechanisms, see [System Call Interception](#3).

## Thread Lifecycle and Management

Shadow's `Thread` struct represents an emulated Linux thread within a simulated process. Each thread manages its own execution state, syscall handling, and descriptor table access.

### Thread Structure and Components

```mermaid
graph TD
    Thread["Thread"] --> ThreadId["ThreadId"]
    Thread --> HostId["HostId"] 
    Thread --> ProcessId["ProcessId"]
    Thread --> ManagedThread["ManagedThread"]
    Thread --> SyscallHandler["SyscallHandler"]
    Thread --> DescriptorTable["DescriptorTable"]
    Thread --> SharedMemory["ThreadShmem"]
    Thread --> TidAddress["tid_address: ForeignPtr<pid_t>"]
    Thread --> SyscallCondition["SyscallCondition"]
    
    ManagedThread --> NativeThread["Native OS Thread"]
    SyscallHandler --> MemoryManager["MemoryManager Access"]
    DescriptorTable --> FileDescriptors["File Descriptors"]
    SharedMemory --> SignalHandling["Signal State"]
    SyscallCondition --> BlockingState["Thread Blocking"]
```

The core thread components include:

- **ManagedThread**: Wraps the native OS thread that executes plugin code
- **SyscallHandler**: Processes intercepted system calls from the plugin
- **DescriptorTable**: Manages file descriptors (potentially shared with other threads/processes)
- **ThreadShmem**: Shared memory block containing thread-specific state
- **SyscallCondition**: Tracks blocking conditions when threads wait on resources

Sources: [src/main/host/thread.rs:45-67]()

### Thread Execution and State Management

Threads transition between running and blocked states based on system call execution:

```mermaid
stateDiagram-v2
    [*] --> Running
    Running --> Blocked: syscall blocks on resource
    Blocked --> Running: resource becomes available
    Running --> ExitedThread: thread exit
    Running --> ExitedProcess: process exit
    ExitedThread --> [*]
    ExitedProcess --> [*]
    
    state Running {
        [*] --> ExecutingPlugin
        ExecutingPlugin --> HandlingSyscall: syscall intercepted
        HandlingSyscall --> ExecutingPlugin: syscall completed
    }
    
    state Blocked {
        [*] --> WaitingOnCondition
        WaitingOnCondition --> CheckingCondition: condition triggered
        CheckingCondition --> WaitingOnCondition: condition not met
    }
```

The `ResumeResult` enum captures these state transitions when a thread resumes execution:

- `Blocked`: Thread is waiting on a syscall condition
- `ExitedThread(i32)`: Thread has exited with a return code  
- `ExitedProcess`: The entire process has exited

Sources: [src/main/host/thread.rs:31-41](), [src/main/host/thread.rs:471-508]()

### Memory Management Operations

Threads provide native syscall execution for memory management operations:

```mermaid
graph LR
    ThreadAPI["Thread Memory API"] --> NativeMmap["native_mmap()"]
    ThreadAPI --> NativeMunmap["native_munmap()"]
    ThreadAPI --> NativeMremap["native_mremap()"]
    ThreadAPI --> NativeMprotect["native_mprotect()"]
    ThreadAPI --> NativeBrk["native_brk()"]
    ThreadAPI --> MallocForeignPtr["malloc_foreign_ptr()"]
    ThreadAPI --> FreeForeignPtr["free_foreign_ptr()"]
    
    NativeMmap --> PluginMmap["mmap() in plugin process"]
    MallocForeignPtr --> PluginMmap
    NativeMunmap --> PluginMunmap["munmap() in plugin process"]
    FreeForeignPtr --> PluginMunmap
```

These operations execute actual memory management syscalls within the plugin process's address space, allowing Shadow to allocate memory that the plugin can access.

Sources: [src/main/host/thread.rs:277-434]()

## Memory Management Architecture

Shadow's memory management system provides safe access to plugin process memory through the `MemoryManager` abstraction, which employs two complementary strategies for efficiency and robustness.

### MemoryManager Components

```mermaid
graph TD
    MemoryManager["MemoryManager"] --> MemoryCopier["MemoryCopier"]
    MemoryManager --> MemoryMapper["MemoryMapper (Optional)"]
    MemoryManager --> ProcessPid["Native PID"]
    
    MemoryCopier --> ProcessVmReadv["process_vm_readv()"]
    MemoryCopier --> ProcessVmWritev["process_vm_writev()"]
    
    MemoryMapper --> SharedMemFile["Shared Memory File"]
    MemoryMapper --> RemappedRegions["Remapped Memory Regions"]
    MemoryMapper --> IntervalMap["IntervalMap<Region>"]
    
    SharedMemFile --> PluginMapping["Plugin Process Mapping"]
    SharedMemFile --> ShadowMapping["Shadow Process Mapping"]
    
    RemappedRegions --> HeapRegion["Heap Region"]
    RemappedRegions --> StackRegion["Stack Region"]
    RemappedRegions --> AnonymousRegions["Anonymous Regions"]
```

The `MemoryManager` uses two access strategies:

1. **MemoryCopier**: Robust but slower, uses `process_vm_readv`/`process_vm_writev` syscalls
2. **MemoryMapper**: Fast direct access via shared memory file remapping

Sources: [src/main/host/memory_manager/mod.rs:291-306]()

### Memory Access Abstractions

Shadow provides several abstractions for accessing plugin memory safely:

| Type | Purpose | Lifetime | Safety |
|------|---------|----------|---------|
| `ForeignPtr<T>` | Pointer to plugin memory | No lifetime | Type-safe but not dereferenceable |
| `ForeignArrayPtr<T>` | Array pointer with length | No lifetime | Bounds-checked access |
| `ProcessMemoryRef<T>` | Immutable reference | Tied to MemoryManager | Rust borrowing rules |
| `ProcessMemoryRefMut<T>` | Mutable reference | Tied to MemoryManager | Exclusive access, must flush |

```mermaid
graph LR
    ForeignPtr["ForeignPtr&lt;T&gt;"] --> ProcessMemoryRef["ProcessMemoryRef&lt;T&gt;"]
    ForeignArrayPtr["ForeignArrayPtr&lt;T&gt;"] --> ProcessMemoryRef
    ProcessMemoryRef --> ReadAccess["Read-only access"]
    
    ForeignArrayPtr --> ProcessMemoryRefMut["ProcessMemoryRefMut&lt;T&gt;"]
    ProcessMemoryRefMut --> WriteAccess["Mutable access"]
    ProcessMemoryRefMut --> FlushRequired["Must call flush() or noflush()"]
```

The `ProcessMemoryRefMut` type enforces proper cleanup - it will panic if dropped without calling `flush()` or `noflush()`, ensuring data integrity.

Sources: [src/main/host/memory_manager/mod.rs:115-271](), [src/lib/shadow-shim-helper-rs/src/syscall_types.rs:24-123]()

### Memory Mapping Strategy

The `MemoryMapper` provides efficient access by remapping plugin memory regions into a shared memory file:

```mermaid
sequenceDiagram
    participant MM as MemoryManager
    participant SM as SharedMemFile  
    participant Plugin as Plugin Process
    participant Shadow as Shadow Process
    
    MM->>SM: Create shared memory file
    MM->>Plugin: Read /proc/PID/maps
    MM->>SM: Allocate space for heap/stack
    MM->>Plugin: Copy existing data to shared file
    MM->>Plugin: Remap regions to shared file
    MM->>Shadow: Map shared file regions
    
    Note over Plugin,Shadow: Direct memory access via shared mapping
    
    MM->>SM: Handle mmap/munmap/mremap syscalls
    MM->>Plugin: Update plugin mappings
    MM->>Shadow: Update shadow mappings
```

This strategy enables direct memory access without syscall overhead, but requires careful tracking of memory region changes through mmap-related syscalls.

Sources: [src/main/host/memory_manager/memory_mapper.rs:382-436]()

## Shared Memory System

Shadow uses a sophisticated shared memory allocator to enable safe data sharing between the main simulator process and managed plugin processes.

### Shared Memory Allocator Architecture

```mermaid
graph TD
    ShmemAPI["Shared Memory API"] --> Shmalloc["shmalloc()"]
    ShmemAPI --> Shfree["shfree()"]
    ShmemAPI --> Shdeserialize["shdeserialize()"]
    
    Shmalloc --> SharedMemAllocator["SharedMemAllocator"]
    SharedMemAllocator --> FreelistAllocator["FreelistAllocator"]
    FreelistAllocator --> SharedChunks["Shared Memory Chunks"]
    
    SharedChunks --> ShmFile1["/dev/shm/shadow_shmemfile_*"]
    SharedChunks --> ShmFile2["/dev/shm/shadow_shmemfile_*"]
    SharedChunks --> ShmFileN["..."]
    
    Shmalloc --> ShMemBlock["ShMemBlock&lt;T&gt;"]
    ShMemBlock --> Serialize["serialize()"]
    Serialize --> ShMemBlockSerialized["ShMemBlockSerialized"]
    
    Shdeserialize --> ShMemBlockAlias["ShMemBlockAlias&lt;T&gt;"]
    
    ShMemBlockSerialized --> StringRep["String representation"]
    StringRep --> CrossProcess["Cross-process transfer"]
```

The allocator provides three key functions:

1. **`shmalloc<T>(val: T)`**: Allocates shared memory block containing `val`
2. **`shfree<T>(block)`**: Deallocates a shared memory block
3. **`shdeserialize<T>(serialized)`**: Converts serialized block back to accessible reference

Sources: [src/lib/shmem/src/allocator.rs:31-61]()

### Cross-Process Data Sharing Workflow

```mermaid
sequenceDiagram
    participant Main as Main Shadow Process
    participant Child as Child Plugin Process
    participant ShmFile as Shared Memory File
    
    Main->>ShmFile: shmalloc(data) - allocate block
    Main->>Main: block.serialize() - get serialized form
    Main->>Main: serialized.to_string() - convert to string
    Main->>Child: Pass string via IPC
    
    Child->>Child: ShMemBlockSerialized::from_str()
    Child->>ShmFile: shdeserialize() - access data
    Child->>Child: Dereference shared data
    
    Note over Main,Child: Both processes can access same memory
    
    Main->>ShmFile: Modify data (if Sync)
    Child->>Child: See modifications immediately
```

The shared memory blocks are `VirtualAddressSpaceIndependent`, meaning they can be safely transferred between processes with different address space layouts.

Sources: [src/lib/shmem/src/allocator.rs:212-261]()

### Memory Safety and Synchronization

The shared memory system enforces several safety constraints:

- **Type Safety**: All shared types must implement `Sync + VirtualAddressSpaceIndependent`
- **Pointer Stability**: Data pointers remain stable even when `ShMemBlock` is moved
- **Atomic Operations**: Thread-safe access for concurrent modifications
- **Cleanup**: Automatic cleanup via `SharedMemAllocatorDropGuard`

```mermaid
graph LR
    SharedData["Shared Data Requirements"] --> SyncTrait["Sync trait"]
    SharedData --> VASITrait["VirtualAddressSpaceIndependent"]
    SharedData --> PodTrait["Pod trait (for serialization)"]
    
    SafetyMechanisms["Safety Mechanisms"] --> StablePointers["Stable data pointers"]
    SafetyMechanisms --> AtomicAccess["Atomic operations"]
    SafetyMechanisms --> AutoCleanup["Automatic cleanup"]
    
    SyncTrait --> ThreadSafe["Thread-safe access"]
    VASITrait --> CrossProcess["Cross-process transfer"]
    StablePointers --> NoMovement["Data doesn't move on block move"]
```

Sources: [src/lib/shmem/src/allocator.rs:129-153](), [src/lib/shmem/src/allocator.rs:481-507]()

---

# Page: Event Scheduling and Time Management

# Event Scheduling and Time Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [docs/shadow_config_spec.md](docs/shadow_config_spec.md)
- [src/main/build.rs](src/main/build.rs)
- [src/main/core/controller.rs](src/main/core/controller.rs)
- [src/main/core/manager.rs](src/main/core/manager.rs)
- [src/main/core/sim_config.rs](src/main/core/sim_config.rs)
- [src/main/core/work/event_queue.rs](src/main/core/work/event_queue.rs)
- [src/main/core/work/mod.rs](src/main/core/work/mod.rs)
- [src/main/core/worker.h](src/main/core/worker.h)
- [src/main/core/worker.rs](src/main/core/worker.rs)
- [src/main/host/host.rs](src/main/host/host.rs)
- [src/main/host/process.c](src/main/host/process.c)
- [src/main/host/process.h](src/main/host/process.h)
- [src/main/host/process.rs](src/main/host/process.rs)
- [src/main/utility/status_bar.rs](src/main/utility/status_bar.rs)

</details>



This document covers Shadow's event-driven simulation engine, including time representation, event scheduling, task execution, and timer functionality. This system ensures deterministic simulation execution by managing the order and timing of all events in the simulation.

For information about how events are processed by Worker threads and Hosts, see [Process, Host, and Worker Management](#2.1). For details about system call interception that generates events, see [System Call Interception](#3).

## Time Representation

Shadow uses two primary time types to represent different aspects of simulation time:

### SimulationTime and EmulatedTime

```mermaid
graph TD
    subgraph "Time Types"
        ST["SimulationTime<br/>Duration/Interval<br/>(u64 nanoseconds)"]
        ET["EmulatedTime<br/>Absolute Time Point<br/>(u64 nanoseconds since epoch)"]
    end
    
    subgraph "Key Constants"
        SS["SIMULATION_START<br/>Jan 1, 2000 00:00:00 UTC"]
        UE["UNIX_EPOCH<br/>Jan 1, 1970 00:00:00 UTC"]
    end
    
    subgraph "Operations"
        ADD["EmulatedTime + SimulationTime<br/>→ EmulatedTime"]
        SUB["EmulatedTime - EmulatedTime<br/>→ SimulationTime"]
        DUR["duration_since()"]
    end
    
    ET --> SS
    ET --> UE
    ST --> ADD
    ET --> ADD
    ET --> SUB
    ET --> DUR
```

`SimulationTime` represents durations and intervals, while `EmulatedTime` represents absolute points in time. The simulation starts at January 1, 2000, providing applications with a realistic recent timestamp while maintaining deterministic behavior.

Sources: [src/lib/shadow-shim-helper-rs/src/simulation_time.rs:18-531](), [src/lib/shadow-shim-helper-rs/src/emulated_time.rs:14-301]()

## Event System Architecture

The core of Shadow's scheduling system revolves around discrete events that are processed in strict time order:

### Event Types and Structure

```mermaid
graph TD
    subgraph "Event Structure"
        E["Event"]
        T["time: EmulatedTime"]
        D["data: EventData"]
        M["magic: Magic&lt;Self&gt;"]
    end
    
    subgraph "EventData Types"
        PED["PacketEventData<br/>- packet: PacketRc<br/>- src_host_id: HostId<br/>- src_host_event_id: u64"]
        LED["LocalEventData<br/>- task: TaskRef<br/>- event_id: u64"]
    end
    
    subgraph "Event Ordering"
        O1["1. By time (EmulatedTime)"]
        O2["2. Packet events before Local events"]
        O3["3. By host ID and event ID"]
    end
    
    E --> T
    E --> D
    E --> M
    D --> PED
    D --> LED
    
    E --> O1
    PED --> O2
    LED --> O2
    PED --> O3
    LED --> O3
```

Events are strictly ordered to ensure deterministic execution. Packet events (network traffic) are processed before local events (timers, localhost communication) when they occur at the same simulation time.

Sources: [src/main/core/work/event.rs:9-185]()

### EventQueue Implementation

```mermaid
graph LR
    subgraph "EventQueue"
        BH["BinaryHeap&lt;Reverse&lt;PanickingOrd&lt;Event&gt;&gt;&gt;"]
        LPT["last_popped_event_time: EmulatedTime"]
    end
    
    subgraph "Operations"
        PUSH["push(event)<br/>- Validates time order<br/>- Ensures determinism"]
        POP["pop() → Option&lt;Event&gt;<br/>- Returns earliest event<br/>- Updates last_popped_time"]
        PEEK["next_event_time()<br/>→ Option&lt;EmulatedTime&gt;"]
    end
    
    BH --> PUSH
    BH --> POP
    BH --> PEEK
    LPT --> PUSH
    LPT --> POP
```

The `EventQueue` uses a binary heap to maintain events in time order. The `PanickingOrd` wrapper ensures that events that cannot be compared (which would break determinism) cause the simulation to panic rather than proceeding non-deterministically.

Sources: [src/main/core/work/event_queue.rs:8-106]()

## Round-Based Execution Model

Shadow executes the simulation in discrete rounds, where each round represents a window of emulated time during which hosts can execute events:

### Simulation Round Structure

```mermaid
graph TB
    subgraph "Round N"
        RS["Round Start<br/>window_start = min_next_event_time"]
        RE["Round End<br/>window_end = window_start + runahead"]
        
        RS --> RE
    end
    
    subgraph "Host Execution"
        H1["Host::execute(until)"]
        EQ["EventQueue::next_event_time()"]
        POP["EventQueue::pop()"]
        EXEC["Execute Event"]
        
        H1 --> EQ
        EQ -->|"time < until"| POP
        POP --> EXEC
        EXEC --> EQ
        EQ -->|"time >= until"| H1
    end
    
    subgraph "Round Completion"
        MIN["Collect min_next_event_time<br/>from all hosts"]
        CTRL["Controller::manager_finished_current_round()"]
        NEXT["Calculate next round window"]
        
        MIN --> CTRL
        CTRL --> NEXT
    end
    
    RS --> H1
    H1 --> MIN
    NEXT --> RS
```

Each round begins with a `window_start` time and ends at `window_end` time. Hosts execute all events with times in this window before the round completes. The round boundaries are calculated based on the minimum next event time across all hosts and the runahead value.

Sources: [src/main/host/host.rs:749-790](), [src/main/core/controller.rs:87-112]()

### Round Window Calculation

The Controller determines the bounds of each simulation round:

```mermaid
graph TD
    subgraph "Round Window Calculation"
        MNE["min_next_event_time<br/>(earliest event across all hosts)"]
        RA["runahead<br/>(max time hosts can advance)"]
        END["sim_end_time<br/>(simulation stop time)"]
        
        WS["window_start = min_next_event_time"]
        WE["window_end = min(window_start + runahead, sim_end_time)"]
        
        MNE --> WS
        WS --> WE
        RA --> WE
        END --> WE
    end
    
    subgraph "Worker Context"
        SET["Worker::set_round_end_time(window_end)"]
        GET["Worker::round_end_time()"]
        MAX["Worker::max_event_runahead_time(host)"]
        
        WE --> SET
        SET --> GET
        GET --> MAX
    end
```

The window prevents hosts from running too far ahead of each other, which is necessary to maintain causality when events (like network packets) can affect other hosts.

Sources: [src/main/core/controller.rs:87-112](), [src/main/core/worker.rs:262-277]()

## Runahead and Causality Management

The runahead value determines how far ahead hosts can execute within a round, balancing parallelism with causality constraints:

### Runahead Calculation

```mermaid
graph TB
    subgraph "Runahead Components"
        SL["smallest_latency<br/>(minimum network latency)"]
        ULL["update_lowest_used_latency()<br/>(tracks actual latencies)"]
        MINR["min_runahead_config<br/>(user-configured minimum)"]
    end
    
    subgraph "Runahead Struct"
        DYN["use_dynamic: bool"]
        CURR["current_value: AtomicSimulationTime"]
        MIN["min_value: SimulationTime"]
        LATCH["latched_min_latency: AtomicSimulationTime"]
    end
    
    subgraph "Update Logic"
        SEND["Worker::send_packet()<br/>extracts latency from routing_info"]
        UPDATE["Worker::update_lowest_used_latency(latency)"]
        GET["Runahead::get() → SimulationTime"]
        
        SEND --> UPDATE
        UPDATE --> LATCH
        LATCH --> GET
    end
    
    SL --> MIN
    MINR --> MIN
    ULL --> LATCH
    DYN --> GET
```

When dynamic runahead is enabled, Shadow tracks the minimum latency actually used during packet sends and adjusts the runahead accordingly. This allows better parallelism when hosts primarily communicate over high-latency paths.

Sources: [src/main/core/worker.rs:289-302](), [src/main/core/worker.rs:324-397](), [src/main/core/manager.rs:280-390]()

### Causality Preservation

```mermaid
sequenceDiagram
    participant H1 as "Host A"
    participant W as "Worker"
    participant EQ as "EventQueue (Host B)"
    participant H2 as "Host B"
    
    Note over H1,H2: Round N: [window_start, window_end]
    
    H1->>W: send_packet(packet, dst=Host B)
    W->>W: delay = routing_info.latency(A, B)
    W->>W: deliver_time = current_time + delay
    
    alt deliver_time < window_end
        W->>W: deliver_time = window_end<br/>(defer to next round)
    end
    
    W->>EQ: push Event at deliver_time
    W->>W: update_next_event_time(deliver_time)
    
    Note over H1,H2: Round N ends, Round N+1 begins
    Note over H2: window_start <= deliver_time < window_end
    
    EQ->>H2: pop() returns packet event
    H2->>H2: Process packet at deliver_time
```

When a packet would arrive during the current round, Shadow defers it to the next round to ensure the receiving host processes events in the correct order relative to other hosts.

Sources: [src/main/core/worker.rs:324-397]()

## Timers and Delayed Events

Shadow provides timer functionality for scheduling recurring and one-shot events. Timers are used internally for features like `ITIMER_REAL` and can schedule events at specific future times.

### Timer Operations

Timers maintain an expiration count and can be armed for either one-shot or periodic operation:

```mermaid
graph LR
    subgraph "Timer"
        T["Timer<br/>next_expire_time<br/>expire_interval<br/>expiration_count"]
    end
    
    subgraph "Operations"
        ARM["arm(host, time, interval)"]
        DISARM["disarm()"]
        EXPIRE["timer_expire()"]
    end
    
    subgraph "Scheduling"
        SCHED["schedule_new_expire_event()"]
        TASK["Host::schedule_task_at_emulated_time()"]
    end
    
    ARM --> SCHED
    SCHED --> TASK
    TASK --> EXPIRE
    EXPIRE -->|"interval.is_some()"| SCHED
    DISARM --> T
```

When a timer expires, it increments its expiration count and executes a callback. Periodic timers automatically reschedule themselves for the next interval.

Sources: [src/main/host/timer.rs:13-270]()

## Deterministic Event Processing

Shadow ensures deterministic simulation execution through careful event ordering and validation:

### Event Ordering Guarantees

| Priority | Event Type | Ordering Criteria |
|----------|------------|-------------------|
| 1 | Time | All events ordered by `EmulatedTime` |
| 2 | Event Type | Packet events before Local events |
| 3 | Source | Host ID, then event ID within host |
| 4 | Validation | Panic if events cannot be ordered |

### Time Management Rules

```mermaid
graph TD
    subgraph "Time Validation"
        TV1["Event time ≥ last_popped_event_time"]
        TV2["No backwards time movement"]
        TV3["Events must have total ordering"]
    end
    
    subgraph "Event ID Assignment"
        EID1["Each host assigns monotonic event IDs"]
        EID2["Event IDs ensure deterministic ordering"]
        EID3["Timer expire IDs prevent race conditions"]
    end
    
    subgraph "Simulation Clock"
        SC1["Worker::current_time() provides global time"]
        SC2["EmulatedTime::SIMULATION_START base time"]
        SC3["Consistent time across all hosts"]
    end
    
    TV1 --> TV2
    TV2 --> TV3
    EID1 --> EID2
    EID2 --> EID3
    SC1 --> SC2
    SC2 --> SC3
```

The simulation maintains strict temporal ordering where time never moves backward and all events at the same time have a deterministic relative order.

Sources: [src/main/core/work/event_queue.rs:31-49](), [src/main/core/work/event.rs:84-184]()

## Integration with Worker Architecture

The event scheduling system integrates closely with Shadow's worker thread architecture:

### Worker-Event System Interface

```mermaid
graph LR
    subgraph "Worker Context"
        W["Worker Thread"]
        CT["Worker::current_time()"]
        AH["Worker::with_active_host()"]
    end
    
    subgraph "Event Processing"
        EQ["EventQueue"]
        E["Event"]
        T["TaskRef"]
    end
    
    subgraph "Host Execution"
        H["Host"]
        SET["schedule_task_at_emulated_time()"]
        EXEC["task.execute(&host)"]
    end
    
    W --> CT
    W --> AH
    W --> EQ
    EQ --> E
    E --> T
    H --> SET
    H --> EXEC
    T --> EXEC
    CT --> SET
```

Workers provide the current simulation time context and ensure that tasks execute with the appropriate host locks held. This integration ensures thread-safe access to host-specific data during event processing.

Sources: [src/main/utility/mod.rs:42-121](), [src/main/core/work/task.rs:62-124]()

---

# Page: Configuration and Initialization

# Configuration and Initialization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [docs/shadow_config_overview.md](docs/shadow_config_overview.md)
- [docs/shadow_config_spec.md](docs/shadow_config_spec.md)
- [src/main/build.rs](src/main/build.rs)
- [src/main/core/controller.rs](src/main/core/controller.rs)
- [src/main/core/manager.rs](src/main/core/manager.rs)
- [src/main/core/sim_config.rs](src/main/core/sim_config.rs)
- [src/main/core/worker.rs](src/main/core/worker.rs)
- [src/main/host/host.rs](src/main/host/host.rs)
- [src/main/host/process.c](src/main/host/process.c)
- [src/main/host/process.h](src/main/host/process.h)
- [src/main/host/process.rs](src/main/host/process.rs)
- [src/main/host/syscall/kernel_types.h](src/main/host/syscall/kernel_types.h)
- [src/main/main.c](src/main/main.c)
- [src/main/utility/status_bar.rs](src/main/utility/status_bar.rs)

</details>



## Purpose and Scope

This document describes how Shadow processes user-provided YAML configuration files and initializes the simulation environment. It covers the flow from raw configuration parsing through network graph processing, IP address assignment, routing calculation, and the creation of runtime structures (Manager, Hosts, Processes). 

For information about the actual YAML configuration format and available options, see the [configuration specification](docs/shadow_config_spec.md). For details about how the simulation executes after initialization, see [Core Simulation Architecture](#2). For process lifecycle and thread management after initialization, see [Process, Host, and Worker Management](#2.1).

---

## Configuration Processing Pipeline

The configuration system transforms user-provided YAML into runtime structures through multiple stages of validation and processing.

```mermaid
graph TD
    YAML["YAML Configuration File<br/>(shadow.yaml)"]
    ConfigOptions["ConfigOptions struct<br/>Parsed configuration"]
    SimConfig["SimConfig<br/>Processed configuration"]
    ManagerConfig["ManagerConfig<br/>Ready for execution"]
    Manager["Manager instance<br/>Simulation orchestrator"]
    Hosts["Host instances<br/>Simulated machines"]
    
    YAML -->|"parse YAML"| ConfigOptions
    ConfigOptions -->|"SimConfig::new()"| SimConfig
    SimConfig -->|"extract runtime data"| ManagerConfig
    ManagerConfig -->|"Manager::new()"| Manager
    Manager -->|"build_host()"| Hosts
    
    subgraph "Network Processing"
        Graph["NetworkGraph<br/>loaded from GML"]
        IPAssign["IpAssignment<br/>host → IP mapping"]
        Routing["RoutingInfo<br/>path latencies"]
        
        SimConfig --> Graph
        Graph --> IPAssign
        Graph --> Routing
    end
    
    subgraph "Directory Setup"
        DataDir["data_directory/"]
        HostsDir["hosts/<hostname>/"]
        ProcessedYAML["processed-config.yaml"]
        
        Manager --> DataDir
        DataDir --> HostsDir
        DataDir --> ProcessedYAML
    end
```

**Sources**: [src/main/core/sim_config.rs:28-164](), [src/main/core/manager.rs:42-264](), [src/main/core/controller.rs:18-77]()

---

## YAML Configuration Parsing

Shadow accepts YAML 1.2 format with extensions for merge keys and extension fields. The configuration is first parsed into a `ConfigOptions` struct representing the raw user input, then processed into `SimConfig` which contains validated and transformed data structures.

### Configuration Structure

| Section | Purpose | Key Types |
|---------|---------|-----------|
| `general` | Simulation-wide settings | stop_time, seed, parallelism, log_level |
| `network` | Network topology | graph (GML or built-in), use_shortest_path |
| `experimental` | Unstable features | scheduler, runahead, interface_qdisc |
| `host_option_defaults` | Default host settings | log_level, pcap options |
| `hosts` | Host and process definitions | bandwidth, network_node_id, processes[] |

```mermaid
graph LR
    subgraph "ConfigOptions Structure"
        General["general<br/>GeneralOptions"]
        Network["network<br/>NetworkOptions"]
        Experimental["experimental<br/>ExperimentalOptions"]
        HostDefaults["host_option_defaults<br/>HostDefaultOptions"]
        Hosts["hosts<br/>HashMap<String, HostOptions>"]
    end
    
    subgraph "HostOptions"
        NetworkNode["network_node_id: u32"]
        BW["bandwidth_down/up"]
        IPAddr["ip_addr"]
        HostOpts["host_options<br/>HostDefaultOptions"]
        Processes["processes: Vec<ProcessOptions>"]
    end
    
    subgraph "ProcessOptions"
        Path["path: PathBuf"]
        Args["args: ProcessArgs"]
        StartTime["start_time: String/u64"]
        ShutdownTime["shutdown_time: Option"]
        ExpectedState["expected_final_state"]
    end
    
    Hosts --> HostOptions
    HostOptions --> NetworkNode
    HostOptions --> Processes
    Processes --> Path
    Processes --> StartTime
```

**Sources**: [docs/shadow_config_spec.md:1-653](), [src/main/core/configuration.rs]() (referenced), [src/main/core/sim_config.rs:46-164]()

---

## SimConfig Processing

`SimConfig::new()` transforms `ConfigOptions` into runtime-ready structures. This involves loading the network graph, validating host configurations, assigning IP addresses, and computing routing information.

```mermaid
graph TD
    ConfigOptions["ConfigOptions<br/>(parsed YAML)"]
    
    subgraph "SimConfig::new() Processing"
        Seed["Initialize PRNG<br/>Xoshiro256PlusPlus"]
        BuildHosts["For each host:<br/>build_host()"]
        LoadGraph["Load network graph<br/>load_network_graph()"]
        ParseGraph["Parse GML<br/>NetworkGraph::parse()"]
        ValidateNodes["Validate network_node_id<br/>exists in graph"]
        AssignBW["Assign bandwidth<br/>from host or graph node"]
        AssignIPs["Assign IP addresses<br/>assign_ips()"]
        CalcRouting["Calculate routing<br/>generate_routing_info()"]
    end
    
    ConfigOptions --> Seed
    Seed --> BuildHosts
    BuildHosts --> LoadGraph
    LoadGraph --> ParseGraph
    ParseGraph --> ValidateNodes
    ValidateNodes --> AssignBW
    AssignBW --> AssignIPs
    AssignIPs --> CalcRouting
    
    CalcRouting --> SimConfig["SimConfig<br/>ready for Manager"]
    
    subgraph "SimConfig Contents"
        Random["random: Xoshiro256PlusPlus"]
        IPAssignment["ip_assignment: IpAssignment<u32>"]
        RoutingInfo["routing_info: RoutingInfo<u32>"]
        HostBandwidths["host_bandwidths: HashMap"]
        HostInfos["hosts: Vec<HostInfo>"]
    end
    
    SimConfig --> Random
    SimConfig --> IPAssignment
    SimConfig --> RoutingInfo
    SimConfig --> HostBandwidths
    SimConfig --> HostInfos
```

**Sources**: [src/main/core/sim_config.rs:46-164](), [src/main/core/sim_config.rs:210-291]()

### HostInfo and ProcessInfo Construction

Each host entry in the configuration is transformed into a `HostInfo` struct containing all necessary parameters. Similarly, process entries become `ProcessInfo` structs.

```mermaid
graph LR
    subgraph "build_host() Function"
        HostOptions["HostOptions<br/>(from config)"]
        CalcSeed["Calculate host seed<br/>hash(hostname) ^ random"]
        BuildProcs["For each process:<br/>build_process()"]
        ApplyDefaults["Apply defaults<br/>from config"]
        HostInfo["HostInfo"]
    end
    
    HostOptions --> CalcSeed
    CalcSeed --> BuildProcs
    BuildProcs --> ApplyDefaults
    ApplyDefaults --> HostInfo
    
    subgraph "HostInfo Fields"
        Name["name: String"]
        Processes["processes: Vec<ProcessInfo>"]
        Seed["seed: u64"]
        NetNode["network_node_id: u32"]
        BWDown["bandwidth_down_bits: Option<u64>"]
        BWUp["bandwidth_up_bits: Option<u64>"]
        IPAddrField["ip_addr: Option<IpAddr>"]
        LogLvl["log_level: Option<LogLevel>"]
        Pcap["pcap_config: Option<PcapConfig>"]
    end
    
    HostInfo --> Name
    HostInfo --> Processes
    HostInfo --> Seed
    HostInfo --> NetNode
```

```mermaid
graph LR
    subgraph "build_process() Function"
        ProcessOptions["ProcessOptions<br/>(from config)"]
        ExpandPath["Expand and verify path<br/>tilde_expansion()"]
        ParseArgs["Parse arguments<br/>parse_string_as_args()"]
        ValidateTimes["Validate start/stop times"]
        ResolveSignal["Resolve shutdown signal"]
        ProcessInfo["ProcessInfo"]
    end
    
    ProcessOptions --> ExpandPath
    ExpandPath --> ParseArgs
    ParseArgs --> ValidateTimes
    ValidateTimes --> ResolveSignal
    ResolveSignal --> ProcessInfo
    
    subgraph "ProcessInfo Fields"
        Plugin["plugin: PathBuf<br/>(executable path)"]
        StartT["start_time: SimulationTime"]
        ShutdownT["shutdown_time: Option<SimulationTime>"]
        ShutdownSig["shutdown_signal: nix::Signal"]
        ArgsVec["args: Vec<OsString>"]
        EnvMap["env: BTreeMap<EnvName, String>"]
        ExpectedFinal["expected_final_state: ProcessFinalState"]
    end
    
    ProcessInfo --> Plugin
    ProcessInfo --> StartT
    ProcessInfo --> ArgsVec
    ProcessInfo --> EnvMap
```

**Sources**: [src/main/core/sim_config.rs:210-291](), [src/main/core/sim_config.rs:294-390]()

---

## Network Graph Processing and IP Assignment

The network topology is defined in GML (Graph Modeling Language) format or using a built-in graph type. Shadow parses this graph, validates it, and assigns IP addresses to hosts.

### Network Graph Structure

```mermaid
graph TD
    subgraph "Network Graph Loading"
        GraphConfig["network.graph config"]
        BuiltIn{"type: 1_gbit_switch?"}
        LoadFile["Load from file<br/>with compression support"]
        UseBuiltin["Use built-in graph"]
        ParseGML["NetworkGraph::parse()<br/>parse GML format"]
    end
    
    GraphConfig --> BuiltIn
    BuiltIn -->|"yes"| UseBuiltin
    BuiltIn -->|"no"| LoadFile
    LoadFile --> ParseGML
    UseBuiltin --> ParseGML
    
    subgraph "NetworkGraph Structure"
        Graph["petgraph::Graph<Node, Edge>"]
        Nodes["Nodes with:<br/>- id<br/>- host_bandwidth_down<br/>- host_bandwidth_up"]
        Edges["Edges with:<br/>- latency<br/>- packet_loss"]
    end
    
    ParseGML --> Graph
    Graph --> Nodes
    Graph --> Edges
```

**Sources**: [src/main/core/sim_config.rs:75-82](), [src/network/graph.rs]() (module), [docs/shadow_config_spec.md:219-272]()

### IP Address Assignment

Shadow assigns IP addresses to hosts based on their configuration. The `assign_ips()` function creates the mapping between hosts and IP addresses.

```mermaid
graph TD
    subgraph "IP Assignment Process"
        Hosts["Vec<HostInfo>"]
        CheckExplicit["Check for explicit<br/>ip_addr in config"]
        CheckCollisions["Verify no collisions"]
        AutoAssign["Auto-assign IPs<br/>for unspecified hosts"]
        BuildAssignment["Build IpAssignment<br/>bidirectional mapping"]
    end
    
    Hosts --> CheckExplicit
    CheckExplicit --> CheckCollisions
    CheckCollisions --> AutoAssign
    AutoAssign --> BuildAssignment
    
    subgraph "IpAssignment Structure"
        IPtoNode["HashMap<IpAddr, u32><br/>IP → network_node_id"]
        NodeToIPs["HashMap<u32, Vec<IpAddr>><br/>network_node_id → IPs"]
    end
    
    BuildAssignment --> IPtoNode
    BuildAssignment --> NodeToIPs
    
    subgraph "IP Restrictions"
        Broadcast["Reject broadcast IPs<br/>(x.x.x.255)"]
        Multicast["Reject multicast IPs<br/>(224.0.0.0/4)"]
        Unspecified["Reject unspecified<br/>(0.0.0.0)"]
    end
    
    CheckExplicit --> Broadcast
    CheckExplicit --> Multicast
    CheckExplicit --> Unspecified
```

**Sources**: [src/main/core/sim_config.rs:134-135](), [src/network/graph.rs]() (IP assignment logic), [CHANGELOG.md:24-27]()

---

## Routing Information Calculation

After IP assignment, Shadow computes routing information for all pairs of network nodes. This determines the latency and packet loss for communication between hosts.

```mermaid
graph LR
    subgraph "generate_routing_info()"
        Graph["NetworkGraph"]
        UsedNodes["Set of in-use<br/>network_node_ids"]
        ShortestPath{"use_shortest_path?"}
        Floyd["Floyd-Warshall<br/>all-pairs shortest paths"]
        Direct["Direct edge lookup<br/>requires complete graph"]
        BuildRouting["Build RoutingInfo<br/>with latencies"]
    end
    
    Graph --> ShortestPath
    UsedNodes --> ShortestPath
    ShortestPath -->|"true"| Floyd
    ShortestPath -->|"false"| Direct
    Floyd --> BuildRouting
    Direct --> BuildRouting
    
    subgraph "RoutingInfo Structure"
        PathMap["HashMap of paths<br/>(src_node, dst_node) → PathProperties"]
        PathProps["PathProperties:<br/>- latency_ns: u64<br/>- packet_loss: f32"]
        SmallestLat["Cached smallest latency"]
    end
    
    BuildRouting --> PathMap
    PathMap --> PathProps
    BuildRouting --> SmallestLat
```

The `RoutingInfo` structure is used at runtime by `Worker::send_packet()` to determine packet delivery times and whether packets should be dropped.

**Sources**: [src/main/core/sim_config.rs:137-141](), [src/network/graph.rs]() (routing logic), [src/main/core/worker.rs:324-397]()

---

## Manager Initialization

The `Manager` is responsible for orchestrating the entire simulation. `Manager::new()` sets up the simulation environment, including shared memory, preload libraries, and directory structure.

```mermaid
graph TD
    subgraph "Manager::new() Initialization"
        ManagerConfig["ManagerConfig<br/>(from SimConfig)"]
        GetCPUFreq["Get raw CPU frequency<br/>get_raw_cpu_frequency_hz()"]
        GetTSCFreq["Get TSC frequency<br/>Tsc::native_cycles_per_second()"]
        SetupPreload["Setup preload libraries<br/>libshadow_*.so"]
        CheckCPUID["Check CPUID emulation<br/>support for rdrand/rdseed"]
        CreateDirs["Create directories<br/>data_directory, hosts/"]
        SaveConfig["Save processed-config.yaml"]
        OpenMeminfo["Open /proc/meminfo"]
        AllocShmem["Allocate ManagerShmem<br/>shadow_shmem::allocator::shmalloc()"]
    end
    
    ManagerConfig --> GetCPUFreq
    GetCPUFreq --> GetTSCFreq
    GetTSCFreq --> SetupPreload
    SetupPreload --> CheckCPUID
    CheckCPUID --> CreateDirs
    CreateDirs --> SaveConfig
    SaveConfig --> OpenMeminfo
    OpenMeminfo --> AllocShmem
    
    AllocShmem --> Manager["Manager instance"]
```

**Sources**: [src/main/core/manager.rs:64-264]()

### Preload Library Setup

Shadow uses `LD_PRELOAD` to inject several libraries into managed processes. These libraries intercept system calls and provide Shadow-specific functionality.

| Library | Purpose | Config Option |
|---------|---------|---------------|
| `libshadow_injector.so` | Core shim loader (always included) | N/A (required) |
| `libshadow_libc.so` | libc function interposition | `experimental.use_preload_libc` |
| `libshadow_openssl_rng.so` | Deterministic OpenSSL RNG | `experimental.use_preload_openssl_rng` |
| `libshadow_openssl_crypto.so` | OpenSSL crypto interception | `experimental.use_preload_openssl_crypto` |

The preload libraries are located using `get_required_preload_path()` which searches standard library paths.

**Sources**: [src/main/core/manager.rs:86-129]()

### Directory Structure Creation

Shadow creates a directory structure for simulation output:

```
data_directory/
├── processed-config.yaml       # Saved configuration
├── shadow.log                  # Main simulation log
└── hosts/
    ├── <hostname_1>/
    │   ├── <process>.stdout
    │   ├── <process>.stderr
    │   ├── <process>.strace    # If strace logging enabled
    │   └── <process>.shimlog
    └── <hostname_2>/
        └── ...
```

The template directory feature allows copying an existing directory structure before simulation starts.

**Sources**: [src/main/core/manager.rs:131-194]()

### Shared Memory Initialization

`ManagerShmem` is allocated in shared memory and contains global configuration accessible to all hosts and the shim library.

```mermaid
graph LR
    subgraph "ManagerShmem Contents"
        LogStart["log_start_time_micros<br/>Global log timestamp"]
        NativePreempt["native_preemption_config<br/>FfiOption<NativePreemptionConfig>"]
        EmulateCPUID["emulate_cpuid: bool<br/>Whether to trap cpuid instruction"]
    end
    
    Allocate["shadow_shmem::allocator::shmalloc()"] --> ManagerShmem
    ManagerShmem --> LogStart
    ManagerShmem --> NativePreempt
    ManagerShmem --> EmulateCPUID
```

**Sources**: [src/main/core/manager.rs:236-247]()

---

## Host Creation and Parameters

Hosts are created from `HostInfo` structs. The `Manager::build_host()` function (not shown in files but inferred) constructs `Host` instances by calling `Host::new()` with `HostParameters`.

### Host Parameter Construction

```mermaid
graph TD
    subgraph "Host Initialization Flow"
        HostInfo["HostInfo<br/>(from SimConfig)"]
        BuildParams["Construct HostParameters"]
        AllocHostShmem["Allocate HostShmem<br/>in shared memory"]
        CreateNetNS["Create NetworkNamespace<br/>interfaces and routing"]
        CreateRouter["Create upstream Router"]
        CreateRelays["Create Relay objects<br/>for bandwidth limiting"]
        InitCPU["Initialize CPU model"]
        CreateDataDir["Create host data directory"]
        HostNew["Host::new()"]
    end
    
    HostInfo --> BuildParams
    BuildParams --> AllocHostShmem
    AllocHostShmem --> CreateNetNS
    CreateNetNS --> CreateRouter
    CreateRouter --> CreateRelays
    CreateRelays --> InitCPU
    InitCPU --> CreateDataDir
    CreateDataDir --> HostNew
    
    HostNew --> Host["Host instance"]
```

**Sources**: [src/main/host/host.rs:210-344]()

### HostParameters Structure

The `HostParameters` struct contains all configuration needed to create a `Host`:

```mermaid
graph LR
    subgraph "HostParameters Fields"
        ID["id: HostId"]
        NodeSeed["node_seed: u64"]
        Hostname["hostname: CString"]
        NodeID["node_id: u32"]
        IPAddr["ip_addr: in_addr_t"]
        EndTime["sim_end_time: EmulatedTime"]
        BWDown["requested_bw_down_bits: u64"]
        BWUp["requested_bw_up_bits: u64"]
        CPUFreq["cpu_frequency: u64"]
        CPUThresh["cpu_threshold: Option<SimulationTime>"]
        CPUPrec["cpu_precision: Option<SimulationTime>"]
        LogLvl["log_level: LogLevel"]
        Pcap["pcap_config: Option<PcapConfig>"]
        QDisc["qdisc: QDiscMode"]
        SockRecv["init_sock_recv_buf_size: u64"]
        SockSend["init_sock_send_buf_size: u64"]
        AutoRecv["autotune_recv_buf: bool"]
        AutoSend["autotune_send_buf: bool"]
        TSCFreq["native_tsc_frequency: u64"]
        SyscallLat["model_unblocked_syscall_latency: bool"]
        MaxCPULat["max_unapplied_cpu_latency: SimulationTime"]
        UnblockLat["unblocked_syscall_latency: SimulationTime"]
        VDSOLat["unblocked_vdso_latency: SimulationTime"]
        StraceOpts["strace_logging_options: Option<FmtOptions>"]
        ShimLog["shim_log_level: LogLevel"]
        UseTCP["use_new_tcp: bool"]
        UseMemMap["use_mem_mapper: bool"]
        SyscallCnt["use_syscall_counters: bool"]
    end
    
    HostParameters --> ID
    HostParameters --> NodeSeed
    HostParameters --> BWDown
    HostParameters --> CPUFreq
    HostParameters --> LogLvl
```

**Sources**: [src/main/host/host.rs:53-84]()

### HostShmem Initialization

Each `Host` has its own shared memory block (`HostShmem`) that is accessible to all processes running on that host and their threads.

```mermaid
graph LR
    subgraph "HostShmem Structure"
        Unprotected["Unprotected section:<br/>- host_id<br/>- sim_time<br/>- tsc_hz<br/>- syscall latency config"]
        Protected["Protected section<br/>(mutex-guarded):<br/>- unapplied_cpu_latency<br/>- max_runahead_time<br/>- Root access control"]
    end
    
    HostShmemNew["HostShmem::new()"] --> HostShmemBlock
    HostShmemBlock --> Unprotected
    HostShmemBlock --> Protected
    
    Shmalloc["shadow_shmem::allocator::shmalloc()"] --> HostShmemBlock["ShMemBlock<'static, HostShmem>"]
```

**Sources**: [src/main/host/host.rs:231-242](), [src/lib/shadow-shim-helper-rs/src/shim_shmem.rs]() (HostShmem definition)

---

## Process Spawning from Configuration

After hosts are created and scheduled, processes are spawned according to their `start_time` configuration. The `Process::spawn()` function creates a new process and its initial thread.

### Process Spawn Flow

```mermaid
graph TD
    subgraph "Process::spawn() Initialization"
        HostAdd["Host::add_application()<br/>scheduled at start_time"]
        AssignPID["Assign ProcessId<br/>from thread group leader"]
        CreateDescTable["Create DescriptorTable"]
        CreateTimer["Create itimer_real Timer"]
        MakeName["Generate process name<br/>make_name()"]
        CreateFiles["Create output files:<br/>strace, shimlog, stdout/stderr"]
        AllocProcShmem["Allocate ProcessShmem<br/>in shared memory"]
        ParseArgs["Parse argv and envv"]
        SpawnManagedThread["ManagedThread::spawn()<br/>exec plugin binary"]
        CreateProcess["Construct Process<br/>RunnableProcess state"]
    end
    
    HostAdd --> AssignPID
    AssignPID --> CreateDescTable
    CreateDescTable --> CreateTimer
    CreateTimer --> MakeName
    MakeName --> CreateFiles
    CreateFiles --> AllocProcShmem
    AllocProcShmem --> ParseArgs
    ParseArgs --> SpawnManagedThread
    SpawnManagedThread --> CreateProcess
    
    CreateProcess --> Schedule["Schedule thread to run<br/>Host::schedule_task_with_delay()"]
```

**Sources**: [src/main/host/host.rs:363-427](), [src/main/host/process.rs:944-1053]()

### Process Argument and Environment Setup

Shadow processes the `args` and `environment` configuration to prepare the process execution environment:

```mermaid
graph LR
    subgraph "Argument Processing"
        ArgsConfig["args: String or Vec"]
        ParseShell["parse_string_as_args()<br/>if string format"]
        ShebangCheck["Check for shebang<br/>#!/interpreter"]
        ResolveInterp["Resolve interpreter path"]
        FinalArgv["Final argv: Vec<CString>"]
    end
    
    ArgsConfig --> ParseShell
    ParseShell --> ShebangCheck
    ShebangCheck --> ResolveInterp
    ResolveInterp --> FinalArgv
    
    subgraph "Environment Setup"
        EnvConfig["environment: Map<String, String>"]
        InheritEnv["Inherit from Shadow's env"]
        OverrideEnv["Override with config values"]
        FinalEnvv["Final envv: Vec<CString>"]
    end
    
    EnvConfig --> InheritEnv
    InheritEnv --> OverrideEnv
    OverrideEnv --> FinalEnvv
```

Shadow supports direct execution of scripts with shebang lines (e.g., `#!/usr/bin/env python3`), automatically parsing the shebang and adjusting arguments appropriately.

**Sources**: [src/main/core/sim_config.rs:318-390](), [CHANGELOG.md:18-23]()

### ProcessShmem and Initial Thread

Each process has shared memory (`ProcessShmem`) for signal handling and other process-level state. The initial thread (thread group leader) is created with its own `ThreadShmem`.

```mermaid
graph TD
    subgraph "Process Shared Memory"
        ProcessShmem["ProcessShmem<br/>signal_actions, pending_signals"]
        ThreadShmem["ThreadShmem<br/>blocked_signals, sigaltstack"]
    end
    
    AllocProc["shadow_shmem::allocator::shmalloc()"] --> ProcessShmemBlock
    ProcessShmemBlock --> ProcessShmem
    
    ManagedThread["ManagedThread::spawn()"] --> NativeThread
    NativeThread --> ThreadShmem
    
    ThreadShmem -.references.-> ProcessShmem
```

The `ManagedThread::spawn()` call performs the actual `fork()` + `exec()` (or similar) to create the native process, with the shim library preloaded and shared memory set up for communication with Shadow.

**Sources**: [src/main/host/process.rs:633-666](), [src/main/host/managed_thread.rs]() (ManagedThread spawn logic)

---

## Worker and Scheduler Initialization

After all hosts are created, Shadow initializes the worker threads and scheduler according to the `experimental.scheduler` configuration option.

```mermaid
graph TD
    subgraph "Scheduler Initialization"
        Parallelism["Determine parallelism<br/>(from config or CPU count)"]
        ShuffleHosts["Shuffle hosts<br/>for random assignment"]
        CPUPinning["Setup CPU pinning<br/>if use_cpu_pinning enabled"]
        CreateWorkerShared["Initialize WORKER_SHARED<br/>with DNS, routing, etc"]
        CreateScheduler{"scheduler type?"}
        ThreadPerHost["ThreadPerHostSched::new()"]
        ThreadPerCore["ThreadPerCoreSched::new()"]
        ScopeWorkers["scheduler.scope()<br/>spawn worker threads"]
    end
    
    Parallelism --> ShuffleHosts
    ShuffleHosts --> CPUPinning
    CPUPinning --> CreateWorkerShared
    CreateWorkerShared --> CreateScheduler
    CreateScheduler -->|"thread-per-host"| ThreadPerHost
    CreateScheduler -->|"thread-per-core"| ThreadPerCore
    ThreadPerHost --> ScopeWorkers
    ThreadPerCore --> ScopeWorkers
    
    subgraph "WorkerShared Contents"
        IPAssign["ip_assignment: IpAssignment"]
        Routing["routing_info: RoutingInfo"]
        DNS["dns: Dns"]
        HostBW["host_bandwidths: HashMap"]
        Runahead["runahead: Runahead"]
        EventQueues["event_queues: HashMap<HostId, Arc<Mutex<EventQueue>>>"]
        BootstrapEnd["bootstrap_end_time: EmulatedTime"]
        SimEnd["sim_end_time: EmulatedTime"]
    end
    
    CreateWorkerShared --> IPAssign
    CreateWorkerShared --> DNS
    CreateWorkerShared --> Runahead
```

The `WorkerShared` structure is initialized once and shared (immutably) across all worker threads. Each worker thread initializes its own thread-local `Worker` instance using `Worker::new_for_this_thread()`.

**Sources**: [src/main/core/manager.rs:292-426](), [src/main/core/worker.rs:84-103](), [src/main/core/worker.rs:494-609]()

---

## Summary of Key Data Structures

The following table summarizes the primary configuration-related data structures and their roles:

| Structure | Purpose | Location |
|-----------|---------|----------|
| `ConfigOptions` | Parsed YAML configuration | `src/main/core/configuration.rs` |
| `SimConfig` | Processed configuration with network info | `src/main/core/sim_config.rs` |
| `HostInfo` | Per-host configuration data | `src/main/core/sim_config.rs:168-186` |
| `ProcessInfo` | Per-process configuration data | `src/main/core/sim_config.rs:189-197` |
| `ManagerConfig` | Manager initialization parameters | `src/main/core/manager.rs` (struct not shown) |
| `HostParameters` | Host constructor parameters | `src/main/host/host.rs:53-84` |
| `IpAssignment` | Bidirectional IP ↔ node mapping | `src/network/graph.rs` (module) |
| `RoutingInfo` | Path latencies and packet loss | `src/network/graph.rs` (module) |
| `NetworkGraph` | Parsed GML network topology | `src/network/graph.rs` (module) |
| `ManagerShmem` | Global shared memory | `src/lib/shadow-shim-helper-rs/src/shim_shmem.rs` |
| `HostShmem` | Per-host shared memory | `src/lib/shadow-shim-helper-rs/src/shim_shmem.rs` |
| `ProcessShmem` | Per-process shared memory | `src/lib/shadow-shim-helper-rs/src/shim_shmem.rs` |
| `ThreadShmem` | Per-thread shared memory | `src/lib/shadow-shim-helper-rs/src/shim_shmem.rs` |

**Sources**: [src/main/core/sim_config.rs:28-209](), [src/main/host/host.rs:53-84](), [src/main/core/manager.rs:42-61]()

---

# Page: System Call Interception

# System Call Interception

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/lib/linux-api/build.rs](src/lib/linux-api/build.rs)
- [src/lib/linux-api/src/ucontext.rs](src/lib/linux-api/src/ucontext.rs)
- [src/lib/shadow-shim-helper-rs/build.rs](src/lib/shadow-shim-helper-rs/build.rs)
- [src/lib/shadow-shim-helper-rs/src/ipc.rs](src/lib/shadow-shim-helper-rs/src/ipc.rs)
- [src/lib/shadow-shim-helper-rs/src/shim_event.rs](src/lib/shadow-shim-helper-rs/src/shim_event.rs)
- [src/lib/shadow-shim-helper-rs/src/shim_shmem.rs](src/lib/shadow-shim-helper-rs/src/shim_shmem.rs)
- [src/lib/shim/shim.c](src/lib/shim/shim.c)
- [src/lib/shim/shim.h](src/lib/shim/shim.h)
- [src/lib/shim/shim_api_addrinfo.c](src/lib/shim/shim_api_addrinfo.c)
- [src/lib/shim/shim_api_c.h](src/lib/shim/shim_api_c.h)
- [src/lib/shim/shim_api_syscall.c](src/lib/shim/shim_api_syscall.c)
- [src/lib/shim/shim_seccomp.c](src/lib/shim/shim_seccomp.c)
- [src/lib/shim/shim_seccomp.h](src/lib/shim/shim_seccomp.h)
- [src/lib/shim/shim_sys.c](src/lib/shim/shim_sys.c)
- [src/lib/shim/shim_syscall.c](src/lib/shim/shim_syscall.c)
- [src/lib/shim/shim_syscall.h](src/lib/shim/shim_syscall.h)
- [src/lib/shim/src/clone.rs](src/lib/shim/src/clone.rs)
- [src/lib/shim/src/lib.rs](src/lib/shim/src/lib.rs)
- [src/lib/shim/src/signals.rs](src/lib/shim/src/signals.rs)
- [src/lib/shim/src/syscall.rs](src/lib/shim/src/syscall.rs)
- [src/main/host/descriptor/descriptor_table.rs](src/main/host/descriptor/descriptor_table.rs)
- [src/main/host/managed_thread.rs](src/main/host/managed_thread.rs)
- [src/main/host/syscall/handler/eventfd.rs](src/main/host/syscall/handler/eventfd.rs)
- [src/main/host/syscall/handler/fcntl.rs](src/main/host/syscall/handler/fcntl.rs)
- [src/main/host/syscall/handler/ioctl.rs](src/main/host/syscall/handler/ioctl.rs)
- [src/main/host/syscall/handler/mod.rs](src/main/host/syscall/handler/mod.rs)
- [src/main/host/syscall/handler/random.rs](src/main/host/syscall/handler/random.rs)
- [src/main/host/syscall/handler/sched.rs](src/main/host/syscall/handler/sched.rs)
- [src/main/host/syscall/handler/sysinfo.rs](src/main/host/syscall/handler/sysinfo.rs)
- [src/main/host/syscall/handler/time.rs](src/main/host/syscall/handler/time.rs)
- [src/main/host/syscall/handler/unistd.rs](src/main/host/syscall/handler/unistd.rs)
- [src/main/host/syscall/protected.c](src/main/host/syscall/protected.c)
- [src/main/host/syscall/protected.h](src/main/host/syscall/protected.h)

</details>



System call interception is the core mechanism by which Shadow gains control of managed process execution. When an application running under Shadow makes a system call, that syscall is trapped and routed through Shadow's simulation layer, allowing Shadow to emulate system resources, control time, and maintain determinism.

This page covers the high-level interception mechanism and syscall routing decisions. For details on the shim library initialization and IPC protocol, see [Shim Library and Process Interposition](#3.1). For Shadow-side syscall handling implementation, see [System Call Handler Implementation](#3.2).

## Architecture Overview

The syscall interception system consists of three main layers working together:

1. **Seccomp Filter**: A Linux kernel feature that traps syscall instructions in managed processes and delivers `SIGSYS` signals
2. **Shim Library**: Injected via `LD_PRELOAD`, handles trapped syscalls and decides how to process them
3. **Shadow Process**: Emulates syscalls when needed, maintains simulation state, and returns results

```mermaid
graph TB
    App["Application<br/>syscall instruction"]
    Seccomp["Seccomp Filter<br/>BPF program"]
    Signal["SIGSYS Signal<br/>delivered to process"]
    ShimHandler["Shim Signal Handler<br/>_shim_seccomp_handle_sigsys"]
    
    Decision{"Syscall<br/>Routing"}
    
    LocalPath["Local Handler<br/>shim_sys_handle_syscall_locally"]
    IPCPath["IPC Handler<br/>shim_emulated_syscallv"]
    NativePath["Native Execution<br/>shim_native_syscallv"]
    
    IPCSend["Send ShimEventToShadow::Syscall"]
    ShadowHandler["SyscallHandler::syscall"]
    IPCRecv["Receive ShimEventToShim"]
    
    Return["Return to Application"]
    
    App --> Seccomp
    Seccomp --> Signal
    Signal --> ShimHandler
    ShimHandler --> Decision
    
    Decision -->|"time syscalls<br/>sched_yield"| LocalPath
    Decision -->|"most syscalls<br/>with IPC available"| IPCPath
    Decision -->|"fallback or<br/>native context"| NativePath
    
    LocalPath --> Return
    NativePath --> Return
    
    IPCPath --> IPCSend
    IPCSend --> ShadowHandler
    ShadowHandler --> IPCRecv
    IPCRecv --> Return
```

**Sources:** [src/lib/shim/shim_seccomp.c:36-116](), [src/lib/shim/shim_syscall.c:37-62](), [src/main/host/syscall/handler/mod.rs:116-332]()

## Seccomp-Based Syscall Trapping

Shadow uses Linux's seccomp-BPF (Berkeley Packet Filter) mechanism to intercept syscalls at the kernel level. When the managed process executes a `syscall` instruction, the kernel evaluates a BPF program that decides whether to allow the syscall to proceed or trap it.

### Seccomp Filter Installation

The seccomp filter is installed during shim initialization in `shim_seccomp_init()`. The filter examines the instruction pointer (RIP) to determine if the syscall originated from within the shim's code or from managed application code:

- **Syscalls from shim code**: Allowed to execute natively (returns `SECCOMP_RET_ALLOW`)
- **Syscalls from application code**: Trapped with `SECCOMP_RET_TRAP`, causing `SIGSYS` delivery

The filter uses the shim's text segment boundaries (`TEXT_START` and `TEXT_END`) to make this determination.

### Signal Handler

When a syscall is trapped, the kernel delivers a `SIGSYS` signal to the process. The shim's signal handler `_shim_seccomp_handle_sigsys()` receives this signal along with a `ucontext_t` containing all CPU register state at the point of the syscall instruction.

The handler:
1. Extracts syscall number from `RAX` register
2. Extracts syscall arguments from `RDI`, `RSI`, `RDX`, `R10`, `R8`, `R9` registers
3. Invokes `shim_syscall()` to process the syscall
4. Writes return value back to `RAX` register
5. Adjusts `RIP` to skip past the `syscall` instruction (2 bytes)

**Sources:** [src/lib/shim/shim_seccomp.c:1-200](), [src/lib/shim/shim.c:108-133]()

## Syscall Routing Decision

```mermaid
graph TB
    Entry["shim_syscall/shim_syscallv<br/>entry point"]
    
    LocalCheck{"shim_sys_handle_<br/>syscall_locally?"}
    IPCCheck{"IPC channel<br/>available?"}
    CtxCheck{"Shadow execution<br/>context?"}
    
    LocalExec["Execute in Shim<br/>clock_gettime, time, gettimeofday, sched_yield"]
    IPCExec["shim_emulated_syscallv<br/>Send to Shadow via IPC"]
    NativeExec["shim_native_syscallv<br/>Execute natively in kernel"]
    
    Entry --> LocalCheck
    LocalCheck -->|"Yes"| LocalExec
    LocalCheck -->|"No"| CtxCheck
    
    CtxCheck -->|"Shadow context<br/>or shadow syscall"| IPCCheck
    CtxCheck -->|"Application context"| NativeExec
    
    IPCCheck -->|"Available"| IPCExec
    IPCCheck -->|"Not available"| NativeExec
    
    LocalExec --> Return["Return result"]
    IPCExec --> Return
    NativeExec --> Return
```

The shim makes a three-way routing decision in `shim_syscallv()`:

### Path 1: Local Handling (Fast Path)

Certain syscalls can be handled entirely within the shim without crossing process boundaries:
- `SYS_clock_gettime`, `SYS_time`, `SYS_gettimeofday`: Read simulated time from shared memory (`HostShmem.sim_time`)
- `SYS_sched_yield`: No-op (Shadow already manages scheduling)

This is the fastest path, implemented in `shim_sys_handle_syscall_locally()`. Time values are computed directly from `HostShmem.sim_time` which Shadow updates atomically.

### Path 2: IPC to Shadow (Standard Path)

Most syscalls are sent to Shadow for emulation via IPC:
- The shim sends a `ShimEventToShadow::Syscall` event containing `SyscallArgs`
- Shadow's `ManagedThread::resume()` receives the event
- `SyscallHandler::syscall()` processes the syscall
- Shadow responds with `ShimEventToShim::SyscallComplete` or `ShimEventToShim::SyscallDoNative`

This path is used when:
- The syscall is made from application context (not shim code)
- The IPC channel is initialized (`shim_thisThreadEventIPC()` returns true)
- The syscall is not in the local handling list

### Path 3: Native Execution (Fallback)

Some syscalls execute natively in the kernel:
- Explicitly allowed syscalls (see `run_handler()` match arms labeled `NATIVE LINUX-HANDLED SYSCALLS`)
- When IPC is not available (early initialization)
- When Shadow instructs native execution via `SyscallDoNative` response

Native execution uses `shim_native_syscallv()` which makes a real syscall via inline assembly or syscall function.

**Sources:** [src/lib/shim/shim_syscall.c:37-70](), [src/lib/shim/shim_sys.c:60-183]()

## IPC Communication Protocol

```mermaid
sequenceDiagram
    participant App as Application Code
    participant Shim as Shim Library
    participant IPC as IPCData<br/>Shared Memory Channel
    participant Shadow as Shadow Process<br/>SyscallHandler
    
    App->>Shim: syscall instruction
    Note over Shim: seccomp trap + SIGSYS
    
    Shim->>IPC: send ShimEventToShadow::Syscall<br/>{syscall_args}
    
    IPC->>Shadow: receive event
    Shadow->>Shadow: SyscallHandler::syscall()
    Shadow->>Shadow: dispatch to handler
    
    alt Syscall Completes
        Shadow->>IPC: send ShimEventToShim::SyscallComplete<br/>{retval, restartable}
        IPC->>Shim: receive response
        Shim->>App: return retval
    else Execute Natively
        Shadow->>IPC: send ShimEventToShim::SyscallDoNative
        IPC->>Shim: receive response
        Shim->>Shim: shim_native_syscallv()
        Shim->>App: return native result
    else Additional Request
        Shadow->>IPC: send ShimEventToShim::Syscall<br/>(callback to shim)
        IPC->>Shim: receive event
        Shim->>Shim: execute natively
        Shim->>IPC: send ShimEventToShadow::SyscallComplete
        Note over Shadow,Shim: Loop continues
    end
```

### IPC Data Structure

Communication uses `IPCData` stored in shared memory, containing two self-contained channels:
- `to_shadow`: `SelfContainedChannel<ShimEventToShadow>` - shim sends, Shadow receives
- `from_shadow`: `SelfContainedChannel<ShimEventToShim>` - Shadow sends, shim receives

Each channel is a lock-free single-producer single-consumer queue, ensuring safe concurrent access without syscalls.

### Event Types

**ShimEventToShadow** (shim → Shadow):
- `StartReq`: Initial handshake request with pointers to initialize thread/process shared memory
- `Syscall`: Syscall request with `SyscallArgs` containing number and 6 argument registers
- `SyscallComplete`: Response to Shadow's native execution request
- `AddThreadRes`: Response to thread creation request
- `ProcessDeath`: Injected when native process dies

**ShimEventToShim** (Shadow → shim):
- `StartRes`: Handshake response with random data for auxiliary vector
- `SyscallComplete`: Syscall result with return value and restartability flag
- `SyscallDoNative`: Instruction to execute syscall natively
- `Syscall`: Request for shim to execute a syscall (callback)
- `AddThreadReq`: Request to create new thread via `clone()`

**Sources:** [src/lib/shadow-shim-helper-rs/src/shim_event.rs:1-124](), [src/lib/shadow-shim-helper-rs/src/ipc.rs:1-50](), [src/lib/shim/src/syscall.rs:62-180]()

## Shadow-Side Syscall Processing

```mermaid
graph TB
    Resume["ManagedThread::resume"]
    EventLoop["Event processing loop"]
    
    StartReq["StartReq:<br/>Initialize thread shmem"]
    SyscallEvent["Syscall:<br/>Emulate syscall"]
    ProcessDeath["ProcessDeath:<br/>Cleanup"]
    AddThreadRes["AddThreadRes:<br/>Thread created"]
    
    Handler["SyscallHandler::syscall"]
    RunHandler["SyscallHandler::run_handler"]
    
    SpecificHandler["Specific Handler<br/>socket::accept, unistd::read, etc"]
    
    BlockCheck{"Result is<br/>Blocked?"}
    SignalCheck{"Signal<br/>pending?"}
    
    CreateCondition["Create SyscallCondition"]
    ReturnBlocked["Return ResumeResult::Blocked"]
    
    CPULatency["Apply CPU latency"]
    ReturnComplete["Send SyscallComplete to shim"]
    ReturnNative["Send SyscallDoNative to shim"]
    
    Resume --> EventLoop
    EventLoop --> StartReq
    EventLoop --> SyscallEvent
    EventLoop --> ProcessDeath
    EventLoop --> AddThreadRes
    
    SyscallEvent --> Handler
    Handler --> RunHandler
    RunHandler --> SpecificHandler
    
    SpecificHandler --> BlockCheck
    BlockCheck -->|"Yes"| SignalCheck
    BlockCheck -->|"No"| CPULatency
    
    SignalCheck -->|"Yes"| ReturnComplete
    SignalCheck -->|"No"| CreateCondition
    CreateCondition --> ReturnBlocked
    
    CPULatency --> ReturnComplete
    
    StartReq --> ReturnComplete
```

### SyscallHandler Dispatch

When Shadow receives a `Syscall` event, `SyscallHandler::syscall()` performs several tasks:

1. **Validation**: Ensures the syscall is being re-invoked on the same syscall number if previously blocked
2. **Pending Result Check**: If the syscall completed but was delayed for CPU latency, returns the cached result
3. **Handler Invocation**: Calls `run_handler()` which uses a large `match` statement to dispatch to specific handlers
4. **Logging**: Optionally logs to strace file using syscall-specific formatters
5. **Signal Processing**: Checks for pending signals and may convert `Blocked` to `EINTR`
6. **Memory Cleanup**: Flushes unsafe borrows to plugin memory
7. **CPU Latency**: Accumulates unblocked syscall latency and potentially blocks to advance time

### Handler Categories

The `run_handler()` match statement categorizes syscalls into:

**Shadow-Handled Syscalls** (200+ syscalls):
- File I/O: `read`, `write`, `pread64`, `pwrite64`, `open`, `close`, etc.
- Networking: `socket`, `bind`, `connect`, `accept`, `send`, `recv`, etc.
- IPC: `pipe`, `socketpair`, `eventfd`, `timerfd_create`, etc.
- Process: `fork`, `clone`, `execve`, `wait4`, `exit_group`, etc.
- Signals: `rt_sigaction`, `rt_sigprocmask`, `kill`, `tgkill`, etc.

**Shim-Only Syscalls** (panic if reached):
- `clock_gettime`, `gettimeofday`, `sched_yield`, `time` - should be handled in shim

**Native Linux-Handled Syscalls** (returned as `SyscallError::Native`):
- File system operations: `access`, `chmod`, `chown`, `stat`, `mkdir`, etc.
- Process attributes: `getuid`, `setuid`, `getrlimit`, etc.

**Shadow-Specific Syscalls**:
- `hostname_to_addr_ipv4`, `init_memory_manager`, `shadow_yield`

### Blocking Syscall State Machine

When a syscall cannot complete immediately (e.g., reading from empty socket buffer), the handler:

1. Returns `Err(SyscallError::Blocked(condition))`
2. `SyscallHandler` stores the syscall number in `blocked_syscall` field
3. Shadow creates/updates `SyscallCondition` with file state to monitor
4. Returns `ResumeResult::Blocked(condition)` to caller
5. When condition becomes satisfied, Shadow reschedules the thread
6. `SyscallHandler::syscall()` detects `blocked_syscall.is_some()` and re-executes the handler
7. Handler completes and returns result

**Sources:** [src/main/host/syscall/handler/mod.rs:62-750](), [src/main/host/managed_thread.rs:187-329]()

## CPU Latency Modeling

Shadow models CPU time consumed by syscalls through the latency accumulation mechanism:

### Latency Accumulation

Each completed (non-blocked) syscall adds latency to `HostShmemProtected.unapplied_cpu_latency`:
- Unblocked syscalls add `HostShmem.unblocked_syscall_latency` (default ~1μs)
- VDSO calls add `HostShmem.unblocked_vdso_latency` (typically less)

When `unapplied_cpu_latency` exceeds `max_unapplied_cpu_latency`, Shadow advances time:

- **If within runahead**: Increment `Worker::current_time` immediately and continue
- **If exceeds runahead**: Save syscall result in `pending_result`, return `Blocked` until new time, then return cached result on resume

This prevents busy loops from consuming unbounded simulated CPU time without yielding.

### Shared Memory Time Synchronization

Time is synchronized between Shadow and shim through `HostShmem.sim_time`, an `AtomicEmulatedTime`:

1. Before releasing control to shim: Shadow writes `Worker::current_time()` to `sim_time`
2. Shim reads `sim_time` for local time queries
3. After regaining control: Shadow reads `sim_time` (may have been incremented by shim for CPU latency)
4. Shadow updates `Worker::current_time()` to the shim value

This allows the shim to increment time for CPU latency without IPC overhead.

**Sources:** [src/main/host/syscall/handler/mod.rs:271-321](), [src/main/host/managed_thread.rs:435-468](), [src/lib/shim/shim_sys.c:40-58]()

## Result Delivery and Signal Handling

### Result Types

Syscall handlers return `SyscallResult`, which is converted to:
- `SyscallReturn::Done`: Success or error, contains return value and restartability flag
- `SyscallReturn::Block`: Syscall cannot complete, contains `SyscallCondition`
- `SyscallReturn::Native`: Instruct shim to execute natively

### Signal Handling Integration

When a syscall result is returned to the shim, signal handling occurs before the application resumes:

1. Shim receives `SyscallComplete` with return value
2. If context available, writes return value to `ucontext.uc_mcontext.rax`
3. Calls `process_signals()` which:
   - Checks for pending unblocked signals in thread and process shared memory
   - Invokes user signal handlers (using `SIGUSR1` trampoline for native execution)
   - Returns whether all handlers had `SA_RESTART` flag
4. If return value is `-EINTR` and all handlers had `SA_RESTART` and syscall is `restartable`:
   - Restart syscall by sending another `Syscall` event
5. Otherwise, return result to application

This ensures signal delivery at safe points (syscall boundaries) and implements Linux signal semantics including automatic syscall restart.

**Sources:** [src/lib/shim/src/syscall.rs:62-180](), [src/lib/shim/src/signals.rs:1-400](), [src/main/host/syscall/handler/mod.rs:223-254]()

---

# Page: Shim Library and Process Interposition

# Shim Library and Process Interposition

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/lib/linux-api/build.rs](src/lib/linux-api/build.rs)
- [src/lib/linux-api/src/ucontext.rs](src/lib/linux-api/src/ucontext.rs)
- [src/lib/shadow-shim-helper-rs/build.rs](src/lib/shadow-shim-helper-rs/build.rs)
- [src/lib/shadow-shim-helper-rs/src/ipc.rs](src/lib/shadow-shim-helper-rs/src/ipc.rs)
- [src/lib/shadow-shim-helper-rs/src/shim_event.rs](src/lib/shadow-shim-helper-rs/src/shim_event.rs)
- [src/lib/shadow-shim-helper-rs/src/shim_shmem.rs](src/lib/shadow-shim-helper-rs/src/shim_shmem.rs)
- [src/lib/shim/shim.c](src/lib/shim/shim.c)
- [src/lib/shim/shim.h](src/lib/shim/shim.h)
- [src/lib/shim/shim_api_addrinfo.c](src/lib/shim/shim_api_addrinfo.c)
- [src/lib/shim/shim_api_c.h](src/lib/shim/shim_api_c.h)
- [src/lib/shim/shim_api_syscall.c](src/lib/shim/shim_api_syscall.c)
- [src/lib/shim/shim_seccomp.c](src/lib/shim/shim_seccomp.c)
- [src/lib/shim/shim_seccomp.h](src/lib/shim/shim_seccomp.h)
- [src/lib/shim/shim_sys.c](src/lib/shim/shim_sys.c)
- [src/lib/shim/shim_syscall.c](src/lib/shim/shim_syscall.c)
- [src/lib/shim/shim_syscall.h](src/lib/shim/shim_syscall.h)
- [src/lib/shim/src/clone.rs](src/lib/shim/src/clone.rs)
- [src/lib/shim/src/lib.rs](src/lib/shim/src/lib.rs)
- [src/lib/shim/src/signals.rs](src/lib/shim/src/signals.rs)
- [src/lib/shim/src/syscall.rs](src/lib/shim/src/syscall.rs)
- [src/main/host/managed_thread.rs](src/main/host/managed_thread.rs)

</details>



## Purpose and Scope

The shim library is a dynamic library loaded into managed processes via `LD_PRELOAD` that enables Shadow to intercept and emulate system calls. It provides the bridge between application code running in managed processes and Shadow's simulation engine. This page documents the shim's architecture, initialization sequence, IPC protocol, shared memory hierarchy, and signal handling mechanisms.

For information about how Shadow handles individual syscalls once they are intercepted, see [System Call Handler Implementation](#3.2). For the overall syscall interception architecture, see [System Call Interception](#3).

---

## Shim Library Architecture

The shim library (`libshadow_shim.so`) is a hybrid C and Rust dynamic library that gets loaded into every managed process via the `LD_PRELOAD` environment variable. It operates in two execution contexts:

- **Shadow Context** (`EXECUTION_CONTEXT_SHADOW`): When the shim is executing its own code
- **Application Context** (`EXECUTION_CONTEXT_APPLICATION`): When application code is running

```mermaid
graph TB
    subgraph "Managed Process Address Space"
        App["Application Code<br/>(e.g., tor)"]
        Shim["Shim Library<br/>libshadow_shim.so"]
        Libc["System Libraries<br/>(libc, etc.)"]
        
        App -->|function calls| Libc
        App -->|syscall| Seccomp
        Libc -->|syscall instruction| Seccomp
        
        Seccomp["Seccomp Filter"]
        Seccomp -->|SIGSYS signal| SigHandler["_shim_seccomp_handle_sigsys"]
        
        SigHandler --> ShimSyscall["shim_syscall"]
        ShimSyscall --> Decision{Decision}
        
        Decision -->|Local handling| ShimSys["shim_sys_handle_syscall_locally<br/>(clock_gettime, etc.)"]
        Decision -->|Emulated| ShimEmulated["shim_emulated_syscallv<br/>(via IPC)"]
        Decision -->|Native| ShimNative["shim_native_syscallv<br/>(direct syscall)"]
        
        SigHandler -.part of.-> Shim
        ShimSyscall -.part of.-> Shim
        ShimSys -.part of.-> Shim
        ShimEmulated -.part of.-> Shim
        ShimNative -.part of.-> Shim
    end
    
    ShimEmulated <-->|IPC events| ShadowProc["Shadow Process"]
```

**Shim Library Components:**
- **Seccomp filter setup**: Traps syscalls outside shim code
- **Syscall routing logic**: Decides how to handle each syscall
- **IPC communication**: Sends syscall events to Shadow
- **Shared memory access**: Reads simulation state
- **Signal handlers**: Manages signal delivery to application

Sources: [src/lib/shim/shim_seccomp.c:35-69](), [src/lib/shim/shim_syscall.c:37-62](), [src/lib/shim/src/lib.rs:52-129]()

---

## Initialization Sequence

The shim initialization occurs in multiple phases during process startup. The entry point is `shim_ensure_init()`, which ensures initialization happens exactly once per process.

```mermaid
sequenceDiagram
    participant Shadow
    participant ManagedProc as "Managed Process"
    participant Shim
    
    Shadow->>ManagedProc: posix_spawn with LD_PRELOAD
    activate ManagedProc
    Note over ManagedProc: Dynamic linker loads shim
    
    ManagedProc->>Shim: First API call triggers init
    activate Shim
    
    Shim->>Shim: shim_ensure_init
    Shim->>Shim: init_process (once per process)
    Shim->>Shim: _shim_parent_init_preload
    
    Note over Shim: Initialize IPC channel
    Shim->>Shim: _shim_parent_init_ipc
    Shim->>Shadow: Read IPC shmem block from stdin
    
    Note over Shim: Wait for Shadow to be ready
    Shim->>Shadow: ShimEventStartReq (via IPC)
    Shadow-->>Shim: ShimEventStartRes
    
    Note over Shim: Initialize shared memory
    Shim->>Shim: _shim_parent_init_host_shm
    Shim->>Shim: _shim_parent_init_manager_shm
    Shim->>Shim: _shim_parent_init_logging
    
    Note over Shim: Setup signal handling
    Shim->>Shim: _shim_init_signal_stack
    Shim->>Shim: _shim_init_death_signal
    
    Note over Shim: Setup memory manager
    Shim->>Shim: _shim_parent_init_memory_manager
    Shadow->>Shadow: Remap process stack
    
    Note over Shim: Setup syscall interception
    Shim->>Shim: _shim_parent_init_insn_emu
    Shim->>Shim: _shim_parent_init_seccomp
    Shim->>Shim: Install seccomp filter
    Shim->>Shim: Install SIGSYS handler
    
    deactivate Shim
    Shim-->>ManagedProc: Return from init
    deactivate ManagedProc
```

**Initialization Steps:**

1. **IPC Setup** (`_shim_parent_init_ipc`): Read serialized IPC shared memory block from stdin
2. **Start Handshake**: Exchange `StartReq`/`StartRes` events with Shadow
3. **Shared Memory**: Initialize pointers to Manager, Host, Process, and Thread shared memory
4. **Logging**: Configure shim logger using settings from shared memory
5. **Signal Stack**: Allocate alternate signal stack for signal handlers
6. **Death Signal**: Set `PR_SET_PDEATHSIG` to ensure child dies if Shadow exits
7. **Memory Manager**: Notify Shadow to remap the process stack
8. **Instruction Emulation**: Initialize CPUID and RDTSC emulation
9. **Seccomp Filter**: Install BPF filter to trap syscalls outside shim code

Sources: [src/lib/shim/shim.c:116-136](), [src/lib/shim/src/lib.rs:564-579](), [src/lib/shim/src/lib.rs:584-643]()

---

## IPC Protocol and Event Communication

Communication between the shim and Shadow uses bidirectional channels in shared memory. Each thread has its own IPC channel represented by an `IPCData` structure.

### IPC Event Types

```mermaid
graph LR
    subgraph "ShimEventToShadow (Plugin → Shadow)"
        STS1["StartReq"]
        STS2["Syscall"]
        STS3["SyscallComplete"]
        STS4["AddThreadRes"]
        STS5["ProcessDeath"]
    end
    
    subgraph "ShimEventToShim (Shadow → Plugin)"
        STSh1["StartRes"]
        STSh2["Syscall"]
        STSh3["SyscallComplete"]
        STSh4["SyscallDoNative"]
        STSh5["AddThreadReq"]
    end
    
    STS1 -.response.-> STSh1
    STS2 -.response.-> STSh3
    STS2 -.or.-> STSh4
    STSh2 -.response.-> STS3
    STSh5 -.response.-> STS4
```

**Event Flow Patterns:**

| Event Pattern | From | To | Purpose |
|--------------|------|-----|---------|
| **StartReq → StartRes** | Shim → Shadow → Shim | Process startup | Thread initialization handshake |
| **Syscall → SyscallComplete** | Shim → Shadow → Shim | Syscall emulation | Shadow emulates the syscall |
| **Syscall → SyscallDoNative** | Shim → Shadow → Shim | Native execution | Shadow tells shim to execute natively |
| **Syscall → Syscall → SyscallComplete** | Shadow → Shim → Shadow | Nested syscall | Shadow needs shim to make a syscall |
| **AddThreadReq → AddThreadRes** | Shadow → Shim → Shadow | Thread creation | Clone syscall creates new thread |

Sources: [src/lib/shadow-shim-helper-rs/src/shim_event.rs:1-124](), [src/lib/shim/src/syscall.rs:62-180]()

### Syscall Emulation Flow

```mermaid
sequenceDiagram
    participant App as "Application"
    participant Seccomp as "Seccomp Filter"
    participant Shim as "Shim (SIGSYS handler)"
    participant IPC as "IPC Channel"
    participant Shadow as "Shadow"
    
    App->>Seccomp: syscall instruction
    Seccomp->>Shim: SIGSYS signal
    activate Shim
    
    alt Can handle locally?
        Shim->>Shim: shim_sys_handle_syscall_locally
        Note over Shim: clock_gettime, time, etc.
        Shim-->>App: Return result
    else Need Shadow
        Shim->>IPC: Send ShimEventSyscall
        IPC->>Shadow: Deliver event
        activate Shadow
        Shadow->>Shadow: SyscallHandler::syscall
        
        alt Emulated
            Shadow->>IPC: Send ShimEventSyscallComplete
            IPC->>Shim: Deliver result
        else Execute Natively
            Shadow->>IPC: Send ShimEventSyscallDoNative
            IPC->>Shim: Deliver instruction
            Shim->>Shim: shim_native_syscallv
            Shim->>Seccomp: syscall from shim code
            Note over Seccomp: Allowed by filter
        end
        
        deactivate Shadow
        Shim-->>App: Return result
    end
    deactivate Shim
```

Sources: [src/lib/shim/shim_syscall.c:37-70](), [src/lib/shim/src/syscall.rs:62-180]()

---

## Shared Memory Hierarchy

The shim and Shadow communicate through a four-level shared memory hierarchy. Each level contains state relevant to its scope and is accessed through typed shared memory blocks.

```mermaid
graph TD
    Manager["ManagerShmem<br/>Process-independent global config"]
    Host["HostShmem<br/>Per-simulated-host state"]
    Process["ProcessShmem<br/>Per-process state"]
    Thread["ThreadShmem<br/>Per-thread state"]
    
    Host -->|"contains serialized<br/>reference"| Manager
    Process -->|"contains serialized<br/>reference"| Host
    Thread -->|"references via<br/>Root"| Process
    
    Host -->|"protected by"| HostLock["HostShmemProtected<br/>(mutex-guarded)"]
    Process -->|"protected by"| ProcessProt["ProcessShmemProtected<br/>(RootedRefCell)"]
    Thread -->|"protected by"| ThreadProt["ThreadShmemProtected<br/>(RootedRefCell)"]
```

### Shared Memory Contents

**ManagerShmem** (Global Configuration):
- `log_start_time_micros`: Base time for log timestamps
- `native_preemption_config`: Config for preempting managed code
- `emulate_cpuid`: Whether to emulate CPUID instruction

**HostShmem** (Per-Host State):
- `host_id`: Unique identifier for this simulated host
- `sim_time`: Current simulation time (atomic)
- `tsc_hz`: CPU frequency for RDTSC emulation
- `shadow_pid`: Native PID of Shadow process
- `model_unblocked_syscall_latency`: Whether to model CPU time
- `unblocked_syscall_latency`: Time per unblocked syscall
- `max_unapplied_cpu_latency`: Threshold for yielding to Shadow
- `protected`: Mutex-protected section containing:
  - `unapplied_cpu_latency`: Accumulated CPU time
  - `max_runahead_time`: Time limit for this execution window
  - `root`: Root for `RootedRefCell` access

**ProcessShmem** (Per-Process State):
- `host_shmem`: Serialized reference to HostShmem
- `strace_fd`: Optional file descriptor for strace logging
- `protected`: Contains (accessed via Root):
  - `pending_signals`: Process-directed pending signals
  - `pending_standard_siginfos`: Signal info for standard signals
  - `signal_actions`: Signal handlers for all signals

**ThreadShmem** (Per-Thread State):
- `tid`: Native thread ID
- `protected`: Contains (accessed via Root):
  - `pending_signals`: Thread-directed pending signals
  - `pending_standard_siginfos`: Signal info for standard signals
  - `blocked_signals`: Thread's signal mask
  - `sigaltstack`: Alternate signal stack configuration

Sources: [src/lib/shadow-shim-helper-rs/src/shim_shmem.rs:49-419](), [src/lib/shim/src/lib.rs:265-441]()

### Accessing Shared Memory

```mermaid
graph TB
    subgraph "Shim Access Pattern"
        ShimCode["Shim Code"]
        ShimCode -->|"global_host_shmem::get()"| HostBlock["HostShmem Block"]
        ShimCode -->|"tls_process_shmem::with()"| ProcessBlock["ProcessShmem Block"]
        ShimCode -->|"tls_thread_shmem::with()"| ThreadBlock["ThreadShmem Block"]
        
        HostBlock -->|".protected().lock()"| HostLock["HostShmemProtected"]
        ProcessBlock -->|".protected.borrow(&root)"| ProcessProt["ProcessShmemProtected"]
        ThreadBlock -->|".protected.borrow(&root)"| ThreadProt["ThreadShmemProtected"]
    end
    
    subgraph "Shadow Access Pattern"
        ShadowCode["Shadow Code"]
        ShadowCode -->|"Host::shim_shmem()"| HostBlock2["HostShmem Block"]
        ShadowCode -->|"Process::shmem()"| ProcessBlock2["ProcessShmem Block"]
        ShadowCode -->|"Thread::shmem()"| ThreadBlock2["ThreadShmem Block"]
    end
```

Sources: [src/lib/shim/src/lib.rs:319-441](), [src/lib/shadow-shim-helper-rs/src/shim_shmem.rs:435-717]()

---

## Seccomp Filter and Syscall Interception

The shim uses a seccomp BPF filter to intercept syscalls made by application code while allowing syscalls from the shim itself to execute natively.

### Seccomp Filter Logic

```mermaid
graph TD
    Start["Syscall Instruction"] --> LoadNum["Load syscall number"]
    
    LoadNum --> CheckSigreturn{"syscall ==<br/>rt_sigreturn?"}
    CheckSigreturn -->|Yes| Allow1["Allow"]
    CheckSigreturn -->|No| CheckIP["Load instruction<br/>pointer (IP)"]
    
    CheckIP --> CheckIPHigh1{"IP_high ><br/>text_end_high?"}
    CheckIPHigh1 -->|Yes| Trap1["Trap (SIGSYS)"]
    CheckIPHigh1 -->|No| CheckIPHigh2{"IP_high ==<br/>text_end_high?"}
    
    CheckIPHigh2 -->|Yes| CheckIPLow1{"IP_low >=<br/>text_end_low?"}
    CheckIPLow1 -->|Yes| Trap2["Trap (SIGSYS)"]
    CheckIPLow1 -->|No| CheckIPHigh3
    
    CheckIPHigh2 -->|No| CheckIPHigh3{"IP_high <<br/>text_start_high?"}
    CheckIPHigh3 -->|Yes| Trap3["Trap (SIGSYS)"]
    CheckIPHigh3 -->|No| CheckIPHigh4{"IP_high ==<br/>text_start_high?"}
    
    CheckIPHigh4 -->|Yes| CheckIPLow2{"IP_low <<br/>text_start_low?"}
    CheckIPLow2 -->|Yes| Trap4["Trap (SIGSYS)"]
    CheckIPLow2 -->|No| Allow2["Allow"]
    
    CheckIPHigh4 -->|No| Allow3["Allow"]
```

**Filter Behavior:**
1. **Always allow `rt_sigreturn`**: Required to return from signal handlers
2. **Check if IP is within shim's `.text` section**: Syscalls from shim code are allowed
3. **Trap all other syscalls**: Deliver SIGSYS signal to shim handler

The filter determines the shim's text section boundaries by parsing `/proc/self/maps` during initialization.

Sources: [src/lib/shim/shim_seccomp.c:108-269]()

### SIGSYS Signal Handler

When a syscall is trapped, the kernel delivers a SIGSYS signal. The shim's handler `_shim_seccomp_handle_sigsys` extracts syscall arguments from the `ucontext_t` and routes them through `shim_syscall()`.

**Signal Handler Flow:**
1. Extract syscall number and arguments from `ucontext_t->uc_mcontext.gregs`
2. Call `shim_syscall(ctx, prev_ctx, n, arg1, ..., arg6)`
3. Write return value to `ctx->uc_mcontext.gregs[REG_RAX]`
4. Return from signal handler (application resumes)

Sources: [src/lib/shim/shim_seccomp.c:35-69]()

---

## Signal Handling Architecture

The shim intercepts and emulates signal delivery to maintain control over managed process execution and ensure signals are delivered deterministically according to simulation time.

### Signal Processing Flow

```mermaid
sequenceDiagram
    participant Shadow
    participant Shim
    participant App
    
    Note over Shadow: Signal arrives (e.g., tgkill)
    Shadow->>Shadow: Store in ProcessShmem or ThreadShmem
    Shadow->>Shim: Resume thread execution
    
    activate Shim
    Shim->>Shim: process_signals()
    
    loop For each unblocked pending signal
        Shim->>Shim: Take signal from shmem
        Shim->>Shim: Get signal action
        
        alt Handler is SIG_IGN
            Note over Shim: Ignore
        else Handler is SIG_DFL
            alt Default action is TERM/CORE
                Shim->>Shim: die_with_fatal_signal
                Shim->>App: Deliver real signal
            end
        else Handler is custom
            Shim->>Shim: Setup SIGUSR1_SIGINFO
            Shim->>Shim: Update blocked_signals
            
            alt SA_ONSTACK
                Shim->>Shim: Switch to sigaltstack
            end
            
            Shim->>Shim: Install SIGUSR1 handler
            Shim->>Shim: tgkill(self, SIGUSR1)
            Note over Shim: Kernel delivers SIGUSR1
            
            Shim->>Shim: handle_sigusr1
            activate Shim
            Shim->>App: Call managed signal handler
            deactivate Shim
            
            Shim->>Shim: Restore blocked_signals
            Shim->>Shim: Restore sigaltstack
        end
    end
    
    deactivate Shim
```

**Key Mechanisms:**

1. **Signal Storage**: Signals are stored in shared memory (`ProcessShmem::pending_signals` or `ThreadShmem::pending_signals`)
2. **Native Delivery via SIGUSR1**: The shim uses a native SIGUSR1 to let the kernel create a proper signal context
3. **Stack Switching**: Honors `SA_ONSTACK` by temporarily switching native sigaltstack
4. **Signal Masking**: Updates blocked signals according to `sigaction::sa_mask` and `SA_NODEFER`
5. **Execution Context**: Switches to `Application` context before calling managed handler

Sources: [src/lib/shim/src/signals.rs:109-345]()

### Signal Stack Allocation

Each thread has its own alternate signal stack allocated by the shim to ensure signal handlers have sufficient stack space:

```mermaid
graph LR
    subgraph "Signal Stack Memory Layout"
        Guard["Guard Page<br/>(4KB, PROT_NONE)"]
        Usable["Usable Stack<br/>(100KB+)"]
        
        Guard -->|"mprotect"| Usable
    end
    
    ThreadInit["Thread Init"] -->|"_shim_init_signal_stack"| Alloc["mmap 104KB"]
    Alloc --> Guard
    ThreadExit["Thread Exit"] -->|"shim_freeSignalStack"| Free["munmap"]
```

Sources: [src/lib/shim/src/lib.rs:155-263]()

---

## Thread Creation and Clone Handling

When a managed process creates a new thread via `clone()`, the shim intercepts it and coordinates with Shadow to create a managed thread.

### Clone Syscall Flow

```mermaid
sequenceDiagram
    participant App as "Application"
    participant Shim as "Shim (Parent Thread)"
    participant Shadow as "Shadow"
    participant NewShim as "Shim (Child Thread)"
    
    App->>Shim: clone() syscall trapped
    Shim->>Shadow: ShimEventSyscall(clone)
    
    activate Shadow
    Shadow->>Shadow: Handle clone in SyscallHandler
    Shadow->>Shadow: Allocate child IPCData
    Shadow->>Shim: ShimEventAddThreadReq
    deactivate Shadow
    
    activate Shim
    
    alt CLONE_THREAD
        Note over Shim: Create thread in same process
        Shim->>Shim: do_clone_thread (in asm block)
        Shim->>Shim: Native clone syscall
        
        par Parent Thread
            Shim->>Shadow: ShimEventAddThreadRes(child_tid)
            Shadow-->>Shim: Wait for child init
        and Child Thread
            activate NewShim
            NewShim->>NewShim: Initialize on child stack
            NewShim->>NewShim: tls_ipc::set(ipc_block)
            NewShim->>NewShim: init_thread()
            NewShim->>Shadow: ShimEventStartReq
            Shadow-->>NewShim: ShimEventStartRes
            NewShim->>NewShim: set_context(ctx)
            Note over NewShim: Jump to original clone point
            deactivate NewShim
        end
    else !CLONE_THREAD
        Note over Shim: Create new process (fork)
        Shim->>Shim: do_clone_process
        Shim->>Shim: Native clone syscall (CLONE_PARENT)
        
        par Parent Thread
            Shim->>Shadow: ShimEventAddThreadRes(child_pid)
        and Child Process
            activate NewShim
            NewShim->>NewShim: SHIM_TLS.fork_from(parent_key)
            NewShim->>NewShim: tls_ipc::set(ipc_block)
            NewShim->>NewShim: _shim_child_process_init_preload
            deactivate NewShim
        end
    end
    deactivate Shim
```

**Clone Handling Details:**

1. **AddThreadReq Event**: Shadow sends child's IPC block and clone parameters
2. **Stack Setup**: For `CLONE_THREAD`, child's context and IPC block are copied to child stack
3. **Assembly Block**: Uses inline assembly to make native clone syscall and initialize child
4. **Child Initialization**: Child thread initializes IPC, runs `init_thread()`, sends `StartReq`
5. **Context Restoration**: Child jumps to original clone point with `rax=0` (child return value)

**Fork vs Thread Creation:**
- With `CLONE_THREAD`: Creates thread in same process, shares memory
- Without `CLONE_THREAD`: Creates new process (fork), requires `CLONE_PARENT` so Shadow is parent

Sources: [src/lib/shim/src/clone.rs:217-365](), [src/main/host/managed_thread.rs:356-432]()

---

## Local Syscall Handling

Some syscalls are handled entirely within the shim without communicating with Shadow. This is an optimization to avoid IPC overhead for frequently-called syscalls that can be satisfied from shared memory.

**Locally Handled Syscalls:**

| Syscall | Implementation | Data Source |
|---------|----------------|-------------|
| `clock_gettime` | Read `sim_time` from HostShmem | `shimshmem_getEmulatedTime(host_shmem)` |
| `time` | Read `sim_time` from HostShmem | Same as `clock_gettime` |
| `gettimeofday` | Read `sim_time` from HostShmem | Same as `clock_gettime` |
| `sched_yield` | No-op (Shadow handles scheduling) | None |

**CPU Latency Modeling:**

When `model_unblocked_syscall_latency` is enabled, the shim accumulates CPU time for locally-handled syscalls:

1. Increment `unapplied_cpu_latency` by syscall latency
2. If `unapplied_cpu_latency > max_unapplied_cpu_latency`:
   - If `sim_time + unapplied_cpu_latency <= max_runahead_time`: Update `sim_time` locally
   - Otherwise: Yield to Shadow via `SHADOW_SYSCALL_NUM_SHADOW_YIELD`

This mechanism prevents busy loops in application code from consuming all available runahead time without yielding to Shadow.

Sources: [src/lib/shim/shim_sys.c:60-226]()

---

## Execution Context Management

The shim tracks whether code is currently executing in the shim (`EXECUTION_CONTEXT_SHADOW`) or in application code (`EXECUTION_CONTEXT_APPLICATION`). This controls:

1. **Syscall routing**: Application syscalls are intercepted; shim syscalls are native
2. **Preemption**: Only application code can be preempted
3. **State access**: Certain shim state is only accessible in shadow context

**Context Switching:**

```rust
// Enter shadow context with automatic restoration
let _guard = ExecutionContext::Shadow.enter();
// ... shim code ...
// guard dropped, restores previous context

// Or manual switching
let prev = ExecutionContext::Shadow.enter_without_restorer();
// ... shim code ...
ExecutionContext::enter_without_restorer(&prev);
```

The execution context is stored in thread-local storage and automatically managed by the `ExecutionContextRestorer` guard.

Sources: [src/lib/shim/src/lib.rs:52-149]()

---

# Page: System Call Handler Implementation

# System Call Handler Implementation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/main/host/descriptor/descriptor_table.rs](src/main/host/descriptor/descriptor_table.rs)
- [src/main/host/syscall/handler/eventfd.rs](src/main/host/syscall/handler/eventfd.rs)
- [src/main/host/syscall/handler/fcntl.rs](src/main/host/syscall/handler/fcntl.rs)
- [src/main/host/syscall/handler/ioctl.rs](src/main/host/syscall/handler/ioctl.rs)
- [src/main/host/syscall/handler/mod.rs](src/main/host/syscall/handler/mod.rs)
- [src/main/host/syscall/handler/random.rs](src/main/host/syscall/handler/random.rs)
- [src/main/host/syscall/handler/sched.rs](src/main/host/syscall/handler/sched.rs)
- [src/main/host/syscall/handler/sysinfo.rs](src/main/host/syscall/handler/sysinfo.rs)
- [src/main/host/syscall/handler/time.rs](src/main/host/syscall/handler/time.rs)
- [src/main/host/syscall/handler/unistd.rs](src/main/host/syscall/handler/unistd.rs)
- [src/main/host/syscall/protected.c](src/main/host/syscall/protected.c)
- [src/main/host/syscall/protected.h](src/main/host/syscall/protected.h)

</details>



This document covers Shadow's system call handler implementation, which processes intercepted system calls from managed processes and either emulates them within the simulation or passes them through to the host OS. The handler is responsible for maintaining simulation state, managing blocking operations, and ensuring deterministic execution.

For information about how system calls are initially intercepted from managed processes, see [Shim Library and Process Interposition](#3.1). For details about how file descriptors and network operations are managed, see [Socket and Descriptor Management](#4.1).

## Overview

Shadow's syscall handler serves as the central processing unit for all intercepted system calls. When a managed process makes a system call, it is intercepted by the shim library and forwarded to the appropriate `SyscallHandler` instance. The handler then determines whether to emulate the syscall within Shadow's simulation environment, delegate to legacy C code, or pass it through to the native Linux kernel.

## Core Architecture

### SyscallHandler Structure

The `SyscallHandler` struct maintains per-thread state and orchestrates syscall processing:

```mermaid
graph TB
    subgraph "SyscallHandler Components"
        HANDLER["SyscallHandler"]
        CONTEXT["SyscallContext"]
        BLOCKED["blocked_syscall: Option&lt;SyscallNum&gt;"]
        PENDING["pending_result: Option&lt;SyscallResult&gt;"]
        EPOLL["epoll: SendPointer&lt;c::Epoll&gt;"]
        COUNTER["syscall_counter: Option&lt;Counter&gt;"]
        PERF["perf_duration_*: Duration"]
    end
    
    subgraph "Context Objects"
        THREAD_CTX["ThreadContext"]
        HOST["Host"]
        PROCESS["Process"] 
        THREAD["Thread"]
    end
    
    HANDLER --> CONTEXT
    CONTEXT --> THREAD_CTX
    THREAD_CTX --> HOST
    THREAD_CTX --> PROCESS
    THREAD_CTX --> THREAD
    
    HANDLER --> BLOCKED
    HANDLER --> PENDING
    HANDLER --> EPOLL
    HANDLER --> COUNTER
    HANDLER --> PERF
```

Sources: [src/main/host/syscall/handler/mod.rs:62-91]()

### Syscall Processing Flow

The main syscall processing follows this sequence:

```mermaid
sequenceDiagram
    participant App as "Managed Process"
    participant Shim as "Shim Library"
    participant Handler as "SyscallHandler"
    participant Dispatch as "run_handler"
    participant Impl as "Specific Handler"
    
    App->>Shim: System call
    Shim->>Handler: syscall(ctx, args)
    Handler->>Handler: Validate context
    Handler->>Handler: Check if previously blocked
    Handler->>Dispatch: run_handler(ctx, args)
    Dispatch->>Impl: Specific syscall handler
    Impl-->>Dispatch: SyscallResult
    Dispatch-->>Handler: SyscallResult
    Handler->>Handler: Handle blocking/signals
    Handler->>Handler: Manage CPU latency
    Handler-->>Shim: Final result
    Shim-->>App: Return value
```

Sources: [src/main/host/syscall/handler/mod.rs:116-332]()

## Syscall Dispatch Mechanism

### Handler Registration

Syscalls are dispatched through a large match statement that maps syscall numbers to handler functions:

```mermaid
graph TD
    subgraph "Syscall Categories"
        SHADOW_HANDLED["Shadow-Handled Syscalls<br/>accept, bind, read, write, etc."]
        SHADOW_SPECIFIC["Shadow-Specific Syscalls<br/>hostname_to_addr_ipv4, etc."]
        SHIM_ONLY["Shim-Only Syscalls<br/>clock_gettime, gettimeofday"]
        NATIVE_LINUX["Native Linux Syscalls<br/>access, arch_prctl, etc."]
        UNSUPPORTED["Unsupported Syscalls<br/>Returns ENOSYS"]
    end
    
    SYSCALL_NUM["SyscallNum"] --> SHADOW_HANDLED
    SYSCALL_NUM --> SHADOW_SPECIFIC
    SYSCALL_NUM --> SHIM_ONLY
    SYSCALL_NUM --> NATIVE_LINUX
    SYSCALL_NUM --> UNSUPPORTED
    
    SHADOW_HANDLED --> RUST_IMPL["Rust Implementation"]
    SHADOW_HANDLED --> LEGACY_C["Legacy C Implementation"]
    SHADOW_SPECIFIC --> RUST_IMPL
    SHIM_ONLY --> PANIC["panic!()"]
    NATIVE_LINUX --> NATIVE_ERR["SyscallError::Native"]
    UNSUPPORTED --> ENOSYS["Errno::ENOSYS"]
```

Sources: [src/main/host/syscall/handler/mod.rs:368-641]()

### Handler Function Traits

The `SyscallHandlerFn` trait provides type-safe function signatures for syscall handlers:

| Trait Implementation | Function Signature | Example |
|---------------------|-------------------|---------|
| `SyscallHandlerFn<()>` | `fn(&mut SyscallContext) -> Result<T, E>` | `getpid` |
| `SyscallHandlerFn<(T1,)>` | `fn(&mut SyscallContext, T1) -> Result<T, E>` | `close(fd)` |
| `SyscallHandlerFn<(T1, T2)>` | `fn(&mut SyscallContext, T1, T2) -> Result<T, E>` | `read(fd, buf)` |
| `SyscallHandlerFn<(T1, T2, T3)>` | `fn(&mut SyscallContext, T1, T2, T3) -> Result<T, E>` | `write(fd, buf, len)` |

Sources: [src/main/host/syscall/handler/mod.rs:743-881]()

## Blocking and Resumption

### State Management

Syscalls that need to block (e.g., waiting for I/O) use a sophisticated state management system:

```mermaid
stateDiagram-v2
    [*] --> Initial
    Initial --> Processing: syscall()
    Processing --> Completed: Success
    Processing --> Blocked: SyscallError::Blocked
    Processing --> Failed: Other Error
    
    Blocked --> WaitingForCondition: Set blocked_syscall
    WaitingForCondition --> Resumed: Condition met
    Resumed --> Processing: syscall() again
    
    Completed --> CheckLatency: Check CPU latency
    CheckLatency --> IncrementTime: Within runahead
    CheckLatency --> RescheduleThread: Exceeds runahead
    RescheduleThread --> WaitingForCondition: Store pending_result
    
    IncrementTime --> [*]
    Completed --> [*]
    Failed --> [*]
```

Sources: [src/main/host/syscall/handler/mod.rs:125-148](), [src/main/host/syscall/handler/mod.rs:323-331]()

### CPU Latency Modeling

Shadow models CPU latency for non-blocking syscalls to advance simulation time:

```mermaid
graph TB
    subgraph "CPU Latency Handling"
        SYSCALL_COMPLETE["Syscall Completes"]
        CHECK_LATENCY["Check model_unblocked_syscall_latency"]
        ADD_LATENCY["Add unblocked_syscall_latency"]
        CHECK_MAX["unapplied_cpu_latency > max?"]
        CALC_TIME["new_time = current + latency"]
        CHECK_RUNAHEAD["new_time <= max_runahead?"]
        INCREMENT["Worker::set_current_time()"]
        RESCHEDULE["Reschedule thread"]
        STORE_RESULT["Store pending_result"]
    end
    
    SYSCALL_COMPLETE --> CHECK_LATENCY
    CHECK_LATENCY -->|Yes| ADD_LATENCY
    CHECK_LATENCY -->|No| INCREMENT
    ADD_LATENCY --> CHECK_MAX
    CHECK_MAX -->|Yes| CALC_TIME
    CHECK_MAX -->|No| INCREMENT
    CALC_TIME --> CHECK_RUNAHEAD
    CHECK_RUNAHEAD -->|Yes| INCREMENT
    CHECK_RUNAHEAD -->|No| RESCHEDULE
    RESCHEDULE --> STORE_RESULT
```

Sources: [src/main/host/syscall/handler/mod.rs:271-321]()

## Legacy C Integration

### C-Rust Interoperability

Shadow maintains compatibility with legacy C syscall handlers through FFI:

```mermaid
graph LR
    subgraph "Rust Handler"
        RUST_HANDLER["SyscallHandler::run_handler"]
        LEGACY_CALL["Self::legacy_syscall()"]
        C_FUNCTION["LegacySyscallFn"]
    end
    
    subgraph "C Handler" 
        C_IMPL["syscallhandler_*"]
        C_VALIDATION["_syscallhandler_validateLegacyFile"]
        C_DESCRIPTOR["LegacyFile operations"]
    end
    
    RUST_HANDLER --> LEGACY_CALL
    LEGACY_CALL --> C_FUNCTION
    C_FUNCTION --> C_IMPL
    C_IMPL --> C_VALIDATION
    C_IMPL --> C_DESCRIPTOR
```

Sources: [src/main/host/syscall/handler/mod.rs:58-59](), [src/main/host/syscall/handler/mod.rs:684-707](), [src/main/host/syscall/protected.h:24-47]()

### Descriptor Type Handling

The handler supports both new Rust descriptors and legacy C descriptors:

| Descriptor Type | Handler Location | Examples |
|----------------|------------------|----------|
| `CompatFile::New` | Rust implementation | Pipes, EventFd, new sockets |
| `CompatFile::Legacy` | C implementation via FFI | Regular files, legacy sockets |

Sources: [src/main/host/syscall/handler/unistd.rs:208-217](), [src/main/host/syscall/handler/fcntl.rs:47-60]()

## Descriptor Management Integration

### Descriptor Table Operations

The handler integrates closely with Shadow's descriptor table for file descriptor management:

```mermaid
graph TB
    subgraph "Descriptor Operations"
        GET_DESC["get_descriptor()"]
        GET_DESC_MUT["get_descriptor_mut()"]
        REGISTER["descriptor_table.register_descriptor()"]
        DEREGISTER["descriptor_table.deregister_descriptor()"]
        VALIDATE["Validate fd bounds"]
    end
    
    subgraph "Descriptor Table"
        DT["DescriptorTable"]
        HANDLE["DescriptorHandle"]
        DESC["Descriptor"]
        FILE["CompatFile"]
    end
    
    GET_DESC --> DT
    GET_DESC_MUT --> DT
    REGISTER --> DT
    DEREGISTER --> DT
    
    DT --> HANDLE
    HANDLE --> DESC
    DESC --> FILE
    
    VALIDATE --> GET_DESC
    VALIDATE --> GET_DESC_MUT
```

Sources: [src/main/host/syscall/handler/mod.rs:654-681](), [src/main/host/descriptor/descriptor_table.rs:118-126]()

## Error Handling and Validation

### Syscall Result Types

The handler uses a structured error system for consistent syscall results:

| Result Type | Usage | Examples |
|-------------|-------|----------|
| `Ok(SyscallReg)` | Successful syscall | Return value or file descriptor |
| `SyscallError::Failed` | Standard errno | `EBADF`, `EINVAL`, `EPERM` |
| `SyscallError::Native` | Pass to native kernel | File system operations |
| `SyscallError::Blocked` | Async operation | Network I/O, timers |

Sources: [src/main/host/syscall/handler/mod.rs:202-210](), [src/main/host/syscall/handler/mod.rs:244-254]()

### Signal Interruption

The handler checks for pending signals that can interrupt blocking syscalls:

```mermaid
graph TB
    BLOCKING["Syscall would block"]
    CHECK_SIGNAL["Check unblocked_signal_pending()"]
    HAS_SIGNAL["Signal pending?"]
    RETURN_EINTR["Return SyscallError::Interrupted"]
    RETURN_BLOCKED["Return SyscallError::Blocked"]
    
    BLOCKING --> CHECK_SIGNAL
    CHECK_SIGNAL --> HAS_SIGNAL
    HAS_SIGNAL -->|Yes| RETURN_EINTR
    HAS_SIGNAL -->|No| RETURN_BLOCKED
```

Sources: [src/main/host/syscall/handler/mod.rs:244-254]()

## Performance and Monitoring

### Syscall Counting and Timing

The handler includes comprehensive performance monitoring:

```mermaid
graph LR
    subgraph "Performance Tracking"
        COUNTER["syscall_counter: Counter"]
        TOTAL_COUNT["num_syscalls: u64"]
        CURRENT_TIME["perf_duration_current"]
        TOTAL_TIME["perf_duration_total"]
    end
    
    subgraph "Reporting"
        DROP_IMPL["Drop implementation"]
        WORKER_COUNTS["Worker::add_syscall_counts()"]
        LOG_OUTPUT["Debug logging"]
    end
    
    COUNTER --> DROP_IMPL
    TOTAL_COUNT --> DROP_IMPL
    TOTAL_TIME --> DROP_IMPL
    DROP_IMPL --> WORKER_COUNTS
    DROP_IMPL --> LOG_OUTPUT
```

Sources: [src/main/host/syscall/handler/mod.rs:69-91](), [src/main/host/syscall/handler/mod.rs:710-735]()

---

# Page: File Descriptor and I/O System

# File Descriptor and I/O System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/main/host/descriptor/descriptor_table.rs](src/main/host/descriptor/descriptor_table.rs)
- [src/main/host/descriptor/eventfd.rs](src/main/host/descriptor/eventfd.rs)
- [src/main/host/descriptor/mod.rs](src/main/host/descriptor/mod.rs)
- [src/main/host/descriptor/pipe.rs](src/main/host/descriptor/pipe.rs)
- [src/main/host/descriptor/shared_buf.rs](src/main/host/descriptor/shared_buf.rs)
- [src/main/host/descriptor/socket/abstract_unix_ns.rs](src/main/host/descriptor/socket/abstract_unix_ns.rs)
- [src/main/host/descriptor/socket/inet/legacy_tcp.rs](src/main/host/descriptor/socket/inet/legacy_tcp.rs)
- [src/main/host/descriptor/socket/inet/mod.rs](src/main/host/descriptor/socket/inet/mod.rs)
- [src/main/host/descriptor/socket/inet/tcp.rs](src/main/host/descriptor/socket/inet/tcp.rs)
- [src/main/host/descriptor/socket/inet/udp.rs](src/main/host/descriptor/socket/inet/udp.rs)
- [src/main/host/descriptor/socket/mod.rs](src/main/host/descriptor/socket/mod.rs)
- [src/main/host/descriptor/socket/netlink.rs](src/main/host/descriptor/socket/netlink.rs)
- [src/main/host/descriptor/socket/unix.rs](src/main/host/descriptor/socket/unix.rs)
- [src/main/host/syscall/handler/eventfd.rs](src/main/host/syscall/handler/eventfd.rs)
- [src/main/host/syscall/handler/fcntl.rs](src/main/host/syscall/handler/fcntl.rs)
- [src/main/host/syscall/handler/ioctl.rs](src/main/host/syscall/handler/ioctl.rs)
- [src/main/host/syscall/handler/mod.rs](src/main/host/syscall/handler/mod.rs)
- [src/main/host/syscall/handler/random.rs](src/main/host/syscall/handler/random.rs)
- [src/main/host/syscall/handler/sched.rs](src/main/host/syscall/handler/sched.rs)
- [src/main/host/syscall/handler/socket.rs](src/main/host/syscall/handler/socket.rs)
- [src/main/host/syscall/handler/sysinfo.rs](src/main/host/syscall/handler/sysinfo.rs)
- [src/main/host/syscall/handler/time.rs](src/main/host/syscall/handler/time.rs)
- [src/main/host/syscall/handler/unistd.rs](src/main/host/syscall/handler/unistd.rs)
- [src/main/host/syscall/mod.rs](src/main/host/syscall/mod.rs)
- [src/main/host/syscall/protected.c](src/main/host/syscall/protected.c)
- [src/main/host/syscall/protected.h](src/main/host/syscall/protected.h)
- [src/main/utility/byte_queue.rs](src/main/utility/byte_queue.rs)
- [src/main/utility/syscall.rs](src/main/utility/syscall.rs)
- [src/test/dup/test_dup.rs](src/test/dup/test_dup.rs)
- [src/test/eventfd/test_eventfd.rs](src/test/eventfd/test_eventfd.rs)
- [src/test/pipe/test_pipe.rs](src/test/pipe/test_pipe.rs)

</details>



## Purpose and Scope

This document describes Shadow's file descriptor and I/O abstraction system. It covers the complete descriptor management infrastructure including `DescriptorTable` for managing file descriptor mappings, the layered file abstraction (`Descriptor`, `CompatFile`, `OpenFile`, `File`), and the various file type implementations (pipes, eventfds, sockets, timerfds, epolls). 

For detailed information about specific file types:
- Socket implementations and network I/O: see [Socket and Descriptor Management](#4.1)
- Packet processing and TCP: see [Network Packet Processing](#4.2)
- Epoll event monitoring: see [Epoll Event Monitoring](#4.3)

For syscall interception and handling: see [System Call Interception](#3)

## Architecture Overview

Shadow implements a POSIX-compatible file descriptor system with multiple abstraction layers. Each layer serves a distinct purpose:

1. **DescriptorTable**: Maps integer file descriptors to `Descriptor` objects
2. **Descriptor**: Represents a file descriptor with flags (e.g., `FD_CLOEXEC`)
3. **CompatFile**: Compatibility layer supporting both Rust and legacy C implementations
4. **OpenFile**: POSIX file description (analogous to Linux `struct file`) with reference counting
5. **File**: Polymorphic enum wrapping specific file type implementations

This design separates concerns: descriptor numbering and flags are managed independently from file state and operations, while reference counting ensures proper cleanup when file descriptors are closed or duplicated.

**Sources:** [src/main/host/descriptor/mod.rs:1-685]()

## Descriptor Hierarchy

```mermaid
graph TB
    Thread["Thread"]
    DT["DescriptorTable<br/>BTreeMap&lt;DescriptorHandle, Descriptor&gt;"]
    DH["DescriptorHandle<br/>u32 wrapper"]
    Desc["Descriptor<br/>+ flags: DescriptorFlags"]
    CF["CompatFile enum"]
    OF["OpenFile<br/>Arc&lt;OpenFileInner&gt;"]
    LFC["LegacyFileCounter<br/>Arc&lt;CountedLegacyFileRef&gt;"]
    File["File enum"]
    
    Thread -->|"descriptor_table_borrow()"| DT
    DT -->|"get(fd)"| Desc
    DT -->|"key type"| DH
    Desc -->|"file: CompatFile"| CF
    CF -->|"New variant"| OF
    CF -->|"Legacy variant"| LFC
    OF -->|"inner_file()"| File
    
    File -->|"variants"| Pipe["Pipe"]
    File -->|"variants"| EventFd["EventFd"]
    File -->|"variants"| Socket["Socket"]
    File -->|"variants"| TimerFd["TimerFd"]
    File -->|"variants"| Epoll["Epoll"]
```

**Descriptor Management Flow**

The descriptor hierarchy enables Shadow to maintain both new Rust-based file implementations and legacy C implementations. When a syscall handler needs to access a file, it:

1. Borrows the thread's `DescriptorTable`
2. Looks up the `Descriptor` by file descriptor number
3. Extracts the `CompatFile` to determine if it's Rust or legacy C
4. For Rust files, accesses the inner `File` through `OpenFile`
5. Performs operations on the specific file type

**Sources:** [src/main/host/descriptor/mod.rs:161-685](), [src/main/host/descriptor/descriptor_table.rs:1-266]()

## DescriptorTable

The `DescriptorTable` manages the mapping from integer file descriptor numbers to `Descriptor` objects. It implements efficient allocation and reuse of file descriptor numbers.

### Key Components

| Field | Type | Purpose |
|-------|------|---------|
| `descriptors` | `BTreeMap<DescriptorHandle, Descriptor>` | Active file descriptors |
| `available_indices` | `BTreeSet<u32>` | Released descriptors available for reuse |
| `next_index` | `u32` | Next candidate descriptor number |

### Descriptor Allocation

```mermaid
graph LR
    Register["register_descriptor(desc)"]
    CheckAvail{"available_indices<br/>not empty?"}
    ReuseIdx["Reuse lowest<br/>available index"]
    FindNext["Search from<br/>next_index"]
    CheckMax{"index > FD_MAX?"}
    Insert["Insert into<br/>descriptors map"]
    Error["Return ENFILE"]
    
    Register --> CheckAvail
    CheckAvail -->|"Yes"| ReuseIdx
    CheckAvail -->|"No"| FindNext
    ReuseIdx --> Insert
    FindNext --> CheckMax
    CheckMax -->|"No"| Insert
    CheckMax -->|"Yes"| Error
```

The allocation strategy prioritizes reusing low-numbered file descriptors (as required by POSIX), while efficiently handling sparse descriptor spaces created by operations like `dup2()`.

**File Descriptor Limits**

Shadow enforces `FD_MAX = i32::MAX` as the maximum file descriptor number, since POSIX requires file descriptors to fit in `libc::c_int`.

**Sources:** [src/main/host/descriptor/descriptor_table.rs:13-266]()

### Core Operations

**Registration**

```rust
// Register descriptor at lowest available index
pub fn register_descriptor(&mut self, descriptor: Descriptor) 
    -> Result<DescriptorHandle, Errno>

// Register at specific index (used by dup2)
pub fn register_descriptor_with_fd(&mut self, descriptor: Descriptor, 
    fd: DescriptorHandle) -> Option<Descriptor>
```

When registering at a specific index with `register_descriptor_with_fd()`, if a descriptor already exists at that index, it is returned so the caller can close it.

**Deregistration**

```rust
pub fn deregister_descriptor(&mut self, fd: DescriptorHandle) 
    -> Option<Descriptor>
```

Deregistering removes the descriptor from the table and adds the index to `available_indices` for future reuse.

**Sources:** [src/main/host/descriptor/descriptor_table.rs:102-170]()

## Descriptor

A `Descriptor` represents a single file descriptor entry, combining a reference to a file with descriptor-specific flags.

### Structure

```rust
pub struct Descriptor {
    file: CompatFile,           // The file this descriptor points to
    flags: DescriptorFlags,     // Descriptor flags (e.g., FD_CLOEXEC)
    _counter: ObjectCounter,
}
```

### Descriptor Flags

Descriptor flags are per-file-descriptor properties (not shared across duplicated descriptors):

| Flag | Description |
|------|-------------|
| `FD_CLOEXEC` | Close-on-exec: close this descriptor on `execve()` |

Unlike file status flags (stored in `FileStatus`), descriptor flags are specific to each descriptor. When a descriptor is duplicated with `dup()` or `dup2()`, the new descriptor has its own independent flags.

**Sources:** [src/main/host/descriptor/mod.rs:473-577]()

### Duplication

```rust
pub fn dup(&self, flags: DescriptorFlags) -> Self
```

Duplication creates a new `Descriptor` pointing to the same `CompatFile` (and thus the same underlying `OpenFile` or `LegacyFileCounter`). The caller must explicitly specify flags for the new descriptor, as they are not copied by default.

**Sources:** [src/main/host/descriptor/mod.rs:525-531]()

## CompatFile: Rust and Legacy C Integration

`CompatFile` is an enumeration that enables Shadow to maintain both new Rust-based file implementations and legacy C implementations during the migration from C to Rust.

```rust
pub enum CompatFile {
    New(OpenFile),              // Rust implementation
    Legacy(LegacyFileCounter),  // C implementation wrapper
}
```

### Legacy C Integration

```mermaid
graph TB
    CF["CompatFile::Legacy"]
    LFC["LegacyFileCounter<br/>open_count: Arc&lt;()&gt;"]
    CLFR["CountedLegacyFileRef<br/>HostTreePointer&lt;c::LegacyFile&gt;"]
    CLF["c::LegacyFile*<br/>C legacy file"]
    
    CF --> LFC
    LFC -->|"file: Option&lt;T&gt;"| CLFR
    CLFR -->|"unsafe ptr()"| CLF
    
    LFC -.->|"Arc strong_count == 1"| Close["Call legacyfile_close()"]
    
    style Close fill:#f9f9f9
```

**Reference Counting for Legacy Files**

`LegacyFileCounter` implements reference counting for C files to match `OpenFile` semantics:

- Each `Descriptor` with a `LegacyFileCounter` holds a counted reference
- When the last `LegacyFileCounter` is dropped, it calls `c::legacyfile_close()`
- This ensures C files are properly closed when all descriptors are removed

**Sources:** [src/main/host/descriptor/mod.rs:614-684]()

### Creating Descriptors from Legacy Files

```rust
// Create from generic legacy file
pub unsafe fn from_legacy_file(legacy_file: *mut c::LegacyFile, 
    descriptor_flags: OFlag) -> Descriptor

// Create from legacy TCP socket
pub unsafe fn descriptor_fromLegacyTcp(legacy_tcp: *mut c::TCP, 
    descriptor_flags: libc::c_int) -> *mut Descriptor
```

These functions take ownership of the legacy file reference without incrementing the reference count, but will decrement it when the descriptor is dropped.

**Sources:** [src/main/host/descriptor/mod.rs:556-731]()

## OpenFile: POSIX File Description

`OpenFile` represents a POSIX file description, analogous to Linux's `struct file`. Multiple file descriptors can point to the same `OpenFile` (e.g., after `dup()` or `fork()`).

### Structure and Lifecycle

```rust
pub struct OpenFile {
    inner: Arc<OpenFileInner>,
    _counter: ObjectCounter,
}

struct OpenFileInner {
    file: Option<File>,
    _counter: ObjectCounter,
}
```

**Reference Counting Semantics**

- Each `OpenFile` is wrapped in an `Arc`, allowing multiple `Descriptor` objects to share the same file description
- When the last `OpenFile` is dropped, the inner `File` is closed
- The `has_open_file` flag on `File` prevents creating multiple `OpenFile` instances for the same `File`

**Sources:** [src/main/host/descriptor/mod.rs:389-471]()

### File Closing

```rust
pub fn close(self, cb_queue: &mut CallbackQueue) 
    -> Option<Result<(), SyscallError>>
```

The `close()` method consumes the `OpenFile`. If this is the last reference (determined by `Arc::into_inner()`), it closes the underlying `File` and returns the result. Otherwise, it returns `None`.

This ensures that file cleanup only occurs when all file descriptors referencing the file have been closed.

**Sources:** [src/main/host/descriptor/mod.rs:432-438]()

## File Enum: Polymorphic File Type Wrapper

The `File` enum provides a polymorphic interface to different file type implementations. Each variant wraps a reference-counted file object.

```rust
pub enum File {
    Pipe(Arc<AtomicRefCell<pipe::Pipe>>),
    EventFd(Arc<AtomicRefCell<eventfd::EventFd>>),
    Socket(Socket),
    TimerFd(Arc<AtomicRefCell<timerfd::TimerFd>>),
    Epoll(Arc<AtomicRefCell<epoll::Epoll>>),
}
```

### Borrowing and Type Dispatch

```mermaid
graph TB
    File["File enum"]
    FR["FileRef enum"]
    FRM["FileRefMut enum"]
    
    File -->|"borrow()"| FR
    File -->|"borrow_mut()"| FRM
    
    FR -.->|"state()<br/>mode()<br/>status()<br/>stat()"| Methods1["Common methods"]
    FRM -.->|"readv()<br/>writev()<br/>close()<br/>ioctl()"| Methods2["Mutable operations"]
    
    FRM -->|"Pipe variant"| PipeOps["Pipe::readv()<br/>Pipe::writev()"]
    FRM -->|"Socket variant"| SocketOps["Socket::recvmsg()<br/>Socket::sendmsg()"]
    FRM -->|"EventFd variant"| EventOps["EventFd::read()<br/>EventFd::write()"]
```

**Atomic Reference Cells**

All file types use `Arc<AtomicRefCell<T>>` for interior mutability with runtime borrow checking. This allows:
- Safe borrowing across async boundaries
- Dynamic borrow checking (panics on conflicting borrows)
- Shared ownership across multiple subsystems

**Sources:** [src/main/host/descriptor/mod.rs:161-245]()

### Common File Operations

All file types implement a common interface through the `FileRef` and `FileRefMut` types:

| Operation | Description |
|-----------|-------------|
| `state()` | Returns `FileState` flags (READABLE, WRITABLE, CLOSED) |
| `mode()` | Returns `FileMode` flags (READ, WRITE) |
| `status()` | Returns `FileStatus` flags (NONBLOCK, APPEND) |
| `readv()` | Read into I/O vectors |
| `writev()` | Write from I/O vectors |
| `close()` | Close the file |
| `ioctl()` | Device-specific operations |
| `add_listener()` | Register state change listener |

**Sources:** [src/main/host/descriptor/mod.rs:266-341]()

## File State and Status Flags

Shadow maintains three types of flags for files:

### FileStatus

```rust
bitflags! {
    pub struct FileStatus: i32 {
        const NONBLOCK = O_NONBLOCK.bits();
        const APPEND = O_APPEND.bits();
        const ASYNC = O_ASYNC.bits();
        const DIRECT = O_DIRECT.bits();
        const NOATIME = O_NOATIME.bits();
    }
}
```

File status flags control file behavior and can be modified with `fcntl()` using `F_SETFL`. These flags are stored in the `File` and shared across all file descriptors pointing to the same file description.

**Sources:** [src/main/host/descriptor/mod.rs:30-58]()

### FileMode

```rust
bitflags! {
    pub struct FileMode: u32 {
        const READ = 0b00000001;
        const WRITE = 0b00000010;
    }
}
```

File mode flags indicate whether a file is open for reading and/or writing. These are set when the file is opened and cannot be changed later.

**Sources:** [src/main/host/descriptor/mod.rs:60-109]()

### FileState

```rust
bitflags! {
    pub struct FileState: u16 {
        const ACTIVE = 1 << 0;
        const READABLE = 1 << 1;      // Can read (data available)
        const WRITABLE = 1 << 2;      // Can write (buffer space available)
        const CLOSED = 1 << 3;
        const FUTEX_WAKEUP = 1 << 4;
        const CHILD_EVENT = 1 << 5;
        const SOCKET_ALLOWING_CONNECT = 1 << 6;
        const RDHUP = 1 << 7;         // Read hang-up (peer closed write)
    }
}
```

File state flags represent the current state of a file and are used for event notification (e.g., epoll). These flags change dynamically as data becomes available or buffers fill.

**Relationship to Epoll Events**

`FileState` flags are designed to match epoll event semantics:
- `READABLE` corresponds to `EPOLLIN`
- `WRITABLE` corresponds to `EPOLLOUT`
- `RDHUP` corresponds to `EPOLLRDHUP`

When these flags change, listeners (including epoll instances) are notified.

**Sources:** [src/main/host/descriptor/mod.rs:111-149]()

## Pipe Implementation

Pipes provide unidirectional byte stream communication between processes or threads. Shadow implements pipes as a shared buffer with reader and writer endpoints.

### Pipe Structure

```rust
pub struct Pipe {
    buffer: Option<Arc<AtomicRefCell<SharedBuf>>>,
    event_source: StateEventSource,
    state: FileState,
    mode: FileMode,                  // READ or WRITE
    status: FileStatus,
    write_mode: WriteMode,           // Stream or Packet (O_DIRECT)
    buffer_event_handle: Option<BufferHandle>,
    reader_handle: Option<ReaderHandle>,
    writer_handle: Option<WriterHandle>,
    has_open_file: bool,
}
```

### Pipe Creation and Connection

```mermaid
graph LR
    Create["pipe() syscall"]
    NewPipes["Create two Pipe objects"]
    SharedBuf["Create SharedBuf"]
    Connect["Connect both pipes<br/>to shared buffer"]
    Register["Register in<br/>DescriptorTable"]
    
    Create --> NewPipes
    NewPipes --> SharedBuf
    SharedBuf --> Connect
    Connect --> Register
    
    Connect -.->|"READ mode"| ReaderEnd["Reader endpoint<br/>+ reader_handle<br/>+ buffer listener"]
    Connect -.->|"WRITE mode"| WriterEnd["Writer endpoint<br/>+ writer_handle<br/>+ buffer listener"]
```

**Shared Buffer Connection**

Pipes use `SharedBuf` for data storage (see [Shared Buffer System](#shared-buffer) below). The read and write ends of a pipe are separate `Pipe` objects that share the same `SharedBuf` instance:

- Reader pipe: Has `mode = FileMode::READ` and a `ReaderHandle`
- Writer pipe: Has `mode = FileMode::WRITE` and a `WriterHandle`

**Sources:** [src/main/host/descriptor/pipe.rs:1-357]()

### Read and Write Operations

**Reading**

```rust
pub fn readv(&mut self, iovs: &[IoVec], offset: Option<libc::off_t>, 
    flags: libc::c_int, mem: &mut MemoryManager, 
    cb_queue: &mut CallbackQueue) -> Result<libc::ssize_t, SyscallError>
```

Reading from a pipe:
1. Validates the pipe is open for reading (`mode.contains(FileMode::READ)`)
2. Creates an `IoVecWriter` to write data into plugin memory
3. Calls `SharedBuf::read()` to transfer bytes
4. Returns `EWOULDBLOCK` if no data available and writers exist

**Writing**

```rust
pub fn writev(&mut self, iovs: &[IoVec], offset: Option<libc::off_t>, 
    flags: libc::c_int, mem: &mut MemoryManager, 
    cb_queue: &mut CallbackQueue) -> Result<libc::ssize_t, SyscallError>
```

Writing to a pipe:
1. Validates the pipe is open for writing (`mode.contains(FileMode::WRITE)`)
2. Returns `EPIPE` if no readers exist
3. Handles stream vs. packet mode (controlled by `O_DIRECT` flag)
4. Uses `SharedBuf::write_stream()` or `write_packet()`

**Sources:** [src/main/host/descriptor/pipe.rs:124-232]()

### Stream vs. Packet Mode

Pipes support two write modes:

| Mode | Behavior | Atomicity |
|------|----------|-----------|
| Stream | Default mode, merges consecutive writes | Not atomic |
| Packet | Enabled with `O_DIRECT`, maintains write boundaries | Atomic up to `PIPE_BUF` bytes |

The mode can change dynamically based on the `O_DIRECT` status flag.

**Sources:** [src/main/host/descriptor/pipe.rs:190-231]()

## EventFd Implementation

EventFds provide a file descriptor-based event notification mechanism. They maintain a 64-bit counter that can be incremented (written) and read.

### EventFd Structure

```rust
pub struct EventFd {
    counter: u64,
    is_semaphore: bool,  // EFD_SEMAPHORE: read decrements by 1 instead of resetting
    status: FileStatus,
    state: FileState,
    event_source: StateEventSource,
    has_open_file: bool,
}
```

### EventFd Operations

**Writing (Incrementing Counter)**

```rust
impl Write for EventFd {
    fn write(&mut self, buf: &[u8]) -> std::io::Result<usize> {
        // Read 8-byte value from buffer
        // Add to counter (fail if would overflow)
        // Update state to READABLE if counter > 0
    }
}
```

**Reading (Consuming Counter)**

```rust
impl Read for EventFd {
    fn read(&mut self, buf: &mut [u8]) -> std::io::Result<usize> {
        if is_semaphore {
            // Decrement counter by 1, return 1
        } else {
            // Reset counter to 0, return previous value
        }
        // Update state to WRITABLE
    }
}
```

**Blocking Behavior**

- Write blocks if counter would overflow (≥ `u64::MAX - 1`)
- Read blocks if counter is 0
- `EFD_NONBLOCK` flag controls blocking vs. returning `EAGAIN`

**Sources:** [src/main/host/descriptor/eventfd.rs:1-277]()

## Socket Overview

Sockets are complex file types that support network communication. The socket system is organized hierarchically:

```rust
pub enum Socket {
    Unix(Arc<AtomicRefCell<UnixSocket>>),
    Inet(InetSocket),
    Netlink(Arc<AtomicRefCell<NetlinkSocket>>),
}

pub enum InetSocket {
    LegacyTcp(Arc<AtomicRefCell<LegacyTcpSocket>>),
    Tcp(Arc<AtomicRefCell<TcpSocket>>),
    Udp(Arc<AtomicRefCell<UdpSocket>>),
}
```

Sockets implement additional operations beyond standard file operations:

- `bind()`: Bind to an address
- `listen()`: Start listening for connections (connection-oriented sockets)
- `connect()`: Connect to a peer
- `accept()`: Accept incoming connections
- `sendmsg()` / `recvmsg()`: Send/receive messages with ancillary data
- `getsockname()` / `getpeername()`: Query addresses

For detailed socket implementation information, see [Socket and Descriptor Management](#4.1).

**Sources:** [src/main/host/descriptor/socket/mod.rs:1-397](), [src/main/host/descriptor/socket/inet/mod.rs:1-485]()

## Shared Buffer System

`SharedBuf` is a specialized buffer used by pipes and Unix sockets to enable efficient data sharing between endpoints.

### SharedBuf Architecture

```mermaid
graph TB
    SB["SharedBuf"]
    BQ["ByteQueue<br/>LinkedList of chunks"]
    Readers["num_readers: u16<br/>reader handles"]
    Writers["num_writers: u16<br/>writer handles"]
    Events["StateEventSource<br/>notify on changes"]
    
    SB --> BQ
    SB --> Readers
    SB --> Writers
    SB --> Events
    
    BQ -->|"Stream data"| StreamChunk["Stream chunks<br/>can be merged"]
    BQ -->|"Packet data"| PacketChunk["Packet chunks<br/>preserve boundaries"]
```

### Buffer State Tracking

`SharedBuf` tracks reader and writer counts to implement proper blocking and signaling semantics:

```rust
pub struct SharedBuf {
    queue: ByteQueue,
    max_len: usize,
    state: BufferState,
    num_readers: u16,
    num_writers: u16,
    event_source: EventSource<(BufferState, BufferState, BufferSignals)>,
}
```

**Reader/Writer Lifecycle**

```rust
// Register a reader (increments num_readers)
pub fn add_reader(&mut self, cb_queue: &mut CallbackQueue) -> ReaderHandle

// Register a writer (increments num_writers)
pub fn add_writer(&mut self, cb_queue: &mut CallbackQueue) -> WriterHandle

// Remove a reader (decrements num_readers, may signal EOF)
pub fn remove_reader(&mut self, handle: ReaderHandle, 
    cb_queue: &mut CallbackQueue)

// Remove a writer (decrements num_writers, may signal EOF)
pub fn remove_writer(&mut self, handle: WriterHandle, 
    cb_queue: &mut CallbackQueue)
```

When the last writer is removed, the buffer signals that no more data will be written, allowing blocked readers to return 0 (EOF). Similarly, when the last reader is removed, writers may receive `EPIPE`.

**Sources:** [src/main/host/descriptor/shared_buf.rs:1-412]()

### ByteQueue: Zero-Copy Buffer

`SharedBuf` uses `ByteQueue` for underlying storage, which provides zero-copy semantics using the `bytes` crate:

```rust
pub struct ByteQueue {
    bytes: LinkedList<ByteChunk>,
    unused_buffer: Option<BytesMut>,
    length: usize,
    default_chunk_capacity: usize,
}
```

**Stream vs. Packet Storage**

- **Stream chunks**: Consecutive stream writes may be merged into a single chunk for efficiency
- **Packet chunks**: Each packet is stored in its own chunk to preserve message boundaries

This enables efficient data transfer between pipes/sockets without copying bytes:
1. Writer creates a `Bytes` object with data
2. `ByteQueue` stores the `Bytes` object directly
3. Reader extracts the `Bytes` object and reads from it
4. The underlying memory is reference-counted and shared

**Sources:** [src/main/utility/byte_queue.rs:1-489]()

## Integration with Syscall Handlers

Syscall handlers interact with the file descriptor system through a well-defined flow.

### Descriptor Lookup Pattern

```mermaid
graph TB
    Syscall["read() / write() syscall"]
    CheckBlocked{"Previously<br/>blocked?"}
    GetActive["Get active_file from<br/>syscall_condition"]
    GetTable["descriptor_table_borrow()"]
    Lookup["get_descriptor(fd)"]
    CheckCompat{"CompatFile<br/>variant?"}
    UseLegacy["Call legacy C handler"]
    GetInner["file.inner_file()"]
    Dispatch["Dispatch to<br/>file type method"]
    
    Syscall --> CheckBlocked
    CheckBlocked -->|"Yes"| GetActive
    CheckBlocked -->|"No"| GetTable
    GetTable --> Lookup
    Lookup --> CheckCompat
    CheckCompat -->|"Legacy"| UseLegacy
    CheckCompat -->|"New"| GetInner
    GetInner --> Dispatch
    GetActive --> GetInner
```

**Blocked Syscall Handling**

When a syscall blocks (e.g., reading from an empty pipe), the handler:
1. Returns `SyscallError::Blocked` with a `SyscallCondition`
2. Stores the `OpenFile` in the condition via `set_active_file()`
3. On syscall restart, retrieves the file from the condition instead of re-looking it up

This ensures the file remains accessible even if the descriptor is closed while blocked.

**Sources:** [src/main/host/syscall/handler/unistd.rs:188-285]()

### Read Syscall Implementation

```rust
pub fn read(ctx: &mut SyscallContext, fd: std::ffi::c_int, 
    buf_ptr: ForeignPtr<u8>, buf_size: usize) 
    -> Result<isize, SyscallError>
```

The `read()` syscall handler demonstrates the complete flow:

1. **Retrieve file**: Check if previously blocked, otherwise look up in descriptor table
2. **Handle legacy**: If `CompatFile::Legacy`, delegate to C handler
3. **Create I/O vector**: Wrap buffer pointer and size in `IoVec`
4. **Dispatch**: Call `File::readv()` which dispatches to the specific file type
5. **Handle blocking**: If operation blocks, store file in syscall condition
6. **Return result**: Return number of bytes read or error

**Sources:** [src/main/host/syscall/handler/unistd.rs:181-231]()

### Write Syscall Implementation

```rust
pub fn write(ctx: &mut SyscallContext, fd: std::ffi::c_int, 
    buf_ptr: ForeignPtr<u8>, buf_size: usize) 
    -> Result<isize, SyscallError>
```

The `write()` syscall follows a similar pattern to `read()`:

1. Retrieve file (from condition if blocked, otherwise from descriptor table)
2. Check for legacy file and delegate if needed
3. Create I/O vector for the write buffer
4. Call `File::writev()` to perform the write
5. Handle blocking and store file in condition if blocked
6. Return bytes written or error

**Sources:** [src/main/host/syscall/handler/unistd.rs:302-367]()

### Socket Syscall Example

```rust
pub fn sendto(ctx: &mut SyscallContext, fd: std::ffi::c_int, 
    buf_ptr: ForeignPtr<u8>, buf_len: libc::size_t, 
    flags: std::ffi::c_int, addr_ptr: ForeignPtr<u8>, 
    addr_len: libc::socklen_t) -> Result<libc::ssize_t, SyscallError>
```

Socket syscalls follow a similar pattern but include additional logic:

1. Retrieve file (checking for blocked state)
2. Verify file is a socket (`File::Socket`)
3. Parse socket address from plugin memory
4. Create `SendmsgArgs` structure with buffer, address, and flags
5. Call `Socket::sendmsg()` which dispatches to protocol implementation
6. Store file in condition if blocked
7. Return bytes sent or error

**Sources:** [src/main/host/syscall/handler/socket.rs:193-263]()

## File Descriptor Operations

### Creation Operations

| Syscall | Handler | Creates |
|---------|---------|---------|
| `open()` / `openat()` | `handler/file.rs` | File-backed file |
| `pipe()` / `pipe2()` | `handler/unistd.rs` | Pair of pipes |
| `socket()` | `handler/socket.rs` | Socket |
| `socketpair()` | `handler/socket.rs` | Pair of connected sockets |
| `eventfd()` / `eventfd2()` | `handler/eventfd.rs` | Event file descriptor |
| `timerfd_create()` | `handler/timerfd.rs` | Timer file descriptor |
| `epoll_create()` / `epoll_create1()` | `handler/epoll.rs` | Epoll instance |

Each creation syscall:
1. Creates the appropriate `File` variant
2. Wraps it in `OpenFile` for reference counting
3. Wraps that in `CompatFile::New`
4. Wraps that in `Descriptor` with appropriate flags
5. Registers in the `DescriptorTable`

**Sources:** [src/main/host/syscall/handler/mod.rs:368-511]()

### Duplication Operations

```rust
// Duplicate at lowest available fd
pub fn dup(ctx: &mut SyscallContext, fd: std::ffi::c_int) 
    -> Result<DescriptorHandle, SyscallError>

// Duplicate to specific fd
pub fn dup2(ctx: &mut SyscallContext, old_fd: std::ffi::c_int, 
    new_fd: std::ffi::c_int) 
    -> Result<DescriptorHandle, SyscallError>

// Duplicate to specific fd with flags
pub fn dup3(ctx: &mut SyscallContext, old_fd: std::ffi::c_int, 
    new_fd: std::ffi::c_int, flags: std::ffi::c_int) 
    -> Result<DescriptorHandle, SyscallError>
```

All duplication operations:
1. Look up the source descriptor
2. Call `Descriptor::dup()` to create a new descriptor (sharing the same `CompatFile`)
3. Register the new descriptor in the table
4. For `dup2()`/`dup3()`, close any existing descriptor at the target fd

**Sources:** [src/main/host/syscall/handler/unistd.rs:57-179]()

### Close Operation

```rust
pub fn close(ctx: &mut SyscallContext, fd: std::ffi::c_int) 
    -> Result<(), SyscallError>
```

Closing a file descriptor:
1. Deregisters the descriptor from the table (always succeeds)
2. Calls `Descriptor::close()` which calls `CompatFile::close()`
3. For `New` files, calls `OpenFile::close()`, which only closes the `File` if this was the last reference
4. Returns any errors from closing (per POSIX, errors occur after fd is released)

**Sources:** [src/main/host/syscall/handler/unistd.rs:31-55]()

## Event Notification System

Files maintain state and notify listeners when state changes occur. This is the foundation for epoll and similar I/O multiplexing mechanisms.

### StateEventSource

Each file type includes a `StateEventSource` for managing listeners:

```rust
pub struct StateEventSource {
    listeners: EventSource<(FileState, FileState, FileSignals)>,
}
```

Listeners are notified with three parameters:
1. **Old state**: Previous `FileState` flags
2. **New state**: Current `FileState` flags  
3. **Signals**: Additional signals like `READ_BUFFER_GREW`

### Adding Listeners

```rust
pub fn add_listener(
    &mut self,
    monitoring_state: FileState,
    monitoring_signals: FileSignals,
    filter: StateListenerFilter,
    notify_fn: impl Fn(FileState, FileState, FileSignals, &mut CallbackQueue) 
        + Send + Sync + 'static,
) -> StateListenHandle
```

Listeners can specify:
- **monitoring_state**: Which `FileState` flags to watch
- **monitoring_signals**: Which `FileSignals` to watch
- **filter**: Conditions for notification (e.g., edge-triggered vs. level-triggered)

### State Updates

When a file's state changes (e.g., data becomes available in a pipe), it calls:

```rust
fn update_state(
    &mut self,
    mask: FileState,
    new_state: FileState,
    signals: FileSignals,
    cb_queue: &mut CallbackQueue,
)
```

This method:
1. Updates the file's state flags
2. Invokes all registered listeners with the old state, new state, and signals
3. Listeners can then take action (e.g., marking an epoll event as ready)

**Sources:** [src/main/host/descriptor/listener.rs]()

## Summary

Shadow's file descriptor system implements a layered architecture that:

1. **Manages descriptor allocation** through `DescriptorTable` with efficient fd number reuse
2. **Separates concerns** across layers: descriptor flags → file description → file implementation
3. **Supports hybrid Rust/C** implementations via `CompatFile` during migration
4. **Provides reference counting** through `OpenFile` to manage shared file descriptions
5. **Implements polymorphic dispatch** via the `File` enum to different file types
6. **Enables event notification** through `StateEventSource` for I/O multiplexing
7. **Integrates with syscalls** through well-defined lookup and dispatch patterns

This design enables Shadow to emulate POSIX file descriptor semantics while maintaining clean separation between descriptor management, file state, and type-specific implementations.

**Sources:** [src/main/host/descriptor/mod.rs:1-850](), [src/main/host/descriptor/descriptor_table.rs:1-266](), [src/main/host/syscall/handler/mod.rs:1-950]()

---

# Page: Socket and Descriptor Management

# Socket and Descriptor Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/main/host/descriptor/eventfd.rs](src/main/host/descriptor/eventfd.rs)
- [src/main/host/descriptor/mod.rs](src/main/host/descriptor/mod.rs)
- [src/main/host/descriptor/pipe.rs](src/main/host/descriptor/pipe.rs)
- [src/main/host/descriptor/shared_buf.rs](src/main/host/descriptor/shared_buf.rs)
- [src/main/host/descriptor/socket/abstract_unix_ns.rs](src/main/host/descriptor/socket/abstract_unix_ns.rs)
- [src/main/host/descriptor/socket/inet/legacy_tcp.rs](src/main/host/descriptor/socket/inet/legacy_tcp.rs)
- [src/main/host/descriptor/socket/inet/mod.rs](src/main/host/descriptor/socket/inet/mod.rs)
- [src/main/host/descriptor/socket/inet/tcp.rs](src/main/host/descriptor/socket/inet/tcp.rs)
- [src/main/host/descriptor/socket/inet/udp.rs](src/main/host/descriptor/socket/inet/udp.rs)
- [src/main/host/descriptor/socket/mod.rs](src/main/host/descriptor/socket/mod.rs)
- [src/main/host/descriptor/socket/netlink.rs](src/main/host/descriptor/socket/netlink.rs)
- [src/main/host/descriptor/socket/unix.rs](src/main/host/descriptor/socket/unix.rs)
- [src/main/host/syscall/handler/socket.rs](src/main/host/syscall/handler/socket.rs)
- [src/main/host/syscall/mod.rs](src/main/host/syscall/mod.rs)
- [src/main/utility/byte_queue.rs](src/main/utility/byte_queue.rs)
- [src/main/utility/syscall.rs](src/main/utility/syscall.rs)
- [src/test/dup/test_dup.rs](src/test/dup/test_dup.rs)
- [src/test/eventfd/test_eventfd.rs](src/test/eventfd/test_eventfd.rs)
- [src/test/pipe/test_pipe.rs](src/test/pipe/test_pipe.rs)

</details>



This page documents Shadow's file descriptor abstraction layer, socket type hierarchy, protocol implementations (TCP, UDP, Unix), buffer management architecture, and state tracking mechanisms. The system maps integer file descriptors to polymorphic file objects (pipes, sockets, eventfd, etc.) while maintaining Linux-compatible semantics for I/O operations and state transitions.

Related pages: [Network Packet Processing](#4.2) for packet flow and routing, [Epoll Event Monitoring](#4.3) for I/O multiplexing, [System Call Interception](#3) for syscall handling.

## Descriptor Abstraction Layer

Shadow maps integer file descriptors to file objects through a multi-layer abstraction that supports both Rust and legacy C implementations.

### Descriptor to File Mapping

**Descriptor Mapping Layers**

```mermaid
graph TD
    subgraph "User Space"
        FD["fd: i32"]
    end
    
    subgraph "Descriptor Table"
        DT["DescriptorTable<br/>BTreeMap&lt;i32, Descriptor&gt;"]
    end
    
    subgraph "Descriptor Layer"
        DESC["Descriptor<br/>+ file: CompatFile<br/>+ flags: DescriptorFlags"]
    end
    
    subgraph "Compatibility Layer"
        CF["CompatFile enum"]
        CF_NEW["New(OpenFile)"]
        CF_LEGACY["Legacy(LegacyFileCounter)"]
        CF --> CF_NEW
        CF --> CF_LEGACY
    end
    
    subgraph "File Description Layer"
        OF["OpenFile<br/>Arc&lt;OpenFileInner&gt;"]
        LFC["LegacyFileCounter<br/>Arc&lt;()&gt; for ref counting"]
        CPTR["CountedLegacyFileRef<br/>HostTreePointer&lt;c::LegacyFile&gt;"]
        
        CF_NEW --> OF
        CF_LEGACY --> LFC
        LFC --> CPTR
    end
    
    subgraph "File Objects"
        FILE["File enum"]
        CFILE["c::LegacyFile"]
        
        OF --> FILE
        CPTR --> CFILE
        
        FILE --> PIPE["Pipe"]
        FILE --> SOCK["Socket"]
        FILE --> EFD["EventFd"]
        FILE --> TFD["TimerFd"]
        FILE --> EPOLL["Epoll"]
    end
    
    FD --> DT
    DT --> DESC
    DESC --> CF
```

Sources: [src/main/host/descriptor/mod.rs:473-511](), [src/main/host/descriptor/mod.rs:662-684](), [src/main/host/descriptor/mod.rs:389-438]()

### Descriptor Components

| Component | Type | Purpose |
|-----------|------|---------|
| `DescriptorTable` | `BTreeMap<DescriptorHandle, Descriptor>` | Maps integer fds to descriptors per thread |
| `Descriptor` | Struct | Holds `CompatFile` + `DescriptorFlags` (FD_CLOEXEC) |
| `CompatFile` | Enum | Bridges new Rust (`OpenFile`) and legacy C (`LegacyFileCounter`) |
| `OpenFile` | `Arc<OpenFileInner>` | POSIX file description (analogous to Linux `struct file`) |
| `File` | Enum | Polymorphic file object (Pipe, Socket, EventFd, etc.) |

The `OpenFile` struct enforces that exactly one `OpenFile` instance exists per underlying file object. When the last `OpenFile` clone is dropped, the file's `close()` method is called automatically via `Drop` implementation.

Sources: [src/main/host/descriptor/mod.rs:375-471](), [src/main/host/descriptor_table.rs:1-50]()

### File State and Status Flags

**File State Flags (FileState)**

```rust
// Dynamic I/O readiness state (changes during runtime)
pub struct FileState: u16 {
    const ACTIVE = 1 << 0;            // Initialized and ready
    const READABLE = 1 << 1;          // Data available to read
    const WRITABLE = 1 << 2;          // Buffer space available to write
    const CLOSED = 1 << 3;            // close() was called
    const FUTEX_WAKEUP = 1 << 4;      // Futex wakeup occurred
    const CHILD_EVENT = 1 << 5;       // Child process event (waitpid)
    const SOCKET_ALLOWING_CONNECT = 1 << 6;  // Unix socket listening
    const RDHUP = 1 << 7;             // Peer shut down writing (EPOLLRDHUP)
}
```

**File Status Flags (FileStatus)**

```rust
// Persistent file behavior flags (set via fcntl)
pub struct FileStatus: i32 {
    const NONBLOCK = OFlag::O_NONBLOCK.bits();  // Non-blocking I/O
    const APPEND = OFlag::O_APPEND.bits();      // Append on write
    const ASYNC = OFlag::O_ASYNC.bits();        // Signal on I/O ready
    const DIRECT = OFlag::O_DIRECT.bits();      // Direct I/O (packet mode for pipes)
    const NOATIME = OFlag::O_NOATIME.bits();    // Don't update access time
}
```

**File Mode (FileMode)**

```rust
// Access permissions (set at open time)
pub struct FileMode: u32 {
    const READ = 0b00000001;   // Readable
    const WRITE = 0b00000010;  // Writable
}
```

Sources: [src/main/host/descriptor/mod.rs:30-109](), [src/main/host/descriptor/mod.rs:111-149]()

## Socket Type Hierarchy

Shadow implements sockets as a nested enum structure: `File::Socket(Socket)` where `Socket` branches into protocol families, each with their own protocol-specific implementations.

### Socket Enum Structure

**Socket Type Hierarchy**

```mermaid
graph TD
    subgraph "File enum"
        FILE["File"]
        FILE --> PIPE["Pipe"]
        FILE --> SOCKET["Socket"]
        FILE --> EVENTFD["EventFd"]
        FILE --> TIMERFD["TimerFd"]
        FILE --> EPOLL["Epoll"]
    end
    
    subgraph "Socket enum"
        SOCKET --> UNIX["Unix(Arc&lt;AtomicRefCell&lt;UnixSocket&gt;&gt;)"]
        SOCKET --> INET["Inet(InetSocket)"]
        SOCKET --> NETLINK["Netlink(Arc&lt;AtomicRefCell&lt;NetlinkSocket&gt;&gt;)"]
    end
    
    subgraph "InetSocket enum"
        INET --> LTCP["LegacyTcp(Arc&lt;AtomicRefCell&lt;LegacyTcpSocket&gt;&gt;)"]
        INET --> TCP["Tcp(Arc&lt;AtomicRefCell&lt;TcpSocket&gt;&gt;)"]
        INET --> UDP["Udp(Arc&lt;AtomicRefCell&lt;UdpSocket&gt;&gt;)"]
    end
    
    subgraph "Unix Socket Types"
        UNIX --> UNIX_STREAM["UnixSocketType::Stream"]
        UNIX --> UNIX_DGRAM["UnixSocketType::Dgram"]
        UNIX --> UNIX_SEQPACKET["UnixSocketType::SeqPacket"]
    end
    
    subgraph "Netlink Families"
        NETLINK --> NL_ROUTE["NetlinkFamily::Route"]
    end
```

Sources: [src/main/host/descriptor/mod.rs:162-169](), [src/main/host/descriptor/socket/mod.rs:40-45](), [src/main/host/descriptor/socket/inet/mod.rs:35-40]()

### Socket Creation

Socket creation occurs in `SyscallHandler::socket()` which branches based on `domain`:

| Domain | Socket Type | Supported Protocols |
|--------|-------------|---------------------|
| `AF_UNIX` | `Socket::Unix(UnixSocket::new())` | Stream, Dgram, SeqPacket |
| `AF_INET` + `SOCK_STREAM` | `Socket::Inet(InetSocket::LegacyTcp)` or `InetSocket::Tcp` | TCP (controlled by `use_new_tcp` config) |
| `AF_INET` + `SOCK_DGRAM` | `Socket::Inet(InetSocket::Udp)` | UDP |
| `AF_NETLINK` | `Socket::Netlink(NetlinkSocket::new())` | Route |

The socket is wrapped in `OpenFile`, then `Descriptor`, then registered in the thread's `DescriptorTable`.

Sources: [src/main/host/syscall/handler/socket.rs:33-142]()

## Protocol Implementations

Shadow implements each socket protocol with protocol-specific state machines and buffer management.

### Unix Sockets

Unix sockets support three types (`Stream`, `Dgram`, `SeqPacket`) with different connection semantics. The implementation uses a state machine pattern.

**Unix Socket State Machine**

```mermaid
stateDiagram-v2
    [*] --> ConnOrientedInitial: Stream/SeqPacket
    [*] --> ConnLessInitial: Dgram
    
    ConnOrientedInitial --> ConnOrientedListening: listen()
    ConnOrientedInitial --> ConnOrientedConnected: connect()
    
    ConnOrientedListening --> ConnOrientedConnected: accept() on server side
    
    ConnOrientedConnected --> ConnOrientedClosed: close()
    ConnOrientedListening --> ConnOrientedClosed: close()
    ConnOrientedInitial --> ConnOrientedClosed: close()
    
    ConnLessInitial --> ConnLessClosed: close()
    
    ConnOrientedClosed --> [*]
    ConnLessClosed --> [*]
```

The `ProtocolState` enum in `unix.rs` contains state-specific data:

| State | Fields | Purpose |
|-------|--------|---------|
| `ConnOrientedInitial` | `bound_addr: Option<SockaddrUnix>` | Unbound or bound socket |
| `ConnOrientedListening` | `queue: VecDeque`, `queue_limit: u32` | Incoming connection queue |
| `ConnOrientedConnected` | `peer: Arc`, `reader_handle`, `writer_handle` | Connected peer and buffer handles |
| `ConnLessInitial` | `peer: Option<Arc>`, `recv_data: LinkedList<ByteData>` | Datagram reception |

Unix sockets use `SharedBuf` (see Buffer Management section) for bidirectional stream communication between connected sockets.

Sources: [src/main/host/descriptor/socket/unix.rs:360-408](), [src/main/host/descriptor/socket/unix.rs:429-482]()

### TCP Sockets (Legacy C Implementation)

`LegacyTcpSocket` wraps a C `TCP` object (`c::TCP`), delegating most operations to C code while providing a Rust interface.

**Legacy TCP Integration**

```mermaid
graph TD
    subgraph "Rust Wrapper"
        LTCP["LegacyTcpSocket"]
        LTCP_PTR["socket: HostTreePointer&lt;c::TCP&gt;"]
        LTCP --> LTCP_PTR
    end
    
    subgraph "C Implementation"
        C_TCP["c::TCP struct"]
        C_SOCK["c::LegacySocket"]
        C_FILE["c::LegacyFile"]
        C_TCP --> C_SOCK
        C_SOCK --> C_FILE
    end
    
    subgraph "Operations"
        SEND["sendmsg() → c::tcp_sendUserData()"]
        RECV["recvmsg() → c::tcp_receiveUserData()"]
        PUSH["push_in_packet() → c::legacysocket_pushInPacket()"]
        PULL["pull_out_packet() → c::legacysocket_pullOutPacket()"]
    end
    
    LTCP_PTR --> C_TCP
    LTCP --> SEND
    LTCP --> RECV
    LTCP --> PUSH
    LTCP --> PULL
```

The C TCP object holds a `rustSocket` pointer back to the Rust `InetSocket::LegacyTcp` wrapper, allowing C code to trigger Rust-side notifications.

Sources: [src/main/host/descriptor/socket/inet/legacy_tcp.rs:33-99](), [src/main/host/descriptor/socket/inet/legacy_tcp.rs:336-444]()

### TCP Sockets (New Rust Implementation)

`TcpSocket` uses a pure Rust TCP state machine (`tcp::TcpState`) and integrates directly with Shadow's network stack.

**TCP Socket Structure**

```rust
pub struct TcpSocket {
    tcp_state: tcp::TcpState<TcpDeps>,      // TCP protocol state machine
    socket_weak: Weak<AtomicRefCell<Self>>, // Self-reference for callbacks
    event_source: StateEventSource,          // Notifies listeners of state changes
    status: FileStatus,                      // O_NONBLOCK, etc.
    file_state: FileState,                   // READABLE, WRITABLE
    association: Option<AssociationHandle>,  // Binding to network interface
    connect_result_is_pending: bool,         // Non-blocking connect in progress
    shutdown_status: Option<Shutdown>,       // SHUT_RD, SHUT_WR, SHUT_RDWR
}
```

The TCP state is updated via `with_tcp_state()` which automatically:
1. Executes the provided closure to mutate state
2. Maps `tcp::PollState` to `FileState` flags (READABLE/WRITABLE)
3. Notifies the host if packets are ready to send
4. Triggers listeners of state changes

Sources: [src/main/host/descriptor/socket/inet/tcp.rs:33-46](), [src/main/host/descriptor/socket/inet/tcp.rs:107-195]()

### UDP Sockets

`UdpSocket` implements connectionless datagram transmission with message boundaries preserved.

**UDP Socket Structure**

```rust
pub struct UdpSocket {
    event_source: StateEventSource,
    status: FileStatus,
    state: FileState,
    shutdown_status: ShutdownFlags,
    send_buffer: MessageBuffer<MessageSendHeader>,  // Outgoing datagrams
    recv_buffer: MessageBuffer<MessageRecvHeader>,  // Incoming datagrams
    peer_addr: Option<SocketAddrV4>,                // For connected UDP
    bound_addr: Option<SocketAddrV4>,
    association: Option<AssociationHandle>,
}
```

UDP uses `MessageBuffer` (distinct from `SharedBuf`) which stores messages with headers:

```rust
struct MessageSendHeader {
    src: SocketAddrV4,
    dst: SocketAddrV4,
    packet_priority: FifoPacketPriority,
}

struct MessageRecvHeader {
    src: SocketAddrV4,
    dst: SocketAddrV4,
    recv_time: EmulatedTime,
}
```

Each message is stored as a `Bytes` object (from the `bytes` crate) allowing zero-copy transfer when moving data between buffers and packets.

Sources: [src/main/host/descriptor/socket/inet/udp.rs:37-54](), [src/main/host/descriptor/socket/inet/udp.rs:608-641]()

### Netlink Sockets

`NetlinkSocket` provides access to kernel network configuration, currently supporting `NETLINK_ROUTE` for interface queries.

**Netlink Operations**

When a netlink socket receives `RTM_GETLINK` or `RTM_GETADDR` requests:

1. Socket parses the netlink message header (`nlmsghdr`)
2. Generates responses for configured interfaces (localhost and eth0)
3. Formats responses using the `neli` crate for netlink serialization
4. Stores responses in the socket's `SharedBuf` for the application to read

The socket maintains interface configurations:

```rust
struct Interface {
    address: Ipv4Addr,      // 127.0.0.1 or default_ip
    label: String,          // "lo" or "eth0"
    prefix_len: u8,         // 8 or 24
    if_type: Arphrd,        // Loopback or Ether
    mtu: u32,
    scope: RtScope,         // Host or Universe
    index: u32,             // 1 or 2
}
```

Sources: [src/main/host/descriptor/socket/netlink.rs:41-104](), [src/main/host/descriptor/socket/netlink.rs:549-807]()

## Buffer Management

Shadow uses different buffering strategies depending on the file type and protocol requirements.

### SharedBuf for Pipes and Unix Sockets

`SharedBuf` provides a multi-reader, multi-writer buffer with explicit reader/writer tracking and state notifications.

**SharedBuf Architecture**

```mermaid
graph TD
    subgraph "SharedBuf"
        SB["SharedBuf"]
        QUEUE["queue: ByteQueue"]
        STATE["state: BufferState"]
        READERS["num_readers: u16"]
        WRITERS["num_writers: u16"]
        EVENTS["event_source: EventSource"]
        
        SB --> QUEUE
        SB --> STATE
        SB --> READERS
        SB --> WRITERS
        SB --> EVENTS
    end
    
    subgraph "Buffer Handles"
        RH["ReaderHandle"]
        WH["WriterHandle"]
        BH["BufferHandle (listener)"]
    end
    
    subgraph "Connected Files"
        PIPE_R["Pipe (read end)"]
        PIPE_W["Pipe (write end)"]
        UNIX_1["UnixSocket peer 1"]
        UNIX_2["UnixSocket peer 2"]
    end
    
    PIPE_R -->|add_reader()| RH
    PIPE_W -->|add_writer()| WH
    UNIX_1 -->|add_reader/writer()| RH
    UNIX_1 -->|add_reader/writer()| WH
    UNIX_2 -->|add_reader/writer()| RH
    UNIX_2 -->|add_reader/writer()| WH
    
    RH --> SB
    WH --> SB
    BH --> SB
    
    SB -->|state changes| PIPE_R
    SB -->|state changes| PIPE_W
    SB -->|state changes| UNIX_1
    SB -->|state changes| UNIX_2
```

**BufferState Flags**

```rust
pub struct BufferState: u8 {
    const READABLE = 0b00000001;      // Has data to read
    const WRITABLE = 0b00000010;      // Has space to write
    const NO_READERS = 0b00000100;    // All readers closed
    const NO_WRITERS = 0b00001000;    // All writers closed
}
```

When `num_readers` or `num_writers` changes, the buffer updates `BufferState` and notifies listeners. This allows pipes to return `EPIPE` when all readers close, or return EOF when all writers close.

Sources: [src/main/host/descriptor/shared_buf.rs:9-29](), [src/main/host/descriptor/shared_buf.rs:220-240]()

### ByteQueue for Stream and Packet Data

`ByteQueue` stores data as a linked list of chunks, supporting both stream mode (chunks can be merged) and packet mode (chunk boundaries preserved).

**ByteQueue Chunk Types**

```mermaid
graph LR
    subgraph "ByteQueue"
        BQ["bytes: LinkedList&lt;ByteChunk&gt;"]
    end
    
    subgraph "ByteChunk"
        BC["ByteChunk"]
        BC_TYPE["chunk_type: ChunkType"]
        BC_DATA["data: BytesWrapper"]
        
        BC --> BC_TYPE
        BC --> BC_DATA
    end
    
    subgraph "ChunkType"
        STREAM["Stream (mergeable)"]
        PACKET["Packet (boundary preserved)"]
    end
    
    subgraph "BytesWrapper"
        BW_MUT["Mutable(BytesMut)"]
        BW_IMM["Immutable(Bytes)"]
    end
    
    BC_TYPE --> STREAM
    BC_TYPE --> PACKET
    BC_DATA --> BW_MUT
    BC_DATA --> BW_IMM
```

`ByteQueue` uses the `bytes` crate's `Bytes` and `BytesMut` types for efficient memory management:
- `BytesMut::try_unsplit()` can merge consecutive allocations without copying
- `Bytes` provides cheap clones via reference counting
- Zero-copy transfer between queues using `pop_chunk()` / `push_chunk()`

**Pipe Write Modes**

Pipes switch between stream and packet modes based on `O_DIRECT` flag:

| Mode | Trigger | Behavior |
|------|---------|----------|
| Stream | `O_DIRECT` cleared | Consecutive writes merge into single chunk |
| Packet | `O_DIRECT` set | Each write becomes separate chunk (up to PIPE_BUF bytes) |

Sources: [src/main/utility/byte_queue.rs:11-33](), [src/main/utility/byte_queue.rs:73-128](), [src/main/utility/byte_queue.rs:130-173]()

### MessageBuffer for UDP

UDP uses `MessageBuffer<H>` which stores messages with typed headers (source/dest addresses, timestamps, priorities).

```rust
pub struct MessageBuffer<H> {
    buffer: LinkedList<(Bytes, H)>,  // Message + header pairs
    buffer_size: usize,               // Current total bytes
    max_size: usize,                  // Maximum buffer size
}
```

Each UDP message is stored with its `MessageSendHeader` or `MessageRecvHeader`, preserving datagram boundaries and metadata.

Sources: [src/main/host/descriptor/socket/inet/udp.rs:608-676]()

## State Management and Lifecycle

### File State Coordination

```mermaid
stateDiagram-v2
    [*] --> ACTIVE
    ACTIVE --> READABLE: Data available
    ACTIVE --> WRITABLE: Buffer space available
    READABLE --> ACTIVE: Data consumed
    WRITABLE --> ACTIVE: Buffer full
    ACTIVE --> CLOSED: close() called
    READABLE --> CLOSED: close() called
    WRITABLE --> CLOSED: close() called
    CLOSED --> [*]
```

File state management involves coordination between:

- **Buffer state**: Whether read/write buffers have space or data
- **Connection state**: For sockets, whether connected/listening/closed
- **Error conditions**: Such as peer disconnection or network errors

Sources: [src/main/host/descriptor/mod.rs:121-148]()

### Reference Counting and Cleanup

The descriptor system uses multiple levels of reference counting:

1. **`Arc<AtomicRefCell<T>>`**: Thread-safe reference counting for file objects
2. **`OpenFile`**: Ensures exactly one open file instance per file object  
3. **`LegacyFileCounter`**: Reference counting for legacy C objects
4. **`Descriptor`**: May contain either new or legacy file references

When the last reference is dropped, cleanup occurs in the correct order to prevent resource leaks and ensure proper network protocol termination.

Sources: [src/main/host/descriptor/mod.rs:374-471](), [src/main/host/descriptor/mod.rs:614-660]()

---

# Page: Network Packet Processing

# Network Packet Processing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/main/host/descriptor/descriptor.c](src/main/host/descriptor/descriptor.c)
- [src/main/host/descriptor/descriptor.h](src/main/host/descriptor/descriptor.h)
- [src/main/host/descriptor/descriptor_types.h](src/main/host/descriptor/descriptor_types.h)
- [src/main/host/descriptor/epoll.c](src/main/host/descriptor/epoll.c)
- [src/main/host/descriptor/epoll.h](src/main/host/descriptor/epoll.h)
- [src/main/host/descriptor/socket.c](src/main/host/descriptor/socket.c)
- [src/main/host/descriptor/socket.h](src/main/host/descriptor/socket.h)
- [src/main/host/descriptor/tcp.c](src/main/host/descriptor/tcp.c)
- [src/main/host/descriptor/tcp.h](src/main/host/descriptor/tcp.h)
- [src/main/host/descriptor/tcp_retransmit_tally.cc](src/main/host/descriptor/tcp_retransmit_tally.cc)
- [src/main/network/packet.rs](src/main/network/packet.rs)

</details>



This document covers Shadow's network packet representation and the processing pipeline for TCP sockets, including the packet structure, TCP state machine, buffer management, retransmission logic, and packet flow through the network stack. For socket-level descriptor management and I/O multiplexing, see page 4.1. For epoll event monitoring, see page 4.3.

## Packet Structure and Representation

Shadow's packet system is designed to support both the legacy C TCP implementation and the new Rust TCP stack. The core packet types provide thread-safe reference counting and separate IP-level headers from transport-level data.

### PacketRc and Packet Structure

Packet Structure Hierarchy:
```mermaid
classDiagram
    class PacketRc {
        -inner: Arc~Packet~
        +new_ipv4_tcp(header, payload, priority) PacketRc
        +new_ipv4_udp(src, dst, payload, priority) PacketRc
        +clone() PacketRc
        +from_raw(packet_ptr) PacketRc
        +into_raw() *mut Packet
        +borrow_raw(packet_ptr) PacketRc
    }
    
    class Packet {
        -header: Header
        -data: Data  
        -meta: Metadata
        -_counter: ObjectCounter
        +payload() Vec~Bytes~
        +len() usize
        +payload_len() usize
        +ipv4_tcp_header() Option~tcp::TcpHeader~
        +src_ipv4_address() SocketAddrV4
        +dst_ipv4_address() SocketAddrV4
        +add_status(status)
        +priority() FifoPacketPriority
    }
    
    class Header {
        -src: IpAddr
        -dst: IpAddr
        -_tos: TypeOfService
        +len() usize
    }
    
    class Data {
        <<enumeration>>
        LegacyTcp(AtomicRefCell~TcpData~)
        Tcp(TcpData)
        Udp(UdpData)
        +len() usize
        +payload_len() usize
    }
    
    class TcpData {
        -header: TcpHeader
        -payload: Vec~Bytes~
    }
    
    class TcpHeader {
        -src_port: u16
        -dst_port: u16
        -flags: tcp::TcpFlags
        -sequence: u32
        -acknowledgement: u32
        -window_size: u16
        -selective_acks: Option~TcpSelectiveAcks~
        -timestamp: Option~u32~
    }
    
    class Metadata {
        -priority: FifoPacketPriority
        -statuses: Option~RefCell~Vec~~
    }
    
    PacketRc --> Packet : Arc
    Packet --> Header
    Packet --> Data
    Packet --> Metadata
    Data --> TcpData
    TcpData --> TcpHeader
```

The `PacketRc` wrapper provides thread-safe reference counting through `Arc<Packet>`. Although thread-safe, concurrent writes to packet status metadata may cause panics, so `PacketRc::new_copy_inner()` should be used when sending packets across threads.

Sources: [src/main/network/packet.rs:78-246](), [src/main/network/packet.rs:264-300](), [src/main/network/packet.rs:459-485](), [src/main/network/packet.rs:489-535](), [src/main/network/packet.rs:538-612]()

### Legacy C TCP Integration

The `Data::LegacyTcp` variant uses `AtomicRefCell<TcpData>` to provide mutable access for the legacy C TCP stack, which modifies packet headers and payload after creation. The legacy C code interacts with packets through FFI functions:

| C Function | Rust Equivalent | Purpose |
|------------|-----------------|---------|
| `packet_new_tcp()` | `PacketRc::new_ipv4_tcp()` | Create new TCP packet |
| `packet_ref()` | `PacketRc::clone()` | Increment reference count |
| `packet_unref()` | `Drop` trait | Decrement reference count |
| `packet_getTCPHeader()` | `Packet::ipv4_tcp_header()` | Extract TCP header |

The Rust code uses `PacketRc::from_raw()` and `PacketRc::into_raw()` to transfer ownership across the FFI boundary. The `borrow_raw()` and `borrow_raw_mut()` methods allow temporary borrowing without transferring ownership.

Sources: [src/main/network/packet.rs:149-219](), [src/main/network/packet.rs:490-496]()

### Packet Status Tracking

Shadow tracks packet lifecycle through a comprehensive `PacketStatus` enum that logs movement through the network stack. The `Packet::add_status()` method appends status checkpoints, which are logged when trace-level logging is enabled:

| Status | Description | Location |
|--------|-------------|----------|
| `SndCreated` | Packet created by sender | `_tcp_createPacketWithoutPayload()` |
| `SndTcpEnqueueThrottled` | Queued in TCP throttle buffer | `_tcp_bufferPacketOut()` |
| `SndTcpEnqueueRetransmit` | Added to retransmit queue | `_tcp_addRetransmit()` |
| `SndTcpRetransmitted` | Packet retransmitted | `_tcp_retransmitPacket()` |
| `SndSocketBuffered` | Stored in socket output buffer | `legacysocket_addToOutputBuffer()` |
| `SndInterfaceSent` | Sent by network interface | Network interface |
| `RcvSocketProcessed` | Processed by receiving socket | `legacysocket_pushInPacket()` |
| `RcvTcpEnqueueUnordered` | Queued in unordered input | `_tcp_bufferPacketIn()` |
| `RcvSocketBuffered` | Stored in socket input buffer | `legacysocket_addToInputBuffer()` |

The status tracking helps with debugging packet flow and identifying where packets are dropped or delayed in the network stack.

Sources: [src/main/network/packet.rs:14-39](), [src/main/network/packet.rs:401-408]()

## TCP State Machine

The legacy TCP implementation in Shadow follows the standard TCP state machine with additional states for handling server sockets and connection management.

### TCP States and Transitions

TCP State Machine:
```mermaid
stateDiagram-v2
    [*] --> TCPS_CLOSED
    TCPS_CLOSED --> TCPS_LISTEN: tcp_enterServerMode()
    TCPS_CLOSED --> TCPS_SYNSENT: connect()
    
    TCPS_LISTEN --> TCPS_SYNRECEIVED: SYN received
    
    TCPS_SYNSENT --> TCPS_ESTABLISHED: SYN+ACK received
    TCPS_SYNSENT --> TCPS_CLOSED: RST or timeout
    
    TCPS_SYNRECEIVED --> TCPS_ESTABLISHED: ACK received
    TCPS_SYNRECEIVED --> TCPS_CLOSED: RST
    
    TCPS_ESTABLISHED --> TCPS_FINWAIT1: close()/shutdown(WR)
    TCPS_ESTABLISHED --> TCPS_CLOSEWAIT: FIN received
    
    TCPS_FINWAIT1 --> TCPS_FINWAIT2: ACK of FIN
    TCPS_FINWAIT1 --> TCPS_CLOSING: FIN received
    TCPS_FINWAIT1 --> TCPS_TIMEWAIT: FIN+ACK received
    
    TCPS_FINWAIT2 --> TCPS_TIMEWAIT: FIN received
    
    TCPS_CLOSING --> TCPS_TIMEWAIT: ACK of FIN
    
    TCPS_CLOSEWAIT --> TCPS_LASTACK: close()
    
    TCPS_LASTACK --> TCPS_CLOSED: ACK of FIN
    
    TCPS_TIMEWAIT --> TCPS_CLOSED: timeout (CONFIG_TCPCLOSETIMER_DELAY)
    
    note right of TCPS_ESTABLISHED
        Normal data transfer state
        WAS_ESTABLISHED flag set
    end note
    
    note right of TCPS_TIMEWAIT
        Schedules _tcp_runCloseTimerExpiredTask()
        Default delay: 120 seconds
        Child sockets: 1 second
    end note
```

The `_tcp_setState()` function manages state transitions and updates descriptor status flags accordingly. Key status updates:

| TCP State | FileState Flags | Notes |
|-----------|----------------|-------|
| `TCPS_LISTEN` | `ACTIVE` set | Ready to accept connections |
| `TCPS_ESTABLISHED` | `ACTIVE` \| `WRITABLE` set | Normal data transfer |
| `TCPS_CLOSED` | `ACTIVE` cleared | Socket no longer usable |

Sources: [src/main/host/descriptor/tcp.c:35-51](), [src/main/host/descriptor/tcp.c:662-768]()

### Server Mode and Child Sockets

Server sockets operate in a parent-child model where the listening socket spawns child sockets for each accepted connection:

Server Socket Architecture:
```mermaid
graph TB
    subgraph "Parent (Listening Socket)"
        Parent["TCP* parent"]
        Server["TCPServer* server"]
        Parent --> Server
        
        Children["children: GHashTable"]
        Pending["pending: GQueue"]
        PendingMax["pendingMax: guint"]
        
        Server --> Children
        Server --> Pending
        Server --> PendingMax
    end
    
    subgraph "Child Sockets"
        Child1["TCP* child1"]
        Child2["TCP* child2"]
        ChildN["TCP* childN"]
        
        TCPChild1["TCPChild* child"]
        Child1 --> TCPChild1
        TCPChild1 --> Parent
        
        State1["state: TCPCS_INCOMPLETE"]
        State2["state: TCPCS_PENDING"]
        State3["state: TCPCS_ACCEPTED"]
        
        TCPChild1 --> State1
        State1 --> State2: connection established
        State2 --> State3: accept() called
    end
    
    Children --> Child1
    Children --> Child2
    Children --> ChildN
    
    Pending --> Child2
```

The `TCPServer` structure manages the accept queue and tracks connection state:
- `children` hash table: All child sockets indexed by `hash(peerIP, peerPort)`
- `pending` queue: Child sockets ready for `accept()` (in `TCPCS_PENDING` state)
- `pendingMax`: Maximum backlog size (capped at `SHADOW_SOMAXCONN`)

Child socket lifecycle:
1. **INCOMPLETE**: SYN received, handshake in progress
2. **PENDING**: Connection established, waiting in accept queue
3. **ACCEPTED**: Socket returned by `accept()`, unparented from server

Sources: [src/main/host/descriptor/tcp.c:73-111](), [src/main/host/descriptor/tcp.c:283-330](), [src/main/host/descriptor/tcp.c:351-385]()

## TCP Buffer Management and Packet Flow

The TCP implementation uses multiple queues to manage packet flow, enforce congestion control, and ensure reliable in-order delivery.

### TCP Buffer Architecture

TCP Buffer Hierarchy:
```mermaid
flowchart TD
    subgraph "Send Path"
        UserSend["User: tcp_sendUserData()"]
        ThrottledOut["throttledOutput: PriorityQueue<br/>(Congestion control)"]
        RetransmitQueue["retransmit.queue: GHashTable<br/>(Reliability)"]
        OutputBuf["outputBuffer: GQueue<br/>(Socket layer)"]
        OutputCtrl["outputControlBuffer: GQueue<br/>(Control packets)"]
        NetworkOut["Network: legacysocket_pullOutPacket()"]
        
        UserSend --> ThrottledOut
        ThrottledOut --> Flush["_tcp_flush()<br/>(Send window check)"]
        Flush --> RetransmitQueue
        Flush --> OutputBuf
        Flush --> OutputCtrl
        OutputCtrl --> NetworkOut
        OutputBuf --> NetworkOut
    end
    
    subgraph "Receive Path"
        NetworkIn["Network: legacysocket_pushInPacket()"]
        TCPProcess["_tcp_processPacket()"]
        UnorderedIn["unorderedInput: PriorityQueue<br/>(Out-of-order packets)"]
        InputBuf["inputBuffer: GQueue<br/>(In-order data)"]
        UserRecv["User: tcp_receiveUserData()"]
        
        NetworkIn --> TCPProcess
        TCPProcess --> UnorderedIn
        UnorderedIn --> ProcessOrdered["_tcp_processOrderedPackets()"]
        ProcessOrdered --> InputBuf
        InputBuf --> UserRecv
    end
    
    subgraph "Sequence Number Tracking"
        SendNext["send.next: Next outgoing seq"]
        SendUnacked["send.unacked: Oldest unacked"]
        RecvNext["receive.next: Next expected seq"]
        RecvEnd["receive.end: FIN sequence"]
    end
```

### TCP Send Path

The send path implements congestion control through multiple queue stages:

1. **throttledOutput** (`PriorityQueue`): Buffers packets waiting for send window space
   - Checked against congestion window (`cong.cwnd`) and receive window
   - Size tracked by `tcp->throttledOutputLength`
   - Packets added via `_tcp_bufferPacketOut()`

2. **retransmit.queue** (`GHashTable`): Stores sent but unacknowledged packets
   - Keyed by sequence number for fast lookup
   - Size tracked by `tcp->retransmit.queueLength`
   - Packets added via `_tcp_addRetransmit()`
   - Cleared by `_tcp_clearRetransmit()` on ACK receipt

3. **outputBuffer/outputControlBuffer** (`GQueue`): Socket-layer output queues
   - Control packets (priority 0) use `outputControlBuffer`
   - Data packets use `outputBuffer`
   - Total size tracked by `socket->outputBufferLength`

Send Window Calculation:
```
send.window = min(cong.cwnd, receive.lastWindow)
canSend = (send.next - send.unacked) < send.window
```

Sources: [src/main/host/descriptor/tcp.c:115-245](), [src/main/host/descriptor/tcp.c:817-852](), [src/main/host/descriptor/tcp.c:978-997]()

### TCP Receive Path

The receive path handles out-of-order packets and enforces in-order delivery to the application:

1. **Packet Processing** (`_tcp_processPacket()`):
   - Validates sequence numbers against `receive.next` and `receive.window`
   - Stores out-of-order packets in `unorderedInput`
   - Generates ACKs (delayed or immediate based on heuristics)

2. **unorderedInput** (`PriorityQueue`): Holds packets with `sequence >= receive.next`
   - Packets sorted by sequence number
   - Size tracked by `tcp->unorderedInputLength`
   - Buffered via `_tcp_bufferPacketIn()`

3. **In-Order Processing** (`_tcp_processOrderedPackets()`):
   - Drains `unorderedInput` for packets matching `receive.next`
   - Updates `receive.next` as data is consumed
   - Moves payload to socket `inputBuffer`

4. **inputBuffer** (`GQueue`): Socket-layer input queue
   - Contains in-order packets ready for `read()`
   - Size tracked by `socket->inputBufferLength`
   - Application reads via `tcp_receiveUserData()`

Sequence Number Tracking:
- `receive.start`: Initial sequence number (ISN from SYN)
- `receive.next`: Next expected sequence number
- `receive.end`: Sequence number of FIN (if received)
- `receive.window`: Advertised receive window in packets

Sources: [src/main/host/descriptor/tcp.c:224-245](), [src/main/host/descriptor/tcp.c:835-852](), [src/main/host/descriptor/tcp.c:1294-1400]()

### Partial Packet Handling

When a user reads less data than available in a packet, TCP tracks the partial read state:

```mermaid
flowchart LR
    subgraph "Partial Read State"
        PartialPacket["partialUserDataPacket: Packet*"]
        PartialOffset["partialOffset: guint"]
    end
    
    subgraph "Read Flow"
        UserRead["tcp_receiveUserData()"]
        PopPacket["Pop from inputBuffer"]
        ReadPartial["Read partial data"]
        SaveState["Save packet + offset"]
        NextRead["Next read() continues"]
        
        UserRead --> PopPacket
        PopPacket --> ReadPartial
        ReadPartial --> SaveState
        SaveState --> PartialPacket
        SaveState --> PartialOffset
        NextRead --> PartialPacket
    end
```

The `partialUserDataPacket` and `partialOffset` fields allow efficient handling of partial reads without copying data.

Sources: [src/main/host/descriptor/tcp.c:234-236](), [src/main/host/descriptor/tcp.c:1673-1759]()

## Quality of Service and Rate Limiting

Shadow implements sophisticated QoS mechanisms including active queue management and rate limiting to simulate realistic network conditions.

### CoDel Queue Management

The CoDel (Controlled Delay) algorithm prevents bufferbloat by monitoring standing queue delay:

```mermaid
flowchart TD
    subgraph "CoDel Algorithm"
        Push["push(packet, now)"] --> QLen{Queue Length < LIMIT?}
        QLen -->|Yes| Enqueue["Add to VecDeque"]
        QLen -->|No| DropFull["Drop (buffer full)"]
        
        Pop["pop(now)"] --> PopInner["codel_pop()"]
        PopInner --> Delay["Calculate standing_delay"]
        Delay --> Target{delay < TARGET?}
        Target -->|Yes| GoodState["Set Store mode"]
        Target -->|No| BadState["Check interval"]
        
        BadState --> DropDecision{Should drop?}
        DropDecision -->|Yes| DropMode["Enter Drop mode"]
        DropDecision -->|No| StoreMode["Stay in Store mode"]
    end
    
    subgraph "Parameters"
        Params["TARGET: 10ms<br/>INTERVAL: 100ms<br/>LIMIT: unlimited"]
    end
```

Sources: [src/main/network/router/codel_queue.rs:20-33](), [src/main/network/router/codel_queue.rs:125-148]()

### Token Bucket Rate Limiting

The `Relay` component uses token bucket algorithms to enforce bandwidth limits:

```mermaid
graph LR
    subgraph "Token Bucket"
        Capacity["capacity: u64"]
        Balance["balance: u64"] 
        RefillInc["refill_increment: u64"]
        RefillInt["refill_interval: SimulationTime"]
    end
    
    subgraph "Rate Limiting Flow"
        Remove["conforming_remove(size)"] --> HasTokens{balance >= size?}
        HasTokens -->|Yes| Success["Remove tokens, return Ok"]
        HasTokens -->|No| Block["Return blocking duration"]
        
        LazyRefill["lazy_refill()"] --> UpdateBalance["balance += tokens"]
        RefillInt --> LazyRefill
    end
    
    subgraph "Relay Integration"
        Forward["forward_until_blocked()"] --> Remove
        Block --> ScheduleLater["schedule forward_later()"]
    end
```

Sources: [src/main/network/relay/token_bucket.rs:14-86](), [src/main/network/relay/mod.rs:201-273]()

## Network Routing and Forwarding

Shadow's routing system uses the Host's packet device registry to implement flexible routing policies while maintaining deterministic packet delivery.

### Routing Architecture

```mermaid
graph TB
    subgraph "Host Packet Device Registry"
        Host["Host::get_packet_device(addr)"]
        Host --> Router1["Router (public IP)"]
        Host --> Router2["Router (loopback)"]  
        Host --> Relay1["Relay (upstream)"]
    end
    
    subgraph "Packet Forwarding"
        SrcDev["Source PacketDevice"]
        SrcDev --> Relay["Relay::forward_until_blocked()"]
        Relay --> GetDst["host.get_packet_device(dst_ip)"]
        GetDst --> DstDev["Destination PacketDevice"]
        DstDev --> Push["dst.push(packet)"]
    end
    
    subgraph "Rate Limiting"
        IsLocal{src == dst?}
        IsLocal -->|Yes| NoLimit["No rate limit"]
        IsLocal -->|No| TokenBucket["Apply token bucket"]
        Relay --> IsLocal
    end
```

Sources: [src/main/network/relay/mod.rs:211-271](), [src/main/network/router/mod.rs:48-74]()

### Packet Priority and Scheduling

Shadow supports packet prioritization through priority queues and control packet handling:

| Priority | Packet Type | Queue Location | Description |
|----------|-------------|----------------|-------------|
| 0 | Control packets | `outputControlBuffer` | TCP control (SYN, ACK, FIN) |
| >0 | Data packets | `outputBuffer` | User data, sequence-based priority |

The priority system ensures control packets are sent before data packets, maintaining protocol correctness:

```mermaid
flowchart LR
    subgraph "Socket Output Processing"
        AddToOutput["legacysocket_addToOutputBuffer()"]
        Priority{packet.priority == 0?}
        AddToOutput --> Priority
        Priority -->|Yes| ControlQ["outputControlBuffer"]
        Priority -->|No| DataQ["outputBuffer"]  
    end
    
    subgraph "Packet Removal"
        RemoveOutput["legacysocket_removeFromOutputBuffer()"]
        CheckControl{outputControlBuffer empty?}
        RemoveOutput --> CheckControl
        CheckControl -->|No| PopControl["Pop from control buffer"]
        CheckControl -->|Yes| PopData["Pop from data buffer"]
    end
```

Sources: [src/main/host/descriptor/socket.c:396-443]()

---

# Page: Epoll Event Monitoring

# Epoll Event Monitoring

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/main/host/descriptor/descriptor.c](src/main/host/descriptor/descriptor.c)
- [src/main/host/descriptor/descriptor.h](src/main/host/descriptor/descriptor.h)
- [src/main/host/descriptor/descriptor_types.h](src/main/host/descriptor/descriptor_types.h)
- [src/main/host/descriptor/epoll.c](src/main/host/descriptor/epoll.c)
- [src/main/host/descriptor/epoll.h](src/main/host/descriptor/epoll.h)
- [src/main/host/descriptor/socket.c](src/main/host/descriptor/socket.c)
- [src/main/host/descriptor/socket.h](src/main/host/descriptor/socket.h)
- [src/main/host/descriptor/tcp.c](src/main/host/descriptor/tcp.c)
- [src/main/host/descriptor/tcp.h](src/main/host/descriptor/tcp.h)
- [src/main/host/descriptor/tcp_retransmit_tally.cc](src/main/host/descriptor/tcp_retransmit_tally.cc)
- [src/main/network/packet.rs](src/main/network/packet.rs)

</details>



This document describes Shadow's implementation of the `epoll` I/O multiplexing mechanism. It covers the `Epoll` descriptor, `EpollWatch` structures, event readiness checking for edge-triggered and level-triggered modes, deterministic event ordering, and integration with the descriptor status notification system. For general descriptor management, see page 4. For socket implementations that use epoll, see pages 4.1 and 4.2.

## Overview

Shadow's epoll implementation provides I/O multiplexing by monitoring multiple file descriptors and notifying applications when descriptors become ready for I/O operations. The implementation maintains watch structures for each monitored descriptor, tracks their readiness state, and supports both level-triggered (default) and edge-triggered modes, as well as one-shot event notification.

The epoll system consists of:
- An `Epoll` descriptor that acts as the epoll instance
- `EpollWatch` structures that wrap and monitor individual file descriptors
- `StatusListener` callbacks that receive notifications when descriptor states change
- Hash tables for efficient lookup of watched and ready descriptors
- Deterministic event ordering to ensure reproducible simulation results

**Architecture Diagram: Epoll Component Relationships**

```mermaid
graph TB
    subgraph "Epoll Instance"
        Epoll["Epoll<br/>(LegacyFile)"]
        WatchingTable["watching<br/>GHashTable&lt;EpollKey*, EpollWatch*&gt;"]
        ReadyTable["ready<br/>GHashTable&lt;EpollKey*, EpollWatch*&gt;"]
        WatchCounter["watch_id_counter<br/>uint64_t"]
        
        Epoll --> WatchingTable
        Epoll --> ReadyTable
        Epoll --> WatchCounter
    end
    
    subgraph "Watch Structure"
        EpollWatch["EpollWatch"]
        WatchID["id: uint64_t"]
        WatchFD["fd: int"]
        WatchEvent["event: struct epoll_event"]
        WatchFlags["flags: EpollWatchFlags"]
        WatchListener["listener: StatusListener*"]
        WatchObject["watchObject: EpollWatchObject"]
        LastReported["last_reported_event_time"]
        
        EpollWatch --> WatchID
        EpollWatch --> WatchFD
        EpollWatch --> WatchEvent
        EpollWatch --> WatchFlags
        EpollWatch --> WatchListener
        EpollWatch --> WatchObject
        EpollWatch --> LastReported
    end
    
    subgraph "Watched Descriptors"
        LegacyFile["LegacyFile<br/>(TCP, File, etc)"]
        GenericFile["File<br/>(Rust types)"]
        EventSource["event_source<br/>StateEventSource"]
        
        LegacyFile --> EventSource
        GenericFile --> EventSource
    end
    
    WatchingTable -->|contains| EpollWatch
    ReadyTable -->|contains| EpollWatch
    WatchObject -->|references| LegacyFile
    WatchObject -->|references| GenericFile
    WatchListener -->|registered with| EventSource
    EventSource -->|notifies| WatchListener
    WatchListener -->|calls| EpollCallback["_epoll_fileStatusChanged"]
    EpollCallback -->|updates| ReadyTable
```

Sources: [src/main/host/descriptor/epoll.c:69-117](), [src/main/host/descriptor/epoll.c:176-218](), [src/main/host/descriptor/descriptor.c:20-44]()

## Epoll Instance Structure

The `Epoll` structure extends `LegacyFile` and maintains two primary hash tables for managing watches. The instance itself is a descriptor that can be monitored by other epoll instances.

| Field | Type | Purpose |
|-------|------|---------|
| `super` | `LegacyFile` | Base descriptor functionality |
| `watching` | `GHashTable*` | Maps `EpollKey` to `EpollWatch` for all registered descriptors |
| `ready` | `GHashTable*` | Maps `EpollKey` to `EpollWatch` for descriptors with reportable events |
| `watch_id_counter` | `uint64_t` | Counter for assigning unique IDs to watches for deterministic ordering |

The `EpollKey` structure indexes watches by a tuple of file descriptor number and object pointer, allowing the same file descriptor to be added multiple times if backed by different objects:

| Field | Type | Purpose |
|-------|------|---------|
| `fd` | `int` | File descriptor number |
| `objectPtr` | `uintptr_t` | Pointer to watched object (as integer to prevent dereferencing) |

Sources: [src/main/host/descriptor/epoll.c:96-117](), [src/main/host/descriptor/epoll.h:15-18]()

## EpollWatch Structure

Each `EpollWatch` wraps a monitored descriptor and tracks its state, event configuration, and readiness status.

| Field | Type | Purpose |
|-------|------|---------|
| `id` | `uint64_t` | Unique identifier for deterministic ordering |
| `watchType` | `EpollWatchTypes` | Either `EWT_LEGACY_FILE` or `EWT_GENERIC_FILE` |
| `watchObject` | `EpollWatchObject` | Union containing pointer to watched object |
| `fd` | `int` | File descriptor being watched |
| `listener` | `StatusListener*` | Receives status change notifications |
| `event` | `struct epoll_event` | Event configuration from application |
| `flags` | `EpollWatchFlags` | Current watch state |
| `last_reported_event_time` | `CEmulatedTime` | Last time an event was reported for fairness |
| `referenceCount` | `gint` | Reference count for memory management |

The `watchObject` union allows watching both legacy C descriptors (`LegacyFile*`) and new Rust file objects (`File*`):

```c
union _EpollWatchObject {
    LegacyFile* as_legacy_file;
    const File* as_file;
};
```

Sources: [src/main/host/descriptor/epoll.c:69-91](), [src/main/host/descriptor/epoll.c:57-67]()

## Watch State Flags

The `EpollWatchFlags` enum tracks the current state of a watch using a bitfield. These flags control event detection and reporting behavior.

**State Tracking Flags**

| Flag | Purpose |
|------|---------|
| `EWF_ACTIVE` | Underlying descriptor is initialized and operational |
| `EWF_READABLE` | Descriptor has data available for reading |
| `EWF_WRITEABLE` | Descriptor has space available for writing |
| `EWF_CLOSED` | Descriptor has been closed |
| `EWF_WATCHING` | Watch is currently valid and in the `watching` table |

**Event Configuration Flags**

| Flag | Purpose |
|------|---------|
| `EWF_WAITINGREAD` | Application requested read events (`EPOLLIN`) |
| `EWF_WAITINGWRITE` | Application requested write events (`EPOLLOUT`) |
| `EWF_EDGETRIGGER` | Edge-triggered mode enabled (`EPOLLET`) |
| `EWF_ONESHOT` | One-shot mode enabled (`EPOLLONESHOT`) |

**Event Reporting Flags**

| Flag | Purpose |
|------|---------|
| `EWF_READCHANGED` | Read state changed since last report (for edge-triggered) |
| `EWF_WRITECHANGED` | Write state changed since last report (for edge-triggered) |
| `EWF_EDGETRIGGER_REPORTED` | An event was already reported in edge-triggered mode |
| `EWF_ONESHOT_REPORTED` | An event was already reported in one-shot mode |

Sources: [src/main/host/descriptor/epoll.c:24-55]()

## Watch Management Operations

The `epoll_control` function implements the `epoll_ctl` system call, supporting three operations: add, modify, and delete watches.

**State Diagram: Watch Lifecycle**

```mermaid
stateDiagram-v2
    [*] --> Created: EPOLL_CTL_ADD
    Created --> Watching: listener_added
    Watching --> Ready: _epoll_fileStatusChanged
    Ready --> Watching: event_collected
    Watching --> Modified: EPOLL_CTL_MOD
    Modified --> Watching: flags_updated
    Modified --> Ready: _epoll_fileStatusChanged
    Watching --> Deleted: EPOLL_CTL_DEL
    Ready --> Deleted: EPOLL_CTL_DEL
    Deleted --> [*]: unref
    
    note right of Watching
        EWF_WATCHING flag set
        in watching table only
    end note
    
    note right of Ready
        EWF_WATCHING flag set
        in both watching and ready tables
    end note
    
    note right of Deleted
        EWF_WATCHING flag cleared
        removed from all tables
    end note
```

**EPOLL_CTL_ADD Operation**

When adding a new watch ([epoll.c:493-542]()):
1. Check if descriptor is already closed (returns `-EBADF`)
2. Check if watch already exists (returns `-EEXIST`)
3. Create new `EpollWatch` with unique ID from `watch_id_counter`
4. Set `EWF_WATCHING` flag
5. Insert into `watching` hash table
6. Create and register `StatusListener` with the descriptor
7. Monitor all status changes (`FileState_ACTIVE | FileState_CLOSED | FileState_READABLE | FileState_WRITABLE`)
8. Call `_epoll_fileStatusChanged` to check initial readiness

**EPOLL_CTL_MOD Operation**

When modifying an existing watch ([epoll.c:545-564]()):
1. Lookup existing watch (returns `-ENOENT` if not found)
2. Update `event` structure with new configuration
3. Clear `EWF_EDGETRIGGER_REPORTED` and `EWF_ONESHOT_REPORTED` flags to allow re-reporting
4. Call `_epoll_fileStatusChanged` to re-evaluate readiness with new event mask

**EPOLL_CTL_DEL Operation**

When deleting a watch ([epoll.c:567-591]()):
1. Lookup existing watch (returns `-ENOENT` if not found)
2. Clear `EWF_WATCHING` flag
3. Stop listening for status changes (`statuslistener_setMonitorStatus` with `SLF_NEVER`)
4. Remove listener from descriptor
5. Remove from `ready` table (if present)
6. Remove from `watching` table
7. Decrement reference count (watch freed when count reaches zero)

Sources: [src/main/host/descriptor/epoll.c:462-612]()

## Event Readiness Detection

The core readiness logic is implemented in `_epollwatch_isReady`, which determines if a watch should report an event based on its current state and event configuration.

**Flow Diagram: Readiness Check Logic**

```mermaid
flowchart TD
    Start["_epollwatch_isReady()"] --> CheckClosed{"flags & EWF_CLOSED?"}
    CheckClosed -->|Yes| NotReady["return FALSE"]
    CheckClosed -->|No| CheckActive{"flags & EWF_ACTIVE?"}
    CheckActive -->|No| NotReady
    CheckActive -->|Yes| CheckWatching{"flags & EWF_WATCHING?"}
    CheckWatching -->|No| NotReady
    CheckWatching -->|Yes| CheckEvents["Check for events"]
    
    CheckEvents --> HasReadEvent{"readable && waitingread?"}
    HasReadEvent -->|Yes| EdgeMode1{"EDGETRIGGER?"}
    HasReadEvent -->|No| HasWriteEvent
    
    EdgeMode1 -->|Yes| ReadChanged{"READCHANGED || !REPORTED?"}
    EdgeMode1 -->|No| IsReady
    ReadChanged -->|Yes| IsReady["isReady = TRUE"]
    ReadChanged -->|No| HasWriteEvent
    
    HasWriteEvent{"writeable && waitingwrite?"} -->|Yes| EdgeMode2{"EDGETRIGGER?"}
    HasWriteEvent -->|No| CheckOneShot
    
    EdgeMode2 -->|Yes| WriteChanged{"WRITECHANGED || !REPORTED?"}
    EdgeMode2 -->|No| IsReady
    WriteChanged -->|Yes| IsReady
    WriteChanged -->|No| CheckOneShot
    
    CheckOneShot{"isReady && ONESHOT?"} -->|No| ReturnReady["return isReady"]
    CheckOneShot -->|Yes| OneShotReported{"ONESHOT_REPORTED?"}
    OneShotReported -->|Yes| NotReady
    OneShotReported -->|No| ReturnReady
    
    IsReady --> CheckOneShot
    NotReady --> End([return FALSE])
    ReturnReady --> End2([return isReady])
```

The readiness determination follows these rules:

1. **Basic Prerequisites** ([epoll.c:393-395]()):
   - Descriptor must not be closed (`EWF_CLOSED` unset)
   - Descriptor must be active (`EWF_ACTIVE` set)
   - Watch must be in watching table (`EWF_WATCHING` set)

2. **Level-Triggered Mode (default)** ([epoll.c:412-416]()):
   - Reports ready whenever the condition exists
   - Read event: `EWF_READABLE && EWF_WAITINGREAD`
   - Write event: `EWF_WRITEABLE && EWF_WAITINGWRITE`

3. **Edge-Triggered Mode** (`EPOLLET`) ([epoll.c:403-411]()):
   - Reports ready only when state changes or first notification
   - Read event requires: `EWF_READCHANGED` OR not yet reported (`!EWF_EDGETRIGGER_REPORTED`)
   - Write event requires: `EWF_WRITECHANGED` OR not yet reported
   - Prevents duplicate notifications for same state

4. **One-Shot Mode** (`EPOLLONESHOT`) ([epoll.c:420-422]()):
   - Reports ready at most once until watch is modified
   - Blocked by `EWF_ONESHOT_REPORTED` flag
   - Application must call `EPOLL_CTL_MOD` to re-arm

Sources: [src/main/host/descriptor/epoll.c:389-425]()

## Status Update and Change Detection

The `_epollwatch_updateStatus` function synchronizes the watch's flags with the current state of the underlying descriptor and detects state transitions.

**Status Update Process** ([epoll.c:345-387]()):

1. **Preserve Lazy Flags**: Save flags that are only updated when events are collected:
   - `EWF_READCHANGED`, `EWF_WRITECHANGED`
   - `EWF_WATCHING`
   - `EWF_EDGETRIGGER_REPORTED`, `EWF_ONESHOT_REPORTED`

2. **Query Descriptor Status**: Obtain current `FileState` from watched object:
   - For `EWT_LEGACY_FILE`: call `legacyfile_getStatus()`
   - For `EWT_GENERIC_FILE`: call `file_getStatus()`

3. **Update State Flags**: Map `FileState` bits to `EpollWatchFlags`:
   - `FileState_ACTIVE` → `EWF_ACTIVE`
   - `FileState_READABLE` → `EWF_READABLE`
   - `FileState_WRITABLE` → `EWF_WRITEABLE`
   - `FileState_CLOSED` → `EWF_CLOSED`

4. **Update Configuration Flags**: Map `epoll_event.events` to flags:
   - `EPOLLIN` → `EWF_WAITINGREAD`
   - `EPOLLOUT` → `EWF_WAITINGWRITE`
   - `EPOLLET` → `EWF_EDGETRIGGER`
   - `EPOLLONESHOT` → `EWF_ONESHOT`

5. **Detect Transitions**: Set change flags for edge-triggered support:
   - If `EWF_READABLE` changed: set `EWF_READCHANGED`
   - If `EWF_WRITEABLE` changed: set `EWF_WRITECHANGED`

6. **Restore Lazy Flags**: Merge back the preserved flags

Sources: [src/main/host/descriptor/epoll.c:345-387]()

## StatusListener Integration

Each `EpollWatch` registers a `StatusListener` with the watched descriptor's event source. This listener receives callbacks when the descriptor's status changes.

**Event Flow Diagram: Descriptor to Epoll Notification**

```mermaid
sequenceDiagram
    participant Desc as LegacyFile/File
    participant EventSrc as StateEventSource
    participant Listener as StatusListener
    participant Epoll as Epoll Instance
    participant Watch as EpollWatch
    
    Note over Desc: Status changes<br/>(e.g., data arrives)
    Desc->>Desc: legacyfile_adjustStatus()
    Desc->>EventSrc: notify_listeners()
    EventSrc->>Listener: callback()
    Listener->>Epoll: _epoll_fileStatusChanged()
    Epoll->>Watch: _epollwatch_updateStatus()
    Watch->>Desc: legacyfile_getStatus()
    Desc-->>Watch: FileState flags
    Watch->>Watch: update flags
    Epoll->>Watch: _epollwatch_isReady()
    Watch-->>Epoll: isReady boolean
    
    alt Watch is ready
        Epoll->>Epoll: add to ready table
        Epoll->>Epoll: legacyfile_adjustStatus()<br/>set READABLE
    else Watch not ready
        Epoll->>Epoll: remove from ready table
    end
```

**Listener Registration** ([epoll.c:210-217]()):

When creating an `EpollWatch`, a `StatusListener` is constructed with:
- Callback function: `_epoll_fileStatusChanged`
- Callback object: The `Epoll` instance
- User data: An `EpollKey` identifying the watch
- Destructor: `g_free` to clean up the key

The listener is then added to the descriptor's event source:
- For `EWT_LEGACY_FILE`: `legacyfile_addListener()`
- For `EWT_GENERIC_FILE`: `file_addListener()`

**Status Change Callback** ([epoll.c:737-775]()):

When `_epoll_fileStatusChanged` is invoked:
1. Lookup the `EpollWatch` using the provided `EpollKey`
2. Call `_epollwatch_updateStatus()` to synchronize flags
3. Check if watch is ready using `_epollwatch_isReady()`
4. If ready and not in `ready` table: add watch and increment reference count
5. If not ready and in `ready` table: remove watch and decrement reference count
6. If watch is closed (`EWF_CLOSED`): remove from `watching` table
7. Update epoll instance's `FileState_READABLE` status based on `ready` table size

Sources: [src/main/host/descriptor/epoll.c:172-218](), [src/main/host/descriptor/epoll.c:737-775]()

## Event Collection and Reporting

The `epoll_getEvents` function implements the `epoll_wait` system call, collecting ready events and reporting them to the application in a deterministic order.

**Event Collection Algorithm** ([epoll.c:619-735]()):

1. **Prepare Ready List**:
   - Extract all keys from `ready` hash table
   - Sort keys by file descriptor using `_epollkey_compare`
   - Ensures deterministic iteration order across simulation runs

2. **Iterate Ready Watches**:
   - For each key in sorted order, lookup corresponding `EpollWatch`
   - Check if watch is still ready using `_epollwatch_isReady()`
   - If not ready, add to `not_ready_list` for later removal

3. **Report Events** (up to `eventArrayLength`):
   - Copy `epoll_event` structure to output array
   - Clear `events` field and set appropriate bits:
     - `EPOLLIN` if `EWF_READABLE && EWF_WAITINGREAD`
     - `EPOLLOUT` if `EWF_WRITEABLE && EWF_WAITINGWRITE`
   - Record current time in `last_reported_event_time` for fairness
   - Clear `EWF_READCHANGED` and `EWF_WRITECHANGED` flags
   - Set `EWF_EDGETRIGGER_REPORTED` if edge-triggered
   - Set `EWF_ONESHOT_REPORTED` if one-shot mode
   - Add to `not_ready_list` if no longer ready after reporting

4. **Cleanup**:
   - Remove watches in `not_ready_list` from `ready` table
   - Update epoll instance's `FileState_READABLE` status
   - Return number of events collected in `nEvents`

Sources: [src/main/host/descriptor/epoll.c:619-735]()

## Deterministic Event Ordering

Shadow guarantees deterministic execution across simulation runs. The epoll implementation ensures deterministic event ordering through multiple mechanisms.

**Ordering Mechanisms**

| Mechanism | Purpose | Implementation |
|-----------|---------|----------------|
| Watch ID Counter | Total ordering of watches | `watch_id_counter` incremented on each `EPOLL_CTL_ADD` |
| Sort by FD | Primary sort key | `_epollkey_compare` sorts by `fd` field |
| Sort by Timestamp | Fairness across watches | `_epollwatch_compare` prioritizes older `last_reported_event_time` |
| Stable Sorting | Consistent ordering | Use stable sort algorithms on watch lists |

**Two-Level Sorting Strategy** ([epoll.c:153-169]()):

The `_epollwatch_compare` function implements a two-level comparison:

1. **Primary: Report Time** - Prioritize watches whose events were reported longest ago:
   - If `watch_1->last_reported_event_time < watch_2->last_reported_event_time`: return -1 (watch_1 first)
   - If timestamps differ: return 1 (watch_2 first)
   - Ensures fairness: no watch is starved of event reporting

2. **Secondary: Watch ID** - If timestamps are equal (both never reported or same time):
   - Compare `watch_1->id` with `watch_2->id`
   - Watch IDs are unique and monotonically increasing
   - Provides stable, deterministic ordering

**Deterministic Collection Process** ([epoll.c:625-648]()):

Event collection must iterate hash tables deterministically:

1. Extract all keys from `ready` hash table into a `GList`
2. Sort the list using `_epollkey_compare` (sorts by `fd`)
3. Iterate the sorted list to collect events
4. This O(n log n) operation ensures reproducibility

The comment in the code explicitly states the performance tradeoff:
> "Using a list here has some potential performance implications: O(n) to loop the hash table and create the list of values, O(n) to sort the list, O(n) for our iteration of the list. We think that the ready list is typically small and so 3*O(n) will be small in practice."

Sources: [src/main/host/descriptor/epoll.c:153-169](), [src/main/host/descriptor/epoll.c:619-648]()

## Edge-Triggered vs Level-Triggered Modes

The epoll implementation supports both edge-triggered (`EPOLLET`) and level-triggered (default) event notification modes.

**Comparison Table**

| Aspect | Level-Triggered (Default) | Edge-Triggered (`EPOLLET`) |
|--------|---------------------------|----------------------------|
| Reporting | Reports event whenever condition is true | Reports event only when condition changes |
| Re-notification | Every `epoll_wait` call | Only after state transition or explicit re-arm |
| State tracking | Current state only | Requires tracking previous state |
| Flag usage | `EWF_READABLE`, `EWF_WRITEABLE` | Adds `EWF_READCHANGED`, `EWF_WRITECHANGED`, `EWF_EDGETRIGGER_REPORTED` |
| Application requirement | Must read/write until `EAGAIN` to avoid busy-waiting | Explicitly required by API contract |
| Implementation | Simple condition check | Change detection and reporting flag management |

**Edge-Triggered Behavior Example**

Consider a TCP socket receiving data:

```
Time | Event | Flags | Reported? | Reason
-----|-------|-------|-----------|-------
T1   | 100 bytes arrive | READABLE, READCHANGED | Yes | First notification
T2   | epoll_wait | READABLE | No | Already reported, no change
T3   | App reads 50 bytes | READABLE | No | Still readable, no change
T4   | epoll_wait | READABLE | No | Still no change
T5   | 50 bytes arrive | READABLE, READCHANGED | Yes | New data arrived (state changed)
T6   | App reads 100 bytes | !READABLE, READCHANGED | No | Not readable anymore
```

After event collection at T1 and T5, the `EWF_READCHANGED` flag is cleared and `EWF_EDGETRIGGER_REPORTED` is set, preventing re-notification until the next state transition.

Sources: [src/main/host/descriptor/epoll.c:403-411](), [src/main/host/descriptor/epoll.c:675-689]()

## One-Shot Mode

The `EPOLLONESHOT` flag implements one-shot notification where an event is reported at most once until the watch is re-armed with `EPOLL_CTL_MOD`.

**One-Shot State Machine**

```mermaid
stateDiagram-v2
    [*] --> Armed: EPOLL_CTL_ADD/MOD<br/>with EPOLLONESHOT
    Armed --> Fired: event_reported
    Fired --> Armed: EPOLL_CTL_MOD
    Armed --> [*]: EPOLL_CTL_DEL
    Fired --> [*]: EPOLL_CTL_DEL
    
    note right of Armed
        EWF_ONESHOT set
        EWF_ONESHOT_REPORTED clear
        Can report events
    end note
    
    note right of Fired
        EWF_ONESHOT set
        EWF_ONESHOT_REPORTED set
        Cannot report events
    end note
```

**Implementation Details** ([epoll.c:420-422](), [epoll.c:686-689]()):

1. **Initial State**: When `EPOLLONESHOT` is set, `EWF_ONESHOT` flag is set but `EWF_ONESHOT_REPORTED` is clear

2. **Event Reporting**: When an event is reported in `epoll_getEvents`:
   - Event is added to output array
   - `EWF_ONESHOT_REPORTED` flag is set
   - Watch may remain in `ready` table but will not report again

3. **Readiness Blocking**: In `_epollwatch_isReady`:
   ```c
   if(isReady && (watch->flags & EWF_ONESHOT) && (watch->flags & EWF_ONESHOT_REPORTED)) {
       isReady = FALSE;
   }
   ```

4. **Re-arming**: When application calls `EPOLL_CTL_MOD`:
   - Both `EWF_EDGETRIGGER_REPORTED` and `EWF_ONESHOT_REPORTED` are cleared
   - Watch can report events again
   - Readiness is re-evaluated with `_epoll_fileStatusChanged`

**Use Case**: One-shot mode is commonly used in multithreaded servers where multiple threads call `epoll_wait` on the same epoll instance. After one thread handles a connection, the descriptor is automatically disarmed to prevent multiple threads from operating on the same connection concurrently.

Sources: [src/main/host/descriptor/epoll.c:420-422](), [src/main/host/descriptor/epoll.c:558-560](), [src/main/host/descriptor/epoll.c:686-689]()

## Memory Management and Cleanup

The epoll implementation uses reference counting for memory management and provides cleanup operations for simulation shutdown.

**Reference Counting**

`EpollWatch` structures use manual reference counting:
- Initial count: 1 when created in `_epollwatch_new`
- Incremented: When added to `ready` table (via `_epollwatch_ref`)
- Decremented: When removed from tables or watch is deleted (via `_epollwatch_unref`)
- Freed: When count reaches 0 in `_epollwatch_free`

**Watch Cleanup** ([epoll.c:220-236]()):

When an `EpollWatch` is freed:
1. Remove `StatusListener` from watched descriptor
2. Unref the listener
3. Unref or drop the watched object (depending on type)
4. Free the `EpollWatch` structure

**Epoll Instance Cleanup**

The `epoll_clearWatchListeners` function ([epoll.c:272-309]()) is called during descriptor close:
1. Extract all watches from `watching` table into a sorted list
2. For each watch:
   - Call `statuslistener_setMonitorStatus(watch->listener, FileState_NONE, SLF_NEVER)` to stop monitoring
   - Remove listener from watched descriptor
3. This prevents callbacks from firing after epoll is closed

The `epoll_reset` function ([epoll.c:311-317]()) provides a complete cleanup:
1. Call `epoll_clearWatchListeners()` to stop all monitoring
2. Clear `ready` hash table (unrefs all watches)
3. Clear `watching` hash table (unrefs all watches)
4. Epoll instance becomes empty but usable

**Descriptor Free** ([epoll.c:257-270]()):

When the epoll descriptor is freed:
1. Destroy `watching` hash table (unrefs all watches)
2. Destroy `ready` hash table (unrefs remaining watches)
3. Clear base descriptor
4. Free `Epoll` structure

Sources: [src/main/host/descriptor/epoll.c:220-236](), [src/main/host/descriptor/epoll.c:257-270](), [src/main/host/descriptor/epoll.c:272-317]()

---

# Page: Build System and Language Integration

# Build System and Language Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.bumpversion.cfg](.bumpversion.cfg)
- [CMakeLists.txt](CMakeLists.txt)
- [setup](setup)
- [src/CMakeLists.txt](src/CMakeLists.txt)
- [src/Cargo.lock](src/Cargo.lock)
- [src/lib/formatting-nostd/Cargo.toml](src/lib/formatting-nostd/Cargo.toml)
- [src/lib/linux-api/Cargo.toml](src/lib/linux-api/Cargo.toml)
- [src/lib/log-c2rust/Cargo.toml](src/lib/log-c2rust/Cargo.toml)
- [src/lib/logger/Cargo.toml](src/lib/logger/Cargo.toml)
- [src/lib/pod/Cargo.toml](src/lib/pod/Cargo.toml)
- [src/lib/shadow-build-common/Cargo.toml](src/lib/shadow-build-common/Cargo.toml)
- [src/lib/shadow-shim-helper-rs/Cargo.toml](src/lib/shadow-shim-helper-rs/Cargo.toml)
- [src/lib/shim/Cargo.toml](src/lib/shim/Cargo.toml)
- [src/lib/shmem/Cargo.toml](src/lib/shmem/Cargo.toml)
- [src/lib/tcp/Cargo.toml](src/lib/tcp/Cargo.toml)
- [src/lib/vasi-macro/Cargo.toml](src/lib/vasi-macro/Cargo.toml)
- [src/lib/vasi-sync/Cargo.toml](src/lib/vasi-sync/Cargo.toml)
- [src/main/Cargo.toml](src/main/Cargo.toml)
- [src/test/Cargo.toml](src/test/Cargo.toml)
- [src/test/signal/signals-extra.yaml](src/test/signal/signals-extra.yaml)

</details>



This document covers Shadow's build system architecture, including its hybrid Rust/C implementation, dependency management, and the integration mechanisms that enable seamless interoperability between languages. For information about the individual Rust libraries and their APIs, see [Rust Core Libraries and Dependencies](#5.1). For details about the C-Rust FFI bindings and interoperability mechanisms, see [C-Rust FFI and Interoperability](#5.2). For build configuration and setup procedures, see [Build Configuration and Setup](#5.3).

## Build System Architecture

Shadow uses a hybrid build system that combines CMake for overall project orchestration with Cargo workspaces for Rust component management. This architecture enables both legacy C components and modern Rust code to coexist while maintaining clean separation of concerns.

```mermaid
graph TD
    subgraph "Build Entry Points"
        SETUP["setup (Python Script)"]
        CMAKE["CMakeLists.txt"]
        CARGO_ROOT["src/Cargo.toml (Workspace)"]
    end
    
    subgraph "Build Orchestration"
        CMAKE --> CMAKE_RUST["CMake Rust Integration"]
        CMAKE --> CMAKE_C["CMake C Compilation"]
        CARGO_ROOT --> CARGO_WORKSPACE["Cargo Workspace Resolution"]
    end
    
    subgraph "Code Generation"
        CBINDGEN["cbindgen (Rust→C Headers)"]
        BINDGEN["bindgen (C→Rust Bindings)"]
        BUILD_SCRIPTS["build.rs Scripts"]
    end
    
    subgraph "Output Artifacts"
        SHADOW_BIN["shadow Binary"]
        SHIM_LIB["shadow-shim.so"]
        STATIC_LIBS["Static Libraries"]
        C_HEADERS["Generated C Headers"]
    end
    
    SETUP --> CMAKE
    CMAKE_RUST --> CARGO_WORKSPACE
    BUILD_SCRIPTS --> CBINDGEN
    BUILD_SCRIPTS --> BINDGEN
    
    CARGO_WORKSPACE --> SHIM_LIB
    CMAKE_RUST --> SHADOW_BIN
    CMAKE_C --> STATIC_LIBS
    CBINDGEN --> C_HEADERS
    
    style SETUP fill:#e1f5fe
    style CMAKE fill:#e8f5e8
    style CARGO_ROOT fill:#fff3e0
    style SHADOW_BIN fill:#f3e5f5
```

Sources: [CMakeLists.txt:1-190](), [setup:1-328](), [src/Cargo.toml:1-61]()

The build system operates through several key mechanisms:

| Component | Purpose | Technology | Configuration |
|-----------|---------|------------|---------------|
| **CMake** | Project orchestration, C compilation | CMake 3.13.4+ | [CMakeLists.txt:8]() |
| **Cargo** | Rust compilation, dependency management | Cargo workspace resolver v2 | [src/Cargo.toml:8]() |
| **Python Setup** | Developer convenience interface | Python 3 | [setup:1]() |
| **Code Generation** | C-Rust bindings | cbindgen, bindgen | Multiple build.rs |

## Rust Workspace Structure

Shadow organizes its Rust code using a Cargo workspace with 31 member crates, each serving specific simulation or infrastructure purposes. The workspace uses resolver version 2 to prevent feature contamination between build and runtime dependencies.

```mermaid
graph TB
    subgraph "Workspace Root"
        WORKSPACE["src/Cargo.toml<br/>resolver = '2'"]
    end
    
    subgraph "Core Application"
        MAIN["main/<br/>shadow-rs"]
        TEST["test/<br/>shadow-tests"]
    end
    
    subgraph "System Interface Libraries"
        LINUX_API["lib/linux-api/<br/>linux-api"]
        SHIM_HELPER["lib/shadow-shim-helper-rs/<br/>shadow-shim-helper-rs"]
        SHIM["lib/shim/<br/>shadow-shim"]
        SHMEM["lib/shmem/<br/>shadow_shmem"]
    end
    
    subgraph "Utility Libraries"
        LOGGER["lib/logger/<br/>logger"]
        POD["lib/pod/<br/>shadow-pod"]
        VASI["lib/vasi/<br/>vasi"]
        VASI_SYNC["lib/vasi-sync/<br/>vasi-sync"]
        TSC["lib/tsc/<br/>shadow_tsc"]
    end
    
    subgraph "Build Infrastructure"
        BUILD_COMMON["lib/shadow-build-common/<br/>shadow-build-common"]
        BUILD_INFO["lib/shadow-build-info/<br/>shadow-build-info"]
    end
    
    WORKSPACE --> MAIN
    WORKSPACE --> TEST
    WORKSPACE --> LINUX_API
    WORKSPACE --> SHIM_HELPER
    WORKSPACE --> SHIM
    WORKSPACE --> SHMEM
    WORKSPACE --> LOGGER
    WORKSPACE --> POD
    WORKSPACE --> VASI
    WORKSPACE --> VASI_SYNC
    WORKSPACE --> TSC
    WORKSPACE --> BUILD_COMMON
    WORKSPACE --> BUILD_INFO
    
    style WORKSPACE fill:#e1f5fe
    style MAIN fill:#e8f5e8
    style SHIM fill:#ffebee
    style BUILD_COMMON fill:#f3e5f5
```

Sources: [src/Cargo.toml:10-31](), [src/main/Cargo.toml:1-87](), [src/test/Cargo.toml:1-255]()

Key workspace characteristics:

- **Resolver Version 2**: Prevents build dependency features from enabling in runtime dependencies [src/Cargo.toml:2-8]()
- **Edition 2024**: All crates use the latest Rust edition [src/Cargo.toml:34]()
- **Optimized Dev Builds**: `opt-level = 1` to reduce stack usage in the shim [src/Cargo.toml:41-48]()
- **Debug Symbols**: Release builds retain debugging symbols [src/Cargo.toml:60]()

## Language Integration Architecture

Shadow integrates Rust and C components through a sophisticated FFI layer that uses automatic code generation to maintain type safety and API consistency across language boundaries.

```mermaid
graph LR
    subgraph "Rust Core"
        SHADOW_RS["shadow-rs<br/>(Main Library)"]
        LINUX_API_RS["linux-api<br/>(Kernel Bindings)"]
        SHIM_HELPER_RS["shadow-shim-helper-rs<br/>(Shared Utilities)"]
    end
    
    subgraph "Code Generation Layer"
        CBINDGEN_PROC["cbindgen Process<br/>rust → headers"]
        BINDGEN_PROC["bindgen Process<br/>headers → rust"]
        BUILD_RS["build.rs Scripts"]
    end
    
    subgraph "Generated Artifacts"
        C_HEADERS["Generated C Headers<br/>(.h files)"]
        RUST_BINDINGS["Generated Rust Bindings<br/>(.rs files)"]
    end
    
    subgraph "C Components"
        C_LEGACY["Legacy C Code"]
        C_WRAPPERS["C FFI Wrappers"]
        GLIB_DEPS["GLib Dependencies"]
    end
    
    subgraph "Dynamic Library"
        SHIM_SO["shadow-shim.so<br/>(Injected Library)"]
    end
    
    SHADOW_RS --> CBINDGEN_PROC
    BUILD_RS --> CBINDGEN_PROC
    BUILD_RS --> BINDGEN_PROC
    C_LEGACY --> BINDGEN_PROC
    
    CBINDGEN_PROC --> C_HEADERS
    BINDGEN_PROC --> RUST_BINDINGS
    
    C_HEADERS --> C_WRAPPERS
    RUST_BINDINGS --> SHIM_HELPER_RS
    
    SHIM_HELPER_RS --> SHIM_SO
    C_WRAPPERS --> SHIM_SO
    GLIB_DEPS --> C_WRAPPERS
    
    style CBINDGEN_PROC fill:#e1f5fe
    style BINDGEN_PROC fill:#fff3e0
    style SHIM_SO fill:#ffebee
```

Sources: [src/lib/shadow-build-common/Cargo.toml:8-11](), [src/lib/linux-api/Cargo.toml:12](), [src/lib/shim/Cargo.toml:37-40]()

The integration uses several code generation tools:

| Tool | Purpose | Configuration | Usage |
|------|---------|---------------|--------|
| **cbindgen** | Generate C headers from Rust | [src/lib/shadow-build-common/Cargo.toml:14]() | Rust → C API exposure |
| **bindgen** | Generate Rust bindings from C | [src/lib/shadow-build-common/Cargo.toml:13]() | C → Rust API consumption |
| **build.rs** | Build script automation | Multiple files | Orchestrates code generation |
| **system-deps** | System dependency discovery | [src/main/Cargo.toml:79]() | Finds GLib, pkg-config |

## Build Configuration Matrix

Shadow supports multiple build configurations controlled through CMake options and Cargo features, enabling different optimization and debugging modes.

```mermaid
graph TD
    subgraph "Build Modes"
        DEBUG["Debug Mode<br/>CMAKE_BUILD_TYPE=Debug"]
        RELEASE["Release Mode<br/>CMAKE_BUILD_TYPE=Release"]
    end
    
    subgraph "CMake Options"
        SHADOW_TEST["SHADOW_TEST<br/>(Build Tests)"]
        SHADOW_WERROR["SHADOW_WERROR<br/>(Warnings as Errors)"]
        SHADOW_PERF_TIMERS["SHADOW_USE_PERF_TIMERS<br/>(Performance Instrumentation)"]
    end
    
    subgraph "Cargo Features"
        PERF_TIMERS_FEATURE["perf_timers<br/>(Runtime Timers)"]
        STD_FEATURE["std<br/>(Standard Library)"]
        C_BINDINGS_FEATURE["c_bindings<br/>(FFI Generation)"]
    end
    
    subgraph "Compilation Flags"
        DEBUG_FLAGS["-O0 -ggdb -DDEBUG"]
        RELEASE_FLAGS["-O3 -ggdb -DNDEBUG"]
        COMMON_FLAGS["-fno-omit-frame-pointer<br/>-Wreturn-type -Wswitch"]
    end
    
    DEBUG --> DEBUG_FLAGS
    RELEASE --> RELEASE_FLAGS
    
    SHADOW_PERF_TIMERS --> PERF_TIMERS_FEATURE
    SHADOW_TEST --> STD_FEATURE
    
    style DEBUG fill:#ffebee
    style RELEASE fill:#e8f5e8
    style COMMON_FLAGS fill:#f3e5f5
```

Sources: [CMakeLists.txt:130-140](), [CMakeLists.txt:144-151](), [src/main/Cargo.toml:71-72]()

Build configuration is controlled through:

- **CMake Variables**: Set via `cmake -D` or the setup script [setup:200-205]()
- **Cargo Features**: Conditional compilation in Rust crates [src/main/Cargo.toml:71-72]()
- **Environment Variables**: `VERBOSE`, `LANGUAGE` for build customization [setup:183,201]()

## Dependency Management

Shadow manages dependencies through multiple package managers and build systems, with careful coordination to ensure compatibility across the hybrid Rust/C codebase.

```mermaid
graph TB
    subgraph "External Dependencies"
        CRATES_IO["crates.io<br/>(Rust Dependencies)"]
        PKG_CONFIG["pkg-config<br/>(System Libraries)"]
        GIT_DEPS["Git Dependencies<br/>(Custom Forks)"]
    end
    
    subgraph "System Requirements"
        GLIB["GLib 2.58+<br/>(C Library)"]
        CMAKE_MIN["CMake 3.13.4+<br/>(Build System)"]
        LINUX_KERNEL["Linux Kernel APIs<br/>(syscalls, headers)"]
    end
    
    subgraph "Rust Dependency Resolution"
        CARGO_LOCK["Cargo.lock<br/>(Version Lock)"]
        WORKSPACE_DEPS["Workspace Dependencies<br/>(Internal Crates)"]
        FEATURE_RESOLUTION["Feature Resolution<br/>(Resolver v2)"]
    end
    
    subgraph "Build-time Dependencies"
        BINDGEN_DEP["bindgen 0.72.0<br/>(C→Rust)"]
        CBINDGEN_DEP["cbindgen 0.29.0<br/>(Rust→C)"]
        CC_DEP["cc 1.2<br/>(C Compiler)"]
        SYSTEM_DEPS["system-deps 7.0<br/>(pkg-config)"]
    end
    
    CRATES_IO --> CARGO_LOCK
    PKG_CONFIG --> GLIB
    GLIB --> SYSTEM_DEPS
    
    CARGO_LOCK --> WORKSPACE_DEPS
    WORKSPACE_DEPS --> FEATURE_RESOLUTION
    
    BINDGEN_DEP --> BUILD_TIME["Build Script Execution"]
    CBINDGEN_DEP --> BUILD_TIME
    CC_DEP --> BUILD_TIME
    SYSTEM_DEPS --> BUILD_TIME
    
    style CARGO_LOCK fill:#e1f5fe
    style GLIB fill:#fff3e0
    style BUILD_TIME fill:#f3e5f5
```

Sources: [src/Cargo.lock:1-4](), [CMakeLists.txt:78](), [src/main/Cargo.toml:84-86]()

Critical dependency relationships:

- **Custom Bytes Fork**: Modified to expose `try_unsplit` method [src/main/Cargo.toml:20]()
- **GLib Version**: Consistent 2.58+ requirement across all system-deps [src/main/Cargo.toml:86]()
- **Linux Raw Sys**: Direct kernel API access [src/lib/linux-api/Cargo.toml:26]()
- **Version Pinning**: Exact versions for reproducible builds [src/Cargo.lock:3]()

The dependency management ensures that Shadow can build reproducibly across different environments while maintaining compatibility with both modern Rust ecosystems and legacy Linux systems.

---

# Page: Rust Core Libraries and Dependencies

# Rust Core Libraries and Dependencies

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.bumpversion.cfg](.bumpversion.cfg)
- [src/Cargo.lock](src/Cargo.lock)
- [src/lib/formatting-nostd/Cargo.toml](src/lib/formatting-nostd/Cargo.toml)
- [src/lib/linux-api/Cargo.toml](src/lib/linux-api/Cargo.toml)
- [src/lib/log-c2rust/Cargo.toml](src/lib/log-c2rust/Cargo.toml)
- [src/lib/logger/Cargo.toml](src/lib/logger/Cargo.toml)
- [src/lib/pod/Cargo.toml](src/lib/pod/Cargo.toml)
- [src/lib/shadow-build-common/Cargo.toml](src/lib/shadow-build-common/Cargo.toml)
- [src/lib/shadow-shim-helper-rs/Cargo.toml](src/lib/shadow-shim-helper-rs/Cargo.toml)
- [src/lib/shim/Cargo.toml](src/lib/shim/Cargo.toml)
- [src/lib/shmem/Cargo.toml](src/lib/shmem/Cargo.toml)
- [src/lib/tcp/Cargo.toml](src/lib/tcp/Cargo.toml)
- [src/lib/vasi-macro/Cargo.toml](src/lib/vasi-macro/Cargo.toml)
- [src/lib/vasi-sync/Cargo.toml](src/lib/vasi-sync/Cargo.toml)
- [src/main/Cargo.toml](src/main/Cargo.toml)
- [src/test/Cargo.toml](src/test/Cargo.toml)
- [src/test/signal/signals-extra.yaml](src/test/signal/signals-extra.yaml)

</details>



## Purpose and Scope

This document describes the Rust workspace structure in Shadow's codebase, detailing the individual packages (crates), their roles, dependencies, and build configurations. Shadow uses a Cargo workspace to organize multiple Rust packages that compile into different artifacts: static libraries for the main simulator, a shared library for process interposition, and various supporting libraries.

For information about how these Rust components integrate with C code through FFI, see [C-Rust FFI and Interoperability](#5.2). For details on the CMake build configuration that orchestrates the overall build, see [Build Configuration and Setup](#5.3).

## Workspace Organization

Shadow's Rust code is organized as a Cargo workspace located at `src/`, containing multiple packages with different roles and crate types. The workspace enables shared dependencies, unified versioning, and coordinated builds across all packages.

```mermaid
graph TB
    subgraph "Cargo Workspace src/"
        Main["shadow-rs<br/>(rlib + staticlib)<br/>Main simulator"]
        Shim["shadow-shim<br/>(cdylib)<br/>LD_PRELOAD library"]
        ShimHelper["shadow-shim-helper-rs<br/>(rlib + staticlib)<br/>Shared shim code"]
        Tests["shadow-tests<br/>Integration test binaries"]
    end
    
    subgraph "Core Support Libraries"
        LinuxAPI["linux-api<br/>Linux syscall/type definitions"]
        Shmem["shadow_shmem<br/>Shared memory primitives"]
        Logger["logger<br/>Logging infrastructure"]
        VasiSync["vasi-sync<br/>Synchronization primitives"]
    end
    
    subgraph "Utility Libraries"
        TCP["tcp<br/>TCP protocol state machine"]
        LogC2Rust["log-c2rust<br/>C-compatible logging"]
        BuildCommon["shadow-build-common<br/>Build script helpers"]
        FormattingNostd["formatting-nostd<br/>no_std formatting"]
        Pod["shadow-pod<br/>Plain-old-data types"]
        Vasi["vasi<br/>Virtual address space traits"]
        VasiMacro["vasi-macro<br/>Derive macros"]
        AsmUtil["asm_util<br/>Assembly utilities"]
        Scheduler["scheduler<br/>Event scheduling"]
        StdUtil["std-util<br/>Standard library extensions"]
        GmlParser["gml-parser<br/>Network graph parser"]
        BuildInfo["shadow-build-info<br/>Build metadata"]
    end
    
    Main --> ShimHelper
    Main --> LinuxAPI
    Main --> Shmem
    Main --> Logger
    Main --> VasiSync
    Main --> TCP
    Main --> LogC2Rust
    
    Shim --> ShimHelper
    Shim --> LinuxAPI
    Shim --> Shmem
    Shim --> Logger
    Shim --> LogC2Rust
    
    ShimHelper --> Shmem
    ShimHelper --> LinuxAPI
    ShimHelper --> VasiSync
    ShimHelper --> TCP
    
    Tests --> LinuxAPI
    Tests --> VasiSync
    
    LinuxAPI --> Pod
    LinuxAPI --> Vasi
    Shmem --> Pod
    Shmem --> Vasi
    Shmem --> VasiSync
    VasiSync --> Vasi
    
    Main -.->|build.rs| BuildCommon
    Shim -.->|build.rs| BuildCommon
    ShimHelper -.->|build.rs| BuildCommon
```

**Sources:** [src/main/Cargo.toml:1-87](), [src/lib/shim/Cargo.toml:1-50](), [src/lib/shadow-shim-helper-rs/Cargo.toml:1-47](), [src/test/Cargo.toml:1-261]()

## Main Packages

### shadow-rs

The `shadow-rs` package is the core simulator implementation, built as both an `rlib` (for doctests) and a `staticlib` (linked into the final executable by CMake).

**Key Dependencies:**
- `shadow-shim-helper-rs`: Shared code for process/shim communication
- `linux-api`: Linux system call definitions and types
- `shadow_shmem`: Shared memory abstractions
- Network simulation: `gml-parser` for topology parsing, `tcp` for TCP implementation
- Randomization: `rand`, `rand_chacha`, `rand_xoshiro` for deterministic RNG
- Parallelism: `rayon` for parallel execution, `crossbeam` for concurrency primitives
- Configuration: `serde`, `serde_json`, `serde_yaml`, `schemars` for YAML parsing and validation
- Graph processing: `petgraph` for network topology

**Crate Type:** `rlib` and `staticlib`

**Sources:** [src/main/Cargo.toml:1-87]()

### shadow-shim

The `shadow-shim` package is the process interposition library loaded via `LD_PRELOAD` into managed processes. It intercepts system calls using seccomp filters and communicates with Shadow.

**Key Dependencies:**
- `shadow-shim-helper-rs`: Shared IPC protocol definitions
- `linux-api`: System call number definitions and low-level APIs
- `linux-syscall`: Raw system call invocation
- `rustix`: Safe Linux system call wrappers
- `formatting-nostd`, `log-c2rust`: Logging without standard library dependencies

**Crate Type:** `cdylib` (C dynamic library)

**Features:**
- `perf_timers`: Enable performance timing instrumentation

**Sources:** [src/lib/shim/Cargo.toml:1-50]()

### shadow-shim-helper-rs

The `shadow-shim-helper-rs` package contains code shared between Shadow and the shim, including IPC protocol definitions, shared memory structures, and signal handling logic.

**Crate Type:** `rlib` and `staticlib`

**Features:**
- `alloc`: Enable heap allocation support
- `std`: Enable standard library support (implies `alloc`)
- `nix`: Enable `nix` crate for higher-level POSIX APIs

**Key Components:**
- Shared memory type definitions (`HostShmem`, `ProcessShmem`, `ThreadShmem`)
- IPC event types (`ShimEventToShadow`, `ShimEventToShim`)
- Signal handling structures and utilities
- System call parameter marshalling

**Sources:** [src/lib/shadow-shim-helper-rs/Cargo.toml:1-47]()

### shadow-tests

The `shadow-tests` package contains integration test binaries written in Rust. Each binary exercises specific Shadow functionality like sockets, epoll, signals, threading, etc.

**Binary Targets (examples):**
- `test_socket`, `test_bind`, `test_connect`, `test_send_recv`
- `test_epoll`, `test_epoll_edge`
- `test_signals`, `test_fork`, `test_clone`, `test_pthreads`
- `test_pipe`, `test_eventfd`, `test_mmap`

**Features:**
- `extra_tests`: Enable additional tests requiring external dependencies (Tor, TGen)

**Sources:** [src/test/Cargo.toml:1-261]()

## Core Support Libraries

```mermaid
graph LR
    subgraph "System Interface"
        LinuxAPI["linux-api"]
        Logger["logger"]
        FormattingNostd["formatting-nostd"]
    end
    
    subgraph "Memory Management"
        Shmem["shadow_shmem"]
        Pod["shadow-pod<br/>(Plain-old-data)"]
        Vasi["vasi<br/>(Virtual addr traits)"]
    end
    
    subgraph "Synchronization"
        VasiSync["vasi-sync"]
    end
    
    subgraph "Build Support"
        BuildCommon["shadow-build-common"]
        VasiMacro["vasi-macro<br/>(proc-macro)"]
    end
    
    LinuxAPI --> Pod
    LinuxAPI --> Vasi
    
    Shmem --> Pod
    Shmem --> Vasi
    Shmem --> VasiSync
    Shmem --> Logger
    Shmem --> FormattingNostd
    
    VasiSync --> Vasi
    
    Vasi --> VasiMacro
    
    Logger --> LinuxAPI
```

**Sources:** [src/lib/linux-api/Cargo.toml:1-37](), [src/lib/shmem/Cargo.toml:1-30](), [src/lib/vasi-sync/Cargo.toml:1-39]()

### linux-api

The `linux-api` package provides Rust type definitions and wrappers for Linux system calls, types, and constants. It bridges the gap between raw `libc` bindings and safe Rust abstractions.

**Features:**
- `std`: Enable standard library types
- `libc`: Enable `libc` compatibility layer
- `rustix`: Enable `rustix` compatibility layer
- `c_bindings`: Generate C header files via `cbindgen` for FFI

**Key Components:**
- System call number constants
- Type-safe wrappers for `struct stat`, `sockaddr`, etc.
- Signal number and flag definitions
- Error code mappings (`Errno` type)
- Memory protection flags, file descriptor flags

**Dependencies:**
- `bitflags`: Type-safe bitflag definitions
- `num_enum`: Enum to integer conversions
- `bytemuck`: Zero-copy type casting
- `linux-syscall`, `linux-errno`: Raw system call support
- `rustix`, `libc`: Optional compatibility layers

**Sources:** [src/lib/linux-api/Cargo.toml:1-37]()

### shadow_shmem

The `shadow_shmem` package implements shared memory primitives for communication between Shadow and managed processes. It provides lock-free data structures for high-performance state sharing.

**Key Types:**
- `ManagerShmem`: Global configuration shared across all hosts
- `HostShmem`: Per-host state (simulation time, TSC frequency)
- `ProcessShmem`: Per-process state (signal actions, pending signals)
- `ThreadShmem`: Per-thread state (blocked signals, signal stack)
- `HostShmemProtected`: Mutex-protected host state

**Dependencies:**
- `vasi-sync`: Synchronization primitives for shared memory
- `linux-api`: System call wrappers for shared memory operations
- `nix`: POSIX API wrappers

**Crate Type:** `staticlib` and `rlib`

**Sources:** [src/lib/shmem/Cargo.toml:1-30]()

### logger

The `logger` package provides Shadow's logging infrastructure with support for both Rust and C code. It implements a minimal logging backend that can be called from `no_std` contexts.

**Key Features:**
- C-compatible logging functions
- Integration with Rust's `log` crate
- Support for logging from the shim (no standard library)

**Dependencies:**
- `linux-api`: System call wrappers for writing log output

**Crate Type:** `staticlib` and `rlib`

**Sources:** [src/lib/logger/Cargo.toml:1-23]()

### vasi-sync

The `vasi-sync` package provides synchronization primitives designed for shared memory communication, including lock-free channels and lazy initialization.

**Key Types:**
- `SelfContainedChannel`: Lock-free SPSC channel in shared memory
- `LazyLock`: Lazy initialization with atomic guarantees
- `AtomicRefCell`: Interior mutability for shared memory

**Testing Support:**
- `loom` configuration for concurrency testing under Loom
- `miri` support for validation under Miri

**Dependencies:**
- `rustix`: System call wrappers (futex operations)
- `vasi`: Virtual address space abstractions

**Sources:** [src/lib/vasi-sync/Cargo.toml:1-39]()

## Utility Libraries

### tcp

The `tcp` package implements TCP protocol state machines and buffer management, used by Shadow's socket implementations. It is designed to be independent of Shadow's simulation engine for potential reuse.

**Key Components:**
- TCP state machine (`TcpState` enum)
- Send and receive buffer management
- Congestion control algorithms
- Retransmission logic

**Dependencies:**
- `bytes`: Zero-copy buffer management (custom fork with `try_unsplit`)
- `slotmap`: Efficient entity storage with stable handles
- `enum_dispatch`: Performance optimization for polymorphic dispatch

**Sources:** [src/lib/tcp/Cargo.toml:1-15]()

### log-c2rust

The `log-c2rust` package provides a bridge between C logging functions (from c2rust-translated code) and Rust's `log` crate, enabling unified logging across the codebase.

**Key Features:**
- C-compatible logging functions: `log_info`, `log_error`, etc.
- Support for `va_list` arguments (variadic functions)
- Integration with Shadow's `logger` backend

**Dependencies:**
- `formatting-nostd`: Format string parsing without `std`
- `va_list`: C variadic argument handling

**Sources:** [src/lib/log-c2rust/Cargo.toml:1-20]()

### shadow-build-common

The `shadow-build-common` package provides shared utilities for build scripts, centralizing common patterns for FFI binding generation.

**Features:**
- `bindgen`: Enable C-to-Rust binding generation
- `cbindgen`: Enable Rust-to-C header generation

**Usage:** Called from `build.rs` scripts in other packages to generate bindings

**Dependencies:**
- `bindgen`: C header parsing and Rust code generation
- `cbindgen`: Rust API extraction and C header generation
- `cc`: C compiler invocation
- `system-deps`: System dependency detection (glib)

**Sources:** [src/lib/shadow-build-common/Cargo.toml:1-21]()

### Additional Utility Packages

```mermaid
graph TB
    FormattingNostd["formatting-nostd<br/>Format strings without std"]
    Pod["shadow-pod<br/>Plain-old-data traits"]
    Vasi["vasi<br/>Virtual address traits"]
    VasiMacro["vasi-macro<br/>Derive macro for Vasi"]
    AsmUtil["asm_util<br/>Assembly helpers"]
    Scheduler["scheduler<br/>Event scheduling"]
    StdUtil["std-util<br/>Std extensions"]
    GmlParser["gml-parser<br/>GML network parser"]
    BuildInfo["shadow-build-info<br/>Embed build metadata"]
    
    FormattingNostd -->|formats with| VaList["va_list crate"]
    Pod -->|defines| VasiTrait["VirtualAddressSpaceIndependent"]
    Vasi -->|provides| VasiTrait
    VasiMacro -->|generates| VasiImpl["Vasi trait implementations"]
    
    style Pod fill:#f9f9f9
    style Vasi fill:#f9f9f9
    style FormattingNostd fill:#f9f9f9
```

**`formatting-nostd`**: Provides format string parsing and output without depending on the Rust standard library. Used by the shim for logging.

**`shadow-pod`**: Defines the `Pod` trait for plain-old-data types that can be safely copied between address spaces.

**`vasi`**: Defines traits for types that are independent of virtual address space layout (can be shared across processes).

**`vasi-macro`**: Procedural macro crate that automatically derives the `VirtualAddressSpaceIndependent` trait.

**`asm_util`**: Assembly language utilities for low-level operations (context switching, syscall interception).

**`scheduler`**: Event scheduling algorithms and priority queue implementations.

**`std-util`**: Extensions and utilities for standard library types.

**`gml-parser`**: Parser for GML (Graph Modeling Language) files used to specify network topologies.

**`shadow-build-info`**: Embeds Git commit information and build timestamps into the binary.

**Sources:** [src/lib/formatting-nostd/Cargo.toml:1-19](), [src/lib/pod/Cargo.toml:1-10](), [src/lib/vasi-macro/Cargo.toml:1-19]()

## Feature Flags

Shadow uses Cargo feature flags to configure builds for different scenarios:

### Conditional Compilation Features

| Feature | Package(s) | Purpose |
|---------|-----------|---------|
| `perf_timers` | `shadow-rs`, `shadow-shim` | Enable performance timing instrumentation throughout the codebase |
| `extra_tests` | `shadow-tests` | Enable integration tests requiring external dependencies (Tor, TGen) |
| `c_bindings` | `linux-api` | Generate C header files via `cbindgen` for FFI |
| `std` | `shadow-shim-helper-rs`, `linux-api` | Enable standard library features (vs. `no_std`) |
| `alloc` | `shadow-shim-helper-rs` | Enable heap allocation support |
| `nix` | `shadow-shim-helper-rs` | Enable higher-level POSIX API wrappers |
| `libc` | `linux-api` | Enable `libc` compatibility layer |
| `rustix` | `linux-api`, `shadow-shim` | Enable `rustix` safe syscall wrappers |
| `bindgen` | `shadow-build-common` | Enable C-to-Rust binding generation in build scripts |
| `cbindgen` | `shadow-build-common` | Enable Rust-to-C header generation in build scripts |

**Sources:** [src/main/Cargo.toml:71-72](), [src/lib/shim/Cargo.toml:11-12](), [src/test/Cargo.toml:6-7](), [src/lib/linux-api/Cargo.toml:8-12](), [src/lib/shadow-shim-helper-rs/Cargo.toml:11-14]()

## External Dependencies

Shadow relies on several key external dependencies from crates.io:

### Core Runtime Dependencies

```mermaid
graph TB
    subgraph "Async & Concurrency"
        Rayon["rayon<br/>Data parallelism"]
        Crossbeam["crossbeam<br/>Concurrency primitives"]
        AtomicRefcell["atomic_refcell<br/>Interior mutability"]
    end
    
    subgraph "Serialization"
        Serde["serde<br/>Serialization framework"]
        SerdeJson["serde_json<br/>JSON support"]
        SerdeYaml["serde_yaml<br/>YAML support"]
        Schemars["schemars<br/>JSON Schema generation"]
    end
    
    subgraph "Randomization"
        Rand["rand<br/>Random number generation"]
        RandChacha["rand_chacha<br/>ChaCha RNG"]
        RandXoshiro["rand_xoshiro<br/>Xoshiro RNG"]
    end
    
    subgraph "Graph Processing"
        Petgraph["petgraph<br/>Graph data structures"]
    end
    
    subgraph "Low-Level APIs"
        Nix["nix<br/>POSIX API wrappers"]
        Libc["libc<br/>C library bindings"]
        Rustix["rustix<br/>Safe Linux syscalls"]
    end
    
    subgraph "Parsing & CLI"
        Clap["clap<br/>CLI argument parsing"]
        Regex["regex<br/>Regular expressions"]
        Nom["nom<br/>Parser combinators"]
    end
    
    subgraph "Utilities"
        Anyhow["anyhow<br/>Error handling"]
        Log["log<br/>Logging facade"]
        Bitflags["bitflags<br/>Type-safe flags"]
        OnceCell["once_cell<br/>Lazy statics"]
    end
```

**Sources:** [src/Cargo.lock:1-13000]()

### Key External Crates

**Concurrency:**
- `rayon` (1.11.0): Data parallelism for worker threads
- `crossbeam` (0.8.4): Lock-free data structures and channels
- `atomic_refcell` (0.1.13): Interior mutability for concurrent contexts

**Configuration:**
- `clap` (4.5.47): Command-line argument parsing with derive macros
- `serde` (1.0), `serde_json` (1.0.143), `serde_yaml` (0.9): Serialization/deserialization
- `schemars` (1.0): JSON Schema generation for configuration validation

**Randomization:**
- `rand` (0.9.2): Core RNG traits and utilities
- `rand_chacha` (0.9.0): ChaCha20 PRNG for cryptographically secure randomness
- `rand_xoshiro` (0.7.0): Xoshiro PRNG for fast, high-quality randomness

**Graph Processing:**
- `petgraph` (0.8): Graph data structures for network topology modeling

**Low-Level System APIs:**
- `nix` (0.29.0): High-level POSIX API wrappers with features for sockets, signals, IPC, etc.
- `libc` (0.2.175): Raw C library bindings
- `rustix` (0.38.44): Safe, efficient Linux system call wrappers

**Parsing:**
- `regex` (1): Regular expression matching for configuration parsing
- `nom` (8.0.0): Parser combinator framework for GML parsing

**Error Handling:**
- `anyhow` (1.0.99): Flexible error handling with context
- `backtrace` (0.3.75): Stack trace capture for debugging

**Logging:**
- `log` (0.4.28): Logging facade with compile-time level filtering
- `signal-hook` (0.3.18): Unix signal handling integration

**Sources:** [src/main/Cargo.toml:12-69](), [src/test/Cargo.toml:245-261]()

## Build-Time Dependencies

Several crates are used exclusively during the build process (in `build.rs` scripts):

```mermaid
graph LR
    BuildScript["build.rs"] --> ShadowBuildCommon["shadow-build-common"]
    
    ShadowBuildCommon --> Bindgen["bindgen<br/>C → Rust bindings"]
    ShadowBuildCommon --> Cbindgen["cbindgen<br/>Rust → C headers"]
    ShadowBuildCommon --> CC["cc<br/>C compiler invocation"]
    ShadowBuildCommon --> SystemDeps["system-deps<br/>pkg-config detection"]
    
    Bindgen --> ClangSys["clang-sys<br/>libclang bindings"]
    CC --> JobServer["jobserver<br/>Parallel builds"]
    SystemDeps --> PkgConfig["pkg-config<br/>Glib detection"]
```

**Build Dependencies:**
- `bindgen` (0.72.1): Generates Rust bindings from C headers
- `cbindgen` (0.29.0): Generates C headers from Rust code
- `cc` (1.2): Compiles C code from build scripts
- `system-deps` (7.0): Detects system dependencies via pkg-config
- `shadow-build-common`: Centralizes build script logic

**System Requirements:**
- `glib-2.0` (≥2.58): Required for event loop and data structures

**Sources:** [src/main/Cargo.toml:74-86](), [src/lib/shim/Cargo.toml:37-49](), [src/lib/shadow-build-common/Cargo.toml:1-21]()

## Package Dependency Graph

The following diagram illustrates the internal dependency relationships between Shadow's Rust packages:

```mermaid
graph TB
    shadowrs["shadow-rs<br/>(main simulator)"]
    shadowshim["shadow-shim<br/>(cdylib)"]
    shimhelper["shadow-shim-helper-rs"]
    shadowtests["shadow-tests"]
    
    linuxapi["linux-api"]
    shmem["shadow_shmem"]
    logger["logger"]
    vasisync["vasi-sync"]
    tcp["tcp"]
    logc2rust["log-c2rust"]
    asmutil["asm_util"]
    scheduler["scheduler"]
    stdutil["std-util"]
    gmlparser["gml-parser"]
    buildinfo["shadow-build-info"]
    
    formattingnostd["formatting-nostd"]
    pod["shadow-pod"]
    vasi["vasi"]
    vasimacro["vasi-macro"]
    buildcommon["shadow-build-common"]
    
    shadowrs --> shimhelper
    shadowrs --> linuxapi
    shadowrs --> shmem
    shadowrs --> logger
    shadowrs --> vasisync
    shadowrs --> tcp
    shadowrs --> logc2rust
    shadowrs --> asmutil
    shadowrs --> scheduler
    shadowrs --> stdutil
    shadowrs --> gmlparser
    shadowrs --> buildinfo
    
    shadowshim --> shimhelper
    shadowshim --> linuxapi
    shadowshim --> shmem
    shadowshim --> logger
    shadowshim --> logc2rust
    shadowshim --> asmutil
    shadowshim --> formattingnostd
    
    shimhelper --> shmem
    shimhelper --> linuxapi
    shimhelper --> vasisync
    shimhelper --> tcp
    shimhelper --> logger
    shimhelper --> vasi
    
    shadowtests --> linuxapi
    shadowtests --> vasisync
    shadowtests --> asmutil
    shadowtests --> formattingnostd
    
    linuxapi --> pod
    linuxapi --> vasi
    
    shmem --> pod
    shmem --> vasi
    shmem --> vasisync
    shmem --> logger
    shmem --> formattingnostd
    
    logger --> linuxapi
    
    vasisync --> vasi
    
    tcp --> bytes["bytes (custom fork)"]
    
    logc2rust --> logger
    logc2rust --> formattingnostd
    
    asmutil --> logger
    
    vasi --> vasimacro
    
    shadowrs -.->|build-dep| buildcommon
    shadowshim -.->|build-dep| buildcommon
    shimhelper -.->|build-dep| buildcommon
    linuxapi -.->|build-dep| buildcommon
    logger -.->|build-dep| buildcommon
    
    style shadowrs fill:#e8f4f8
    style shadowshim fill:#f8e8e8
    style shimhelper fill:#f8f4e8
    style shadowtests fill:#f4e8f8
```

**Sources:** [src/main/Cargo.toml:12-69](), [src/lib/shim/Cargo.toml:14-31](), [src/lib/shadow-shim-helper-rs/Cargo.toml:16-33](), [src/test/Cargo.toml:245-261]()

## Version Management

Shadow uses workspace-level version management with a shared version number across core packages:

**Current Version:** 3.2.0 (as of the analyzed codebase)

**Workspace Configuration:**
- Edition: Shared Rust edition (2021)
- Version: Coordinated across `shadow-rs`, `shadow-shim`, and related packages
- Publishing: Disabled (`publish = false`) for internal packages

**Version Bumping:** Managed by `.bumpversion.cfg` which updates:
- Root `CMakeLists.txt`
- `src/main/Cargo.toml` (shadow-rs version)

**Sources:** [.bumpversion.cfg:1-20](), [src/main/Cargo.toml:1-4]()

---

# Page: C-Rust FFI and Interoperability

# C-Rust FFI and Interoperability

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.bumpversion.cfg](.bumpversion.cfg)
- [src/Cargo.lock](src/Cargo.lock)
- [src/lib/formatting-nostd/Cargo.toml](src/lib/formatting-nostd/Cargo.toml)
- [src/lib/linux-api/Cargo.toml](src/lib/linux-api/Cargo.toml)
- [src/lib/log-c2rust/Cargo.toml](src/lib/log-c2rust/Cargo.toml)
- [src/lib/logger/Cargo.toml](src/lib/logger/Cargo.toml)
- [src/lib/pod/Cargo.toml](src/lib/pod/Cargo.toml)
- [src/lib/shadow-build-common/Cargo.toml](src/lib/shadow-build-common/Cargo.toml)
- [src/lib/shadow-shim-helper-rs/Cargo.toml](src/lib/shadow-shim-helper-rs/Cargo.toml)
- [src/lib/shadow-shim-helper-rs/src/syscall_types.rs](src/lib/shadow-shim-helper-rs/src/syscall_types.rs)
- [src/lib/shim/Cargo.toml](src/lib/shim/Cargo.toml)
- [src/lib/shmem/Cargo.toml](src/lib/shmem/Cargo.toml)
- [src/lib/tcp/Cargo.toml](src/lib/tcp/Cargo.toml)
- [src/lib/vasi-macro/Cargo.toml](src/lib/vasi-macro/Cargo.toml)
- [src/lib/vasi-sync/Cargo.toml](src/lib/vasi-sync/Cargo.toml)
- [src/main/Cargo.toml](src/main/Cargo.toml)
- [src/main/core/work/event_queue.rs](src/main/core/work/event_queue.rs)
- [src/main/core/work/mod.rs](src/main/core/work/mod.rs)
- [src/main/core/worker.h](src/main/core/worker.h)
- [src/main/host/context.rs](src/main/host/context.rs)
- [src/main/host/memory_manager/memory_copier.rs](src/main/host/memory_manager/memory_copier.rs)
- [src/main/host/memory_manager/memory_mapper.rs](src/main/host/memory_manager/memory_mapper.rs)
- [src/main/host/memory_manager/mod.rs](src/main/host/memory_manager/mod.rs)
- [src/main/host/syscall/formatter.rs](src/main/host/syscall/formatter.rs)
- [src/main/host/syscall/handler/uio.rs](src/main/host/syscall/handler/uio.rs)
- [src/main/host/syscall/io.rs](src/main/host/syscall/io.rs)
- [src/main/host/syscall/type_formatting.rs](src/main/host/syscall/type_formatting.rs)
- [src/main/host/thread.rs](src/main/host/thread.rs)
- [src/test/Cargo.toml](src/test/Cargo.toml)
- [src/test/signal/signals-extra.yaml](src/test/signal/signals-extra.yaml)

</details>



Shadow's FFI layer enables bidirectional interoperability between Rust and C components through automated binding generation, ABI-compatible type definitions, and careful calling convention management. The system supports both directions of integration: calling Rust from C (for new functionality) and calling C from Rust (for legacy code).

This page documents the technical mechanisms that make FFI work: binding generation tools (`bindgen` and `cbindgen`), ABI-compatible type definitions (`ForeignPtr`, `SyscallReg`), extern function declarations, opaque type patterns, and hybrid implementation strategies like `CompatFile`.

For information about the Rust workspace structure and dependency management, see [Rust Core Libraries and Dependencies](#5.1). For build system configuration details, see [Build Configuration and Setup](#5.3).

## Binding Generation Architecture

Shadow employs bidirectional automated binding generation using `bindgen` (C→Rust) and `cbindgen` (Rust→C). Both tools are orchestrated through the `shadow-build-common` utility package, which provides consistent configuration across multiple crates.

### Bidirectional Binding Generation

```mermaid
graph TB
    subgraph "Rust_Sources"
        RustTypes["Rust Type Definitions"]
        RustFns["pub extern C-unwind fn"]
        RustStructs["#[repr(C)] structs"]
    end
    
    subgraph "C_Sources"
        CHeaders["C Header Files"]
        CStructs["C struct definitions"]
        CFns["C function declarations"]
    end
    
    subgraph "shadow_build_common"
        CBuildCommon["shadow-build-common"]
        BindgenConfig["bindgen::Builder"]
        CbindgenConfig["cbindgen::Builder"]
    end
    
    subgraph "Generated_Rust"
        CBindings["cshadow.rs"]
        CTypes["C type bindings"]
    end
    
    subgraph "Generated_C"
        RustBindings["bindings.h"]
        ExportedFns["Exported Rust functions"]
    end
    
    RustTypes --> CbindgenConfig
    RustFns --> CbindgenConfig
    RustStructs --> CbindgenConfig
    
    CHeaders --> BindgenConfig
    CStructs --> BindgenConfig
    CFns --> BindgenConfig
    
    CbindgenConfig --> CBuildCommon
    BindgenConfig --> CBuildCommon
    
    CBuildCommon --> RustBindings
    CBuildCommon --> CBindings
    
    RustBindings --> CHeaders
    CBindings --> RustTypes
```

**Sources**: [src/main/Cargo.toml:75-77](), [src/lib/shadow-shim-helper-rs/Cargo.toml:36-39](), [src/lib/shadow-build-common/Cargo.toml:8-14]()

### shadow-build-common Orchestration

The `shadow-build-common` crate provides a centralized configuration for both binding generators. It is included as a build dependency in crates that need FFI bindings:

| Crate | bindgen | cbindgen | Purpose |
|-------|---------|----------|---------|
| `shadow-rs` | Yes | Yes | Main simulator - calls C legacy code, exports to C |
| `shadow-shim-helper-rs` | No | Yes | Shim types - exports to C |
| `linux-api` | No | Yes | Linux API types - exports to C (optional) |
| `logger` | Yes | No | Logger - wraps C logging functionality |

**Sources**: [src/main/Cargo.toml:75-77](), [src/lib/shadow-shim-helper-rs/Cargo.toml:37-39](), [src/lib/linux-api/Cargo.toml:12](), [src/lib/logger/Cargo.toml:12-17]()

## ABI-Compatible Type Definitions

Shadow defines several core types with explicit memory layouts to ensure ABI compatibility across the FFI boundary. These types use `#[repr(transparent)]` or `#[repr(C)]` to guarantee consistent memory representation.

### ForeignPtr<T> - Cross-Process Pointer Type

`ForeignPtr<T>` represents a pointer to memory in a managed (plugin) process's address space. It is not dereferenceable from Shadow's address space and must be accessed through `MemoryManager`.

FFI-Safe ForeignPtr Definition:
```mermaid
graph LR
    subgraph "Type_Definition"
        ForeignPtr["ForeignPtr&lt;T&gt;"]
        Val["val: usize"]
        Phantom["PhantomData&lt;T&gt;"]
    end
    
    subgraph "Attributes"
        ReprTransparent["#[repr(transparent)]"]
        Pod["impl Pod"]
        VASI["VirtualAddressSpaceIndependent"]
    end
    
    subgraph "Conversions"
        FromUsize["From&lt;usize&gt;"]
        IntoUsize["Into&lt;usize&gt;"]
        FromU64["From&lt;u64&gt;"]
        IntoU64["Into&lt;u64&gt;"]
    end
    
    subgraph "C_Representation"
        UntypedForeignPtr["UntypedForeignPtr"]
        CType["Type in C: UntypedForeignPtr"]
    end
    
    ForeignPtr --> Val
    ForeignPtr --> Phantom
    
    ReprTransparent --> ForeignPtr
    Pod --> ForeignPtr
    VASI --> ForeignPtr
    
    FromUsize --> ForeignPtr
    IntoUsize --> ForeignPtr
    FromU64 --> ForeignPtr
    IntoU64 --> ForeignPtr
    
    ForeignPtr --> UntypedForeignPtr
    UntypedForeignPtr --> CType
```

Key properties:
- `#[repr(transparent)]` makes it ABI-compatible with a raw pointer
- The inner `usize` stores the virtual address
- Type parameter `T` exists only for type safety in Rust
- C code sees all `ForeignPtr` instances as `UntypedForeignPtr` (i.e., `ForeignPtr<()>`)
- Implements `Pod` trait for safe memory copying
- Methods like `cast<U>()`, `add()`, `sub()` provide type-safe pointer arithmetic

**Sources**: [src/lib/shadow-shim-helper-rs/src/syscall_types.rs:10-123]()

### SyscallReg - Register-Sized Syscall Arguments

`SyscallReg` is a union type representing a syscall register that can hold various integer types or pointers. It provides type-safe conversions while maintaining C ABI compatibility.

SyscallReg Type Layout:
```mermaid
graph TB
    subgraph "Union_Definition"
        SyscallReg["SyscallReg"]
        AsI64["as_i64: i64"]
        AsU64["as_u64: u64"]
        AsPtr["as_ptr: UntypedForeignPtr"]
    end
    
    subgraph "Attributes"
        ReprC["#[repr(C)]"]
        Copy["Copy + Clone"]
        EqAlign["assert_eq_align!(SyscallReg, u64)"]
        EqSize["assert_eq_size!(SyscallReg, u64)"]
    end
    
    subgraph "Conversions"
        FromInts["From&lt;i32/i64/u32/u64/isize/usize&gt;"]
        IntoInts["Into&lt;i32/i64/u32/u64/isize/usize&gt;"]
        FromPtr["From&lt;ForeignPtr&lt;T&gt;&gt;"]
        IntoPtr["Into&lt;ForeignPtr&lt;T&gt;&gt;"]
    end
    
    SyscallReg --> AsI64
    SyscallReg --> AsU64
    SyscallReg --> AsPtr
    
    ReprC --> SyscallReg
    Copy --> SyscallReg
    EqAlign --> SyscallReg
    EqSize --> SyscallReg
    
    FromInts --> SyscallReg
    IntoInts --> SyscallReg
    FromPtr --> SyscallReg
    IntoPtr --> SyscallReg
```

The union allows treating a register value as different types without copying:
- Signed/unsigned integers of various sizes
- Pointers to plugin memory (`ForeignPtr<T>`)
- All conversions are zero-cost transmutations

**Sources**: [src/lib/shadow-shim-helper-rs/src/syscall_types.rs:252-410]()

### SyscallArgs - Complete Syscall State

`SyscallArgs` bundles the syscall number and six argument registers into a single C-compatible struct:

```rust
#[repr(C)]
pub struct SyscallArgs {
    pub number: libc::c_long,
    pub args: [SyscallReg; 6],
}
```

This struct is passed across the FFI boundary between the shim and Shadow, and between Shadow's syscall handler and native threads.

**Sources**: [src/lib/shadow-shim-helper-rs/src/syscall_types.rs:230-249]()

## Calling Conventions and Function Exports

Shadow uses explicit calling conventions to ensure correct behavior across the FFI boundary, particularly for functions that may unwind (panic/throw exceptions).

### extern "C-unwind" Functions

Rust functions exported to C use the `extern "C-unwind"` calling convention, which provides C-compatible name mangling while allowing Rust panics to safely propagate through C frames:

Exported Function Pattern:
```mermaid
graph TB
    subgraph "Rust_Implementation"
        RustFn["pub extern C-unwind fn thread_nativeSyscall"]
        Safety["#[no_mangle] attribute"]
        Params["C-compatible parameter types"]
        Return["C-compatible return type"]
    end
    
    subgraph "C_Declaration"
        CHeader["Generated by cbindgen"]
        CFnDecl["long thread_nativeSyscall(Thread*, long, ...)"]
    end
    
    subgraph "C_Caller"
        CCode["C code calls function"]
        CStack["C stack frame"]
    end
    
    subgraph "Unwind_Handling"
        RustPanic["Rust panic in implementation"]
        UnwindCFrames["Unwind through C frames safely"]
        Abort["Abort at thread boundary"]
    end
    
    RustFn --> Safety
    RustFn --> Params
    RustFn --> Return
    
    Safety --> CHeader
    Params --> CHeader
    Return --> CHeader
    
    CHeader --> CFnDecl
    CFnDecl --> CCode
    CCode --> CStack
    
    RustFn --> RustPanic
    RustPanic --> UnwindCFrames
    UnwindCFrames --> Abort
```

Example from thread syscall exports:

```rust
#[no_mangle]
pub unsafe extern "C-unwind" fn thread_nativeSyscall(
    thread: *const Thread,
    n: libc::c_long,
    arg1: SyscallReg,
    arg2: SyscallReg,
    arg3: SyscallReg,
    arg4: SyscallReg,
    arg5: SyscallReg,
    arg6: SyscallReg,
) -> libc::c_long
```

Key aspects:
- `extern "C-unwind"` allows Rust panics to unwind through C
- `#[no_mangle]` prevents name mangling for C linkage
- Parameters use C-compatible types (`*const Thread`, `libc::c_long`, `SyscallReg`)
- Varargs in C are represented as explicit parameters in Rust

**Sources**: [src/main/host/thread.rs:632-655]()

### Opaque Type Pattern for Object References

Shadow passes Rust objects to C as opaque pointers. C code cannot inspect or modify these objects directly, only pass them back to Rust functions:

```mermaid
graph LR
    subgraph "Rust_Ownership"
        RustObj["Thread object"]
        RustFn1["thread_getID()"]
        RustFn2["thread_nativeSyscall()"]
    end
    
    subgraph "C_Code"
        COpaquePtr["const Thread* thread"]
        CCall1["thread_getID(thread)"]
        CCall2["thread_nativeSyscall(thread, ...)"]
    end
    
    subgraph "Safety"
        NoDeref["C cannot dereference"]
        NoSize["sizeof(Thread) unknown in C"]
        OnlyPass["C can only pass pointer"]
    end
    
    RustObj --> RustFn1
    RustObj --> RustFn2
    
    RustFn1 --> COpaquePtr
    RustFn2 --> COpaquePtr
    
    COpaquePtr --> CCall1
    COpaquePtr --> CCall2
    
    COpaquePtr --> NoDeref
    COpaquePtr --> NoSize
    COpaquePtr --> OnlyPass
```

The `Thread` type is defined only in Rust. C code receives `const Thread*` pointers but cannot access fields. All operations must go through exported Rust functions.

**Sources**: [src/main/host/thread.rs:658-725]()

## Memory Access Across FFI Boundary

Shadow's `MemoryManager` provides safe access to plugin process memory from Shadow's Rust code. This is necessary because `ForeignPtr` values point to a different process's address space.

### Memory Manager Access Patterns

```mermaid
graph TB
    subgraph "ForeignPtr_Types"
        ForeignPtrT["ForeignPtr&lt;T&gt;"]
        ForeignArrayPtr["ForeignArrayPtr&lt;T&gt;"]
    end
    
    subgraph "MemoryManager_Methods"
        Read["memory_manager.read(ptr)"]
        Write["memory_manager.write(ptr, val)"]
        MemRef["memory_manager.memory_ref(ptr)"]
        MemRefMut["memory_manager.memory_ref_mut(ptr)"]
    end
    
    subgraph "Access_Implementation"
        MemoryMapper["MemoryMapper (fast path)"]
        MemoryCopier["MemoryCopier (fallback)"]
        Mmap["mmap shared memory"]
        ProcessVm["process_vm_readv/writev"]
    end
    
    subgraph "Smart_Pointer_Types"
        ProcessMemoryRef["ProcessMemoryRef&lt;T&gt;"]
        ProcessMemoryRefMut["ProcessMemoryRefMut&lt;T&gt;"]
        DerefSlice["Deref to &[T]"]
        DerefMutSlice["DerefMut to &mut [T]"]
    end
    
    ForeignPtrT --> Read
    ForeignPtrT --> Write
    ForeignArrayPtr --> MemRef
    ForeignArrayPtr --> MemRefMut
    
    Read --> MemoryCopier
    Write --> MemoryCopier
    MemRef --> MemoryMapper
    MemRef --> MemoryCopier
    MemRefMut --> MemoryMapper
    MemRefMut --> MemoryCopier
    
    MemoryMapper --> Mmap
    MemoryCopier --> ProcessVm
    
    MemRef --> ProcessMemoryRef
    MemRefMut --> ProcessMemoryRefMut
    
    ProcessMemoryRef --> DerefSlice
    ProcessMemoryRefMut --> DerefMutSlice
```

Key methods for accessing plugin memory:

| Method | Input | Output | Use Case |
|--------|-------|--------|----------|
| `read<T>()` | `ForeignPtr<T>` | `Result<T, Errno>` | Read single value |
| `write<T>()` | `ForeignPtr<T>`, `&T` | `Result<(), Errno>` | Write single value |
| `memory_ref<T>()` | `ForeignArrayPtr<T>` | `ProcessMemoryRef<'_, T>` | Read slice, borrows MemoryManager |
| `memory_ref_mut<T>()` | `ForeignArrayPtr<T>` | `ProcessMemoryRefMut<'_, T>` | Read/write slice, must flush |

**Sources**: [src/main/host/memory_manager/mod.rs:353-458]()

### Example: Reading Syscall Arguments

Syscall handlers use `MemoryManager` to safely read arguments that are pointers:

```mermaid
sequenceDiagram
    participant SH as "SyscallHandler"
    participant MM as "MemoryManager"
    participant Plugin as "Plugin Process Memory"
    
    SH->>SH: "Receive SyscallArgs"
    Note over SH: "args[0] = ForeignPtr&lt;libc::stat&gt;"
    
    SH->>MM: "memory_ref(ForeignArrayPtr::new(ptr, 1))"
    MM->>Plugin: "Access via MemoryMapper or process_vm_readv"
    Plugin-->>MM: "Return data"
    MM-->>SH: "ProcessMemoryRef&lt;libc::stat&gt;"
    
    SH->>SH: "Read stat fields via Deref"
    Note over SH: "stat.st_mode, stat.st_size, etc"
```

**Sources**: [src/main/host/memory_manager/mod.rs:353-438](), [src/main/host/syscall/type_formatting.rs:115-138]()

## Error Handling and Type Safety

The FFI layer implements consistent error handling patterns to ensure robust behavior across language boundaries:

### Memory Management Patterns

Shadow implements reference counting and allocation tracking to prevent memory leaks and use-after-free errors that commonly occur in FFI scenarios:

- **Allocation Tracking**: Every object allocation is counted using language-specific macros
- **Deallocation Verification**: Corresponding deallocation calls are verified at runtime
- **Leak Detection**: Mismatched allocation/deallocation pairs trigger warnings

**Source**: [src/main/core/worker.h:12-21]()

This systematic approach to memory management ensures that the complex interactions between Rust's ownership system and C's manual memory management remain safe and debuggable.

**Sources**: [CMakeLists.txt](), [setup](), [src/main/core/worker.h]()

---

# Page: Build Configuration and Setup

# Build Configuration and Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CMakeLists.txt](CMakeLists.txt)
- [setup](setup)
- [src/CMakeLists.txt](src/CMakeLists.txt)

</details>



This document covers Shadow's build configuration system, including the Python setup script, CMake configuration options, and Rust-C integration within the build process. It details how to configure, build, and install Shadow using the provided build tools.

For information about the internal Rust crate structure and dependencies, see [Rust Core Libraries and Dependencies](#5.1). For details about C-Rust FFI bindings and code generation, see [C-Rust FFI and Interoperability](#5.2).

## Build System Overview

Shadow uses a multi-layered build system that combines a Python setup script, CMake configuration, and Cargo for Rust components. The `setup` script provides a user-friendly interface that configures CMake, which in turn orchestrates both C compilation and Rust builds through Cargo.

### Build System Architecture

```mermaid
graph TD
    USER["User"] --> SETUP["setup (Python script)"]
    SETUP --> CMAKE["CMake Configuration"]
    CMAKE --> RUST_WORKSPACE["Rust Workspace Build"]
    CMAKE --> RUST_SHIM["Rust Shim Build"]
    CMAKE --> C_TARGETS["C Target Builds"]
    
    RUST_WORKSPACE --> CARGO1["cargo build --workspace"]
    RUST_SHIM --> CARGO2["cargo build --package shadow-shim"]
    
    CARGO1 --> RUST_LIBS["Rust Static Libraries"]
    CARGO2 --> SHIM_SO["libshadow_shim.so"]
    C_TARGETS --> C_LIBS["C Libraries"]
    
    RUST_LIBS --> FINAL_BINARY["shadow binary"]
    SHIM_SO --> FINAL_BINARY
    C_LIBS --> FINAL_BINARY
    
    CMAKE --> INSTALL["make install"]
    INSTALL --> INSTALLED["Installed Shadow"]
```

Sources: [setup:1-328](), [CMakeLists.txt:1-190](), [src/CMakeLists.txt:1-194]()

## Setup Script Interface

The `setup` script serves as the primary interface for building Shadow. It provides three main commands: `build`, `test`, and `install`, each with specific configuration options.

### Build Command Options

| Option | Description | Default |
|--------|-------------|---------|
| `-p, --prefix` | Installation directory | `~/.local` |
| `-s, --search` | Additional search paths for dependencies | `[]` |
| `-c, --clean` | Force full rebuild by removing build cache | `False` |
| `-g, --debug` | Build with debug symbols and memory checks | `False` |
| `--use-perf-timers` | Compile performance timing instrumentation | `False` |
| `-j, --jobs` | Number of parallel build jobs | CPU count |
| `-t, --test` | Build tests | `False` |
| `--extra` | Build extra tests with additional dependencies | `False` |
| `--werror` | Treat compiler warnings as errors | `False` |

### Test Command Options

| Option | Description | Default |
|--------|-------------|---------|
| `testname_regex` | Run only tests matching regex pattern | All tests |
| `-j, --jobs` | Number of parallel test jobs | `max(4, CPU count)` |
| `-r, --rerun-failed` | Run only previously failed tests | `False` |
| `-t, --timeout` | Default test timeout in seconds | `20` |
| `--extra` | Run extra tests | `False` |

Sources: [setup:20-136]()

## CMake Configuration

Shadow's CMake configuration handles platform requirements, compiler settings, dependency detection, and build type management. The build system requires Linux and enforces out-of-source builds.

### Core CMake Settings

```mermaid
graph LR
    CMAKE_CONFIG["CMake Configuration"] --> PLATFORM_CHECK["Platform Validation"]
    CMAKE_CONFIG --> COMPILER_CHECK["Compiler Validation"]
    CMAKE_CONFIG --> BUILD_TYPE["Build Type Selection"]
    CMAKE_CONFIG --> DEPENDENCIES["Dependency Detection"]
    
    PLATFORM_CHECK --> LINUX_ONLY["Linux Required"]
    COMPILER_CHECK --> COMPILER_MATCH["C/C++ Compiler Matching"]
    BUILD_TYPE --> DEBUG_CONFIG["Debug: -O0, -DDEBUG"]
    BUILD_TYPE --> RELEASE_CONFIG["Release: -O3, -DNDEBUG"]
    DEPENDENCIES --> GLIB_PKG["glib-2.0>=2.58"]
```

### Version and Build Configuration

The build system extracts version information and configures build parameters based on CMake options:

- **Version Management**: Shadow version `3.2.0` is parsed into major, minor, and patch components
- **Build Types**: Supports `Debug` (default optimization disabled) and `Release` (O3 optimization)
- **Compiler Flags**: Global flags include `-ggdb`, `-fno-omit-frame-pointer`, `-Wreturn-type`, `-Wswitch`
- **Platform Requirements**: Enforces Linux-only builds and out-of-source compilation

Sources: [CMakeLists.txt:8-48](), [CMakeLists.txt:92-140](), [CMakeLists.txt:142-161]()

## Rust Integration in Build System

Shadow integrates Rust components through CMake's `ExternalProject_Add` mechanism, building both the main workspace and the shim library as separate external projects.

### Rust Workspace Build Configuration

```mermaid
graph TD
    CMAKE_RUST["CMake Rust Integration"] --> WORKSPACE_BUILD["rust-workspace-project"]
    CMAKE_RUST --> SHIM_BUILD["rust-shadow-shim-project"]
    
    WORKSPACE_BUILD --> CARGO_WORKSPACE["cargo build --workspace"]
    WORKSPACE_BUILD --> CARGO_TESTS["cargo build --package shadow-tests"]
    
    SHIM_BUILD --> CARGO_SHIM["cargo build --package shadow-shim"]
    
    CARGO_WORKSPACE --> STATIC_LIBS["Static Libraries"]
    CARGO_TESTS --> TEST_BINARY["shadow-tests binary"]
    CARGO_SHIM --> SHIM_SO["libshadow_shim.so"]
    
    STATIC_LIBS --> LIB_SHADOW_RS["libshadow_rs.a"]
    STATIC_LIBS --> LIB_LOGGER["liblogger.a"]
    STATIC_LIBS --> LIB_SHMEM["libshadow_shmem.a"]
    STATIC_LIBS --> LIB_TSC["libshadow_tsc.a"]
    STATIC_LIBS --> LIB_SHIM_HELPER["libshadow_shim_helper_rs.a"]
```

### Rust Build Environment Variables

The build system propagates CMake configuration to Rust builds through environment variables:

- **RUSTFLAGS**: Includes `-C force-frame-pointers=y` and conditional `-Dwarnings` for `SHADOW_WERROR`
- **Compiler Settings**: `CC`, `CXX`, `CFLAGS`, `CXXFLAGS` passed from CMake
- **Feature Flags**: `perf_timers` and `extra_tests` features enabled based on CMake options
- **Target Directory**: Separate target directories prevent build cache conflicts

Sources: [src/CMakeLists.txt:1-84](), [src/CMakeLists.txt:119-167]()

## Build Process Flow

The complete build process follows a specific sequence, with dependency management between Rust and C components.

### Build Execution Sequence

```mermaid
sequenceDiagram
    participant User
    participant setup as "setup script"
    participant cmake as "CMake"
    participant cargo as "Cargo"
    participant make as "Make"
    
    User->>setup: "./setup build [options]"
    setup->>cmake: "cmake [config] build_dir"
    cmake->>cmake: "Configure build system"
    setup->>make: "make -j[N]"
    make->>cargo: "Build rust-workspace-project"
    cargo->>cargo: "cargo build --workspace"
    cargo-->>make: "Static libraries (.a files)"
    make->>cargo: "Build rust-shadow-shim-project"  
    cargo->>cargo: "cargo build --package shadow-shim"
    cargo-->>make: "libshadow_shim.so"
    make->>make: "Link final shadow binary"
    make-->>setup: "Build complete"
    setup-->>User: "Build finished"
```

### Generated Build Artifacts

The build process produces several key artifacts:

- **Shadow Binary**: Main simulator executable linking Rust static libraries
- **Shim Library**: `libshadow_shim.so` injected into managed processes
- **Static Libraries**: Rust crates compiled as static libraries for C linking
- **Test Executables**: Built conditionally when `SHADOW_TEST` is enabled

Sources: [setup:173-257](), [src/CMakeLists.txt:41-84](), [src/CMakeLists.txt:138-167]()

## Installation Process

Shadow installation uses CMake's install mechanism with configurable installation paths and relocatable binaries.

### Installation Configuration

- **Default Prefix**: `~/.local` for user installations
- **RPATH Configuration**: Uses `$ORIGIN/../lib` for relocatable installations
- **Install Targets**: Binary, shim library, and support files

The installation process copies built artifacts to the specified prefix directory, maintaining the directory structure expected by the Shadow runtime.

### Installation Commands

```bash
# Build and install in one step
./setup build --prefix /custom/path
./setup install

# Or using make directly
make install
```

Sources: [CMakeLists.txt:55-62](), [setup:289-304](), [src/CMakeLists.txt:166-167]()

---

# Page: Testing and Quality Assurance

# Testing and Quality Assurance

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ci_maintenance.yml](.github/workflows/ci_maintenance.yml)
- [.github/workflows/extra_tests.yml](.github/workflows/extra_tests.yml)
- [.github/workflows/git.yml](.github/workflows/git.yml)
- [.github/workflows/lint.yml](.github/workflows/lint.yml)
- [.github/workflows/run_tests.yml](.github/workflows/run_tests.yml)
- [.github/workflows/sanitizers.yml](.github/workflows/sanitizers.yml)
- [ci/container_scripts/build_and_install.sh](ci/container_scripts/build_and_install.sh)
- [ci/container_scripts/install_deps.sh](ci/container_scripts/install_deps.sh)
- [ci/container_scripts/install_extra_deps.sh](ci/container_scripts/install_extra_deps.sh)
- [ci/container_scripts/test.sh](ci/container_scripts/test.sh)
- [ci/run.sh](ci/run.sh)
- [docs/ci.md](docs/ci.md)
- [docs/extra_tests.md](docs/extra_tests.md)
- [docs/install_dependencies.md](docs/install_dependencies.md)
- [docs/supported_platforms.md](docs/supported_platforms.md)
- [src/main/CMakeLists.txt](src/main/CMakeLists.txt)
- [src/test/CMakeLists.txt](src/test/CMakeLists.txt)
- [src/test/tgen/fixed_duration/verify.sh](src/test/tgen/fixed_duration/verify.sh)
- [src/test/tgen/fixed_size/verify.sh](src/test/tgen/fixed_size/verify.sh)
- [src/test/tor/minimal/CMakeLists.txt](src/test/tor/minimal/CMakeLists.txt)
- [src/test/tor/minimal/verify.sh](src/test/tor/minimal/verify.sh)

</details>



This page provides an overview of Shadow's comprehensive testing infrastructure and quality assurance processes. It covers the test framework architecture, continuous integration pipeline, and various quality assurance mechanisms that ensure Shadow's reliability and correctness across multiple platforms and configurations.

For detailed information about specific aspects of testing, see [Test Framework and Infrastructure](#7.1), [Integration Tests and Test Applications](#7.2), and [Continuous Integration and Automated Testing](#7.3).

## Testing Strategy and Organization

Shadow employs a multi-layered testing approach that includes unit tests, integration tests, system tests, and specialized validation tests. The testing infrastructure is designed to validate Shadow's simulation accuracy, system call interception correctness, and network behavior fidelity.

## Test Framework Architecture

Shadow's test framework is built around CMake's CTest infrastructure with custom macros that standardize test execution across different environments. The framework supports both Linux native tests and Shadow simulation tests.

### Test Framework Components

```mermaid
graph TD
    subgraph "Test Framework Core"
        CMAKE["CMakeLists.txt<br/>Test Definitions"]
        LAUNCHER["shadow-test-launcher<br/>Multi-process Helper"]
        LAUNCHER_FAIL["shadow-test-launcher-fail<br/>Failure Testing Helper"]
    end
    
    subgraph "Test Macros"
        LINUX_MACRO["add_linux_tests()<br/>Native Linux Tests"]
        SHADOW_MACRO["add_shadow_tests()<br/>Shadow Simulation Tests"]
    end
    
    subgraph "Test Categories"
        UNIT["Unit Tests<br/>Individual Components"]
        INTEGRATION["Integration Tests<br/>System Interactions"]
        NETWORK["Network Tests<br/>Protocol Validation"]
        SYSTEM["System Tests<br/>Full Application Tests"]
    end
    
    subgraph "Specialized Tests"
        TOR["Tor Tests<br/>Tor Network Simulation"]
        TGEN["TGen Tests<br/>Traffic Generation"]
        EXAMPLES["Example Tests<br/>Documentation Validation"]
    end
    
    CMAKE --> LINUX_MACRO
    CMAKE --> SHADOW_MACRO
    CMAKE --> LAUNCHER
    CMAKE --> LAUNCHER_FAIL
    
    LINUX_MACRO --> UNIT
    SHADOW_MACRO --> INTEGRATION
    SHADOW_MACRO --> NETWORK
    SHADOW_MACRO --> SYSTEM
    
    SHADOW_MACRO --> TOR
    SHADOW_MACRO --> TGEN
    SHADOW_MACRO --> EXAMPLES
```

Sources: [src/test/CMakeLists.txt:30-159]()

### Test Execution Workflow

```mermaid
flowchart TD
    START["Test Execution Started"]
    
    subgraph "Test Configuration"
        CONFIG["Load Test Configuration<br/>shadow.yaml"]
        ARGS["Apply Test Arguments<br/>--pin-cpus, --parallelism"]
        ENV["Set Environment<br/>RUST_BACKTRACE=1"]
    end
    
    subgraph "Test Types"
        LINUX_TEST["Linux Native Test<br/>Direct System Execution"]
        SHADOW_TEST["Shadow Simulation Test<br/>Simulated Environment"]
    end
    
    subgraph "Shadow Test Execution"
        SHADOW_BIN["shadow Binary"]
        DATA_DIR["Create Data Directory<br/>test-name.data"]
        LOG_LEVEL["Set Log Level<br/>trace/info/debug"]
        POST_CMD["Execute Post Command<br/>Verification Scripts"]
    end
    
    subgraph "Validation"
        OUTPUT_CHECK["Check Output"]
        LEAK_CHECK["Memory Leak Detection<br/>Reference Count Validation"]
        REGEX_CHECK["Fail Regex Matching"]
    end
    
    subgraph "Results"
        PASS["Test Passed"]
        FAIL["Test Failed<br/>Artifacts Collected"]
    end
    
    START --> CONFIG
    CONFIG --> ARGS
    ARGS --> ENV
    ENV --> LINUX_TEST
    ENV --> SHADOW_TEST
    
    LINUX_TEST --> OUTPUT_CHECK
    
    SHADOW_TEST --> SHADOW_BIN
    SHADOW_BIN --> DATA_DIR
    DATA_DIR --> LOG_LEVEL
    LOG_LEVEL --> POST_CMD
    POST_CMD --> OUTPUT_CHECK
    
    OUTPUT_CHECK --> LEAK_CHECK
    LEAK_CHECK --> REGEX_CHECK
    REGEX_CHECK --> PASS
    REGEX_CHECK --> FAIL
```

Sources: [src/test/CMakeLists.txt:62-159](), [ci/container_scripts/test.sh:1-25]()

## Continuous Integration Pipeline

Shadow's CI infrastructure runs tests across multiple platforms and configurations using GitHub Actions. The pipeline includes build validation, comprehensive testing, and specialized quality checks.

### CI Workflow Architecture

```mermaid
graph LR
    subgraph "Trigger Events"
        PR["Pull Request<br/>opened/synchronized"]
        SCHEDULE["Scheduled Runs<br/>Maintenance"]
        MANUAL["Manual Dispatch<br/>workflow_dispatch"]
    end
    
    subgraph "Main Test Workflow"
        BUILD["Build Shadow<br/>Multiple Platforms"]
        TEST["Run Tests<br/>Platform Matrix"]
        UPLOAD["Upload Artifacts<br/>Failure Analysis"]
    end
    
    subgraph "Quality Checks"
        LINT["Lint Checks<br/>Python/Rust/Shell"]
        CLIPPY["Clippy<br/>Rust Linting"]
        FMT["Format Check<br/>rustfmt"]
        DOC["Documentation<br/>cargo doc"]
    end
    
    subgraph "Specialized Tests"
        SANITIZERS["Rust Sanitizers<br/>Miri/Loom"]
        EXTRA["Extra Tests<br/>Tor/TGen/Examples"]
        GIT_CHECKS["Git Checks<br/>Commit Validation"]
    end
    
    subgraph "Platform Matrix"
        UBUNTU["Ubuntu 20.04/22.04/24.04"]
        DEBIAN["Debian 11/12"]
        FEDORA["Fedora 40"]
        COMPILERS["GCC/Clang"]
        BUILD_TYPES["Debug/Release"]
    end
    
    PR --> BUILD
    PR --> LINT
    PR --> SANITIZERS
    PR --> EXTRA
    PR --> GIT_CHECKS
    
    BUILD --> TEST
    TEST --> UPLOAD
    
    LINT --> CLIPPY
    LINT --> FMT
    LINT --> DOC
    
    BUILD --> UBUNTU
    BUILD --> DEBIAN
    BUILD --> FEDORA
    BUILD --> COMPILERS
    BUILD --> BUILD_TYPES
```

Sources: [.github/workflows/run_tests.yml:18-174](), [.github/workflows/lint.yml:14-151](), [.github/workflows/extra_tests.yml:31-510]()

## Test Categories and Organization

Shadow's tests are organized into focused categories that validate different aspects of the simulation system:

| Test Category | Directory | Purpose | Key Components |
|---------------|-----------|---------|----------------|
| **System Calls** | `src/test/socket/`, `src/test/pipe/`, `src/test/file/` | Validate syscall interception | `SyscallHandler`, `MemoryManager` |
| **Network Simulation** | `src/test/tcp/`, `src/test/udp/`, `src/test/netlink/` | Test network protocols | `Router`, `Relay`, `NetworkNamespace` |
| **Process Management** | `src/test/clone/`, `src/test/threads/`, `src/test/exit/` | Validate process lifecycle | `Process`, `Thread`, `Host` |
| **Time and Events** | `src/test/time/`, `src/test/timerfd/`, `src/test/sleep/` | Test simulation timing | `EmulatedTime`, `EventQueue` |
| **System Integration** | `src/test/tor/`, `src/test/tgen/` | End-to-end validation | Complete applications |

Sources: [src/test/CMakeLists.txt:162-208]()

## Quality Assurance Mechanisms

### Memory Safety and Leak Detection

Shadow implements comprehensive memory leak detection that validates reference-counted object cleanup:

- **Reference Count Validation**: Tests fail if any reference-counted objects are leaked
- **Memory Manager Validation**: Ensures proper cleanup of shared memory regions
- **Rust Memory Safety**: Leverages Rust's ownership system for memory safety

Sources: [src/test/CMakeLists.txt:147-152]()

### Determinism Validation

Shadow includes specialized tests that validate simulation determinism:

- **Determinism Tests**: Verify that identical simulations produce identical results
- **ASLR Disabling**: Uses `personality` syscall to ensure deterministic memory layouts
- **Seeded Random Number Generation**: Ensures reproducible random behavior

Sources: [src/test/determinism/](), [ci/run.sh:130-139]()

### Sanitizer Integration

Shadow integrates advanced Rust sanitizers for comprehensive error detection:

```mermaid
graph TD
    subgraph "Rust Sanitizers"
        MIRI["Miri<br/>Undefined Behavior Detection"]
        LOOM["Loom<br/>Concurrency Testing"]
    end
    
    subgraph "Miri Configuration"
        MIRI_FLAGS["MIRIFLAGS<br/>-Zmiri-disable-isolation<br/>-Zmiri-ignore-leaks"]
        MIRI_WORKSPACE["cargo miri test --workspace"]
    end
    
    subgraph "Loom Configuration"
        LOOM_FLAGS["RUSTFLAGS --cfg loom"]
        LOOM_VASI["vasi-sync crate testing"]
        LOOM_THREADS["--test-threads 1"]
    end
    
    MIRI --> MIRI_FLAGS
    MIRI_FLAGS --> MIRI_WORKSPACE
    
    LOOM --> LOOM_FLAGS
    LOOM_FLAGS --> LOOM_VASI
    LOOM_VASI --> LOOM_THREADS
```

Sources: [.github/workflows/sanitizers.yml:13-82]()

## Local Testing Infrastructure

Shadow provides comprehensive local testing capabilities that mirror the CI environment:

### Docker-based Testing

The `ci/run.sh` script enables local testing in containerized environments:

- **Container Matrix**: Supports same platforms as CI (Ubuntu, Debian, Fedora)
- **Incremental Builds**: Reuses Docker layers for faster iteration
- **Failure Analysis**: Copies build artifacts on test failures
- **Security Configuration**: Configures container permissions for Shadow's requirements

Sources: [ci/run.sh:1-183](), [docs/ci.md:11-72]()

### Test Execution Options

```bash
# Run specific test categories
./setup test -- --label-regex "socket|network"

# Exclude long-running tests
./setup test -- --label-exclude "tgen|tor|example"

# Run with specific parallelism
./setup test -j$(nproc) --extra

# Run individual test
./setup test -- --test-name "tcp-listen-shadow"
```

Sources: [ci/container_scripts/test.sh:5-25](), [docs/extra_tests.md:17-26]()

## Test Validation Scripts

Many Shadow tests include custom verification scripts that validate simulation correctness beyond simple exit codes:

### Network Performance Validation

TGen tests include sophisticated performance validation that accounts for TCP overhead and network characteristics:

```bash
# Example from TGen fixed-duration test validation
server_Bps_read="$(grep -r --include="tgen.*.stdout" "driver-heartbeat" ./hosts/server/ \
    | cut -d' ' -f8 | cut -d'[' -f2 | cut -d',' -f1 | cut -d'=' -f2 \
    | sort -n | tail -1)"
```

Sources: [src/test/tgen/fixed_duration/verify.sh:16-22]()

### Tor Network Validation

Tor tests validate complete bootstrap processes and stream success rates:

```bash
# Verify bootstrap completion
bootstrapped_count="$(grep -r --include="tor.*.stdout" "Bootstrapped 100" | wc -l)"

# Validate stream success rates
stream_success_count=$(grep -c stream-success hosts/"$NAME"/tgen.*.stdout)
```

Sources: [src/test/tor/minimal/verify.sh:10-25]()

This comprehensive testing and quality assurance framework ensures Shadow maintains high reliability and accuracy across all supported platforms and use cases. The multi-layered approach catches issues at different levels of abstraction, from individual system calls to complete distributed applications.

---

# Page: Test Framework and Infrastructure

# Test Framework and Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/main/CMakeLists.txt](src/main/CMakeLists.txt)
- [src/test/CMakeLists.txt](src/test/CMakeLists.txt)
- [src/test/tgen/fixed_duration/verify.sh](src/test/tgen/fixed_duration/verify.sh)
- [src/test/tgen/fixed_size/verify.sh](src/test/tgen/fixed_size/verify.sh)
- [src/test/tor/minimal/CMakeLists.txt](src/test/tor/minimal/CMakeLists.txt)
- [src/test/tor/minimal/verify.sh](src/test/tor/minimal/verify.sh)

</details>



This document covers Shadow's test framework infrastructure, including the CMake-based test macros (`add_shadow_tests`, `add_linux_tests`), default test configuration parameters, verification mechanisms, error handling, and helper utilities. For information about specific integration tests and test applications, see page 6.2. For continuous integration workflows, see page 6.3.

## Test Framework Architecture

Shadow's test framework validates simulator behavior by running tests in both Shadow's simulated environment and on native Linux systems. The framework consists of CMake macros for test definition, Rust utilities for test execution, and helper executables for multi-process scenarios.

**Test Framework Components**

```mermaid
graph TB
    subgraph "CMake Macros"
        add_shadow_tests["add_shadow_tests()<br/>Shadow environment tests"]
        add_linux_tests["add_linux_tests()<br/>Native Linux tests"]
    end
    
    subgraph "Test Parameters"
        BASENAME["BASENAME<br/>Test name"]
        LOGLEVEL["LOGLEVEL<br/>trace/debug/info"]
        SHADOW_CONFIG["SHADOW_CONFIG<br/>YAML config path"]
        ARGS["ARGS<br/>Command line flags"]
        POST_CMD["POST_CMD<br/>Verification script"]
        EXPECT_ERROR["EXPECT_ERROR<br/>Negative test flag"]
    end
    
    subgraph "Helper Executables"
        test_launcher["shadow-test-launcher<br/>Multi-process coordinator"]
        test_launcher_fail["shadow-test-launcher-fail<br/>Error testing"]
    end
    
    subgraph "Rust Test Utils"
        ShadowTest["ShadowTest<T, E><br/>Test wrapper"]
        run_tests["run_tests()<br/>Test executor"]
        check_system_call["check_system_call!()<br/>Syscall validator"]
    end
    
    add_shadow_tests --> BASENAME
    add_shadow_tests --> LOGLEVEL
    add_shadow_tests --> SHADOW_CONFIG
    add_shadow_tests --> ARGS
    add_shadow_tests --> POST_CMD
    add_shadow_tests --> EXPECT_ERROR
    
    add_linux_tests --> BASENAME
    
    add_shadow_tests -.-> test_launcher
    add_linux_tests -.-> test_launcher
    
    ShadowTest --> run_tests
    run_tests --> check_system_call
```

**Sources:** [src/test/CMakeLists.txt:1-208](), [src/test/CMakeLists.txt:27-28]()

## CMake Test Infrastructure

The CMake infrastructure provides standardized macros for defining and configuring tests that can run in both Shadow and native Linux environments.

### Test Definition Macros

The framework defines two macros for test creation:

**`add_linux_tests()` Macro**

Creates tests that execute on native Linux systems. Parameters:
- `BASENAME`: Test name (generates `${BASENAME}-linux`)
- `COMMAND`: Command to execute
- `CONFIGURATIONS`: Build configurations to run test in
- `PROPERTIES`: Additional CTest properties

**`add_shadow_tests()` Macro**

Creates tests that execute within Shadow's simulation environment. Parameters:
- `BASENAME`: Test name (generates `${BASENAME}-shadow`)
- `LOGLEVEL`: Log level (trace, debug, info); defaults to "trace" in Debug builds, "info" otherwise
- `SHADOW_CONFIG`: Path to YAML config; defaults to `${CMAKE_CURRENT_SOURCE_DIR}/${BASENAME}.yaml`
- `ARGS`: Additional command-line arguments for Shadow
- `POST_CMD`: Command to run after Shadow execution for verification
- `EXPECT_ERROR`: If `TRUE`, test passes when Shadow exits with error
- `CONFIGURATIONS`: Build configurations to run test in
- `PROPERTIES`: Additional CTest properties

**Macro Processing Flow**

```mermaid
graph TB
    MacroCall["add_shadow_tests(BASENAME bind ...)"]
    ParseArgs["cmake_parse_arguments()<br/>Extract parameters"]
    DefaultArgs["Apply default arguments<br/>--use-cpu-pinning false<br/>--strace-logging-mode standard<br/>--parallelism 1"]
    BuildCommand["Construct shell command:<br/>rm -rf && shadow ... && POST_CMD"]
    AddTest["add_test(NAME bind-shadow ...)"]
    SetProps["Set test properties:<br/>ENVIRONMENT, FAIL_REGULAR_EXPRESSION"]
    
    MacroCall --> ParseArgs
    ParseArgs --> DefaultArgs
    DefaultArgs --> BuildCommand
    BuildCommand --> AddTest
    AddTest --> SetProps
```

**Sources:** [src/test/CMakeLists.txt:35-58](), [src/test/CMakeLists.txt:62-159]()

### Default Test Arguments

The `add_shadow_tests()` macro automatically applies default arguments unless explicitly overridden:

| Argument | Default Value | Purpose |
|----------|--------------|---------|
| `--use-cpu-pinning` | `false` | Prevents multiple parallel tests from pinning to same CPUs |
| `--strace-logging-mode` | `standard` | Enables syscall tracing for debugging |
| `--parallelism` | `1` | Single-threaded execution for determinism |
| `--report-errors-to-stderr` | `false` | Prevents output duplication when stdout/stderr are merged |

These defaults are applied only if the corresponding argument is not already present in `ARGS`. The checks use pattern matching: `if(NOT "${SHADOW_TEST_ARGS}" MATCHES ".*--use-cpu-pinning.*")`.

**Example Configurations**

```cmake
# Minimal test with all defaults
add_shadow_tests(BASENAME simple_test)

# Override defaults for parallel test
add_shadow_tests(
    BASENAME parallel_test
    ARGS --use-cpu-pinning true --parallelism 4
)

# Test with memory manager disabled for fork support
add_shadow_tests(
    BASENAME fork_test
    ARGS --use-memory-manager false
)
```

**Sources:** [src/test/CMakeLists.txt:90-111]()

## Rust Test Utilities

The `test_utils.rs` module provides a comprehensive framework for writing robust system call tests with dual-environment support.

### ShadowTest Structure

```mermaid
graph TB
    subgraph "ShadowTest Components"
        TestStruct["ShadowTest<T, E>"]
        TestName["name: String"]
        TestFunc["func: Box<dyn Fn() -> Result<T, E>>"]
        PassingEnvs["passing: HashSet<TestEnvironment>"]
    end
    
    subgraph "TestEnvironment"
        ShadowEnv["TestEnvironment::Shadow"]
        LibcEnv["TestEnvironment::Libc"]
    end
    
    subgraph "Test Execution"
        RunTests["run_tests()"]
        TestFiltering["Environment Filtering"]
        ResultCollection["Result Collection"]
    end
    
    TestStruct --> TestName
    TestStruct --> TestFunc
    TestStruct --> PassingEnvs
    
    PassingEnvs --> ShadowEnv
    PassingEnvs --> LibcEnv
    
    TestStruct --> RunTests
    RunTests --> TestFiltering
    RunTests --> ResultCollection
```

**Sources:** [src/test/test_utils.rs:27-66](), [src/test/test_utils.rs:69-95]()

### System Call Testing Utilities

The framework provides specialized utilities for testing system call behavior:

- **Error Code Validation**: `check_system_call!()` macro for validating system call return values and errno
- **File Descriptor Management**: `run_and_close_fds()` for automatic cleanup
- **Assertion Helpers**: `result_assert_eq()`, `result_assert_ne()` for test validation
- **Signal Handling**: `install_nop_signal_handler()` and `Interruptor` for timeout testing

**Sources:** [src/test/test_utils.rs:240-290](), [src/test/test_utils.rs:185-198](), [src/test/test_utils.rs:342-423]()

## Test Execution and Filtering

The test framework supports sophisticated filtering mechanisms to run subsets of tests based on environment compatibility.

### Environment-Based Filtering

Tests can be filtered to run only in environments where they are known to pass:

```mermaid
graph LR
    subgraph "Test Filtering"
        AllTests["Complete Test Suite"]
        ShadowFilter["--shadow-passing"]
        LibcFilter["--libc-passing"]
        Summarize["--summarize"]
    end
    
    subgraph "Filtered Test Sets"
        ShadowTests["Shadow-Compatible Tests"]
        LibcTests["Linux-Compatible Tests"]
        CommonTests["Tests Passing in Both"]
    end
    
    subgraph "Execution Modes"
        FailFast["Fail on First Error"]
        SummarizeMode["Continue on Errors"]
    end
    
    AllTests --> ShadowFilter
    AllTests --> LibcFilter
    ShadowFilter --> ShadowTests
    LibcFilter --> LibcTests
    
    ShadowTests --> FailFast
    LibcTests --> FailFast
    Summarize --> SummarizeMode
    
    ShadowTests -.-> CommonTests
    LibcTests -.-> CommonTests
```

**Sources:** [src/test/socket/connect/test_connect.rs:22-36](), [src/test/test_utils.rs:69-95]()

### Test Environment Detection

The framework automatically detects whether tests are running within Shadow or on native Linux:

- **Environment Detection**: `running_in_shadow()` function checks for Shadow's injected library
- **Conditional Logic**: Tests can adapt behavior based on the execution environment
- **IP Address Selection**: Different network addresses for Shadow vs. native testing

**Sources:** [src/test/test_utils.rs:309-315](), [src/test/socket/connect/test_connect.rs:746-754]()

## Test Validation Mechanisms

The framework provides multiple mechanisms for validating test results.

### POST_CMD Verification

The `POST_CMD` parameter specifies a command to run after Shadow execution for result verification. The command executes in the test's data directory (`${BASENAME}-shadow.data`).

**Verification Script Pattern**

```bash
# verify.sh script structure
set -euo pipefail  # Fail on error, undefined vars, pipe failures

# Extract metrics from output files
metric=$(grep pattern hosts/*/app.stdout | process)

# Validate against expected values
if [ "${metric}" -lt "${expected}" ]; then
    printf "Verification failed\n"
    exit 1
fi

printf "Verification succeeded\n"
exit 0
```

The macro constructs the POST_CMD invocation:
```cmake
set(POST_CMD "cd ${SHADOW_TEST_NAME}.data && ${SHADOW_TEST_POST_CMD}")
```

**Verification Script Examples**

The Tor minimal test uses `POST_CMD` to validate bootstrap completion:

```bash
# Check that all 13 Tor processes bootstrapped
bootstrapped_count="$(grep -r --include="tor.*.stdout" "Bootstrapped 100" | wc -l)"
if [ "${bootstrapped_count}" != "13" ]; then
    exit 1
fi
```

TGen tests verify throughput against network bandwidth:

```bash
# Extract bytes per second from TGen output
server_Bps_read="$(grep -r --include="tgen.*.stdout" "driver-heartbeat" ./hosts/server/ \
    | cut -d' ' -f8 | cut -d'[' -f2 | cut -d',' -f1 | cut -d'=' -f2 | sort -n | tail -1)"
    
# Validate against expected bandwidth (with TCP overhead margin)
if [[ ${server_Bps_read} -lt ${expected} ]]; then
    exit 1
fi
```

**Sources:** [src/test/CMakeLists.txt:117-121](), [src/test/tor/minimal/verify.sh:9-15](), [src/test/tgen/fixed_duration/verify.sh:16-29]()

### EXPECT_ERROR Handling

The `EXPECT_ERROR` parameter supports negative testing where Shadow is expected to fail. When set to `TRUE`, the test passes if Shadow exits with a non-zero status.

```cmake
# Test that should fail
add_shadow_tests(
    BASENAME invalid_config
    EXPECT_ERROR TRUE
)
```

The macro implements this by inverting the exit code:
```bash
${INVERT_ERROR_CODE} ${CMAKE_BINARY_DIR}/src/main/shadow ...
```

where `INVERT_ERROR_CODE` is set to `!` when `EXPECT_ERROR` is `TRUE`.

**Sources:** [src/test/CMakeLists.txt:80-88]()

### Memory Leak Detection

All Shadow tests automatically check for reference-counted object leaks. The test fails if the output contains the pattern "Memory leak detected":

```cmake
set(FAIL_REGEX "Memory leak detected")
set_property(TEST ${SHADOW_TEST_NAME} PROPERTY FAIL_REGULAR_EXPRESSION ${FAIL_REGEX})
```

This catches leaks in Shadow's internal reference-counted objects (e.g., `CompatFile`, `OpenFile`, `Descriptor`), ensuring proper resource cleanup.

**Sources:** [src/test/CMakeLists.txt:148-152]()

## Integration Test Infrastructure

Complex integration tests validate end-to-end scenarios using real applications like Tor and TGen.

### TGen Performance Tests

TGen (Traffic Generator) tests validate network performance characteristics:

```mermaid
graph TB
    subgraph "TGen Test Structure"
        TestConfig["Test Configuration<br/>Network topology, client behavior"]
        ShadowExecution["Shadow Execution<br/>Simulated network environment"]
        PerformanceCapture["Performance Capture<br/>Throughput measurements"]
        Verification["Verification Script<br/>verify.sh validation"]
    end
    
    subgraph "Network Configurations"
        Bandwidth1M["1 Mbit/s Networks<br/>70% efficiency threshold"]
        Bandwidth10M["10 Mbit/s Networks<br/>88% efficiency threshold"]
        Bandwidth100M["100 Mbit/s Networks<br/>92% efficiency threshold"]
        Bandwidth1G["1 Gbit/s Networks<br/>96% efficiency threshold"]
    end
    
    subgraph "Validation Metrics"
        ServerBps["Server Bytes/Second"]
        ClientBps["Client Bytes/Second"]
        EfficiencyCheck["TCP Efficiency Validation"]
    end
    
    TestConfig --> ShadowExecution
    ShadowExecution --> PerformanceCapture
    PerformanceCapture --> Verification
    
    Verification --> Bandwidth1M
    Verification --> Bandwidth10M
    Verification --> Bandwidth100M
    Verification --> Bandwidth1G
    
    Bandwidth1M --> EfficiencyCheck
    Bandwidth10M --> EfficiencyCheck
    Bandwidth100M --> EfficiencyCheck
    Bandwidth1G --> EfficiencyCheck
    
    EfficiencyCheck --> ServerBps
    EfficiencyCheck --> ClientBps
```

**Sources:** [src/test/tgen/fixed_duration/verify.sh:1-69](), [src/test/tgen/fixed_size/verify.sh:1-25]()

### Tor Integration Tests

Tor tests validate complex anonymity network simulation:

- **Bootstrap Validation**: Ensuring all Tor processes reach 100% bootstrap completion
- **Stream Success Metrics**: Validating successful connection establishment across different client types
- **Hidden Service Testing**: Testing onion service functionality with relaxed success thresholds

**Sources:** [src/test/tor/minimal/verify.sh:1-47](), [src/test/tor/minimal/CMakeLists.txt:13-27]()

---

# Page: Integration Tests and Test Applications

# Integration Tests and Test Applications

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/main/CMakeLists.txt](src/main/CMakeLists.txt)
- [src/test/CMakeLists.txt](src/test/CMakeLists.txt)
- [src/test/tgen/fixed_duration/verify.sh](src/test/tgen/fixed_duration/verify.sh)
- [src/test/tgen/fixed_size/verify.sh](src/test/tgen/fixed_size/verify.sh)
- [src/test/tor/minimal/CMakeLists.txt](src/test/tor/minimal/CMakeLists.txt)
- [src/test/tor/minimal/verify.sh](src/test/tor/minimal/verify.sh)

</details>



This document describes Shadow's comprehensive integration test suite, organized into network protocol tests, syscall validation tests, application tests, and platform compatibility tests. These tests validate Shadow's correctness by comparing behavior against native Linux execution where possible, and by verifying complex application output using verification scripts. For information about the core testing framework and macros, see [Test Framework and Infrastructure](#6.1). For details about continuous integration workflows, see [Continuous Integration and Automated Testing](#6.3).

## Test Suite Organization

Shadow's test suite is organized hierarchically under `src/test/` with each subdirectory containing tests for a specific subsystem or feature. The root CMakeLists.txt includes all test subdirectories.

### Test Directory Structure

```mermaid
graph TB
    subgraph "Test Root"
        RootCMake["src/test/CMakeLists.txt"]
    end
    
    subgraph "Network Tests"
        Socket["socket/"]
        TCP["tcp/"]
        UDP["udp/"]
        Netlink["netlink/"]
        Sockbuf["sockbuf/"]
    end
    
    subgraph "Syscall Tests"
        Epoll["epoll/"]
        Pipe["pipe/"]
        File["file/"]
        Signal["signal/"]
        Poll["poll/"]
        Select["select/"]
        EventFd["eventfd/"]
        TimerFd["timerfd/"]
    end
    
    subgraph "Application Tests"
        Tor["tor/"]
        TGen["tgen/"]
        PHOLD["phold/"]
        Examples["examples/"]
    end
    
    subgraph "Platform Tests"
        CPP["cpp/"]
        Golang["golang/"]
        StaticBin["static-bin/"]
    end
    
    subgraph "Other Tests"
        Config["config/"]
        Determinism["determinism/"]
        Memory["memory/"]
        Threads["threads/"]
        Clone["clone/"]
    end
    
    RootCMake --> Socket
    RootCMake --> TCP
    RootCMake --> UDP
    RootCMake --> Netlink
    RootCMake --> Epoll
    RootCMake --> Pipe
    RootCMake --> File
    RootCMake --> Signal
    RootCMake --> Tor
    RootCMake --> TGen
    RootCMake --> CPP
    RootCMake --> Golang
    RootCMake --> StaticBin
```

Sources: [src/test/CMakeLists.txt:162-208]()

The test directories listed in `CMakeLists.txt` include: `bindc`, `capabilities`, `cli`, `clone`, `close_range`, `compressed-graph`, `config`, `cpp`, `determinism`, `dup`, `environment`, `epoll`, `eventfd`, `examples`, `exit`, `file`, `futex`, `golang`, `ifaddrs`, `memory`, `netlink`, `phold`, `pipe`, `poll`, `prctl`, `random`, `regression`, `resolver`, `sched_affinity`, `select`, `signal`, `sleep`, `sockbuf`, `socket`, `stat`, `static-bin`, `stdio`, `sysinfo`, `tcp`, `tgen`, `threads`, `time`, `timerfd`, `tor`, `udp`, and `unistd`.

### Dual Environment Testing Pattern

Many tests are designed to run both in Shadow and on native Linux, ensuring that Shadow's behavior matches real Linux systems. Tests are registered using the `add_shadow_tests()` and `add_linux_tests()` macros, creating separate test entries for each environment with `-shadow` and `-linux` suffixes.

Sources: [src/test/CMakeLists.txt:33-58](), [src/test/CMakeLists.txt:60-159]()

## Network Protocol Tests

Network tests validate Shadow's implementation of socket operations and network protocols including TCP, UDP, Unix domain sockets, and netlink sockets.

### Socket Operation Tests

The socket test directory contains comprehensive tests for socket system calls, organized by operation:

| Test Directory | Socket Operations Tested |
|---------------|-------------------------|
| `socket/connect/` | `connect()` with various address families and error conditions |
| `socket/bind/` | `bind()` to addresses, port assignment, address reuse |
| `socket/listen/` | `listen()` backlog handling and state transitions |
| `socket/accept/` | `accept()` and `accept4()` connection acceptance |
| `socket/getsockname/` | Local address retrieval after binding |
| `socket/getpeername/` | Peer address retrieval for connected sockets |
| `socket/sockopt/` | Socket option getting and setting |
| `socket/send/` | `send()`, `sendto()`, `sendmsg()` data transmission |
| `socket/recv/` | `recv()`, `recvfrom()`, `recvmsg()` data reception |

Sources: [src/test/CMakeLists.txt:195]()

### TCP Protocol Tests

TCP tests validate protocol behavior across different I/O modes, network conditions, and TCP implementations (legacy C vs new Rust).

#### TCP Test Matrix

```mermaid
graph TB
    subgraph "I/O Modes"
        Blocking["test_tcp.c<br/>blocking I/O"]
        NBPoll["test_tcp.c<br/>non-blocking + poll()"]
        NBEpoll["test_tcp.c<br/>non-blocking + epoll()"]
        NBSelect["test_tcp.c<br/>non-blocking + select()"]
        IOVec["test_tcp_io_vector.c<br/>readv/writev"]
    end
    
    subgraph "Network Topologies"
        Loopback["Loopback<br/>localhost-only"]
        Lossless["Lossless<br/>0% packet loss"]
        Lossy["Lossy<br/>5% packet loss"]
    end
    
    subgraph "TCP Stacks"
        Legacy["Legacy C TCP<br/>--use-new-tcp false"]
        NewStack["New Rust TCP<br/>--use-new-tcp true"]
    end
    
    Blocking --> Loopback
    NBPoll --> Lossless
    NBEpoll --> Lossy
    IOVec --> Legacy
    Blocking --> NewStack
```

Sources: [src/test/CMakeLists.txt:200]()

Each TCP test configuration is registered separately, creating a comprehensive matrix of test combinations. For example: `tcp-blocking-lossless-new-tcp-shadow` tests blocking I/O on a lossless network using the new TCP stack.

### UDP Protocol Tests

UDP tests validate datagram socket operations, including message boundaries, address handling, and connectionless semantics.

Sources: [src/test/CMakeLists.txt:206]()

### Netlink Socket Tests

Netlink tests validate Shadow's implementation of netlink sockets for kernel communication, particularly for network interface configuration and routing queries.

Sources: [src/test/CMakeLists.txt:182]()

## Syscall Validation Tests

Syscall tests validate Shadow's implementation of Linux system calls, ensuring correct behavior and error handling.

### I/O Multiplexing Tests

Shadow implements three I/O multiplexing mechanisms, each with comprehensive test coverage:

| Test Directory | System Calls Tested | Key Test Areas |
|---------------|-------------------|----------------|
| `epoll/` | `epoll_create()`, `epoll_ctl()`, `epoll_wait()` | Edge vs level triggering, multiple descriptor types, event ordering |
| `poll/` | `poll()`, `ppoll()` | Timeout handling, multiple fds, event masks |
| `select/` | `select()`, `pselect()` | FD set operations, timeout precision, signal interaction |

Sources: [src/test/CMakeLists.txt:173](), [src/test/CMakeLists.txt:185](), [src/test/CMakeLists.txt:191]()

### File Descriptor Tests

File descriptor management tests cover descriptor lifecycle, inheritance, and specialized descriptor types:

| Test Directory | Focus Area |
|---------------|-----------|
| `file/` | File I/O operations, descriptor numbering, seek operations |
| `pipe/` | Pipe creation, read/write semantics, capacity limits |
| `eventfd/` | Event notification, read/write operations, semaphore mode |
| `timerfd/` | Timer creation, expiration, periodic timers |
| `dup/` | Descriptor duplication with `dup()`, `dup2()`, `dup3()` |
| `close_range/` | Bulk descriptor closing with `close_range()` |

Sources: [src/test/CMakeLists.txt:177](), [src/test/CMakeLists.txt:184](), [src/test/CMakeLists.txt:174](), [src/test/CMakeLists.txt:204](), [src/test/CMakeLists.txt:171](), [src/test/CMakeLists.txt:166]()

### Signal Handling Tests

Signal tests validate Shadow's implementation of POSIX signal handling, including signal delivery, masking, and interaction with system calls.

Sources: [src/test/CMakeLists.txt:192]()

### Process and Thread Tests

Process and thread tests validate Shadow's support for multi-process and multi-threaded applications:

| Test Directory | Coverage |
|---------------|----------|
| `threads/` | Thread creation, synchronization primitives, thread-local storage |
| `clone/` | Low-level `clone()` system call with various flags |
| `exit/` | Process exit, exit status, resource cleanup |

Sources: [src/test/CMakeLists.txt:202](), [src/test/CMakeLists.txt:165](), [src/test/CMakeLists.txt:176]()

## Application Tests

Application tests validate Shadow's ability to run complex real-world applications, particularly Tor and TGen (a traffic generation tool). These tests use verification scripts to validate complex output rather than simple pass/fail criteria.

### Tor Minimal Test

The Tor minimal test is a comprehensive integration test that simulates a small Tor network with multiple node types.

#### Tor Network Topology

```mermaid
graph TB
    subgraph "Tor Network Components"
        Client["client<br/>Direct TCP client"]
        TorClient["torclient<br/>Tor SOCKS client"]
        TorBridgeClient["torbridgeclient<br/>Bridge client"]
        TorPTBridgeClient["torptbridgeclient<br/>Pluggable transport client"]
        TorHiddenClient["torhiddenclient<br/>Onion service client"]
    end
    
    subgraph "Tor Relays"
        Authority["4thority<br/>Directory authority"]
        Relay["relay2<br/>Middle relay"]
        Exit["exit1<br/>Exit relay"]
        Bridge["torbridge<br/>Bridge relay"]
    end
    
    subgraph "Services"
        FileServer["fileserver<br/>Web server"]
        HiddenServer["hiddenserver<br/>Onion service"]
    end
    
    Client --> FileServer
    TorClient --> Authority
    TorClient --> Relay
    Relay --> Exit
    Exit --> FileServer
    TorBridgeClient --> Bridge
    Bridge --> Relay
    TorHiddenClient --> Relay
    Relay --> HiddenServer
```

Sources: [src/test/tor/minimal/CMakeLists.txt:13-27](), [src/test/tor/minimal/verify.sh:1-47]()

The Tor test runs with:
- `--use-cpu-pinning true` for deterministic execution
- `--parallelism 2` for multi-threaded host execution  
- `--use-memory-manager false` to support fork-based process creation
- `--template-directory` for pre-configured Tor data directories

#### Tor Test Verification

The verification script validates successful operation by checking log outputs:

```mermaid
graph LR
    VerifyScript["verify.sh"] --> CheckBootstrap["Check 13 nodes<br/>bootstrapped 100%"]
    VerifyScript --> CheckClientStreams["Check client<br/>10/10 streams"]
    VerifyScript --> CheckTorClientStreams["Check torclient<br/>10/10 streams"]
    VerifyScript --> CheckBridgeStreams["Check bridge clients<br/>10/10 streams each"]
    VerifyScript --> CheckHiddenStreams["Check hidden service<br/>5/10 streams (50%)"]
    VerifyScript --> CheckFileServer["Check fileserver<br/>40/40 streams"]
```

Sources: [src/test/tor/minimal/verify.sh:9-46]()

The verification script performs the following checks:

1. **Bootstrap verification**: Searches for "Bootstrapped 100" in all `tor.*.stdout` files, expecting exactly 13 occurrences
2. **Client stream success**: Uses `check_host()` function to verify minimum stream counts:
   - `client`: 10/10 streams via direct TCP
   - `torclient`: 10/10 streams via Tor SOCKS
   - `torbridgeclient`: 10/10 streams via bridge
   - `torptbridgeclient`: 10/10 streams via pluggable transport bridge
   - `torhiddenclient`: 5/10 streams (50% threshold for onion services)
   - `hiddenserver`: 5/10 streams (50% threshold)
   - `fileserver`: 40/40 streams (sum of all clients)

Sources: [src/test/tor/minimal/verify.sh:17-45]()

### TGen Traffic Generation Tests

TGen tests validate Shadow's network performance and correctness by generating synthetic traffic with known characteristics. Two test modes are supported: fixed-duration and fixed-size transfers.

#### TGen Fixed Duration Tests

Fixed-duration tests transfer data at a specified rate for a fixed time period, validating that Shadow's network stack achieves expected throughput.

```mermaid
graph TB
    subgraph "Test Configurations"
        Net1M["1mbit network<br/>125 KB/s"]
        Net10M["10mbit network<br/>1.25 MB/s"]
        Net100M["100mbit network<br/>12.5 MB/s"]
        Net1G["1gbit network<br/>125 MB/s"]
    end
    
    subgraph "Validation Thresholds"
        Thresh1M[">=70% efficiency<br/>87.5 KB/s"]
        Thresh10M[">=88% efficiency<br/>1.1 MB/s"]
        Thresh100M[">=92% efficiency<br/>11.5 MB/s"]
        Thresh1G[">=96% efficiency<br/>120 MB/s"]
    end
    
    Net1M --> Thresh1M
    Net10M --> Thresh10M
    Net100M --> Thresh100M
    Net1G --> Thresh1G
```

Sources: [src/test/tgen/fixed_duration/verify.sh:40-56]()

The verification script parses TGen's `driver-heartbeat` log messages to extract maximum achieved throughput, comparing against expected rates with TCP overhead allowances. Lower-bandwidth networks have more relaxed efficiency requirements due to higher retransmission rates.

Sources: [src/test/tgen/fixed_duration/verify.sh:16-29]()

#### TGen Fixed Size Tests

Fixed-size tests transfer a specified number of bytes and verify completion counts, validating correct data transfer without focusing on throughput.

Sources: [src/test/tgen/fixed_size/verify.sh:13-22]()

The verification script:
1. Extracts expected transfer count from the client configuration name (e.g., `10x5MiB` means 10 transfers)
2. Counts `stream-success` messages in TGen client logs
3. Verifies that all expected transfers completed successfully

Sources: [src/test/tgen/fixed_size/verify.sh:14-22]()

### PHOLD Synthetic Benchmark

PHOLD is a synthetic message-passing benchmark that validates Shadow's ability to handle high-frequency UDP messaging across a distributed topology. It tests event scheduling, timer accuracy, network routing, and CPU load simulation.

Sources: [src/test/CMakeLists.txt:183]()

## Platform Compatibility Tests

Platform tests validate that Shadow correctly executes applications written in different languages and compiled with different toolchains.

### C++ Application Tests

C++ tests verify that Shadow can interpose on C++ applications, handling C++ standard library operations, exception handling, and C++ runtime features.

Sources: [src/test/CMakeLists.txt:169]()

### Go Application Tests

Go tests validate Shadow's compatibility with Go applications, which use goroutines and the Go runtime's syscall interface.

Sources: [src/test/CMakeLists.txt:179]()

### Static Binary Tests

Static binary tests ensure that Shadow can execute statically-linked applications that do not use `LD_PRELOAD`-based interposition, requiring different syscall interception mechanisms.

Sources: [src/test/CMakeLists.txt:197]()

## Build System Integration

### CMake Test Macros

Shadow's CMake configuration provides macros for registering tests:

```cmake
add_shadow_tests(BASENAME test-name)
add_linux_tests(BASENAME test-name COMMAND test-executable)
```

These macros handle:
- Test discovery and registration
- Environment-specific configuration
- Parallel execution control
- Log level configuration

Sources: [src/test/epoll/CMakeLists.txt:11-12](), [src/test/tcp/CMakeLists.txt:6-10]()

### Test Configuration Examples

Different test suites demonstrate various configuration patterns:

```cmake
# Serial execution for CPU pinning tests
add_shadow_tests(
    BASENAME phold-serial
    LOGLEVEL info
    ARGS --use-cpu-pinning true
    PROPERTIES RUN_SERIAL TRUE)

# Network topology specific tests
add_shadow_tests(
    BASENAME tcp-blocking-lossless-new-tcp
    SHADOW_CONFIG "${CMAKE_CURRENT_SOURCE_DIR}/tcp-blocking-lossless.yaml"
    ARGS --use-new-tcp true)
```

Sources: [src/test/phold/CMakeLists.txt:8-12](), [src/test/tcp/CMakeLists.txt:22-25]()

---

# Page: Continuous Integration and Automated Testing

# Continuous Integration and Automated Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ci_maintenance.yml](.github/workflows/ci_maintenance.yml)
- [.github/workflows/extra_tests.yml](.github/workflows/extra_tests.yml)
- [.github/workflows/git.yml](.github/workflows/git.yml)
- [.github/workflows/lint.yml](.github/workflows/lint.yml)
- [.github/workflows/run_tests.yml](.github/workflows/run_tests.yml)
- [.github/workflows/sanitizers.yml](.github/workflows/sanitizers.yml)
- [ci/container_scripts/build_and_install.sh](ci/container_scripts/build_and_install.sh)
- [ci/container_scripts/install_deps.sh](ci/container_scripts/install_deps.sh)
- [ci/container_scripts/install_extra_deps.sh](ci/container_scripts/install_extra_deps.sh)
- [ci/container_scripts/test.sh](ci/container_scripts/test.sh)
- [ci/run.sh](ci/run.sh)
- [docs/ci.md](docs/ci.md)
- [docs/extra_tests.md](docs/extra_tests.md)
- [docs/install_dependencies.md](docs/install_dependencies.md)
- [docs/supported_platforms.md](docs/supported_platforms.md)

</details>



This document describes Shadow's continuous integration (CI) infrastructure, automated testing workflows, and the tools used to ensure code quality across multiple platforms, compilers, and configurations. The CI system validates every pull request through comprehensive testing, linting, and sanitization checks before code can be merged.

For information about the test framework and test organization, see [Test Framework and Infrastructure](#6.1) and [Integration Tests and Test Applications](#6.2).

## GitHub Actions CI System

Shadow uses GitHub Actions to automatically run tests on every pull request. The CI system is organized into multiple workflows that run in parallel, each with a specific purpose.

### CI Workflow Structure

```mermaid
graph TB
    PR["Pull Request<br/>(opened/synchronize)"]
    
    subgraph "Main Workflows"
        RunTests["run_tests.yml<br/>Platform/Compiler Matrix"]
        Lint["lint.yml<br/>Code Quality Checks"]
        ExtraTests["extra_tests.yml<br/>Tor/TGen/Examples"]
        Sanitizers["sanitizers.yml<br/>Miri/Loom"]
        Git["git.yml<br/>Git Commit Checks"]
    end
    
    PR --> RunTests
    PR --> Lint
    PR --> ExtraTests
    PR --> Sanitizers
    PR --> Git
    
    subgraph "run_tests.yml Jobs"
        MatrixJob["shadow job<br/>Matrix strategy"]
        Ubuntu2204["ubuntu:22.04<br/>gcc/clang<br/>release/debug"]
        Ubuntu2404["ubuntu:24.04<br/>gcc<br/>release"]
        Debian11["debian:11-slim<br/>gcc<br/>release"]
        Debian12["debian:12-slim<br/>gcc<br/>release"]
        Fedora40["fedora:40<br/>gcc<br/>release"]
    end
    
    RunTests --> MatrixJob
    MatrixJob --> Ubuntu2204
    MatrixJob --> Ubuntu2404
    MatrixJob --> Debian11
    MatrixJob --> Debian12
    MatrixJob --> Fedora40
    
    subgraph "extra_tests.yml Jobs"
        BuildShadow["build_shadow"]
        BuildTgen["build_tgen"]
        TorJob["tor job<br/>tor-0.4.8.13"]
        TgenJob["tgen job"]
        ExamplesJob["examples job"]
    end
    
    ExtraTests --> BuildShadow
    ExtraTests --> BuildTgen
    BuildShadow --> TorJob
    BuildTgen --> TorJob
    BuildShadow --> TgenJob
    BuildTgen --> TgenJob
    BuildShadow --> ExamplesJob
    
    style RunTests fill:#e1f5ff
    style ExtraTests fill:#e1ffe1
```

**Sources:** [.github/workflows/run_tests.yml:1-172](), [.github/workflows/extra_tests.yml:1-510](), [.github/workflows/lint.yml:1-151](), [.github/workflows/sanitizers.yml:1-82](), [.github/workflows/git.yml:1-23]()

### Workflow Triggers

All main CI workflows trigger on pull request events:

```yaml
on:
  pull_request:
    types: [opened, synchronize]
```

The workflows run on the PR head SHA rather than the merge result to provide clear feedback, since PRs must be up-to-date with the target branch before merging: [.github/workflows/run_tests.yml:84-88]()

**Sources:** [.github/workflows/run_tests.yml:11-14](), [.github/workflows/lint.yml:7-9](), [.github/workflows/extra_tests.yml:11-13]()

## Matrix Testing Strategy

The main test workflow (`run_tests.yml`) uses a matrix strategy to test Shadow across multiple platforms, compilers, and build types. This ensures compatibility with all officially supported configurations.

### Platform and Compiler Matrix

| Container | Compiler | Build Type | Purpose |
|-----------|----------|------------|---------|
| `ubuntu:22.04` | `gcc` | `release` | Primary platform |
| `ubuntu:24.04` | `gcc` | `release` | Newer Ubuntu LTS |
| `debian:11-slim` | `gcc` | `release` | Older Debian stable |
| `debian:12-slim` | `gcc` | `release` | Current Debian stable |
| `fedora:40` | `gcc` | `release` | RPM-based distribution |
| `ubuntu:22.04` | `clang` | `release` | Clang compatibility |
| `ubuntu:22.04` | `gcc` | `debug` | Debug build testing |
| `ubuntu:22.04` | `clang` | `debug` | Debug + Clang |

**Sources:** [.github/workflows/run_tests.yml:20-50](), [docs/supported_platforms.md:1-47]()

The matrix is defined using GitHub Actions matrix strategy:

```yaml
strategy:
  matrix:
    container:
      - 'ubuntu:22.04'
      - 'ubuntu:24.04'
      - 'debian:11-slim'
      - 'debian:12-slim'
      - 'fedora:40'
    cc: ['gcc']
    buildtype: ['release']
    include:
      - container: 'ubuntu:22.04'
        cc: 'clang'
        buildtype: 'release'
      - container: 'ubuntu:22.04'
        cc: 'gcc'
        buildtype: 'debug'
      - container: 'ubuntu:22.04'
        cc: 'clang'
        buildtype: 'debug'
```

**Sources:** [.github/workflows/run_tests.yml:20-50]()

### Container Configuration

All tests run in Docker containers with specific options required by Shadow:

- **`--shm-size=1024g`**: Shadow requires increased shared memory for inter-process communication
- **`--security-opt seccomp=unconfined`**: Docker's default seccomp policy blocks `process_vm_readv`, `process_vm_writev`, and the `personality` syscall (used to disable ASLR)

**Sources:** [.github/workflows/run_tests.yml:55-59](), [docs/supported_platforms.md:32-46]()

## Caching Strategies

The CI system employs aggressive caching to reduce build times and minimize GitHub Actions resource usage.

```mermaid
graph TB
    subgraph "Cargo Registry Cache"
        CargoKey["Key: cargo-registry-<month>-<Cargo.lock hash>"]
        CargoRestore["Restore key: cargo-registry-<month>"]
        CargoPath["Path:<br/>~/.cargo/registry<br/>~/.cargo/git"]
    end
    
    subgraph "sccache Cache"
        SccacheKey["Key: sccache-<month>-<rustv>-<container>-<cc>-<buildtype>-<version>-<Cargo.lock hash>"]
        SccacheRestore["Restore key: sccache-<month>-<rustv>-<container>-<cc>-<buildtype>-<version>-"]
        SccachePath["Path: /home/runner/.cache/sccache"]
    end
    
    subgraph "Build Artifact Cache"
        TgenCache["TGen build cache<br/>Key: tgen-build-key-<container>-<git ref>"]
        TorCache["Tor build cache<br/>Key: tor-build-keyv3-<container>-<tor version>"]
    end
    
    Month["Monthly Reset<br/>Forces eviction"]
    
    Month -.->|"Prevents unbounded growth"| CargoKey
    Month -.->|"Prevents unbounded growth"| SccacheKey
    
    style CargoKey fill:#e1f5ff
    style SccacheKey fill:#e1ffe1
```

**Sources:** [.github/workflows/run_tests.yml:101-131](), [.github/workflows/extra_tests.yml:74-94]()

### Cargo Registry Cache

The cargo registry cache stores downloaded crate metadata and sources:

- **Path**: `~/.cargo/registry` and `~/.cargo/git`
- **Key**: `cargo-registry-<month>-<Cargo.lock hash>`
- **Restore key**: `cargo-registry-<month>` (fallback for partial matches)
- **Reset frequency**: Monthly (to prevent unbounded growth)

**Sources:** [.github/workflows/run_tests.yml:101-111]()

### sccache Cache

Shadow uses `sccache` (Shared Compilation Cache) as a `RUSTC_WRAPPER` to cache compiled Rust artifacts:

- **Path**: `/home/runner/.cache/sccache` (configurable via `SCCACHE_DIR`)
- **Size limit**: 2GB (`SCCACHE_CACHE_SIZE`)
- **Key components**: month, Rust version, container, compiler, build type, cache version, Cargo.lock hash
- **Incremental compilation**: Disabled (`CARGO_INCREMENTAL=false`) because sccache doesn't work with incremental crates

Configuration environment variables:

```yaml
RUSTC_WRAPPER: sccache
SCCACHE_CACHE_SIZE: 2G
SCCACHE_DIR: /home/runner/.cache/sccache
CARGO_INCREMENTAL: false
SCCACHE_CACHE_VERSION: 1
```

**Sources:** [.github/workflows/run_tests.yml:65-78](), [.github/workflows/run_tests.yml:117-144]()

### Build Artifact Caches

The `extra_tests.yml` workflow caches pre-built external dependencies:

- **TGen cache**: Keyed by container and git commit ref [.github/workflows/extra_tests.yml:150-156]()
- **Tor cache**: Keyed by container and Tor version tag [.github/workflows/extra_tests.yml:257-263]()

**Sources:** [.github/workflows/extra_tests.yml:150-200](), [.github/workflows/extra_tests.yml:257-292]()

## Build and Test Execution

### Build Steps

The CI build process follows a consistent sequence across all matrix configurations:

```mermaid
graph LR
    Checkout["Checkout<br/>actions/checkout@v4"]
    InstallDeps["Install Dependencies<br/>install_deps.sh<br/>install_extra_deps.sh"]
    RestoreCache["Restore Caches<br/>cargo registry<br/>sccache"]
    StartSccache["Start sccache Server<br/>sccache --start-server"]
    Build["Build<br/>build_and_install.sh"]
    Test["Test<br/>test.sh"]
    ArtifactUpload["Upload Artifacts<br/>(on failure)"]
    
    Checkout --> InstallDeps
    InstallDeps --> RestoreCache
    RestoreCache --> StartSccache
    StartSccache --> Build
    Build --> Test
    Test -.->|"if failure"| ArtifactUpload
```

**Sources:** [.github/workflows/run_tests.yml:80-150]()

### Dependency Installation

Dependencies are installed in two stages to optimize Docker layer caching:

1. **Base dependencies** (`install_deps.sh`): Only depend on `CONTAINER`, allowing layer reuse across compiler/buildtype combinations
   - System packages (cmake, glib, python, etc.)
   - Rust toolchain installation
   - Go standard library with dynamic linking support

2. **Configuration-specific dependencies** (`install_extra_deps.sh`): Depend on `CC` and `BUILDTYPE`
   - Compiler packages (gcc/g++ or clang)
   - Rust toolchain pinning

**Sources:** [ci/container_scripts/install_deps.sh:1-88](), [ci/container_scripts/install_extra_deps.sh:1-63]()

Package installation is distribution-aware:

| Distribution | Package Manager | Key Packages |
|--------------|----------------|--------------|
| Ubuntu/Debian | `apt-get` | `cmake`, `libglib2.0-dev`, `libclang-dev`, `libc-dbg` |
| Fedora | `dnf` | `cmake`, `glib2-devel`, `clang-devel`, `glibc-static` |

**Sources:** [ci/container_scripts/install_deps.sh:7-87]()

### Build Configuration

The `build_and_install.sh` script translates environment variables to build options:

```bash
case "$BUILDTYPE" in
    "release")
        OPTIONS=()
        ;;
    "debug")
        OPTIONS=(--debug)
        ;;
esac

./setup build -j4 --test --extra --werror "${OPTIONS[@]}"
./setup install
```

Build flags:
- `-j4`: Parallel build with 4 jobs
- `--test`: Enable test building
- `--extra`: Build extra tests (Tor, TGen, examples)
- `--werror`: Treat warnings as errors

**Sources:** [ci/container_scripts/build_and_install.sh:1-33]()

### Test Execution

The `test.sh` script configures and runs CTest:

```bash
FLAGS=()
FLAGS+=("-j$(nproc)")  # Parallel execution
FLAGS+=("--extra")      # Run extra tests
FLAGS+=("--")
FLAGS+=("--label-exclude" "tgen|tor|example|flaky")
FLAGS+=("--output-on-failure")

./setup test "${FLAGS[@]}"
```

**Sources:** [ci/container_scripts/test.sh:1-26]()

Test labels exclude certain categories from the main workflow:
- `tgen`: Tested in `extra_tests.yml`
- `tor`: Tested in `extra_tests.yml`
- `example`: Tested in `extra_tests.yml`
- `flaky`: Known unreliable tests

**Sources:** [ci/container_scripts/test.sh:18-21]()

## Lint Checks

The `lint.yml` workflow runs multiple code quality checks in parallel.

### Lint Job Structure

```mermaid
graph TB
    LintWorkflow["lint.yml"]
    
    subgraph "Lint Jobs"
        Python["lint-python<br/>flake8"]
        PythonMypy["lint-python-mypy<br/>mypy type checking"]
        Shell["lint-shell<br/>shellcheck"]
        Rust["lint-rust<br/>rustfmt"]
        Clippy["lint-clippy<br/>cargo clippy"]
        CargoLock["lint-cargo-lock<br/>cargo update check"]
        CargoDoc["lint-cargo-doc<br/>rustdoc warnings"]
    end
    
    LintWorkflow --> Python
    LintWorkflow --> PythonMypy
    LintWorkflow --> Shell
    LintWorkflow --> Rust
    LintWorkflow --> Clippy
    LintWorkflow --> CargoLock
    LintWorkflow --> CargoDoc
    
    Python --> FlakeErrors["E9,F63,F7,F82<br/>critical errors only"]
    PythonMypy --> StrictMode["--strict on shadowtools<br/>non-strict elsewhere"]
    Clippy --> ClippyFlags["-Dwarnings<br/>all warnings are errors"]
    
    style Python fill:#e1f5ff
    style Clippy fill:#e1ffe1
```

**Sources:** [.github/workflows/lint.yml:1-151]()

### Python Linting

**flake8** checks for critical Python errors:
```bash
flake8 . --count --select=E9,F63,F7,F82 --show-source --statistics --exclude src/external
```

Error codes:
- `E9`: Runtime errors
- `F63`: Invalid syntax
- `F7`: Syntax errors in doctests
- `F82`: Undefined names

**Sources:** [.github/workflows/lint.yml:16-31]()

**mypy** performs type checking:
- Strict mode for `shadowtools` package
- Non-strict mode for other Python code
- Requires type stubs: `types-networkx`, `types-pyyaml`

**Sources:** [.github/workflows/lint.yml:33-57]()

### Shell Linting

**shellcheck** validates all shell scripts:
```bash
find . -name '*.sh' | xargs shellcheck
```

**Sources:** [.github/workflows/lint.yml:59-71]()

### Rust Linting

**rustfmt** enforces code formatting:
```bash
cd src && cargo fmt -- --check
```

**Sources:** [.github/workflows/lint.yml:73-90]()

**clippy** performs static analysis with all warnings as errors:
```bash
cd src && cargo clippy --all-targets -- -Dwarnings
```

**Sources:** [.github/workflows/lint.yml:92-117]()

**Cargo.lock validation** ensures the lock file is up-to-date:
```bash
cd src && cargo update --locked --workspace
```

**Sources:** [.github/workflows/lint.yml:119-128]()

**rustdoc** checks documentation with warnings as errors:
```bash
cd src && RUSTDOCFLAGS='-D warnings' cargo doc
```

**Sources:** [.github/workflows/lint.yml:130-150]()

## Sanitizers and Advanced Testing

Shadow uses Rust sanitizers to detect memory safety issues and concurrency bugs.

### Miri

**Miri** is an interpreter for Rust's mid-level intermediate representation (MIR) that can detect undefined behavior:

```bash
rustup component add miri
cargo miri setup

export MIRIFLAGS="-Zmiri-disable-isolation -Zmiri-ignore-leaks"
cd src && cargo miri test --workspace
```

Configuration:
- `-Zmiri-disable-isolation`: Required for tests using `Instant::now()` (system time)
- `-Zmiri-ignore-leaks`: Some tests intentionally panic, causing leaks

**Sources:** [.github/workflows/sanitizers.yml:13-47](), [docs/extra_tests.md:31-42]()

### Loom

**Loom** is a testing tool for concurrent Rust code that explores different execution interleavings:

```bash
RUST_BACKTRACE=1 \
  RUSTFLAGS="--cfg loom" \
  cargo test -p vasi-sync -- --test-threads 1
```

- Only `vasi-sync` crate is tested with Loom (synchronization primitives)
- `--test-threads 1`: Workaround for Loom issue #316
- `--cfg loom`: Conditional compilation flag enabling Loom-specific code paths

**Sources:** [.github/workflows/sanitizers.yml:49-82]()

## Extra Tests Workflow

The `extra_tests.yml` workflow tests Shadow with complex applications that require additional dependencies.

### Workflow Architecture

```mermaid
graph TB
    subgraph "Build Phase"
        BuildShadow["build_shadow<br/>Build Shadow + shim"]
        BuildTgen["build_tgen<br/>Build TGen"]
        
        ShadowArtifact["Upload shadow.tar.gz<br/>Excludes target/ dirs<br/>Includes libshadow_shim.so"]
        TgenArtifact["Upload tgen.tar.gz<br/>Cached by git ref"]
    end
    
    subgraph "Test Phase"
        TorJob["tor job<br/>Matrix: tor-0.4.8.13"]
        TgenJob["tgen job"]
        ExamplesJob["examples job"]
        
        DownloadArtifacts["Download Artifacts<br/>shadow.tar.gz<br/>tgen.tar.gz"]
        BuildTor["Build Tor<br/>Cached by version"]
        RunTests["Run Tests<br/>./setup test --build-config extra"]
    end
    
    BuildShadow --> ShadowArtifact
    BuildTgen --> TgenArtifact
    
    ShadowArtifact --> DownloadArtifacts
    TgenArtifact --> DownloadArtifacts
    
    DownloadArtifacts --> TorJob
    DownloadArtifacts --> TgenJob
    DownloadArtifacts --> ExamplesJob
    
    TorJob --> BuildTor
    BuildTor --> RunTests
    
    style BuildShadow fill:#e1f5ff
    style TorJob fill:#e1ffe1
```

**Sources:** [.github/workflows/extra_tests.yml:32-510]()

### Build Artifacts

The workflow builds Shadow and TGen separately, then distributes them to test jobs:

**Shadow artifact** creation:
```bash
TARFILE=shadow.tar
tar -cf $TARFILE --files-from /dev/null
find shadow \
  -name target -prune \
  -or -name '*.o' -prune \
  -or -print | xargs tar --no-recursion --append -f $TARFILE
tar --no-recursion --append -f $TARFILE \
  shadow/build/src/shim/target/*/libshadow_shim.so
gzip $TARFILE
```

This excludes large intermediate build artifacts while keeping source and the essential shim library.

**Sources:** [.github/workflows/extra_tests.yml:121-138]()

### Tor Tests

The Tor job matrix tests specific Tor versions:

```yaml
strategy:
  matrix:
    tor: ['tor-0.4.8.13']
```

Test execution:
```bash
cd shadow
./setup test -- --build-config extra --label-regex tor
```

The job includes:
1. Tor build with `--disable-asciidoc --disable-unittests`
2. obfs4proxy installation for pluggable transports
3. Integration test execution

**Sources:** [.github/workflows/extra_tests.yml:202-338]()

### TGen Tests

TGen (Traffic Generator) tests simulate realistic network traffic patterns:

```bash
cd shadow
./setup test -- --build-config extra --label-regex tgen
```

**Sources:** [.github/workflows/extra_tests.yml:340-421]()

### Example Tests

The examples job validates documentation examples:

```bash
./examples/apps/curl/install_deps.sh
./examples/apps/etcd/install_deps.sh
./examples/apps/http-server/install_deps.sh
# ... more examples
./setup test -- --build-config extra --label-regex example
```

**Sources:** [.github/workflows/extra_tests.yml:423-509]()

## Local CI Execution

The `ci/run.sh` script allows developers to run CI tests locally in Docker containers.

### Local CI Architecture

```mermaid
graph TB
    Script["ci/run.sh<br/>-c container<br/>-C compiler<br/>-b buildtype"]
    
    subgraph "Image Building (-i flag)"
        BaseLayer["Base Layer<br/>install_deps.sh<br/>Container-specific"]
        ConfigLayer["Config Layer<br/>install_extra_deps.sh<br/>CC/BUILDTYPE-specific"]
        BuildLayer["Build Layer<br/>build_and_install.sh"]
    end
    
    subgraph "Test Execution"
        CreateContainer["docker create<br/>Mount source as read-only"]
        SyncChanges["rsync changes<br/>--itemize-changes"]
        RebuildInstall["Rebuild & Install<br/>build_and_install.sh"]
        RunTests["Test<br/>test.sh"]
    end
    
    subgraph "On Failure"
        CopyBuild["docker cp build directory<br/>to ci/build"]
    end
    
    Script -.->|"-i flag"| BaseLayer
    BaseLayer --> ConfigLayer
    ConfigLayer --> BuildLayer
    
    Script --> CreateContainer
    CreateContainer --> SyncChanges
    SyncChanges --> RebuildInstall
    RebuildInstall --> RunTests
    RunTests -.->|"failure"| CopyBuild
    
    style Script fill:#e1f5ff
    style CreateContainer fill:#e1ffe1
```

**Sources:** [ci/run.sh:1-183](), [docs/ci.md:1-72]()

### Usage Examples

**Default configuration (Ubuntu 24.04, gcc, debug):**
```bash
ci/run.sh
```

**Specific configuration:**
```bash
ci/run.sh -c ubuntu:24.04 -C gcc -b debug
```

**Build new image:**
```bash
ci/run.sh -i -c ubuntu:24.04 -C gcc -b debug
```

**Just get the Docker tag:**
```bash
ci/run.sh -t -c ubuntu:24.04 -C gcc -b debug
```

**Sources:** [ci/run.sh:17-63](), [docs/ci.md:27-37]()

### Docker Container Configuration

The script creates containers with Shadow-specific requirements:

```bash
DOCKER_CREATE_FLAGS=(
  "--shm-size=1024g"
  "--security-opt=seccomp=unconfined"
  "--mount=src=$(realpath .),target=/mnt/shadow,type=bind,readonly"
)
```

The container execution flow:
1. Rsync changes from `/mnt/shadow` to `/root/shadow` (incremental)
2. Re-run `install_deps.sh` and `install_extra_deps.sh` (handles new dependencies)
3. Rebuild and install Shadow
4. Run tests

**Sources:** [ci/run.sh:127-156]()

### Incremental Development

The script optimizes for iterative development:

- Base images are cached locally or pulled from `shadowsim/shadow-ci` on DockerHub
- Source directory is mounted read-only, then synced with rsync for incremental builds
- Only changed files are copied, minimizing rebuild time
- On failure, the build directory is extracted to `ci/build` for local inspection

**Sources:** [ci/run.sh:140-166](), [docs/ci.md:39-72]()

## Test Artifacts and Debugging

When tests fail, CI jobs automatically collect and upload artifacts for debugging.

### Artifact Collection

```mermaid
graph TB
    TestFailure["Test Failure Detected<br/>(if: failure())"]
    
    subgraph "Compression"
        CompressTemp["Compress Testing/Temporary<br/>tar -cJf .tar.xz"]
        CompressData["Compress *.data dirs<br/>for f in **/*.data"]
    end
    
    subgraph "Upload"
        UploadData["Upload shadow-data-dirs<br/>**/*.data.tar.xz"]
        UploadLogs["Upload shadow-log-file<br/>Testing/Temporary.tar.xz"]
    end
    
    TestFailure --> CompressTemp
    TestFailure --> CompressData
    CompressTemp --> UploadLogs
    CompressData --> UploadData
    
    style TestFailure fill:#e1f5ff
    style UploadData fill:#e1ffe1
```

**Sources:** [.github/workflows/run_tests.yml:152-171]()

### Artifact Types

**Shadow data directories** contain simulation outputs:
```bash
tar -cJf "$f.tar.xz" "$f/"  # For each *.data directory
```

Uploaded as: `shadow-data-dirs` artifact

**Shadow log files** contain test execution logs:
```bash
tar -cJf build/Testing/Temporary{.tar.xz,/}
```

Uploaded as: `shadow-log-file` artifact

**Sources:** [.github/workflows/run_tests.yml:152-171](), [.github/workflows/extra_tests.yml:319-338]()

### Test Output Examples

On failure, the last 200 lines of the test log are printed:
```bash
tail -n 200 shadow/build/Testing/Temporary/LastTest.log
```

**Sources:** [.github/workflows/extra_tests.yml:314-317]()

Artifacts are retained for 1 day by default for extra_tests.yml jobs (they're primarily for other jobs in the same workflow):

```yaml
retention-days: 1
```

**Sources:** [.github/workflows/extra_tests.yml:141]()

## CI Maintenance

Shadow includes automated reminders for CI maintenance tasks.

### Maintenance Workflow

The `ci_maintenance.yml` workflow creates GitHub issues every 4 months (February, June, October) to remind maintainers to update:

- Rust stable version (`ci/rust-toolchain-stable.toml`)
- Rust nightly version (`ci/rust-toolchain-nightly.toml`)
- Python version for lint checks (`.github/workflows/lint.yml`)
- Tor and TGen versions (`.github/workflows/extra_tests.yml`)
- GitHub Actions versions (`uses: action@version`)
- Cargo dependencies (`cargo upgrade --incompatible && cargo update`)

**Sources:** [.github/workflows/ci_maintenance.yml:1-45]()

### Git Commit Checks

The `git.yml` workflow blocks fixup commits from being merged to master:

```yaml
- name: Block autosquash commits
  uses: xt0rted/block-autosquash-commits-action@cc176cf8be083cea83e23f1c026ea4f5c6318036
  with:
    repo-token: ${{ secrets.GITHUB_TOKEN }}
```

Fixup commits are acceptable in PRs but should be squashed before merging using `git rebase -i --autosquash master`.

**Sources:** [.github/workflows/git.yml:1-23]()

---

**Page Sources:** [.github/workflows/run_tests.yml:1-172](), [.github/workflows/lint.yml:1-151](), [.github/workflows/extra_tests.yml:1-510](), [.github/workflows/sanitizers.yml:1-82](), [.github/workflows/ci_maintenance.yml:1-45](), [.github/workflows/git.yml:1-23](), [ci/run.sh:1-183](), [ci/container_scripts/install_deps.sh:1-88](), [ci/container_scripts/install_extra_deps.sh:1-63](), [ci/container_scripts/build_and_install.sh:1-33](), [ci/container_scripts/test.sh:1-26](), [docs/ci.md:1-72](), [docs/extra_tests.md:1-42](), [docs/supported_platforms.md:1-47]()