<!-- source: DeepWiki mcp.deepwiki.com · repo ziglang/zig · extra page Threading and Concurrency · fetched 2026-11-17 -->

# Threading and Concurrency

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lib/std/Thread.zig](lib/std/Thread.zig)
- [lib/std/Thread/Futex.zig](lib/std/Thread/Futex.zig)
- [lib/std/c.zig](lib/std/c.zig)
- [lib/std/c/darwin.zig](lib/std/c/darwin.zig)
- [lib/std/c/dragonfly.zig](lib/std/c/dragonfly.zig)
- [lib/std/c/freebsd.zig](lib/std/c/freebsd.zig)
- [lib/std/c/haiku.zig](lib/std/c/haiku.zig)
- [lib/std/c/netbsd.zig](lib/std/c/netbsd.zig)
- [lib/std/c/openbsd.zig](lib/std/c/openbsd.zig)
- [lib/std/os/linux.zig](lib/std/os/linux.zig)
- [lib/std/os/linux/IoUring.zig](lib/std/os/linux/IoUring.zig)
- [lib/std/os/linux/io_uring_sqe.zig](lib/std/os/linux/io_uring_sqe.zig)
- [lib/std/os/linux/test.zig](lib/std/os/linux/test.zig)
- [lib/std/os/plan9.zig](lib/std/os/plan9.zig)
- [lib/std/os/plan9/x86_64.zig](lib/std/os/plan9/x86_64.zig)

</details>



This document describes the threading and concurrency primitives provided by the Zig standard library. It covers the `std.Thread` API for managing kernel threads, synchronization primitives (Mutex, Semaphore, Condition, RwLock, etc.), and the underlying Futex mechanism that enables efficient cross-thread coordination.

For information about async I/O and event-driven concurrency, see the I/O system documentation. For memory allocation in multi-threaded contexts, see [Memory Management](#4.1).

## Architecture Overview

The threading system is organized in distinct layers, with platform-specific implementations selected at compile time based on the target OS and available features.

```mermaid
graph TB
    subgraph "User-Facing API"
        Thread["std.Thread<br/>spawn, join, detach<br/>setName, getCurrentId"]
        ResetEvent["ResetEvent<br/>set, reset, wait<br/>isSet, timedWait"]
    end
    
    subgraph "Synchronization Primitives"
        Mutex["Thread.Mutex<br/>lock, unlock, tryLock"]
        Semaphore["Thread.Semaphore<br/>wait, post"]
        Condition["Thread.Condition<br/>wait, signal, broadcast"]
        RwLock["Thread.RwLock<br/>lockShared, lockExclusive"]
        Pool["Thread.Pool<br/>worker thread management"]
        WaitGroup["Thread.WaitGroup<br/>start, finish, wait"]
    end
    
    subgraph "Futex Layer"
        Futex["Thread.Futex<br/>wait, timedWait, wake"]
        Deadline["Futex.Deadline<br/>timeout tracking"]
    end
    
    subgraph "Platform Implementations"
        Windows["WindowsImpl<br/>WaitOnAddress"]
        Darwin["DarwinImpl<br/>ulock_wait"]
        Linux["LinuxImpl<br/>futex syscall"]
        BSD["FreebsdImpl/OpenbsdImpl<br/>_umtx_op/futex"]
        Posix["PosixImpl<br/>pthread_cond_t"]
    end
    
    Thread --> Mutex
    Thread --> Semaphore
    Thread --> Condition
    Thread --> RwLock
    Thread --> Pool
    Thread --> WaitGroup
    
    ResetEvent --> Futex
    Mutex --> Futex
    Semaphore --> Futex
    Condition --> Futex
    RwLock --> Futex
    WaitGroup --> Futex
    
    Futex --> Windows
    Futex --> Darwin
    Futex --> Linux
    Futex --> BSD
    Futex --> Posix
    
    Futex --> Deadline
    
    style Futex fill:#f9f9f9,stroke:#333,stroke-width:3px
    style Thread fill:#f9f9f9,stroke:#333,stroke-width:2px
```

**Sources:** [lib/std/Thread.zig:1-23](), [lib/std/Thread/Futex.zig:1-88]()

The system uses compile-time dispatch to select the appropriate implementation. The `use_pthreads` constant determines whether pthread APIs are used, which is true when not on Windows or WASI and when linking libc.

| Component | Purpose |
|-----------|---------|
| `std.Thread` | Thread lifecycle management, CPU affinity, thread naming |
| `ResetEvent` | Logical boolean with blocking wait capability |
| Synchronization Primitives | Higher-level constructs for mutual exclusion and coordination |
| `Futex` | Low-level blocking/unblocking based on memory addresses |
| Platform Implementations | OS-specific syscalls and APIs |

**Sources:** [lib/std/Thread.zig:16-23](), [lib/std/Thread.zig:143-153]()

## Thread Lifecycle

### Thread Creation and Configuration

Thread spawning is controlled through `SpawnConfig`, which specifies stack size and memory allocation strategy.

```mermaid
graph LR
    subgraph "Spawn Configuration"
        Config["SpawnConfig<br/>stack_size<br/>allocator"]
    end
    
    subgraph "Spawn Process"
        Spawn["Thread.spawn"]
        ImplSpawn["Impl.spawn<br/>(platform-specific)"]
        Allocate["Allocate Stack"]
        CreateThread["Create OS Thread"]
    end
    
    subgraph "Thread State"
        Running["Running Thread<br/>impl: Impl"]
        Handle["Thread Handle<br/>fd/pthread_t/HANDLE"]
    end
    
    subgraph "Completion"
        Join["Thread.join<br/>wait + cleanup"]
        Detach["Thread.detach<br/>auto cleanup"]
    end
    
    Config --> Spawn
    Spawn --> ImplSpawn
    ImplSpawn --> Allocate
    Allocate --> CreateThread
    CreateThread --> Running
    Running --> Handle
    
    Running --> Join
    Running --> Detach
    
    Join --> CleanupJoin["Free Resources"]
    Detach --> CleanupDetach["Mark Auto-Cleanup"]
```

**Sources:** [lib/std/Thread.zig:440-494](), [lib/std/Thread.zig:505-515]()

The `spawn()` function accepts a comptime function pointer and arguments tuple, returning a `Thread` handle. The actual spawning mechanism varies by platform:

| Platform | Implementation | Mechanism |
|----------|---------------|-----------|
| Windows | `WindowsThreadImpl` | `CreateThread` API |
| POSIX (with libc) | `PosixThreadImpl` | `pthread_create` |
| Linux (no libc) | `LinuxThreadImpl` | `clone` syscall |
| WASI | `WasiThreadImpl` | WASI thread API |

**Sources:** [lib/std/Thread.zig:144-153](), [lib/std/os/linux.zig:74-93]()

### Thread Naming

Thread names can be set and retrieved for debugging purposes. The maximum name length varies by platform and is defined by `max_name_len`.

```mermaid
graph TB
    SetName["Thread.setName(name)"]
    GetName["Thread.getName(buffer)"]
    
    subgraph "Platform Checks"
        CheckLen["Check name.len <= max_name_len"]
        AddTerm["Add null terminator"]
    end
    
    subgraph "Platform Dispatch"
        Linux["Linux: prctl(PR_SET_NAME)<br/>or pthread_setname_np"]
        Windows["Windows: NtSetInformationThread"]
        Darwin["Darwin: pthread_setname_np<br/>(current thread only)"]
        BSD["BSD: pthread_setname_np variants"]
    end
    
    SetName --> CheckLen
    CheckLen --> AddTerm
    AddTerm --> Linux
    AddTerm --> Windows
    AddTerm --> Darwin
    AddTerm --> BSD
    
    GetName --> LinuxGet["Linux: prctl(PR_GET_NAME)<br/>or /proc/.../comm"]
    GetName --> WindowsGet["Windows: NtQueryInformationThread"]
    GetName --> DarwinGet["Darwin: pthread_getname_np"]
    GetName --> BSDGet["BSD: pthread_getname_np variants"]
```

**Sources:** [lib/std/Thread.zig:157-289](), [lib/std/Thread.zig:291-402]()

The `max_name_len` constant specifies platform-specific limits:

| Platform | Max Length |
|----------|-----------|
| Linux | 15 |
| Windows | 31 |
| Darwin (macOS/iOS) | 63 |
| NetBSD | 31 |
| FreeBSD | 15 |
| OpenBSD | 23 |
| DragonflyBSD | 1023 |
| SerenityOS | 63 |

**Sources:** [lib/std/Thread.zig:157-169]()

### Thread Identification

Each thread has a platform-specific ID type that uniquely identifies it within a process.

| Platform | ID Type | Retrieval Function |
|----------|---------|-------------------|
| Linux, BSD, Haiku, WASI, SerenityOS | `u32` | `getCurrentId()` |
| Darwin (macOS/iOS) | `u64` | `pthread_threadid_np` |
| Windows | `DWORD` | `GetCurrentThreadId` |

**Sources:** [lib/std/Thread.zig:405-424]()

### CPU Count Detection

The `getCpuCount()` function returns the number of logical CPU cores available to the process. This is useful for sizing thread pools and determining parallelism limits.

**Sources:** [lib/std/Thread.zig:426-438]()

## Synchronization Primitives

All synchronization primitives are built on top of the Futex abstraction, providing platform-independent APIs with efficient implementations.

### Primitive Relationships

```mermaid
graph TB
    subgraph "Public API"
        Mutex["Thread.Mutex<br/>state: u32"]
        Semaphore["Thread.Semaphore<br/>permits: u32"]
        Condition["Thread.Condition<br/>state: u32"]
        RwLock["Thread.RwLock<br/>state: u32"]
        WaitGroup["Thread.WaitGroup<br/>counter: u32"]
    end
    
    subgraph "Implementation"
        MutexLock["Mutex.lock<br/>atomic CAS + Futex.wait"]
        SemaphoreWait["Semaphore.wait<br/>decrement + Futex.wait"]
        ConditionWait["Condition.wait<br/>release lock + Futex.wait"]
        RwLockLockShared["RwLock.lockShared<br/>increment readers + Futex.wait"]
        WaitGroupWait["WaitGroup.wait<br/>poll counter + Futex.wait"]
    end
    
    subgraph "Futex Operations"
        FutexWait["Futex.wait(ptr, expect)"]
        FutexWake["Futex.wake(ptr, count)"]
    end
    
    Mutex --> MutexLock
    Semaphore --> SemaphoreWait
    Condition --> ConditionWait
    RwLock --> RwLockLockShared
    WaitGroup --> WaitGroupWait
    
    MutexLock --> FutexWait
    SemaphoreWait --> FutexWait
    ConditionWait --> FutexWait
    RwLockLockShared --> FutexWait
    WaitGroupWait --> FutexWait
    
    MutexLock --> FutexWake
    SemaphoreWait --> FutexWake
    ConditionWait --> FutexWake
    RwLockLockShared --> FutexWake
    WaitGroupWait --> FutexWake
```

**Sources:** [lib/std/Thread.zig:16-22]()

### Mutex

The `Mutex` provides mutual exclusion via a simple locked/unlocked state represented as a `u32` atomic value.

**Sources:** [lib/std/Thread.zig:17]()

### Semaphore

The `Semaphore` implements counting semaphores, allowing a specified number of threads to hold permits simultaneously.

**Sources:** [lib/std/Thread.zig:18]()

### Condition Variable

The `Condition` primitive enables threads to wait for arbitrary conditions to become true while holding a mutex.

**Sources:** [lib/std/Thread.zig:19]()

### Reader-Writer Lock

The `RwLock` allows multiple concurrent readers or a single exclusive writer, optimizing for read-heavy workloads.

**Sources:** [lib/std/Thread.zig:20]()

### Thread Pool

The `Pool` manages a collection of worker threads that execute tasks from a queue.

**Sources:** [lib/std/Thread.zig:21]()

### Wait Group

The `WaitGroup` tracks a counter of active operations, blocking until all operations complete.

**Sources:** [lib/std/Thread.zig:22]()

## ResetEvent

`ResetEvent` is a statically-initializable primitive providing a logical boolean that threads can wait on. It occupies exactly 4 bytes and supports efficient blocking and waking.

```mermaid
stateDiagram-v2
    [*] --> unset
    unset --> waiting: wait() called,<br/>CAS to waiting
    waiting --> is_set: set() called
    unset --> is_set: set() called
    is_set --> unset: reset() called
    
    waiting --> waiting: Futex.wait blocks thread
    is_set --> is_set: subsequent set() is no-op
```

**Sources:** [lib/std/Thread.zig:26-141]()

The state transitions use atomic operations:

| Operation | Atomic Behavior |
|-----------|----------------|
| `isSet()` | Load with acquire ordering |
| `wait()` | CAS `unset` → `waiting`, then `Futex.wait` |
| `timedWait()` | Same as `wait()` but with timeout |
| `set()` | Exchange to `is_set` with release ordering, wake waiters |
| `reset()` | Store `unset` with monotonic ordering |

**Sources:** [lib/std/Thread.zig:41-140]()

## Futex: Fast Userspace Locking

The `Futex` abstraction provides low-level blocking and unblocking of threads based on 32-bit memory addresses. It is the foundation for all higher-level synchronization primitives.

### Core Operations

```mermaid
graph TB
    subgraph "Wait Path"
        WaitCall["Futex.wait(ptr, expect)"]
        CheckValue["Atomic load ptr"]
        CompareValue{"ptr == expect?"}
        BlockThread["Block thread<br/>Impl.wait()"]
        WakeCheck["Woken by wake()<br/>or spuriously"]
    end
    
    subgraph "Wake Path"
        WakeCall["Futex.wake(ptr, max_waiters)"]
        WakeThreads["Unblock up to<br/>max_waiters threads<br/>Impl.wake()"]
    end
    
    subgraph "Timeout Path"
        TimedWaitCall["Futex.timedWait(ptr, expect, ns)"]
        SetDeadline["Create Deadline"]
        TimedBlock["Block with timeout"]
        CheckTimeout{"Timeout?"}
        ReturnError["return error.Timeout"]
    end
    
    WaitCall --> CheckValue
    CheckValue --> CompareValue
    CompareValue -->|Yes| BlockThread
    CompareValue -->|No| Return["return"]
    BlockThread --> WakeCheck
    WakeCheck --> Return
    
    WakeCall --> WakeThreads
    
    TimedWaitCall --> SetDeadline
    SetDeadline --> TimedBlock
    TimedBlock --> CheckTimeout
    CheckTimeout -->|Yes| ReturnError
    CheckTimeout -->|No| Return
```

**Sources:** [lib/std/Thread/Futex.zig:22-67]()

The critical property of futex operations is atomicity: checking the memory value and blocking the thread happens atomically, preventing lost wakeups.

### Platform Implementation Selection

The Futex implementation is selected at compile time based on the target platform:

```mermaid
graph TB
    Futex["Thread.Futex API"]
    
    subgraph "Compile-Time Selection"
        SingleThreaded{"builtin.single_threaded?"}
        OSCheck{"builtin.os.tag"}
        HasPthreads{"std.Thread.use_pthreads"}
    end
    
    subgraph "Implementations"
        SingleImpl["SingleThreadedImpl<br/>(compile error on wait)"]
        WindowsImpl["WindowsImpl<br/>WaitOnAddress/WakeByAddress"]
        DarwinImpl["DarwinImpl<br/>__ulock_wait/__ulock_wake"]
        LinuxImpl["LinuxImpl<br/>futex/futex2 syscalls"]
        FreebsdImpl["FreebsdImpl<br/>_umtx_op"]
        OpenbsdImpl["OpenbsdImpl<br/>futex() C function"]
        DragonflyImpl["DragonflyImpl<br/>umtx_sleep/umtx_wakeup"]
        WasmImpl["WasmImpl<br/>memory.atomic.wait32"]
        PosixImpl["PosixImpl<br/>pthread_cond_t + pthread_mutex_t"]
        UnsupportedImpl["UnsupportedImpl<br/>(compile error)"]
    end
    
    Futex --> SingleThreaded
    SingleThreaded -->|Yes| SingleImpl
    SingleThreaded -->|No| OSCheck
    
    OSCheck -->|.windows| WindowsImpl
    OSCheck -->|.macos,.ios| DarwinImpl
    OSCheck -->|.linux| LinuxImpl
    OSCheck -->|.freebsd| FreebsdImpl
    OSCheck -->|.openbsd| OpenbsdImpl
    OSCheck -->|.dragonfly| DragonflyImpl
    OSCheck -->|.wasm| WasmImpl
    OSCheck -->|other| HasPthreads
    
    HasPthreads -->|Yes| PosixImpl
    HasPthreads -->|No| UnsupportedImpl
```

**Sources:** [lib/std/Thread/Futex.zig:69-88]()

### Linux Futex Implementation

On Linux, the `LinuxImpl` uses the kernel's futex syscalls directly. The implementation supports both futex v1 and futex2 APIs.

#### Futex v1 Operations

The original futex API uses a single `futex()` syscall with various operations:

| Operation | Purpose |
|-----------|---------|
| `FUTEX_WAIT` | Wait if value matches |
| `FUTEX_WAKE` | Wake waiting threads |
| `FUTEX_WAIT_BITSET` | Wait with bitmask matching |
| `FUTEX_WAKE_BITSET` | Wake with bitmask matching |
| `FUTEX_CMP_REQUEUE` | Move waiters from one futex to another |

**Sources:** [lib/std/os/linux.zig:685-722]()

The basic `futex()` syscall accepts:
- `uaddr`: Pointer to the 32-bit futex word
- `futex_op`: Operation and flags
- `val`: Expected value or wake count
- `timeout`: Optional timeout (for wait operations)
- `uaddr2`: Second futex address (for requeue operations)
- `val3`: Additional parameter

**Sources:** [lib/std/os/linux.zig:689-699]()

#### Futex v2 Operations (Kernel 5.16+)

The futex2 API provides improved functionality:

| Syscall | Purpose |
|---------|---------|
| `futex_wait` | Wait on single futex (replaces `FUTEX_WAIT_BITSET`) |
| `futex_wake` | Wake waiters (replaces `FUTEX_WAKE_BITSET`) |
| `futex_waitv` | Wait on multiple futexes simultaneously |
| `futex_requeue` | Move waiters between futexes |

**Sources:** [lib/std/os/linux.zig:740-833]()

The `futex_waitv` operation is particularly powerful, allowing a thread to wait on multiple futex addresses simultaneously, waking when any one is signaled.

**Sources:** [lib/std/os/linux.zig:740-758]()

### Deadline Tracking

The `Futex.Deadline` helper manages timeout calculations across repeated wait operations (e.g., when handling spurious wakeups).

**Sources:** [lib/std/Thread/Futex.zig:56]()

## Platform-Specific Threading

### Windows Threading

Windows uses the `CreateThread` API for thread creation and `WaitOnAddress`/`WakeByAddress` for futex-like operations.

**Sources:** [lib/std/Thread.zig:144]()

### POSIX Threading (pthreads)

When `use_pthreads` is true (non-Windows, non-WASI, with libc), the implementation uses pthread APIs:

- `pthread_create` for thread spawning
- `pthread_join` / `pthread_detach` for thread lifecycle
- `pthread_setname_np` / `pthread_getname_np` for thread naming
- `pthread_self` for thread identification

**Sources:** [lib/std/Thread.zig:24](), [lib/std/Thread.zig:146-147]()

### Linux Native Threading (No libc)

When not linking libc on Linux, the implementation uses raw syscalls:

- `clone` for thread creation
- `futex` / `futex2_*` for synchronization
- `prctl(PR_SET_NAME)` / `prctl(PR_GET_NAME)` for thread naming

**Sources:** [lib/std/Thread.zig:148-149](), [lib/std/os/linux.zig:74-93]()

The `clone` syscall is the fundamental thread creation mechanism on Linux, taking a function pointer, stack, flags, and thread-local storage pointer.

**Sources:** [lib/std/os/linux.zig:74-93]()

### BSD Variants

BSD systems have different threading syscalls:

| Platform | Wait Operation | Wake Operation |
|----------|---------------|----------------|
| FreeBSD | `_umtx_op(UMTX_OP.WAIT_UINT)` | `_umtx_op(UMTX_OP.WAKE)` |
| OpenBSD | `futex(FUTEX.WAIT)` | `futex(FUTEX.WAKE)` |
| DragonflyBSD | `umtx_sleep` | `umtx_wakeup` |

**Sources:** [lib/std/c/freebsd.zig:44-81](), [lib/std/c/openbsd.zig:27-33](), [lib/std/c/dragonfly.zig:13-14]()

### Darwin (macOS/iOS) Threading

Darwin uses the `__ulock_wait` and `__ulock_wake` functions, which are similar to Linux futex but with different semantics.

**Sources:** [lib/std/Thread/Futex.zig:74]()

### WebAssembly Threading

WebAssembly provides atomic wait/wake operations through the `memory.atomic.wait32` and `memory.atomic.notify` instructions.

**Sources:** [lib/std/Thread/Futex.zig:84]()

## Thread-Local Storage

Thread-local storage (TLS) is managed differently across platforms. Linux uses ELF TLS variants, while other platforms have their own mechanisms.

**Sources:** [lib/std/os/linux.zig:110]()

The TLS module handles:
- Thread-local variable initialization
- TLS block allocation
- Platform-specific TLS access patterns

**Sources:** [lib/std/os/linux.zig:110]()

## Thread Function Calling Convention

The `callFn` helper manages the transition from platform thread entry points to user-provided thread functions. It handles different return types and error propagation.

**Sources:** [lib/std/Thread.zig:545-596]()

Supported thread function signatures:
- `void` - returns 0/null to OS
- `u8` - returns status code (ignored on pthreads)
- `noreturn` - never returns
- `!void` - catches and prints errors
- `!noreturn` - catches and prints errors before exit

**Sources:** [lib/std/Thread.zig:552-595]()

## Atomic Operations

All synchronization primitives rely heavily on atomic operations provided by `std.atomic.Value(T)`. Key operations include:

| Operation | Memory Ordering |
|-----------|----------------|
| `load` | acquire, seq_cst, monotonic |
| `store` | release, seq_cst, monotonic |
| `rmw` (read-modify-write) | Various orderings |
| `cmpxchgStrong` / `cmpxchgWeak` | Compare-and-swap |

The careful selection of memory orderings ensures both correctness and performance, with acquire/release semantics forming synchronization points between threads.

**Sources:** [lib/std/Thread.zig:42-50](), [lib/std/Thread.zig:90-109](), [lib/std/Thread.zig:125-128]()

---

