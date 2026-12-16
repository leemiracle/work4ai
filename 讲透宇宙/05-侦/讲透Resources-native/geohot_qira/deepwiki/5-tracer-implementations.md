<!-- source: DeepWiki mcp.deepwiki.com · repo geohot/qira · page 5 Tracer Implementations · fetched 2026-11-16 -->

# Tracer Implementations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tracers/pin/.gitignore](tracers/pin/.gitignore)
- [tracers/pin/makefile](tracers/pin/makefile)
- [tracers/pin/qirapin.cpp](tracers/pin/qirapin.cpp)
- [tracers/pin/strace/gen_tables.py](tracers/pin/strace/gen_tables.py)
- [tracers/pin/strace/osx_gen.py](tracers/pin/strace/osx_gen.py)
- [tracers/pin/strace/osx_syscalls.h](tracers/pin/strace/osx_syscalls.h)
- [tracers/pin/strace/syscallents_32.h](tracers/pin/strace/syscallents_32.h)
- [tracers/pin/strace/syscallents_64.h](tracers/pin/strace/syscallents_64.h)
- [tracers/pin_build.sh](tracers/pin_build.sh)
- [tracers/qemu_build.sh](tracers/qemu_build.sh)

</details>



This page documents the tracer backends used by QIRA (QEMU Interactive Runtime Analyser) to collect runtime information from target programs. Tracers are responsible for executing binaries while recording execution details such as instructions, memory access, register values, and system calls. QIRA currently supports two main tracing backends: QEMU and PIN.

## Overview

Tracers form a critical component of QIRA's architecture, serving as the foundation for all dynamic analysis capabilities. They execute the target binary in a controlled environment, capturing detailed execution information that is stored in QIRA's trace database for later analysis and visualization.

```mermaid
flowchart TD
    subgraph "Tracer Selection"
        Binary["Target Binary"]
        Platform["Platform Detection"]
        Binary --> Platform
        Platform --> Decision{"Tracer Selection"}
        Decision -->|"Linux/ARM/MIPS/etc"| QEMU["QEMU Tracer"]
        Decision -->|"Windows/macOS/Linux x86"| PIN["PIN Tracer"]
    end
    
    subgraph "Data Collection"
        QEMU --> Trace["Trace Data"]
        PIN --> Trace
        Trace --> Database[("QIRA Trace Database")]
    end
    
    subgraph "Trace Consumption"
        Database --> WebUI["Web UI"]
        Database --> StaticAnalysis["Static Analysis"]
    end
```

Sources: [tracers/qemu_build.sh](), [tracers/pin_build.sh](), [tracers/pin/qirapin.cpp:26-59]()

## Tracer Responsibilities

All tracer implementations in QIRA are responsible for:

1. **Execution Control**: Running the target binary in a controlled environment
2. **Instruction Tracing**: Recording each instruction as it executes
3. **Memory Access Tracking**: Monitoring reads and writes to memory
4. **Register Tracking**: Recording changes to CPU registers
5. **System Call Tracing**: Capturing system calls and their parameters/results
6. **Change Logging**: Storing all state changes in QIRA's trace database format

The collected data is stored in a standardized format known as the "change log," which contains records of all changes to memory and registers during program execution.

### Trace Data Format

```mermaid
classDiagram
    class LogState {
        uint32_t change_count
        uint32_t changelist_number
        uint32_t is_filtered
        uint32_t first_changelist_number
        uint32_t parent_id
        uint32_t this_pid
    }
    
    class Change {
        uint64_t address
        uint64_t data
        uint32_t changelist_number
        uint32_t flags
    }
    
    LogState "1" -- "*" Change : contains
    
    class Flags {
        <<enumeration>>
        IS_VALID (0x80000000)
        IS_WRITE (0x40000000)
        IS_MEM (0x20000000)
        IS_START (0x10000000)
        IS_SYSCALL (0x08000000)
        SIZE_MASK (0xFF)
    }
    
    Change -- Flags : uses
```

Sources: [tracers/pin/qirapin.cpp:237-258]()

## QEMU Tracer

The QEMU tracer leverages a modified version of QEMU to capture program execution details. It provides support for a wide range of architectures, making it particularly valuable for analyzing non-x86 binaries.

### Supported Architectures

The QEMU tracer supports the following architectures:

| Architecture | Status |
|--------------|--------|
| i386         | Supported |
| x86_64       | Supported |
| ARM          | Supported |
| PowerPC      | Supported |
| AArch64      | Supported |
| MIPS         | Supported |
| MIPS Little Endian | Supported |

### Implementation

The QEMU-based tracer is built with special flags that enable TCG (Tiny Code Generator) interpreter and debug capabilities. This allows QIRA to intercept and record operations as they are translated and executed by QEMU.

```mermaid
flowchart LR
    subgraph "QEMU Tracer Architecture"
        Binary["Target Binary"] --> QEMU["Modified QEMU"]
        QEMU --> TCG["TCG Interpreter"]
        TCG --> Execution["Execution Tracking"]
        Execution --> MemAccess["Memory Access Tracking"]
        Execution --> RegChange["Register Change Tracking"]
        Execution --> Syscalls["System Call Tracking"]
        
        MemAccess --> TraceData["Trace Data"]
        RegChange --> TraceData
        Syscalls --> TraceData
    end
```

Sources: [tracers/qemu_build.sh:9-11]()

## PIN Tracer

The PIN tracer uses Intel's PIN dynamic binary instrumentation framework to monitor program execution. It offers cross-platform support for Windows, Linux, and macOS on x86/x86_64 architectures.

### Platform Support

| Platform | Architecture | Status |
|----------|--------------|--------|
| Linux    | x86, x86_64  | Fully supported |
| macOS    | x86, x86_64  | Supported |
| Windows  | x86, x86_64  | Basic support |

### Implementation Architecture

The PIN tracer inserts instrumentation code at various points in the target program's execution to collect data about its runtime behavior.

```mermaid
flowchart TD
    subgraph "PIN Tracer Components"
        Binary["Target Binary"] --> PIN["Intel PIN Framework"]
        PIN --> Instrumentation["QIRA Instrumentation Code"]
        
        Instrumentation --> InstTrace["Instruction Tracing"]
        Instrumentation --> MemTrace["Memory Access Tracing"]
        Instrumentation --> RegTrace["Register Tracing"]
        Instrumentation --> SyscallTrace["Syscall Tracing"]
        
        InstTrace --> DataCollection["Data Collection"]
        MemTrace --> DataCollection
        RegTrace --> DataCollection
        SyscallTrace --> DataCollection
        
        DataCollection --> TraceStorage["Trace Storage"]
    end
```

Sources: [tracers/pin/qirapin.cpp:514-707]()

### Key Components

The PIN tracer consists of several key components that work together to collect execution data:

1. **Thread State Management**: Maintains per-thread state information
2. **Process State Management**: Manages global process information
3. **Instrumentation Functions**: Functions that record specific program events
4. **Syscall Handling**: Special functions for capturing system call information

```mermaid
classDiagram
    class Thread_State {
        uint32_t qira_fileid
        FILE* strace_file
        MMAPFILE file_handle
        void* logstate_region
        void* mapped_region
        +logstate() LogState*
        +change(size_t i) Change*
        +strace_printf()
    }
    
    class Process_State {
        uint32_t main_id
        uint32_t threads_created
        uint32_t changelist_number
        FILE* base_file
        string* image_folder
        +init(INT pid)
        +thread_start(THREADID tid)
        +claim_changelist_number()
    }
    
    class PIN_Instrumentation {
        <<interface>>
        +RecordStart(THREADID tid, ADDRINT ip, UINT32 size)
        +RecordRegRead(THREADID tid, UINT32 regaddr, PIN_REGISTER* value, UINT32 size)
        +RecordRegWrite(THREADID tid, UINT32 regaddr, PIN_REGISTER* value, UINT32 size)
        +RecordMemRead(THREADID tid, ADDRINT addr, UINT32 size)
        +RecordMemWrite1(THREADID tid, ADDRINT addr, ADDRINT oldval)
        +RecordMemWrite2(THREADID tid, ADDRINT addr, UINT32 size)
        +RecordSyscall(THREADID tid, ADDRINT num)
    }
    
    class Syscall_Handlers {
        <<interface>>
        +SyscallEntry(THREADID tid, CONTEXT* ctx, SYSCALL_STANDARD std, VOID* v)
        +SyscallExit(THREADID tid, CONTEXT* ctx, SYSCALL_STANDARD std, VOID* v)
    }
    
    Thread_State -- Process_State : managed by
    PIN_Instrumentation -- Thread_State : uses
    Syscall_Handlers -- Thread_State : uses
    Syscall_Handlers -- Syscall_TLS : uses
```

Sources: [tracers/pin/qirapin.cpp:296-487](), [tracers/pin/qirapin.cpp:514-826]()

### Instrumentation Process

The PIN tracer uses several instrumentation functions to capture different aspects of program execution:

1. **Instruction Instrumentation**: Records the start of each instruction execution
2. **Register Access Instrumentation**: Captures register reads and writes
3. **Memory Access Instrumentation**: Records memory reads and writes
4. **Syscall Instrumentation**: Captures system call entry and exit

When an instruction is executed:
1. `RecordStart` is called to mark the beginning of a new change list
2. Register reads are recorded via `RecordRegRead`
3. Memory reads are recorded via `RecordMemRead`
4. After execution, register writes are recorded via `RecordRegWrite`
5. Memory writes are captured via `RecordMemWrite1` and `RecordMemWrite2`
6. For syscalls, `RecordSyscall`, `SyscallEntry`, and `SyscallExit` are used

Sources: [tracers/pin/qirapin.cpp:514-826]()

### Cross-Platform Considerations

The PIN tracer includes numerous abstractions to handle platform differences:

```mermaid
flowchart TD
    subgraph "Platform Abstractions"
        Platform["Platform Detection"] -->|Windows| WinImpl["Windows Implementation"]
        Platform -->|Linux/macOS| UnixImpl["Unix Implementation"]
        
        WinImpl --> WinMemory["Windows Memory Management"]
        WinImpl --> WinFile["Windows File Operations"]
        
        UnixImpl --> UnixMemory["Unix Memory Management"]
        UnixImpl --> UnixFile["Unix File Operations"]
        
        WinMemory --> CommonTrace["Common Tracing Logic"]
        WinFile --> CommonTrace
        UnixMemory --> CommonTrace
        UnixFile --> CommonTrace
    end
```

Sources: [tracers/pin/qirapin.cpp:25-209]()

## System Call Tracing

Both tracers capture system call information, providing insights into how the program interacts with the operating system.

### System Call Data Structure

System call information is captured using platform-specific header files that define the syscall numbers and argument types:

```mermaid
classDiagram
    class syscall_entry {
        char* name
        int nargs
        enum argtype args[SYSCALL_MAXARGS]
    }
    
    class argtype {
        <<enumeration>>
        ARG_INT
        ARG_PTR
        ARG_STR
        ARG_UNKNOWN
    }
    
    syscall_entry -- argtype : uses
```

Sources: [tracers/pin/strace/syscalls.h](), [tracers/pin/strace/syscallents_32.h](), [tracers/pin/strace/syscallents_64.h](), [tracers/pin/strace/osx_syscalls.h:6-11]()

## Building Tracers

QIRA includes build scripts for both tracers to simplify their compilation across supported platforms.

### QEMU Tracer Build

The QEMU tracer is built using `qemu_build.sh`, which:
1. Clones a modified version of QEMU from the qira branch
2. Configures it with appropriate flags for tracing
3. Builds it with parallel compilation for efficiency

Sources: [tracers/qemu_build.sh]()

### PIN Tracer Build

The PIN tracer is built using `pin_build.sh`, which:
1. Downloads the appropriate PIN version for the platform
2. Installs necessary dependencies
3. Compiles the tracer for both 32-bit and 64-bit architectures

The build process varies by platform:
- **Linux**: Uses g++-7 compiler with multilib support
- **macOS**: Uses the default clang compiler
- **Windows**: Requires Visual Studio 2013 (VC12)

Sources: [tracers/pin_build.sh]()

## Tracer Selection

QIRA selects the appropriate tracer based on the target binary and platform:

```mermaid
flowchart TD
    Start["Start QIRA"] --> DetectBinary["Detect Binary Type"]
    DetectBinary --> DetectPlatform["Detect Platform"]
    
    DetectPlatform --> Decision{"Select Tracer"}
    Decision -->|"Linux binary on ARM/MIPS/etc"| QEMU["Use QEMU Tracer"]
    Decision -->|"Windows binary"| PIN["Use PIN Tracer"]
    Decision -->|"macOS binary"| PIN
    Decision -->|"Linux binary on x86/x86_64"| PINorQEMU{"User Preference"}
    
    PINorQEMU -->|"Default"| QEMU
    PINorQEMU -->|"Override"| PIN
    
    QEMU --> Execute["Execute Binary"]
    PIN --> Execute
```

Sources: Based on understanding of the overall system architecture

## Comparison of Tracers

| Feature | QEMU Tracer | PIN Tracer |
|---------|------------|------------|
| **Supported Architectures** | i386, x86_64, ARM, PPC, AArch64, MIPS | x86, x86_64 |
| **Supported Platforms** | Linux | Windows, Linux, macOS |
| **Execution Model** | Full system emulation | Binary instrumentation |
| **Performance** | Slower due to emulation | Faster, native execution with instrumentation |
| **Non-native Binaries** | Can run binaries for different architectures | Only native architecture binaries |
| **Implementation Complexity** | Modified QEMU | Custom PIN tool |

Sources: [tracers/qemu_build.sh](), [tracers/pin_build.sh](), [tracers/pin/qirapin.cpp]()

## Related Pages

- For information about how trace data is stored and accessed, see [Trace Database](#2.2)
- For details about the core system architecture, see [Architecture Overview](#1.2)
- For information about program tracing concepts, see [Program Tracing](#2.1)
- For information about the QEMU tracer specifically, see [QEMU Tracer](#5.1)
- For information about the PIN tracer specifically, see [PIN Tracer](#5.2)

---

