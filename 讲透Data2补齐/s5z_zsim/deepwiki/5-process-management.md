<!-- source: DeepWiki mcp.deepwiki.com · repo s5z/zsim · page 5 Process Management · fetched 2026-11-22 -->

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

