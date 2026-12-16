<!-- source: DeepWiki mcp.deepwiki.com · repo snipersim/snipersim · page 4 Instrumentation and Tracing · fetched 2026-11-22 -->

# Instrumentation and Tracing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pin/lite/routine_replace.cc](pin/lite/routine_replace.cc)
- [pin/lite/routine_replace.h](pin/lite/routine_replace.h)
- [pin/local_storage.h](pin/local_storage.h)
- [pin/pin_sim.cc](pin/pin_sim.cc)
- [sift/recorder/emulation.cc](sift/recorder/emulation.cc)
- [sift/recorder/globals.cc](sift/recorder/globals.cc)
- [sift/recorder/globals.h](sift/recorder/globals.h)
- [sift/recorder/recorder_base.cc](sift/recorder/recorder_base.cc)
- [sift/recorder/recorder_control.cc](sift/recorder/recorder_control.cc)
- [sift/recorder/recorder_control.h](sift/recorder/recorder_control.h)
- [sift/recorder/syscall_modeling.cc](sift/recorder/syscall_modeling.cc)
- [sift/recorder/threads.cc](sift/recorder/threads.cc)
- [sift/recorder/threads.h](sift/recorder/threads.h)
- [sift/sift_format.h](sift/sift_format.h)
- [sift/sift_reader.cc](sift/sift_reader.cc)
- [sift/sift_reader.h](sift/sift_reader.h)
- [sift/sift_writer.cc](sift/sift_writer.cc)
- [sift/sift_writer.h](sift/sift_writer.h)

</details>



This page documents Sniper's instrumentation and tracing infrastructure, which enables the simulator to collect detailed information about program execution. Instrumentation is the process of adding monitoring code to an application, while tracing refers to recording and analyzing the execution behavior.

## Overview

Sniper uses a combination of dynamic binary instrumentation through PIN and a custom trace format called SIFT (Sniper Instruction Flow Trace) to efficiently capture application behavior. The instrumentation system is responsible for:

1. Collecting instruction-level execution information.
2. Tracking routine (function) entry and exit points.
3. Monitoring memory accesses and system calls.
4. Supporting different instrumentation modes for various simulation requirements.

```mermaid
flowchart TD
    subgraph "Natural Language Space"
        App["Target Application"]
        Format["SIFT Trace Format"]
        Analysis["Performance Analysis"]
    end

    subgraph "Code Entity Space"
        PIN["pin_sim.cc / pin.H"]
        Writer["Sift::Writer (sift_writer.cc)"]
        Reader["Sift::Reader (sift_reader.cc)"]
        RT["RoutineTracer (routine_tracer.cc)"]
        Emu["emulation.cc"]
    end

    App --> PIN
    PIN --> Writer
    PIN --> Emu
    Writer -.->|".sift file"| Reader
    Reader --> RT
    RT --> Analysis
    Format --- Writer
    Format --- Reader
```

Sources: [sift/sift_writer.cc:42-59](), [sift/sift_reader.cc:19-51](), [pin/pin_sim.cc:1-18]()

## SIFT Format

The SIFT (Sniper Instruction Flow Trace) format is a compact binary format designed for efficiently capturing and transmitting instruction execution details. It supports features like zlib compression [sift/sift_format.h:41](), 32/64-bit architectures [sift/sift_format.h:42](), and physical address mapping [sift/sift_format.h:44]().

### Format Structure

The SIFT format includes:
- A header (`Sift::Header`) containing a magic number (`0x54464953`) and options [sift/sift_format.h:24-37]().
- Records for different types of events (instructions, syscalls, etc.) encapsulated in the `Sift::Record` union [sift/sift_format.h:47-89]().

```mermaid
classDiagram
    class Header {
        uint32_t magic
        uint32_t size
        uint64_t options
    }
    
    class Record {
        <<union>>
        Instruction instruction
        InstructionExt instructionExt
        Other other
    }
    
    class Instruction {
        uint8_t size:4
        uint8_t num_addresses:2
        uint8_t is_branch:1
        uint8_t taken:1
        uint64_t addresses[]
    }
    
    class Other {
        uint8_t zero
        uint8_t type
        uint32_t size
        uint8_t data[]
    }
    
    Record <|-- Instruction
    Record <|-- Other
```

Sources: [sift/sift_format.h:24-89]()

### Record Types

The SIFT format defines various record types through the `RecOtherType` enum [sift/sift_format.h:91-120]():

| Record Type | Purpose |
|------------|---------|
| `RecOtherIcache` | Instruction cache page contents [sift/sift_format.h:92]() |
| `RecOtherSyscallRequest` | Request to simulate a system call [sift/sift_format.h:94]() |
| `RecOtherNewThread` | Notification of thread creation [sift/sift_format.h:96]() |
| `RecOtherMagicInstruction` | Handling of `sim_api.h` markers [sift/sift_format.h:107]() |
| `RecOtherInstructionCount` | Reporting instruction counts in fast-forward [sift/sift_format.h:115]() |

For details on how these records are serialized and parsed, see [SIFT Format and Processing](#4.2).

## Instrumentation Components

### SIFT Writer and Recorder
The `Sift::Writer` class (used by the `sift_recorder` Pintool) captures execution info. It maintains an `icache` to avoid redundant instruction bytes [sift/sift_writer.cc:53]() and manages virtual-to-physical address mappings if `KnobSendPhysicalAddresses` is enabled [sift/recorder/globals.cc:13]().

The `recorder_control.cc` component manages the Region of Interest (ROI) by switching instrumentation modes via `setInstrumentationMode()` [sift/recorder/recorder_control.cc:131-157]().

### PIN Interface
Sniper's frontend (either integrated in `pin_sim.cc` or standalone in `sift_recorder`) uses PIN to insert callbacks:
- `traceCallback`: Handles basic block instrumentation and mode switching [pin/pin_sim.cc:188-213]().
- `instructionCallback`: Inserts performance modeling calls [pin/pin_sim.cc:140-155]().
- `emulateSyscallFunc`: Captures system call arguments and redirects them to the simulator [sift/recorder/syscall_modeling.cc:45-179]().

For details on the dynamic instrumentation logic and multi-mode execution, see [PIN Interface](#4.1).

## Routine Tracing

Routine tracing captures function entry and exit events, enabling analysis of program behavior at the function level. This is controlled by `KnobRoutineTracing` [sift/recorder/globals.cc:17]().

### RoutineTracer Infrastructure
The `RoutineTracer` class manages routine metadata and creates `RoutineTracerThread` instances to track call stacks for each simulated thread [common/system/routine_tracer.h:27-86]().

Key implementations include:
- `RoutineTracerFunctionStats`: Collects CPI, instruction counts, and cache statistics per function [common/system/routine_tracer_funcstats.h:12-126]().
- `MemoryTracker`: Instruments `malloc` and `free` to track memory allocation patterns [pin/lite/routine_replace.cc:81-99]().

For details on call stack management and performance attribution, see [Routine Tracing](#4.3).

## Advanced Features

### Emulation
Sniper emulates sensitive instructions and time-related syscalls to maintain simulation consistency:
- **CPUID/RDTSC**: Redirected to the simulator to return simulated cycles or feature sets [sift/recorder/emulation.cc:12-61]().
- **Time**: `clock_gettime` and `gettimeofday` return simulated time [sift/recorder/emulation.cc:89-141]().
- **OpenMP**: Specific hacks like `emuKmpReapMonitor` ensure the ICC OpenMP runtime terminates correctly [sift/recorder/emulation.cc:143-163]().

### System Call Modeling
System calls are handled in `syscall_modeling.cc`. Some calls are emulated (e.g., `SYS_futex`, `SYS_sched_setaffinity`) while others are passed through to the OS after being recorded (e.g., `SYS_read`, `SYS_write`) [sift/recorder/syscall_modeling.cc:154-177]().

Sources: [sift/recorder/emulation.cc:1-177](), [sift/recorder/syscall_modeling.cc:1-180]()

---

