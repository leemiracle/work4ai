<!-- source: DeepWiki mcp.deepwiki.com · repo rr-debugger/rr · page 3 Recording · fetched 2026-11-16 -->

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

