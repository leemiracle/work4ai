<!-- source: DeepWiki mcp.deepwiki.com · repo wasmerio/wasmer · page 4 WASI and WASIX · fetched 2026-11-16 -->

# WASI and WASIX

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Cargo.lock](Cargo.lock)
- [Cargo.toml](Cargo.toml)
- [lib/c-api/Cargo.toml](lib/c-api/Cargo.toml)
- [lib/cli/Cargo.toml](lib/cli/Cargo.toml)
- [lib/cli/src/backend.rs](lib/cli/src/backend.rs)
- [lib/cli/src/commands/run/mod.rs](lib/cli/src/commands/run/mod.rs)
- [lib/cli/src/commands/run/wasi.rs](lib/cli/src/commands/run/wasi.rs)
- [lib/journal/Cargo.toml](lib/journal/Cargo.toml)
- [lib/sys-utils/Cargo.toml](lib/sys-utils/Cargo.toml)
- [lib/virtual-fs/Cargo.toml](lib/virtual-fs/Cargo.toml)
- [lib/virtual-net/Cargo.toml](lib/virtual-net/Cargo.toml)
- [lib/wai-bindgen-wasmer/Cargo.toml](lib/wai-bindgen-wasmer/Cargo.toml)
- [lib/wasi-types/Cargo.toml](lib/wasi-types/Cargo.toml)
- [lib/wasix/Cargo.toml](lib/wasix/Cargo.toml)
- [lib/wasix/src/bin_factory/exec.rs](lib/wasix/src/bin_factory/exec.rs)
- [lib/wasix/src/journal/effector/thread_state.rs](lib/wasix/src/journal/effector/thread_state.rs)
- [lib/wasix/src/lib.rs](lib/wasix/src/lib.rs)
- [lib/wasix/src/os/task/process.rs](lib/wasix/src/os/task/process.rs)
- [lib/wasix/src/os/task/thread.rs](lib/wasix/src/os/task/thread.rs)
- [lib/wasix/src/rewind.rs](lib/wasix/src/rewind.rs)
- [lib/wasix/src/runners/wasi.rs](lib/wasix/src/runners/wasi.rs)
- [lib/wasix/src/runners/wasi_common.rs](lib/wasix/src/runners/wasi_common.rs)
- [lib/wasix/src/runners/wcgi/runner.rs](lib/wasix/src/runners/wcgi/runner.rs)
- [lib/wasix/src/runtime/task_manager/mod.rs](lib/wasix/src/runtime/task_manager/mod.rs)
- [lib/wasix/src/runtime/task_manager/tokio.rs](lib/wasix/src/runtime/task_manager/tokio.rs)
- [lib/wasix/src/state/builder.rs](lib/wasix/src/state/builder.rs)
- [lib/wasix/src/state/env.rs](lib/wasix/src/state/env.rs)
- [lib/wasix/src/state/func_env.rs](lib/wasix/src/state/func_env.rs)
- [lib/wasix/src/syscalls/mod.rs](lib/wasix/src/syscalls/mod.rs)
- [lib/wasix/src/syscalls/wasi/proc_exit.rs](lib/wasix/src/syscalls/wasi/proc_exit.rs)
- [lib/wasix/src/syscalls/wasi/thread_spawn.rs](lib/wasix/src/syscalls/wasi/thread_spawn.rs)
- [lib/wasix/src/syscalls/wasix/mod.rs](lib/wasix/src/syscalls/wasix/mod.rs)
- [lib/wasix/src/syscalls/wasix/proc_exec3.rs](lib/wasix/src/syscalls/wasix/proc_exec3.rs)
- [lib/wasix/src/syscalls/wasix/proc_exit2.rs](lib/wasix/src/syscalls/wasix/proc_exit2.rs)
- [lib/wasix/src/syscalls/wasix/proc_fork.rs](lib/wasix/src/syscalls/wasix/proc_fork.rs)
- [lib/wasix/src/syscalls/wasix/proc_fork_env.rs](lib/wasix/src/syscalls/wasix/proc_fork_env.rs)
- [lib/wasix/src/syscalls/wasix/thread_spawn.rs](lib/wasix/src/syscalls/wasix/thread_spawn.rs)
- [tests/lib/wast/Cargo.toml](tests/lib/wast/Cargo.toml)

</details>



## Purpose and Scope

This document describes Wasmer's implementation of the WebAssembly System Interface (WASI) and its extended specification (WASIX). WASI provides a standard system interface for WebAssembly modules to interact with the host environment, including filesystem operations, networking, process management, and I/O. WASIX extends WASI with additional capabilities such as process forking, threading, and socket operations.

For information about running WASI modules via the CLI, see [5.1 Running WebAssembly Modules](#5.1). For details on the core runtime architecture that executes WASI modules, see [2 Core Architecture](#2).

---

## What is WASI vs WASIX

**WASI** (WebAssembly System Interface) is a standardized system interface for WebAssembly that provides portable access to operating system functionality. The implementation supports multiple WASI versions through version detection in [lib/wasix/src/utils.rs:1-100]().

**WASIX** extends WASI with additional system capabilities:
- Process forking (`proc_fork`, `proc_exec`)
- Threading and synchronization primitives
- Advanced socket operations
- Deep sleep and asyncify support
- Journaling and checkpoint/restore

The codebase detects whether a module uses WASI or WASIX features through module import analysis:

```
is_wasi_module()  -> checks for standard WASI imports
is_wasix_module() -> checks for WASIX-specific imports
```

**Sources:** [lib/wasix/src/lib.rs:95-116](), [lib/wasix/src/utils.rs:1-200]()

---

## Architecture Overview

```mermaid
graph TB
    subgraph "Application Layer"
        WasmModule["WebAssembly Module<br/>with WASI imports"]
    end
    
    subgraph "Environment & Builder"
        WasiEnv["WasiEnv<br/>Runtime environment"]
        WasiEnvBuilder["WasiEnvBuilder<br/>Configuration builder"]
        WasiFunctionEnv["WasiFunctionEnv<br/>Function environment wrapper"]
    end
    
    subgraph "Syscall Layer"
        WasiSyscalls["WASI Syscalls<br/>fd_read, path_open, etc"]
        WasixSyscalls["WASIX Syscalls<br/>proc_fork, thread_spawn, etc"]
        SyscallDispatch["Syscall Dispatch<br/>wasmer:FunctionEnvMut"]
    end
    
    subgraph "State Management"
        WasiState["WasiState<br/>inodes, fs, signals"]
        WasiProcess["WasiProcess<br/>Process state"]
        WasiThread["WasiThread<br/>Thread state"]
    end
    
    subgraph "Virtual Subsystems"
        VirtualFS["virtual-fs<br/>FileSystem trait"]
        VirtualNet["virtual-net<br/>VirtualNetworking"]
        VirtualIO["virtual-mio<br/>Async I/O"]
    end
    
    WasmModule --> WasiFunctionEnv
    WasiFunctionEnv --> WasiEnv
    WasiEnvBuilder --> WasiEnv
    
    WasiEnv --> SyscallDispatch
    SyscallDispatch --> WasiSyscalls
    SyscallDispatch --> WasixSyscalls
    
    WasiEnv --> WasiState
    WasiEnv --> WasiProcess
    WasiEnv --> WasiThread
    
    WasiSyscalls --> VirtualFS
    WasiSyscalls --> VirtualNet
    WasiSyscalls --> VirtualIO
    
    WasixSyscalls --> VirtualFS
    WasixSyscalls --> VirtualNet
```

**Sources:** [lib/wasix/src/state/env.rs:127-220](), [lib/wasix/src/syscalls/mod.rs:1-150]()

---

## Core Environment: WasiEnv and WasiEnvBuilder

### WasiEnv Structure

`WasiEnv` is the central runtime environment for WASI execution. It encapsulates all state needed to execute WASI syscalls:

| Field | Type | Purpose |
|-------|------|---------|
| `state` | `Arc<WasiState>` | Shared state (filesystem, inodes, signals) |
| `process` | `WasiProcess` | Process-level state and metadata |
| `thread` | `WasiThread` | Thread-level state and execution context |
| `runtime` | `Arc<dyn Runtime>` | Runtime implementation (task manager, networking, etc) |
| `bin_factory` | `BinFactory` | Binary package resolution and loading |
| `capabilities` | `Capabilities` | Security capabilities and permissions |
| `control_plane` | `WasiControlPlane` | Process/thread lifecycle management |

**Sources:** [lib/wasix/src/state/env.rs:128-188]()

### WasiEnvBuilder

`WasiEnvBuilder` provides a fluent API for configuring a WASI environment before instantiation:

```mermaid
graph LR
    Builder["WasiEnvBuilder::new()"]
    
    Builder --> Args["args()"]
    Builder --> Envs["envs()"]
    Builder --> Preopen["preopen_dir()"]
    Builder --> MapDir["map_dir()"]
    Builder --> Stdin["stdin()"]
    Builder --> Stdout["stdout()"]
    Builder --> Runtime["runtime()"]
    Builder --> Caps["capabilities()"]
    
    Args --> BuildInit["build_init()"]
    Envs --> BuildInit
    Preopen --> BuildInit
    MapDir --> BuildInit
    Stdin --> BuildInit
    Stdout --> BuildInit
    Runtime --> BuildInit
    Caps --> BuildInit
    
    BuildInit --> WasiEnvInit["WasiEnvInit"]
    WasiEnvInit --> Instantiate["instantiate()"]
    Instantiate --> WasiEnv["WasiEnv"]
```

Key builder methods:

- **`args()`** - Set command-line arguments
- **`env()`/`envs()`** - Set environment variables
- **`preopen_dir()`** - Pre-open host directories
- **`map_dir()`** - Map host paths to guest paths
- **`sandbox_fs()`** - Set custom filesystem root
- **`stdin()`/`stdout()`/`stderr()`** - Override standard I/O
- **`runtime()`** - Set runtime implementation
- **`capabilities_mut()`** - Configure security capabilities
- **`uses()`** - Add WEBC package dependencies

**Sources:** [lib/wasix/src/state/builder.rs:47-103](), [lib/wasix/src/state/builder.rs:119-450]()

### Initialization Flow

```mermaid
sequenceDiagram
    participant User
    participant Builder as WasiEnvBuilder
    participant Init as WasiEnvInit
    participant Env as WasiEnv
    participant CP as WasiControlPlane
    
    User->>Builder: new(program_name)
    User->>Builder: args(), env(), map_dir()
    User->>Builder: build_init()
    Builder->>Init: Create WasiEnvInit
    
    User->>Init: instantiate(module, store)
    Init->>CP: new_process(module_hash)
    CP-->>Init: WasiProcess
    Init->>CP: new_thread()
    CP-->>Init: WasiThreadHandle
    Init->>Env: WasiEnv::from_init()
    
    Env->>Env: Initialize filesystem
    Env->>Env: Create stdin/stdout/stderr
    Env->>Env: Mount preopened directories
    
    Env-->>User: WasiFunctionEnv
```

**Sources:** [lib/wasix/src/state/builder.rs:451-650](), [lib/wasix/src/state/env.rs:371-445]()

---

## Syscall Implementation

### Syscall Organization

Wasmer organizes syscalls into two main categories:

```mermaid
graph TB
    subgraph "lib/wasix/src/syscalls"
        ModSyscalls["mod.rs<br/>Common utilities"]
        
        subgraph "wasi/"
            WasiMod["mod.rs"]
            FdRead["fd_read.rs"]
            FdWrite["fd_write.rs"]
            PathOpen["path_open.rs"]
            PollOneoff["poll_oneoff.rs"]
        end
        
        subgraph "wasix/"
            WasixMod["mod.rs"]
            ProcFork["proc_fork.rs"]
            ProcExec["proc_exec3.rs"]
            ThreadSpawn["thread_spawn.rs"]
            EpollCreate["epoll_create.rs"]
            SocketConnect["sock_connect.rs"]
        end
    end
    
    ModSyscalls --> WasiMod
    ModSyscalls --> WasixMod
    
    WasiMod --> FdRead
    WasiMod --> FdWrite
    WasiMod --> PathOpen
    WasiMod --> PollOneoff
    
    WasixMod --> ProcFork
    WasixMod --> ProcExec
    WasixMod --> ThreadSpawn
    WasixMod --> EpollCreate
    WasixMod --> SocketConnect
```

**Sources:** [lib/wasix/src/syscalls/mod.rs:1-50](), [lib/wasix/src/syscalls/wasi/mod.rs:1-100](), [lib/wasix/src/syscalls/wasix/mod.rs:1-100]()

### Syscall Dispatch Mechanism

All WASI/WASIX syscalls follow a common pattern using `FunctionEnvMut`:

```
pub fn syscall_name<M: MemorySize>(
    mut ctx: FunctionEnvMut<'_, WasiEnv>,
    arg1: WasmPtr<Type, M>,
    arg2: u32,
    ...
) -> Result<Errno, WasiError>
```

The `FunctionEnvMut<WasiEnv>` provides:
- Access to `WasiEnv` state via `ctx.data()`
- Memory access via `ctx.data().memory_view(&ctx)`
- Store manipulation via `ctx.as_store_mut()`

**Sources:** [lib/wasix/src/syscalls/mod.rs:80-150]()

### Key WASI Syscalls

| Syscall | File | Purpose |
|---------|------|---------|
| `fd_read` | [wasi/fd_read.rs]() | Read from file descriptor |
| `fd_write` | [wasi/fd_write.rs]() | Write to file descriptor |
| `path_open` | [wasi/path_open.rs]() | Open file or directory |
| `poll_oneoff` | [wasi/poll_oneoff.rs]() | Poll multiple events |
| `fd_prestat_get` | [wasi/fd_prestat_get.rs]() | Get preopened directory info |
| `clock_time_get` | [wasi/clock_time_get.rs]() | Get current time |

**Sources:** [lib/wasix/src/syscalls/wasi/mod.rs:1-150]()

### Key WASIX Extensions

| Syscall | File | Purpose |
|---------|------|---------|
| `proc_fork` | [wasix/proc_fork.rs]() | Fork current process |
| `proc_exec3` | [wasix/proc_exec3.rs]() | Execute new program |
| `thread_spawn` | [wasix/thread_spawn.rs]() | Spawn new thread |
| `epoll_create` | [wasix/epoll_create.rs]() | Create epoll instance |
| `sock_connect` | [wasix/sock_connect.rs]() | Connect socket |
| `sock_listen` | [wasix/sock_listen.rs]() | Listen on socket |

**Sources:** [lib/wasix/src/syscalls/wasix/mod.rs:1-100]()

### Memory Access Patterns

WASI syscalls use typed pointers for memory safety:

```
WasmPtr<T, M>::new(offset)                 // Create pointer
  .read(&memory_view)                       // Read from memory
  .map_err(mem_error_to_wasi)?              // Convert errors

WasmSlice<T, M>::new(ptr, len)             // Create slice
  .access(&memory_view)                     // Access slice
  .map_err(mem_error_to_wasi)?
```

Common helper functions:
- `read_bytes()` - Read from guest memory to buffer
- `write_bytes()` - Write from buffer to guest memory
- `copy_from_slice()` - Copy slice data

**Sources:** [lib/wasix/src/syscalls/mod.rs:156-241]()

---

## Virtual Subsystems

### Virtual Filesystem (virtual-fs)

The virtual filesystem provides a platform-independent filesystem abstraction:

```mermaid
graph TB
    subgraph "FileSystem Trait"
        FS["FileSystem trait<br/>read_dir, create_dir, open_file"]
    end
    
    subgraph "Implementations"
        HostFS["PassthruFileSystem<br/>Host filesystem access"]
        MemFS["MemoryFileSystem<br/>In-memory filesystem"]
        TmpFS["TmpFileSystem<br/>Temporary storage"]
        WebCFS["WebCFileSystem<br/>WEBC archive access"]
        UnionFS["UnionFileSystem<br/>Layered filesystems"]
        OverlayFS["OverlayFileSystem<br/>Copy-on-write"]
        RootFS["RootFileSystemBuilder<br/>Virtual root"]
    end
    
    subgraph "File Operations"
        VirtualFile["VirtualFile trait<br/>read, write, seek, flush"]
    end
    
    subgraph "WASI Integration"
        WasiFs["WasiFs<br/>WASI filesystem state"]
        WasiInodes["WasiInodes<br/>Inode management"]
        Fd["Fd<br/>File descriptor"]
    end
    
    FS --> HostFS
    FS --> MemFS
    FS --> TmpFS
    FS --> WebCFS
    FS --> UnionFS
    FS --> OverlayFS
    FS --> RootFS
    
    VirtualFile --> Fd
    
    WasiFs --> WasiInodes
    WasiFs --> FS
    WasiInodes --> Fd
```

**Key types:**

- **`FileSystem` trait** - Core filesystem operations [lib/virtual-fs/src/lib.rs:1-200]()
- **`VirtualFile` trait** - File I/O operations [lib/virtual-fs/src/lib.rs:200-400]()
- **`WasiFs`** - WASI-specific filesystem state [lib/wasix/src/fs/mod.rs:1-100]()
- **`WasiInodes`** - Inode tracking and management [lib/wasix/src/fs/inode_guard.rs:1-100]()
- **`Fd`** - File descriptor wrapper [lib/wasix/src/fs/fd.rs:1-100]()

**Sources:** [lib/virtual-fs/Cargo.toml:1-60](), [lib/wasix/src/fs/mod.rs:1-200]()

### Virtual Networking (virtual-net)

Virtual networking provides platform-independent network operations:

```mermaid
graph TB
    subgraph "Core Abstractions"
        VNet["VirtualNetworking trait<br/>bridge, connect, listen"]
    end
    
    subgraph "Socket Types"
        VSocket["VirtualSocket<br/>Abstract socket"]
        VTcpSocket["VirtualTcpSocket<br/>TCP operations"]
        VUdpSocket["VirtualUdpSocket<br/>UDP operations"]
        VIcmpSocket["VirtualIcmpSocket<br/>ICMP operations"]
        VRawSocket["VirtualRawSocket<br/>Raw socket access"]
    end
    
    subgraph "Implementations"
        HostNet["LocalNetworking<br/>Native OS sockets"]
        SmolTCP["SmolTcpNetwork<br/>Userspace TCP/IP stack"]
        RemoteNet["RemoteNetworking<br/>Tunneled over WebSocket"]
    end
    
    subgraph "WASI Integration"
        InodeSocket["InodeSocket<br/>Socket inode"]
        InodeSocketKind["InodeSocketKind<br/>TCP, UDP, ICMP, Raw"]
    end
    
    VNet --> HostNet
    VNet --> SmolTCP
    VNet --> RemoteNet
    
    VSocket --> VTcpSocket
    VSocket --> VUdpSocket
    VSocket --> VIcmpSocket
    VSocket --> VRawSocket
    
    VNet --> VSocket
    
    InodeSocket --> InodeSocketKind
    InodeSocketKind --> VSocket
```

**Key components:**

- **`VirtualNetworking` trait** - Network operations interface [lib/virtual-net/src/lib.rs:1-200]()
- **Socket types** - `VirtualTcpSocket`, `VirtualUdpSocket`, etc [lib/virtual-net/src/socket.rs:1-300]()
- **`LocalNetworking`** - Host network implementation [lib/virtual-net/src/host.rs:1-500]()
- **`SmolTcpNetwork`** - Userspace TCP/IP stack using smoltcp [lib/virtual-net/src/smoltcp.rs:1-1000]()

**Sources:** [lib/virtual-net/Cargo.toml:1-85](), [lib/wasix/src/net/socket.rs:1-200]()

### Virtual I/O (virtual-mio)

Asynchronous I/O abstraction layer for file and network operations. Provides tokio-compatible async traits.

**Sources:** [lib/virtual-io/Cargo.toml:1-50]()

---

## Process and Thread Management

### Process Model

```mermaid
graph TB
    subgraph "Control Plane"
        CP["WasiControlPlane<br/>Process registry"]
        CPInner["ControlPlaneInner<br/>processes: HashMap"]
    end
    
    subgraph "Process"
        Process["WasiProcess<br/>Process state"]
        PID["WasiProcessId<br/>Unique process ID"]
        ProcessInner["WasiProcessInner<br/>threads, signals, children"]
    end
    
    subgraph "Thread"
        Thread["WasiThread<br/>Thread state"]
        TID["WasiThreadId<br/>Unique thread ID"]
        ThreadHandle["WasiThreadHandle<br/>Join handle"]
    end
    
    subgraph "Memory Layout"
        MemLayout["WasiMemoryLayout<br/>stack_upper, stack_lower"]
        StackSnapshot["StackSnapshot<br/>Rewind state"]
    end
    
    CP --> CPInner
    CPInner --> Process
    
    Process --> PID
    Process --> ProcessInner
    ProcessInner --> Thread
    
    Thread --> TID
    Thread --> ThreadHandle
    Thread --> MemLayout
    
    MemLayout --> StackSnapshot
```

### WasiProcess

`WasiProcess` represents a running WASI process:

| Field | Type | Purpose |
|-------|------|---------|
| `pid` | `WasiProcessId` | Unique process identifier |
| `module_hash` | `ModuleHash` | Hash of the loaded module |
| `compute` | `WasiProcessCheckpoint` | Process checkpoint/restore state |
| `inner` | `Arc<Mutex<WasiProcessInner>>` | Shared process state |

**Inner state includes:**
- Thread registry
- Signal handlers
- Child processes
- Exit code
- Snapshot triggers (for journaling)

**Sources:** [lib/wasix/src/os/task/process.rs:1-100](), [lib/wasix/src/os/task/process.rs:200-400]()

### WasiThread

`WasiThread` represents a thread within a WASI process:

| Field | Type | Purpose |
|-------|------|---------|
| `tid` | `WasiThreadId` | Unique thread identifier |
| `pid` | `WasiProcessId` | Parent process ID |
| `layout` | `WasiMemoryLayout` | Thread stack layout |
| `status` | `Arc<Mutex<TaskStatus>>` | Thread execution status |

**Sources:** [lib/wasix/src/os/task/thread.rs:1-200]()

### Fork Implementation

`proc_fork` creates a new process by duplicating the current one:

```mermaid
sequenceDiagram
    participant Parent as Parent Process
    participant Fork as proc_fork()
    participant CP as WasiControlPlane
    participant Child as Child Process
    participant Store as StoreSnapshot
    
    Parent->>Fork: Call proc_fork()
    Fork->>Store: capture_store_snapshot()
    Store-->>Fork: Store state
    
    Fork->>CP: new_process()
    CP-->>Fork: New WasiProcess
    
    Fork->>Parent: Fork WasiEnv state
    Fork->>Child: Create child WasiEnv
    
    Fork->>Store: restore_store_snapshot()
    Store-->>Child: Restored state
    
    Fork-->>Parent: Return child PID
    Fork-->>Child: Return 0
```

Key steps in [lib/wasix/src/syscalls/wasix/proc_fork.rs:1-300]():
1. Capture current store state (memory, globals)
2. Create new process via control plane
3. Fork `WasiEnv` and `WasiState`
4. Restore store state in child
5. Return appropriate values to parent/child

**Sources:** [lib/wasix/src/syscalls/wasix/proc_fork.rs:1-300]()

### Thread Spawning

`thread_spawn` creates a new thread sharing the same memory:

```mermaid
sequenceDiagram
    participant Main as Main Thread
    participant Spawn as thread_spawn()
    participant TM as TaskManager
    participant New as New Thread
    
    Main->>Spawn: thread_spawn(start_ptr)
    Spawn->>Spawn: Read ThreadStart struct
    
    Spawn->>Main: Create WasiThreadHandle
    Spawn->>New: Clone WasiEnv
    
    Spawn->>TM: task_wasm()
    TM->>New: Spawn thread task
    
    New->>New: Call start function
    
    Spawn-->>Main: Return thread ID
```

**Sources:** [lib/wasix/src/syscalls/wasix/thread_spawn.rs:1-300]()

---

## Journaling and State Snapshots

### Journal System Architecture

```mermaid
graph TB
    subgraph "Journal Traits"
        DynJournal["DynJournal<br/>Read + Write journal"]
        DynReadableJournal["DynReadableJournal<br/>Read-only journal"]
        JournalEffector["JournalEffector<br/>Apply journal events"]
    end
    
    subgraph "Journal Implementations"
        LogFile["LogFileJournal<br/>Append-only log"]
        Compacting["CompactingLogFileJournal<br/>Auto-compacting log"]
    end
    
    subgraph "Journal Events"
        Events["JournalEntry<br/>Syscall events"]
        InitModule["InitModuleV1"]
        ProcessExit["ProcessExitV1"]
        MemoryGrow["MemoryGrowV1"]
        FdWrite["FileDescriptorWriteV1"]
        Snapshot["SnapshotV1"]
    end
    
    subgraph "Snapshot Triggers"
        Triggers["SnapshotTrigger enum"]
        FirstListen["FirstListen"]
        FirstStdin["FirstStdin"]
        Periodic["PeriodicInterval"]
        Idle["Idle"]
        Explicit["Explicit"]
    end
    
    DynJournal --> LogFile
    DynJournal --> Compacting
    DynReadableJournal --> LogFile
    
    LogFile --> Events
    Events --> InitModule
    Events --> ProcessExit
    Events --> MemoryGrow
    Events --> FdWrite
    Events --> Snapshot
    
    Triggers --> FirstListen
    Triggers --> FirstStdin
    Triggers --> Periodic
    Triggers --> Idle
    Triggers --> Explicit
```

### Journal Integration

Journals are integrated into `WasiEnv` through builder configuration:

```rust
WasiEnv::builder("app")
    .add_read_only_journal(journal)     // Replay events
    .add_writable_journal(journal)      // Record events
    .add_snapshot_trigger(SnapshotTrigger::FirstListen)
    .with_snapshot_interval(Duration::from_secs(60))
```

**Sources:** [lib/wasix/src/state/builder.rs:84-98](), [lib/journal/src/lib.rs:1-200]()

### Snapshot Process

When a snapshot is triggered:

```mermaid
sequenceDiagram
    participant Syscall
    participant Trigger as Snapshot Trigger
    participant Journal as DynJournal
    participant State as WasiEnv
    participant Store as StoreSnapshot
    
    Syscall->>Trigger: Check trigger condition
    Trigger->>Journal: should_snapshot()?
    Journal-->>Trigger: true
    
    Trigger->>Store: capture_store_snapshot()
    Store->>Store: Capture memory
    Store->>Store: Capture globals
    Store-->>Trigger: Snapshot data
    
    Trigger->>State: Capture process state
    State-->>Trigger: Thread state, FDs, etc
    
    Trigger->>Journal: write_snapshot()
    Journal-->>Trigger: Complete
```

**Sources:** [lib/wasix/src/syscalls/journal/snapshot.rs:1-300](), [lib/journal/src/concrete/log_file.rs:1-500]()

### Checkpoint and Restore

Checkpointing saves the entire process state for later restoration:

| Component | What's Saved |
|-----------|-------------|
| Memory | All linear memory contents |
| Globals | All global variable values |
| File Descriptors | Open FDs and their states |
| Threads | Thread stacks and local state |
| Sockets | Socket states and buffers |
| Signals | Signal handlers and pending signals |

**Restore process:**
1. Load journal entries
2. Replay events in order
3. Restore memory and globals
4. Reconstruct file descriptors
5. Resume from checkpoint

**Sources:** [lib/wasix/src/syscalls/journal/mod.rs:1-200](), [lib/wasix/src/os/task/process.rs:400-800]()

---

## WASI Runners

Runners execute WASI modules in different contexts:

```mermaid
graph TB
    subgraph "Runner Types"
        WasiRunner["WasiRunner<br/>Standard WASI execution"]
        WcgiRunner["WcgiRunner<br/>CGI-style HTTP handler"]
        DcgiRunner["DcgiRunner<br/>Distributed CGI with checkpoints"]
        DProxyRunner["DProxyRunner<br/>HTTP proxy mode"]
    end
    
    subgraph "Common Options"
        CommonOpts["CommonWasiOptions<br/>args, env, mounts, capabilities"]
    end
    
    subgraph "Runtime Integration"
        Runtime["Arc dyn Runtime"]
        TaskManager["TaskManager"]
        PackageLoader["PackageLoader"]
    end
    
    WasiRunner --> CommonOpts
    WcgiRunner --> CommonOpts
    DcgiRunner --> CommonOpts
    DProxyRunner --> CommonOpts
    
    WasiRunner --> Runtime
    WcgiRunner --> Runtime
    DcgiRunner --> Runtime
    DProxyRunner --> Runtime
    
    Runtime --> TaskManager
    Runtime --> PackageLoader
```

### WasiRunner

Standard WASI execution for command-line programs:

```rust
let runner = WasiRunner::new()
    .with_args(["arg1", "arg2"])
    .with_env("KEY", "VALUE")
    .with_mapped_directories([("/host/path", "/guest/path")])
    .with_capabilities(capabilities);

runner.run_command("command", pkg, runtime)?;
```

**Sources:** [lib/wasix/src/runners/wasi.rs:23-100]()

### WCGI Runner

Web CGI runner for HTTP request handling:

```mermaid
sequenceDiagram
    participant HTTP as HTTP Server
    participant WCGI as WcgiRunner
    participant Instance as WASM Instance
    participant Stdio as stdin/stdout
    
    HTTP->>WCGI: Incoming request
    WCGI->>Instance: Prepare environment
    WCGI->>Stdio: Write CGI env + request
    
    WCGI->>Instance: Execute _start()
    Instance->>Stdio: Read request from stdin
    Instance->>Stdio: Write response to stdout
    
    Stdio-->>WCGI: Capture output
    WCGI-->>HTTP: Return HTTP response
```

**Key features:**
- HTTP request → stdin
- HTTP response ← stdout
- CGI environment variables
- Request/response streaming

**Sources:** [lib/wasix/src/runners/wcgi/mod.rs:1-300]()

### DCGI and DProxy Runners

Advanced runners with checkpoint/restore capabilities:

- **DCGI** - Distributed CGI with state snapshots between requests
- **DProxy** - HTTP proxy with persistent connections and state

**Sources:** [lib/wasix/src/runners/dcgi.rs:1-200](), [lib/wasix/src/runners/dproxy.rs:1-200]()

---

## CLI Integration

The `wasmer run` command integrates WASI through `Wasi` options:

```mermaid
graph LR
    CLI["wasmer run"]
    WasiOpts["Wasi struct<br/>CLI options"]
    PrepareRuntime["prepare_runtime()"]
    PrepareEnv["prepare()"]
    Builder["WasiEnvBuilder"]
    Execute["execute_wasi_module()"]
    
    CLI --> WasiOpts
    WasiOpts --> PrepareRuntime
    WasiOpts --> PrepareEnv
    PrepareEnv --> Builder
    Builder --> Execute
```

**Key options:**
- `--volume HOST:GUEST` - Mount directories
- `--env KEY=VALUE` - Set environment variables
- `--net` - Enable networking
- `--enable-threads` - Enable threading
- `--journal FILE` - Enable journaling
- `--snapshot-on TRIGGER` - Configure snapshots

**Sources:** [lib/cli/src/commands/run/wasi.rs:61-250](), [lib/cli/src/commands/run/mod.rs:1-200]()

---

## Error Handling

### WasiError

```rust
pub enum WasiError {
    Exit(ExitCode),              // Normal exit
    ThreadExit,                  // Thread exit
    DeepSleep(DeepSleepWork),   // Asyncify unwind
    UnknownWasiVersion,          // Version detection failed
    DlSymbolResolutionFailed(String),  // Dynamic linking error
}
```

**Sources:** [lib/wasix/src/lib.rs:122-133]()

### SpawnError

Errors during process/thread spawning:

```rust
pub enum SpawnError {
    CompileError { module_hash, error },
    InvalidABI,
    BinaryNotFound { binary },
    MissingEntrypoint { package_id },
    FileSystemError(ExtendedFsError),
    // ... more variants
}
```

**Sources:** [lib/wasix/src/lib.rs:139-207]()

---

## Type System

The WASI type system is defined in `wasmer-wasix-types`:

| Crate | Purpose |
|-------|---------|
| `wasmer-wasix-types` | WASI and WASIX type definitions |
| `wai-bindgen-wasmer` | WAI bindings for Wasmer |

**Key types:**
- `Errno` - Error codes
- `Fd` - File descriptor type
- `Filestat` - File metadata
- `Subscription` - Event subscription
- `Signal` - POSIX signals

**Sources:** [lib/wasi-types/Cargo.toml:1-46](), [lib/wai-bindgen-wasmer/Cargo.toml:1-47]()

---

## Deep Sleep and Asyncify

WASIX supports "deep sleep" for efficient async I/O using asyncify:

```mermaid
graph TB
    Syscall["Blocking syscall<br/>e.g., fd_read"]
    Check{"Can deep sleep?"}
    Asyncify["asyncify_start_unwind()"]
    Yield["Yield to host"]
    Complete["I/O completes"]
    Rewind["asyncify_start_rewind()"]
    Resume["Resume execution"]
    
    Syscall --> Check
    Check -->|Yes| Asyncify
    Check -->|No| Block["Block thread"]
    
    Asyncify --> Yield
    Yield --> Complete
    Complete --> Rewind
    Rewind --> Resume
```

**Requirements:**
- Module compiled with asyncify support
- `enable_deep_sleep` capability enabled
- Asyncify functions exported: `asyncify_start_unwind`, `asyncify_start_rewind`, `asyncify_get_state`

**Sources:** [lib/wasix/src/state/env.rs:327-363](), [lib/wasix/src/syscalls/mod.rs:300-500]()

---

