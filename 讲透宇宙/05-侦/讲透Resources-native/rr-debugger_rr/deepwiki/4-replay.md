<!-- source: DeepWiki mcp.deepwiki.com · repo rr-debugger/rr · page 4 Replay · fetched 2026-11-16 -->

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

