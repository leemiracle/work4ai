<!-- source: DeepWiki mcp.deepwiki.com · repo shadow/shadow · page 1 Shadow Simulator Overview · fetched 2026-11-19 -->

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

