<!-- source: DeepWiki mcp.deepwiki.com · repo rr-debugger/rr · page 2 Core Concepts · fetched 2026-11-16 -->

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

