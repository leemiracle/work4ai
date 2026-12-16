<!-- source: DeepWiki mcp.deepwiki.com · repo rr-debugger/rr · page 1 Overview · fetched 2026-11-16 -->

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

