<!-- source: DeepWiki mcp.deepwiki.com · repo google/gvisor · page 3 Sentry Kernel Emulation · fetched 2026-11-16 -->

# Sentry Kernel Emulation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pkg/abi/linux/BUILD](pkg/abi/linux/BUILD)
- [pkg/abi/linux/ptrace_amd64.go](pkg/abi/linux/ptrace_amd64.go)
- [pkg/abi/linux/ptrace_arm64.go](pkg/abi/linux/ptrace_arm64.go)
- [pkg/abi/linux/signal.go](pkg/abi/linux/signal.go)
- [pkg/sentry/arch/BUILD](pkg/sentry/arch/BUILD)
- [pkg/sentry/arch/arch.go](pkg/sentry/arch/arch.go)
- [pkg/sentry/arch/arch_aarch64.go](pkg/sentry/arch/arch_aarch64.go)
- [pkg/sentry/arch/arch_amd64.go](pkg/sentry/arch/arch_amd64.go)
- [pkg/sentry/arch/arch_arm64.go](pkg/sentry/arch/arch_arm64.go)
- [pkg/sentry/arch/arch_state_x86.go](pkg/sentry/arch/arch_state_x86.go)
- [pkg/sentry/arch/arch_x86.go](pkg/sentry/arch/arch_x86.go)
- [pkg/sentry/arch/arch_x86_impl.go](pkg/sentry/arch/arch_x86_impl.go)
- [pkg/sentry/arch/registers.proto](pkg/sentry/arch/registers.proto)
- [pkg/sentry/arch/signal_amd64.go](pkg/sentry/arch/signal_amd64.go)
- [pkg/sentry/arch/signal_arm64.go](pkg/sentry/arch/signal_arm64.go)
- [pkg/sentry/arch/syscalls_amd64.go](pkg/sentry/arch/syscalls_amd64.go)
- [pkg/sentry/arch/syscalls_arm64.go](pkg/sentry/arch/syscalls_arm64.go)
- [pkg/sentry/fsimpl/testutil/BUILD](pkg/sentry/fsimpl/testutil/BUILD)
- [pkg/sentry/fsimpl/testutil/kernel.go](pkg/sentry/fsimpl/testutil/kernel.go)
- [pkg/sentry/kernel/BUILD](pkg/sentry/kernel/BUILD)
- [pkg/sentry/kernel/kernel.go](pkg/sentry/kernel/kernel.go)
- [pkg/sentry/kernel/task.go](pkg/sentry/kernel/task.go)
- [pkg/sentry/kernel/task_clone.go](pkg/sentry/kernel/task_clone.go)
- [pkg/sentry/kernel/task_exec.go](pkg/sentry/kernel/task_exec.go)
- [pkg/sentry/kernel/task_exit.go](pkg/sentry/kernel/task_exit.go)
- [pkg/sentry/kernel/task_run.go](pkg/sentry/kernel/task_run.go)
- [pkg/sentry/kernel/task_signals.go](pkg/sentry/kernel/task_signals.go)
- [pkg/sentry/kernel/task_start.go](pkg/sentry/kernel/task_start.go)
- [pkg/sentry/kernel/thread_group.go](pkg/sentry/kernel/thread_group.go)
- [pkg/sentry/kernel/threads.go](pkg/sentry/kernel/threads.go)
- [pkg/sentry/platform/systrap/lib_amd64.s](pkg/sentry/platform/systrap/lib_amd64.s)
- [pkg/sentry/platform/systrap/lib_arm64.s](pkg/sentry/platform/systrap/lib_arm64.s)
- [pkg/sentry/platform/systrap/systrap_amd64.go](pkg/sentry/platform/systrap/systrap_amd64.go)
- [pkg/sentry/platform/systrap/systrap_arm64.go](pkg/sentry/platform/systrap/systrap_arm64.go)
- [pkg/sentry/syscalls/linux/BUILD](pkg/sentry/syscalls/linux/BUILD)
- [pkg/sentry/syscalls/linux/linux64.go](pkg/sentry/syscalls/linux/linux64.go)
- [pkg/sentry/syscalls/linux/sys_signal.go](pkg/sentry/syscalls/linux/sys_signal.go)
- [test/runner/BUILD](test/runner/BUILD)
- [test/runner/defs.bzl](test/runner/defs.bzl)
- [test/runner/main.go](test/runner/main.go)
- [test/syscalls/BUILD](test/syscalls/BUILD)
- [test/syscalls/linux/BUILD](test/syscalls/linux/BUILD)
- [test/syscalls/linux/fpsig_mut_amd64.cc](test/syscalls/linux/fpsig_mut_amd64.cc)

</details>



The Sentry is gVisor's Linux kernel emulation layer that runs in userspace within the sandbox process. It intercepts and handles system calls from untrusted applications, emulating Linux kernel behavior including process management, signal handling, thread synchronization, and resource management. The Sentry provides a complete Linux ABI implementation without requiring actual kernel privileges.

For information about the syscall handling infrastructure and specific syscall implementations, see [System Call Interface](#3.2). For details on the virtual filesystem layer, see [Virtual File System](#4). For networking stack implementation, see [Networking Stack](#5).

## Architecture Overview

The Sentry kernel emulation runs as a single Go process that can host multiple containers (in Kubernetes pod scenarios) and multiple tasks (threads/processes) within each container. It sits between the untrusted application code and the platform layer that provides the actual execution mechanism.

```mermaid
graph TB
    subgraph "Sandbox Process - Sentry"
        Kernel["kernel.Kernel<br/>Root kernel object"]
        TaskSet["kernel.TaskSet<br/>All tasks in system"]
        
        subgraph "Container 1"
            TG1["ThreadGroup<br/>Process leader"]
            Task1A["Task<br/>Thread 1"]
            Task1B["Task<br/>Thread 2"]
        end
        
        subgraph "Container 2"
            TG2["ThreadGroup<br/>Process leader"]
            Task2A["Task<br/>Thread 1"]
        end
        
        Platform["platform.Context<br/>Execution backend"]
        MemoryFile["pgalloc.MemoryFile<br/>Application memory"]
    end
    
    Kernel --> TaskSet
    TaskSet --> TG1
    TaskSet --> TG2
    TG1 --> Task1A
    TG1 --> Task1B
    TG2 --> Task2A
    
    Task1A --> Platform
    Task1B --> Platform
    Task2A --> Platform
    
    Task1A --> MemoryFile
    Task1B --> MemoryFile
    Task2A --> MemoryFile
```

**Sources:** [pkg/sentry/kernel/kernel.go:147-404](), [pkg/sentry/kernel/task.go:50-651](), [pkg/sentry/kernel/thread_group.go:31-294]()

## The Kernel Object

The `kernel.Kernel` struct is the root of the kernel emulation system. There is exactly one Kernel instance per sandbox process, and it owns all global kernel state including all tasks, filesystem state, network namespace, and time management. [pkg/sentry/kernel/kernel.go:149-149]()

### Kernel Structure

| Field | Type | Purpose |
|-------|------|---------|
| `Platform` | `platform.Platform` | Executes application code (KVM, ptrace, systrap) |
| `mf` | `*pgalloc.MemoryFile` | Provides application memory allocation |
| `tasks` | `*TaskSet` | Manages all tasks in the system |
| `rootUserNamespace` | `*auth.UserNamespace` | Root user namespace for credentials |
| `rootNetworkNamespace` | `*inet.Namespace` | Root network namespace |
| `rootUTSNamespace` | `*UTSNamespace` | Root UTS namespace |
| `rootIPCNamespace` | `*IPCNamespace` | Root IPC namespace |
| `futexes` | `*futex.Manager` | Futex implementation |

**Sources:** [pkg/sentry/kernel/kernel.go:149-404]()

### Kernel Initialization

The Kernel is initialized through `Kernel.Init()` which sets up all global kernel state. It establishes the base namespaces and the virtual filesystem mounts required for standard Linux operation. [pkg/sentry/kernel/kernel.go:461-461]()

```mermaid
graph TB
    Init["Kernel.Init()"]
    Platform["Platform Setup<br/>KVM/ptrace/systrap"]
    MemFile["MemoryFile Setup<br/>Application memory"]
    TaskSet["TaskSet Creation<br/>newTaskSet()"]
    VFS["VFS Initialization<br/>vfs.Init()"]
    Namespaces["Namespace Setup<br/>UTS, IPC, PID, Network"]
    Mounts["Special Mounts<br/>pipes, sockets, shm, nsfs"]
    
    Init --> Platform
    Init --> MemFile
    Init --> TaskSet
    Init --> VFS
    Init --> Namespaces
    Init --> Mounts
```

**Key initialization steps:**

1.  **Platform and Memory:** Associates the kernel with a platform implementation and memory file for application memory management. [pkg/sentry/kernel/kernel.go:166-171]()
2.  **Task Management:** Creates the root TaskSet and PID namespace. [pkg/sentry/kernel/kernel.go:176-176]()
3.  **VFS Setup:** Initializes the virtual filesystem and creates special mounts (pipefs, sockfs, shmfs, nsfs). [pkg/sentry/kernel/kernel.go:500-512]()
4.  **Namespaces:** Initializes root namespaces for users, networks, IPC, UTS, and PIDs. [pkg/sentry/kernel/kernel.go:177-186]()
5.  **System Resources:** Sets up futex manager, netlink ports, and unique ID generator. [pkg/sentry/kernel/kernel.go:190-198]()

**Sources:** [pkg/sentry/kernel/kernel.go:461-585]()

## Task and Process Model

The Sentry emulates Linux's task model where each thread of execution is represented by a `Task` and related tasks are grouped into a `ThreadGroup` (equivalent to a Linux process). [pkg/sentry/kernel/task.go:50-50](), [pkg/sentry/kernel/thread_group.go:31-31]()

### Task Structure

A `Task` represents a single thread of execution in the untrusted application. Each task is associated with a specific goroutine, known as the task goroutine. [pkg/sentry/kernel/task.go:54-56]()

```mermaid
graph TB
    Task["kernel.Task"]
    
    subgraph "Execution State"
        RunState["runState<br/>taskRunState<br/>Current execution state"]
        Platform["p<br/>platform.Context<br/>Execution context"]
        Goid["goid<br/>Task goroutine ID"]
    end
    
    subgraph "Memory and Image"
        TaskImage["image<br/>TaskImage<br/>Memory, arch, syscalls"]
        MemMgr["MemoryManager<br/>Address space"]
        Arch["Arch<br/>Registers, FPU state"]
    end
    
    subgraph "Thread Group"
        TG["tg<br/>ThreadGroup<br/>Parent process"]
        Parent["parent<br/>Parent task"]
        Children["children<br/>Child tasks"]
    end
    
    subgraph "File System"
        FSContext["fsContext<br/>FSContext<br/>cwd, root"]
        FDTable["fdTable<br/>FDTable<br/>File descriptors"]
        MountNS["mountNamespace<br/>MountNamespace"]
    end
    
    subgraph "Signals"
        SignalMask["signalMask<br/>Blocked signals"]
        PendingSignals["pendingSignals<br/>Pending task signals"]
    end
    
    Task --> RunState
    Task --> Platform
    Task --> TaskImage
    Task --> TG
    Task --> FSContext
    Task --> SignalMask
    TaskImage --> MemMgr
    TaskImage --> Arch
```

**Sources:** [pkg/sentry/kernel/task.go:68-651]()

### ThreadGroup Structure

A `ThreadGroup` represents a Linux process (a group of threads sharing signal handlers, limits, and other process-level state). It is a superset of Linux's `struct signal_struct`. [pkg/sentry/kernel/thread_group.go:31-38]()

```mermaid
graph TB
    ThreadGroup["kernel.ThreadGroup"]
    
    subgraph "Tasks"
        Leader["leader<br/>Thread group leader"]
        Tasks["tasks<br/>taskList<br/>All threads"]
        ActiveTasks["activeTasks<br/>Non-exiting count"]
    end
    
    subgraph "Signal Handling"
        SignalHandlers["signalHandlers<br/>SignalHandlers<br/>Shared handlers"]
        PendingSignals["pendingSignals<br/>Process-wide signals"]
        ExitStatus["exitStatus<br/>linux.WaitStatus"]
    end
    
    subgraph "Process Control"
        PIDNamespace["pidns<br/>PIDNamespace"]
        ProcessGroup["processGroup<br/>ProcessGroup<br/>Job control"]
        Session["session<br/>Session"]
    end
    
    subgraph "Resource Management"
        Limits["limits<br/>LimitSet<br/>RLIMIT_*"]
        CPUStats["childCPUStats<br/>Child CPU usage"]
        MaxRSS["maxRSS<br/>Max memory usage"]
    end
    
    subgraph "Timers"
        ITimers["ITIMER_* timers"]
        POSIXTimers["timers<br/>POSIX timers"]
    end
    
    ThreadGroup --> Leader
    ThreadGroup --> Tasks
    ThreadGroup --> SignalHandlers
    ThreadGroup --> PIDNamespace
    ThreadGroup --> Limits
    ThreadGroup --> ITimers
```

**Sources:** [pkg/sentry/kernel/thread_group.go:38-294]()

### Task-ThreadGroup Relationship

```mermaid
graph TB
    subgraph "Process (ThreadGroup)"
        TG["ThreadGroup<br/>PID 100"]
        SH["SignalHandlers<br/>Shared signal actions"]
        
        subgraph "Threads"
            T1["Task<br/>TID 100 (leader)"]
            T2["Task<br/>TID 101"]
            T3["Task<br/>TID 102"]
        end
    end
    
    subgraph "Child Process"
        TG2["ThreadGroup<br/>PID 200"]
        T4["Task<br/>TID 200 (leader)"]
    end
    
    TG --> SH
    T1 --> TG
    T2 --> TG
    T3 --> TG
    T1 --> SH
    T2 --> SH
    T3 --> SH
    
    T1 -.parent.-> T4
    TG2 --> T4
```

**Key relationships:**
- All tasks in a ThreadGroup share the same `SignalHandlers` object. [pkg/sentry/kernel/thread_group.go:41-43]()
- The thread group leader's task has a TID equal to the process PID.
- Tasks have parent-child relationships across ThreadGroups. [pkg/sentry/kernel/task.go:153-155]()
- Each task has its own execution state but shares process-level resources like limits and pending signals. [pkg/sentry/kernel/thread_group.go:70-74]()

**Sources:** [pkg/sentry/kernel/task.go:68-286](), [pkg/sentry/kernel/thread_group.go:38-68]()

## Task Execution Model

Each task executes in its own goroutine, cycling through a state machine of execution states. The task goroutine runs `Task.run()` which manages the task's lifetime. [pkg/sentry/kernel/task_run.go:58-58]()

### Task State Machine

```mermaid
graph TB
    Start([Task.Start])
    RunApp["runApp<br/>Execute user code"]
    RunSyscall["runSyscall*<br/>Handle syscall"]
    RunInterrupt["runInterrupt<br/>Handle signals/stops"]
    RunExit["runExit<br/>Begin exit"]
    RunExitMain["runExitMain<br/>Release resources"]
    RunExitNotify["runExitNotify<br/>Notify parent"]
    End([Goroutine exits])
    
    Start --> RunApp
    RunApp --> RunApp
    RunApp --> RunSyscall
    RunApp --> RunInterrupt
    RunApp --> RunExit
    
    RunSyscall --> RunApp
    RunSyscall --> RunInterrupt
    RunSyscall --> RunExit
    
    RunInterrupt --> RunApp
    RunInterrupt --> RunExit
    
    RunExit --> RunExitMain
    RunExitMain --> RunExitNotify
    RunExitNotify --> End
```

**Sources:** [pkg/sentry/kernel/task_run.go:32-51](), [pkg/sentry/kernel/task_run.go:54-113]()

### Task Goroutine Lifecycle

The task goroutine executes `Task.run()` which handles transitions between application execution, system call handling, and signal delivery. [pkg/sentry/kernel/task_run.go:77-112]()

1.  **Initialization:** Sets the goroutine ID and initializes timers. [pkg/sentry/kernel/task_run.go:59-69]()
2.  **Execution Loop:** Repeatedly checks for stops via `doStop()` and executes the current `runState`. [pkg/sentry/kernel/task_run.go:88-89]()
3.  **State Transitions:** Each `taskRunState.execute()` returns the next state to be processed. [pkg/sentry/kernel/task_run.go:42-51]()
4.  **Termination:** When a state returns `nil`, the goroutine cleans up and exits. [pkg/sentry/kernel/task_run.go:90-111]()

**Sources:** [pkg/sentry/kernel/task_run.go:54-132]()

## Task Creation

New tasks are created through the `clone(2)` syscall, which is implemented by `Task.Clone`. This handles complex flag combinations for sharing resources or creating new namespaces. [pkg/sentry/kernel/task_clone.go:58-58]()

### Clone Operation Flow

```mermaid
graph TB
    Clone["Task.Clone()"]
    Validate["Validate flags<br/>Check compatibility"]
    
    subgraph "Create Namespaces"
        CreateUser["Create user NS<br/>CLONE_NEWUSER"]
        CreateUTS["Create UTS NS<br/>CLONE_NEWUTS"]
        CreateIPC["Create IPC NS<br/>CLONE_NEWIPC"]
        CreateNet["Create net NS<br/>CLONE_NEWNET"]
        CreatePID["Create PID NS<br/>CLONE_NEWPID"]
        CreateMount["Create mount NS<br/>CLONE_NEWNS"]
    end
    
    subgraph "Share or Fork Resources"
        ForkImage["Fork TaskImage<br/>Memory/registers"]
        ShareFS["Share/fork FSContext"]
        ShareFD["Share/fork FDTable"]
        ShareSig["Share/fork SignalHandlers"]
    end
    
    NewTask["TaskSet.NewTask()<br/>Create new task struct"]
    Start["Task.Start()<br/>Start goroutine"]
    
    Clone --> Validate
    Validate --> CreateUser
    CreateUser --> CreateUTS
    CreateUser --> CreateIPC
    CreateUser --> CreateNet
    CreateUser --> CreatePID
    CreateUser --> CreateMount
    
    CreateMount --> ForkImage
    ForkImage --> ShareFS
    ShareFS --> ShareFD
    ShareFD --> ShareSig
    ShareSig --> NewTask
    NewTask --> Start
```

**Sources:** [pkg/sentry/kernel/task_clone.go:58-372]()

### Resource Sharing

Clone flags determine what resources are shared vs. copied. For details, see [Process Creation and Execution](#3.3).

| Flag | Resource | Shared | Copied |
|------|----------|--------|--------|
| `CLONE_VM` | Memory manager | ✓ | |
| `CLONE_FILES` | FD table | ✓ | |
| `CLONE_FS` | FS context | ✓ | |
| `CLONE_SIGHAND` | Signal handlers | ✓ | |
| `CLONE_THREAD` | Thread group | ✓ (same TG) | (new TG) |

**Sources:** [pkg/sentry/kernel/task_clone.go:35-85]()

## Task Exit

Task exit is a multi-step process that transitions through various `TaskExitState` values to ensure resources are released and parents are notified. [pkg/sentry/kernel/task_exit.go:17-26]()

### Exit State Transitions

```mermaid
graph LR
    None["TaskExitNone<br/>Running normally"]
    Initiated["TaskExitInitiated<br/>Exit begun (PF_EXITING)"]
    Zombie["TaskExitZombie<br/>Resources released"]
    Dead["TaskExitDead<br/>TIDs released/Reaped"]
    
    None -->|PrepareExit| Initiated
    Initiated -->|runExitMain| Zombie
    Zombie -->|Parent wait| Dead
```

**Exit states:**

1.  **TaskExitNone:** Task is running normally. [pkg/sentry/kernel/task_exit.go:49-50]()
2.  **TaskExitInitiated:** Task goroutine has entered the exit path; no longer participates in group stops. [pkg/sentry/kernel/task_exit.go:52-56]()
3.  **TaskExitZombie:** Task has released its resources; sibling threads can complete execve. [pkg/sentry/kernel/task_exit.go:58-60]()
4.  **TaskExitDead:** Task's thread IDs have been released; the task is reaped. [pkg/sentry/kernel/task_exit.go:62-66]()

**Sources:** [pkg/sentry/kernel/task_exit.go:43-83]()

## Child Pages

For more detailed information on specific subsystems of the Sentry kernel emulation, please refer to the following child pages:

*   **[Task and Thread Group Management](#3.1)**: Detailed documentation on the task execution model, thread groups, signals, ptrace, and IPC.
*   **[System Call Interface](#3.2)**: Infrastructure for syscall interception, dispatching, and the implementation of the syscall table.
*   **[Process Creation and Execution](#3.3)**: Internals of `clone`, `execve`, and the ELF loader subsystem.
*   **[Process Exit and Cleanup](#3.4)**: The task exit state machine, zombie handling, and memory management cleanup.

---

