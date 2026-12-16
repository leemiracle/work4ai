<!-- source: DeepWiki mcp.deepwiki.com · repo panda-re/panda · page 8 User Mode Emulation · fetched 2026-11-16 -->

# User Mode Emulation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bsd-user/bsd-mman.h](bsd-user/bsd-mman.h)
- [bsd-user/bsdload.c](bsd-user/bsdload.c)
- [bsd-user/elfload.c](bsd-user/elfload.c)
- [bsd-user/freebsd/strace.list](bsd-user/freebsd/strace.list)
- [bsd-user/main.c](bsd-user/main.c)
- [bsd-user/mmap.c](bsd-user/mmap.c)
- [bsd-user/qemu.h](bsd-user/qemu.h)
- [bsd-user/signal.c](bsd-user/signal.c)
- [bsd-user/strace.c](bsd-user/strace.c)
- [bsd-user/syscall.c](bsd-user/syscall.c)
- [bsd-user/syscall_defs.h](bsd-user/syscall_defs.h)
- [bsd-user/uaccess.c](bsd-user/uaccess.c)
- [include/exec/user/thunk.h](include/exec/user/thunk.h)
- [linux-user/elfload.c](linux-user/elfload.c)
- [linux-user/flatload.c](linux-user/flatload.c)
- [linux-user/ioctls.h](linux-user/ioctls.h)
- [linux-user/linux_loop.h](linux-user/linux_loop.h)
- [linux-user/linuxload.c](linux-user/linuxload.c)
- [linux-user/main.c](linux-user/main.c)
- [linux-user/mmap.c](linux-user/mmap.c)
- [linux-user/qemu.h](linux-user/qemu.h)
- [linux-user/signal.c](linux-user/signal.c)
- [linux-user/strace.c](linux-user/strace.c)
- [linux-user/strace.list](linux-user/strace.list)
- [linux-user/syscall.c](linux-user/syscall.c)
- [linux-user/syscall_defs.h](linux-user/syscall_defs.h)
- [linux-user/syscall_types.h](linux-user/syscall_types.h)
- [linux-user/target_flat.h](linux-user/target_flat.h)
- [linux-user/uaccess.c](linux-user/uaccess.c)
- [linux-user/vm86.c](linux-user/vm86.c)
- [thunk.c](thunk.c)

</details>



User Mode Emulation is a core feature of QEMU and PANDA that allows user-space applications compiled for one architecture to run on a different host architecture. Unlike full system emulation, which emulates an entire computer system including hardware, user mode emulation focuses solely on executing foreign binaries by translating system calls, handling signals, and managing memory access between the target program and the host system.

This page describes the architecture and implementation of user mode emulation in PANDA, covering how it loads and executes programs, handles system calls, and manages memory for target applications.

## Architecture Overview

User mode emulation consists of several interrelated components that work together to run foreign binaries:

```mermaid
graph TD
    subgraph "Program Execution Flow"
        Binary["Binary Loader"]
        CPUInit["CPU Initialization"]
        ExecLoop["Execution Loop"]
        Signals["Signal Handling"]
        Syscalls["System Call Translation"]
        Memory["Memory Management"]
        
        Binary --> CPUInit
        CPUInit --> ExecLoop
        ExecLoop --> |"Exception"| Signals
        ExecLoop --> |"System Call"| Syscalls
        ExecLoop --> |"Memory Access"| Memory
        Signals --> ExecLoop
        Syscalls --> ExecLoop
        Memory --> ExecLoop
    end
    
    subgraph "Host System"
        HostOS["Host OS Services"]
        Syscalls --> HostOS
        HostOS --> Signals
    end
```

Sources: [linux-user/main.c](), [linux-user/syscall.c](), [linux-user/signal.c](), [linux-user/mmap.c]()

## Binary Loading and Initialization

The binary loading process is the first step in user mode emulation:

1. The executable file (typically ELF format) is parsed and loaded into memory
2. Memory segments for code, data, heap, and stack are allocated
3. The CPU state is initialized with appropriate register values
4. The entry point is set to begin execution

```mermaid
flowchart TD
    BinaryFile["Target Binary File"]
    LoadExec["Load Executable"]
    ParseELF["Parse ELF Headers"]
    MapSegments["Map Memory Segments"]
    SetupArgs["Setup Arguments & Environment"]
    InitCPU["Initialize CPU State"]
    StartExec["Start Execution"]
    
    BinaryFile --> LoadExec
    LoadExec --> ParseELF
    ParseELF --> MapSegments
    MapSegments --> SetupArgs
    SetupArgs --> InitCPU
    InitCPU --> StartExec
    
    subgraph "Memory Layout"
        Code["Code Segment"]
        Data["Data Segment"]
        BSS["BSS Segment"]
        Heap["Heap"]
        Stack["Stack"]
        
        MapSegments --> Code
        MapSegments --> Data
        MapSegments --> BSS
        MapSegments --> Heap
        MapSegments --> Stack
    end
```

Sources: [linux-user/elfload.c](), [linux-user/linuxload.c](), [linux-user/flatload.c]()

### Key Data Structures for Binary Loading

The binary loading process populates several important data structures:

- `struct linux_binprm`: Holds information needed during binary loading
- `struct image_info`: Contains details about the loaded binary such as segment addresses
- `TaskState`: Represents the state of a running process

Sources: [linux-user/qemu.h:32-63](), [linux-user/qemu.h:96-153]()

## CPU Execution Loop

The core of user mode emulation is the CPU execution loop, which executes target code, handles exceptions, and processes system calls and signals.

```mermaid
flowchart LR
    Start["Start Execution"]
    Exec["CPU Execute Block"]
    Exception["Exception Handler"]
    SysCall["System Call Handler"]
    Signal["Signal Handler"]
    NextBlock["Next Block"]
    Exit["Exit"]
    
    Start --> Exec
    
    Exec --> |"No Exception"| NextBlock
    Exec --> |"Syscall"| SysCall
    Exec --> |"Signal"| Signal
    Exec --> |"Other Exception"| Exception
    
    SysCall --> |"Return"| NextBlock
    Signal --> |"Return"| NextBlock
    Exception --> |"Return"| NextBlock
    Exception --> |"Cannot Handle"| Exit
    
    NextBlock --> Exec
```

Architecture-specific implementations of the CPU loop handle different exceptions, traps, and system call conventions. For example, on ARM:

```mermaid
flowchart TD
    Start["CPU Loop Start"]
    Exec["Execute Instructions"]
    Trap["Trap/Exception"]
    
    Start --> Exec
    Exec --> |"Exception"| Trap
    
    subgraph "ARM Exception Types"
        SWI["EXCP_SWI (Syscall)"]
        DABORT["EXCP_DATA_ABORT"]
        UNDEF["EXCP_UDEF (Undefined Instruction)"]
        BKPT["EXCP_BKPT (Breakpoint)"]
    end
    
    Trap --> SWI
    Trap --> DABORT
    Trap --> UNDEF
    Trap --> BKPT
    
    SWI --> |"Handle Syscall"| Exec
    DABORT --> |"Handle Memory Exception"| Exec
    UNDEF --> |"Handle Invalid Instruction"| Exec
    BKPT --> |"Handle Breakpoint"| Exec
```

Sources: [linux-user/main.c:559-779]() for ARM implementation, [linux-user/main.c:202-371]() for x86 implementation

## System Call Handling

System calls provide the interface between user applications and the operating system. In user mode emulation, target system calls must be translated to equivalent host system calls.

```mermaid
flowchart TD
    TargetSyscall["Target System Call"]
    Translate["Translate System Call"]
    ConvertArgs["Convert Arguments"]
    HostSyscall["Host System Call"]
    ConvertResult["Convert Result"]
    ReturnResult["Return Result to Target"]
    
    TargetSyscall --> Translate
    Translate --> ConvertArgs
    ConvertArgs --> HostSyscall
    HostSyscall --> ConvertResult
    ConvertResult --> ReturnResult
    
    subgraph "Syscall Translation Process"
        SyscallTable["System Call Mapping Table"]
        ArgConversion["Argument Type Conversion"]
        AddrTranslation["Address Translation"]
        ErrnoMap["Error Code Mapping"]
        
        Translate --> SyscallTable
        ConvertArgs --> ArgConversion
        ConvertArgs --> AddrTranslation
        ConvertResult --> ErrnoMap
    end
```

The system call handling code is extensive, with most of the logic in `do_syscall()` function. Each target system call is mapped to a host system call, with appropriate argument and result conversions.

Sources: [linux-user/syscall.c](), [linux-user/syscall_defs.h]()

### Errno Handling

One important aspect of system call translation is error code handling. Different operating systems and architectures may use different error codes, so these need to be translated between target and host:

```c
static inline int host_to_target_errno(int err)
{
    if (err >= 0 && err < ERRNO_TABLE_SIZE &&
        host_to_target_errno_table[err]) {
        return host_to_target_errno_table[err];
    }
    return err;
}
```

Sources: [linux-user/syscall.c:806-813]()

## Memory Management

Memory management in user mode emulation involves translating between target and host virtual addresses and managing memory protection.

```mermaid
flowchart LR
    TargetAddr["Target Virtual Address"]
    Translation["Address Translation"]
    HostAddr["Host Virtual Address"]
    
    TargetAddr --> Translation
    Translation --> HostAddr
    
    subgraph "Translation Functions"
        G2H["g2h() - Guest to Host"]
        H2G["h2g() - Host to Guest"]
        
        G2H --> Translation
        H2G --> Translation
    end
    
    subgraph "Memory Operations"
        MMAP["mmap"]
        BRK["brk"]
        PROTECT["mprotect"]
        
        MMAP --> Translation
        BRK --> Translation
        PROTECT --> Translation
    end
```

The `mmap` system call is particularly important as it handles memory allocation for the target application. The implementation in `target_mmap()` translates between target and host memory regions.

Sources: [linux-user/mmap.c](), [linux-user/syscall.c:1050-1107]() for the `do_brk` implementation

### Guest Base

User mode emulation can use a "guest base" address to separate the target address space from the host address space. This allows target programs to use addresses that might conflict with the host, by offsetting the entire target address space.

```mermaid
flowchart TB
    subgraph "Without Guest Base"
        direction TB
        Host1["Host Address Space"]
        Target1["Target Address Space"]
        
        Host1 --- |"Overlap"| Target1
    end
    
    subgraph "With Guest Base"
        direction TB
        Host2["Host Address Space"]
        Target2["Target Address Space"]
        GuestBase["Guest Base"]
        
        Target2 --- GuestBase
        GuestBase --- |"Offset"| Host2
    end
```

Sources: [linux-user/main.c:49-52](), [linux-user/mmap.c]()

## Signal Handling

Signal handling translates signals between the host and target, ensuring that signals are properly delivered to the target application.

```mermaid
flowchart TD
    HostSignal["Host Signal"]
    TranslateSignal["Translate Signal Number"]
    ConvertSiginfo["Convert Signal Information"]
    QueueSignal["Queue Signal for Target"]
    DeliverSignal["Deliver Signal to Target"]
    
    HostSignal --> TranslateSignal
    TranslateSignal --> ConvertSiginfo
    ConvertSiginfo --> QueueSignal
    QueueSignal --> DeliverSignal
    
    subgraph "Signal Conversion"
        SigTable["Signal Mapping Table"]
        SigInfoConv["siginfo_t Conversion"]
        SigMaskConv["Signal Mask Conversion"]
        
        TranslateSignal --> SigTable
        ConvertSiginfo --> SigInfoConv
        ConvertSiginfo --> SigMaskConv
    end
```

The `host_signal_handler()` function is called when the host receives a signal, and then translates and queues it for delivery to the target.

Sources: [linux-user/signal.c:630-684]()

## Operating System Support

User mode emulation has different implementations for different target operating systems:

| Target OS | Implementation Directory | Key Files |
|-----------|--------------------------|-----------|
| Linux     | linux-user/             | syscall.c, signal.c, mmap.c |
| FreeBSD   | bsd-user/              | freebsd/syscall.c, signal.c, mmap.c |
| OpenBSD   | bsd-user/              | openbsd/syscall.c, signal.c |

Each implementation handles the specific system calls, signal numbers, and other OS-specific details of the target operating system.

Sources: [linux-user/](), [bsd-user/]()

## Architecture Support

User mode emulation supports multiple target architectures, with architecture-specific code handling the details of each:

```mermaid
flowchart TD
    UserMode["User Mode Emulation"]
    
    UserMode --> ARM["ARM Implementation"]
    UserMode --> X86["x86 Implementation"]
    UserMode --> MIPS["MIPS Implementation"]
    UserMode --> PowerPC["PowerPC Implementation"]
    UserMode --> SPARC["SPARC Implementation"]
    UserMode --> Other["Other Architectures"]
    
    subgraph "Architecture-Specific Components"
        RegState["Register State"]
        SyscallConv["System Call Conventions"]
        ExceptionHandling["Exception Handling"]
        MemoryModel["Memory Model"]
        
        ARM --> RegState
        ARM --> SyscallConv
        ARM --> ExceptionHandling
        ARM --> MemoryModel
    end
```

The CPU initialization and execution loop are implemented differently for each architecture to handle architecture-specific details. For example, ARM and x86 have separate implementations in main.c.

Sources: [linux-user/main.c:374-857](), [linux-user/elfload.c:114-540]()

## Summary

User mode emulation in PANDA provides a powerful way to run binaries compiled for different architectures and operating systems. By translating system calls, handling signals, and managing memory, it creates a compatible environment for target applications without the overhead of full system emulation.

The implementation is modular, with architecture-specific and OS-specific components that handle the details of each target platform. This flexibility allows PANDA to support a wide range of target applications across different architectures and operating systems.

---

