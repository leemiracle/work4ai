# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CMakeLists.txt](CMakeLists.txt)
- [src/Flags.h](src/Flags.h)
- [src/generate_syscalls.py](src/generate_syscalls.py)
- [src/kernel_abi.cc](src/kernel_abi.cc)
- [src/kernel_abi.h](src/kernel_abi.h)
- [src/kernel_supplement.h](src/kernel_supplement.h)
- [src/main.cc](src/main.cc)
- [src/record_syscall.cc](src/record_syscall.cc)
- [src/replay_syscall.cc](src/replay_syscall.cc)
- [src/syscalls.py](src/syscalls.py)
- [src/test/util.h](src/test/util.h)
- [src/test/v4l_dmabuf.c](src/test/v4l_dmabuf.c)
- [src/util.cc](src/util.cc)
- [src/util.h](src/util.h)

</details>



rr is a lightweight record and replay debugging tool designed for efficient debugging of applications. It records the execution of a program, capturing a deterministic trace of the program's behavior, and then allows for the exact replay of that execution. This enables powerful debugging capabilities like backwards execution, which is particularly useful for tracking down complex bugs.

rr works by intercepting system calls, signals, and other non-deterministic events during program execution, recording them, and then replaying them deterministically. For information about specific debugging commands, see [Debugging Interface](#5).

## High-Level Architecture

The rr system consists of several core components working together to provide record and replay functionality:

```mermaid
flowchart TD
    User["User"] --> RR["rr Application"]
    
    RR --> Commands["Command System"]
    
    Commands --> Record["Record"]
    Commands --> Replay["Replay"]
    Commands --> Debug["Debug/GDB"]
    Commands --> Dump["Dump"]
    
    Record --> RecordSession["RecordSession"]
    Replay --> ReplaySession["ReplaySession"]
    Debug --> GdbServer["GdbServer"]
    
    RecordSession --> TaskSystem["Task System"]
    ReplaySession --> TaskSystem
    ReplaySession --> Timeline["ReplayTimeline"]
    GdbServer --> ReplaySession
    
    TaskSystem --> SyscallHandling["Syscall Handling"]
    TaskSystem --> MemoryManagement["Memory Management"]
    TaskSystem --> EventSystem["Event Processing"]
    
    SyscallHandling --> SyscallBuf["Syscall Buffer"]
    SyscallHandling --> Monkeypatcher["Monkeypatcher"]
    
    MemoryManagement --> AddressSpace["AddressSpace"]
    MemoryManagement --> EmuFs["Emulated Filesystem"]
    
    SyscallBuf --> Preload["Preload Library"]
    
    RecordSession --> Trace["Trace Writer"]
    ReplaySession --> TraceReader["Trace Reader"]
```

Sources: [CMakeLists.txt:1-869]()), [src/main.cc:1-278]()), [src/kernel_abi.h:1-100]()), [src/util.h:1-120]()

## Core Concepts

### Record and Replay Model

rr operates on a simple but powerful model:

1. **Record Mode**: The target program runs under rr's control, with rr capturing all non-deterministic events (syscalls, signals, etc.) to a trace file.

2. **Replay Mode**: rr executes the program again, but replaces the original sources of non-determinism with the recorded values from the trace, ensuring the exact same execution.

3. **Debug Mode**: Attaches a debugger (like GDB) to a replaying session, providing normal debugging capabilities plus time-travel debugging.

```mermaid
sequenceDiagram
    participant User
    participant rr
    participant Target
    participant System

    Note over User,System: Record Phase
    
    User->>rr: "rr record ./program"
    rr->>Target: Execute program
    Target->>System: System call
    System->>rr: Intercept via ptrace
    rr->>Target: Allow syscall to execute
    System->>Target: Syscall result
    rr->>rr: Record syscall details to trace
    Target->>rr: Program exits
    rr->>User: Recording complete

    Note over User,System: Replay Phase
    
    User->>rr: "rr replay [or debug]"
    rr->>Target: Execute program
    Target->>System: System call
    System->>rr: Intercept via ptrace
    rr->>rr: Read syscall result from trace
    rr->>Target: Provide recorded result
    Target->>rr: Program exits
    rr->>User: Replay complete
```

Sources: [src/record_syscall.cc:1-500]()), [src/replay_syscall.cc:1-200]()

### Syscall Handling and Buffering

A key optimization in rr is syscall buffering, which reduces the overhead of recording by buffering certain "safe" syscalls (ones with deterministic results or no side effects).

```mermaid
flowchart LR
    subgraph "Application Process"
        AppCode["Application Code"]
        LibC["libc syscall wrappers"]
        Syscall["System Call"]
        SyscallBuf["Syscall Buffer"]
    end
    
    subgraph "rr Tracer Process"
        RecordTask["RecordTask"]
        TraceWriter["Trace Writer"]
    end
    
    subgraph "Preload Library"
        Preload["librrpreload.so"]
        MonkeyPatch["Code Patching"]
        SyscallHook["Syscall Hooks"]
    end
    
    AppCode --> LibC
    LibC --> |"patched"| MonkeyPatch
    MonkeyPatch --> SyscallHook
    SyscallHook --> |"bufferable"| SyscallBuf
    SyscallHook --> |"non-bufferable"| Syscall
    SyscallBuf --> |"buffer full"| RecordTask
    
    Syscall --> |"ptrace trap"| RecordTask
    RecordTask --> |"write events"| TraceWriter
```

Sources: [src/record_syscall.cc:170-400]()), [src/syscalls.py:1-100]()

## Core Components

### Task System

The Task system is central to rr. A Task represents a tracee process or thread being recorded or replayed:

```mermaid
classDiagram
    class Task {
        +pid_t tid
        +pid_t rec_tid
        +SupportedArch arch()
        +Registers regs()
        +set_regs(Registers)
        +resume_execution()
        +read_mem(addr, size)
        +write_mem(addr, data)
    }
    
    class RecordTask {
        +record_local(addr, data)
        +record_remote(addr, size)
        +record_current_event()
    }
    
    class ReplayTask {
        +replay_syscall()
        +apply_data_record_from_trace()
    }
    
    Task <|-- RecordTask
    Task <|-- ReplayTask
```

Sources: [src/record_syscall.cc:363-500]()), [src/replay_syscall.cc:74-120]()

### Address Space and Memory Management

rr needs to carefully track and manage the address space of the processes it's controlling:

```mermaid
classDiagram
    class AddressSpace {
        +map(start, size, prot, flags)
        +unmap(addr, size)
        +protect(addr, size, prot)
        +add_breakpoint(addr)
        +has_mapping(addr)
    }
    
    class KernelMapping {
        +remote_ptr start
        +remote_ptr end
        +int prot
        +int flags
        +string fsname
    }
    
    class Task {
        +AddressSpace* vm()
        +FdTable* fd_table()
    }
    
    class FdTable {
        +add_monitor(int fd, FileMonitor)
        +did_dup(from, to)
        +did_close(fd)
    }
    
    class EmuFs {
        +get_or_create(KernelMapping)
        +find(device, inode)
    }
    
    AddressSpace "1" --* "many" KernelMapping : contains
    Task --> AddressSpace : has
    Task --> FdTable : has
    AddressSpace --> EmuFs : uses
```

Sources: [src/util.cc:189-215]()), [src/kernel_abi.h:310-400]()

### Session Management

Sessions manage the state for recording or replaying:

```mermaid
classDiagram
    class Session {
        +add_task(Task)
        +remove_task(Task)
        +find_task(tid)
        +kill_all_tasks()
    }
    
    class RecordSession {
        +record_command(args)
        +trace_writer()
        +handle_syscall(Task)
    }
    
    class ReplaySession {
        +replay_step(Task)
        +current_trace_frame()
        +trace_reader()
        +timeline()
    }
    
    class ReplayTimeline {
        +mark()
        +seek_to_mark()
        +seek_to_before_event(time)
    }
    
    Session <|-- RecordSession
    Session <|-- ReplaySession
    ReplaySession --> ReplayTimeline : has
```

Sources: [src/replay_syscall.cc:304-400]()), [src/record_syscall.cc:601-700]()

### Command System

rr provides several commands for different operations:

| Command | Purpose |
|---------|----------|
| record  | Record the execution of a program |
| replay  | Replay a recorded execution |
| ps      | Show recorded processes |
| pack    | Compress a trace for sharing |
| debug   | Replay with debugger attached |
| dump    | Dump trace information |

Sources: [src/main.cc:97-110]()), [src/util.h:140-160]()

### Trace Format

Traces are stored as a sequence of events with associated data:

```mermaid
flowchart TD
    Trace["Trace Directory"] --> Metadata["metadata files"]
    Trace --> Events["Events File"]
    Trace --> Data["Data Files"]
    Trace --> MmapedRegions["Memory Mappings"]
    
    Events --> |"contains"| SyscallEvents["Syscall Events"]
    Events --> |"contains"| SignalEvents["Signal Events"]
    Events --> |"contains"| ExitEvents["Exit Events"]
    
    Data --> |"contains"| SyscallData["Syscall Results"]
    Data --> |"contains"| RegisterValues["Register State"]
    Data --> |"contains"| MemoryData["Memory Contents"]
```

Sources: [src/util.cc:285-305]()), [src/util.cc:396-450]()

## Architecture Support

rr supports multiple CPU architectures:

| Architecture | Description |
|-------------|-------------|
| x86_64 | 64-bit Intel/AMD processors (primary support) |
| x86    | 32-bit Intel/AMD processors |
| aarch64 | 64-bit ARM processors (newer support) |

Sources: [src/kernel_abi.h:19-33]()), [src/kernel_abi.cc:112-126]()

## Advanced Features

### Syscall Buffering

To improve performance, rr implements syscall buffering which reduces the overhead of intercepting and recording syscalls by:

1. Using a shared memory buffer between the tracee and tracer
2. Only intercepting syscalls that need special handling
3. Batching multiple "safe" syscalls together

Sources: [src/record_syscall.cc:327-362]()), [src/syscalls.py:46-66]()

### Memory Checksumming

rr can validate the correctness of replays by checksumming memory regions and comparing against recorded values:

```mermaid
flowchart TD
    Record["Record"] --> |"generates"| Checksum["Memory Checksums"]
    Replay["Replay"] --> |"validates against"| Checksum
    Checksum --> |"if mismatch"| Error["Error: Divergence detected!"]
```

Sources: [src/util.cc:481-523]()), [src/util.cc:525-591]()

## Conclusion

rr provides a powerful, lightweight record and replay debugging tool that enables deterministic debugging. By recording the execution of a program and allowing deterministic replay, rr enables innovative debugging techniques like reverse execution and omniscient debugging.

The system is optimized for low overhead during recording while ensuring accurate replay, making it practical for real-world debugging scenarios.

---

# Page: Core Concepts

# Core Concepts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CMakeLists.txt](CMakeLists.txt)
- [src/Event.cc](src/Event.cc)
- [src/Event.h](src/Event.h)
- [src/RecordSession.cc](src/RecordSession.cc)
- [src/RecordTask.cc](src/RecordTask.cc)
- [src/RecordTask.h](src/RecordTask.h)
- [src/Scheduler.cc](src/Scheduler.cc)
- [src/Scheduler.h](src/Scheduler.h)
- [src/Task.cc](src/Task.cc)
- [src/Task.h](src/Task.h)
- [src/generate_syscalls.py](src/generate_syscalls.py)
- [src/kernel_abi.cc](src/kernel_abi.cc)
- [src/kernel_abi.h](src/kernel_abi.h)
- [src/kernel_supplement.h](src/kernel_supplement.h)
- [src/record_signal.cc](src/record_signal.cc)
- [src/record_syscall.cc](src/record_syscall.cc)
- [src/replay_syscall.cc](src/replay_syscall.cc)
- [src/syscalls.py](src/syscalls.py)
- [src/test/util.h](src/test/util.h)
- [src/test/v4l_dmabuf.c](src/test/v4l_dmabuf.c)
- [src/util.cc](src/util.cc)
- [src/util.h](src/util.h)

</details>



This page describes the fundamental concepts and architecture of rr, a lightweight record and replay debugger. Understanding these core concepts is essential for working with the rr codebase, whether you're debugging, extending, or modifying it. This document focuses on the key abstractions that form the foundation of rr's design, such as tasks, events, and syscall recording/replay.

For implementing specific features of rr, see [Recording](#3) and [Replay](#4). For understanding the debugging interface, see [Debugging Interface](#5).

## Process Model

The rr system follows Linux's process model, where a "task" is the unit of scheduling (also known as a thread control block). Multiple tasks may share resources such as address spaces, file descriptors, and signal handlers.

```mermaid
classDiagram
    class Task {
        +pid_t tid
        +pid_t rec_tid
        +AddressSpace* vm()
        +FdTable* fd_table()
        +ThreadGroup* thread_group()
        +Registers registers
        +ExtraRegisters extra_registers
        +Session* session()
    }
    
    class RecordTask {
        +record_event()
        +record_local()
        +record_remote()
        +flush_syscallbuf()
    }
    
    class ReplayTask {
        +replay_step()
        +apply_event()
        +validate_regs()
    }
    
    class AddressSpace {
        +map()
        +unmap()
        +protect() 
        +KernelMapping* mapping_of()
        +vector~KernelMapping~ maps()
    }
    
    class ThreadGroup {
        +pid_t tgid
        +Task* task_set()
    }
    
    class FdTable {
        +add_monitor()
        +did_dup()
        +did_close()
    }
    
    Task <|-- RecordTask
    Task <|-- ReplayTask
    Task "many" --> "1" AddressSpace : has
    Task "many" --> "1" ThreadGroup : belongs to
    Task "many" --> "1" FdTable : has
    ThreadGroup "1" --> "many" Task : contains
```

At the core of rr is the `Task` class, which represents a Linux task (thread) being recorded or replayed. A task is identified by a thread ID (tid), and has associated register state, an address space, file descriptors, and belongs to a thread group.

Key aspects of the process model:

- **Tasks vs Processes**: In Linux terminology, "task" refers to a schedulable entity (thread), while "process" traditionally refers to a group of tasks that share an address space
- **ThreadGroup**: Represents a process - all tasks sharing the same thread group ID (tgid)
- **Address Space**: Memory available to tasks, potentially shared between tasks in a thread group
- **File Descriptors**: Can be shared between tasks based on clone flags

The `Task` class implements core functionality, while `RecordTask` and `ReplayTask` specialize for recording and replaying respectively.

Sources: [src/Task.h:126-291](), [src/Task.cc:66-290](), [src/RecordTask.h:67-91]()

## Event System and State

rr models program execution as a sequence of discrete events that must be replayed in the same order to achieve deterministic execution. Events represent significant occurrences like system calls, signals, and context switches.

```mermaid
classDiagram
    class Event {
        +Type type
        +union {
            SyscallEvent Syscall
            SignalEvent Signal
            SchedEvent Sched
            DeschedEvent Desched
        }
    }
    
    class SyscallEvent {
        +int number
        +Registers regs
        +State state
        +Switchable switchable
    }
    
    class SignalEvent {
        +siginfo_t siginfo
        +bool deterministic
    }
    
    class SchedEvent {
        +bool is_in_syscallbuf_syscall_hook
    }
    
    class DeschedEvent {
        +Switchable state
        +string syscallbuf_addr
    }
    
    Event *-- SyscallEvent
    Event *-- SignalEvent
    Event *-- SchedEvent
    Event *-- DeschedEvent
```

The event system is foundational to rr's operation:

- **Event Types**: Include syscall events, signal events, scheduling events, and descheduling events
- **Event State**: Events can have multiple states (e.g., syscalls have ENTERING/EXITING states)
- **Event Sequence**: The sequence of events forms a "trace" that can be replayed to reproduce the exact execution
- **Switchable Flag**: Indicates whether a task switch is allowed during an event (crucial for maintaining determinism)

Events are stored in a task's event queue and processed one at a time. Each event dictates how a task should behave during recording and replay.

Sources: [src/Event.h:42-103](), [src/Event.cc:19-38]()

## Syscall Handling

System calls are the primary interface between user space and kernel space. Recording and replaying syscalls correctly is critical for deterministic replay.

```mermaid
sequenceDiagram
    participant App as Application Code
    participant SB as Syscall Buffer
    participant RT as RecordTask
    participant RS as RecordSession
    participant TW as TraceWriter
    
    App->>RT: Syscall entry (via ptrace)
    RT->>RS: process_syscall_entry()
    
    alt Simple syscall
        RS->>RT: record syscall entry event
        RT->>App: Resume execution
        App->>RT: Syscall exit (via ptrace)
        RT->>RS: process_syscall_exit()
        RS->>TW: Write syscall result
        RT->>App: Continue execution
    else Buffered syscall
        App->>SB: Redirect to syscall buffer
        SB->>RT: Buffer full notification
        RT->>RS: flush_syscallbuf()
        RS->>TW: Write buffered syscalls
        RT->>App: Continue execution
    end
```

Key aspects of syscall handling:

- **Interception**: rr uses ptrace to intercept syscalls
- **Recording**: Inputs and outputs of syscalls are recorded to ensure deterministic replay
- **Syscall Buffer**: An optimization that reduces overhead by buffering "safe" syscalls
- **Special Cases**: Some syscalls require special handling:
  - `clone`/`fork`/`vfork` - create new tasks
  - `exec` - replaces the process image
  - Non-deterministic syscalls (e.g., `read`) - results must be recorded
  - Blocking syscalls - may require rescheduling

The `TaskSyscallState` class manages syscall entries and exits, including handling parameters that need to be recorded.

Sources: [src/record_syscall.cc:175-321](), [src/replay_syscall.cc:74-104](), [src/syscalls.py:80-224]()

## Memory and Address Space Management

rr needs to track and manage memory mappings to ensure that the memory state during replay matches what was observed during recording.

```mermaid
classDiagram
    class AddressSpace {
        +map()
        +unmap()
        +protect()
        +vector~Mapping~ maps()
        +KernelMapping mapping_of()
    }
    
    class Mapping {
        +KernelMapping map
        +shared_ptr~MonitoredSharedMemory~ monitored_shared_memory
        +EmuFile* emu_file
        +remote_ptr~void~ local_addr
    }
    
    class KernelMapping {
        +remote_ptr~void~ start
        +remote_ptr~void~ end
        +int prot
        +int flags
        +string fsname
        +dev_t device
        +ino_t inode
    }
    
    class EmuFs {
        +get_or_create()
        +find()
        +clone_file()
    }
    
    AddressSpace "1" *-- "many" Mapping : contains
    Mapping --> KernelMapping : contains
    AddressSpace --> EmuFs : uses
```

Memory management in rr involves:

- **Address Spaces**: Each task has an associated address space, which may be shared with other tasks
- **Memory Mappings**: Track which regions of memory are mapped, with what permissions, and from what source
- **Emulated File System (EmuFs)**: Provides a way to handle file-backed mappings during replay
- **Memory Recording**: Changes to memory need to be recorded to ensure deterministic replay
- **Memory Watching**: Allows tracking of memory changes

Address space operations (map, unmap, protect) must be tracked during recording and faithfully reproduced during replay.

Sources: [src/Task.cc:400-510](), [src/util.cc:193-200](), [src/util.h:156-168]()

## Sessions and Timeline

Sessions manage the overall recording or replaying process. The timeline concept is specific to replay and allows navigating through the execution history.

```mermaid
classDiagram
    class Session {
        +vector~Task*~ tasks()
        +Task* find_task()
        +AddressSpaceMap address_space_map
    }
    
    class RecordSession {
        +record_step()
        +flush_syscallbuf()
        +TraceWriter trace_writer()
        +Scheduler scheduler
    }
    
    class ReplaySession {
        +replay_step()
        +current_trace_frame()
        +ReplayTimeline* timeline()
    }
    
    class ReplayTimeline {
        +mark()
        +seek_to_mark()
        +ReplaySession current_session
    }
    
    class TraceFrame {
        +FrameTime time
        +pid_t tid
        +Event event
    }
    
    Session <|-- RecordSession
    Session <|-- ReplaySession
    ReplaySession --> ReplayTimeline : has
    ReplayTimeline --> ReplaySession : contains
    ReplaySession --> TraceFrame : reads
```

Key concepts:

- **Sessions**: Manage tasks and coordinate their execution
- **RecordSession**: Records program execution to a trace
- **ReplaySession**: Replays a trace deterministically
- **Timeline**: Allows navigating backwards and forwards during replay
- **Trace**: The recorded sequence of events stored on disk

Timeline management is a powerful feature of rr, enabling debugging techniques like reverse execution and checkpoint/restore.

Sources: [src/RecordSession.cc:35-111](), [src/replay_syscall.cc:5-54]()

## Scheduler

The scheduler determines which task to run next during recording and ensures deterministic replay of scheduling decisions.

```mermaid
flowchart TD
    subgraph "Scheduler"
        Start["Scheduler starts"] --> ExistingTasks{"Runnable tasks?"}
        ExistingTasks -->|Yes| SelectTask["Select task based on priority"]
        ExistingTasks -->|No| WaitForTask["Wait for task to become runnable"]
        WaitForTask --> ExistingTasks
        SelectTask --> SwitchAllowed{"Task switchable?"}
        SwitchAllowed -->|Yes| RunTask["Run selected task"]
        SwitchAllowed -->|No| ContinueCurrentTask["Continue current task"]
        RunTask --> TaskBlocked{"Task blocked?"}
        ContinueCurrentTask --> TaskBlocked
        TaskBlocked -->|Yes| ExistingTasks
        TaskBlocked -->|No| TaskFinished{"Task event completed?"}
        TaskFinished -->|Yes| ExistingTasks
        TaskFinished -->|No| ContinueCurrentTask
    end
```

The scheduler is responsible for:

- **Task Selection**: Choosing which task to run next, based on priorities
- **Priority Management**: Handling priority changes and ensuring fair scheduling
- **Switchability**: Respecting `PREVENT_SWITCH`/`ALLOW_SWITCH` flags to maintain determinism
- **Recording Decisions**: Recording scheduling decisions to ensure deterministic replay

The `Switchable` flag on events is crucial for maintaining determinism - it indicates whether a task switch is allowed at that point in execution.

Sources: [src/Scheduler.cc:35-53](), [src/Scheduler.h:25-36](), [src/Event.h:39-40]()

## Register State Management

Register state represents the CPU context of a task and must be carefully managed for deterministic replay.

```mermaid
classDiagram
    class Registers {
        +ip()
        +sp()
        +syscallno()
        +set_syscallno()
        +arg1()...arg6()
        +syscall_result()
        +set_syscall_result()
    }
    
    class ExtraRegisters {
        +read_register()
        +write_register()
        +validate()
    }
    
    class Task {
        +Registers regs()
        +set_regs()
        +ExtraRegisters extra_regs()
        +set_extra_regs()
    }
    
    Task --> Registers : has
    Task --> ExtraRegisters : has
```

Register state management involves:

- **Core Registers**: General-purpose registers, including instruction pointer, stack pointer, and syscall-related registers
- **Extra Registers**: Architecture-specific registers, like floating-point or vector registers
- **Recording Changes**: Changes to registers during recording must be saved
- **Validation**: During replay, register values must match the recorded values
- **Architecture Support**: Different CPU architectures have different register sets

Register state is particularly important during syscalls, as syscall arguments are passed in registers and results are returned in registers.

Sources: [src/kernel_abi.h:30-34](), [src/Task.cc:512-517]()

## Trace Format and Storage

The trace format is the on-disk representation of recorded execution, including events, register state, and memory changes.

```mermaid
flowchart TD
    subgraph "Trace Format"
        TraceDir["Trace Directory"] --> Metadata["metadata files"]
        TraceDir --> MmapedFiles["mmap'd files"]
        TraceDir --> Events["event data"]
        
        Events --> SyscallEvents["syscall events"]
        Events --> SignalEvents["signal events"]
        Events --> RegisterData["register state"]
        Events --> MemoryData["memory changes"]
        
        SyscallEvents --> SyscallParams["parameters"]
        SyscallEvents --> SyscallResults["results"]
    end
```

Key aspects of the trace format:

- **Events**: Recorded events, including syscalls, signals, and scheduling decisions
- **Register State**: CPU register values at each event
- **Memory Changes**: Changes to memory that need to be replayed
- **Metadata**: Information about the recording, like architecture and command line
- **MMap'd Files**: Files that were memory-mapped during recording

The trace format is designed to be compact while containing all information needed for deterministic replay.

Sources: [src/TraceStream.h](), [src/RecordSession.cc:267-304]()

## Determinism Enforcement

Ensuring deterministic replay requires careful handling of non-deterministic sources of behavior.

Sources of non-determinism that rr handles include:

- **System Calls**: Results of syscalls like `read` and `gettimeofday` must be recorded
- **Signals**: Asynchronous signals must be delivered at the same point during replay
- **Scheduler**: Scheduling decisions must be recorded and replayed
- **Memory**: Shared memory changes must be tracked
- **Special Instructions**: Non-deterministic instructions like `RDTSC` must be handled

rr employs several techniques to ensure determinism:

- **Syscall Buffering**: Optimizes the recording of deterministic syscalls
- **Performance Counters**: Uses hardware performance counters to measure progress deterministically
- **Custom Signal Handling**: Controls when signals are delivered to maintain determinism
- **Memory Monitoring**: Tracks changes to memory, especially shared memory

Sources: [src/record_syscall.cc:175-321](), [src/record_signal.cc:78-90](), [src/Scheduler.cc:35-53]()

## Conclusion

These core concepts form the foundation of rr's design and implementation. Understanding these concepts is essential for working with the rr codebase, whether debugging, extending, or modifying it.

Key abstractions include:
- **Tasks**: The basic unit of execution
- **Events**: The discrete steps of execution
- **Syscall Handling**: Recording and replaying system calls
- **Memory Management**: Tracking and replicating memory state
- **Register State**: Managing CPU context
- **Sessions and Timeline**: Coordinating recording and replay
- **Scheduler**: Controlling execution order
- **Trace Format**: Storing recorded execution

Together, these concepts enable rr's lightweight approach to record and replay debugging, providing deterministic execution with minimal overhead.

Sources: [src/Task.h](), [src/Event.h](), [src/record_syscall.cc](), [src/replay_syscall.cc](), [src/RecordSession.cc](), [src/util.h]()

---

# Page: Task Model

# Task Model

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/RecordSession.cc](src/RecordSession.cc)
- [src/RecordTask.cc](src/RecordTask.cc)
- [src/RecordTask.h](src/RecordTask.h)
- [src/Scheduler.cc](src/Scheduler.cc)
- [src/Scheduler.h](src/Scheduler.h)
- [src/Task.cc](src/Task.cc)
- [src/Task.h](src/Task.h)
- [src/record_signal.cc](src/record_signal.cc)

</details>



This page explains how rr models threads and processes during recording and replay. The task model is one of the fundamental abstractions in rr, representing an individual thread of execution that is being recorded or replayed, along with its associated state.

For information about how rr manages process memory and address spaces, see [Memory and Address Space](#2.2). For information about the event system that drives task execution, see [Events and State](#2.3).

## Task Class Hierarchy

```mermaid
classDiagram
    class Task {
        +pid_t tid
        +pid_t rec_tid
        +Registers registers
        +ExtraRegisters extra_registers
        +Ticks ticks
        +EventStack pending_events
        +resume_execution()
        +read_mem()/write_mem()
        +enter_syscall()/exit_syscall()
    }
    
    class RecordTask {
        +record_event()
        +stash_sig()
        +init_buffers()
        +syscallbuf_code_layout
    }
    
    class ReplayTask {
        +replay_step()
        +set_trace_frame()
        +replay_syscall()
    }
    
    Task <|-- RecordTask
    Task <|-- ReplayTask
    
    Task --> "1" AddressSpace: address space
    Task --> "1" FdTable: file descriptors
    Task --> "1" ThreadGroup: thread group
    Task *-- PerfCounters: hpc
    Task --> "1" Session: owned by
```

In rr, the `Task` class is the base class representing a thread of execution. It has two main subclasses:

1. `RecordTask`: Used during recording to capture thread execution
2. `ReplayTask`: Used during replay to reproduce thread execution

Each task has a thread ID (`tid`), a recording thread ID (`rec_tid`), CPU registers, and other state necessary to control its execution.

Sources: [src/Task.h:134-1232](), [src/RecordTask.h:67-686]()

## Tasks and Linux Processes

```mermaid
graph TD
    subgraph "Linux Process Terminology"
        LProcess["Process<br>(TGID)"] --> LThread1["Thread<br>(TID = TGID)"]
        LProcess --> LThread2["Thread<br>(TID)"]
        LProcess --> LThreadN["Thread<br>(TID)"]
    end
    
    subgraph "rr Task Model"
        ThreadGroup["ThreadGroup<br>(tgid)"] --> MainTask["Task<br>(tid = tgid)"]
        ThreadGroup --> ChildTask1["Task<br>(tid)"]
        ThreadGroup --> ChildTaskN["Task<br>(tid)"]
        
        ThreadGroup --- AddressSpace
        MainTask --- AddressSpace
        ChildTask1 --- AddressSpace
        ChildTaskN --- AddressSpace
    end
```

In Linux, a "task" refers to a thread of execution. What's commonly called a "process" is actually a thread group in Linux terminology - a collection of threads that share resources like address space, file descriptors, and signals.

The rr task model mirrors this structure:

- A `Task` in rr represents a single Linux thread (with a unique thread ID)
- A `ThreadGroup` represents a Linux process (with a process ID equal to the thread ID of the main thread)
- Tasks in the same thread group share an `AddressSpace`, `FdTable`, and other resources

This comment from the code sums it up nicely:
```
A "task" is a task in the linux usage: the unit of scheduling... Multiple tasks may share the same address space and file descriptors, in which case they're commonly called "threads". Or two tasks may have their own address spaces and file descriptors, in which case they're called "processes". Both look the same to rr (on linux), so no distinction is made here.
```

Sources: [src/Task.h:126-133]()

## Task Creation and Lifecycle

Tasks in rr are created in the following ways:

1. **Initial task**: Created when rr starts recording a program
2. **Clone**: Created when a task calls `clone()` or `pthread_create()`
3. **Fork**: Created when a task calls `fork()`
4. **Exec**: While not creating a new task, `exec()` resets many task attributes

```mermaid
stateDiagram-v2
    [*] --> Created: Task constructor
    Created --> Running: resume_execution
    Running --> InSyscall: enter_syscall
    InSyscall --> Running: exit_syscall
    Running --> SignalStop: signal delivered
    SignalStop --> Running: signal handled
    Running --> Stopped: ptrace stop
    Stopped --> Running: resume_execution
    Running --> Exiting: process exit
    Exiting --> Exited: wait_exit
    Exited --> [*]: Destruction
```

The main parts of a task's lifecycle are:

1. **Creation**: Tasks are constructed with basic properties like `tid`, `rec_tid`, and `arch`
2. **Setup**: Tasks are initialized with syscall buffers and other state
3. **Execution**: Tasks run via `resume_execution()` and transition between states
4. **Termination**: Tasks exit via normal process exit or signals
5. **Cleanup**: Task resources are freed in the destructor

Sources: [src/Task.cc:69-111](), [src/Task.cc:272-289](), [src/Task.cc:147-201]()

## Key Task Attributes

| Attribute | Description |
|-----------|-------------|
| `tid` | Thread ID in the rr process namespace |
| `rec_tid` | Thread ID in the recording (can be different in replay) |
| `registers` | CPU registers state |
| `extra_registers` | Additional registers (like FP registers) |
| `ticks` | Number of executed instructions/events |
| `syscallbuf_child` | Pointer to syscall buffer in child's memory |
| `pending_events` | Stack of events being processed |
| `thread_group` | Process this task belongs to |
| `as` | Address space shared with other tasks |
| `fds` | File descriptor table |
| `sighandlers` | Signal disposition table (RecordTask only) |
| `priority` | Scheduling priority (RecordTask only) |

When a task is cloned, various attributes are either shared or copied based on the clone flags:

```
CLONE_SHARE_SIGHANDLERS: Share signal handlers
CLONE_SHARE_THREAD_GROUP: Join parent's thread group
CLONE_SHARE_VM: Share address space
CLONE_SHARE_FILES: Share file descriptor table
```

Sources: [src/Task.h:134-1232](), [src/Task.cc:69-111](), [src/RecordTask.h:67-686]()

## Task State Management

Tasks maintain state through their event stack (`pending_events`), which keeps track of what the task is currently doing. The most recent event (top of the stack) determines how the task behaves during recording and replay.

```mermaid
graph TD
    subgraph "Task Event Stack"
        EV1["Bottom Event<br>(Sentinel)"]
        EV2["Event (e.g., syscall)"]
        EV3["Event (e.g., signal)"]
        EV4["Top Event<br>(Current)"]
        
        EV1 --> EV2
        EV2 --> EV3
        EV3 --> EV4
    end
    
    TaskControl["Task Control Methods<br>(push_event, pop_event)"] --> EV4
    
    EV4 --> Behavior["Determines:<br>- How syscalls are handled<br>- How signals are processed<br>- What to record/replay"]
```

The main event types include:

- `EV_SYSCALL`: System call events
- `EV_SIGNAL`: Signal delivery
- `EV_SIGNAL_HANDLER`: Signal handler execution
- `EV_DESCHED`: Descheduling events
- `EV_SECCOMP_TRAP`: Seccomp filter trap events

Each event determines how rr responds to signals, syscalls, and other occurrences during recording and replay.

Sources: [src/RecordTask.h:442-479](), [src/RecordTask.cc:457-523]()

## Task Memory and Resource Access

Tasks provide methods to access their memory and resources:

```
read_mem/write_mem: Read/write task memory
read_c_str: Read C strings from task memory
open_fd/stat_fd: Access task file descriptors
file_name_of_fd: Get file name for a file descriptor
```

For RecordTask, additional methods exist to record memory and other state:

```
record_local: Record data already read from the task
record_remote: Read and record data from the task
```

These methods are essential for both recording the task's execution state and manipulating it during replay.

Sources: [src/Task.h:486-584](), [src/RecordTask.h:396-449]()

## Task Execution Control

Tasks are controlled through several key methods:

```
resume_execution: Continue task execution with various options
enter_syscall/exit_syscall: Control syscall execution
set_regs/set_extra_regs: Modify register state
move_ip_before_breakpoint: Adjust instruction pointer
```

For recording, execution control includes managing the syscall buffer and recording events:

```
record_event: Record an execution event
stash_sig: Save signal for later delivery
maybe_flush_syscallbuf: Flush the syscall buffer to the trace
```

For replay, execution control focuses on faithfully reproducing the recorded execution.

Sources: [src/Task.h:599-601](), [src/Task.cc:948-1025](), [src/RecordTask.h:507-528]()

## Task Relationship with Scheduler

The `Scheduler` class is responsible for deciding which task to run during recording:

```mermaid
graph TD
    Scheduler --> |"reschedule()"| TaskSelection["Select Next Task"]
    TaskSelection --> |"priority, round-robin"| NextTask["Next Runnable Task"]
    NextTask --> |"resume_execution()"| Execution["Task Execution"]
    Execution --> |"waitpid()"| TaskStateChange["Task State Change"]
    TaskStateChange --> Scheduler
    
    Scheduler --> |"update_task_priority()"| TaskPriority["Task Priority Management"]
    TaskPriority --> TaskSelection
```

The scheduler maintains tasks in priority order and uses various policies to decide which task to run next:

1. **Priority-based scheduling**: Higher priority tasks run first
2. **Round-robin scheduling**: Tasks with equal priority run in round-robin order
3. **Chaos mode**: Random scheduling decisions to find race conditions

Sources: [src/Scheduler.h:60-313](), [src/Scheduler.cc:285-482]()

## Syscall Handling

Tasks handle syscalls through a combination of direct ptrace control and the syscall buffer optimization:

```mermaid
flowchart TD
    SyscallEntry["Syscall Entry"] --> IsMayBlock{"Is may-block?"}
    IsMayBlock -->|"Yes"| TraceDirectly["Trace Directly"]
    IsMayBlock -->|"No"| BufferCheck{"Syscallbuf Enabled?"}
    
    BufferCheck -->|"No"| TraceDirectly
    BufferCheck -->|"Yes"| BufferSyscall["Buffer Syscall"]
    
    BufferSyscall --> FlushCheck{"Buffer Full?"}
    FlushCheck -->|"Yes"| FlushBuffer["Flush Buffer"]
    FlushCheck -->|"No"| Continue["Continue Execution"]
    
    TraceDirectly --> RecordEvent["Record Syscall Event"]
    FlushBuffer --> RecordEvent
    
    RecordEvent --> HandleSyscall["Handle Syscall Effects"]
    HandleSyscall --> RestoreState["Restore Task State"]
```

The syscall buffer is a key optimization that reduces the overhead of recording by batching common syscalls. When a task enters a syscall:

1. If it's a potentially blocking syscall, it's handled directly
2. Otherwise, if the syscallbuf is enabled, it's buffered
3. When the buffer is full or a blocking syscall occurs, the buffer is flushed

Sources: [src/Task.h:335-380](), [src/RecordTask.cc:480-516]()

## Signal Handling

Tasks handle signals through a complex mechanism that faithfully captures signal delivery and handling:

```mermaid
flowchart TD
    SignalReceived["Signal Received"] --> IsBlocked{"Is Signal Blocked?"}
    
    IsBlocked -->|"Yes"| StoreInPending["Store in Pending Signals"]
    IsBlocked -->|"No"| Disposition{"Signal Disposition"}
    
    Disposition -->|"Ignore"| DiscardSignal["Discard Signal"]
    Disposition -->|"Default"| DefaultAction["Take Default Action"]
    Disposition -->|"Handler"| DeliverSignal["Deliver to Handler"]
    
    DeliverSignal --> RecordEvent["Record Signal Event"]
    RecordEvent --> SetupHandler["Setup Handler Frame"]
    SetupHandler --> ExecuteHandler["Execute Handler"]
    
    ExecuteHandler --> ReturnFromSignal["Return from Signal"]
    ReturnFromSignal --> RestoreState["Restore Task State"]
```

Signal handling includes:

1. Checking if the signal is blocked
2. Determining the signal disposition (ignore, default, or handler)
3. Recording signal delivery
4. Setting up and executing the signal handler
5. Restoring task state after handler execution

RecordTask also supports "stashing" signals that arrive at inconvenient times for later delivery.

Sources: [src/RecordTask.h:161-316](), [src/record_signal.cc:34-71]()

## Task Model in Practice

The task model provides several key benefits:

1. **Isolation**: Each thread is modeled separately, allowing fine-grained control
2. **Faithful representation**: Maps closely to Linux's task model
3. **State tracking**: Each task maintains its own execution state
4. **Efficient scheduling**: Tasks can be scheduled to minimize overhead
5. **Resource sharing**: Tasks can share resources according to Linux's model

This design allows rr to record and replay complex multi-process, multi-threaded applications with high fidelity.

Sources: [src/Task.h:126-133](), [src/RecordTask.h:67-71]()

---

# Page: Memory and Address Space

# Memory and Address Space

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/AddressSpace.cc](src/AddressSpace.cc)
- [src/AddressSpace.h](src/AddressSpace.h)
- [src/EmuFs.cc](src/EmuFs.cc)
- [src/EmuFs.h](src/EmuFs.h)
- [src/FdTable.cc](src/FdTable.cc)
- [src/FdTable.h](src/FdTable.h)
- [src/FileMonitor.cc](src/FileMonitor.cc)
- [src/FileMonitor.h](src/FileMonitor.h)
- [src/MagicSaveDataMonitor.h](src/MagicSaveDataMonitor.h)
- [src/ProcMemMonitor.cc](src/ProcMemMonitor.cc)
- [src/ProcMemMonitor.h](src/ProcMemMonitor.h)
- [src/RecordCommand.cc](src/RecordCommand.cc)
- [src/RecordSession.h](src/RecordSession.h)
- [src/ReplaySession.cc](src/ReplaySession.cc)
- [src/ReplaySession.h](src/ReplaySession.h)
- [src/Session.cc](src/Session.cc)
- [src/Session.h](src/Session.h)
- [src/StdioMonitor.cc](src/StdioMonitor.cc)
- [src/StdioMonitor.h](src/StdioMonitor.h)
- [src/VirtualPerfCounterMonitor.cc](src/VirtualPerfCounterMonitor.cc)
- [src/VirtualPerfCounterMonitor.h](src/VirtualPerfCounterMonitor.h)

</details>



This document explains how rr manages memory and address spaces for recording and replaying processes. It covers how memory mappings are tracked, how memory modifications are preserved between record and replay, and how special memory regions are used to support rr's functionality.

For information about the Task model that uses these address spaces, see [Task Model](#2.1). For information about syscall interception that relies on special memory regions, see [Syscall Interception](#3.1).

## Address Space Model

rr uses a layered approach to model process memory:

### Core Memory Concepts

```mermaid
classDiagram
    class AddressSpace {
        +map()
        +unmap()
        +protect()
        +remap()
        +add_breakpoint()
        +remove_breakpoint()
        -mem: MemoryMap
        -breakpoints: map
        -watchpoints: map
    }
    
    class MemoryRange {
        +start(): remote_ptr<void>
        +end(): remote_ptr<void>
        +size(): size_t
        +contains(addr): bool
        +intersects(range): bool
    }
    
    class KernelMapping {
        +start(): remote_ptr<void>
        +end(): remote_ptr<void>
        +prot(): int
        +flags(): int
        +fsname(): string
        +device(): dev_t
        +inode(): ino_t
        +file_offset_bytes(): uint64_t
        +is_real_device(): bool
    }
    
    class Mapping {
        +map: KernelMapping
        +recorded_map: KernelMapping
        +emu_file: EmuFile::shr_ptr
        +mapped_file_stat: struct stat
        +local_addr: uint8_t*
        +monitored_shared_memory
        +flags: uint32_t
    }
    
    class Task {
        +vm(): AddressSpace*
        +fd_table(): FdTable*
    }
    
    AddressSpace "1" o-- "many" Mapping: contains
    AddressSpace "1" --o "many" Task: used by
    Mapping "1" --> "1" KernelMapping: has mapping
    Mapping "1" --> "1" KernelMapping: has recorded mapping
    Mapping "1" --> "0..1" EmuFile: may have
    KernelMapping --|> MemoryRange: extends
```

Sources: [src/AddressSpace.h:1-265](), [src/AddressSpace.cc:17-283]()

The diagram above shows the core abstractions used to model memory in rr:

- `MemoryRange`: Represents a contiguous region of memory from `start()` to `end()`.
- `KernelMapping`: Extends `MemoryRange` with additional data from the kernel about memory mappings:
  - Protection flags (`prot`)
  - Mapping flags (`flags`) 
  - File information (`fsname`, `device`, `inode`, `file_offset_bytes`)
- `Mapping`: Represents a memory mapping in an address space:
  - `map`: The current kernel mapping
  - `recorded_map`: The mapping as observed during recording
  - `emu_file`: Optional emulated file backing this mapping
  - `local_addr`: Optional pointer to a local copy of the memory
  - `flags`: Special flags for rr-specific mappings
- `AddressSpace`: Manages a set of `Mapping` objects that represent a process's entire address space.

### Memory Operations

The `AddressSpace` class provides the core operations for manipulating memory:

```
map(Task* t, remote_ptr<void> addr, size_t num_bytes, int prot, int flags, off64_t offset, 
    const string& fsname, dev_t device, ino_t inode, ...)
unmap(Task* t, remote_ptr<void> addr, ssize_t num_bytes)
protect(Task* t, remote_ptr<void> addr, size_t num_bytes, int prot)
remap(Task* t, remote_ptr<void> old_addr, size_t old_num_bytes,
      remote_ptr<void> new_addr, size_t new_num_bytes, int flags)
```

These methods correspond to the `mmap`, `munmap`, `mprotect`, and `mremap` syscalls, but have additional functionality for tracking memory changes.

Sources: [src/AddressSpace.h:412-452](), [src/AddressSpace.cc:820-886](), [src/AddressSpace.cc:662-676]()

### Special Memory Region Flags

The `Mapping` class uses flags to identify special memory regions that are essential to rr's operation:

```c++
enum : uint32_t {
    FLAG_NONE = 0x0,
    IS_SYSCALLBUF = 0x1,
    IS_THREAD_LOCALS = 0x2,
    IS_PATCH_STUBS = 0x4,
    IS_RR_PAGE = 0x8,
    IS_RR_VDSO_PAGE = 0x10,
};
```

These flags help rr track which memory regions have special behavior and should be treated differently during recording and replay.

Sources: [src/AddressSpace.h:304-319](), [src/AddressSpace.cc:682-695]()

## Special Memory Regions

rr reserves several special memory regions for its own use:

```mermaid
graph TB
    subgraph "Address Space Layout"
        RRPage["rr Page (0x70000000)"]
        ThreadLocals["Thread Locals (0x70001000)"]
        SyscallBuf["Syscall Buffer (dynamic)"]
        PatchStubs["Patch Stubs (dynamic)"]
        VDSOPage["VDSO Page (dynamic)"]
        
        RegularMem["Regular Memory Mappings"]
    end
    
    RRPage --"Contains"--> SyscallEntryPoints["Syscall Entry Points"]
    RRPage --"Fixed address"--> LibraryAddr["rr/preload/rr_page.bin"]
    ThreadLocals --"Shared between"--> PreloadLib["Preload Library and rr"]
    SyscallBuf --"Buffering"--> SyscallOpt["Syscall Optimization"]
    PatchStubs --"Used by"--> Monkeypatcher["Monkeypatcher"]
    VDSOPage --"Emulates"--> VDSO["Original VDSO"]
```

Sources: [src/AddressSpace.h:716-729](), [src/AddressSpace.cc:334-380]()

### The rr Page

The "rr page" is a special memory region mapped at address `0x70000000` in every tracee process. The rr page contains different versions of syscall entry points used for:

1. Traced syscalls (intercepted by rr via ptrace)
2. Untraced syscalls (executed directly for efficiency)
3. Different privilege levels (unprivileged vs. privileged)
4. Different execution modes (recording vs. replay)

This is implemented by loading the appropriate binary file (`rrpage` or `rrpage_32`) into the process memory.

The AddressSpace class provides methods to find and utilize these syscall entry points:

```cpp
static remote_ptr<void> rr_page_start() { return RR_PAGE_ADDR; }
static remote_ptr<void> rr_page_end() { return rr_page_start() + PRELOAD_LIBRARY_PAGE_SIZE; }
remote_code_ptr rr_page_syscall_entry_point(Traced traced, Privileged privileged, 
                                           Enabled enabled, SupportedArch arch)
```

Sources: [src/AddressSpace.h:711-730](), [src/AddressSpace.cc:430-550]()

### Thread Locals

Each process has a shared memory region starting immediately after the rr page, which is used for thread-local variables needed by the preload library. This region is mapped at `0x70001000` and is used for communication between rr and the tracee.

```cpp
static remote_ptr<void> preload_thread_locals_start() {
  return rr_page_start() + PRELOAD_LIBRARY_PAGE_SIZE;
}
```

Sources: [src/AddressSpace.h:724-726](), [src/AddressSpace.cc:656-662]()

### Syscall Buffer

The syscall buffer is a dynamically allocated shared memory region used to optimize syscall recording. Instead of trapping into rr for every syscall, certain "safe" syscalls can be buffered and processed in batches. The syscall buffer:

1. Is created by the preload library
2. Contains records of syscalls executed by the tracee
3. Is monitored by rr for flushing when certain conditions are met

Sources: [src/AddressSpace.h:304-319](), [src/RecordSession.h:83-86]()

## Handling File-Backed Memory

One of the key challenges in replay is handling memory mappings that were backed by files during recording. rr uses an emulated file system to ensure this memory has consistent content during replay.

### The Emulated File System

```mermaid
classDiagram
    class EmuFs {
        +get_or_create(KernelMapping)
        +clone_file(EmuFile)
        +at(KernelMapping)
        +has_file_for(KernelMapping)
        +find(dev_t, ino_t)
        -files: map<FileId, weak_ptr<EmuFile>>
    }
    
    class EmuFile {
        +fd(): ScopedFd
        +proc_path(): string
        +emu_path(): string
        +real_path(): string
        +device(): dev_t
        +inode(): ino_t
        +clone(EmuFs&)
        +update(dev_t, ino_t, uint64_t)
        -file: ScopedFd
        -size_: uint64_t
    }
    
    class FileId {
        +device: dev_t
        +inode: ino_t
    }
    
    class ReplaySession {
        +emufs(): EmuFs&
    }
    
    class AddressSpace {
        +map()
    }
    
    EmuFs "1" o-- "many" EmuFile: manages
    EmuFs -- FileId: identifies files by
    ReplaySession "1" --> "1" EmuFs: has
    AddressSpace --> EmuFile: uses for file mappings
```

Sources: [src/EmuFs.h:13-203](), [src/EmuFs.cc:24-213](), [src/ReplaySession.h:200-205]()

The emulated file system is used to recreate shared mappings during replay:

1. Each `ReplaySession` has an `EmuFs` instance.
2. The `EmuFs` manages a collection of `EmuFile` objects.
3. Each `EmuFile` represents a file that was memory-mapped during recording.
4. Files are identified by a `FileId` containing the device ID and inode.
5. During replay, when a previously mapped file is needed, rr:
   - Creates an `EmuFile` in shared memory
   - Maps this file at the same address as during recording
   - Ensures all mappings of the same file use the same `EmuFile`

This ensures that modifications to shared memory during replay are consistent across all processes that map the same file.

Sources: [src/EmuFs.h:19-55](), [src/EmuFs.cc:154-192]()

## Memory Monitoring

rr monitors certain memory operations to ensure correct replay:

```mermaid
classDiagram
    class FileMonitor {
        +will_write(): Switchable
        +did_write()
        +emulate_ioctl(): bool
        +emulate_fcntl(): bool
        +emulate_read(): bool
        +filter_getdents()
        +type(): Type
    }
    
    class FdTable {
        +add_monitor()
        +replace_monitor()
        +is_monitoring(): bool
        +get_monitor(): FileMonitor*
        +emulate_ioctl(): bool
        +emulate_fcntl(): bool
        +emulate_read(): bool
        -fds: map<int, FileMonitor::shr_ptr>
    }
    
    class Task {
        +fd_table(): FdTable*
    }
    
    class ProcMemMonitor {
        +will_write(): PREVENT_SWITCH
        +did_write()
        +type(): ProcMem
    }
    
    class StdioMonitor {
        +will_write(): PREVENT_SWITCH
        +did_write()
        +type(): Stdio
    }
    
    FileMonitor <|-- ProcMemMonitor: extends
    FileMonitor <|-- StdioMonitor: extends
    FdTable "1" o-- "many" FileMonitor: monitors
    Task "1" --> "1" FdTable: has
```

Sources: [src/FileMonitor.h:22-146](), [src/FdTable.h:20-106](), [src/ProcMemMonitor.h:10-41](), [src/StdioMonitor.h:9-53](), [src/VirtualPerfCounterMonitor.h:18-63]()

### Key Monitors

1. `ProcMemMonitor`: Tracks writes to `/proc/<pid>/mem` and applies them to the correct address space during replay. This is crucial because processes can modify each other's memory through this file.

2. `StdioMonitor`: Handles writes to standard output and standard error. During replay, it can echo the output or prepend timestamps depending on configuration.

3. `VirtualPerfCounterMonitor`: Virtualizes hardware performance counters, which are used by rr internally to count CPU ticks, but might also be used by the application being recorded.

These monitors ensure that memory operations that occur through file operations are properly captured and replayed.

Sources: [src/ProcMemMonitor.cc:17-71](), [src/StdioMonitor.cc:14-37](), [src/VirtualPerfCounterMonitor.cc:17-34]()

## Memory Management During Record and Replay

### Recording

During recording, rr needs to:

1. Track all memory mappings created by the application
2. Record memory changes caused by file operations
3. Optimize recording performance using the syscall buffer
4. Capture the content of shared memory regions

The `RecordSession` class manages this process, with special handling for shared memory regions that might be changed by multiple processes.

### Replay

During replay, rr must:

1. Recreate memory mappings at the exact addresses used during recording
2. Use the emulated file system for file-backed mappings
3. Ensure deterministic replay by handling memory the same way each time
4. Verify memory contents at key points to ensure correctness

The `ReplaySession` class provides methods to:

```cpp
const MemoryRanges& always_free_address_space(PerfTradeoff)
```

This helps rr find memory addresses that are guaranteed to be available throughout the entire trace, which can be useful for creating new mappings during replay.

Sources: [src/ReplaySession.cc:69-140](), [src/ReplaySession.h:316-331]()

### Memory Checkpointing

The `ReplaySession::clone()` method creates a checkpoint by:

1. Creating a duplicate of the entire address space
2. Copying all memory contents
3. Creating a new set of tasks with the cloned memory
4. Setting up the same execution state

This allows jumping back to earlier states during debug sessions.

Sources: [src/ReplaySession.h:178-192](), [src/ReplaySession.cc:336-348]()

## Summary

rr's memory and address space management system provides the foundation for deterministic record and replay. By carefully tracking memory operations, using special memory regions for its own functionality, and employing an emulated file system for shared mappings, rr can faithfully reproduce the execution of complex programs with multiple processes and shared memory interactions.

---

# Page: Events and State

# Events and State

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/Event.cc](src/Event.cc)
- [src/Event.h](src/Event.h)
- [src/ExtraRegisters.cc](src/ExtraRegisters.cc)
- [src/ExtraRegisters.h](src/ExtraRegisters.h)
- [src/Registers.cc](src/Registers.cc)
- [src/Registers.h](src/Registers.h)
- [src/RerunCommand.cc](src/RerunCommand.cc)

</details>



This page explains how rr models program execution as a sequence of events and tracks program state. Events represent important moments during execution, such as system calls or signals, while state captures the complete execution context at those moments. For information about the task model, see [Task Model](#2.1), and for memory management, see [Memory and Address Space](#2.2).

## The Event Model

rr uses events to track and replay program execution precisely. Events serve two main purposes:
1. Tracking task state during recording
2. Being stored in traces to guide replay during debugging

```mermaid
classDiagram
    class Event {
        event_type: EventType
        is_signal_event()
        is_syscall_event()
        str()
        transform()
        type_name()
    }
    
    class EventType {
        <<enumeration>>
        EV_UNASSIGNED
        EV_SENTINEL
        EV_NOOP
        EV_DESCHED
        EV_SECCOMP_TRAP
        EV_SYSCALL_INTERRUPTION
        EV_TRACE_TERMINATION
        EV_EXIT
        EV_SCHED
        EV_INSTRUCTION_TRAP
        EV_SYSCALLBUF_FLUSH
        EV_PATCH_SYSCALL
        EV_GROW_MAP
        EV_SIGNAL
        EV_SIGNAL_DELIVERY
        EV_SIGNAL_HANDLER
        EV_SYSCALL
    }
    
    class DeschedEvent {
        rec: remote_ptr~syscallbuf_record~
    }
    
    class SyscallEvent {
        number: int
        state: SyscallState
        arch_: SupportedArch
        regs: Registers
        syscall_name()
        is_exec()
    }
    
    class SignalEvent {
        siginfo: siginfo_t
        deterministic: SignalDeterministic
        disposition: SignalResolvedDisposition
    }
    
    class SyscallState {
        <<enumeration>>
        NO_SYSCALL
        ENTERING_SYSCALL_PTRACE
        ENTERING_SYSCALL
        PROCESSING_SYSCALL
        EXITING_SYSCALL
    }
    
    Event *-- EventType
    Event o-- DeschedEvent
    Event o-- SyscallEvent
    Event o-- SignalEvent
    SyscallEvent *-- SyscallState
```

Sources: [src/Event.h:39-433](), [src/Event.cc:18-246]()

### Event Types

Events in rr can be broadly categorized into several groups:

1. **Syscall Events**: Track system calls from entry to exit, including interrupted syscalls.
2. **Signal Events**: Represent signals, their delivery, and signal handlers.
3. **Scheduling Events**: Track context switches and scheduling decisions.
4. **Tracing Events**: Special events for trace management.
5. **Instruction Events**: Handle special instructions like RDTSC or CPUID.

The complete list of event types is defined in the `EventType` enum:

| Event Type | Description | Present in Trace |
|------------|-------------|------------------|
| `EV_SYSCALL` | System call entry or exit | Yes |
| `EV_SIGNAL` | Signal raised | Yes |
| `EV_SIGNAL_DELIVERY` | Signal being delivered | Yes |
| `EV_SIGNAL_HANDLER` | Signal handler entered | Yes |
| `EV_SCHED` | Context switch | Yes |
| `EV_EXIT` | Task exited | Yes |
| `EV_INSTRUCTION_TRAP` | Disabled instruction (RDTSC, CPUID) | Yes |
| `EV_SYSCALLBUF_FLUSH` | Syscall buffer flushed | Yes |
| `EV_PATCH_SYSCALL` | Patched syscall instruction | Yes |
| `EV_GROW_MAP` | Memory mapping grew | Yes |
| `EV_DESCHED` | Syscall descheduled | No (tracking only) |
| `EV_SECCOMP_TRAP` | Seccomp filter trap | No (tracking only) |
| `EV_SYSCALL_INTERRUPTION` | Syscall interrupted | No (tracking only) |
| `EV_TRACE_TERMINATION` | End of trace reached | No (synthesized) |

Sources: [src/Event.h:47-91](), [src/Event.cc:199-228]()

### System Call Events

System call events are particularly important as they represent interaction with the kernel. Each syscall event tracks the complete lifecycle of a system call:

```mermaid
stateDiagram-v2
    [*] --> ENTERING_SYSCALL_PTRACE: PTRACE_SYSCALL
    ENTERING_SYSCALL_PTRACE --> ENTERING_SYSCALL: Enter kernel
    [*] --> ENTERING_SYSCALL: Direct entry
    ENTERING_SYSCALL --> PROCESSING_SYSCALL: In kernel
    PROCESSING_SYSCALL --> EXITING_SYSCALL: Ready to exit
    EXITING_SYSCALL --> [*]: Exit syscall
    
    note right of ENTERING_SYSCALL_PTRACE: Run to kernel entry point
    note right of ENTERING_SYSCALL: Initial syscall processing
    note right of PROCESSING_SYSCALL: Internal kernel processing
    note right of EXITING_SYSCALL: Final processing & return
```

The `SyscallEvent` structure includes:
- Syscall number
- Current state (`SyscallState` enum)
- Architecture
- Register state at the beginning of the syscall
- Additional syscall-specific data (open file descriptors, memory ranges, etc.)

Sources: [src/Event.h:199-285](), [src/Event.cc:230-244]()

### Signal Events

Signal events track the complete lifecycle of a signal:

```mermaid
stateDiagram-v2
    [*] --> EV_SIGNAL: Signal raised
    EV_SIGNAL --> EV_SIGNAL_DELIVERY: Being delivered
    EV_SIGNAL_DELIVERY --> EV_SIGNAL_HANDLER: Handler invoked
    EV_SIGNAL_DELIVERY --> [*]: Ignored/default action
    EV_SIGNAL_HANDLER --> [*]: Handler completed
    
    note right of EV_SIGNAL: Initial signal generation
    note right of EV_SIGNAL_DELIVERY: Kernel delivering to process
    note right of EV_SIGNAL_HANDLER: User handler active
```

The `SignalEvent` structure includes:
- Signal info (`siginfo_t`)
- Whether the signal is deterministic
- The resolved disposition (fatal, ignored, or handler)

Sources: [src/Event.h:144-169](), [src/Event.cc:156-176]()

## State Tracking

Alongside events, rr needs to track the complete state of a task at each event to enable accurate replay and debugging. The state includes:

1. General-purpose registers
2. Floating-point/vector registers
3. Memory content (covered in [Memory and Address Space](#2.2))

### Register State

The `Registers` class maintains the state of general-purpose registers:

```mermaid
classDiagram
    class Registers {
        arch_: SupportedArch
        union {
            x86regs: X86Arch::user_regs_struct
            x64regs: X64Arch::user_regs_struct
            arm64regs: struct {}
        }
        ip()
        sp()
        syscallno()
        set_ip()
        set_sp()
        set_syscallno()
        syscall_result()
        arg1()...arg6()
        set_arg1()...set_arg6()
    }
    
    class SupportedArch {
        <<enumeration>>
        x86
        x86_64
        aarch64
    }
    
    Registers *-- SupportedArch
```

The `Registers` class:
- Provides architecture-independent access to register values
- Supports multiple architectures (x86, x86_64, aarch64)
- Stores registers in a union structure based on architecture
- Offers helper methods for common registers (ip, sp, syscall args)
- Handles conversion between architectures when necessary

Sources: [src/Registers.h:54-618](), [src/Registers.cc:17-725]()

### Extra Registers

`ExtraRegisters` handles additional registers not covered by the main `Registers` class:

```mermaid
classDiagram
    class ExtraRegisters {
        format_: Format
        arch_: SupportedArch
        data_: vector~uint8_t~
        read_register()
        write_register()
        get_user_fpregs_struct()
        set_user_fpregs_struct()
    }
    
    class Format {
        <<enumeration>>
        NONE
        XSAVE
        NT_FPR
    }
    
    ExtraRegisters *-- Format
    ExtraRegisters *-- SupportedArch
```

The `ExtraRegisters` class:
- Handles floating-point and vector registers
- Supports different storage formats (XSAVE for x86/x86_64, NT_FPR for aarch64)
- Manages raw register data with appropriate architecture interpretation
- Provides methods to read and write specific registers

Sources: [src/ExtraRegisters.h:29-179](), [src/ExtraRegisters.cc:16-1034]()

## Event and State Interaction

The relationship between events and state is critical to rr's operation. When an event occurs:

1. The current state (registers, memory, etc.) is captured
2. The event details are recorded
3. During replay, rr restores the state at each event

```mermaid
sequenceDiagram
    participant Task
    participant EventSystem
    participant Trace
    participant StateManager
    
    Note over Task,StateManager: Recording
    
    Task->>EventSystem: System call/signal/etc.
    EventSystem->>StateManager: Capture registers
    StateManager-->>EventSystem: Current register state
    alt if needed
        EventSystem->>StateManager: Capture extra registers
        StateManager-->>EventSystem: Current extra register state
    end
    EventSystem->>Trace: Write event + state
    
    Note over Task,StateManager: Replay
    
    Trace->>EventSystem: Read next event + state
    EventSystem->>StateManager: Restore registers
    alt if needed
        EventSystem->>StateManager: Restore extra registers
    end
    EventSystem->>Task: Resume execution
```

Sources: [src/Event.h:81-120](), [src/RerunCommand.cc:231-368]()

### When State Is Captured

Not all events require capturing the complete state. The `Event` class has methods that determine when different aspects of state should be recorded:

1. `record_regs()`: Determines if general-purpose registers should be recorded
2. `record_extra_regs()`: Determines if floating-point/vector registers should be recorded
3. `has_ticks_slop()`: Determines if timing information has some flexibility

For example, extra registers are only recorded for:
- System calls that modify them (sigreturn, execve, pkey_alloc)
- Signal events (to ensure accurate delivery timing)
- Signal handler entries (which can affect floating-point state)

Sources: [src/Event.cc:81-133]()

## State Transition and Transformation

Events can undergo transformation during processing, particularly syscall and signal events. For example:

- A `EV_SYSCALL` can be transformed to `EV_SYSCALL_INTERRUPTION` when interrupted
- A `EV_SIGNAL` can become `EV_SIGNAL_DELIVERY` and then `EV_SIGNAL_HANDLER`

These transformations represent the progression of the event through its lifecycle, with state captured at each stage.

```mermaid
flowchart TB
    subgraph "Event Lifecycle"
        direction TB
        
        syscall["EV_SYSCALL (entering)"]
        syscall_interruption["EV_SYSCALL_INTERRUPTION"]
        syscall_exit["EV_SYSCALL (exiting)"]
        
        signal["EV_SIGNAL"]
        delivery["EV_SIGNAL_DELIVERY"]
        handler["EV_SIGNAL_HANDLER"]
        
        syscall --> syscall_interruption
        syscall_interruption --> syscall_exit
        
        signal --> delivery
        delivery --> handler
    end
    
    subgraph "Register State"
        direction TB
        regs1["Task Registers (t1)"]
        regs2["Task Registers (t2)"]
        regs3["Task Registers (t3)"]
    end
    
    syscall --> regs1
    delivery --> regs2
    handler --> regs3
```

Sources: [src/Event.cc:156-197]()

## Integration with the rr System

Events and state tracking are core components of the rr system, integrated with other subsystems:

1. **Recording**: Events are captured and state is saved
2. **Replay**: Events are processed in sequence, state is restored
3. **Debugging**: GDB can inspect state at any event
4. **Analysis**: Tools can analyze event sequences and state changes

During record and replay, events provide synchronization points where state can be verified, ensuring deterministic execution.

Sources: [src/RerunCommand.cc:243-368]()

### Event Processing in Rerun/Replay

The `RerunCommand` class demonstrates how events and state are used during replay:

1. Events are processed in sequence
2. State is restored at each event
3. Execution proceeds from event to event
4. Optional singlestepping allows inspecting state changes between events

This enables deterministic replay, where the program follows exactly the same execution path as during recording.

Sources: [src/RerunCommand.cc:31-422]()

## Summary

Events and state are the fundamental building blocks of rr's record-and-replay system:

- Events represent significant moments in program execution
- State captures the complete execution context at those moments
- Together, they enable deterministic replay and debugging

This model allows rr to:
1. Record a program's execution with minimal overhead
2. Replay it deterministically
3. Provide powerful debugging capabilities
4. Support advanced analysis tools

The combination of precise event modeling and complete state tracking is what makes rr's time-travel debugging possible.

---

# Page: Recording

# Recording

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CMakeLists.txt](CMakeLists.txt)
- [src/RecordSession.cc](src/RecordSession.cc)
- [src/RecordTask.cc](src/RecordTask.cc)
- [src/RecordTask.h](src/RecordTask.h)
- [src/Scheduler.cc](src/Scheduler.cc)
- [src/Scheduler.h](src/Scheduler.h)
- [src/Task.cc](src/Task.cc)
- [src/Task.h](src/Task.h)
- [src/generate_syscalls.py](src/generate_syscalls.py)
- [src/kernel_abi.cc](src/kernel_abi.cc)
- [src/kernel_abi.h](src/kernel_abi.h)
- [src/kernel_supplement.h](src/kernel_supplement.h)
- [src/record_signal.cc](src/record_signal.cc)
- [src/record_syscall.cc](src/record_syscall.cc)
- [src/replay_syscall.cc](src/replay_syscall.cc)
- [src/syscalls.py](src/syscalls.py)
- [src/test/util.h](src/test/util.h)
- [src/test/v4l_dmabuf.c](src/test/v4l_dmabuf.c)
- [src/util.cc](src/util.cc)
- [src/util.h](src/util.h)

</details>



The recording system in rr captures program execution in a way that allows deterministic replay. This includes recording system calls, signals, memory changes, and other non-deterministic events to create a faithful trace of execution. For information about replaying recorded traces, see [Replay](#4).

## System Call Recording Architecture

System calls are the primary interface between user programs and the kernel. rr must intercept and record all system calls to ensure deterministic replay.

```mermaid
flowchart TB
    subgraph "Application Process"
        AppCode["Application Code"]
        LibC["libc syscall wrappers"]
        Syscall["System Call"]
        SyscallBuf["Syscall Buffer"]
    end
    
    subgraph "rr Tracer Process"
        RecordTask["RecordTask"]
        TraceWriter["Trace Writer"]
    end
    
    subgraph "Preload Library"
        Preload["librrpreload.so"]
        MonkeyPatch["Code Patching"]
        SyscallHook["Syscall Hooks"]
    end
    
    AppCode --> LibC
    LibC --> |"patched"| MonkeyPatch
    MonkeyPatch --> SyscallHook
    SyscallHook --> |"bufferable"| SyscallBuf
    SyscallHook --> |"non-bufferable"| Syscall
    SyscallBuf --> |"buffer full"| RecordTask
    
    Syscall --> |"ptrace trap"| RecordTask
    RecordTask --> |"write events"| TraceWriter
```

Sources: [src/record_syscall.cc](), [src/RecordTask.cc](), [src/RecordSession.cc]()

The system call recording process generally follows these steps:

1. When a program makes a system call, the kernel notifies rr via ptrace.
2. rr's `RecordTask` examines the system call number and arguments.
3. For system calls that may block, rr redirects arguments to a scratch buffer.
4. rr allows the system call to proceed.
5. When the system call completes, rr records the outputs.
6. If a scratch buffer was used, rr copies the data back to the original buffers.
7. The event is written to the trace via `TraceWriter`.

## Scratch Memory System

The scratch memory system handles system calls that may block and cause a context switch to another task. Without scratch memory, if multiple system calls complete "simultaneously" from rr's perspective, it would be difficult to ensure that the right outputs are associated with each system call.

```mermaid
classDiagram
    class TaskSyscallState {
        +RecordTask* t
        +remote_ptr<void> scratch
        +vector<MemoryParam> param_list
        +bool scratch_enabled
        +reg_parameter(arg, size, mode)
        +mem_ptr_parameter(addr, size, mode)
        +done_preparing(switchable)
        +process_syscall_results()
    }
    class MemoryParam {
        +remote_ptr<void> dest
        +remote_ptr<void> scratch
        +ParamSize num_bytes
        +remote_ptr<void> ptr_in_memory
        +int ptr_in_reg
        +ArgMode mode
    }
    class ArgMode {
        <<enumeration>>
        IN
        OUT
        IN_OUT
        IN_OUT_NO_SCRATCH
    }
    TaskSyscallState "1" -- "*" MemoryParam
    MemoryParam --> ArgMode
```

Sources: [src/record_syscall.cc:173-574]()

The scratch buffer system works as follows:

1. When a task enters a system call, `TaskSyscallState::reg_parameter` and `mem_ptr_parameter` identify memory parameters.
2. For each parameter, space is allocated in the scratch buffer.
3. For input parameters, data is copied from the original buffer to the scratch buffer.
4. The task's registers are updated to point to the scratch buffer.
5. When the system call exits, `process_syscall_results` copies data back from scratch to the original buffers.

The scratch buffer is allocated in the tracee's address space and is accessible to both the tracee and rr. This ensures correct recording even if multiple system calls complete simultaneously from rr's perspective.

## Syscall Buffering

Syscall buffering optimizes recording performance by avoiding the overhead of ptrace for common, simple system calls. This is implemented through a shared buffer between the tracee and rr.

```mermaid
sequenceDiagram
    participant U as "User Program"
    participant SB as "Syscall Buffer"
    participant RT as "RecordTask"
    participant RS as "RecordSession"
    U->>SB: record syscall to buffer
    SB-->>U: return immediately
    Note over U,SB: User program continues execution
    alt buffer full or certain syscalls
        SB->>RT: notify via desched signal
        RT->>RS: process syscall buffer
        RS->>RT: record events
    end
```

Sources: [src/record_syscall.cc:346-366](), [src/RecordTask.cc]()

The syscall buffering process:

1. The preload library (`librrpreload.so`) patches libc's syscall entry points to redirect them through the syscall buffer.
2. For simple, non-blocking syscalls, the tracee records the syscall directly to the buffer without involving rr.
3. When the buffer fills or a non-bufferable syscall is encountered, the tracee signals rr.
4. rr processes the buffer, recording all syscalls to the trace.

Not all syscalls can be buffered. Syscalls that may block, change process state, or have externally visible side effects are intercepted normally using ptrace.

## Task Model

rr models each thread in the recorded process as a `RecordTask`. This object maintains thread state and provides methods for recording events.

```mermaid
classDiagram
    class Task {
        +pid_t tid
        +pid_t rec_tid
        +Registers registers
        +remote_ptr<void> scratch_ptr
        +size_t scratch_size
        +AddressSpace* vm()
        +FdTable* fds()
        +resume_execution()
    }
    class RecordTask {
        +unsigned scheduler_token
        +Ticks ticks
        +TicksRequest tick_request
        +record_event(Event)
        +record_local(addr, data)
        +record_remote(addr, size)
    }
    class RecordSession {
        +vector<RecordTask*> tasks
        +Scheduler scheduler
        +TraceWriter trace_writer
        +record_step()
        +handle_signal()
        +handle_syscall()
    }
    Task <|-- RecordTask
    RecordTask --> RecordSession
    RecordSession --> TraceWriter
    RecordSession --> Scheduler
```

Sources: [src/Task.h](), [src/Task.cc](), [src/RecordTask.h](), [src/RecordTask.cc]()

The `Task` base class provides:
- Methods for interacting with the thread via ptrace
- Access to the thread's memory mappings through `AddressSpace`
- Access to file descriptors through `FdTable`
- Register state management

The `RecordTask` class extends `Task` with recording-specific functionality:
- Recording events to the trace
- Managing the syscall buffer
- Handling signals during recording
- Tracking performance counter values

Each `RecordTask` is owned by a `RecordSession`, which coordinates the recording process and writes the trace to disk.

## Signal Recording

Signals must be recorded to ensure deterministic replay. This includes both synchronous signals (like SIGSEGV) and asynchronous signals (like SIGINT).

```mermaid
sequenceDiagram
    participant K as "Kernel"
    participant RT as "RecordTask"
    participant RS as "RecordSession"
    participant TW as "TraceWriter"
    K->>RT: deliver signal (ptrace)
    RT->>RS: handle_signal
    RS->>RS: prepare_signal
    RS->>RT: record_event(signal)
    RT->>TW: write_event
    RT->>K: continue with signal
```

Sources: [src/record_signal.cc](), [src/RecordTask.cc](), [src/RecordSession.cc]()

When a signal is delivered to a task, rr:
1. Records the signal information (signal number, sender, signal code, etc.)
2. For certain signals like SIGSEGV, performs additional processing (handling watchpoints, emulating trapped instructions)
3. Writes the signal event to the trace

This allows rr to deliver the same signal at the same point during replay.

## Scheduler

The scheduler controls which task runs when during recording, ensuring deterministic execution.

```mermaid
classDiagram
    class Scheduler {
        +RecordTask* current_task
        +vector<RecordTask*> tasks
        +unsigned current_round_robin_iteration
        +get_next_thread()
        +get_next_task()
        +schedule()
        +on_create(RecordTask*)
        +on_destroy(RecordTask*)
    }
    class RecordTask {
        +int priority
        +bool in_round_robin_queue
        +unsigned scheduler_token
        +bool is_running()
        +bool is_stopped()
    }
    class RecordSession {
        +Scheduler scheduler
        +schedule_next_task()
    }
    Scheduler --> RecordTask
    RecordSession --> Scheduler
```

Sources: [src/Scheduler.h](), [src/Scheduler.cc](), [src/RecordSession.cc]()

The `Scheduler` class determines which task runs next based on:
- Task priority (set with `setpriority`)
- Whether a task is blocked (e.g., waiting for I/O)
- Round-robin scheduling for tasks of equal priority

This ensures that task scheduling is deterministic and reproducible during replay. The scheduler also handles special cases like yielding tasks (`sched_yield`) and priority inversion.

## System Architecture

Here's a high-level view showing how the recording components fit together:

```mermaid
classDiagram
    class RecordSession {
        +Scheduler scheduler
        +vector<RecordTask*> tasks
        +TraceWriter trace_writer
        +handle_syscall()
        +handle_signal()
        +record_step()
    }
    class RecordTask {
        +record_event()
        +record_local()
        +record_remote()
        +syscallbuf_data_size()
    }
    class TraceWriter {
        +write_frame()
        +write_task_event()
        +close()
    }
    class TaskSyscallState {
        +prepare_syscall()
        +process_syscall_results()
    }
    class Scheduler {
        +schedule()
        +get_next_task()
    }
    RecordSession --> TraceWriter
    RecordSession --> Scheduler
    RecordSession "1" --> "*" RecordTask
    RecordTask --> TaskSyscallState
    RecordTask ..> TraceWriter
```

Sources: [src/RecordSession.cc](), [src/RecordTask.cc](), [src/record_syscall.cc](), [src/Scheduler.cc]()

The recording architecture centers around `RecordSession`, which:
1. Manages all `RecordTask` objects representing threads in the recorded program
2. Coordinates the scheduler to determine which task runs when
3. Handles system calls and signals
4. Writes the trace to disk through `TraceWriter`

This architecture ensures that all non-deterministic events (syscalls, signals, etc.) are captured in the trace, allowing for deterministic replay.

---

# Page: Syscall Interception

# Syscall Interception

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CMakeLists.txt](CMakeLists.txt)
- [src/Monkeypatcher.cc](src/Monkeypatcher.cc)
- [src/Monkeypatcher.h](src/Monkeypatcher.h)
- [src/assembly_templates.py](src/assembly_templates.py)
- [src/generate_syscalls.py](src/generate_syscalls.py)
- [src/kernel_abi.cc](src/kernel_abi.cc)
- [src/kernel_abi.h](src/kernel_abi.h)
- [src/kernel_supplement.h](src/kernel_supplement.h)
- [src/preload/preload_interface.h](src/preload/preload_interface.h)
- [src/preload/syscall_hook.S](src/preload/syscall_hook.S)
- [src/preload/syscallbuf.c](src/preload/syscallbuf.c)
- [src/record_syscall.cc](src/record_syscall.cc)
- [src/replay_syscall.cc](src/replay_syscall.cc)
- [src/syscalls.py](src/syscalls.py)
- [src/test/util.h](src/test/util.h)
- [src/test/v4l_dmabuf.c](src/test/v4l_dmabuf.c)
- [src/util.cc](src/util.cc)
- [src/util.h](src/util.h)

</details>



This page explains how rr intercepts system calls during program recording to enable deterministic replay. System call interception is a critical foundation of rr's architecture, allowing it to record the nondeterministic outputs of system calls that can later be accurately replayed. For information about how rr optimizes system call performance, see [Syscall Buffering](#3.2).

## Mechanisms of Syscall Interception

System call interception in rr involves several cooperating components:

```mermaid
flowchart TB
    subgraph "Application Process"
        AppCode["Application Code"]
        LibC["libc syscall wrappers"]
        Syscall["Direct System Call"]
        SyscallBuf["Syscall Buffer"]
    end
    
    subgraph "rr Tracer Process"
        RecordTask["RecordTask"]
        TraceWriter["Trace Writer"]
        TaskSyscallState["TaskSyscallState"]
    end
    
    subgraph "Preload Library"
        Preload["librrpreload.so"]
        MonkeyPatch["Monkeypatcher"]
        SyscallHook["Syscall Hooks"]
    end
    
    AppCode --> LibC
    LibC --> |patched| MonkeyPatch
    MonkeyPatch --> SyscallHook
    SyscallHook --> |bufferable| SyscallBuf
    SyscallHook --> |non-bufferable| Syscall
    SyscallBuf --> |buffer full| RecordTask
    
    Syscall --> |ptrace trap| RecordTask
    RecordTask --> |uses| TaskSyscallState
    TaskSyscallState --> |manage parameters| RecordTask
    RecordTask --> |write events| TraceWriter
```

Sources: [src/preload/syscallbuf.c:27-46](), [src/record_syscall.cc:363-574](), [src/Monkeypatcher.cc]()

### Preload Library

rr loads a preload library (`librrpreload.so`) into the target process using the `LD_PRELOAD` environment variable. This library implements several key functions:

1. It provides wrappers for system calls that intercept them before they reach the kernel
2. It implements the syscall buffering mechanism for performance optimization
3. It contains the code needed for syscall hooks

The library is loaded at application startup through `LD_PRELOAD` and immediately begins intercepting system calls.

Sources: [src/preload/preload_interface.h:91-94](), [src/preload/syscallbuf.c:36-46]()

### Monkeypatching

The Monkeypatcher modifies code in the traced application to redirect system calls through rr's interception mechanism. It performs three main types of modifications:

1. Patches the VDSO's user-space implementations of certain system calls (e.g., `gettimeofday`) to use a real kernel system call that rr can trap
2. Patches the VDSO `__kernel_vsyscall` fast-system-call stub on x86 to redirect to the syscall hook
3. Patches syscall instructions throughout the application to call the syscall hook

```mermaid
flowchart LR
    subgraph "Before Patching"
        Original["Original Code"] --> Syscall["SYSCALL instruction"]
        Syscall --> NextInstr["Next instruction"]
    end
    
    subgraph "After Patching"
        PatchedCode["Patched Code"] --> Jump["JMP to Hook"]
        Jump --> SysHook["Syscall Hook"]
        SysHook --> Decision{"Bufferable?"}
        Decision -->|Yes| Buffer["Store in Buffer"]
        Decision -->|No| DirectSyscall["Execute syscall"]
        Buffer --> Return["Return to App"]
        DirectSyscall --> Return
    end
```

Sources: [src/Monkeypatcher.h:39-69](), [src/Monkeypatcher.cc:68-121]()

### Syscall Hook

The syscall hook is implemented in assembly language and serves as the entry point for intercepted system calls. It:

1. Preserves all registers and system call parameters
2. Determines if the syscall can be buffered
3. For bufferable syscalls, stores them in the syscall buffer
4. For non-bufferable syscalls, executes them normally and allows rr to trap them via ptrace

The hook is located in `syscall_hook.S` and is carefully designed to minimize overhead.

Sources: [src/preload/syscall_hook.S:67-155](), [src/preload/syscallbuf.c:145-154]()

### RR Page

The RR page is a special memory page mapped into every tracee's address space. It contains various stubs for executing system calls in different modes:

- `RR_PAGE_SYSCALL_TRACED`: Used for system calls that should be traced by rr
- `RR_PAGE_SYSCALL_UNTRACED`: Used for system calls that should bypass rr's tracing
- Other variants for privileged syscalls and replay-specific behavior

The RR page is mapped at the fixed address `0x70000000` and allows efficient switching between different system call behaviors.

Sources: [src/preload/preload_interface.h:124-143]()

## TaskSyscallState: Managing System Call Parameters

The `TaskSyscallState` class in rr handles the complexities of system call parameters, particularly memory regions that may be modified by the kernel during system call execution.

```mermaid
classDiagram
    class TaskSyscallState {
        +remote_ptr<void> scratch
        +vector<MemoryParam> param_list
        +reg_parameter()
        +mem_ptr_parameter()
        +done_preparing()
        +process_syscall_results()
    }
    
    class MemoryParam {
        +remote_ptr<void> dest
        +remote_ptr<void> scratch
        +ParamSize num_bytes
        +ArgMode mode
    }
    
    TaskSyscallState "1" -- "many" MemoryParam : contains
```

When a system call is intercepted, TaskSyscallState:

1. Identifies memory parameters that may be modified by the system call
2. Redirects these parameters to "scratch" memory space
3. Updates registers or memory locations to point to the scratch space
4. After the system call completes, copies results back to original locations
5. Records the modified memory for replay

This redirection ensures that rr can properly capture all modifications made by the kernel, even when multiple system calls might complete "simultaneously" from rr's perspective.

Sources: [src/record_syscall.cc:363-574](), [src/record_syscall.cc:600-653]()

### Parameter Modes

TaskSyscallState supports several modes for handling memory parameters:

- `IN`: Input-only parameters (read by the kernel)
- `OUT`: Output-only parameters (written by the kernel)
- `IN_OUT`: Both input and output parameters
- `IN_OUT_NO_SCRATCH`: Parameters that must not be redirected to scratch (e.g., futexes)

For example, when handling a syscall like `read(fd, buf, count)`, the `buf` parameter would be treated as an `OUT` parameter since the kernel writes data to it.

Sources: [src/record_syscall.cc:173-186]()

## Syscall Types and Classification

rr classifies syscalls into several categories to determine how they should be handled:

```mermaid
classDiagram
    class BaseSyscall {
        +int x86
        +int x64
        +int generic
    }
    
    class RegularSyscall {
        +String arg1
        +String arg2
        +String arg3
    }
    
    class EmulatedSyscall {
    }
    
    class IrregularEmulatedSyscall {
    }
    
    class UnsupportedSyscall {
    }
    
    BaseSyscall <|-- RegularSyscall
    RegularSyscall <|-- EmulatedSyscall
    BaseSyscall <|-- IrregularEmulatedSyscall
    BaseSyscall <|-- UnsupportedSyscall
```

- **Regular syscalls**: Can be recorded automatically without special handling
- **Irregular syscalls**: Require special handling (e.g., those affecting process state in complex ways)
- **Emulated syscalls**: Simulated by rr during replay rather than executed
- **Unsupported syscalls**: Not allowed during rr recording

This classification system is defined in `syscalls.py` and dictates how each system call is processed.

Sources: [src/syscalls.py:1-78](), [src/syscalls.py:95-108]()

## Syscall Buffering Overview

For performance reasons, rr implements a syscall buffering mechanism that allows multiple "safe" syscalls to be executed without a ptrace trap for each one. This is handled as follows:

1. When a syscall is intercepted, rr determines if it's "bufferable"
2. Bufferable syscalls are stored in a fixed-size buffer in the process's memory
3. When the buffer is full or certain events occur (unbuffered syscall, signal), rr processes the entire buffer at once
4. During replay, rr re-fills the buffer with recorded data and emulates each buffered syscall

The syscall buffer structure includes a header with metadata and a series of records for individual syscalls:

```mermaid
classDiagram
    class syscallbuf_hdr {
        +uint32_t num_rec_bytes
        +uint8_t notify_on_syscall_hook_exit
    }
    
    class syscallbuf_record {
        +uint32_t syscallno
        +uint32_t length
        +uint64_t ret
        +uint8_t extra_data[]
    }
    
    syscallbuf_hdr "1" -- "*" syscallbuf_record : contains
```

Sources: [src/preload/syscallbuf.c:183-211](), [src/preload/syscallbuf.h:169-199]()

## Record and Replay Interaction

During recording, syscall interception captures:
1. The syscall number and parameters
2. The return value
3. Any memory modified by the kernel
4. Other side effects

During replay, rr:
1. Recognizes the same syscalls
2. Instead of executing them, injects the recorded return values and memory modifications
3. For syscall buffer contents, restores the recorded buffer data and emulates each buffered syscall

This ensures deterministic replay even for syscalls with nondeterministic results.

Sources: [src/replay_syscall.cc:73-119](), [src/preload/syscallbuf.c:36-46]()

## Seccomp Filtering

To determine which syscalls should be intercepted by ptrace versus those that can be processed through the syscall buffer, rr uses a seccomp-bpf filter. This filter:

1. Examines each syscall when it occurs
2. Allows bufferable syscalls to execute directly 
3. Traps unbufferable syscalls to rr for processing

The filter is installed during process initialization and ensures that only the appropriate syscalls are buffered.

Sources: [src/preload/syscallbuf.c:28-34]()

## Limitations and Edge Cases

Certain types of system calls cannot be buffered:
- System calls that may block (e.g., `read` from a pipe)
- System calls that modify process state in complex ways (e.g., `clone`, `execve`)
- System calls with side effects visible to other processes
- System calls that rr needs to monitor closely (e.g., `mmap`, `mremap`)

These limitations are handled by forcing these syscalls to trap to rr rather than being buffered.

Sources: [src/preload/syscallbuf.c:41-45](), [src/syscalls.py:80-175]()

---

# Page: Syscall Buffering

# Syscall Buffering

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CMakeLists.txt](CMakeLists.txt)
- [src/Monkeypatcher.cc](src/Monkeypatcher.cc)
- [src/Monkeypatcher.h](src/Monkeypatcher.h)
- [src/assembly_templates.py](src/assembly_templates.py)
- [src/generate_syscalls.py](src/generate_syscalls.py)
- [src/kernel_abi.cc](src/kernel_abi.cc)
- [src/kernel_abi.h](src/kernel_abi.h)
- [src/kernel_supplement.h](src/kernel_supplement.h)
- [src/preload/preload_interface.h](src/preload/preload_interface.h)
- [src/preload/syscall_hook.S](src/preload/syscall_hook.S)
- [src/preload/syscallbuf.c](src/preload/syscallbuf.c)
- [src/record_syscall.cc](src/record_syscall.cc)
- [src/replay_syscall.cc](src/replay_syscall.cc)
- [src/syscalls.py](src/syscalls.py)
- [src/test/util.h](src/test/util.h)
- [src/test/v4l_dmabuf.c](src/test/v4l_dmabuf.c)
- [src/util.cc](src/util.cc)
- [src/util.h](src/util.h)

</details>



Syscall buffering is a performance optimization in rr that reduces the overhead of recording system calls. Without this optimization, each system call would require a context switch from the traced application to rr, which becomes a significant bottleneck. Syscall buffering allows multiple system calls to be recorded with a single transition to rr, substantially improving performance.

This page explains how syscall buffering works in rr, covering its architecture, implementation, and operational flow. For information about how syscall interception works in general, see [Syscall Interception](#3.1).

## Overview

Syscall buffering is implemented through a preloaded library that intercepts and buffers certain "safe" system calls in the tracee. When the buffer is full or when specific events occur (such as a non-bufferable syscall), the buffer is flushed to rr for processing.

```mermaid
flowchart TD
    subgraph "Application Process"
        AppCode["Application Code"]
        LibC["libc Syscall Wrappers"]
        SyscallBuffer["Syscall Buffer\n(in shared memory)"]
        SyscallHook["syscall_hook\n(from preload library)"]
    end
    
    subgraph "rr Tracer Process"
        RecordTask["RecordTask"]
        TraceWriter["TraceWriter"]
    end
    
    AppCode -->|"function call"| LibC
    LibC -->|"patched by\nMonkeypatcher"| SyscallHook
    SyscallHook -->|"bufferable\nsyscall"| SyscallBuffer
    SyscallHook -->|"non-bufferable\nsyscall"| RecordTask
    SyscallBuffer -->|"buffer full or\nflush condition"| RecordTask
    RecordTask -->|"write events"| TraceWriter
    
    classDef process fill:#f9f9f9,stroke:#666,stroke-width:1px;
    class "Application Process" process;
    class "rr Tracer Process" process;
```

Sources: [src/preload/syscallbuf.c:1-48](), [src/record_syscall.cc:348-362]()

## Buffer Structure and Management

The syscall buffer consists of a fixed-size region of memory shared between the tracee and rr. The memory is structured as a header followed by a series of records, each representing a syscall.

```mermaid
classDiagram
    class syscallbuf_hdr {
        uint32_t num_rec_bytes
        uint32_t mprotect_record_count
        uint8_t locked
        uint8_t blocked_sigs_generation
        uint8_t notify_on_syscall_hook_exit
        ...
    }
    
    class syscallbuf_record {
        uint32_t size
        uint16_t syscallno
        uint16_t arch_
        int64_t ret
        uint8_t extra_data[size - 16]
    }
    
    syscallbuf_hdr "1" -- "*" syscallbuf_record : contains

    class preload_thread_locals {
        uint8_t* buffer
        size_t buffer_size
        ...
    }
    
    preload_thread_locals "1" -- "1" syscallbuf_hdr : points to
```

The key components are:

- **syscallbuf_hdr**: The header contains metadata about the buffer, including how many bytes are currently used and flags for buffer state.
- **syscallbuf_record**: Each record stores the syscall number, architecture, return value, and any additional data like arguments and results.
- **preload_thread_locals**: Thread-local storage maintains a pointer to the buffer and its size.

Sources: [src/preload/syscallbuf.c:187-227](), [src/preload/preload_interface.h:341-460]()

## How Syscall Buffering Works

### Determination of Bufferable Syscalls

Not all syscalls can be buffered. A syscall must meet certain criteria to be bufferable:

1. It must be deterministic (same inputs always produce same outputs)
2. It must not have side effects that rr needs to track
3. It must not block (or have a reliable non-blocking mode)

Examples of bufferable syscalls include `getpid()`, `gettid()`, and `clock_gettime()`.

Sources: [src/syscalls.py:1-78]()

### Interception and Buffering Process

The buffering process involves several components working together:

1. **Monkeypatcher**: During initialization, rr "monkeypatches" the application's code to redirect syscalls through the preload library. It patches:
   - The VDSO for certain system calls on x86-64
   - The kernel vsyscall entry point on x86
   - Individual syscall instructions when possible

2. **Syscall Hook**: When a syscall is intercepted, the syscall hook in the preload library examines it:
   - If bufferable, it executes the syscall and stores the result in the buffer
   - If non-bufferable, it triggers a trap to rr

3. **Buffer Management**: The buffer is managed by the preload library:
   - Records are appended sequentially
   - When the buffer reaches a threshold, it's marked for flushing
   - Buffer flushing occurs when the next syscall is executed

4. **Buffer Flushing**: When the buffer is flushed:
   - A trap is sent to rr
   - rr processes all records in the buffer
   - rr resets the buffer for new records

```mermaid
sequenceDiagram
    participant App as Application
    participant Preload as Preload Library
    participant Buffer as Syscall Buffer
    participant rr as rr Tracer
    
    App->>Preload: Syscall invocation
    Preload->>Preload: Check if bufferable
    
    alt Bufferable syscall
        Preload->>Buffer: Execute syscall and store record
        
        alt Buffer full
            Buffer->>rr: Trigger flush (trap to rr)
            rr->>Buffer: Process all records
            rr->>Buffer: Reset buffer
            Buffer->>Preload: Return control
        else Buffer not full
            Buffer->>Preload: Return directly
        end
        
        Preload->>App: Return syscall result
    else Non-bufferable syscall
        Preload->>rr: Trap to rr
        rr->>Preload: Process syscall and return
        Preload->>App: Return syscall result
    end
```

Sources: [src/preload/syscallbuf.c:139-177](), [src/preload/syscall_hook.S:65-113](), [src/Monkeypatcher.cc:15-69]()

### Buffer Flushing Conditions

The buffer is flushed under several conditions:

1. The buffer is full
2. A non-bufferable syscall is encountered
3. A signal is received
4. The process calls certain special syscalls (e.g., `fork()`, `execve()`)
5. Certain memory operations occur that affect the buffer

Sources: [src/preload/syscallbuf.c:363-411]()

## Recording and Replay

### During Recording

During recording, the syscall buffer acts as an optimization layer:

1. Bufferable syscalls are executed directly by the preload library and results stored in the buffer
2. When the buffer flushes, rr records all syscalls in the buffer as a single chunk
3. Non-bufferable syscalls trigger immediate recording by rr

### During Replay

During replay, the syscall buffer is used to efficiently replay syscalls:

1. When rr reaches a buffer-flush event in the trace, it refills the buffer with recorded syscall results
2. The application reads results directly from the buffer without executing actual syscalls
3. This maintains the illusion that syscalls are being executed normally

```mermaid
flowchart TD
    subgraph "Recording"
        RecApp["Application"]
        RecBuf["Syscall Buffer"]
        RecRR["rr Recorder"]
        RecTrace["Trace File"]
        
        RecApp -->|"bufferable\nsyscalls"| RecBuf
        RecBuf -->|"buffer flush"| RecRR
        RecApp -->|"non-bufferable\nsyscalls"| RecRR
        RecRR -->|"write events"| RecTrace
    end
    
    subgraph "Replay"
        RepApp["Application"]
        RepBuf["Syscall Buffer"]
        RepRR["rr Replayer"]
        RepTrace["Trace File"]
        
        RepTrace -->|"read events"| RepRR
        RepRR -->|"refill buffer\nwith recorded results"| RepBuf
        RepBuf -->|"return cached\nresults"| RepApp
        RepRR -->|"emulate non-bufferable\nsyscalls"| RepApp
    end
```

Sources: [src/replay_syscall.cc:112-119](), [src/record_syscall.cc:356-362]()

## Performance Benefits

Syscall buffering significantly improves rr's performance for several reasons:

1. **Reduced Context Switches**: Multiple syscalls can be processed with a single transition between the application and rr
2. **Batched Processing**: Processing syscalls in batches is more efficient than one at a time
3. **Fast Path for Common Syscalls**: Frequently used, simple syscalls can execute without rr involvement

The performance improvement is particularly noticeable for applications that make many simple syscalls. Measurements have shown that syscall buffering can reduce recording overhead by more than 50% for syscall-intensive workloads.

## Implementation Details

### Syscall Buffer Initialization

The syscall buffer is initialized during the preload library's startup:

1. The preload library allocates a shared memory region for the buffer
2. The buffer header is initialized with default values
3. The buffer is registered with rr using a special syscall
4. The monkeypatcher modifies code to redirect syscalls through the buffer

Sources: [src/preload/syscallbuf.c:363-384](), [src/Monkeypatcher.cc:140-146]()

### Threading Considerations

Each thread in the application has its own syscall buffer to prevent synchronization issues:

1. The syscall buffer pointer is stored in thread-local storage
2. Each thread's buffer is independently managed and flushed
3. The buffers' addresses are at fixed offsets from the thread-local segment

Sources: [src/preload/preload_interface.h:149-158]()

### Seccomp Filtering

rr uses seccomp-bpf (Secure Computing with Berkeley Packet Filters) to efficiently determine when to intercept syscalls:

1. A seccomp filter is installed that examines each syscall
2. Bufferable syscalls pass through to the kernel directly when called from the syscall hook
3. Non-bufferable syscalls generate a trap to rr
4. This mechanism ensures syscalls can't bypass rr's recording

Sources: [src/preload/syscallbuf.c:30-31]()

## Limitations

Despite its benefits, syscall buffering has some limitations:

1. **Not All Syscalls Can Be Buffered**: Complex syscalls or those with side effects must still be processed individually
2. **Fixed Buffer Size**: The buffer has a fixed size, limiting how many syscalls can be batched
3. **Initialization Overhead**: Setting up the buffering mechanism adds some overhead at process startup
4. **Increased Complexity**: The implementation is more complex than simple syscall tracing

## Conclusion

Syscall buffering is a critical optimization that makes rr practical for everyday use. Without it, the overhead of recording would be prohibitively high for many applications. The careful design of the buffer system, along with techniques like monkeypatching and seccomp filtering, create an efficient mechanism for recording system calls with minimal overhead.

Sources: [src/preload/syscallbuf.c:1-48](), [src/util.cc:454-480]()

---

# Page: Trace Format

# Trace Format

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/TraceInfoCommand.cc](src/TraceInfoCommand.cc)
- [src/TraceStream.cc](src/TraceStream.cc)
- [src/TraceStream.h](src/TraceStream.h)
- [src/rr_trace.capnp](src/rr_trace.capnp)

</details>



## Purpose and Scope

This document describes the format and structure of trace files used by rr to store recorded program executions. The trace format is designed to efficiently capture all information necessary for deterministic replay, including memory states, register values, system calls, and other events. For information about how rr actually performs recording, see [Recording](#3).

## Trace Directory Structure

An rr trace is stored as a directory containing several files, each responsible for storing a different aspect of the recorded execution:

```mermaid
graph TD
    TD["Trace Directory"] --> V["version file"]
    TD --> E["events file"]
    TD --> D["data file"]
    TD --> M["mmaps file"]
    TD --> T["tasks file"]
    
    V --> VI["Version number + Header"]
    E --> F["Trace Frames (execution events)"]
    D --> RD["Raw Memory Data"]
    M --> MD["Memory Mapping Information"]
    T --> TE["Task Events (clone/exec/exit)"]
    
    F -->|references| RD
    F -->|references| MD
```

Sources: [src/TraceStream.h:64-87](), [src/TraceStream.cc:64-69]()

## Version File and Header

The `version` file contains:
1. The trace format version number (currently 85) as ASCII text followed by a newline
2. A Cap'n Proto serialized `Header` message containing metadata about the trace

```mermaid
classDiagram
    class Header {
        +uuid: bytes[16]
        +bindToCpu: int32
        +ticksSemantics: TicksSemantics
        +nativeArch: Arch
        +rrcallBase: int32
        +chaosMode: bool
        +requiredForwardCompatibilityVersion: int32
        +maxVirtualAddressSize: uint8
    }
    
    class X86Data {
        +hasCpuidFaulting: bool
        +cpuidRecords: bytes
        +xcr0: uint64
        +clearFipFdp: bool
    }
    
    class Quirks {
        +explicitProcMem: bool
        +specialLibrrpage: bool
        +pkeyAllocRecordedExtraRegs: bool
        +bufferedSyscallForcedTick: bool
        +usesGlobalsInReplay: bool
    }
    
    Header --> X86Data: "x86 (architecture-specific data)"
    Header --> Quirks: "quirks (compatibility flags)"
```

Sources: [src/rr_trace.capnp:69-159](), [src/TraceStream.cc:48-56]()

## Substreams

The trace is divided into four substreams, each stored in a separate file:

| Substream | File        | Purpose                                           | Block Size   | Threads |
|-----------|-------------|---------------------------------------------------|--------------|---------|
| EVENTS    | events      | Program execution events (trace frames)           | 1024 KB      | 1       |
| RAW_DATA  | data        | Raw memory data referenced by events              | 1024 KB      | 1-8*    |
| MMAPS     | mmaps       | Memory mapping information                        | 64 KB        | 1       |
| TASKS     | tasks       | Task creation, execution, and termination events  | 64 KB        | 1       |

\* The RAW_DATA substream uses a number of threads equal to the minimum of 8 and the available CPU cores.

Sources: [src/TraceStream.cc:64-76]()

Each substream file consists of a series of compressed chunks. Each chunk has a header containing the uncompressed and compressed size, followed by the Brotli-compressed data.

```mermaid
graph TD
    SF["Substream File"] --> C1["Chunk 1"]
    SF --> C2["Chunk 2"]
    SF --> CN["Chunk N..."]
    
    C1 --> H1["Header: Uncompressed size + Compressed size"]
    C1 --> D1["Brotli-compressed Cap'n Proto message"]
    
    C2 --> H2["Header"]
    C2 --> D2["Compressed data"]
```

Sources: [src/rr_trace.capnp:170-171]()

## Events Substream

The events substream contains a sequence of trace frames, each representing a point in the program's execution. Each frame includes:

1. Task identifier and tick count
2. Register states (normal and extended)
3. Memory writes that occurred at this point
4. Event-specific data (e.g., syscall information, signal details)

```mermaid
classDiagram
    class Frame {
        +tid: int32
        +ticks: int64
        +monotonicSec: float64
        +arch: Arch
        +memWrites: MemWrite[]
        +registers: Registers
        +extraRegisters: ExtraRegisters
        +event: EventUnion
    }
    
    class MemWrite {
        +tid: int32
        +addr: uint64
        +size: uint64
        +holes: WriteHole[]
        +sizeIsConservative: bool
    }
    
    class EventUnion {
        +instructionTrap?: void
        +patchSyscall?: void
        +syscall?: Syscall
        +signal?: Signal
        +exit?: void
        +sched?: void
        +growMap?: void
        +syscallbufFlush?: SyscallbufFlush
    }
    
    Frame --> MemWrite
    Frame --> EventUnion
```

Sources: [src/rr_trace.capnp:326-395](), [src/TraceStream.cc:404-552]()

## Raw Data Substream

The raw data substream contains the memory data referenced by events. When writing memory data, rr optimizes storage by identifying "holes" (regions of zeros) and not storing them explicitly:

```mermaid
graph TD
    MD["Memory Data"] --> SZ["Stored Zero Region (metadata only)"]
    MD --> SD["Stored Data Region (compressed)"]
    MD --> SZ2["Stored Zero Region (metadata only)"]
    MD --> SD2["Stored Data Region (compressed)"]
```

Sources: [src/TraceStream.h:52-50](), [src/TraceStream.cc:1246-1315]()

## MMaps Substream

The MMaps substream contains information about memory mappings that occurred during the recorded execution:

```mermaid
classDiagram
    class MMap {
        +frameTime: int64
        +start: uint64
        +end: uint64
        +fsname: string
        +device: uint64
        +inode: uint64
        +prot: int32
        +flags: int32
        +fileOffsetBytes: int64
        +statMode: uint32
        +statSize: int64
        +source: SourceUnion
        +extraFds: RemoteFd[]
    }
    
    class SourceUnion {
        +zero?: void
        +trace?: void
        +file?: FileSource
    }
    
    class FileSource {
        +backingFileName: string
    }
    
    MMap --> SourceUnion
    SourceUnion --> FileSource
```

The `source` field indicates where to get the data for this mapping during replay:
- `zero`: Memory region filled with zeros
- `trace`: Data stored in the raw data substream
- `file`: Data stored in an external file (either the original file or a copy in the trace directory)

Sources: [src/rr_trace.capnp:174-209](), [src/TraceStream.cc:951-1076]()

## Tasks Substream

The Tasks substream contains information about task lifecycle events:

```mermaid
classDiagram
    class TaskEvent {
        +frameTime: int64
        +tid: int32
        +eventType: EventUnion
    }
    
    class EventUnion {
        +clone?: CloneEvent
        +exec?: ExecEvent
        +exit?: ExitEvent
        +detach?: void
    }
    
    class CloneEvent {
        +parentTid: int32
        +flags: int32
        +ownNsTid: int32
    }
    
    class ExecEvent {
        +fileName: string
        +cmdLine: string[]
        +exeBase: uint64
        +interpBase: uint64
        +interpName: string
    }
    
    class ExitEvent {
        +exitStatus: int32
    }
    
    TaskEvent --> EventUnion
    EventUnion --> CloneEvent
    EventUnion --> ExecEvent
    EventUnion --> ExitEvent
```

Sources: [src/rr_trace.capnp:212-244](), [src/TraceStream.cc:758-864]()

## Trace Reading and Writing Architecture

rr uses the following class hierarchy to manage trace reading and writing:

```mermaid
classDiagram
    class TraceStream {
        +trace_dir: string
        +bind_to_cpu: int32
        +global_time: FrameTime
        +path(Substream): string
        +tick_time(): void
    }
    
    class TraceWriter {
        -writers: CompressedWriter[SUBSTREAM_COUNT]
        -raw_recs: vector~RawDataMetadata~
        -mmap_count: uint32
        +write_frame(RecordTask*, Event, Registers*, ExtraRegisters*): void
        +write_mapped_region(RecordTask*, KernelMapping, ...): RecordInTrace
        +write_raw(pid_t, void*, size_t, remote_ptr~void~): void
        +write_task_event(TraceTaskEvent): void
    }
    
    class TraceReader {
        -readers: CompressedReader[SUBSTREAM_COUNT]
        -raw_recs: vector~RawDataMetadata~
        +read_frame(FrameTime): TraceFrame
        +read_mapped_region(MappedData*, bool*, ...): KernelMapping
        +read_raw_data_for_frame(RawData&): bool
        +read_task_event(FrameTime*): TraceTaskEvent
    }
    
    TraceStream <|-- TraceWriter
    TraceStream <|-- TraceReader
```

Sources: [src/TraceStream.h:60-566]()

### Recording Flow

During recording, `TraceWriter` receives data from the recorder and writes it to the appropriate substreams:

```mermaid
sequenceDiagram
    participant RT as RecordTask
    participant TW as TraceWriter
    participant CP as Cap'nProto
    participant ES as Events File
    participant DS as Data File
    participant MS as MMaps File
    participant TS as Tasks File
    
    RT->>TW: write_frame(task, event, registers)
    TW->>CP: Create Frame message
    TW->>CP: Populate with event data
    CP-->>TW: Return serialized message
    TW->>ES: Write compressed message
    
    RT->>TW: write_raw(tid, data, addr)
    TW->>DS: Write raw memory data
    TW->>TW: Store metadata in raw_recs
    
    RT->>TW: write_mapped_region(task, mapping)
    TW->>CP: Create MMap message
    CP-->>TW: Return serialized message
    TW->>MS: Write compressed message
    
    RT->>TW: write_task_event(event)
    TW->>CP: Create TaskEvent message
    CP-->>TW: Return serialized message
    TW->>TS: Write compressed message
```

Sources: [src/TraceStream.cc:404-1076]()

### Replay Flow

During replay, `TraceReader` reads data from the substreams and provides it to the replayer:

```mermaid
sequenceDiagram
    participant RP as ReplayProcess
    participant TR as TraceReader
    participant CP as Cap'nProto
    participant ES as Events File
    participant DS as Data File
    participant MS as MMaps File
    participant TS as Tasks File
    
    RP->>TR: read_frame()
    TR->>ES: Read from Events file
    ES-->>TR: Return compressed data
    TR->>CP: Deserialize Frame message
    CP-->>TR: Return Frame object
    TR->>RP: Return TraceFrame
    
    RP->>TR: read_raw_data_for_frame()
    TR->>TR: Get metadata from raw_recs
    TR->>DS: Read from Data file
    DS-->>TR: Return raw data
    TR->>RP: Return RawData
    
    RP->>TR: read_mapped_region()
    TR->>MS: Read from MMaps file
    MS-->>TR: Return compressed data
    TR->>CP: Deserialize MMap message
    CP-->>TR: Return MMap object
    TR->>RP: Return KernelMapping
    
    RP->>TR: read_task_event()
    TR->>TS: Read from Tasks file
    TS-->>TR: Return compressed data
    TR->>CP: Deserialize TaskEvent message
    CP-->>TR: Return TaskEvent object
    TR->>RP: Return TraceTaskEvent
```

Sources: [src/TraceStream.cc:554-864]()

## Storage Optimization Techniques

rr implements several optimizations to reduce trace size:

1. **Memory hole detection**: Zero regions in memory data are stored only as metadata
2. **File mapping optimization**: For mapped files, rr tries to:
   - Hardlink the original file into the trace directory
   - Clone the file (for filesystems that support it)
   - Copy the file only if necessary
3. **Compression**: All substreams are compressed using Brotli
4. **Immutable file tracking**: rr tracks files that are assumed immutable to avoid duplicate storage

Sources: [src/TraceStream.cc:870-945](), [src/TraceStream.cc:1246-1315]()

## Conclusion

The rr trace format is a sophisticated system for efficiently storing recorded program executions. It uses a multi-file approach with specialized substreams for different types of data, along with modern serialization (Cap'n Proto) and compression (Brotli) technologies. The format is designed to balance storage efficiency with replay performance, enabling rr's powerful record-replay debugging capabilities.

Sources: [src/TraceStream.h:1-570](), [src/rr_trace.capnp:1-396]()

---

# Page: Replay

# Replay

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/AddressSpace.cc](src/AddressSpace.cc)
- [src/AddressSpace.h](src/AddressSpace.h)
- [src/Flags.h](src/Flags.h)
- [src/RecordCommand.cc](src/RecordCommand.cc)
- [src/RecordSession.h](src/RecordSession.h)
- [src/ReplaySession.cc](src/ReplaySession.cc)
- [src/ReplaySession.h](src/ReplaySession.h)
- [src/Session.cc](src/Session.cc)
- [src/Session.h](src/Session.h)
- [src/main.cc](src/main.cc)

</details>



This document describes the replay functionality in rr, which enables deterministic playback of recorded program executions. Replay allows users to debug programs by moving forward and backward through previously recorded traces, examining program state, and diagnosing issues. For information about how rr records program execution, see [Recording](#3).

## Overview

The replay system in rr faithfully reproduces a program's execution based on a previously recorded trace. During replay, rr reconstructs the exact sequence of instructions, memory states, system calls, and signals that occurred during recording. This deterministic replay enables powerful debugging capabilities, including:

- Moving forward and backward in the execution timeline
- Examining memory and register states at any point
- Setting breakpoints and watchpoints
- Debugging with GDB through rr's GDB server integration

Replay is deterministic by design, ensuring that replayed execution behaves exactly like the original recorded execution, even for multithreaded programs or those with non-deterministic behavior.

## Architecture

The following diagram illustrates the high-level architecture of the replay system:

```mermaid
graph TD
    User["User/GDB"] --> ReplayCmd["ReplayCommand"]
    ReplayCmd --> ReplaySession["ReplaySession"]
    
    ReplaySession --> TraceReader["TraceReader"]
    TraceReader --> TraceFiles["Trace Files"]
    
    ReplaySession --> Tasks["ReplayTask(s)"]
    Tasks --> AddressSpace["AddressSpace"]
    Tasks --> SyscallReplay["Syscall Replay"]
    Tasks --> SignalHandling["Signal Handling"]
    
    ReplaySession --> Timeline["Timeline Management"]
    Timeline --> Cloning["Checkpointing/Cloning"]
    
    ReplaySession --> GDBServer["GDB Server"]
    GDBServer --> Breakpoints["Breakpoints/Watchpoints"]
```

Sources:
- [src/ReplaySession.h:161-204]()
- [src/main.cc:234-279]()
- [src/AddressSpace.h:265-322]()

## Replay Session

The `ReplaySession` class is the central component of the replay system. It manages all aspects of replaying a recorded trace, including:

```mermaid
classDiagram
    class ReplaySession {
        +trace_reader() TraceReader
        +current_trace_frame() TraceFrame
        +current_task() ReplayTask*
        +replay_step() ReplayResult
        +clone() shr_ptr
        +clone_diversion() DiversionSession::shr_ptr
    }
    
    ReplaySession --|> Session
    ReplaySession --o ReplayTask : manages
    ReplaySession --o TraceReader : reads from
    ReplaySession --o EmuFs : uses
```

### Creating a Replay Session

A replay session is created from a trace directory:

```mermaid
sequenceDiagram
    participant User
    participant Cmd as ReplayCommand
    participant RS as ReplaySession
    
    User->>Cmd: Run "rr replay [trace-dir]"
    Cmd->>RS: create(trace_dir, flags)
    RS->>RS: Initialize trace_reader
    RS->>RS: Check environment compatibility
    RS->>RS: Spawn initial task
    RS->>RS: Map rr_page
    RS-->>Cmd: ReplaySession pointer
    Cmd->>RS: replay_step()
    RS-->>User: Interactive session
```

The creation process involves:
1. Reading the trace directory contents via `TraceReader`
2. Validating environment compatibility (CPU features, CPUID, etc.)
3. Creating the initial task that mirrors the original recorded program
4. Setting up necessary infrastructure like the rr_page for syscall handling

Sources:
- [src/ReplaySession.cc:212-287]()
- [src/ReplaySession.cc:407-429]()

## Replay Steps

Replay proceeds through a series of steps, each corresponding to a specific event in the trace:

| Step Type | Description |
|-----------|-------------|
| TSTEP_ENTER_SYSCALL | Enter a system call |
| TSTEP_EXIT_SYSCALL | Exit a system call with recorded result |
| TSTEP_DELIVER_SIGNAL | Deliver a recorded signal |
| TSTEP_PROGRAM_ASYNC_SIGNAL_INTERRUPT | Handle an asynchronous signal |
| TSTEP_FLUSH_SYSCALLBUF | Process buffered system calls |
| TSTEP_PATCH_SYSCALL | Apply a syscall patch |
| TSTEP_EXIT_TASK | Handle task termination |
| TSTEP_RETIRE | Finish processing current trace frame |

Each step is processed by the `replay_step()` method:

```mermaid
graph TD
    RS["replay_step()"] --> CT["current_step.action"]
    
    CT -->|"TSTEP_ENTER_SYSCALL"| ES["enter_syscall()"]
    CT -->|"TSTEP_EXIT_SYSCALL"| XS["exit_syscall()"]
    CT -->|"TSTEP_DELIVER_SIGNAL"| DS["emulate_deterministic_signal()"]
    CT -->|"TSTEP_FLUSH_SYSCALLBUF"| FS["flush_syscallbuf()"]
    CT -->|"Other steps"| OS["..."]
    
    ES --> RR["Return ReplayResult"]
    XS --> RR
    DS --> RR
    FS --> RR
    OS --> RR
```

The `replay_step()` method takes a `StepConstraints` parameter that controls how far to advance:
- `RUN_CONTINUE` - Continue until a breakpoint or significant event
- `RUN_SINGLESTEP` - Execute a single instruction
- `RUN_SINGLESTEP_FAST_FORWARD` - Optimization for repeating instructions

Sources:
- [src/ReplaySession.h:41-77]()
- [src/ReplaySession.h:282-295]()
- [src/ReplaySession.cc:292-466]()

## System Call Replay

System calls are a crucial part of replay. During recording, rr captures all system call inputs and outputs. During replay, it:

1. Sets up the same system call parameters
2. Uses breakpoints or ptrace to intercept system calls
3. Instead of executing the actual system call, applies the recorded effects
4. Updates memory and registers to match the recorded state

```mermaid
sequenceDiagram
    participant RS as ReplaySession
    participant RT as ReplayTask
    
    RS->>RT: enter_syscall()
    RT->>RT: Position at syscall entry
    RT->>RT: Apply syscall entry regs
    RT-->>RS: COMPLETE
    
    RS->>RT: exit_syscall()
    RT->>RT: apply_all_data_records_from_trace()
    RT->>RT: set_return_value_from_trace()
    RT->>RT: validate_regs()
    RT-->>RS: COMPLETE
```

For efficiency, some system calls are processed through a syscall buffer, which batches multiple syscalls together.

Sources:
- [src/ReplaySession.cc:668-763]()
- [src/ReplaySession.cc:572-640]()

## Memory Management

Replay carefully manages memory to ensure it matches the recorded state:

```mermaid
graph TD
    MM["Memory Management"] --> VM["Virtual Memory Mapping"]
    VM --> Map["map() - Create mappings"]
    VM --> Unmap["unmap() - Remove mappings"]
    VM --> Protect["protect() - Change permissions"]
    
    MM --> Validation["Memory Validation"]
    Validation --> Check["validate_process_memory()"]
    Validation --> Debug["debug_memory()"]
    
    MM --> EmuFs["Emulated Filesystem"]
    EmuFs --> FileAccess["File access emulation"]
```

Key aspects of memory management include:
1. Creating memory mappings that match the recording
2. Validating memory contents at key points
3. Using an emulated filesystem (EmuFs) to provide consistent file access

Sources:
- [src/AddressSpace.cc:819-860]()
- [src/ReplaySession.cc:34-45]()
- [src/AddressSpace.h:265-462]()

## Timeline Management

One of rr's key features is the ability to navigate through the execution timeline:

```mermaid
graph TD
    TM["Timeline Management"] --> CP["Checkpointing"]
    CP --> Clone["clone() - Create checkpoint"]
    CP --> Divert["clone_diversion() - Allow divergence"]
    
    TM --> Nav["Navigation"]
    Nav --> Step["replay_step() - Move forward"]
    Nav --> Tick["advance_to_ticks_target() - Move to specific point"]
```

Checkpointing creates a snapshot of the entire program state, allowing:
1. Returning to previous execution points without restarting replay
2. Supporting reverse-execution debugging
3. Creating "what-if" scenarios through diversion sessions

Sources:
- [src/ReplaySession.h:186-198]()
- [src/ReplaySession.cc:336-400]()

## Ensuring Deterministic Replay

For replay to be useful, it must be deterministic - it must follow exactly the same execution path as the recording. rr employs several techniques to ensure this:

```mermaid
graph TD
    DR["Deterministic Replay"] --> HV["Hardware Virtualization"]
    HV --> CF["CPUID Faulting"]
    HV --> XS["XSAVE State Management"]
    HV --> PT["Performance Counters"]
    
    DR --> SV["State Validation"]
    SV --> RV["Register Validation"]
    SV --> MV["Memory Validation"]
    
    DR --> DD["Divergence Detection"]
    DD --> RC["Register Comparison"]
    DD --> MC["Memory Checksums"]
    DD --> TC["Tick Counting"]
```

Specific measures include:
1. Validating register states against recorded values
2. Checking memory contents at key points
3. Counting and matching instruction execution counts
4. Handling hardware-specific features like CPUID and XSAVE
5. Detecting and reporting divergences

Sources:
- [src/ReplaySession.cc:142-209]()
- [src/ReplaySession.cc:526-561]()
- [src/ReplaySession.cc:863-938]()

## Integration with GDB

rr integrates with GDB through a GDB server implementation, allowing standard debugging operations:

```mermaid
sequenceDiagram
    participant GDB as "GDB"
    participant Server as "GDBServer"
    participant Session as "ReplaySession"
    participant Task as "ReplayTask"
    
    GDB->>Server: connect to rr
    Server->>Session: create clone for debugging
    
    GDB->>Server: set breakpoint
    Server->>Session: add_breakpoint()
    
    GDB->>Server: continue
    Server->>Session: replay_step(RUN_CONTINUE)
    
    loop until breakpoint
        Session->>Task: execute next step
    end
    
    Session-->>Server: breakpoint hit
    Server-->>GDB: stopped at breakpoint
```

This integration allows users to:
1. Set breakpoints and watchpoints
2. Examine and modify memory and registers
3. Step through code (forward and backward)
4. Use all standard GDB features

Sources:
- [src/Session.cc:274-341]()
- [src/Session.h:62-143]()

## Command Line Usage

The replay functionality is accessed through the `rr replay` command:

```
rr replay [OPTIONS] [TRACE_DIR]
```

Common options include:
- `--cpu-unbound` - Don't bind to a specific CPU
- `--asan` - Enable AddressSanitizer compatibility
- `--mark-stdio` - Mark stdio output with timestamps
- `--redirect-stdio` - Redirect trace's standard output

If `TRACE_DIR` is omitted, rr uses the latest trace.

Sources:
- [src/main.cc:234-279]()
- [src/ReplaySession.h:243-259]()

## Performance Considerations

Several factors affect replay performance:

1. **Address Space Optimization**
   - rr identifies memory regions that are never used during the trace
   - This information guides allocation decisions

2. **Syscall Buffering**
   - Batches system calls to reduce overhead
   - Replay must process these batched calls correctly

3. **Hardware Compatibility**
   - Performance counters must be available and compatible
   - CPU feature differences may require emulation

Sources:
- [src/ReplaySession.cc:69-140]()
- [src/ReplaySession.cc:493-515]()

## Conclusion

The replay mechanism is a core component of rr, enabling deterministic debugging by faithfully reproducing recorded executions. By precisely managing memory, system calls, and signals, it ensures that the replayed execution matches the recording exactly. This determinism is what enables rr's powerful debugging capabilities such as reverse execution, which would be impossible with traditional debugging tools.

---

# Page: Timeline Management

# Timeline Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/AddressSpace.cc](src/AddressSpace.cc)
- [src/AddressSpace.h](src/AddressSpace.h)
- [src/GdbServer.cc](src/GdbServer.cc)
- [src/GdbServer.h](src/GdbServer.h)
- [src/GdbServerConnection.cc](src/GdbServerConnection.cc)
- [src/GdbServerConnection.h](src/GdbServerConnection.h)
- [src/GdbServerRegister.h](src/GdbServerRegister.h)
- [src/RecordCommand.cc](src/RecordCommand.cc)
- [src/RecordSession.h](src/RecordSession.h)
- [src/ReplayCommand.cc](src/ReplayCommand.cc)
- [src/ReplaySession.cc](src/ReplaySession.cc)
- [src/ReplaySession.h](src/ReplaySession.h)
- [src/ReplayTimeline.cc](src/ReplayTimeline.cc)
- [src/ReplayTimeline.h](src/ReplayTimeline.h)
- [src/Session.cc](src/Session.cc)
- [src/Session.h](src/Session.h)
- [src/TargetDescription.cc](src/TargetDescription.cc)
- [src/TargetDescription.h](src/TargetDescription.h)

</details>



The timeline management system in rr allows users to navigate through the execution history of a recorded program, enabling powerful debugging capabilities such as reverse execution and efficient seeking to arbitrary points in a trace. This page describes how rr organizes, checkpoints, and navigates through replay timelines.

For information about general replay functionality, see [Replay](#4). For debugging interface details, see [Debugging Interface](#5).

## Core Concepts

The timeline management system is built around several key abstractions:

1. **Timeline** - A representation of the entire execution history of a recorded program
2. **Mark** - A precise point in time during replay that can be returned to
3. **Checkpoint** - A saved session state allowing efficient seeking to nearby points

```mermaid
flowchart TD
    subgraph "Replay Time"
        R1["ReplayTimeline"]
        M1["Mark 1<br>(with checkpoint)"]
        M2["Mark 2"]
        M3["Mark 3<br>(with checkpoint)"]
        M4["Mark 4"]
        
        R1 -->|"manages"| M1
        R1 -->|"manages"| M2
        R1 -->|"manages"| M3
        R1 -->|"manages"| M4
        
        M1 -->|"earlier"| M2 -->|"earlier"| M3 -->|"earlier"| M4
    end
    
    CS1["Checkpoint<br>Session"]
    CS3["Checkpoint<br>Session"]
    
    M1 -->|"references"| CS1
    M3 -->|"references"| CS3
```

Timeline management provides efficient time travel by:
- Creating checkpoints at strategic points in time
- Reusing checkpoints to avoid replaying from the beginning
- Finding the nearest checkpoint when seeking to an arbitrary point
- Determining the relative ordering of events

Sources: [src/ReplayTimeline.h:20-43](), [src/ReplayTimeline.h:52-81](), [src/ReplayTimeline.cc:78-91]()

## Timeline Architecture

The core of timeline management is the `ReplayTimeline` class, which manages a set of `ReplaySession` checkpoints and marks that correspond to different points in the same recording.

```mermaid
classDiagram
    class ReplayTimeline {
        -current: std::shared_ptr~ReplaySession~
        -marks: map~MarkKey, vector~shared_ptr~InternalMark~~~
        +mark() Mark
        +seek(Mark)
        +seek_to_mark(Mark)
        +add_checkpoint()
        +remove_checkpoint(Mark)
    }
    
    class ReplaySession {
        +shr_ptr clone()
        +replay_step(StepConstraints)
        +current_trace_frame()
        +current_frame_time()
        +current_step_key()
    }
    
    class Mark {
        +operator<(Mark)
        +operator==(Mark)
        +regs()
        +extra_regs()
        +time()
    }
    
    class MarkKey {
        +trace_time: FrameTime
        +ticks: Ticks
        +step_key: ReplayStepKey
    }
    
    ReplayTimeline --> "1" ReplaySession: owns current session
    ReplayTimeline --> "*" Mark: manages
    Mark --> MarkKey: contains
```

A `ReplayTimeline` is initialized with a `ReplaySession` and maintains a current session that can be controlled through the timeline APIs. It manages a collection of marks that can be used for navigation.

Sources: [src/ReplayTimeline.h:20-81](), [src/ReplayTimeline.cc:78-219]()

## Mark System

A Mark represents a precise point in time during replay. Each mark is identified by a `MarkKey` that combines:

1. **trace_time** - The trace frame time
2. **ticks** - The number of CPU ticks (retired conditional branches)
3. **step_key** - Information about the current execution step

The mark system provides:
- Efficient seeking to previously visited points in execution
- Ability to determine whether one point is before or after another
- Storage of register state and execution context

```mermaid
flowchart TD
    subgraph "Mark Structure"
        MK["MarkKey"] --> TT["trace_time: FrameTime"]
        MK --> TI["ticks: Ticks"]
        MK --> SK["step_key: ReplayStepKey"]
        
        M["Mark"] --> MK
        M --> R["Registers state"]
        M --> ER["Extra registers state"]
        M --> RAL["Return address list"]
    end
```

When creating a mark with `ReplayTimeline::mark()`, the system captures the current execution state, potentially creating a checkpoint for faster seeking later.

Sources: [src/ReplayTimeline.h:52-81](), [src/ReplayTimeline.cc:96-219]()

## Checkpoint Management

Checkpoints are complete snapshots of the program state that allow efficient seeking. The timeline manages checkpoints to balance memory usage with navigation performance.

Key checkpoint operations:
- Creating a checkpoint at the current position with `add_checkpoint()`
- Removing a checkpoint with `remove_checkpoint(Mark)`
- Automatically managing checkpoints based on access patterns

```mermaid
flowchart LR
    subgraph "Checkpoint Operations"
        C1["Create Checkpoint"] --> M1["Mark Point"]
        S1["Seek to Mark"] --> F1["Find Nearest Checkpoint"]
        F1 --> R1["Replay Forward to Target"]
    end
```

When seeking to a mark, the timeline:
1. Finds the closest checkpoint before the target
2. Clones that checkpoint's session
3. Replays forward to the target mark

Sources: [src/ReplayTimeline.cc:1092-1188](), [src/ReplayTimeline.cc:675-747](), [src/ReplaySession.h:372-401]()

## Navigation APIs

The timeline offers several methods for navigating through execution history:

| Method | Description |
|--------|-------------|
| `seek_to_mark(Mark)` | Navigate to a previously created mark |
| `seek_to_before(Mark)` | Navigate to the position just before a mark |
| `seek_to_ticks_target(FrameTime, Ticks)` | Navigate to a specific tick count at a frame |
| `seek_to_time(FrameTime)` | Navigate to a specific trace frame time |
| `seek_up_to_mark(Mark)` | Navigate toward a mark but stop if a watchpoint is hit |

Additionally, the timeline supports running in both forward and backward directions:

```mermaid
stateDiagram-v2
    [*] --> CurrentState
    
    state Navigation {
        CurrentState --> ForwardExecution: run_forward()
        CurrentState --> BackwardExecution: run_backward()
        
        ForwardExecution --> StopPoint: breakpoint/watchpoint hit
        BackwardExecution --> StopPoint: breakpoint/watchpoint hit
        
        StopPoint --> CurrentState: update current state
    }
    
    CurrentState --> [*]: session ends
```

Sources: [src/ReplayTimeline.cc:749-887](), [src/ReplayTimeline.cc:889-1090]()

## Lazy Navigation Optimization

To optimize performance, rr implements "lazy" navigation techniques that avoid unnecessary replaying of execution:

1. **Singlestep mark chains** - When singlestepping through code, marks are chained together to enable efficient reverse singlesteps
2. **No-watchpoint intervals** - Tracks intervals where no watchpoints have been hit to optimize reverse execution

```mermaid
flowchart TD
    M1["Mark A"] -->|"singlestep"| M2["Mark B"]
    M2 -->|"singlestep"| M3["Mark C"]
    
    subgraph "Lazy Reverse Singlestep"
        RS["reverse_singlestep(C)"] -->|"check mark chain"| FM["find_singlestep_before(C)"]
        FM --> RB["return Mark B directly"]
    end
```

This optimization is particularly important for debugger operations like reverse-next and reverse-step, which frequently use reverse singlestepping.

Sources: [src/ReplayTimeline.cc:254-288](), [src/GdbServer.cc:116-134]()

## Integration with Debugging

The `GdbServer` class integrates with the timeline system to provide time-travel debugging capabilities. When a debugging client requests operations like:

- Step backward/forward
- Continue backward/forward
- Set breakpoints/watchpoints

The GdbServer uses the timeline to implement these operations efficiently.

```mermaid
flowchart TD
    GDB["GDB Client"] <-->|"Remote Protocol"| GS["GdbServer"]
    GS -->|"uses"| RT["ReplayTimeline"]
    RT -->|"controls"| RS["ReplaySession"]
    
    subgraph "Debugging Commands"
        DC1["step/stepi"] --> RT1["Mark + Replay forward"]
        DC2["reverse-step/stepi"] --> RT2["Find previous mark"]
        DC3["continue"] --> RT3["run_forward()"]
        DC4["reverse-continue"] --> RT4["run_backward()"]
    end
```

Sources: [src/GdbServer.cc:87-134](), [src/GdbServer.h:84-87]()

## Performance Considerations

Timeline management has several important performance characteristics:

1. **Memory usage** - Each checkpoint consumes memory proportional to the process's address space
2. **Seeking speed** - Seeking to distant points can be slow if no nearby checkpoint exists
3. **Checkpoint creation cost** - Creating a checkpoint requires cloning the session state

The timeline balances these concerns by:
- Only creating checkpoints at strategic points
- Coalescing marks with the same key to avoid redundant states
- Using lazy navigation techniques where possible

Sources: [src/ReplayTimeline.cc:147-219](), [src/ReplayTimeline.cc:1092-1188]()

## Breakpoint and Watchpoint Handling

The timeline system manages breakpoints and watchpoints to ensure they're properly preserved when navigating through time:

```mermaid
flowchart TD
    subgraph "Breakpoint Management"
        AB["add_breakpoint()"] --> UBM["Update breakpoint map"]
        UBM --> AB1["Apply to current session"]
        
        RB["remove_breakpoint()"] --> UBM2["Update breakpoint map"]
        UBM2 --> RB1["Remove from current session"]
        
        S["seek_to_mark()"] --> RS["Reset session"]
        RS --> AB2["Reapply breakpoints"]
    end
```

When navigating through time, the timeline ensures that:
1. Breakpoints and watchpoints are preserved
2. Watchpoint hits are detected during navigation
3. Navigation stops at the appropriate points based on current breakpoints

Sources: [src/ReplayTimeline.cc:387-480]()

## Internal Structure

The timeline maintains several key data structures:

1. `marks` - A map from `MarkKey` to a vector of `InternalMark` pointers
2. `breakpoints` - A map from code address to breakpoint information
3. `checkpoints` - A set of marks that have associated checkpoints

The `InternalMark` structure contains:
- The `MarkKey` that identifies the mark
- Register state at that point
- Extra register state
- Return address list
- A reference to the checkpoint session (if any)

Sources: [src/ReplayTimeline.h:284-332](), [src/ReplayTimeline.h:30-48]()

## Relationship with ReplaySession

The timeline builds on `ReplaySession`'s ability to:
1. Clone a session state
2. Step through execution
3. Track execution progress

```mermaid
flowchart TD
    subgraph "Timeline and Session Interaction"
        RT["ReplayTimeline"] -->|"owns"| CS["Current Session"]
        RT -->|"manages"| M["Marks"]
        M -->|"may reference"| CPS["Checkpoint Sessions"]
        
        subgraph "Session Operations"
            S1["clone()"]
            S2["replay_step()"]
            S3["current_trace_frame()"]
        end
        
        RT -->|"uses"| S1
        RT -->|"uses"| S2
        RT -->|"uses"| S3
    end
```

Sources: [src/ReplaySession.h:283-292](), [src/ReplaySession.h:372-401](), [src/ReplayTimeline.cc:78-91]()

---

# Page: Deterministic Replay

# Deterministic Replay

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/AddressSpace.cc](src/AddressSpace.cc)
- [src/AddressSpace.h](src/AddressSpace.h)
- [src/PerfCounters.cc](src/PerfCounters.cc)
- [src/PerfCounters.h](src/PerfCounters.h)
- [src/PerfCounters_aarch64.h](src/PerfCounters_aarch64.h)
- [src/PerfCounters_x86.h](src/PerfCounters_x86.h)
- [src/RecordCommand.cc](src/RecordCommand.cc)
- [src/RecordSession.h](src/RecordSession.h)
- [src/ReplaySession.cc](src/ReplaySession.cc)
- [src/ReplaySession.h](src/ReplaySession.h)
- [src/Session.cc](src/Session.cc)
- [src/Session.h](src/Session.h)
- [src/counters-test/counters.cc](src/counters-test/counters.cc)

</details>



## Purpose and Scope

This page describes rr's deterministic replay subsystem, which ensures that program execution during replay exactly matches what happened during recording. Deterministic replay is the core capability that enables rr's debugging features, allowing bugs to be reliably reproduced and analyzed. It ensures that the same instructions execute in the same order, with identical register and memory states at each point in the execution.

For information about the recording process itself, see [Recording](#3).

## Overview of Replay Mechanics

During replay, rr reads the trace file created during recording and ensures that the replayed program follows the same execution path. This involves several key mechanisms:

```mermaid
flowchart TD
    subgraph "Replay Process"
        TraceReader["TraceReader"]
        ReplaySession["ReplaySession"]
        ReplayTask["ReplayTask"]
        PerfCounters["PerfCounters"]
        VM["AddressSpace"]
        
        TraceReader --> |"reads events"| ReplaySession
        ReplaySession --> |"controls"| ReplayTask
        ReplayTask --> |"uses"| PerfCounters
        ReplayTask --> |"has"| VM
        
        PerfCounters --> |"enforces timing"| ReplayTask
        VM --> |"maps memory"| ReplayTask
    end
    
    TraceFile[("Trace\nFiles")]
    TraceFile --> TraceReader
```

Sources: [src/ReplaySession.cc](), [src/ReplaySession.h](), [src/AddressSpace.h](), [src/PerfCounters.h]()

### Key Elements

1. **Performance Counters (Ticks)**: Hardware performance counters measure progress through the program by counting CPU events (typically retired conditional branches). These counts, called "ticks," are recorded and then used during replay to ensure execution follows the same path.

2. **Trace Frames**: The recording is split into frames, each representing a key event like a syscall or signal. Replay must reproduce each frame exactly.

3. **Memory and Register State**: At key points, rr validates that register and memory states match what was recorded, ensuring replay fidelity.

4. **Syscall Interception**: Most syscalls aren't actually re-executed during replay. Instead, their effects are simulated based on the recorded results.

5. **Signal Delivery**: Asynchronous signals are delivered at exactly the same point in execution (measured by tick count) as during recording.

## Ticks: The Foundation of Determinism

Ticks are rr's fundamental unit for measuring execution progress. They are critical for ensuring deterministic replay by providing a consistent way to track how far execution has progressed.

```mermaid
flowchart LR
    subgraph "Ticks Implementation"
        direction LR
        TN["TicksNotification"] --> |"triggers at"| TargetTicks["Target Ticks Count"]
        Skid["Skid Buffer"] --> |"compensates for"| CPU["CPU Counter Imprecision"]
        PerfEvent["Hardware Performance Event"] --> |"increments"| TickCount["Tick Counter"]
    end
    
    subgraph "Semantics Options"
        direction TB
        RCB["TICKS_RETIRED_CONDITIONAL_BRANCHES"]
        TB["TICKS_TAKEN_BRANCHES"]
    end
    
    PerfEvent --- RCB
    PerfEvent --- TB
```

Sources: [src/PerfCounters.cc:494-515](), [src/PerfCounters.h:29-32]()

### Performance Counter Selection

- During replay, the same type of performance counter must be used as during recording.
- rr supports two tick semantics:
  - `TICKS_RETIRED_CONDITIONAL_BRANCHES`: Counts conditional branches that have completed execution
  - `TICKS_TAKEN_BRANCHES`: Counts branches that were taken (excluding interrupts)

### Handling Imprecision

Hardware performance counters don't always trigger at exactly the requested count:

- rr uses a "skid" buffer to account for this imprecision, stopping slightly before the target count
- The remaining distance is covered through careful stepping
- If execution overshoots the target point, rr reports an error because determinism is compromised

```cpp
// From PerfCounters.cc - shows how rr handles the skid to approach target counts
static bool compute_ticks_request(
    ReplayTask* t, const ReplaySession::StepConstraints& constraints,
    TicksRequest* ticks_request) {
  *ticks_request = RESUME_UNLIMITED_TICKS;
  if (constraints.ticks_target > 0) {
    Ticks ticks_period =
        constraints.ticks_target - t->hpc.skid_size() - t->tick_count();
    if (ticks_period <= 0) {
      // Behave as if we actually executed something. Callers assume we did.
      t->clear_wait_status();
      return false;
    }
    // ...set request with skid compensation...
  }
  return true;
}
```

Sources: [src/ReplaySession.cc:494-515](), [src/PerfCounters.cc:129-179]()

## ReplaySession: The Replay Controller

`ReplaySession` is the central class that manages the replay process. It's responsible for coordinating all aspects of replay to ensure determinism.

```mermaid
classDiagram
    class ReplaySession {
        TraceReader trace_in
        TraceFrame trace_frame
        ReplayTraceStep current_step
        Ticks ticks_at_start_of_event
        
        replay_step(constraints)
        cont_syscall_boundary()
        enter_syscall()
        exit_syscall()
        continue_or_step()
    }
    
    class Session {
        TaskMap task_map
        AddressSpaceMap vm_map
    }
    
    class TraceReader {
        read_frame()
        read_mapped_region()
    }
    
    Session <|-- ReplaySession
    ReplaySession --> TraceReader
```

Sources: [src/ReplaySession.h:161-379](), [src/ReplaySession.cc:212-286]()

### Key Components

- **TraceReader**: Reads events and data from the trace file
- **TraceFrame**: The current frame being replayed
- **current_step**: Describes the next action to take in replay
- **Tasks**: Track the running processes/threads being replayed

### Replay Process Steps

The core of the replay process is controlled by the `replay_step` method, which determines how execution should proceed:

1. **Initialize**: Set up data from the trace
2. **Execute**: Run the program according to the current step
3. **Validate**: Ensure state matches recording
4. **Advance**: Move to the next trace frame

Different steps have specific handlers:

- `TSTEP_ENTER_SYSCALL` / `TSTEP_EXIT_SYSCALL`: Handle syscall entry/exit
- `TSTEP_DETERMINISTIC_SIGNAL`: Deliver a deterministic signal
- `TSTEP_PROGRAM_ASYNC_SIGNAL_INTERRUPT`: Inject an asynchronous signal at the correct point
- `TSTEP_FLUSH_SYSCALLBUF`: Process batched syscalls from the syscall buffer

Sources: [src/ReplaySession.cc:41-123](), [src/ReplaySession.h:41-77]()

## Syscall Replay

Syscalls present a major challenge for deterministic replay, as their behavior may depend on external state. rr handles this by not actually executing most syscalls during replay.

```mermaid
flowchart TD
    SyscallEvent["Syscall TraceFrame"]
    SyscallEvent --> |"read by"| ReplaySession
    
    ReplaySession --> |"replays syscall"| A{"Is syscall\ndeterministic?"}
    
    A -->|"Yes"| ExecuteSyscall["Execute Real Syscall"]
    A -->|"No"| B[/"Emulate Syscall"/]
    
    ExecuteSyscall --> ValidateResults["Validate Results"]
    B --> ApplyRecordedState["Apply Recorded State"]
    
    ApplyRecordedState --> |"applies"| MemoryChanges["Memory Changes"]
    ApplyRecordedState --> |"sets"| RegisterChanges["Register State"]
```

Sources: [src/ReplaySession.cc:648-763]()

### Syscall Handling Types

1. **Emulated Syscalls**: Most syscalls aren't actually executed. Instead, rr:
   - Sets the registers to the values recorded after the syscall
   - Applies any memory changes that were recorded
   - This ensures the results are exactly the same, even for non-deterministic syscalls

2. **Executed Syscalls**: Some syscalls are safe to re-execute because:
   - They're completely deterministic (e.g., `getpid()`)
   - They're necessary for replay to function (e.g., some memory management)

### Syscall Boundary Management

The code in `cont_syscall_boundary` handles the process of replaying up to a syscall boundary:

```cpp
// From ReplaySession.cc
Completion ReplaySession::cont_syscall_boundary(
    ReplayTask* t, const StepConstraints& constraints) {
  TicksRequest ticks_request = RESUME_UNLIMITED_TICKS;
  if (constraints.ticks_target <= trace_frame.ticks()) {
    if (!compute_ticks_request(t, constraints, &ticks_request)) {
      return INCOMPLETE;
    }
  }
  
  // Resume execution until we reach syscall boundary or hit ticks_request
  ResumeRequest resume_how =
      constraints.is_singlestep() ? RESUME_SYSEMU_SINGLESTEP : RESUME_SYSEMU;
  bool ok = t->resume_execution(resume_how, RESUME_WAIT_NO_EXIT, ticks_request);
  // ...handle result...
}
```

Sources: [src/ReplaySession.cc:573-640]()

## Deterministic Signal Handling

Signals, especially asynchronous ones, are a significant challenge for deterministic replay because they can occur at unpredictable times during recording.

```mermaid
flowchart TD
    Record["Recording Phase"] --> |"records"| SignalEvent["Signal Event with\nTick Count"]
    SignalEvent --> |"stored in"| TraceFrame["Trace Frame"]
    
    TraceFrame --> |"read during"| Replay["Replay Phase"]
    Replay --> |"sets up"| TickTarget["Tick Count Target"]
    
    TickTarget --> |"triggers at"| DeliverSignal["Deliver Signal"]
    DeliverSignal --> |"matched with"| RecordedSignalState["Recorded Signal State"]
```

Sources: [src/ReplaySession.cc:389-410]()

### Signal Replay Process

1. **Deterministic Timing**: Signals are delivered at exactly the same instruction (measured by tick count) as during recording
2. **Hardware Counters**: Performance counters are programmed to interrupt at the specific tick count when a signal occurred
3. **State Restoration**: Signal information (siginfo_t) is restored from the recording
4. **Register Synchronization**: Program registers are verified to match the recording before delivering the signal

The key method for handling this is `emulate_signal_delivery`:

```cpp
// From ReplaySession.cc
Completion ReplaySession::emulate_signal_delivery(ReplayTask* t) {
  // ...
  t->set_siginfo(current_trace_frame().event().Signal().siginfo);
  // ...restore registers...
  // ...check consistency...
}
```

Sources: [src/ReplaySession.cc:389-410]()

## Memory Management and Validation

Ensuring memory states match between recording and replay is critical for determinism.

```mermaid
flowchart TD
    TraceReader --> |"reads"| RecordedMappings["Recorded Memory Mappings"]
    RecordedMappings --> |"used to create"| ReplayMappings["Replay Memory Maps"]
    
    subgraph "Memory Validation"
        MemoryCheckpoints["Memory Checkpoints"] --> |"compared with"| CurrentMemory["Current Memory State"]
        CurrentMemory --> |"validates"| ChecksumValidation["Checksum Validation"]
    end
    
    ReplaySession --> |"performs"| MemoryValidation["Memory Validation"]
    MemoryValidation --> MemoryCheckpoints
```

Sources: [src/ReplaySession.cc:34-45](), [src/AddressSpace.h:262-321]()

### Address Space Replication

- Memory mappings from the recording must be exactly reproduced
- Special handling for the kernel vsyscall/vdso pages that might differ between record and replay

### Memory Validation

- At key points, memory checkpoints in the trace are compared against the current state
- Memory checksums validate that memory contents match
- Debug output is provided when memory diverges, helping identify determinism failures

```cpp
// This function validates memory contents against the recording
static void debug_memory(ReplayTask* t) {
  FrameTime current_time = t->current_frame_time();
  if (should_dump_memory(t->current_trace_frame().event(), current_time)) {
    dump_process_memory(t, current_time, "rep");
  }
  if (t->session().done_initial_exec() &&
      should_checksum(t->current_trace_frame().event(), current_time)) {
    /* Validate the checksum we computed during the
     * recording phase. */
    validate_process_memory(t, current_time);
  }
}
```

Sources: [src/ReplaySession.cc:34-45]()

## Error Detection and Handling

rr has robust mechanisms to detect and report when replay diverges from the recording.

### Types of Divergence

1. **Register State Mismatch**: Values in CPU registers don't match the recording
2. **Memory State Mismatch**: Memory contents differ from the recording
3. **Tick Count Overrun**: Execution progresses past the target tick count
4. **Unexpected Signals**: Signals received during replay that weren't in the recording

### Error Reporting

When a divergence is detected, rr provides detailed diagnostic information:

```cpp
// Guard against executing too many instructions
static void guard_overshoot(ReplayTask* t, const Registers& target_regs,
                          Ticks target_ticks, Ticks remaining_ticks,
                          const Registers* closest_matching_regs) {
  if (remaining_ticks < 0) {
    // ...
    if (closest_matching_regs) {
      ASSERT(t, false) << "overshot target ticks=" << target_ticks << " by "
        << -remaining_ticks << "; target registers at ticks target mismatched: "
        << "replay != rec: " << t->regs().compare_with(*closest_matching_regs);
    } else {
      ASSERT(t, false) << "overshot target ticks=" << target_ticks << " by "
        << -remaining_ticks << "; target registers mismatched: "
        << "replay != rec: " << t->regs().compare_with(target_regs);
    }
  }
}
```

Sources: [src/ReplaySession.cc:862-886]()

## ReplayTimeline: Navigation Through Time

The ReplayTimeline (not shown in detail in the provided files) allows navigating through the recording by creating checkpoints that can be jumped to.

```mermaid
flowchart LR
    subgraph "Timeline Navigation"
        direction LR
        Trace[("Recording\nTrace")] --> Replay["Replay\nProcess"]
        Replay --> |"creates"| Checkpoint1["Checkpoint 1"]
        Replay --> |"creates"| Checkpoint2["Checkpoint 2"]
        Replay --> |"creates"| Checkpoint3["Checkpoint 3"]
        
        User["Debugger\nUser"] --> |"jumps to"| Checkpoint1
        User --> |"jumps to"| Checkpoint2
        User --> |"jumps to"| Checkpoint3
    end
```

Sources: [src/ReplaySession.h:186-192]()

### Checkpoint Creation

ReplaySession provides methods to clone the current execution state, which the timeline uses to create checkpoints:

```cpp
shr_ptr ReplaySession::clone();
bool ReplaySession::can_clone();
```

This allows:
- Creating snapshots of the entire execution state
- Supporting "time travel" debugging
- Enabling reverse execution by replaying from a checkpoint to a desired point

Sources: [src/ReplaySession.cc:348-372](), [src/ReplaySession.h:186-192]()

## Compatibility Concerns

For replay to work correctly, several system characteristics must match between recording and replay environments.

### CPU Features

The replay system checks for compatibility issues:

```cpp
static void check_xsave_compatibility(const TraceReader& trace_in) {
  if (!tracee_xsave_enabled(trace_in)) {
    // Tracee couldn't use XSAVE so everything should be fine.
    // If it didn't detect absence of XSAVE and actually executed an XSAVE
    // and got a fault then replay will probably diverge :-(
    return;
  }
  if (!xsave_enabled()) {
    // Replaying on a super old CPU that doesn't even support XSAVE!
    if (!Flags::get().suppress_environment_warnings) {
      fprintf(stderr, "rr: Tracees had XSAVE but XSAVE is not available "
              "now; Replay will probably fail because glibc dynamic loader "
              "uses XSAVE\n\n");
    }
    return;
  }
  // Check other compatibility...
}
```

- CPUID values need to match (or be emulated correctly)
- Performance counter types must be supported
- CPU features like XSAVE need to be compatible

Sources: [src/ReplaySession.cc:142-209]()

### Address Space Size

The virtual address space size must be compatible:

```cpp
void ReplaySession::check_virtual_address_size() const
{
  uint8_t virtual_address_size_needed = trace_in.max_virtual_address_size();
  if (virtual_address_size_supported(virtual_address_size_needed)) {
    return;
  }

  if (rr::Flags::get().force_things) {
    LOG(warn) << "Virtual address size is unsupported but forcing anyways.";
    return;
  }

  CLEAN_FATAL() << "The trace uses " << (uint32_t)virtual_address_size_needed <<
      " bit virtual addresses but this system does not support that size.";
}
```

Sources: [src/ReplaySession.cc:320-334]()

## Summary

Deterministic replay is the core capability that enables rr's powerful debugging features. By ensuring the exact reproduction of program execution down to the instruction level, rr makes bugs that are normally difficult to reproduce and debug become fully deterministic.

The replay system accomplishes this through careful management of:
- Hardware performance counters (ticks)
- Memory and register state
- Syscall effects
- Signal delivery
- CPU feature compatibility

These mechanisms work together to create a reliable debugging environment where you can step forward and backward through program execution with confidence that the state you're seeing exactly matches what happened during recording.

---

# Page: Debugging Interface

# Debugging Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/GdbServer.cc](src/GdbServer.cc)
- [src/GdbServer.h](src/GdbServer.h)
- [src/GdbServerConnection.cc](src/GdbServerConnection.cc)
- [src/GdbServerConnection.h](src/GdbServerConnection.h)
- [src/GdbServerRegister.h](src/GdbServerRegister.h)
- [src/ReplayCommand.cc](src/ReplayCommand.cc)
- [src/ReplayTimeline.cc](src/ReplayTimeline.cc)
- [src/ReplayTimeline.h](src/ReplayTimeline.h)
- [src/TargetDescription.cc](src/TargetDescription.cc)
- [src/TargetDescription.h](src/TargetDescription.h)

</details>



This page documents the GDB debugging interface in rr, which enables powerful interactive debugging of recorded program executions. It explains how rr integrates with debuggers like GDB and LLDB through a GDB-compatible remote protocol server, how this server interacts with rr's replay system, and how advanced features like reverse execution are implemented.

For information about the command line interface for starting debugging sessions, see [Commands Interface](#5.2).

## Overview of the Debugging Architecture

The debugging interface in rr is built around the GDB remote protocol. When you replay a trace with debugging enabled, rr starts a GdbServer that establishes a connection with a debugger client (typically GDB or LLDB). The GdbServer acts as a bridge between the debugger and rr's replay system, translating debugger commands into operations on the replay timeline.

```mermaid
flowchart TD
    subgraph "Debugger Process"
        GDB["GDB/LLDB Client"]
    end
    
    subgraph "rr Process"
        GdbServer["GdbServer"]
        GdbServerConnection["GdbServerConnection"]
        ReplayTimeline["ReplayTimeline"]
        ReplaySession["ReplaySession"]
        
        GdbServer --> GdbServerConnection
        GdbServer --> ReplayTimeline
        ReplayTimeline --> ReplaySession
    end
    
    GDB <-->|"GDB Remote Protocol"| GdbServerConnection
```

At a high level, the debugging interface works as follows:

1. rr's `replay` command initializes a ReplaySession to replay the recorded execution
2. A GdbServer is created to control this session and expose it to a debugger
3. The GdbServer awaits a connection from a debugger client
4. Once connected, the debugger can control execution, set breakpoints, examine memory, etc.
5. The GdbServer translates these requests into operations on the ReplayTimeline
6. The ReplayTimeline manages navigating through the recorded execution

Sources: [src/GdbServer.h:25-323](), [src/ReplayCommand.cc:28-83]()

## Core Components

### GdbServer

The GdbServer class is the central component of the debugging interface. It:

1. Manages the connection with the debugger client
2. Processes debugging requests
3. Controls the ReplayTimeline to navigate the execution history
4. Implements breakpoints and watchpoints
5. Provides access to process memory and registers

```mermaid
classDiagram
    class GdbServer {
        +GdbServerConnection dbg
        +ReplayTimeline* timeline_
        +process_debugger_requests()
        +dispatch_debugger_request()
        +maybe_notify_stop()
        +add_breakpoint()
        +remove_breakpoint()
        +add_watchpoint()
        +remove_watchpoint()
    }
    
    class GdbServerConnection {
        +get_request()
        +notify_stop()
        +reply_get_regs()
        +reply_get_mem()
        +write_packet()
    }
    
    class ReplayTimeline {
        +current_session()
        +mark()
        +seek_to_mark()
        +replay_step_forward()
        +reverse_continue()
        +reverse_singlestep()
    }
    
    GdbServer --> "1" GdbServerConnection : uses
    GdbServer --> "1" ReplayTimeline : controls
```

Sources: [src/GdbServer.h:25-323](), [src/GdbServer.cc:65-157]()

### GdbServerConnection

The GdbServerConnection class handles the low-level details of the GDB remote protocol:

1. Establishes socket connections with the debugger client
2. Parses incoming request packets from the debugger
3. Formats response packets to send back to the debugger
4. Implements the GDB remote protocol command set

The connection maintains a socket with the debugger and handles the binary protocol encoding/decoding required by the GDB remote protocol.

Sources: [src/GdbServerConnection.h:39-596](), [src/GdbServerConnection.cc:62-151]()

### GdbRequest and Response Mechanism

Communication between the debugger and rr follows a request-response pattern:

```mermaid
sequenceDiagram
    participant GDB as GDB Client
    participant Conn as GdbServerConnection
    participant Server as GdbServer
    participant Timeline as ReplayTimeline
    
    GDB->>Conn: Send request packet
    Conn->>Conn: Parse packet into GdbRequest
    Conn->>Server: get_request()
    Server->>Server: process_debugger_requests()
    
    alt Memory request
        Server->>Timeline: Read memory
        Timeline-->>Server: Memory data
        Server->>Conn: reply_get_mem()
    else Register request
        Server->>Timeline: Get registers
        Timeline-->>Server: Register values
        Server->>Conn: reply_get_regs()
    else Continue request
        Server->>Timeline: replay_step_forward()
        Timeline-->>Server: Break status
        Server->>Conn: notify_stop()
    end
    
    Conn->>GDB: Send response packet
```

The `GdbRequest` class encapsulates the different types of requests that can come from the debugger, including:

- Memory access requests (read/write)
- Register access requests (read/write)
- Execution control (continue, step, etc.)
- Breakpoint and watchpoint management
- Miscellaneous information queries

Sources: [src/GdbServerConnection.h:99-457](), [src/GdbServer.cc:312-848]()

## Execution Control and Navigation

### ReplayTimeline Interface

The ReplayTimeline is a key abstraction that provides navigation capabilities over the recording. It allows:

1. Moving to specific points in the recorded execution
2. Creating and restoring checkpoints
3. Setting breakpoints and watchpoints
4. Stepping forward and backward through the execution

The ReplayTimeline maintains a collection of "marks" which represent specific states in the execution that can be navigated to. Some marks have associated checkpoints for efficient navigation.

```mermaid
flowchart TD
    subgraph "Timeline Navigation"
        GdbServer["GdbServer"]
        Timeline["ReplayTimeline"]
        
        GdbServer -->|"seek_to_mark()"| Timeline
        GdbServer -->|"replay_step_forward()"| Timeline
        GdbServer -->|"reverse_continue()"| Timeline
        GdbServer -->|"add_breakpoint()"| Timeline
        GdbServer -->|"add_watchpoint()"| Timeline
    
        subgraph "Marks and Checkpoints"
            M1["Mark A"]
            M2["Mark B (Checkpoint)"]
            M3["Mark C"]
            M4["Mark D (Checkpoint)"]
            M5["Mark E"]
        
            M1 --- M2
            M2 --- M3
            M3 --- M4
            M4 --- M5
        end
        
        Timeline --- M1
    end
```

Sources: [src/ReplayTimeline.h:28-510](), [src/ReplayTimeline.cc:80-141]()

### Breakpoints and Watchpoints

The debugging interface maps GDB breakpoints and watchpoints to the ReplayTimeline API. When a debugger sets a breakpoint, GdbServer:

1. Translates the breakpoint request into a ReplayTimeline breakpoint
2. When continuing execution, checks if the breakpoint is hit
3. Notifies the debugger when a breakpoint is triggered

Breakpoints are implemented in the ReplayTimeline by setting a hardware breakpoint in the current replay session. When a breakpoint triggers, execution stops and control returns to the GdbServer, which then notifies the debugger.

Watchpoints work similarly but monitor memory locations for changes instead of instruction addresses.

Sources: [src/GdbServer.cc:668-746](), [src/ReplayTimeline.cc:628-727]()

## Reverse Execution

One of rr's most powerful features exposed through the debugging interface is reverse execution. This allows stepping backward through the program's execution history.

```mermaid
flowchart LR
    subgraph "Forward Execution"
        RunFwd["RUN_CONTINUE"]
        StepFwd["RUN_SINGLESTEP"]
    end
    
    subgraph "Reverse Execution"
        RunRev["reverse_continue()"]
        StepRev["reverse_singlestep()"]
    end
    
    GDB["GDB Client"] -->|"continue"| RunFwd
    GDB -->|"step"| StepFwd
    GDB -->|"reverse-continue"| RunRev
    GDB -->|"reverse-step"| StepRev
    
    RunRev -->|"1. Find earlier mark"| ReplayTimeline
    RunRev -->|"2. Restore session"| ReplayTimeline
    RunRev -->|"3. Replay forward"| ReplayTimeline
    StepRev -->|"Similar but single step"| ReplayTimeline
```

Reverse execution works by:

1. Finding a mark earlier in the timeline than the current position
2. Restoring the replay session to that mark
3. Replaying forward until just before the target position
4. Reporting the stop to the debugger

For efficiency, the ReplayTimeline maintains a set of checkpoints that allow quickly jumping to earlier states without replaying from the beginning.

Sources: [src/ReplayTimeline.cc:211-254](), [src/ReplayTimeline.cc:397-459]()

## Diversion Sessions

The debugging interface supports "diversion sessions" which are used to evaluate expressions in the debugger without affecting the main replay session. When a debugger needs to execute code (e.g., for an expression evaluation), rr:

1. Creates a cloned "diversion" of the current replay session
2. Allows limited execution in this diversion
3. Captures the results to send back to the debugger
4. Discards the diversion session when done

This allows evaluating expressions without altering the position in the main replay session.

```mermaid
flowchart TD
    GDB["GDB"] -->|"Evaluate expression"| GdbServer
    
    subgraph "rr"
        GdbServer
        ReplayTimeline
        
        subgraph "Main Replay Session"
            Task1["Task"]
            Memory1["Memory"]
        end
        
        subgraph "Diversion Session"
            Task2["Task Copy"]
            Memory2["Memory Copy"]
        end
        
        GdbServer -->|"Create"| DiversionSession["Diversion Session"]
        GdbServer -->|"Execute code"| DiversionSession
        GdbServer -->|"Get result"| DiversionSession
        GdbServer -->|"Discard"| DiversionSession
        
        ReplayTimeline -->|"Clone"| DiversionSession
    end
```

Sources: [src/GdbServer.cc:869-976]()

## Target Description

The debugging interface provides information about the target architecture to GDB through target descriptions. These descriptions inform GDB about:

1. Available registers
2. Register sizes and types
3. Special features of the target architecture (e.g., AVX support)

Target descriptions are XML documents that follow the GDB target description format. The TargetDescription class generates these descriptions based on the target architecture and CPU features.

| Component | Purpose |
|-----------|---------|
| TargetDescription | Generates XML descriptions of the target for GDB |
| GdbServerRegister | Defines register mappings between rr and GDB |
| CPU feature flags | Indicate available CPU extensions (AVX, etc.) |

Sources: [src/TargetDescription.h:14-34](), [src/TargetDescription.cc:12-139](), [src/GdbServerRegister.h:11-324]()

## Request Processing Flow

The core of the debugging interface is the request processing loop in GdbServer:

```mermaid
flowchart TD
    Start["Start debugging session"] --> AwaitConnection["Await debugger connection"]
    AwaitConnection --> ProcessRequests["Process debugger requests"]
    
    ProcessRequests --> GetRequest["Get request from debugger"]
    GetRequest --> IsResume{"Is resume request?"}
    
    IsResume -->|"Yes"| ResumeExecution["Resume execution"]
    ResumeExecution --> CheckBreak["Check for breaks"]
    CheckBreak --> NotifyStop["Notify debugger of stop"]
    NotifyStop --> ProcessRequests
    
    IsResume -->|"No"| DispatchRequest["Dispatch request by type"]
    
    DispatchRequest --> MemReq["Memory request"]
    DispatchRequest --> RegReq["Register request"]
    DispatchRequest --> BreakpointReq["Breakpoint request"]
    DispatchRequest --> OtherReq["Other request"]
    
    MemReq --> HandleReq["Handle request"]
    RegReq --> HandleReq
    BreakpointReq --> HandleReq
    OtherReq --> HandleReq
    
    HandleReq --> SendResponse["Send response to debugger"]
    SendResponse --> ProcessRequests
    
    ProcessRequests --> IsDetach{"Is detach request?"}
    IsDetach -->|"Yes"| End["End debugging session"]
    IsDetach -->|"No"| ProcessRequests
```

The key methods in this flow are:
- `process_debugger_requests()`: The main loop processing requests
- `dispatch_debugger_request()`: Handles non-resume requests
- `debug_one_step()`: Handles resume requests
- `maybe_notify_stop()`: Notifies the debugger when execution stops

Sources: [src/GdbServer.cc:312-848](), [src/GdbServer.cc:113-305]()

## GDB Remote Protocol Support

The debugging interface implements the GDB remote protocol, which is a binary protocol for communicating between GDB and a remote target. The `GdbServerConnection` class handles the protocol details:

| Feature | Description |
|---------|-------------|
| Packet encoding/decoding | Parses binary packets from GDB and formats responses |
| Register access | Allows reading and writing target registers |
| Memory access | Allows examining and modifying target memory |
| Execution control | Supports continue, step, etc. commands |
| Breakpoints | Supports software and hardware breakpoints |
| Watchpoints | Supports read, write, and access watchpoints |
| Thread control | Allows selecting and querying threads |
| Extended features | Supports QStartNoAckMode, qXfer, etc. |

The protocol is implemented according to the GDB Remote Protocol specification, ensuring compatibility with GDB and other debuggers that support this protocol, like LLDB.

Sources: [src/GdbServerConnection.cc:119-201](), [src/GdbServerConnection.cc:348-410]()

## Integration with ReplayCommand

The debugging interface is usually initiated through the `replay` command in rr. The `ReplayCommand` class:

1. Parses command-line options related to debugging
2. Sets up the ReplaySession with appropriate settings
3. Creates and configures the GdbServer
4. Optionally launches a debugger client like GDB

Common command-line options for debugging include:
- `-g/--goto`: Start debugging at a specific event
- `-s/--dbgport`: Specify a port for the GDB server
- `-d/--debugger`: Specify the debugger executable to use

Sources: [src/ReplayCommand.cc:28-83](), [src/ReplayCommand.cc:490-606]()

---

# Page: GDB Server

# GDB Server

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/GdbServer.cc](src/GdbServer.cc)
- [src/GdbServer.h](src/GdbServer.h)
- [src/GdbServerConnection.cc](src/GdbServerConnection.cc)
- [src/GdbServerConnection.h](src/GdbServerConnection.h)
- [src/GdbServerRegister.h](src/GdbServerRegister.h)
- [src/ReplayCommand.cc](src/ReplayCommand.cc)
- [src/ReplayTimeline.cc](src/ReplayTimeline.cc)
- [src/ReplayTimeline.h](src/ReplayTimeline.h)
- [src/TargetDescription.cc](src/TargetDescription.cc)
- [src/TargetDescription.h](src/TargetDescription.h)

</details>



The GDB Server component in rr implements the GDB Remote Serial Protocol, enabling external debuggers like GDB and LLDB to connect to and control replay sessions. It serves as the critical bridge between the debugger and rr's replay functionality, translating debugger commands into operations on the replay timeline and communicating results back to the debugger.

## Architecture Overview

```mermaid
graph TD
    subgraph "External"
        Debugger["Debugger (GDB/LLDB)"]
    end

    subgraph "GDB Server"
        GdbConn["GdbServerConnection"]
        Server["GdbServer"]
    end

    subgraph "Replay Engine"
        Timeline["ReplayTimeline"]
        Session["ReplaySession"]
        Task["ReplayTask"]
    end

    Debugger <--> GdbConn
    GdbConn <--> Server
    Server --> Timeline
    Timeline --> Session
    Session --> Task
    
    Server --> |"Breakpoints/Watchpoints"| Timeline
    Server --> |"Register Access"| Task
    Server --> |"Memory Access"| Task
```

The GDB Server consists of two main components:

1. **GdbServerConnection**: Handles the low-level communication protocol with the debugger, parsing and formatting GDB remote protocol packets
2. **GdbServer**: Core server that processes debugger requests, manages the debugging session, and translates between GDB's model and rr's internal representation

Sources: [src/GdbServer.h:1-324](), [src/GdbServerConnection.h:1-329]()

## Communication Flow

```mermaid
sequenceDiagram
    participant Debugger as "Debugger (GDB/LLDB)"
    participant Connection as "GdbServerConnection"
    participant Server as "GdbServer"
    participant Timeline as "ReplayTimeline"
    participant Session as "ReplaySession"
    
    Debugger->>Connection: Send request packet
    Connection->>Server: Parse request (get_request)
    Server->>Timeline: Execute operation
    Note over Server,Timeline: e.g., set breakpoint, read memory
    Timeline->>Session: Access session state
    Session-->>Timeline: Return result
    Timeline-->>Server: Return result
    Server-->>Connection: Format response
    Connection-->>Debugger: Send response packet
```

Sources: [src/GdbServerConnection.cc:1-151](), [src/GdbServer.cc:306-357]()

## Key Components

### GdbServerConnection

The GdbServerConnection class is responsible for the low-level implementation of the GDB Remote Serial Protocol. It handles:

- Establishing socket connections with debugger clients
- Parsing incoming GDB protocol packets
- Formatting and sending response packets
- Maintaining connection state

```mermaid
classDiagram
    class GdbServerConnection {
        +await_connection(Task*, ScopedFd&, DebuggerType)
        +get_request()
        +notify_stop(ExtendedTaskId, int, vector~ThreadInfo~, string)
        +reply_get_regs(vector~GdbServerRegisterValue~)
        +reply_get_mem(vector~uint8_t~)
        -read_packet()
        -write_packet(char*)
        -write_binary_packet(char*, uint8_t*, ssize_t)
        -sock_fd: ScopedFd
        -req: GdbRequest
        -multiprocess_supported_: bool
        -swbreak_supported_: bool
        -hwbreak_supported_: bool
    }
```

The connection maintains state about the protocol capabilities negotiated with the debugger, including whether the debugger supports hardware breakpoints, software breakpoints, and multiprocess debugging.

Sources: [src/GdbServerConnection.h:39-119](), [src/GdbServerConnection.cc:62-160]()

### GdbServer

The GdbServer class provides the core functionality of the debugging server:

- Processing debugger requests from GdbServerConnection
- Managing breakpoints and watchpoints via ReplayTimeline
- Providing memory access to debugged processes
- Handling register access
- Managing task/thread selection
- Supporting diversion sessions for expression evaluation
- Notifying the debugger of events like breakpoints and signals

```mermaid
classDiagram
    class GdbServer {
        +serve_replay(shared_ptr~ReplaySession~, Target, bool*, DebuggerType, ConnectionFlags)
        +dispatch_debugger_request(Session&, GdbRequest&, ReportState)
        +maybe_notify_stop(Session&, GdbRequest&, BreakStatus&)
        +divert(ReplaySession&)
        -timeline_: ReplayTimeline*
        -apply_breakpoints_and_watchpoints()
        -remove_breakpoints_and_watchpoints()
        -dbg: unique_ptr~GdbServerConnection~
    }
```

Sources: [src/GdbServer.h:25-170](), [src/GdbServer.cc:65-166]()

## Request Processing

When a debugger sends a request, GdbServer processes it in `dispatch_debugger_request()`. This method handles a wide variety of request types, including:

| Request Type | Description | Implementation |
|-------------|-------------|----------------|
| Memory Access | Read/write program memory | `GET_MEM`, `SET_MEM` |
| Register Access | Read/write CPU registers | `GET_REG`, `SET_REG` |
| Breakpoints | Set/remove breakpoints | `SET_SW_BREAK`, `REMOVE_SW_BREAK` |
| Watchpoints | Set/remove watchpoints | `SET_WR_WATCH`, `REMOVE_WR_WATCH` |
| Thread Control | Select and manage threads | `GET_THREAD_LIST`, `SET_CONTINUE_THREAD` |
| Execution Control | Continue, step, etc. | `CONT` |
| Symbol Lookup | Access program symbols | `QSYMBOL` |
| File Operations | Access files | `FILE_OPEN`, `FILE_PREAD`, `FILE_CLOSE` |

Sources: [src/GdbServer.cc:313-487](), [src/GdbServer.cc:496-848]()

## Breakpoints and Watchpoints

The GDB Server handles breakpoint and watchpoint requests from the debugger by delegating to the ReplayTimeline:

```mermaid
flowchart LR
    GDB["Debugger"] -->|"Set Breakpoint"| GSC["GdbServerConnection"]
    GSC -->|"DREQ_SET_SW_BREAK"| GS["GdbServer"]
    GS -->|"add_breakpoint()"| RT["ReplayTimeline"]
    RT -->|"Adds to breakpoints map"| RT
    RT -->|"add_breakpoint() on VM"| AS["AddressSpace"]
```

Breakpoints can have conditions attached to them, which are implemented using the `GdbBreakpointCondition` class. When a breakpoint or watchpoint is hit, GdbServer evaluates its conditions to determine whether to notify the debugger.

Sources: [src/GdbServer.cc:206-235](), [src/GdbServer.cc:669-741]()

## Diversion Sessions

A unique feature of the GDB Server is support for "diversion sessions". These are temporary replay sessions created to satisfy debugger operations like evaluating expressions or executing code without affecting the main replay session state.

```mermaid
flowchart TD
    GDB["Debugger"]
    GS["GdbServer"]
    RS["Main ReplaySession"]
    DS["Diversion Session (clone)"]
    
    GDB -->|"Evaluate expression"| GS
    GS -->|"Clone session"| RS
    RS -->|"Returns clone"| DS
    GS -->|"Executes in"| DS
    DS -->|"Returns result"| GS
    GS -->|"Returns to GDB"| GDB
    
    style DS fill:#f9f,stroke:#333
```

The diversion session is a clone of the main session, and changes made to it (such as memory writes, register changes, or code execution) are contained within the diversion and do not affect the main replay session.

The `diverter_process_debugger_requests()` method handles requests within the diversion session, maintaining a reference count to track when the diversion should end.

Sources: [src/GdbServer.cc:869-976](), [src/GdbServer.h:140-155]()

## Register Handling

The GDB Server translates between GDB's register numbering scheme (defined in `GdbServerRegister.h`) and rr's internal register representation. The `get_reg()` and `set_reg()` functions handle this translation:

```mermaid
flowchart LR
    GDB["Debugger"] -->|"Read register"| GSC["GdbServerConnection"]
    GSC -->|"DREQ_GET_REG"| GS["GdbServer"]
    GS -->|"get_reg()"| GS
    GS -->|"read_register()"| Regs["Registers"]
    Regs -->|"Register value"| GS
    GS -->|"Register value"| GSC
    GSC -->|"Formatted response"| GDB
```

GdbServer also provides a `dispatch_regs_request()` method to handle bulk register access, which is used for commands like `g` (get all registers).

Sources: [src/GdbServer.cc:98-105](), [src/GdbServer.cc:133-141](), [src/GdbServerRegister.h:1-328]()

## Target Description

The GDB Server generates target descriptions for the debugger, which provide information about the architecture, available registers, and CPU features. The `TargetDescription` class handles this functionality:

```mermaid
classDiagram
    class TargetDescription {
        +TargetDescription(SupportedArch, uint32_t)
        +to_xml() string
        -arch: SupportedArch
        -target_features: vector~TargetFeature~
    }
    
    class TargetFeature {
        <<enumeration>>
        Core
        SSE
        Linux
        Segment
        AVX
        AVX512
        PKeys
        FPU
    }
```

The target description is generated as XML and sent to the debugger when requested, allowing the debugger to understand the target's capabilities and register layout.

Sources: [src/TargetDescription.h:1-34](), [src/TargetDescription.cc:1-139]()

## Session Management

The GdbServer integrates closely with the ReplayTimeline to navigate the recording and manage the debug session:

```mermaid
flowchart TD
    GS["GdbServer"]
    RT["ReplayTimeline"]
    RS["ReplaySession"]
    CP["Checkpoints"]
    
    GS -->|"mark()"| RT
    GS -->|"seek_to_mark()"| RT
    GS -->|"add_breakpoint()"| RT
    GS -->|"replay_step_forward()"| RT
    RT -->|"Manages"| RS
    RT -->|"Creates/uses"| CP
```

When the debugger requests execution (continue, step, etc.), GdbServer uses ReplayTimeline's navigation methods to move through the recording. Checkpoints are used to efficiently navigate to different points in the timeline.

Sources: [src/ReplayTimeline.h:88-94](), [src/GdbServer.cc:65-94]()

## Setting Up a Debug Session

Debug sessions are typically initiated through the `rr replay` command with appropriate flags. The sequence for setting up a debug session is:

```mermaid
sequenceDiagram
    participant User
    participant RR as "rr replay command"
    participant Server as "GdbServer"
    participant Debugger as "GDB/LLDB"
    
    User->>RR: rr replay [options]
    RR->>RR: Create ReplaySession
    RR->>RR: Create ReplayTimeline
    RR->>Server: Create GdbServer
    alt Auto-launch debugger
        RR->>Debugger: Launch GDB/LLDB
        Debugger->>Server: Connect to GdbServer
    else Manual connection
        Server->>Server: Listen for connection
        User->>Debugger: Start debugger manually
        Debugger->>Server: Connect to GdbServer
    end
    Server->>Server: Process debugger requests
```

The ReplayCommand class handles parsing command-line options and setting up the GdbServer accordingly.

Sources: [src/ReplayCommand.cc:491-553](), [src/ReplayCommand.cc:482-489]()

## Protocol Implementation

The GDB Server implements the GDB Remote Serial Protocol, a text-based protocol using packets of the form `$payload#checksum`. The main packet handling methods include:

- `read_packet()`: Reads and validates a packet from the socket
- `write_packet()`: Formats and sends a response packet
- `write_binary_packet()`: Sends binary data in an encoded format
- `get_request()`: Parses a packet into a structured GdbRequest object

Extension commands unique to rr are implemented via the `$qRRCmd` packet type, allowing rr-specific functionality to be accessed through the debugger.

Sources: [src/GdbServerConnection.cc:164-410](), [src/GdbServerConnection.cc:787-852]()

## Error Handling and Safety

The GDB Server includes several safety features:

1. It validates all debugger requests to ensure they reference valid tasks and resources
2. It prevents memory writes to the main replay session to maintain determinism (writes are only allowed in diversion sessions)
3. It handles debugger disconnection gracefully
4. It provides proper error responses to the debugger when requests cannot be fulfilled

Sources: [src/GdbServer.cc:533-563](), [src/GdbServerConnection.cc:164-194]()

---

# Page: Commands Interface

# Commands Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/Command.cc](src/Command.cc)
- [src/Command.h](src/Command.h)
- [src/DumpCommand.cc](src/DumpCommand.cc)
- [src/Flags.h](src/Flags.h)
- [src/HelpCommand.cc](src/HelpCommand.cc)
- [src/RecordCommand.h](src/RecordCommand.h)
- [src/main.cc](src/main.cc)
- [src/main.h](src/main.h)

</details>



This page documents the command-line interface of rr, detailing how commands are structured, registered, and processed. It covers the available commands, global options, and command-specific options. For information about the GDB server implementation that provides debugging capabilities, see [GDB Server](#5.1).

## Command Structure Overview

rr uses a command-based interface with the following general structure:

```
rr [global-options] <command> [command-options] [arguments]
```

If no explicit command is provided, rr will check if the first non-option argument is a directory. If it is, rr assumes the `replay` command, otherwise it assumes the `record` command.

```mermaid
flowchart TD
    User["User Input"] --> Parser["Command Parser"]
    Parser --> CheckCmd{"Command\nSpecified?"}
    CheckCmd -->|"Yes"| FindCmd["Find Command by Name"]
    CheckCmd -->|"No"| CheckDir{"Is First Arg\na Directory?"}
    CheckDir -->|"Yes"| ReplayCmd["Replay Command"]
    CheckDir -->|"No"| RecordCmd["Record Command"]
    FindCmd --> CmdObject["Command Object"]
    ReplayCmd --> CmdObject
    RecordCmd --> CmdObject
    CmdObject --> RunCmd["Run Command with Args"]
    RunCmd --> Result["Command Result"]
```

Sources: [src/main.cc:234-279](), [src/Command.cc:40-47]()

## Command Class Hierarchy

All commands in rr are implemented as classes derived from the base `Command` class. Each command class is responsible for parsing its own arguments and implementing its functionality.

```mermaid
classDiagram
    class Command {
        +const char* name
        +const char* help
        +run(args: vector~string~) int
        +print_help(out: FILE*)
        +static command_for_name(name: string) Command*
        +static print_help_all(out: FILE*)
        #Command(name: const char*, help: const char*)
    }
    
    Command <|-- RecordCommand
    Command <|-- ReplayCommand
    Command <|-- DumpCommand
    Command <|-- HelpCommand
    Command <|-- SourcesCommand
    
    class RecordCommand {
        +run(args: vector~string~) int
        +static get() RecordCommand*
    }
    
    class ReplayCommand {
        +run(args: vector~string~) int
        +static get() ReplayCommand*
    }
    
    class DumpCommand {
        +run(args: vector~string~) int
    }
    
    class HelpCommand {
        +run(args: vector~string~) int
    }
```

Sources: [src/Command.h:40-71](), [src/main.cc:258-278](), [src/RecordCommand.h:12-22](), [src/HelpCommand.cc:10-19]()

## Available Commands

rr provides several built-in commands for different aspects of record-and-replay debugging:

| Command | Description |
|---------|-------------|
| record  | Records the execution of a command |
| replay  | Replays a recorded execution |
| dump    | Dumps trace data in a human-readable format |
| help    | Displays help information for commands |
| sources | Lists source files referenced in a trace |

Commands are registered statically using the Command constructor which adds them to a global command list. The `command_for_name` function is used to find a command by name.

Sources: [src/Command.cc:31-38](), [src/DumpCommand.cc:38-52](), [src/HelpCommand.cc:22-24]()

## Command Registration and Retrieval

Commands are registered automatically when their static singleton instances are constructed. The registration process adds the command to a global list maintained by the Command class. Each command is identified by its name.

```mermaid
sequenceDiagram
    participant Static as "Static Initialization"
    participant Command as "Command Class"
    participant CommandList as "command_list"
    participant Main as "main()"
    
    Static->>Command: Command constructor
    Command->>CommandList: Add command to list
    Main->>CommandList: command_for_name(args[0])
    CommandList-->>Main: Return matching command
    Main->>Command: command->run(args)
```

Sources: [src/Command.cc:33-47](), [src/main.cc:264-278]()

## Option Parsing

rr uses a consistent option parsing mechanism for both global options and command-specific options. Options can be specified in short form (`-a`) or long form (`--option`). Some options require parameters, which can be provided in different ways:

- `-o value`
- `-o=value`
- `-ovalue`
- `--option value`
- `--option=value`

The `parse_option` method from the Command class handles option parsing for both global options and command-specific options.

```mermaid
flowchart TD
    StartParse["Begin Parsing"] --> CheckArgPresent{"Args Present?"}
    CheckArgPresent -->|"No"| EndParse["End Parsing"]
    CheckArgPresent -->|"Yes"| CheckIsOption{"Is Option?"}
    CheckIsOption -->|"No"| EndParse
    CheckIsOption -->|"Yes"| FindOption["Match Option in Spec"]
    FindOption --> CheckParam{"Has Parameter?"}
    CheckParam -->|"No"| ConsumeArg["Consume Arg"]
    CheckParam -->|"Yes"| CheckParamFormat{"Parameter\nFormat"}
    CheckParamFormat -->|"Separate"| ConsumeArgs["Consume 2 Args"]
    CheckParamFormat -->|"Joined"| ProcessJoined["Parse Joined Parameter"]
    ProcessJoined --> ConsumeArg
    ConsumeArg --> EndParse
    ConsumeArgs --> EndParse
```

Sources: [src/Command.cc:83-162](), [src/Command.h:22-34]()

## Global Options

Global options apply to all commands and are processed before command-specific options. These options control general rr behavior such as logging, resource paths, and warning suppression.

| Option | Description |
|--------|-------------|
| `--disable-cpuid-faulting` | Disable use of CPUID faulting |
| `--disable-ptrace-exit_events` | Disable use of PTRACE_EVENT_EXIT |
| `--resource-path=PATH` | Specify path for rr resources |
| `-A, --microarch=<NAME>` | Force specific microarchitecture |
| `-F, --force-things` | Force potentially unsafe operations |
| `-E, --fatal-errors` | Treat warnings as fatal |
| `-M, --mark-stdio` | Mark stdio with trace information |
| `-N, --version` | Print version and exit |
| `-S, --suppress-environment-warnings` | Suppress environment warnings |
| `--log=<spec>` | Set logging configuration |

Global options are parsed using the `parse_global_option` function, which modifies the global `Flags` singleton.

Sources: [src/main.cc:54-96](), [src/main.cc:125-220](), [src/Flags.h:19-96]()

## Command-Specific Options

Each command can define its own set of options. For example, the `dump` command supports options for controlling what information to include in the dump:

| Option | Description |
|--------|-------------|
| `-b, --syscallbuf` | Dump syscallbuf contents |
| `-e, --task-events` | Dump task events |
| `-m, --recorded-metadata` | Dump recorded data metadata |
| `-p, --mmaps` | Dump mmap data |
| `-r, --raw` | Use machine-parseable format |
| `-s, --statistics` | Dump trace statistics |
| `-t, --tid=<pid>` | Dump events for specific tid |

Command-specific options are processed by the command's `run` method, typically using the same `parse_option` mechanism used for global options.

Sources: [src/DumpCommand.cc:38-52](), [src/DumpCommand.cc:54-106]()

## Command Processing Flow

The following diagram shows the flow of command processing in rr:

```mermaid
flowchart TD
    Start["main()"] --> ParseGlobalOpts["Parse Global Options"]
    ParseGlobalOpts --> SpecialFlags{"Special\nFlags?"}
    SpecialFlags -->|"Show Version"| ShowVersion["Print Version"]
    SpecialFlags -->|"Show Commands"| ListCommands["List Commands"]
    SpecialFlags -->|"None"| CheckArgs{"Any Args?"}
    CheckArgs -->|"No"| PrintUsage["Print Usage"]
    CheckArgs -->|"Yes"| FindCommand["Find Command"]
    FindCommand --> CommandFound{"Command\nFound?"}
    CommandFound -->|"Yes"| RunCommand["Run Command"]
    CommandFound -->|"No"| CheckIsDir{"Is First Arg\nA Directory?"}
    CheckIsDir -->|"Yes"| UseReplay["Use Replay Command"]
    CheckIsDir -->|"No"| UseRecord["Use Record Command"]
    UseReplay --> RunCommand
    UseRecord --> RunCommand
    RunCommand --> End["Exit"]
    ShowVersion --> End
    ListCommands --> End
    PrintUsage --> End
```

Sources: [src/main.cc:234-279]()

## How to Implement a New Command

To implement a new command in rr, you need to:

1. Create a new class derived from `Command`
2. Define a static singleton instance of your command class
3. Implement the `run` method to process command-specific arguments and execute the command
4. Register the command by constructing it with a name and help text

For example, the `DumpCommand` is implemented as follows:

```
class DumpCommand : public Command {
public:
  virtual int run(vector<string>& args) override;

protected:
  DumpCommand(const char* name, const char* help) : Command(name, help) {}

  static DumpCommand singleton;
};

DumpCommand DumpCommand::singleton(
    "dump",
    " rr dump [OPTIONS] [<trace_dir>] [<event-spec>...]\n"
    "  Event specs can be either an event number like `127', or a range\n"
    "  like `1000-5000', or `end' for the last record in the trace.\n"
    "  By default, all events are dumped.\n"
    "  -b, --syscallbuf           dump syscallbuf contents\n"
    "  -e, --task-events          dump task events\n"
    "  -m, --recorded-metadata    dump recorded data metadata\n"
    "  -p, --mmaps                dump mmap data\n"
    "  -r, --raw                  dump trace frames in a more easily\n"
    "                             machine-parseable format instead of the\n"
    "                             default human-readable format\n"
    "  -s, --statistics           dump statistics about the trace\n"
    "  -t, --tid=<pid>            dump events only for the specified tid\n");
```

Sources: [src/DumpCommand.cc:28-52]()

## Handling Help and Documentation

rr provides a help system through the `help` command and the `-h` and `--help` options. When a command needs to display help, it calls its `print_help` method, which outputs the help text provided when the command was registered.

The global help system can list all available commands with their basic descriptions using `Command::print_help_all`.

Sources: [src/HelpCommand.cc:10-37](), [src/Command.cc:53-81](), [src/main.cc:98-115]()

---

# Page: Advanced Features

# Advanced Features

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/AutoRemoteSyscalls.cc](src/AutoRemoteSyscalls.cc)
- [src/AutoRemoteSyscalls.h](src/AutoRemoteSyscalls.h)
- [src/ExtraRegisters.cc](src/ExtraRegisters.cc)
- [src/ExtraRegisters.h](src/ExtraRegisters.h)
- [src/PerfCounters.cc](src/PerfCounters.cc)
- [src/PerfCounters.h](src/PerfCounters.h)
- [src/PerfCounters_aarch64.h](src/PerfCounters_aarch64.h)
- [src/PerfCounters_x86.h](src/PerfCounters_x86.h)
- [src/Registers.cc](src/Registers.cc)
- [src/Registers.h](src/Registers.h)
- [src/RerunCommand.cc](src/RerunCommand.cc)
- [src/counters-test/counters.cc](src/counters-test/counters.cc)

</details>



This document covers the extended capabilities of rr beyond the core record and replay functionality. These advanced features enable more sophisticated debugging workflows, improved performance, and support for various hardware architectures. For information about the fundamental concepts of rr, see [Core Concepts](#2).

## Performance Counters

rr utilizes hardware performance counters as a fundamental mechanism for capturing and replaying program execution. These counters track events like branch instructions that allow rr to measure program progress deterministically.

```mermaid
flowchart TD
    subgraph "PerfCounters Class"
        PC["PerfCounters"]
        TS["TicksSemantics"]
        PM["Performance Monitoring"]
        TS --> |"defines"| TCB["TICKS_RETIRED_CONDITIONAL_BRANCHES"]
        TS --> |"defines"| TTB["TICKS_TAKEN_BRANCHES"]
        PC --> |"manages"| PM
        PM --> |"tracks"| HPC["Hardware Performance Counters"]
        PM --> |"handles"| HB["Hardware-specific Bugs"]
    end
    
    subgraph "Architecture Support"
        AS["Architecture Detection"]
        MA["Microarchitecture Detection"]
        AS --> |"determines"| MA
        MA --> |"configures"| PC
    end
    
    subgraph "Counter Types"
        HPC --> |"uses"| TI["Ticks Interrupt Counter"]
        HPC --> |"uses"| TM["Ticks Measure Counter"]
        HPC --> |"uses"| TX["Transaction Counter"]
    end
```

### Ticks Semantics

rr defines two different types of "ticks" for measuring program execution progress:

1. **Retired Conditional Branches** - Counts instructions that evaluate a condition and branch accordingly
2. **Taken Branches** - Counts all taken branches (except interrupts, far branches, and returns)

The appropriate tick semantics are chosen based on the CPU's capabilities:

```cpp
static TicksSemantics default_ticks_semantics() {
  init_attributes();
  if (pmu_semantics_flags & PMU_TICKS_TAKEN_BRANCHES) {
    return TICKS_TAKEN_BRANCHES;
  }
  if (pmu_semantics_flags & PMU_TICKS_RCB) {
    return TICKS_RETIRED_CONDITIONAL_BRANCHES;
  }
  FATAL() << "Unsupported architecture";
  return TICKS_TAKEN_BRANCHES;
}
```

This approach ensures that rr can function correctly across different CPU architectures and generations.

Sources: [src/PerfCounters.cc:696-708](), [src/PerfCounters.h:29-32]()

### Microarchitecture Detection

rr detects the CPU microarchitecture to configure the appropriate performance counters, as different CPU models require different counter configurations:

```mermaid
flowchart LR
    subgraph "Microarchitecture Detection"
        X86["X86 Detection"] --> |"uses"| CPUID["CPUID instruction"]
        ARM["ARM Detection"] --> |"reads"| SYSFS["/sys/devices/.../midr_el1"]
        ARM --> |"fallback"| PROCFS["/proc/cpuinfo"]
    end
    
    subgraph "Microarchitecture Configuration"
        CPUID --> |"identifies"| INTEL["Intel CPUs"]
        CPUID --> |"identifies"| AMD["AMD CPUs"]
        SYSFS --> |"identifies"| AARCH64["ARM CPUs"]
        
        INTEL --> |"configures"| PMU_CONFIG["PMU Config\nEvent codes\nFlags\nSkid size"]
        AMD --> |"configures"| PMU_CONFIG
        AARCH64 --> |"configures"| PMU_CONFIG
    end
```

rr maintains a comprehensive database of CPU models and their specific performance counter requirements in the `pmu_configs` array. This includes:

- Event codes for tracking branches
- Skid size (how many instructions might execute after a counter overflow before the interrupt)
- Feature flags indicating hardware capabilities

Sources: [src/PerfCounters.cc:93-289](), [src/PerfCounters_x86.h:11-162](), [src/PerfCounters_aarch64.h:3-347]()

### Hardware Bug Mitigation

rr includes extensive code to detect and work around various CPU and virtualization bugs that could affect performance counter behavior, such as:

1. **KVM IN_TXCP bug** - Affects HLE/RTM transaction tracking
2. **Xen PMI bug** - Causes overcounting in performance monitoring
3. **AMD Zen SpecLockMap** - Requires disabling for correct operation
4. **Intel freeze_on_smi** - Setting required for maximum reliability on newer CPUs

For each potential issue, rr performs detection tests at startup and either employs workarounds or alerts the user about configuration problems.

Sources: [src/PerfCounters_x86.h:167-444](), [src/PerfCounters.cc:817-1051]()

## Remote Syscalls

The `AutoRemoteSyscalls` class provides a mechanism to execute syscalls in the context of a traced process. This is a powerful feature that allows rr to manipulate the target program's state by performing operations like memory mapping, file operations, and more.

```mermaid
flowchart TD
    subgraph "AutoRemoteSyscalls API"
        ARS["AutoRemoteSyscalls Class"]
        ARS --> |"provides"| SC["syscall()\nsyscall_base()"]
        ARS --> |"provides"| ISC["infallible_syscall()"]
        ARS --> |"provides"| MM["mmap/munmap helpers"]
        ARS --> |"provides"| FD["File descriptor transfer"]
    end
    
    subgraph "Syscall Execution Flow"
        SC --> |"sets up"| REGS["Target registers"]
        REGS --> |"jumps to"| ENTRY["Syscall entry point"]
        ENTRY --> |"executes"| SYSCALL["System call"]
        SYSCALL --> |"returns"| RESULT["Syscall result"]
        RESULT --> |"restores"| STATE["Original state"]
    end
    
    subgraph "Supporting Features"
        ARM["AutoRestoreMem"]
        SC --> |"uses"| ARM
        ARM --> |"preserves"| MEM["Memory contents"]
    end
```

### Making Remote Syscalls

The `AutoRemoteSyscalls` class provides different methods for executing syscalls:

1. `syscall()` - Basic remote syscall that returns the raw kernel result
2. `infallible_syscall()` - Aborts on any error
3. `infallible_syscall_if_alive()` - Handles the case where the target process dies

When making a remote syscall, rr:
1. Sets up the traced process's registers with syscall arguments
2. Points the instruction pointer to a specially prepared syscall instruction
3. Executes the syscall in the context of the target process
4. Captures the result and restores the original process state

Sources: [src/AutoRemoteSyscalls.cc:85-501](), [src/AutoRemoteSyscalls.h:94-266]()

### File Descriptor Management

A particularly advanced feature is the ability to transfer file descriptors between rr and the target process:

```mermaid
flowchart LR
    subgraph "rr Process"
        RFD["rr file descriptor"]
    end
    
    subgraph "Target Process"
        TFD["Target file descriptor"]
    end
    
    subgraph "Transfer Mechanisms"
        PIDFD["pidfd_getfd\n(Linux 5.6+)"]
        SCM["SCM_RIGHTS\nvia Unix socket"]
    end
    
    RFD --> |"send_fd()"| PIDFD
    PIDFD --> |"fast path"| TFD
    
    RFD --> |"fallback"| SCM
    SCM --> |"traditional path"| TFD
    
    TFD --> |"retrieve_fd()"| PIDFD
    PIDFD --> |"fast path"| RFD
    
    TFD --> |"fallback"| SCM
    SCM --> |"traditional path"| RFD
```

The code uses two methods for FD transfer:
1. Modern method - `pidfd_getfd` syscall (Linux 5.6+)
2. Traditional method - Unix domain socket with `SCM_RIGHTS` control messages

This allows rr to efficiently transfer file descriptors in both directions, enabling operations like injecting files into the target process.

Sources: [src/AutoRemoteSyscalls.cc:694-789](), [src/AutoRemoteSyscalls.h:232-257]()

## Register Management

rr provides a sophisticated register management system that supports multiple architectures (x86, x86_64, and ARM64) and handles the complexities of register access and manipulation.

```mermaid
flowchart TD
    subgraph "Registers Class Structure"
        RC["Registers Class"]
        RC --> |"contains"| UNION["Register Union"]
        UNION --> X86["x86 registers\nuser_regs_struct"]
        UNION --> X64["x86_64 registers\nuser_regs_struct"]
        UNION --> ARM64["ARM64 registers\nuser_regs_struct"]
    end
    
    subgraph "Register Access"
        RC --> |"provides"| GETTERS["Generic getters\narg1(), syscall_result(), etc."]
        RC --> |"provides"| SETTERS["Generic setters\nset_arg1(), set_ip(), etc."]
        RC --> |"implements"| MACRO["ARCH_SWITCH_CASE macro"]
        MACRO --> |"dispatches to"| ARCH_SPECIFIC["Architecture-specific code"]
    end
    
    subgraph "GDB Integration"
        RC --> |"supports"| GDB["GDB register access"]
        GDB --> |"reads via"| RR["read_register()"]
        GDB --> |"writes via"| WR["write_register()"]
    end
```

### Architecture-Independent Interface

The `Registers` class provides an architecture-independent interface for accessing and manipulating registers. Key features include:

1. **Unified register access** - Common methods like `ip()`, `sp()`, and `syscallno()` work across all architectures
2. **Architecture detection** - The class tracks which architecture it's representing
3. **Architecture-specific implementations** - Internally uses architecture-specific code paths

This design allows most of rr's code to be architecture-independent while still providing efficient access to architecture-specific details.

Sources: [src/Registers.h:54-530](), [src/Registers.cc:18-245]()

### Register Template System

The register system employs templates and macros to provide architecture-specific implementations with a common interface:

```cpp
#define RR_GET_REG(x86case, x64case, arm64case)                                \
  ARCH_SWITCH_CASE(uint64_t,                                                   \
    return (uint32_t)u.x86regs.x86case,                                        \
    return u.x64regs.x64case,                                                  \
    return u.arm64regs.arm64case)
```

This approach enables code like:

```cpp
remote_code_ptr ip() const { return RR_GET_REG(eip, rip, pc); }
```

which provides a uniform interface while generating efficient, architecture-specific code.

Sources: [src/Registers.h:127-180](), [src/Registers.cc:67-169]()

### Register Comparison and Validation

rr includes sophisticated register comparison logic for verifying that register values match between record and replay:

1. **Architecture-specific comparison** - Different rules for each architecture
2. **Register masks** - Some bits in registers are ignored for comparison
3. **Special handling** - Certain registers like `orig_eax` have special comparison rules

This system ensures that record and replay execution remain in sync while tolerating expected differences in certain register bits.

Sources: [src/Registers.cc:321-394](), [src/Registers.h:446-478]()

## Extra Registers

The `ExtraRegisters` class manages registers not included in the main register set, such as floating-point and vector registers (e.g., x87 FPU, SSE, AVX, ARM NEON).

```mermaid
flowchart TD
    subgraph "ExtraRegisters Class"
        ER["ExtraRegisters"]
        ER --> |"manages"| FORMAT["Register Format"]
        FORMAT --> XSAVE["XSAVE Format\n(x86/x86_64)"]
        FORMAT --> NTFPR["NT_FPR Format\n(ARM64)"]
    end
    
    subgraph "Register Types"
        XSAVE --> |"contains"| ST["x87 ST0-ST7"]
        XSAVE --> |"contains"| XMM["XMM0-XMM15"]
        XSAVE --> |"contains"| YMM["YMM0-YMM15"]
        XSAVE --> |"contains"| ZMM["ZMM0-ZMM31"]
        XSAVE --> |"contains"| OPMASK["K0-K7 (AVX-512)"]
        NTFPR --> |"contains"| NEON["NEON Registers\nV0-V31"]
    end
    
    subgraph "Operations"
        ER --> |"provides"| READ["read_register()"]
        ER --> |"provides"| WRITE["write_register()"]
        ER --> |"provides"| XINUSE["read_xinuse()"]
        ER --> |"provides"| COMPARE["compare_with()"]
    end
```

### XSAVE Format Support

For x86/x86_64, rr uses the XSAVE/FXSAVE format to manage extended registers:

1. **FXSAVE area** - First 512 bytes contain FPU, MMX, and XMM registers
2. **XSAVE extensions** - Additional areas for YMM, ZMM, and opmask registers
3. **Feature detection** - Uses XSAVE header to determine which register sets are in use

The code includes a detailed understanding of the XSAVE layout and can navigate its complex structure to access specific registers.

Sources: [src/ExtraRegisters.cc:17-316](), [src/ExtraRegisters.h:29-71]()

### ARM64 Floating-Point Support

For ARM64, rr uses the NT_FPR format which contains:

1. **NEON vector registers** - V0-V31 (each 128 bits)
2. **FPSR and FPCR** - Floating-point status and control registers

The implementation includes mappings from GDB register numbers to the appropriate locations in the NT_FPR data structure.

Sources: [src/ExtraRegisters.cc:267-348](), [src/ExtraRegisters.h:60-65]()

### Register Access and Manipulation

The `ExtraRegisters` class provides methods to:

1. **Read specific registers** - Returns the value of a register by GDB register number
2. **Write specific registers** - Updates individual register values
3. **Compare register sets** - Determines if two sets of extra registers match
4. **Convert between formats** - Translates between different register formats as needed

This provides a complete interface for working with floating-point and vector registers during debugging.

Sources: [src/ExtraRegisters.cc:260-391](), [src/ExtraRegisters.h:104-146]()

## Intel Processor Trace

rr includes support for Intel Processor Trace (PT), a hardware feature that captures detailed control flow information at the instruction level.

```mermaid
flowchart TD
    subgraph "Intel PT Support"
        PT["PT Support"] --> |"maintains"| PTState["PTState Class"]
        PTState --> |"manages"| BUF["PT Buffer"]
        PTState --> |"uses"| PERF["perf_event API"]
        PTState --> |"collects"| DATA["PT Data Packets"]
    end
    
    subgraph "PT Collection Flow"
        PERF --> |"configures"| HW["Hardware PT"]
        HW --> |"generates"| AUX["AUX Buffer"]
        AUX --> |"processed by"| COPY["PT Copy Thread"]
        COPY --> |"stores in"| BUF
        BUF --> |"extracted via"| EXTRACT["extract_intel_pt_data()"]
    end
```

### PT Data Collection

Intel PT data is collected through these components:

1. **PTState** - Class that manages the PT data collection state
2. **PT perf event** - Uses the Linux perf_event API to configure PT collection
3. **PT copy thread** - Background thread that copies PT data from kernel buffers
4. **PT data storage** - Collected data is stored in memory buffers

This system allows rr to gather detailed trace data for advanced debugging scenarios without significant performance impact.

Sources: [src/PerfCounters.cc:783-907](), [src/PerfCounters.h:34-42](), [src/PerfCounters.h:71-82]()

### Memory Buffer Management

The PT implementation includes sophisticated buffer management:

1. **Large buffers** - Uses 8MB data buffer and 128MB AUX buffer for PT data
2. **Packet processing** - Handles various PT packet types (AUX, ITRACE_START, etc.)
3. **Error handling** - Detects and reports buffer overflows and other errors

This ensures that PT data is collected reliably and efficiently.

Sources: [src/PerfCounters.cc:783-907]()

## Rerun Command

The `RerunCommand` provides advanced replay capabilities beyond the basic `rr replay` command, offering detailed tracing and state inspection.

```mermaid
flowchart TD
    subgraph "Rerun Command Options"
        RC["RerunCommand"]
        RC --> |"supports"| TS["--trace-start"]
        RC --> |"supports"| TE["--trace-end"]
        RC --> |"supports"| SS["--singlestep"]
        RC --> |"supports"| ER["--event-regs"]
        RC --> |"supports"| FN["--function"]
        RC --> |"supports"| CP["Checkpoints"]
    end
    
    subgraph "Rerun Output Types"
        OUT["Output Options"]
        OUT --> EVENT["Event Data"]
        OUT --> ICOUNT["Instruction Count"]
        OUT --> IP["Instruction Pointer"]
        OUT --> TICKS["Ticks"]
        OUT --> FLAGS["CPU Flags"]
        OUT --> GP["General Purpose Registers"]
        OUT --> XMM["XMM Registers"]
        OUT --> YMM["YMM Registers"]
    end
    
    subgraph "Execution Flow"
        REPLAY["ReplaySession"] --> |"controlled by"| CMD["RunCommand"]
        CMD --> |"single-steps"| TASK["ReplayTask"]
        TASK --> |"monitored by"| TRACE["Trace Fields"]
        TRACE --> |"outputs"| FORMAT["Raw/Formatted Output"]
    end
```

### Advanced Replay Controls

The rerun command provides fine-grained control over replay execution:

1. **Start/End points** - Specify exact event numbers to begin and end tracing
2. **Singlestepping** - Step through each instruction during replay
3. **Register tracing** - Dump register values after each step or event
4. **Function execution** - Jump to a specific function address and execute it
5. **Checkpoint management** - Export and import execution state checkpoints

These capabilities enable detailed analysis of program execution not possible with standard debugging.

Sources: [src/RerunCommand.cc:43-59](), [src/RerunCommand.cc:95-168]()

### Trace Fields

The rerun command can output various types of trace data:

1. **Event information** - Type and details of each execution event
2. **Instruction counts** - Number of instructions executed
3. **Register values** - Contents of general-purpose, XMM, and YMM registers
4. **Ticks** - Hardware performance counter values

This data can be output in either human-readable or raw binary format, facilitating automated analysis.

Sources: [src/RerunCommand.cc:65-73](), [src/RerunCommand.cc:117-127]()

### Diversion Sessions

A particularly advanced feature is the ability to run "diversion functions" during replay:

1. **Creates a clone** of the replay session
2. **Sets up a call frame** with specified arguments
3. **Redirects execution** to a specified function address
4. **Single-steps** through the function execution
5. **Terminates** when a sentinel return address is reached

This allows for specialized analysis of specific functions in the context of a recorded execution.

Sources: [src/RerunCommand.cc:198-234](), [src/RerunCommand.cc:292-297]()

---

# Page: Performance Counters

# Performance Counters

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/PerfCounters.cc](src/PerfCounters.cc)
- [src/PerfCounters.h](src/PerfCounters.h)
- [src/PerfCounters_aarch64.h](src/PerfCounters_aarch64.h)
- [src/PerfCounters_x86.h](src/PerfCounters_x86.h)
- [src/counters-test/counters.cc](src/counters-test/counters.cc)

</details>



This document explains how rr uses hardware performance counters to achieve deterministic record and replay. Performance counters are a critical subsystem in rr that allow execution to be measured in deterministic "ticks" instead of non-deterministic wall-clock time.

For information about how these performance counters are integrated with the recording process, see [Recording](#3). For details about how they're used during replay, see [Replay](#4).

## Overview

Hardware performance counters are CPU features that allow counting specific hardware events such as instructions executed, branches taken, or cache misses. rr uses these counters to:

1. Track program execution progress in terms of "ticks" (specific CPU events)
2. Generate interrupts after a configurable number of ticks
3. Create deterministic execution points for record and replay

Using performance counters allows rr to make execution deterministic by tracking progress independently of timing variations, CPU frequency scaling, or other non-deterministic factors.

## Performance Counter Architecture

```mermaid
graph TD
    subgraph "rr Application"
        PC["PerfCounters Class"]
        TS["Task System"]
        RS["RecordSession/ReplaySession"]
    end
    
    subgraph "Kernel Space"
        PERF["perf_event_open"]
        INT["TIME_SLICE_SIGNAL"]
    end
    
    subgraph "Hardware"
        PMU["Performance Monitoring Unit"]
        CNTRS["Hardware Counters"]
    end
    
    PC -->|"configures"| PERF
    PERF -->|"programs"| PMU
    PMU -->|"controls"| CNTRS
    CNTRS -->|"overflow generates"| INT
    INT -->|"signals"| TS
    TS <-->|"uses"| PC
    RS -->|"controls"| TS
```

Sources:
- [src/PerfCounters.h:24-64]()
- [src/PerfCounters.cc:42-71]()

## Ticks Semantics

rr defines "ticks" as the fundamental unit of execution progress. The specific hardware events counted as ticks depend on the CPU architecture and are defined by the `TicksSemantics` enum:

```mermaid
graph TD
    TICKS["TicksSemantics"]
    RCB["TICKS_RETIRED_CONDITIONAL_BRANCHES"]
    TB["TICKS_TAKEN_BRANCHES"]
    
    TICKS -->|"x86 CPUs"| RCB
    TICKS -->|"ARM CPUs"| TB
    
    RCB -->|"counts"| COND["Conditional branches only"]
    TB -->|"counts"| ALL["All taken branches\n(incl. unconditional)"]
```

| Semantics | Description | Typical Architectures |
|-----------|-------------|----------------------|
| `TICKS_RETIRED_CONDITIONAL_BRANCHES` | Counts only retired conditional branches | Intel, AMD Zen |
| `TICKS_TAKEN_BRANCHES` | Counts all taken branches | AMD Family 15h, ARM Neoverse, ARM Cortex-A76+ |

Sources:
- [src/PerfCounters.h:29-32]()
- [src/PerfCounters.cc:697-708]()

## PMU Configuration

rr supports a wide range of CPU architectures by maintaining a database of PMU (Performance Monitoring Unit) configurations in the `PmuConfig` structure:

```mermaid
classDiagram
    class PmuConfig {
        CpuMicroarch uarch
        const char* name
        uint64_t rcb_cntr_event
        uint64_t minus_ticks_cntr_event
        uint64_t llsc_cntr_event
        uint32_t skid_size
        uint32_t flags
        const char* pmu_name
    }
    
    class perf_event_attrs {
        int bug_flags
        perf_event_attr ticks
        perf_event_attr minus_ticks
        perf_event_attr cycles
        perf_event_attr llsc_fail
        bool has_ioc_period_bug
        bool only_one_counter
    }
    
    PmuConfig --> perf_event_attrs : configures
```

Each CPU microarchitecture has specific event codes and configuration flags:

| Architecture | Event Code | Purpose | Flags |
|--------------|------------|---------|-------|
| Intel CPUs | 0x5101c4/0x5111c4 | BR_INST_RETIRED.CONDITIONAL | PMU_TICKS_RCB |
| AMD Zen | 0x5100d1 | RETIRED_CONDITIONAL_BRANCH_INSTRUCTIONS | PMU_TICKS_RCB |
| ARM Neoverse | 0x21 | BR_RETIRED | PMU_TICKS_TAKEN_BRANCHES |
| Apple M1/M2 | 0x90 | Branch instructions | PMU_TICKS_TAKEN_BRANCHES |

Sources:
- [src/PerfCounters.cc:180-289]()
- [src/PerfCounters.cc:50-69]()

## CPU Detection and Support

rr detects the CPU microarchitecture during initialization to select the appropriate PMU configuration:

```mermaid
flowchart TD
    A["init_attributes()"] --> B{"running_under_rr()?"}
    
    B -->|"yes"| C["Use emulated counters"]
    B -->|"no"| D["get_cpu_microarchs()"]
    
    D --> E["compute_cpu_microarchs()"]
    E --> F["Map to PmuConfig"]
    
    F --> G["Configure perf_event_attr"]
    G --> H["Initialize counter attributes"]
    
    C --> I["Ready for use"]
    H --> I
```

The detection process differs between architectures:
- On x86/x86_64: Uses CPUID instruction to identify CPU family/model
- On ARM/AArch64: Reads MIDR_EL1 register via sysfs or /proc/cpuinfo

Sources:
- [src/PerfCounters_x86.h:12-161]()
- [src/PerfCounters_aarch64.h:4-290]()
- [src/PerfCounters.cc:574-632]()

## The PerfCounters Class

The `PerfCounters` class provides the main interface for using performance counters:

```mermaid
classDiagram
    class PerfCounters {
        +PerfCounters(pid_t tid, int cpu_binding, TicksSemantics, Enabled, IntelPTEnabled)
        +start(Task* t, Ticks ticks_period)
        +stop(Task* t, Error* error)
        +close()
        +ticks_semantics()
        +ticks_interrupt_fd()
        -ScopedFd fd_ticks_measure
        -ScopedFd fd_ticks_interrupt
        -bool counting
    }
    
    PerfCounters --> Task : monitors
    PerfCounters --> PTState : optionally uses
    
    class PTState {
        +open(pid_t tid)
        +flush()
        +close()
        -ScopedFd pt_perf_event_fd
        -PerfCounterBuffers perf_buffers
    }
```

### Key Operations

1. **Initialization**: 
   - Creates a `PerfCounters` instance for each task being monitored
   - Determines appropriate ticks semantics based on CPU architecture

2. **Starting Counters**:
   - Configures counter with a specified period
   - Sets up signal delivery on overflow

3. **Stopping Counters**:
   - Reads current counter value
   - Disables counter interrupts

4. **Reading Ticks**:
   - Retrieves current counter value without stopping counting

Sources:
- [src/PerfCounters.h:53-69]()
- [src/PerfCounters.cc:915-996]()
- [src/PerfCounters.cc:1069-1128]()

## Counter Initialization and Configuration

When a `PerfCounters` instance is created and started, it goes through several steps to configure the hardware:

```mermaid
sequenceDiagram
    participant App as "rr Application"
    participant PC as "PerfCounters"
    participant PMU as "CPU PMU"
    
    App->>PC: PerfCounters(tid, cpu_binding, ticks_semantics)
    PC->>PC: get_pmu_index(cpu_binding)
    PC->>PC: init_attributes()
    App->>PC: start(task, ticks_period)
    PC->>PC: check_pmu()
    PC->>PC: check_for_bugs()
    PC->>PMU: perf_event_open()
    PC->>PMU: Configure period
    PC->>PMU: Set signal delivery
    PC->>App: Ready for counting
```

The initialization process:
1. Detects CPU microarchitecture
2. Loads appropriate PMU configuration
3. Checks for CPU-specific bugs
4. Configures file descriptors for performance counters
5. Sets up asynchronous signal delivery

Sources:
- [src/PerfCounters.cc:720-733]()
- [src/PerfCounters.cc:915-996]()
- [src/PerfCounters.cc:323-416]()

## Handling Skid and Bugs

Performance counters have limitations that rr must handle:

### Skid

"Skid" refers to the delay between a counter overflowing and the interrupt being delivered. During this period, additional instructions may execute:

```mermaid
graph TD
    A["Counter = Period - 1"] --> B["Counter = Period"]
    B --> C["Counter Overflows"]
    C --> D["CPU Pipeline Drains"]
    D --> E["Interrupt Delivered"]
    
    C -->|"Skid"| E
    
    style C fill:white
    style E fill:white
```

Each CPU microarchitecture defines a maximum expected skid. For example:
- Intel CPUs: ~100-125 ticks
- AMD Zen: ~10,000 ticks
- ARM: ~1,000-10,000 ticks

### CPU-Specific Bugs

rr detects and works around various CPU and virtualization bugs:

1. **KVM in_txcp bug**: Affects Hardware Lock Elision counting
2. **Xen PMI bug**: Can cause overcounting with PMU virtualization
3. **AMD Zen SpecLockMap**: Requires specific CPU configuration
4. **IOC Period bug**: Some CPUs enforce a minimum counter period

Sources:
- [src/PerfCounters.cc:417-444]()
- [src/PerfCounters_x86.h:167-330]()
- [src/PerfCounters.cc:711-718]()

## Integration with Record and Replay

Performance counters are crucial for both recording and replay:

### During Recording

1. Counters are configured to interrupt after a specific number of ticks
2. When the interrupt occurs, the task state is recorded
3. This creates checkpoints at deterministic points in execution

### During Replay

1. Counters are configured with the same periods as during recording
2. Interrupts occur at the same points in execution
3. rr ensures each checkpoint has the same state as during recording

```mermaid
flowchart TD
    A["Task Execution"] -->|"Generates"| B["Hardware Events"]
    B -->|"Counted by"| C["Performance Counters"]
    C -->|"Overflow at Period"| D["TIME_SLICE_SIGNAL"]
    D -->|"Handled by"| E["RecordSession"]
    E -->|"Records Task State"| F["Trace File"]
    
    G["ReplaySession"] -->|"Configures"| C
    G -->|"Ensures Matching State at"| H["Same Counter Values"]
    F -->|"Used by"| G
```

Sources:
- [src/PerfCounters.cc:915-996]()
- [src/PerfCounters.cc:1024-1050]()

## Intel Processor Trace Support

In addition to basic performance counters, rr also supports Intel Processor Trace (PT) for enhanced debugging capabilities:

```mermaid
classDiagram
    class PerfCounters {
        -std::unique_ptr<PTState> pt_state
        +extract_intel_pt_data()
    }
    
    class PTState {
        +PTData pt_data
        +ScopedFd pt_perf_event_fd
        +PerfCounterBuffers perf_buffers
        +open(pid_t tid)
        +flush()
        +close()
    }
    
    class PTData {
        +std::vector<std::vector<uint8_t>> data
    }
    
    PerfCounters --> PTState : contains
    PTState --> PTData : produces
```

When enabled, PT collects detailed control flow information that can be used for enhanced debugging. This is managed through a separate copy thread that handles buffer processing asynchronously.

Sources:
- [src/PerfCounters.h:36-42]()
- [src/PerfCounters.cc:847-900]()
- [src/PerfCounters.cc:783-845]()

## Conclusion

Performance counters are a fundamental part of rr that enable deterministic record and replay. By measuring execution in terms of hardware events rather than time, rr can maintain deterministic behavior across different runs, CPU frequencies, and system loads.

The performance counter subsystem carefully handles the complexities of different CPU architectures, microarchitecture-specific bugs, and limitations to provide a consistent foundation for rr's record and replay functionality.

---

# Page: Register Management

# Register Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/ExtraRegisters.cc](src/ExtraRegisters.cc)
- [src/ExtraRegisters.h](src/ExtraRegisters.h)
- [src/Registers.cc](src/Registers.cc)
- [src/Registers.h](src/Registers.h)
- [src/RerunCommand.cc](src/RerunCommand.cc)

</details>



The register management system in rr provides a comprehensive abstraction for accessing, manipulating, and comparing CPU registers across different architectures (x86, x86_64, and aarch64). This subsystem is critical for recording and replaying program execution state accurately, allowing rr to capture and restore CPU register values transparently across these architectures. It also enables GDB integration by providing register access for debugging.

## Core Components

The register management system consists of two primary classes that work together to represent a task's complete CPU state:

```mermaid
classDiagram
    class Registers {
        +SupportedArch arch_
        +union u { x86regs, x64regs, arm64regs }
        +ip() sp() syscallno()
        +set_from_ptrace() get_ptrace()
        +read_register() write_register()
        +compare_with()
    }
    
    class ExtraRegisters {
        +Format format_
        +SupportedArch arch_
        +vector~uint8_t~ data_
        +read_register() write_register()
        +set_to_raw_data() reset()
        +compare_with()
    }
    
    class RegisterValue {
        +const char* name
        +size_t offset
        +size_t nbytes
        +uint64_t comparison_mask
    }
    
    class RegisterInfo~Arch~ {
        +Table registers
        +ignore_undefined_register()
    }
    
    Task --> Registers : contains
    Task --> ExtraRegisters : contains
    RegisterInfo~Arch~ --> RegisterValue : contains
    Registers ..> RegisterInfo~Arch~ : uses
    ExtraRegisters ..> RegisterInfo~Arch~ : uses
```

Sources: [src/Registers.h:54-598](), [src/ExtraRegisters.h:29-179](), [src/Registers.cc:19-65]()

### Registers Class

The `Registers` class manages general-purpose registers (like program counter, stack pointer, and integer registers). It provides:

1. Architecture-independent access interface
2. Register value conversion between architectures
3. Integration with ptrace for reading/writing register values
4. Serialization for trace storage
5. Register comparison functionality

The class uses a union of architecture-specific register structures to store the actual values:

```mermaid
classDiagram
    class Registers {
        +SupportedArch arch_
        +union u {
            X86Arch::user_regs_struct x86regs
            X64Arch::user_regs_struct x64regs
            ARM64Arch::user_regs_struct arm64regs
        }
    }
    
    class X86Struct {
        +uint32_t eax, ebx, ecx, edx
        +uint32_t esi, edi, ebp, esp
        +uint32_t eip, eflags
        +uint32_t orig_eax
    }
    
    class X64Struct {
        +uint64_t rax, rbx, rcx, rdx
        +uint64_t rsi, rdi, rbp, rsp
        +uint64_t r8-r15
        +uint64_t rip, eflags
        +uint64_t orig_rax
        +uint64_t fs_base, gs_base
    }
    
    class ARM64Struct {
        +uint64_t x[31]
        +uint64_t sp, pc
        +uint64_t pstate
        +uint64_t orig_x0
        +int orig_syscall
    }
    
    Registers *-- X86Struct : contains
    Registers *-- X64Struct : contains
    Registers *-- ARM64Struct : contains
```

Sources: [src/Registers.h:576-597]()

### ExtraRegisters Class

The `ExtraRegisters` class manages floating-point and vector registers (e.g., x87 FPU, XMM, YMM registers). It supports:

1. Multiple storage formats (XSAVE for x86/x86_64, NT_FPR for aarch64)
2. Register access by name or offset
3. CPU feature detection for extended registers
4. Serialization for trace storage

The class stores register data in a byte vector with architecture and format-specific layout.

Sources: [src/ExtraRegisters.h:29-179](), [src/ExtraRegisters.cc:58-134]()

## Architecture Abstraction Mechanism

The register management system uses an advanced macro-based abstraction to provide a uniform interface across architectures:

```mermaid
flowchart TB
    RegMethod["Register Access Method\n(e.g., ip(), sp())"] --> ArchSwitch["ARCH_SWITCH_CASE Macro"]
    ArchSwitch -->|"x86"| X86Impl["x86 Implementation\n(e.g., eip, esp)"]
    ArchSwitch -->|"x86_64"| X64Impl["x64 Implementation\n(e.g., rip, rsp)"]
    ArchSwitch -->|"aarch64"| ARMImpl["ARM64 Implementation\n(e.g., pc, sp)"]
    
    X86Impl --> Union["Union Access\n(u.x86regs.eip)"]
    X64Impl --> Union["Union Access\n(u.x64regs.rip)"]
    ARMImpl --> Union["Union Access\n(u.arm64regs.pc)"]
```

The key macros that enable this abstraction include:

1. `ARCH_SWITCH_CASE`: Routes to architecture-specific code block based on the current architecture
2. `RR_GET_REG`/`RR_SET_REG`: Macros for architecture-specific register access
3. `RR_ARCH_FUNCTION`: Dispatches to architecture-specific implementation functions

These macros allow code like `regs.ip()` to work transparently across all supported architectures.

Sources: [src/Registers.h:127-179]()

## Register Access Interface

The register system provides a rich interface for accessing various types of registers:

### Core Register Access

```cpp
// Instruction pointer and stack pointer
remote_code_ptr ip = regs.ip();
remote_ptr<void> sp = regs.sp();

// Syscall registers
int syscall_num = regs.syscallno();
intptr_t original_syscall = regs.original_syscallno();
intptr_t result = regs.syscall_result_signed();

// Syscall arguments
uintptr_t arg1 = regs.arg1();
uintptr_t arg2 = regs.arg2();
// ... through arg6()

// Architecture-specific registers (x86)
uintptr_t eax = regs.ax();
uintptr_t flags = regs.flags();
bool is_zero_flag_set = regs.zf_flag();

// Architecture-specific registers (x86_64)
uintptr_t fs_base = regs.fs_base();
uintptr_t gs_base = regs.gs_base();

// Architecture-specific registers (aarch64)
uintptr_t pstate = regs.pstate();
uintptr_t x_reg = regs.x(5); // Access x5 register
```

Sources: [src/Registers.h:181-416]()

### ExtraRegisters Access

```cpp
// Read an XMM register
uint8_t xmm_buf[16];
bool defined;
extra_regs.read_register(xmm_buf, DREG_64_XMM0, &defined);

// Read an YMM register
uint8_t ymm_buf[32];
extra_regs.read_register(ymm_buf, DREG_64_YMM0H, &defined);

// Write a vector register
uint8_t new_value[16] = {...};
extra_regs.write_register(DREG_V0, new_value, sizeof(new_value));
```

Sources: [src/ExtraRegisters.cc:260-378]()

## Register Formats and Storage

### Registers Storage

The `Registers` class uses a union to store architecture-specific register structures. These structures directly map to the kernel's `user_regs_struct` for each architecture, making them compatible with ptrace.

When converting between architectures (e.g., for cross-architecture replay), the system provides conversion functions that handle different register sizes and layouts:

```cpp
// Convert 32-bit registers to 64-bit format
void set_from_ptrace(const NativeArch::user_regs_struct& ptrace_regs);

// Get native ptrace structure from current registers
NativeArch::user_regs_struct get_ptrace() const;

// Get/set registers specific to an architecture
std::vector<uint8_t> get_ptrace_for_arch(SupportedArch arch) const;
void set_from_ptrace_for_arch(SupportedArch arch, const void* data, size_t size);
```

Sources: [src/Registers.cc:521-626]()

### ExtraRegisters Formats

The `ExtraRegisters` class supports two main formats:

1. **XSAVE format** (x86/x86_64):
   - Used for storing x87 FPU, SSE, AVX, and other extension registers
   - Contains a header with feature flags indicating which register sets are active
   - Supports extension registers through feature bits

2. **NT_FPR format** (aarch64):
   - Simpler fixed structure for ARM floating-point registers
   - Contains NEON vector registers (V0-V31) and control registers

The XSAVE format is particularly complex, handling CPU extensions like AVX, AVX-512, and PKRU through feature bits and variable layout.

Sources: [src/ExtraRegisters.h:34-65](), [src/ExtraRegisters.cc:58-134]()

## Register Comparison and Validation

Register comparison is crucial for validating correct replay. The comparison system handles architecture-specific details:

```mermaid
flowchart TD
    Start["compare_registers_arch<Arch>()"] --> CoreCompare["compare_registers_core<Arch>()"]
    CoreCompare --> RegLoop["Loop through RegisterInfo<Arch>::registers"]
    RegLoop --> ReadValues["Read values from both register sets"]
    ReadValues --> ApplyMask["Apply comparison_mask"]
    ApplyMask --> Compare{"Values match?"}
    Compare -->|"No"| AddMismatch["Add to mismatches list"]
    Compare -->|"Yes"| NextReg["Next register"]
    
    CoreCompare --> SpecialRegs["Special register handling\n(orig_eax/orig_rax)"]
```

Key features of the comparison system:

1. **Register-specific comparison masks**: Ignores undefined or volatile bits
2. **Special handling for certain registers**: Handles `orig_eax`/`orig_rax` differently
3. **Detailed mismatch reporting**: Stores specific mismatches for debugging

Sources: [src/Registers.cc:293-394](), [src/ExtraRegisters.cc:884-943]()

## Integration with ptrace and GDB

### ptrace Integration

The register system interfaces with the Linux ptrace API:

```mermaid
flowchart LR
    Task["Task"] -->|"ptrace(GETREGS)"| KernelRegs["Kernel Register State"]
    KernelRegs -->|"set_from_ptrace()"| Registers["Registers Object"]
    
    Registers -->|"get_ptrace()"| PTRegs["ptrace-compatible struct"]
    PTRegs -->|"ptrace(SETREGS)"| KernelRegs
```

Sources: [src/Registers.cc:521-566]()

### GDB Server Integration

The register system provides specialized functions for GDB integration:

```mermaid
flowchart TB
    GDBServer["GdbServer"] -->|"read_register()"| Registers["Registers"]
    GDBServer -->|"read_register()"| ExtraRegs["ExtraRegisters"]
    
    Client["GDB Client"] -->|"Request Register"| GDBServer
    GDBServer -->|"Response"| Client
    
    GDBServer -->|"write_register()"| Registers
    GDBServer -->|"write_register()"| ExtraRegs
```

Register mappings are maintained for GDB protocol compatibility through `GdbServerRegister` enums, which map between GDB's register numbering and rr's internal representation.

Sources: [src/Registers.h:478-507](), [src/ExtraRegisters.cc:395-513]()

## Architecture-specific Register Tables

The register system maintains tables of register metadata for each supported architecture. These tables define:

1. Register name
2. Offset within the register structure
3. Size in bytes
4. Comparison mask (for ignoring undefined bits)

```cpp
RegisterInfo<rr::X86Arch>::Table RegisterInfo<rr::X86Arch>::registers = {
  RV_X86(EAX, eax), RV_X86(ECX, ecx), RV_X86(EDX, edx), RV_X86(EBX, ebx),
  RV_X86(ESP, esp), RV_X86(EBP, ebp), RV_X86(ESI, esi), RV_X86(EDI, edi),
  RV_X86(EIP, eip), RV_X86_WITH_MASK(EFLAGS, eflags, 0),
  // ...
};

RegisterInfo<rr::X64Arch>::Table RegisterInfo<rr::X64Arch>::registers = {
  RV_X64(RAX, rax), RV_X64(RCX, rcx), RV_X64(RDX, rdx), RV_X64(RBX, rbx),
  // ...
};

RegisterInfo<rr::ARM64Arch>::Table RegisterInfo<rr::ARM64Arch>::registers = {
  RV_AARCH64(X0, x[0]), RV_AARCH64(X1, x[1]), RV_AARCH64(X2, x[2]),
  // ...
};
```

Sources: [src/Registers.cc:125-183]()

## Summary

The register management system in rr provides a robust, architecture-independent interface for accessing and manipulating CPU registers. Through careful abstraction and format handling, it enables:

1. Transparent support for multiple architectures
2. Accurate recording and replay of register state
3. Integration with debugging tools like GDB
4. Efficient comparison and validation of register values

This system is fundamental to rr's ability to record and replay program execution across different architectures.

---

# Page: Remote Syscalls

# Remote Syscalls

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/AutoRemoteSyscalls.cc](src/AutoRemoteSyscalls.cc)
- [src/AutoRemoteSyscalls.h](src/AutoRemoteSyscalls.h)

</details>



Remote syscalls are a core mechanism in rr that allows the tracer (rr) to execute system calls on behalf of a tracee (the process being recorded or replayed). This page explains how rr executes these syscalls, transfers memory and file descriptors between processes, and maintains proper execution state.

For information about syscall interception during recording, see [Syscall Interception](#3.1).

## Purpose and Overview

Remote syscalls serve several critical functions in rr:

1. Manipulating the tracee's memory and address space
2. Creating and managing file descriptors in the tracee
3. Setting up emulated file system operations during replay
4. Supporting debugging operations that require state changes in the tracee

Remote syscalls are designed to execute a system call in the context of the tracee while preserving its execution state, making it appear as if the tracee performed the system call itself.

```mermaid
flowchart TD
    subgraph "rr Tracer Process"
        RS["AutoRemoteSyscalls"]
        RM["AutoRestoreMem"]
    end
    
    subgraph "Tracee Process"
        TM["Tracee Memory"]
        TR["Tracee Registers"]
        TS["Tracee Stack"]
        TC["Tracee Code"]
    end
    
    RS -- "1. Save state" --> TR
    RS -- "2. Setup syscall" --> TR
    RM -- "3. Write temp data" --> TM
    RS -- "4. Execute syscall" --> TC
    RS -- "5. Get result" --> TR
    RS -- "6. Restore state" --> TR
    RM -- "7. Restore memory" --> TM
    
    classDef process fill:#f9f9f9,stroke:#333,stroke-width:1px;
    class "rr Tracer Process","Tracee Process" process;
```

Sources: [src/AutoRemoteSyscalls.h:93-106](), [src/AutoRemoteSyscalls.cc:88-170]()

## Core Components

### AutoRemoteSyscalls

`AutoRemoteSyscalls` is a RAII (Resource Acquisition Is Initialization) class that handles the lifecycle of remote syscall operations. When created, it prepares the tracee for syscalls, and when destroyed, it restores the tracee's original state.

```mermaid
classDiagram
    class AutoRemoteSyscalls {
        +Task* t
        +Registers initial_regs
        +remote_code_ptr initial_ip
        +remote_ptr<void> initial_sp
        +bool use_singlestep_path
        +syscall(int syscallno, ...)
        +infallible_syscall(int syscallno, ...)
        +syscall_base(int syscallno, Registers& callregs)
        +retrieve_fd(int fd)
        +send_fd(const ScopedFd&)
    }
    
    class AutoRestoreMem {
        +remote_ptr<void> addr
        +std::vector<uint8_t> data
        +size_t len
        +get()
        +size()
    }
    
    AutoRemoteSyscalls -- AutoRestoreMem : uses
```

Sources: [src/AutoRemoteSyscalls.h:94-337]()

### AutoRestoreMem

`AutoRestoreMem` is a helper class that temporarily stores data in the tracee's memory space. It:

1. Allocates space on the tracee's stack
2. Saves the original content of that memory
3. Writes the desired data to that location
4. Restores the original content when the object is destroyed

Sources: [src/AutoRemoteSyscalls.h:34-86](), [src/AutoRemoteSyscalls.cc:39-77]()

## Remote Syscall Execution

Remote syscalls are executed in one of two ways:

### Execution Paths

1. **Fast Path** (using PTRACE_SINGLESTEP):
   - Uses an untraced syscall with PTRACE_SINGLESTEP
   - More efficient, requiring only a single task-wait
   - Uses a special syscall entry point from the rr page

2. **Slow Path** (using PTRACE_SYSCALL):
   - Uses a traced syscall with PTRACE_SYSCALL
   - Requires 2-3 task-waits
   - Used when running under rr or when SIGTRAP is blocked/ignored

```mermaid
sequenceDiagram
    participant Tracer as "rr Tracer"
    participant Tracee
    
    Note over Tracer: Create AutoRemoteSyscalls
    Tracer->>Tracee: Save current register state
    Tracer->>Tracee: Setup syscall instruction
    
    alt Fast Path
        Tracer->>Tracee: Set IP to rr_page_syscall_entry_point
        Tracer->>Tracee: Set syscall number & arguments
        Tracer->>Tracee: PTRACE_SINGLESTEP
        Tracee->>Tracee: Execute syscall
        Tracee-->>Tracer: Stop at next instruction
    else Slow Path
        Tracer->>Tracee: Set IP to traced_syscall_ip
        Tracer->>Tracee: Set syscall number & arguments  
        Tracer->>Tracee: PTRACE_SYSCALL (enter syscall)
        Tracee-->>Tracer: Stop at syscall entry
        Tracer->>Tracee: PTRACE_SYSCALL (execute syscall)
        Tracee-->>Tracer: Stop at syscall exit
    end
    
    Tracer->>Tracee: Extract result from registers
    
    Note over Tracer: Destroy AutoRemoteSyscalls
    Tracer->>Tracee: Restore original register state
```

Sources: [src/AutoRemoteSyscalls.cc:108-121](), [src/AutoRemoteSyscalls.cc:385-501]()

### Syscall Execution Process

1. Save the tracee's current register state
2. Set up the registers with the syscall number and arguments
3. Point the instruction pointer to the syscall instruction
4. Execute the syscall using either the fast or slow path
5. Extract the result from the registers
6. Restore the tracee's original state

## Memory Management for Remote Syscalls

To pass data to/from the tracee during a syscall, rr needs to manipulate the tracee's memory:

1. **Stack Pointer Management**: Ensures there's usable stack space for the syscall
2. **Temporary Memory**: Uses `AutoRestoreMem` to create temporary buffers for syscall arguments

```mermaid
flowchart LR
    subgraph "Tracee Memory"
        Stack["Tracee Stack"]
        TempMem["Temporary Memory\n(AutoRestoreMem)"]
    end
    
    subgraph "Execution"
        RS["AutoRemoteSyscalls"]
        SC["syscall()"]
    end
    
    RS -- "maybe_fix_stack_pointer()" --> Stack
    RS -- "create" --> TempMem
    TempMem -- "address" --> SC
    SC -- "use" --> TempMem
```

Sources: [src/AutoRemoteSyscalls.cc:221-259](), [src/AutoRemoteSyscalls.cc:39-77]()

## Special Operations

### File Descriptor Transfer

One of the most complex operations in remote syscalls is transferring file descriptors between rr and the tracee. This is accomplished using Unix domain sockets and the SCM_RIGHTS control message mechanism.

```mermaid
sequenceDiagram
    participant RR as "rr Tracer"
    participant Sockets as "Unix Domain Sockets"
    participant Tracee
    
    %% Sending FD from rr to tracee
    RR->>Sockets: sendmsg with SCM_RIGHTS (send_fd)
    RR->>Tracee: Execute recvmsg syscall remotely
    Tracee->>Sockets: recvmsg (child_recvmsg)
    Sockets-->>Tracee: Return new FD in tracee
    
    %% Retrieving FD from tracee to rr
    RR->>Tracee: Execute sendmsg syscall remotely
    Tracee->>Sockets: sendmsg with SCM_RIGHTS (child_sendmsg)
    RR->>Sockets: recvmsg
    Sockets-->>RR: Return FD in rr process
```

Sources: [src/AutoRemoteSyscalls.cc:506-789]()

### Memory Mapping

Remote memory mapping operations are common and have special handling:

1. **Direct mmap**: Maps files into the tracee's address space
2. **Memory allocation**: Creates anonymous mappings in the tracee 
3. **Memory protection**: Changes protection flags on existing mappings

Sources: [src/AutoRemoteSyscalls.cc:799-862](), [src/AutoRemoteSyscalls.cc:913-961]()

## Handling Edge Cases

Remote syscalls need to handle several complex scenarios:

### Signal Handling

Signals can interrupt syscalls, which requires special handling. The `AutoRemoteSyscalls` constructor can temporarily block signals to prevent interference, particularly:

1. Handling scheduler signals when the desched event is armed
2. Stashing received signals to be processed later
3. Restarting interrupted syscalls automatically

Sources: [src/AutoRemoteSyscalls.cc:145-170](), [src/AutoRemoteSyscalls.cc:462-489]()

### Process Death

If the tracee dies during a remote syscall, the system must handle this gracefully:

1. Detecting death conditions through PTRACE_EVENT_EXIT
2. Cleaning up properly without crashing
3. Returning appropriate error codes (-ESRCH) to callers

Sources: [src/AutoRemoteSyscalls.cc:262-266](), [src/AutoRemoteSyscalls.cc:388-391]()

### Syscall Path Selection

The system selects between the fast and slow paths based on several factors:

1. Whether rr itself is being recorded by another rr instance
2. Whether SIGTRAP is blocked or ignored
3. The current architecture (some architectures like AArch64 don't support the fast path)

Sources: [src/AutoRemoteSyscalls.cc:108-121](), [src/AutoRemoteSyscalls.cc:173-178]()

## Usage Examples

Remote syscalls are used throughout rr for various purposes:

1. Allocating memory for the syscall buffer
2. Setting up emulated files during replay
3. Creating shared memory regions
4. Transferring file descriptors between processes

A typical pattern of usage looks like:

```cpp
// Example (pseudocode):
void perform_operation_in_tracee(Task* t) {
  AutoRemoteSyscalls remote(t);
  
  // Allocate memory in the tracee
  auto mem = remote.infallible_mmap_syscall_if_alive(...);
  
  // Write data to the tracee
  AutoRestoreMem child_str(remote, "some string data");
  
  // Create a file in the tracee
  int fd = remote.infallible_syscall(syscall_number_for_open(), 
                                    child_str.get(), O_RDWR);
  
  // Clean up
  remote.infallible_close_syscall_if_alive(fd);
}
```

When the `remote` object goes out of scope, the tracee's state is automatically restored.

Sources: [src/AutoRemoteSyscalls.h:93-106](), [src/AutoRemoteSyscalls.cc:88-170]()

---

# Page: Emulated File System

# Emulated File System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/EmuFs.cc](src/EmuFs.cc)
- [src/EmuFs.h](src/EmuFs.h)
- [src/FdTable.cc](src/FdTable.cc)
- [src/FdTable.h](src/FdTable.h)
- [src/FileMonitor.cc](src/FileMonitor.cc)
- [src/FileMonitor.h](src/FileMonitor.h)
- [src/MagicSaveDataMonitor.h](src/MagicSaveDataMonitor.h)
- [src/ProcMemMonitor.cc](src/ProcMemMonitor.cc)
- [src/ProcMemMonitor.h](src/ProcMemMonitor.h)
- [src/StdioMonitor.cc](src/StdioMonitor.cc)
- [src/StdioMonitor.h](src/StdioMonitor.h)
- [src/VirtualPerfCounterMonitor.cc](src/VirtualPerfCounterMonitor.cc)
- [src/VirtualPerfCounterMonitor.h](src/VirtualPerfCounterMonitor.h)

</details>



## Purpose and Scope

The Emulated File System (EmuFs) in rr is a critical component that handles memory-mapped files during replay. It creates in-memory representations of files that were memory-mapped with shared permissions (`MAP_SHARED`) during recording to ensure deterministic replay. Without this system, shared memory-mapped files modified during recording would cause replay divergence, as the original files might be different or not available during replay.

This page describes the architecture and behavior of the Emulated File System. For information about the general memory and address space management, see [Memory and Address Space](#2.2).

## Core Concepts

### The Problem with Shared Memory Mappings

When a program maps a file with `MAP_SHARED`, modifications to the mapped memory are written back to the underlying file. During recording, such modifications would change the file's contents, but during replay:

1. The original file might no longer exist
2. It might have different contents
3. We need to ensure all mappings of the same file see consistent content

### Emulated Files

To solve this problem, rr creates "emulated files" in shared memory during replay. Each emulated file:

- Is uniquely identified by the (device, inode) pair from recording
- Is backed by a memory-mapped file in `/dev/shm`
- Contains the contents as they existed during recording
- Is shared across all tasks that map the same file

Sources: [src/EmuFs.h:22-55]()

### File Identity and Lifecycle

Each emulated file is identified by its device ID and inode number from recording. This approach can handle inode recycling because:

- An emulated file is only "live" as long as some tracee has a mapping of it
- When the last mapping is unmapped, the emulated file can be garbage collected
- If a new file reuses the same inode, it will be emulated separately since it will only be created after all references to the old file are gone

Sources: [src/EmuFs.h:34-54]()

## Architecture

```mermaid
classDiagram
    class EmuFs {
        -FileMap files
        +get_or_create(KernelMapping) EmuFile::shr_ptr
        +find(dev_t, ino_t) EmuFile::shr_ptr
        +clone_file(EmuFile::shr_ptr) EmuFile::shr_ptr
        +at(KernelMapping) EmuFile::shr_ptr
        +has_file_for(KernelMapping) bool
        +log() void
    }
    
    class EmuFile {
        -string orig_path
        -string tmp_path
        -ScopedFd file
        -uint64_t size_
        -dev_t device_
        -ino_t inode_
        +fd() ScopedFd&
        +proc_path() string
        +emu_path() string
        +device() dev_t
        +inode() ino_t
        +ensure_size(uint64_t) void
        +update(dev_t, ino_t, uint64_t) void
        +clone(EmuFs&) shr_ptr
    }
    
    class FileId {
        +dev_t device
        +ino_t inode
        +FileId(KernelMapping)
        +FileId(EmuFile)
        +FileId(dev_t, ino_t)
        +operator==()
        +operator<()
    }
    
    class KernelMapping {
        +remote_ptr<void> start
        +remote_ptr<void> end
        +int prot
        +int flags
        +string fsname
        +dev_t device()
        +ino_t inode()
    }
    
    EmuFs --* "0..*" EmuFile : contains
    EmuFs --> FileId : indexes by
    FileId ..> KernelMapping : can be created from
    FileId ..> EmuFile : can be created from
    EmuFile --> EmuFs : references owner
```

The diagram above shows the core classes of the Emulated File System.

Sources: [src/EmuFs.h:56-196](), [src/EmuFs.cc:24-212]()

### EmuFs Class

The `EmuFs` class is the main container for all emulated files. It maintains a map from `FileId` (device, inode pair) to `EmuFile` weak pointers. Key methods include:

- `get_or_create`: Retrieves an existing emulated file or creates a new one
- `find`: Looks up a file by device and inode
- `clone_file`: Creates a copy of an emulated file
- `at`: Gets the emulated file for a specific kernel mapping

Sources: [src/EmuFs.cc:154-192]()

### EmuFile Class

The `EmuFile` class represents a single emulated file. Each emulated file:

- Is backed by a shared memory segment (created with memfd_create)
- Tracks the original path and temporary path
- Maintains size, device, and inode information
- Provides methods to manipulate the file's content

Sources: [src/EmuFs.cc:24-152]()

### FileId Struct

`FileId` is a simple struct that uniquely identifies a file by its device ID and inode number. It's used as the key in the `EmuFs` file map and can be created from a `KernelMapping` or an `EmuFile`.

Sources: [src/EmuFs.cc:206-210]()

## Integration with Memory Management

```mermaid
sequenceDiagram
    participant ReplaySession
    participant AddressSpace
    participant EmuFs
    participant EmuFile
    
    ReplaySession->>AddressSpace: map_file(KernelMapping km)
    AddressSpace->>EmuFs: get_or_create(km)
    
    alt File exists
        EmuFs-->>EmuFile: update(device, inode, size)
        EmuFile-->>EmuFile: ensure_size(size)
    else File doesn't exist
        EmuFs->>EmuFile: create(orig_path, device, inode, size)
        EmuFile->>EmuFile: create shared memory file
    end
    
    EmuFs-->>AddressSpace: Return EmuFile
    AddressSpace->>AddressSpace: map memory using EmuFile's fd
    AddressSpace-->>ReplaySession: Return mapped memory
```

The diagram above shows how the Emulated File System integrates with memory management during replay.

Sources: [src/EmuFs.cc:169-183]()

### File Identification

During replay, when rr needs to map a file that was memory-mapped during recording:

1. It extracts the device and inode from the recorded kernel mapping
2. It looks up or creates an emulated file with that identity
3. It uses the file descriptor of the emulated file for the memory mapping

This ensures that all mappings of the same file see the same content.

Sources: [src/EmuFs.cc:154-183]()

### File Contents Management

Emulated files need to be sized appropriately to match what was seen during recording:

- The `ensure_size` method expands the file if needed
- The `update` method updates the file's metadata and ensures it's properly sized
- The `clone` method creates a copy of a file, carefully copying holes and data

Sources: [src/EmuFs.cc:29-105]()

## File Descriptor Monitoring

```mermaid
classDiagram
    class FdTable {
        -map<int, FileMonitor::shr_ptr> fds
        +add_monitor(Task*, int, FileMonitor*)
        +replace_monitor(Task*, int, FileMonitor*)
        +did_dup(FdTable*, int, int)
        +did_close(int)
        +is_monitoring(int) bool
        +get_monitor(int) FileMonitor*
    }
    
    class FileMonitor {
        <<abstract>>
        +type() Type
        +will_write(Task*) Switchable
        +did_write(Task*, vector<Range>&, LazyOffset&)
        +emulate_ioctl(RecordTask*, uint64_t*) bool
        +emulate_fcntl(RecordTask*, uint64_t*) bool
        +emulate_read(RecordTask*, vector<Range>&, LazyOffset&, uint64_t*) bool
    }
    
    class ProcMemMonitor {
        -AddressSpaceUid auid
        +type() Type
        +will_write(Task*) Switchable
        +did_write(Task*, vector<Range>&, LazyOffset&)
    }
    
    class StdioMonitor {
        -int original_fd
        +type() Type
        +will_write(Task*) Switchable
        +did_write(Task*, vector<Range>&, LazyOffset&)
    }
    
    FdTable "1" --* "many" FileMonitor : monitors
    FileMonitor <|-- ProcMemMonitor : implements
    FileMonitor <|-- StdioMonitor : implements
```

The diagram above shows how file descriptor monitoring integrates with the Emulated File System.

Sources: [src/FdTable.h:20-106](), [src/FileMonitor.h:22-132]()

### File Monitors

While not directly part of the Emulated File System, the file monitoring system interacts with it. The `FdTable` class associates file descriptors with `FileMonitor` objects that can:

- Monitor writes to file descriptors
- Emulate system calls on file descriptors
- Handle special files like /proc/pid/mem

This allows rr to intercept and handle operations on files that need special treatment during replay.

Sources: [src/FdTable.cc:77-154]()

## Examples and Usage

### Creating an Emulated File

When a memory-mapped file is needed during replay, rr creates an emulated file:

1. A shared memory file is created using `memfd_create`
2. The file is resized to match the original file's size
3. The file is registered with the `EmuFs`
4. Memory mappings use the file descriptor of this emulated file

Sources: [src/EmuFs.cc:124-141]()

### Handling File Operations

File operations during replay are handled differently depending on the file:

- Reads and writes to emulated files work directly on the shared memory
- Special files like /proc/pid/mem have dedicated monitors that emulate operations
- Standard I/O has monitors that can echo output during replay

Sources: [src/ProcMemMonitor.cc:29-65](), [src/StdioMonitor.cc:14-34]()

## Implementation Details

### File Content Cloning

When copying file content, rr is careful to preserve file holes:

1. It uses `lseek` with `SEEK_HOLE` to find holes in the source file
2. It copies data between holes using `copy_file_range` or direct reads/writes
3. It skips over holes when creating the destination file

This ensures efficient storage of emulated files.

Sources: [src/EmuFs.cc:29-92]()

### File Naming

Emulated files are given names based on their identity:

```
rr-emufs-[pid]-dev-[device]-inode-[inode]-[original_path]
```

This naming scheme makes it easier to identify emulated files and debug issues.

Sources: [src/EmuFs.cc:112-122]()

## Conclusion

The Emulated File System is a critical component of rr that ensures deterministic replay of shared memory-mapped files. By creating in-memory copies of files with the correct content and behavior, it allows replay to proceed even when the original files have changed or are unavailable. This system works transparently with the rest of rr to provide a seamless debugging experience.

---

# Page: Development and Testing

# Development and Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [release-process/distro-configs/centos9.json](release-process/distro-configs/centos9.json)
- [release-process/distro-configs/debian11.json](release-process/distro-configs/debian11.json)
- [release-process/distro-configs/debian12.json](release-process/distro-configs/debian12.json)
- [release-process/distro-configs/ubuntu20-lts.json](release-process/distro-configs/ubuntu20-lts.json)
- [release-process/distro-configs/ubuntu22-lts.json](release-process/distro-configs/ubuntu22-lts.json)
- [release-process/rr-testing.sh](release-process/rr-testing.sh)
- [release-process/test-system.py](release-process/test-system.py)
- [src/log.cc](src/log.cc)
- [src/log.h](src/log.h)
- [src/test/util.py](src/test/util.py)
- [src/test/util.sh](src/test/util.sh)
- [src/test/watchpoint_unaligned.c](src/test/watchpoint_unaligned.c)
- [src/test/watchpoint_unaligned.py](src/test/watchpoint_unaligned.py)
- [src/test/watchpoint_unaligned.run](src/test/watchpoint_unaligned.run)

</details>



This document provides information for developers working on or with rr, covering the test framework, release process, and guidelines for debugging rr itself. For information about using rr as a debugger for your own applications, see [Overview](#1).

## Test Framework

rr includes a comprehensive test suite to ensure its functionality across different scenarios. The test framework consists of both shell-based and Python-based utilities that support recording, replaying, and validating rr behavior.

### Test Organization

```mermaid
flowchart TD
    subgraph "Test Structure"
        TestCase["Test Cases (.c/.cpp)"] --> TestRunner["Test Runners (.run)"]
        TestRunner --> RecordReplay["Record & Replay Tests"]
        TestRunner --> DebugTests["Debug Tests"]
        DebugTests --> DebugScripts["Python Expect Scripts (.py)"]
    end
    
    subgraph "Test Utilities"
        UtilSh["util.sh"] -->|"Provides"| ShellFunctions["Shell Functions"]
        ShellFunctions --> RecordFn["record()"]
        ShellFunctions --> ReplayFn["replay()"]
        ShellFunctions --> CheckFn["check()"]
        ShellFunctions --> DebugFn["debug_test()"]
        
        UtilPy["util.py"] -->|"Provides"| PyFunctions["Python Functions"]
        PyFunctions --> ExpectFn["expect_debugger()"]
        PyFunctions --> SendFn["send_gdb()/send_lldb()"]
        PyFunctions --> BreakpointFn["breakpoint_at_function()"]
    end
    
    TestCase --> TestExecution["Test Execution"]
    TestRunner --> TestExecution
    ShellFunctions --> TestExecution
    PyFunctions --> TestExecution
```

Sources: [src/test/util.sh](), [src/test/util.py](), [src/test/watchpoint_unaligned.run]()

The test framework consists of:

1. **Test Cases**: C/C++ files implementing scenarios to be tested
2. **Test Runners**: Shell scripts with `.run` extension that execute the test
3. **Debug Scripts**: Python scripts with `.py` extension that drive the debugger during tests
4. **Utility Scripts**: Helper functions in `util.sh` and `util.py`

### The `util.sh` Framework

The `util.sh` script provides the core functionality for running tests in rr. Test runners source this file to gain access to utility functions for recording, replaying, and validating tests.

Key functions include:

| Function | Purpose |
|----------|---------|
| `record` | Records execution of a test executable |
| `replay` | Replays a recorded execution |
| `check` | Verifies outputs match between record and replay |
| `debug_test` | Runs a test with a debugger attached |
| `compare_test` | Combined record/replay/check for simple tests |

A typical test runner (`.run` file) may look as simple as:

```bash
source `dirname $0`/util.sh
compare_test "EXIT-SUCCESS"
```

or for debugger-based tests:

```bash
source `dirname $0`/util.sh
debug_test
```

Sources: [src/test/util.sh:393-505](), [src/test/watchpoint_unaligned.run]()

### Python Test Utilities

For tests that require interaction with a debugger, `util.py` provides a Python-based framework using the `pexpect` library to control GDB or LLDB.

```mermaid
flowchart TD
    subgraph "Python Test Framework"
        PyTest["Python Test Script"] -->|"Uses"| UtilPy["util.py"]
        PyTest -->|"Implements"| TestLogic["Test-specific Logic"]
        UtilPy -->|"Provides"| Core["Core Testing Functions"]
        
        Core --> Debugger["Debugger Interface"]
        Debugger --> GDB["GDB Controls"]
        Debugger --> LLDB["LLDB Controls"]
        
        Core --> Expectations["Expectation Helpers"]
        Expectations --> ExpectToken["expect_debugger()"]
        Expectations --> ExpectBreak["expect_breakpoint_stop()"]
        
        Core --> Actions["Action Helpers"]
        Actions --> SendCmd["send_debugger()"]
        Actions --> Breakpoint["breakpoint_at_function()"]
        Actions --> Continue["cont()"]
    end
```

Sources: [src/test/util.py](), [src/test/watchpoint_unaligned.py]()

The Python utilities provide:

1. **Debugger Control**: Functions to send commands to GDB or LLDB and interpret responses
2. **Test Helpers**: Functions to set breakpoints, continue execution, etc.
3. **Expectation Management**: Functions to verify the debugger behaves as expected

A typical debug test might include:

```python
from util import *

# Set breakpoint at a function
breakpoint = breakpoint_at_function('some_function')

# Continue until the breakpoint is hit
cont()
expect_breakpoint_stop(breakpoint)

# Perform test-specific actions
# ...

# Indicate test completed successfully
ok()
```

Sources: [src/test/util.py:24-222](), [src/test/watchpoint_unaligned.py]()

### Creating New Tests

To create a new test:

1. Create a test case file (`.c` or `.cpp`) that exercises the functionality
2. Create a test runner (`.run`) that uses utility functions from `util.sh`
3. For debugger-based tests, create a Python script (`.py`) that drives the debugger

Test cases should generally include the string "EXIT-SUCCESS" in their output when they pass, which can be checked by the `compare_test` function.

## Logging and Debugging rr

rr includes a flexible logging system that helps developers understand and debug issues within rr itself.

### Logging System

```mermaid
flowchart TD
    subgraph "rr Logging System"
        LogSource["LOG() Macros"] -->|"Generate"| LogStream["log_stream()"]
        LogStream -->|"Write To"| Destination["Log Destination"]
        
        Destination --> StdErr["stderr (default)"]
        Destination --> LogFile["Log File (RR_LOG_FILE)"]
        Destination --> Buffer["Circular Buffer (RR_LOG_BUFFER)"]
        
        LogConfig["Configuration"] -->|"Controls"| LogLevel["Log Levels"]
        LogConfig --> EnvVars["Environment Variables"]
        EnvVars --> RRLog["RR_LOG"]
        EnvVars --> RRLogFile["RR_LOG_FILE"]
        EnvVars --> RRLogBuffer["RR_LOG_BUFFER"]
        
        LogLevel -->|"Per Module"| Modules["Log Modules"]
        Modules --> Fatal["LOG_fatal"]
        Modules --> Error["LOG_error"]
        Modules --> Warn["LOG_warn"]
        Modules --> Info["LOG_info"]
        Modules --> Debug["LOG_debug"]
    end
```

Sources: [src/log.h](), [src/log.cc]()

The rr logging system:

1. **Log Levels**: Supports multiple severity levels (fatal, error, warn, info, debug)
2. **Module-Based**: Logging can be controlled per module (source file)
3. **Configurable**: Controlled via environment variables

#### Controlling Logging

Log levels are specified via the `RR_LOG` environment variable using this format:

```
module1:level1,module2:level2,...
```

For example:
```
RR_LOG=all:debug,task:info
```

This sets the default log level to debug, but limits the "task" module to info-level messages.

When running rr under rr, use `RR_UNDER_RR_LOG` instead of `RR_LOG`.

Sources: [src/log.cc:73-195]()

#### Logging in rr Code

The rr codebase uses several logging macros:

| Macro | Purpose |
|-------|---------|
| `LOG(level)` | Log at specified level |
| `FATAL()` | Log fatal error and exit with stack trace |
| `CLEAN_FATAL()` | Log fatal error and exit without stack trace |
| `ASSERT(task, condition)` | Assert condition or launch emergency debugger |
| `DEBUG_ASSERT(condition)` | Assert in debug builds only |

Example usage:
```cpp
LOG(debug) << "Processing task " << task->tid;
if (error_occurred) {
  FATAL() << "Unexpected error: " << strerror(errno);
}
```

Sources: [src/log.h:177-240]()

### Debugging rr Itself

When rr encounters an internal error, it can launch an "emergency debugger" to help diagnose the issue. This happens when:

1. An `ASSERT()` fails during execution
2. rr detects an internal inconsistency

The emergency debugger allows you to examine the state of both rr and the program it's recording/replaying.

For more detailed debugging:

1. **Set `RR_LOG` appropriately**: Enable debug logging for relevant modules
2. **Use a log file**: Set `RR_LOG_FILE` to capture logs
3. **Run rr under rr**: Record rr itself for more complex issues

## Release Process

rr includes automated infrastructure for testing across multiple Linux distributions before release.

### Cross-Distribution Testing

```mermaid
flowchart TD
    subgraph "Release Testing Infrastructure"
        TestSystem["test-system.py"] -->|"Launches"| EC2VM["EC2 Virtual Machine"]
        EC2VM -->|"Configured With"| DistroConfig["Distribution Config JSON"]
        EC2VM -->|"Runs"| TestScript["rr-testing.sh"]
        
        TestScript -->|"Steps"| GitClone["Clone rr"]
        GitClone --> Build["Build rr"]
        Build --> RunTests["Run Core Tests"]
        RunTests --> IntegrationTests["Run Integration Tests"]
        IntegrationTests --> Package["Create Packages"]
        
        DistroConfig -->|"Defines"| BuildDeps["Build Dependencies"]
        DistroConfig -->|"Defines"| TestDeps["Test Dependencies"]
        DistroConfig -->|"Defines"| Exclusions["Test Exclusions"]
    end
```

Sources: [release-process/test-system.py](), [release-process/rr-testing.sh](), [release-process/distro-configs/ubuntu22-lts.json]()

The release testing process:

1. **VM Creation**: Launches EC2 instances for each supported distribution
2. **Environment Setup**: Installs build and test dependencies
3. **Test Execution**: Builds rr and runs the test suite
4. **Integration Testing**: Tests rr with real applications (Firefox, LibreOffice)
5. **Package Creation**: Creates distribution packages (RPM, DEB, etc.)

### Supported Distributions

rr's release process tests on multiple Linux distributions, including:

| Distribution | Architecture Support |
|--------------|---------------------|
| Ubuntu 20.04 LTS | x86_64 |
| Ubuntu 22.04 LTS | x86_64, arm64 |
| Debian 11 | x86_64 |
| Debian 12 | x86_64, arm64 |
| CentOS Stream 9 | x86_64, arm64 |

Each distribution has a configuration specifying:
- Package dependencies
- Build commands
- Test exclusions (tests known to fail on that platform)

Sources: [release-process/distro-configs/ubuntu22-lts.json](), [release-process/distro-configs/debian12.json](), [release-process/distro-configs/centos9.json]()

### Running the Release Tests

Release testing is typically performed before creating a new release of rr to ensure compatibility across supported platforms.

The process is initiated with:

```bash
./release-process/test-system.py <distro-config.json> <architecture> <keypair-file>
```

This will:
1. Launch an EC2 instance with the specified distribution
2. Run the full test suite
3. Create distribution packages if requested

For a complete release, tests are run on all supported distribution and architecture combinations.

Sources: [release-process/test-system.py:133-202]()

## Best Practices for rr Development

When developing new features or fixing bugs in rr:

1. **Create tests**: Add test cases that verify your changes work correctly
2. **Test across platforms**: Ensure functionality on all supported distributions
3. **Use logging**: Add appropriate LOG statements for debugging purposes
4. **Verify with real applications**: Test with real-world applications in addition to unit tests

For complex changes, consider running the full release test suite before submitting a pull request.

---

# Page: Test Framework

# Test Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/test/util.py](src/test/util.py)
- [src/test/util.sh](src/test/util.sh)
- [src/test/watchpoint_unaligned.c](src/test/watchpoint_unaligned.c)
- [src/test/watchpoint_unaligned.py](src/test/watchpoint_unaligned.py)
- [src/test/watchpoint_unaligned.run](src/test/watchpoint_unaligned.run)

</details>



This page details the test framework used to validate rr functionality. The framework provides utilities and conventions for creating tests that verify rr's record, replay, and debugging capabilities work correctly. For information about debugging rr itself, see [Debugging rr Itself](#7.3).

## Overview

The rr test framework consists of shell scripts, Python utilities, and conventions that facilitate creating and running tests. Tests typically verify that:

1. Recording works correctly
2. Replay produces identical results to recording
3. Debugging capabilities function properly

The test framework supports both automated testing (for continuous integration) and provides tools to help developers debug issues when tests fail.

## Test Framework Architecture

```mermaid
graph TD
    TestFiles["Test Files<br>.run, .c, .py"] --> ShellUtils["Shell Utilities<br>util.sh"]
    TestFiles --> PythonUtils["Python Utilities<br>util.py"]
    
    ShellUtils --> RecordFuncs["Recording Functions<br>record(), just_record()"]
    ShellUtils --> ReplayFuncs["Replay Functions<br>replay(), rerun()"]
    ShellUtils --> TestFuncs["Test Functions<br>compare_test(), debug_test()"]
    ShellUtils --> CheckFuncs["Verification Functions<br>check(), just_check_record()"]
    
    PythonUtils --> DebuggerInteraction["Debugger Interaction<br>send_gdb(), expect_debugger()"]
    PythonUtils --> BreakpointFuncs["Breakpoint Functions<br>breakpoint_at_function()"]
    PythonUtils --> WatchpointFuncs["Watchpoint Functions<br>watchpoint_at_address()"]
    
    RecordFuncs --> RR["rr command"]
    ReplayFuncs --> RR
    TestFuncs --> RecordFuncs
    TestFuncs --> ReplayFuncs
    TestFuncs --> CheckFuncs
```

Sources: [src/test/util.sh:1-616](), [src/test/util.py:1-274]()

## Test Components

### Test Files

Each test typically consists of three components:

1. **Test Program (.c)**: C source code of the program to be tested
2. **Test Runner (.run)**: Shell script that invokes test functions
3. **Debugger Script (.py)**: Python script for tests that interact with a debugger

For example, the `watchpoint_unaligned` test consists of:
- `watchpoint_unaligned.c`: Program that sets up memory for watchpoint testing
- `watchpoint_unaligned.run`: Simple shell script that calls `debug_test`
- `watchpoint_unaligned.py`: Python script that interacts with the debugger to test watchpoints

Sources: [src/test/watchpoint_unaligned.c:1-28](), [src/test/watchpoint_unaligned.run:1-3](), [src/test/watchpoint_unaligned.py:1-23]()

### Shell Utilities (util.sh)

The `util.sh` script provides essential functions for test execution:

| Function | Purpose |
|----------|---------|
| `record` | Records execution of the test program |
| `replay` | Replays a recorded execution |
| `compare_test` | Records, replays, and verifies outputs match |
| `debug_test` | Records and replays with a debugger script |
| `check` | Verifies record and replay outputs match and contain a token |
| `delay_kill` | Delivers a signal to a process after a delay |
| `skip_if_no_syscall_buf` | Skips a test if syscall buffering is disabled |

Sources: [src/test/util.sh:284-306](), [src/test/util.sh:325-339](), [src/test/util.sh:489-515](), [src/test/util.sh:34-73](), [src/test/util.sh:233-282]()

### Python Utilities (util.py)

The `util.py` script provides functions for interacting with the debugger (GDB or LLDB):

| Function | Purpose |
|----------|---------|
| `expect_debugger` | Expects a specific response from the debugger |
| `send_gdb`/`send_lldb` | Sends a command to the debugger |
| `breakpoint_at_function` | Sets a breakpoint at a function |
| `watchpoint_at_address` | Sets a watchpoint at an address |
| `cont` | Continues execution in the debugger |
| `ok` | Exits the debugger and signals test success |

Sources: [src/test/util.py:24-203]()

## Test Types

### Compare Tests

Compare tests record a test program execution, replay it, and verify the outputs match.

```mermaid
sequenceDiagram
    participant TestScript as ".run Script"
    participant CompareTest as "compare_test()"
    participant Record as "record()"
    participant Replay as "replay()"
    participant Check as "check()"
    participant RR as "rr"
    
    TestScript->>CompareTest: compare_test "EXIT-SUCCESS"
    CompareTest->>Record: record $TESTNAME
    Record->>RR: rr record $LIB_ARG $RECORD_ARGS "$exe"
    RR-->>Record: record.out, record.err
    CompareTest->>Replay: replay
    Replay->>RR: rr replay
    RR-->>Replay: replay.out, replay.err
    CompareTest->>Check: check "EXIT-SUCCESS"
    Check->>Check: just_check_record "EXIT-SUCCESS"
    Check->>Check: just_check_replay_err
    Check->>Check: just_check_record_replay_match
    Check-->>CompareTest: test result
    CompareTest-->>TestScript: test result
```

Sources: [src/test/util.sh:489-505](), [src/test/util.sh:455-462]()

### Debug Tests

Debug tests record a test program execution, then replay it with a debugger attached and control it with a Python script.

```mermaid
sequenceDiagram
    participant TestScript as ".run Script"
    participant DebugTest as "debug_test()"
    participant Record as "record()"
    participant Debug as "debug()"
    participant RR as "rr"
    participant Python as "Python Script"
    participant Debugger as "Debugger"
    
    TestScript->>DebugTest: debug_test
    DebugTest->>Record: record $TESTNAME
    Record->>RR: rr record $LIB_ARG $RECORD_ARGS "$exe"
    RR-->>Record: record.out, record.err
    DebugTest->>Debug: debug
    Debug->>Debug: debug_gdb_only
    Debug->>Debug: debug_lldb_only
    Debug->>RR: rr replay with debugger
    RR->>Debugger: attach
    Debug->>Python: python3 $TESTNAME.py
    Python->>Debugger: send commands (via util.py)
    Debugger-->>Python: responses
    Python-->>Debug: test result (ok() or failed())
    Debug-->>DebugTest: test result
    DebugTest-->>TestScript: test result
```

Sources: [src/test/util.sh:512-525](), [src/test/util.sh:346-389]()

## Test Execution Flow

The test execution follows these steps:

```mermaid
graph TD
    Setup["Environment Setup<br>- Create temp directories<br>- Set environment variables<br>- Set up trap handler"] --> Record["Record Test Program<br>- Call record()<br>- Run rr record with options"]
    Record --> Replay["Replay Test Program<br>- Call replay()<br>- Run rr replay with options"]
    Replay --> Verify["Verify Test<br>- For compare_test: check outputs<br>- For debug_test: run debugger script"]
    Verify --> Result{"Test Passed?"}
    Result -->|"Yes"| CleanupSuccess["Success Cleanup<br>- Remove temp files<br>- Exit with success"]
    Result -->|"No"| CleanupFailure["Failure Cleanup<br>- Keep temp files<br>- Print replay instructions<br>- Exit with failure"]
```

Sources: [src/test/util.sh:80-96](), [src/test/util.sh:207-217]()

## Writing Tests

### Creating a Compare Test

A compare test verifies that recording and replaying produces the same output. Here's a simple example:

```bash
source `dirname $0`/util.sh
compare_test "EXIT-SUCCESS"
```

This test:
1. Records the test program (same name as the `.run` file without the extension)
2. Replays the recording
3. Verifies the outputs match and contain the text "EXIT-SUCCESS"

Sources: [src/test/util.sh:489-505](), [src/test/util.sh:11-16]()

### Creating a Debug Test

A debug test uses a Python script to interact with the debugger:

```bash
source `dirname $0`/util.sh
debug_test
```

With a corresponding Python script:

```python
from util import *

breakpoint = breakpoint_at_function('some_function')
cont()
expect_breakpoint_stop(breakpoint)
# Additional debugging commands
ok()
```

Sources: [src/test/util.sh:512-525](), [src/test/watchpoint_unaligned.py:1-23]()

## Example Test: watchpoint_unaligned

Let's examine the `watchpoint_unaligned` test as a complete example:

1. **Test Runner** (`watchpoint_unaligned.run`):
   ```bash
   source `dirname $0`/util.sh
   debug_test
   ```

2. **Test Program** (`watchpoint_unaligned.c`):
   ```c
   // Sets up memory regions and calls test() with addresses
   static void breakpoint(__attribute__((unused)) uintptr_t wp_addr) {}
   
   void test(uintptr_t wp_addr, uintptr_t store_addr) {
     breakpoint(wp_addr);
     *(uint16_t *)store_addr = 0x0101;
     // ...additional store operations with different sizes
   }
   
   int main(void) {
     // Set up aligned and unaligned addresses for testing
     // Call test() with different address combinations
     atomic_puts("EXIT-SUCCESS");
     return 0;
   }
   ```

3. **Debugger Script** (`watchpoint_unaligned.py`):
   ```python
   from util import *
   
   breakpoint = breakpoint_at_function('breakpoint')
   
   def test():
       for size in [2, 4, 8]:
           cont()
           expect_breakpoint_stop(breakpoint)
           up()
           expect_debugger('test')
           wp = watchpoint_at_address('wp_addr', size)
           cont()
           expect_watchpoint_stop(wp)
           delete_watchpoint(wp)
   
   test()
   test()
   test()
   ok()
   ```

This test verifies that watchpoints work correctly with different sizes and memory alignments:

1. The shell script calls `debug_test`
2. The test program is recorded
3. The Python script:
   - Sets a breakpoint at function `breakpoint()`
   - At each breakpoint, sets a watchpoint on variable `wp_addr` with different sizes
   - Verifies the watchpoint is hit correctly
   - Repeats for multiple test cases

Sources: [src/test/watchpoint_unaligned.run:1-3](), [src/test/watchpoint_unaligned.c:1-28](), [src/test/watchpoint_unaligned.py:1-23]()

## Debugging Failed Tests

When a test fails, the framework leaves behind the temporary directory containing the trace and logs. The failure message includes instructions for replaying:

```
Test $TESTNAME failed, leaving behind $tmp_workdir and $nontmp_workdir
To replay the failed test, run
 _RR_TRACE_DIR="$workdir" rr replay
```

Sources: [src/test/util.sh:90-95]()

## Advanced Features

### Conditional Test Execution

The framework provides functions to skip tests under certain conditions:

```bash
skip_if_no_syscall_buf     # Skip if syscall buffering is disabled
skip_if_syscall_buf        # Skip if syscall buffering is enabled
skip_if_test_32_bit        # Skip if test is 32-bit
skip_if_rr_32_bit          # Skip if rr is 32-bit
```

Sources: [src/test/util.sh:233-273]()

### Signal Testing

The `delay_kill` function can deliver signals to test programs after a delay:

```bash
delay_kill SIGINT 2 my_test &
record my_test
wait
```

Sources: [src/test/util.sh:34-73]()

### Checkpoint Testing

The `checkpoint_test` function tests the debugger at different events in the recording:

```bash
checkpoint_test my_test 3 5  # Attach debugger at events with stride 3-5
```

Sources: [src/test/util.sh:542-590]()

## Environment Variables

Several environment variables affect test behavior:

| Variable | Purpose |
|----------|---------|
| `RECORD_ARGS` | Additional arguments for `rr record` |
| `RR_TRUST_TEMP_FILES` | Makes rr treat temp files as durable |
| `_RR_TRACE_DIR` | Directory for storing the trace |
| `_RR_CPU_LOCK_FILE` | Coordinates CPU usage between rr processes |

Sources: [src/test/util.sh:18-21](), [src/test/util.sh:162-167]()

---

# Page: Release Process

# Release Process

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [release-process/distro-configs/centos9.json](release-process/distro-configs/centos9.json)
- [release-process/distro-configs/debian11.json](release-process/distro-configs/debian11.json)
- [release-process/distro-configs/debian12.json](release-process/distro-configs/debian12.json)
- [release-process/distro-configs/ubuntu20-lts.json](release-process/distro-configs/ubuntu20-lts.json)
- [release-process/distro-configs/ubuntu22-lts.json](release-process/distro-configs/ubuntu22-lts.json)
- [release-process/rr-testing.sh](release-process/rr-testing.sh)
- [release-process/test-system.py](release-process/test-system.py)

</details>



This page documents the release testing and validation process for rr. It describes the automated system used to test rr builds across various Linux distributions and architectures before officially releasing a new version.

## 1. Release Testing Overview

The rr project uses an AWS-based testing infrastructure to validate builds across multiple Linux distributions and architectures (x86_64 and arm64). This ensures that each release works correctly across the supported platforms and helps catch distribution-specific issues before a release is published.

The release testing process involves:

1. Spinning up clean virtual machines for each target distribution/architecture
2. Building rr from the specified git revision
3. Running the test suite
4. Performing integration tests with applications like Firefox and LibreOffice
5. Optionally building distribution packages (RPM, DEB, etc.)

```mermaid
flowchart TB
    subgraph "Local Machine"
        Tester["Release Tester"]
        Test["test-system.py"]
        Config["Distro Config Files"]
    end
    
    subgraph "AWS"
        EC2["EC2 Instance"]
        subgraph "VM Process"
            Clone["Git Clone rr"]
            Build["Build rr"]
            UnitTest["Run Test Suite"]
            AppTest["Application Tests"]
            Package["Package Distribution Files"]
        end
    end
    
    Tester --> |"Invokes"| Test
    Test --> |"Reads"| Config
    Test --> |"Launches"| EC2
    EC2 --> Clone
    Clone --> Build
    Build --> UnitTest
    UnitTest --> AppTest
    AppTest --> Package
    Package --> |"Copy dist files"| Tester
```

Sources: [release-process/test-system.py:1-203](), [release-process/rr-testing.sh:1-106]()

## 2. Testing Infrastructure

### 2.1 Components

The release testing system consists of several key components:

1. **test-system.py** - The main Python script that orchestrates the testing process
2. **rr-testing.sh** - A bash script that runs on the EC2 instance to build and test rr
3. **Distro configuration files** - JSON files with distribution-specific settings

```mermaid
classDiagram
    class Ec2Vm {
        +instance
        +distro_name
        +user
        +keypair_pem_file
        +ec2
        +ec2_client
        +__init__(machine_type, architecture, distro_config, keypair_pem_file)
        +wait_for_ssh()
        +ssh(cmd, input)
        +scp_from(options, src, dst)
        +terminate()
    }
    
    class TestSystem {
        +parse_args()
        +load_distro_config()
        +launch_vm()
        +run_tests()
        +collect_artifacts()
    }
    
    class DistroConfig {
        +name
        +ami_owner
        +ami_name_pattern
        +user
        +setup_commands
        +install_build_deps
        +install_app_test_deps
        +exclude_tests
    }
    
    TestSystem --> Ec2Vm : creates
    TestSystem --> DistroConfig : loads
```

Sources: [release-process/test-system.py:25-132]()

### 2.2 EC2 Instance Management

The `Ec2Vm` class in `test-system.py` handles the lifecycle of EC2 instances used for testing:

1. **Instance Creation**: It finds the most recent AMI matching the distribution pattern and launches an EC2 instance
2. **SSH Connection**: It establishes an SSH connection to the instance for command execution
3. **File Transfer**: It transfers files between the local machine and the EC2 instance
4. **Termination**: It terminates the instance when testing is complete

Sources: [release-process/test-system.py:25-132]()

## 3. Release Testing Workflow

### 3.1 Test Execution Process

The following sequence diagram illustrates the workflow of the release testing process:

```mermaid
sequenceDiagram
    participant Tester as "Tester"
    participant TestScript as "test-system.py"
    participant AWS as "AWS EC2"
    participant VM as "VM Instance"
    participant GitHub as "GitHub"
    
    Tester->>TestScript: Invoke with distro config, architecture, and git revision
    TestScript->>AWS: Create EC2 instance with appropriate AMI
    AWS->>VM: Boot VM
    TestScript->>VM: Wait for SSH access
    TestScript->>VM: Upload rr-testing.sh script
    VM->>VM: Run setup commands
    VM->>VM: Install build dependencies
    VM->>GitHub: Clone rr repository
    VM->>GitHub: Checkout specified git revision
    VM->>VM: Build rr
    VM->>VM: Run test suite
    VM->>VM: Run application tests (Firefox, LibreOffice)
    VM->>VM: Build distribution packages (optional)
    TestScript->>VM: Download distribution packages (optional)
    TestScript->>AWS: Terminate EC2 instance
    TestScript->>Tester: Report test results
```

Sources: [release-process/test-system.py:133-202](), [release-process/rr-testing.sh:14-105]()

### 3.2 Build and Test Steps

On the EC2 instance, the following steps are performed by the `rr-testing.sh` script:

1. **Environment Setup**: Update package repositories and upgrade system packages
2. **Dependency Installation**: Install build and application test dependencies
3. **rr Build**:
   - Clone the rr repository from GitHub
   - Check out the specified git revision
   - Configure the build with CMake
   - Build rr using Ninja
4. **System Configuration**:
   - Configure performance event access for rr
   - Configure ptrace_scope for debugging
   - Configure AppArmor for user namespaces
5. **Test Suite Execution**: Run the test suite using CTest
6. **Application Tests**:
   - Test Firefox functionality (on x86_64 only)
   - Test LibreOffice functionality
7. **Package Building** (optional): Build distribution packages

Sources: [release-process/rr-testing.sh:14-105]()

## 4. Supported Distributions and Architectures

The release testing system supports multiple Linux distributions and architectures. Each distribution has its own configuration file in the `release-process/distro-configs/` directory.

| Distribution | x86_64 | arm64 | File |
|--------------|--------|-------|------|
| Ubuntu 22.04 LTS | ✓ | ✓ | ubuntu22-lts.json |
| Ubuntu 20.04 LTS | ✓ | - | ubuntu20-lts.json |
| Debian 12 | ✓ | ✓ | debian12.json |
| Debian 11 | ✓ | - | debian11.json |
| CentOS Stream 9 | ✓ | ✓ | centos9.json |

Each distribution configuration specifies:
- AMI information for locating the correct VM image
- User account for SSH access
- Setup commands for environment preparation
- Package lists for build and test dependencies
- Architecture-specific settings
- Tests to exclude (if any)

Sources: [release-process/distro-configs/ubuntu22-lts.json:1-19](), [release-process/distro-configs/debian12.json:1-19](), [release-process/distro-configs/centos9.json:1-18]()

## 5. Running Release Tests

To run the release tests, use the `test-system.py` script with the appropriate arguments:

```
python release-process/test-system.py <distro-config-json> <architecture> <keypair-pem-file> [options]
```

Required arguments:
- `distro-config-json`: Path to the distribution configuration file
- `architecture`: Target architecture (`x86_64` or `arm64`)
- `keypair-pem-file`: Path to the AWS keypair PEM file for SSH access

Optional arguments:
- `--git-revision`: Git revision to test (default: master)
- `--cpack-generators`: CPack generators to use for packaging (default: TGZ)
- `--timeout`: Timeout for SSH commands in seconds (default: 1200)
- `--machine-type`: EC2 instance type to use
- `--keep-vm`: Keep the VM running after tests complete
- `--keep-vm-on-error`: Keep the VM running if tests fail
- `--dist-files-dir`: Directory to save distribution packages

Sources: [release-process/test-system.py:12-23]()

## 6. Building Distribution Packages

The release testing system can build distribution packages using CPack. This is controlled by the `--cpack-generators` option and the `--dist-files-dir` option:

1. The `--cpack-generators` option specifies which package formats to build (e.g., `TGZ`, `RPM`, `DEB`)
2. If `--dist-files-dir` is provided, the script will copy the built packages to the specified directory

When building packages:
1. The script sets `build_dist=1` in the environment
2. After tests complete successfully, it runs `ninja package` to build the packages
3. It creates a symbolic link from `/tmp/dist` to the build directory
4. It copies the packages from the VM to the specified local directory

Sources: [release-process/test-system.py:22-23](), [release-process/test-system.py:183-193](), [release-process/rr-testing.sh:101-105]()

## 7. Integration Tests

In addition to running the standard test suite, the release testing process includes integration tests with real-world applications to ensure rr works correctly with complex software.

### 7.1 Firefox Testing

On x86_64 platforms, the release testing process includes testing with Firefox:

1. Downloads the latest Firefox release
2. Creates a new Firefox profile
3. Launches Firefox with a test page
4. Records the session with rr
5. Replays the session to verify it was recorded correctly

### 7.2 LibreOffice Testing

The release testing process also includes testing with LibreOffice:

1. Clears any existing LibreOffice configuration
2. Launches LibreOffice with a test document
3. Records the session with rr
4. Replays the session to verify it was recorded correctly

These integration tests help ensure that rr can handle complex applications with many dependencies and sophisticated rendering pipelines.

Sources: [release-process/rr-testing.sh:53-99]()

---

# Page: Debugging rr Itself

# Debugging rr Itself

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [scripts/rr-gdb-script-host.py](scripts/rr-gdb-script-host.py)
- [src/DebuggerExtensionCommand.h](src/DebuggerExtensionCommand.h)
- [src/Dwarf.cc](src/Dwarf.cc)
- [src/Dwarf.h](src/Dwarf.h)
- [src/ElfReader.cc](src/ElfReader.cc)
- [src/ElfReader.h](src/ElfReader.h)
- [src/ExportImportCheckpoints.cc](src/ExportImportCheckpoints.cc)
- [src/ExportImportCheckpoints.h](src/ExportImportCheckpoints.h)
- [src/SourcesCommand.cc](src/SourcesCommand.cc)
- [src/TaskishUid.h](src/TaskishUid.h)
- [src/cpp_supplement.h](src/cpp_supplement.h)
- [src/log.cc](src/log.cc)
- [src/log.h](src/log.h)

</details>



This document provides guidance on how to debug the rr codebase itself, including logging facilities, debugging techniques, and tools specific to rr development. For information about using rr to debug other programs, see the other documentation sections.

## 1. rr Logging System

rr has a comprehensive logging system that enables developers to understand what's happening inside the application. The logging system is configurable to produce varying levels of detail for different components.

### 1.1 Log Levels

rr defines several log levels with increasing verbosity:

| Log Level | Macro | Description |
|-----------|-------|-------------|
| `LOG_fatal` | `FATAL()` | Fatal errors that cause immediate termination |
| `LOG_error` | `LOG(error)` | Serious errors that don't require termination |
| `LOG_warn` | `LOG(warn)` | Warnings about potential issues |
| `LOG_info` | `LOG(info)` | Informational messages about normal operation |
| `LOG_debug` | `LOG(debug)` | Detailed diagnostic information |

Sources: [src/log.h:23-24](src/log.h:23-24), [src/log.h:178-180](src/log.h:178-180), [src/log.h:192-194](src/log.h:192-194)

### 1.2 Configuring Logging

#### Environment Variables

The primary way to configure rr's logging is through environment variables:

```bash
# Set global log level
export RR_LOG=info

# Set module-specific log levels
export RR_LOG=all:warn,task:debug,syscall:info

# When running under rr
export RR_UNDER_RR_LOG=debug
```

The `RR_LOG` variable accepts a comma-separated list of `module:level` pairs. Setting a level for `all` changes the default level for all modules.

You can also redirect log output to a file:

```bash
# Write logs to a file
export RR_LOG_FILE=/path/to/log.txt

# Append logs to an existing file
export RR_APPEND_LOG_FILE=/path/to/log.txt
```

For capturing logs in memory (useful for crash analysis):

```bash
# Capture the last 100KB of logs in memory
export RR_LOG_BUFFER=102400
```

Sources: [src/log.cc:187-196](src/log.cc:187-196), [src/log.cc:209-235](src/log.cc:209-235)

### 1.3 Logging Architecture

rr's logging system is designed to be efficient and flexible, with different components working together.

```mermaid
flowchart TD
    subgraph "Log Configuration"
        env["Environment Variables\n(RR_LOG, RR_UNDER_RR_LOG)"] --> apply["apply_log_spec_from_env()"]
        apply --> parse["apply_log_spec()"]
        parse --> map["level_map"]
    end
    
    subgraph "Log Generation"
        macros["Logging Macros\nLOG(), FATAL()"] --> stream["NewlineTerminatingOstream"]
        stream --> check{"is_logging_enabled()"}
        check -->|"Yes"| log_stream["log_stream()"]
        check -->|"No"| discard["(discarded)"]
        
        module_cache["LogModule cache"] <--> get_module["get_log_module()"]
        get_module --> level["get_log_level()"]
        level --> map
        level --> check
    end
    
    subgraph "Log Output"
        log_stream --> flush["flush_log_stream()"]
        flush --> output{log_buffer?}
        output -->|"Yes"| buffer["Circular Memory Buffer"]
        output -->|"No"| file["Log File/stderr"]
    end
```

Sources: [src/log.h:178-180](src/log.h:178-180), [src/log.cc:306-334](src/log.cc:306-334), [src/log.cc:142-148](src/log.cc:142-148)

### 1.4 Module-Based Logging

rr divides its code into logical modules based on source file names. For example, the file `src/Task.cc` becomes the module `task`. Each module can have its own log level, allowing focused debugging of specific components.

For performance-sensitive code paths, you can use cached module references:

```cpp
// Define once at file scope
FILE_CACHE_LOG_MODULE();

// Use in functions
LOGM(debug) << "This uses cached module lookup";
```

Sources: [src/log.h:183-189](src/log.h:183-189), [src/log.cc:250-265](src/log.cc:250-265)

## 2. Debugging rr with GDB

### 2.1 Basic GDB Debugging

When debugging rr with GDB, you can use standard GDB techniques, but there are some special considerations:

1. rr is a ptrace-based tool that interacts deeply with the kernel
2. rr is often running multiple processes and threads
3. The most interesting bugs may occur during recording or replay of other programs

For basic debugging:

```bash
# Build rr with debug symbols
cd /path/to/rr
cmake -DCMAKE_BUILD_TYPE=Debug .
make -j$(nproc)

# Run with GDB
gdb --args ./bin/rr record your_program
```

Sources: [src/log.cc:406-428](src/log.cc:406-428)

### 2.2 Debugging rr while Recording or Replaying

When debugging rr while it's recording or replaying another program, you'll need to understand rr's task model and state management.

```mermaid
sequenceDiagram
    participant GDB as GDB
    participant rr as rr Process
    participant Target as Target Process
    
    GDB->>rr: Attach with GDB
    rr->>Target: ptrace control
    
    Note over rr,Target: rr uses ptrace to control target
    
    GDB->>rr: Set breakpoint in rr code
    rr->>Target: Interact with target
    rr->>rr: Hit breakpoint
    rr->>GDB: Notify breakpoint hit
    GDB->>rr: Examine rr state
```

The key challenge when debugging rr is understanding the complex state maintained for the target processes.

Sources: [src/log.cc:480-521](src/log.cc:480-521)

### 2.3 GDB Script Integration

rr includes a Python script to assist with debugging in certain scenarios:

```bash
# Debug with GDB script assistance
gdb -x /path/to/rr/scripts/my-gdb-script.py --args ./bin/rr ...
```

The `rr-gdb-script-host.py` script can be used to emulate the GDB runtime environment for certain operations.

Sources: [scripts/rr-gdb-script-host.py:1-205](scripts/rr-gdb-script-host.py:1-205)

## 3. Emergency Debugging

rr has built-in support for emergency debugging when critical assertions fail, allowing you to debug issues that would otherwise result in a crash.

### 3.1 Assertions

rr provides specialized assertion macros that can trigger emergency debugging:

```cpp
// Basic assertion that will trigger emergency debugging if condition is false
ASSERT(task, condition);

// Assertion with additional diagnostics
ASSERT_ACTIONS(task, condition, << "Additional information" << value);

// Debug assertion that only checks in debug builds
DEBUG_ASSERT(condition);
```

When an assertion fails, rr will:
1. Log detailed information about the failure
2. Dump the task's pending events
3. Launch an emergency debugging session

Sources: [src/log.h:206-240](src/log.h:206-240), [src/log.cc:523-543](src/log.cc:523-543)

### 3.2 Emergency Debugging Flow

```mermaid
flowchart TD
    assertion["ASSERT(task, condition)"] -->|"condition == false"| log["Log failure details"]
    log --> dump["t->log_pending_events()"]
    dump --> debug["start_emergency_debug(t)"]
    debug --> ftrace["ftrace::stop()"]
    debug --> sig["Enable SIGINT handling"]
    debug --> trace["Dump last events from trace"]
    trace --> launch["emergency_debug(t)"]
    launch --> gdb["Launch debugger session"]
```

This emergency debugging gives you an opportunity to examine the state of rr at the point of failure, making it easier to understand complex issues.

Sources: [src/log.cc:480-521](src/log.cc:480-521), [src/log.cc:523-543](src/log.cc:523-543)

## 4. Advanced Debugging Techniques

### 4.1 Checkpoint-Based Debugging

rr includes a checkpoint system that can be useful for debugging. You can create checkpoints and then run different debugging commands on each one:

```bash
# Create a checkpoint socket
export CHECKPOINT_SOCKET=/tmp/rr-checkpoint-socket
rr replay --export-checkpoints=1000,5,$CHECKPOINT_SOCKET trace-dir

# In another terminal, connect to the checkpoint
rr checkpoint-cmd $CHECKPOINT_SOCKET your-command
```

This allows you to examine the program state at specific points without restarting the replay from the beginning.

Sources: [src/ExportImportCheckpoints.cc:26-270](src/ExportImportCheckpoints.cc:26-270)

### 4.2 Debugging Symbol and Source Resolution

rr has sophisticated mechanisms for resolving debug symbols and source files. When debugging issues with source resolution:

```bash
# Enable detailed logging for sources-related code
export RR_LOG=sources:debug
```

The `sources` command in rr generates JSON information about binary files, debug info, and source files. Understanding this system can help debug symbol resolution problems.

rr can also use GDB scripts to locate debug information through the `rr-gdb-script-host.py` helper.

Sources: [src/SourcesCommand.cc:35-55](src/SourcesCommand.cc:35-55), [scripts/rr-gdb-script-host.py:178-204](scripts/rr-gdb-script-host.py:178-204)

### 4.3 Debugging ELF and DWARF Processing

rr includes its own ELF and DWARF parsing code for handling debugging information. When debugging issues with symbols or source mapping:

```mermaid
flowchart TD
    elfReader["ElfReader"] --> readers["ElfReaderImpl<Arch>"]
    readers --> sections["Section parsing"]
    readers --> symbols["Symbol tables"]
    readers --> debugInfo["Debug information"]
    
    dwarf["DwarfSpan"] --> cu["DwarfCompilationUnit"]
    cu --> die["DwarfDIE"]
    cu --> lines["DwarfLineNumberTable"]
    
    elfReader --> dwarfSection["dwarf_section()"]
    dwarfSection --> dwarf
```

Understanding the flow of symbol and debug information through these components can help diagnose issues with source mapping, breakpoints, and other debugging features.

Sources: [src/ElfReader.cc:21-683](src/ElfReader.cc:21-683), [src/Dwarf.cc:13-230](src/Dwarf.cc:13-230)

## 5. Debugging Tips and Tricks

### 5.1 Forcing Fatal Errors to Produce Core Dumps

You can set an environment variable to make rr abort on warnings and errors, which can be useful for automated testing and debugging:

```bash
export RR_FATAL_ERRORS_AND_WARNINGS=1
```

This will cause rr to abort upon encountering LOG_warn or LOG_error messages, producing a core dump that can be analyzed.

Sources: [src/log.cc:433-438](src/log.cc:433-438)

### 5.2 Using Circular Logging for Post-Mortem Analysis

Circular logging buffers are useful for capturing the most recent log messages before a crash:

```bash
# Keep the last 1MB of logs in memory
export RR_LOG_BUFFER=1048576
```

When rr crashes, the logs will be dumped, giving you the most recent activity leading up to the crash.

Sources: [src/log.cc:306-334](src/log.cc:306-334)

### 5.3 Debugging rr while Running under rr

You can run rr under rr (meta-recording), which can be useful for tracking down non-deterministic issues:

```bash
# Record rr while it's recording another program
rr record rr record your_program

# Use a different log configuration when running under rr
export RR_UNDER_RR_LOG=debug
```

Note that some performance counters won't be available when running rr under rr.

Sources: [src/log.cc:187-196](src/log.cc:187-196)

## 6. Common Debugging Scenarios

### 6.1 Debugging Task Transitions

When debugging issues with task creation, destruction, or state transitions, focus on:

```bash
export RR_LOG=task:debug,syscall:debug
```

Pay attention to task state transitions and task registry operations.

### 6.2 Debugging Replay Divergence

When replay diverges from recording:

```bash
export RR_LOG=replay:debug,syscall:debug,event:debug
```

Look for discrepancies between the recorded event and the replay state.

### 6.3 Debugging Memory Mapping Issues

For memory mapping problems:

```bash
export RR_LOG=address_space:debug,mmap:debug
```

Watch for mapping/unmapping operations and permission changes.

### 6.4 Debugging Symbol and Source Resolution

When source file paths or symbols aren't properly resolved:

```bash
export RR_LOG=sources:debug,elf:debug
```

Examine debug info processing and path resolution.

Sources: [src/SourcesCommand.cc:300-871](src/SourcesCommand.cc:300-871)

## 7. Summary

Debugging rr itself requires understanding the specialized tools and techniques described in this document. By using the logging system effectively, creating appropriate debugging sessions, and leveraging emergency debugging features, you can diagnose and fix issues in rr's codebase more efficiently.

Remember that rr operates at a deep level in the system, interacting with the kernel ptrace facilities, managing processes, and handling complex debug information. The tools described here help you navigate that complexity when tracking down bugs in rr itself.