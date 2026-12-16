<!-- source: DeepWiki mcp.deepwiki.com · repo gem5/gem5 · extra page Process Management and System Calls · fetched 2026-11-19 -->

# Process Management and System Calls

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/arch/arm/freebsd/se_workload.hh](src/arch/arm/freebsd/se_workload.hh)
- [src/arch/arm/linux/process.cc](src/arch/arm/linux/process.cc)
- [src/arch/arm/linux/process.hh](src/arch/arm/linux/process.hh)
- [src/arch/arm/linux/se_workload.cc](src/arch/arm/linux/se_workload.cc)
- [src/arch/arm/linux/se_workload.hh](src/arch/arm/linux/se_workload.hh)
- [src/arch/arm/process.cc](src/arch/arm/process.cc)
- [src/arch/arm/process.hh](src/arch/arm/process.hh)
- [src/arch/arm/se_workload.hh](src/arch/arm/se_workload.hh)
- [src/arch/mips/linux/se_workload.cc](src/arch/mips/linux/se_workload.cc)
- [src/arch/mips/linux/se_workload.hh](src/arch/mips/linux/se_workload.hh)
- [src/arch/mips/process.cc](src/arch/mips/process.cc)
- [src/arch/mips/process.hh](src/arch/mips/process.hh)
- [src/arch/mips/se_workload.hh](src/arch/mips/se_workload.hh)
- [src/arch/power/linux/se_workload.cc](src/arch/power/linux/se_workload.cc)
- [src/arch/power/linux/se_workload.hh](src/arch/power/linux/se_workload.hh)
- [src/arch/power/process.cc](src/arch/power/process.cc)
- [src/arch/power/process.hh](src/arch/power/process.hh)
- [src/arch/power/se_workload.hh](src/arch/power/se_workload.hh)
- [src/arch/riscv/linux/se_workload.cc](src/arch/riscv/linux/se_workload.cc)
- [src/arch/riscv/linux/se_workload.hh](src/arch/riscv/linux/se_workload.hh)
- [src/arch/riscv/process.cc](src/arch/riscv/process.cc)
- [src/arch/riscv/process.hh](src/arch/riscv/process.hh)
- [src/arch/riscv/se_workload.hh](src/arch/riscv/se_workload.hh)
- [src/arch/sparc/linux/se_workload.cc](src/arch/sparc/linux/se_workload.cc)
- [src/arch/sparc/linux/se_workload.hh](src/arch/sparc/linux/se_workload.hh)
- [src/arch/sparc/linux/syscalls.cc](src/arch/sparc/linux/syscalls.cc)
- [src/arch/sparc/process.cc](src/arch/sparc/process.cc)
- [src/arch/sparc/process.hh](src/arch/sparc/process.hh)
- [src/arch/sparc/se_workload.cc](src/arch/sparc/se_workload.cc)
- [src/arch/sparc/se_workload.hh](src/arch/sparc/se_workload.hh)
- [src/arch/x86/linux/se_workload.cc](src/arch/x86/linux/se_workload.cc)
- [src/arch/x86/linux/se_workload.hh](src/arch/x86/linux/se_workload.hh)
- [src/arch/x86/linux/syscall_tbl32.cc](src/arch/x86/linux/syscall_tbl32.cc)
- [src/arch/x86/linux/syscall_tbl64.cc](src/arch/x86/linux/syscall_tbl64.cc)
- [src/arch/x86/linux/syscalls.cc](src/arch/x86/linux/syscalls.cc)
- [src/arch/x86/process.cc](src/arch/x86/process.cc)
- [src/arch/x86/process.hh](src/arch/x86/process.hh)
- [src/base/loader/SConscript](src/base/loader/SConscript)
- [src/base/loader/elf_object.cc](src/base/loader/elf_object.cc)
- [src/base/loader/elf_object.hh](src/base/loader/elf_object.hh)
- [src/base/loader/object_file.cc](src/base/loader/object_file.cc)
- [src/base/loader/object_file.hh](src/base/loader/object_file.hh)
- [src/base/loader/symtab.cc](src/base/loader/symtab.cc)
- [src/base/loader/symtab.hh](src/base/loader/symtab.hh)
- [src/base/loader/symtab.test.cc](src/base/loader/symtab.test.cc)
- [src/sim/kernel_workload.cc](src/sim/kernel_workload.cc)
- [src/sim/process.cc](src/sim/process.cc)
- [src/sim/process.hh](src/sim/process.hh)
- [src/sim/syscall_emul.cc](src/sim/syscall_emul.cc)
- [src/sim/syscall_emul.hh](src/sim/syscall_emul.hh)

</details>



## Purpose and Scope

This page documents gem5's process management and system call emulation infrastructure in **Syscall Emulation (SE) mode**. It covers the `Process` class hierarchy, system call handlers, file descriptor management, memory management (brk/mmap), and process lifecycle operations (fork/clone/exit).

For Full System (FS) mode operation, see [Full System Simulation Mode](#7.2). For file descriptor and I/O specifics, see [7.1.2 File Descriptor and I/O Emulation].

---

## Process Class Hierarchy

The `Process` class hierarchy provides a layered abstraction for emulating user-space processes across different ISAs. The base `Process` class in [src/sim/process.hh:67-317]() provides generic process management, while architecture-specific subclasses handle ISA-specific initialization and state.

### Process Class Structure

```mermaid
classDiagram
    class Process {
        +System* system
        +EmulationPageTable* pTable
        +FDArray fds
        +MemState memState
        +uint64_t _pid, _ppid, _tgid
        +uint64_t _uid, _euid, _gid, _egid
        +vector~ContextID~ contextIds
        +vector~string~ argv, envp
        +initState()
        +syscall(ThreadContext*)
        +allocateMem(vaddr, size)
        +fixupFault(vaddr)
        +clone(old_tc, new_tc, process, flags)
    }

    class X86Process {
        +Addr _gdtStart, _gdtSize
        +argsInit()
    }

    class X86_64Process {
        +VSyscallPage vsyscallPage
        +initState()
    }

    class I386Process {
        +VSyscallPage vsyscallPage
        +initState()
    }

    class ArmProcess {
        +loader::Arch arch
        +armHwcapImpl()
    }

    class ArmProcess32 {
        +initState()
    }

    class ArmProcess64 {
        +initState()
    }

    class RiscvProcess {
        +Random::RandomPtr rng
        +mmapGrowsDown()
    }

    class RiscvProcess64 {
        +initState()
    }

    class RiscvProcess32 {
        +initState()
    }

    class SparcProcess {
        +Addr StackBias
        +Addr fillStart, spillStart
    }

    class PowerProcess {
        +initState()
    }

    class MipsProcess {
        +initState()
    }

    Process <|-- X86Process
    X86Process <|-- X86_64Process
    X86Process <|-- I386Process
    Process <|-- ArmProcess
    ArmProcess <|-- ArmProcess32
    ArmProcess <|-- ArmProcess64
    Process <|-- RiscvProcess
    RiscvProcess <|-- RiscvProcess64
    RiscvProcess <|-- RiscvProcess32
    Process <|-- SparcProcess
    SparcProcess <|-- Sparc32Process
    SparcProcess <|-- Sparc64Process
    Process <|-- PowerProcess
    Process <|-- MipsProcess
```

**Sources:** [src/sim/process.hh:67-317](), [src/arch/x86/process.hh:67-97](), [src/arch/arm/process.hh:56-84](), [src/arch/riscv/process.cc](), [src/arch/sparc/process.hh:44-65](), [src/arch/power/process.hh:44-54](), [src/arch/mips/process.hh:42-52]()

### Key Process Components

| Component | Type | Purpose |
|-----------|------|---------|
| `system` | `System*` | Owning system object [src/sim/process.hh:178]() |
| `pTable` | `EmulationPageTable*` | Virtual-to-physical address translation [src/sim/process.hh:191]() |
| `fds` | `shared_ptr<FDArray>` | File descriptor table [src/sim/process.hh:132]() |
| `memState` | `shared_ptr<MemState>` | Memory region tracking (heap, stack, mmap) [src/sim/process.hh:277]() |
| `contextIds` | `vector<ContextID>` | Associated thread contexts [src/sim/process.hh:175]() |
| `objFile` | `loader::ObjectFile*` | Loaded executable binary [src/sim/process.hh:114]() |
| `image` | `loader::MemoryImage` | Executable image content [src/sim/process.hh:162]() |
| `childClearTID` | `Addr` | Address for futex wakeup on exit [src/sim/process.hh:135]() |

**Sources:** [src/sim/process.hh:176-317](), [src/sim/process.cc:113-165]()

---

## Process Initialization

Process initialization occurs in two phases: construction and state initialization. The construction phase sets up process metadata, while `initState()` loads the executable and initializes the stack.

### Initialization Flow

```mermaid
stateDiagram-v2
    [*] --> ProcessParams: Create from Python config
    ProcessParams --> tryLoaders: Process::tryLoaders()
    tryLoaders --> ArchProcess: Loader matches binary format

    state ArchProcess {
        [*] --> Constructor: new X86_64Process/ArmProcess/etc
        Constructor --> SetMemState: Setup brk, stack, mmap regions
        SetMemState --> [*]
    }

    ArchProcess --> init: Process::init()
    init --> updateBias: Calculate interpreter bias
    updateBias --> initState: Process::initState()

    state "initState()" {
        [*] --> LoadImage: image.write(*initVirtMem)
        LoadImage --> LoadInterpreter: interpImage.write(*initVirtMem)
        LoadInterpreter --> argsInit: Architecture-specific

        state argsInit {
            [*] --> SetupStack: Calculate stack layout
            SetupStack --> WriteArgv: Copy argv strings
            WriteArgv --> WriteEnvp: Copy envp strings
            WriteEnvp --> WriteAuxv: Write auxiliary vectors
            WriteAuxv --> SetRegisters: Set SP, PC, etc
            SetRegisters --> [*]
        }

        argsInit --> [*]
    }

    initState --> [*]: Process ready
```

**Sources:** [src/sim/process.cc:92-103](), [src/sim/process.cc:279-308](), [src/arch/x86/process.cc:152-179](), [src/arch/arm/process.cc:106-147]()

### Process Creation and Loading

The process loading mechanism uses a factory pattern with architecture-specific loaders registered at startup:

1.  **Loader Registration**: Each architecture registers a `Process::Loader` subclass via [src/sim/process.cc:87-90]().
2.  **Binary Loading**: `Process::tryLoaders()` iterates through registered loaders [src/sim/process.cc:92-103]().
3.  **Architecture Detection**: Each loader checks binary compatibility (ISA, OS, format) and returns appropriate Process subclass.
4.  **Construction**: Process constructor initializes memory regions based on architecture [src/sim/process.cc:113-165]().

**Sources:** [src/sim/process.cc:76-103](), [src/sim/process.hh:207-233]()

---

## System Call Infrastructure

System calls are handled through the `SyscallDesc` descriptor framework, which maps system call numbers to handler functions. Each architecture defines its own syscall table.

### System Call Handling Flow

```mermaid
sequenceDiagram
    participant CPU as "CPU Model"
    participant TC as "ThreadContext"
    participant Process as "Process"
    participant SEWorkload as "SEWorkload"
    participant Handler as "Syscall Handler"
    participant FD as "FDArray"
    participant PageTable as "EmulationPageTable"

    CPU->>TC: Execute syscall instruction
    TC->>Process: syscall(tc)
    Process->>Process: numSyscalls++
    Process->>SEWorkload: getSyscallDesc(num)
    SEWorkload->>Handler: desc->execute(tc, args...)

    alt File I/O Operation
        Handler->>FD: (*process->fds)[tgt_fd]
        FD->>Handler: FDEntry
        Handler->>Handler: Host system call
    else Memory Operation
        Handler->>PageTable: translate(vaddr)
        PageTable->>Handler: paddr
        Handler->>Handler: Allocate/map memory
    else Process Control
        Handler->>Process: Modify process state
    end

    Handler->>TC: Return value (SyscallReturn)
    TC->>CPU: Resume execution
```

**Sources:** [src/sim/process.hh:79](), [src/sim/syscall_emul.cc:76-103](), [src/sim/syscall_desc.hh:156-175]()

### Common System Call Handlers

The following table lists frequently used system call handlers implemented in [src/sim/syscall_emul.hh]() and [src/sim/syscall_emul.cc]():

| System Call | Handler Function | Purpose |
|-------------|------------------|---------|
| `exit` | `exitFunc` | Terminate thread, cleanup if last in group [src/sim/syscall_emul.cc:127]() |
| `exit_group` | `exitGroupFunc` | Terminate all threads in thread group [src/sim/syscall_emul.cc:264]() |
| `brk` | `brkFunc` | Adjust heap break point [src/sim/syscall_emul.cc:269]() |
| `mmap` | `mmapFunc` | Map memory region [src/sim/syscall_emul.hh:1164]() |
| `munmap` | `munmapFunc` | Unmap memory region [src/sim/syscall_emul.hh:1197]() |
| `open`/`openat` | `openFunc`/`openatFunc` | Open file descriptor [src/sim/syscall_emul.hh:816]() |
| `close` | `closeFunc` | Close file descriptor [src/sim/syscall_emul.cc:328]() |
| `read` | `readFunc` | Read from file descriptor [src/sim/syscall_emul.hh:543]() |
| `write` | `writeFunc` | Write to file descriptor [src/sim/syscall_emul.hh:568]() |
| `getpid` | `getpidFunc` | Get process ID (returns tgid) [src/sim/syscall_emul.cc:822]() |
| `gettid` | `gettidFunc` | Get thread ID (returns pid) [src/sim/syscall_emul.cc:829]() |
| `clone` | `cloneFunc` | Create new thread/process [src/sim/syscall_emul.hh:1223]() |
| `futex` | `futexFunc` | Fast userspace mutex operations [src/sim/syscall_emul.hh:376]() |

**Sources:** [src/sim/syscall_emul.hh:132-1250](), [src/sim/syscall_emul.cc:76-869]()

### Per-ISA Syscall Tables

Each supported ISA and OS combination defines its own `SyscallDescTable` mapping system call numbers to handler functions. These tables are typically found in `src/arch/<ISA>/<OS>/se_workload.cc`.

For example, the ARM Linux 32-bit syscall table is defined in [src/arch/arm/linux/se_workload.cc:147-186]():

```cpp
class SyscallTable32 : public SyscallDescTable<EmuLinux::SyscallABI32>
{
  public:
    SyscallTable32(int base)
        : SyscallDescTable<EmuLinux::SyscallABI32>({
              {base + 0, "syscall"},
              {base + 1, "exit", exitFunc},
              {base + 2, "fork"},
              {base + 3, "read", readFunc<ArmLinux32>},
              {base + 4, "write", writeFunc<ArmLinux32>},
              // ... many more syscalls ...
              {base + 186, "dup", dupFunc},
        }) {}
};
```

**Sources:** [src/arch/arm/linux/se_workload.cc:147-186](), [src/arch/x86/linux/syscall_tbl64.cc](), [src/arch/x86/linux/syscall_tbl32.cc](), [src/arch/riscv/linux/se_workload.cc](), [src/arch/sparc/linux/se_workload.cc](), [src/arch/power/linux/se_workload.cc](), [src/arch/mips/linux/se_workload.cc]()

---

## Memory Management

The `Process` class manages three key memory regions: heap (brk), stack, and mmap area. The `MemState` class tracks boundaries and allocation policies.

### Memory Layout Examples

Different architectures use different memory layouts initialized in their respective constructors:

| Architecture | Stack Base | Stack Growth | Mmap End |
|--------------|------------|--------------|----------|
| **x86-64** | `0x7FFFFFFFF000ULL` | Down | `0x7FFFF7FFF000ULL` [src/arch/x86/process.cc:114-117]() |
| **i386** | `_gdtStart` | Down | `0xB7FFF000ULL` [src/arch/x86/process.cc:141-144]() |
| **AArch64** | `0x7fffff0000L` | Down | `0x4000000000L` [src/arch/arm/process.cc:96-99]() |
| **AArch32** | `0xbf000000L` | Down | `0x40000000L` [src/arch/arm/process.cc:80-83]() |
| **RISC-V 64** | `0x7FFFFFFFFFFFFFFFULL` | Down | `0x4000000000000000ULL` [src/arch/riscv/process.cc]() |
| **Power** | `0xbf000000L` | Down | `0x70000000L` [src/arch/power/process.cc:66-74]() |
| **MIPS** | `0x7f000000` | Down | `0x40000000` [src/arch/mips/process.cc]() |

**Sources:** [src/arch/x86/process.cc:113-148](), [src/arch/arm/process.cc:79-103](), [src/arch/riscv/process.cc](), [src/arch/power/process.cc:66-74](), [src/arch/mips/process.cc]()

### brk System Call Handling

The `brk` system call adjusts the heap break point:

1.  **Current Break**: If `new_brk == 0` or `new_brk == current_brk`, return current break point [src/sim/syscall_emul.cc:278-281]().
2.  **Update Region**: Call `memState->updateBrkRegion(current, new_brk)` to map/unmap pages [src/sim/syscall_emul.cc:283]().
3.  **Return New Break**: Return updated break point [src/sim/syscall_emul.cc:288]().

**Sources:** [src/sim/syscall_emul.cc:269-289]()

### Memory Allocation (`allocateMem`)

The `allocateMem()` method handles dynamic memory allocation by mapping physical backing store to virtual addresses:

```mermaid
sequenceDiagram
    participant Caller
    participant Process as "Process"
    participant PageTable as "EmulationPageTable"
    participant SEWorkload as "SEWorkload"

    Caller->>Process: allocateMem(vaddr, size, clobber)
    Process->>Process: page_addr = roundDown(vaddr, pageSize)
    Process->>Process: npages = divCeil(size, pageSize)

    alt !clobber
        Process->>PageTable: translate(page_addr, paddr)
        PageTable->>Process: Entry exists?
        alt Page already mapped
            Process->>Caller: fatal_if/warn and return
        end
    end

    Process->>SEWorkload: allocPhysPages(npages)
    SEWorkload->>Process: paddr
    Process->>PageTable: map(page_addr, paddr, size)
    PageTable->>Caller: Success
```

**Sources:** [src/sim/process.cc:318-345](), [src/sim/process.hh:109-120]()

---

## Process Lifecycle

### Clone Operation

The `clone` system call creates new threads or processes. gem5 replicates the `Process` object and shares or copies resources based on flags:

-   **CLONE_VM**: Shares the `EmulationPageTable` and `MemState` between processes [src/sim/process.cc:183-192]().
-   **CLONE_FILES**: Shares the `FDArray` (file descriptor table) [src/sim/process.cc:245-249]().
-   **CLONE_THREAD**: Sets the child's Thread Group ID (`_tgid`) to the parent's `_tgid` [src/sim/process.cc:251-255]().

**Sources:** [src/sim/process.cc:168-263]()

### Exit Handling

Process exit involves cleanup of threads and signaling:

1.  **exit_group**: Sets the shared `exitGroup` flag to true, causing all threads in the group to halt [src/sim/syscall_emul.cc:133-134]().
2.  **Futex Wakeup**: If `childClearTID` is set, the address is cleared and a futex wakeup is triggered [src/sim/syscall_emul.cc:136-137]().
3.  **Last Thread Check**: If it is the last thread in the group, it closes file descriptors and signals the parent via `SIGCHLD` [src/sim/syscall_emul.cc:189-215]().

**Sources:** [src/sim/syscall_emul.cc:119-260]()

---

## Architecture-Specific Initialization

### x86-64 (KVM-in-SE)

When running KVM in SE mode, x86-64 requires full hardware state initialization:
-   **Segments**: Sets up GDT entries for code and data segments at DPL 0 and 3 [src/arch/x86/process.cc:204-224]().
-   **TSS/IDT**: Configures Task State Segment and Interrupt Descriptor Table for handling traps and page faults [src/arch/x86/process.cc:226-248]().
-   **System Calls**: Configures `STAR`, `LSTAR`, and `SFMASK` registers for the `SYSCALL`/`SYSRET` interface [src/arch/x86/process.cc:250-264]().

**Sources:** [src/arch/x86/process.cc:180-552]()

### ARM (AArch32)

ARM 32-bit processes initialize a **Comm Page** at `0xffff0000` containing kernel helpers for:
-   Memory barriers (`dmb`) [src/arch/arm/linux/process.cc:82-87]().
-   Atomic compare-and-swap (`cmpxchg`) [src/arch/arm/linux/process.cc:89-100]().
-   TLS pointer retrieval [src/arch/arm/linux/process.cc:102-108]().

**Sources:** [src/arch/arm/linux/process.cc:63-109]()

---

## Futex Support

Futexes (fast userspace mutexes) are implemented using a `FutexMap` [src/sim/futex_map.hh]().
-   **FUTEX_WAIT**: The thread context is suspended if the value at the virtual address matches the expected value [src/sim/syscall_emul.hh:393-413]().
-   **FUTEX_WAKE**: Wakes a specified number of threads waiting on the address [src/sim/syscall_emul.hh:415-420]().

**Sources:** [src/sim/syscall_emul.hh:376-508](), [src/sim/syscall_emul.cc:112-124]()

---

## Key Data Structures

### Process Identifiers

| Identifier | Code Member | Definition |
|------------|-------------|------------|
| **PID** | `_pid` | Process ID, unique per thread context [src/sim/process.hh:85]() |
| **PPID** | `_ppid` | Parent Process ID [src/sim/process.hh:86]() |
| **TGID** | `_tgid` | Thread Group ID, returned by `getpid()` [src/sim/process.hh:89]() |
| **PGID** | `_pgid` | Process Group ID [src/sim/process.hh:87]() |

**Sources:** [src/sim/process.hh:81-90](), [src/sim/process.cc:128-156]()

---

