<!-- source: DeepWiki mcp.deepwiki.com · repo shadow/shadow · page 3 System Call Interception · fetched 2026-11-19 -->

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

