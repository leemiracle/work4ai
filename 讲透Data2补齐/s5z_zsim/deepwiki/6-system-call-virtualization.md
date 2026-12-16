<!-- source: DeepWiki mcp.deepwiki.com · repo s5z/zsim · page 6 System Call Virtualization · fetched 2026-11-22 -->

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

