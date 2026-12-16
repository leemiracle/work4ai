<!-- source: DeepWiki mcp.deepwiki.com · repo gem5/gem5 · extra page File Descriptor and I/O Emulation · fetched 2026-11-19 -->

# File Descriptor and I/O Emulation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/arch/arm/freebsd/freebsd.hh](src/arch/arm/freebsd/freebsd.hh)
- [src/arch/arm/linux/linux.cc](src/arch/arm/linux/linux.cc)
- [src/arch/arm/linux/linux.hh](src/arch/arm/linux/linux.hh)
- [src/arch/arm/linux/process.cc](src/arch/arm/linux/process.cc)
- [src/arch/arm/linux/process.hh](src/arch/arm/linux/process.hh)
- [src/arch/arm/linux/se_workload.cc](src/arch/arm/linux/se_workload.cc)
- [src/arch/arm/process.cc](src/arch/arm/process.cc)
- [src/arch/arm/process.hh](src/arch/arm/process.hh)
- [src/arch/mips/linux/linux.hh](src/arch/mips/linux/linux.hh)
- [src/arch/mips/linux/se_workload.cc](src/arch/mips/linux/se_workload.cc)
- [src/arch/mips/process.cc](src/arch/mips/process.cc)
- [src/arch/mips/process.hh](src/arch/mips/process.hh)
- [src/arch/power/linux/linux.hh](src/arch/power/linux/linux.hh)
- [src/arch/power/linux/se_workload.cc](src/arch/power/linux/se_workload.cc)
- [src/arch/power/process.cc](src/arch/power/process.cc)
- [src/arch/power/process.hh](src/arch/power/process.hh)
- [src/arch/riscv/linux/linux.hh](src/arch/riscv/linux/linux.hh)
- [src/arch/riscv/linux/se_workload.cc](src/arch/riscv/linux/se_workload.cc)
- [src/arch/riscv/process.cc](src/arch/riscv/process.cc)
- [src/arch/riscv/process.hh](src/arch/riscv/process.hh)
- [src/arch/sparc/linux/linux.hh](src/arch/sparc/linux/linux.hh)
- [src/arch/sparc/linux/syscalls.cc](src/arch/sparc/linux/syscalls.cc)
- [src/arch/sparc/process.cc](src/arch/sparc/process.cc)
- [src/arch/sparc/process.hh](src/arch/sparc/process.hh)
- [src/arch/sparc/solaris/solaris.hh](src/arch/sparc/solaris/solaris.hh)
- [src/arch/x86/linux/linux.hh](src/arch/x86/linux/linux.hh)
- [src/arch/x86/linux/syscall_tbl32.cc](src/arch/x86/linux/syscall_tbl32.cc)
- [src/arch/x86/linux/syscall_tbl64.cc](src/arch/x86/linux/syscall_tbl64.cc)
- [src/arch/x86/process.cc](src/arch/x86/process.cc)
- [src/arch/x86/process.hh](src/arch/x86/process.hh)
- [src/kern/freebsd/freebsd.hh](src/kern/freebsd/freebsd.hh)
- [src/kern/linux/linux.cc](src/kern/linux/linux.cc)
- [src/kern/linux/linux.hh](src/kern/linux/linux.hh)
- [src/kern/operatingsystem.cc](src/kern/operatingsystem.cc)
- [src/kern/operatingsystem.hh](src/kern/operatingsystem.hh)
- [src/kern/solaris/solaris.hh](src/kern/solaris/solaris.hh)
- [src/sim/futex_map.cc](src/sim/futex_map.cc)
- [src/sim/futex_map.hh](src/sim/futex_map.hh)
- [src/sim/process.cc](src/sim/process.cc)
- [src/sim/process.hh](src/sim/process.hh)
- [src/sim/syscall_emul.cc](src/sim/syscall_emul.cc)
- [src/sim/syscall_emul.hh](src/sim/syscall_emul.hh)

</details>



## Purpose and Scope

This document describes how gem5's Syscall Emulation (SE) mode manages file descriptors and performs I/O operations for simulated user-space processes. SE mode emulates system calls without running a full operating system kernel, delegating I/O operations to the host OS while maintaining per-process file descriptor tables in the simulator.

For information about process creation and management, see [7.1.1 Process Management and System Calls](). For full-system I/O device modeling, see [7.2.1 Platform Configuration and Devices]().

## Overview

In SE mode, gem5 maintains a **file descriptor abstraction layer** that maps target (simulated) file descriptors to host file descriptors. Each simulated process has an `FDArray` that stores `FDEntry` objects representing open files, pipes, sockets, and emulated devices. System calls that manipulate file descriptors are intercepted and translated to operate on both the simulated FD table and the underlying host resources.

**Key Design Principles:**
- Target FD numbers are independent of host FD numbers.
- Standard streams (stdin/stdout/stderr) are typically mapped to host equivalents.
- Special paths (e.g., `/proc`, `/dev`) can be intercepted for emulation.
- Most file operations are passed through to the host filesystem with path redirection.

## File Descriptor Table Architecture

### FDArray Structure

Each `Process` object maintains a shared pointer to an `FDArray` that manages the file descriptor table:

Title: Process and FDArray Relationship
```mermaid
graph TD
    Process["Process<br/>(src/sim/process.hh)"]
    FDArray["FDArray<br/>(src/sim/fd_array.hh)"]
    FDEntry0["FDEntry[0]<br/>stdin"]
    FDEntry1["FDEntry[1]<br/>stdout"]
    FDEntry2["FDEntry[2]<br/>stderr"]
    FDEntryN["FDEntry[n]<br/>user files"]
    
    Process -->|"fds<br/>(shared_ptr)"| FDArray
    FDArray -->|"array index 0"| FDEntry0
    FDArray -->|"array index 1"| FDEntry1
    FDArray -->|"array index 2"| FDEntry2
    FDArray -->|"array index n"| FDEntryN
    
    FDEntry0 -.->|"sim_fd = 0"| HostStdin["Host STDIN"]
    FDEntry1 -.->|"sim_fd = 1"| HostStdout["Host STDOUT"]
    FDEntry2 -.->|"sim_fd = 2"| HostStderr["Host STDERR"]
    FDEntryN -.->|"sim_fd = host FD"| HostFile["Host File/Pipe/Socket"]
```

**Sources:** [src/sim/process.hh:132-133](), [src/sim/process.cc:132-133]()

### FDEntry Type Hierarchy

The `FDEntry` class hierarchy provides different implementations for various descriptor types:

Title: FDEntry Class Hierarchy
```mermaid
graph TD
    FDEntry["FDEntry<br/>(src/sim/fd_entry.hh)"]
    HBFDEntry["HBFDEntry<br/>(Host-Backed FD Entry)"]
    FileFDEntry["FileFDEntry<br/>(Regular Files)"]
    PipeFDEntry["PipeFDEntry<br/>(Pipes)"]
    DeviceFDEntry["DeviceFDEntry<br/>(Emulated Devices)"]
    SocketFDEntry["SocketFDEntry<br/>(Network Sockets)"]
    
    FDEntry --> HBFDEntry
    HBFDEntry --> FileFDEntry
    HBFDEntry --> PipeFDEntry
    HBFDEntry --> SocketFDEntry
    FDEntry --> DeviceFDEntry
    
    FileFDEntry -.->|"stores"| FileInfo["filename<br/>flags<br/>mode<br/>file_offset"]
    PipeFDEntry -.->|"stores"| PipeInfo["end_type<br/>pipe_read_source"]
    DeviceFDEntry -.->|"delegates to"| EmulDriver["EmulatedDriver"]
    SocketFDEntry -.->|"wraps"| HostSocket["host socket FD"]
```

**Key FDEntry Types:**

| Type | Description | Key Fields |
|------|-------------|------------|
| `HBFDEntry` | Base class for host-backed descriptors | `sim_fd`, `flags`, `close_on_exec` |
| `FileFDEntry` | Regular files on host filesystem | `filename`, `mode`, `file_offset` |
| `PipeFDEntry` | Inter-process pipes | `end_type` (read/write), `pipe_read_source` |
| `DeviceFDEntry` | Emulated devices (e.g., `/dev/zero`) | Pointer to `EmulatedDriver` |
| `SocketFDEntry` | Network sockets | Socket-specific metadata |

**Sources:** [src/sim/fd_entry.hh:1-100](), [src/sim/process.hh:43-44]()

## File Opening and Path Resolution

### Open System Call Flow

The `openFunc` and `openatFunc` templates implement file opening with comprehensive path handling.

Title: Open System Call Path Resolution and Dispatch
```mermaid
flowchart TD
    Start["openFunc/openatFunc<br/>(src/sim/syscall_emul.hh)"]
    ReadPath["Read pathname from<br/>simulated memory"]
    TranslateFlags["Translate target flags<br/>to host flags"]
    
    CheckDirFD{"dirfd ==<br/>AT_FDCWD?"}
    UseCWD["Use process->tgtCwd"]
    ResolveDirFD["Resolve dirfd to directory path"]
    
    BuildAbsPath["Build absolute path:<br/>abs_path, redir_path"]
    CheckDevice{"Path starts<br/>with /dev/?"}
    FindDriver["Search for EmulatedDriver<br/>process->findDriver"]
    
    DriverFound{"Driver<br/>found?"}
    CallDriverOpen["driver->open(tc, mode, flags)"]
    
    CheckSpecial{"Path in<br/>special_paths?"}
    OpenSpecial["OS::openSpecialFile<br/>(proc, sys, etc.)"]
    
    HostOpen["open(redir_path, host_flags, mode)"]
    CheckError{"sim_fd<br/>== -1?"}
    
    ReturnError["Return -errno"]
    CreateFDEntry["Create FileFDEntry<br/>(sim_fd, flags, path, 0)"]
    AllocTgtFD["fds->allocFD(ffdp)<br/>Get lowest free FD"]
    ReturnTgtFD["Return target FD"]
    
    Start --> ReadPath
    ReadPath --> TranslateFlags
    TranslateFlags --> CheckDirFD
    CheckDirFD -->|Yes| UseCWD
    CheckDirFD -->|No| ResolveDirFD
    UseCWD --> BuildAbsPath
    ResolveDirFD --> BuildAbsPath
    
    BuildAbsPath --> CheckDevice
    CheckDevice -->|Yes| FindDriver
    CheckDevice -->|No| CheckSpecial
    
    FindDriver --> DriverFound
    DriverFound -->|Yes| CallDriverOpen
    DriverFound -->|No| CheckSpecial
    CallDriverOpen --> ReturnTgtFD
    
    CheckSpecial -->|Yes| OpenSpecial
    CheckSpecial -->|No| HostOpen
    OpenSpecial --> CheckError
    
    HostOpen --> CheckError
    CheckError -->|Yes| ReturnError
    CheckError -->|No| CreateFDEntry
    
    CreateFDEntry --> AllocTgtFD
    AllocTgtFD --> ReturnTgtFD
```

**Path Resolution Steps:**

1.  **Directory FD Handling**:
    *   If `dirfd == AT_FDCWD`, use process working directory [src/sim/process.cc:125]().
    *   Otherwise, resolve `dirfd` to get directory path via `FDArray`.

2.  **Path Redirection**:
    *   `checkPathRedirect()` applies filesystem redirection rules to map guest paths to host paths [src/sim/process.cc:126]().

3.  **Device Detection**:
    *   Paths starting with `/dev/` are checked against registered drivers using `process->findDriver()` [src/sim/process.hh:99]().

4.  **Special Path Handling**:
    *   Paths like `/proc/meminfo` are intercepted by the OS-specific workload to generate synthetic content [src/arch/arm/linux/se_workload.cc:102-128]().

**Sources:** [src/sim/process.cc:125-126](), [src/sim/process.hh:99](), [src/arch/arm/linux/se_workload.cc:102-128]()

## I/O Operation Emulation

### Read and Write Operations

Read and write system calls follow a consistent pattern of FD translation and memory copying.

Title: Read/Write System Call Data Flow
```mermaid
sequenceDiagram
    participant App as Simulated Application
    participant SysCall as readFunc/writeFunc
    participant Process as Process
    participant FDArray as FDArray
    participant FDEntry as FileFDEntry
    participant HostOS as Host OS
    participant SimMem as Simulated Memory
    
    App->>SysCall: read(tgt_fd, buf_ptr, nbytes)
    SysCall->>Process: getProcessPtr()
    SysCall->>FDArray: (*process->fds)[tgt_fd]
    FDArray-->>SysCall: shared_ptr<FDEntry>
    
    SysCall->>FDEntry: dynamic_pointer_cast<FileFDEntry>
    alt FDEntry is null or cast fails
        SysCall-->>App: return -EBADF
    end
    
    SysCall->>FDEntry: getSimFD()
    FDEntry-->>SysCall: sim_fd (host FD)
    
    alt Write Operation
        SysCall->>SimMem: BufferArg(buf_ptr, nbytes)
        SysCall->>SimMem: copyIn(SETranslatingPortProxy)
        SysCall->>HostOS: write(sim_fd, bufferPtr, nbytes)
    else Read Operation
        SysCall->>HostOS: read(sim_fd, bufferPtr, nbytes)
        alt bytes_read > 0
            SysCall->>SimMem: copyOut(SETranslatingPortProxy)
        end
    end
    
    HostOS-->>SysCall: result (bytes or -errno)
    SysCall-->>App: return result
```

**Sources:** [src/sim/syscall_emul.hh:165-172](), [src/sim/syscall_emul.cc:113-124]()

### File Descriptor Manipulation

#### Close Operation

The `closeFunc` removes the entry from the process's `FDArray` and closes the host-backed descriptor if applicable.

Title: Close System Call Implementation
```mermaid
flowchart LR
    closeFunc["closeFunc<br/>(src/sim/syscall_emul.cc:308)"]
    getProcess["tc->getProcessPtr()"]
    closeFDEntry["fds->closeFDEntry(tgt_fd)"]
    
    FDArray_close["FDArray::closeFDEntry"]
    CheckValid{"FDEntry<br/>exists?"}
    GetSimFD["fdep->getSimFD()"]
    CheckStd{"sim_fd <= 2?"}
    HostClose["close(sim_fd)"]
    NullEntry["Set fds[tgt_fd] = nullptr"]
    Return["Return 0 or -EBADF"]
    
    closeFunc --> getProcess
    getProcess --> closeFDEntry
    closeFDEntry --> FDArray_close
    FDArray_close --> CheckValid
    CheckValid -->|No| Return
    CheckValid -->|Yes| GetSimFD
    GetSimFD --> CheckStd
    CheckStd -->|Yes| NullEntry
    CheckStd -->|No| HostClose
    HostClose --> NullEntry
    NullEntry --> Return
```

**Sources:** [src/sim/syscall_emul.hh:167](), [src/sim/process.hh:132-133]()

## Pipe Implementation

Pipes are implemented using host OS pipes with `PipeFDEntry` objects to track the read and write ends.

Title: Pipe Creation and FD Linking
```mermaid
flowchart TD
    pipe2Func["pipe2Func<br/>(src/sim/syscall_emul.cc)"]
    HostPipe["pipe(sim_fds)<br/>Create host pipe"]
    
    CreateRead["PipeFDEntry<br/>(sim_fds[0], O_WRONLY, read)"]
    AllocReadFD["tgt_fds[0] = fds->allocFD(rpfd)"]
    
    CreateWrite["PipeFDEntry<br/>(sim_fds[1], O_RDONLY, write)"]
    AllocWriteFD["tgt_fds[1] = fds->allocFD(wpfd)"]
    
    LinkPipe["rpfd->setPipeReadSource(tgt_fds[1])"]
    
    CheckFlags{"flags<br/>specified?"}
    SetNonBlock["Set O_NONBLOCK via fcntl"]
    SetCloExec["Set close-on-exec flag"]
    
    CopyOut["Copy tgt_fds[] to simulated memory"]
    Return["Return 0"]
    
    pipe2Func --> HostPipe
    HostPipe --> CreateRead
    CreateRead --> AllocReadFD
    AllocReadFD --> CreateWrite
    CreateWrite --> AllocWriteFD
    AllocWriteFD --> LinkPipe
    LinkPipe --> CheckFlags
    
    CheckFlags -->|O_NONBLOCK| SetNonBlock
    CheckFlags -->|O_CLOEXEC| SetCloExec
    CheckFlags -->|None| CopyOut
    
    SetNonBlock --> CopyOut
    SetCloExec --> CopyOut
    CopyOut --> Return
```

**Sources:** [src/sim/syscall_emul.cc:703-785]() (referenced logic)

## Device Emulation

### EmulatedDriver Interface

Emulated devices are registered with the process and intercepted during file operations.

Title: EmulatedDriver Registration and Dispatch
```mermaid
graph LR
    Process["Process<br/>(src/sim/process.hh)"]
    DriverList["drivers<br/>(vector)"]
    EmulDriver1["EmulatedDriver<br/>(src/sim/emul_driver.hh)"]
    
    Process -->|"drivers parameter"| DriverList
    DriverList --> EmulDriver1
    
    EmulDriver1 -.->|"implements"| OpenMethod["open()"]
    EmulDriver1 -.->|"implements"| IoctlMethod["ioctl()"]
    EmulDriver1 -.->|"implements"| MmapMethod["mmap()"]
    
    OpenMethod --> DevFDEntry["Returns DeviceFDEntry<br/>with driver pointer"]
```

**Sources:** [src/sim/process.hh:99](), [src/sim/process.cc:131]()

## Process FD Table Management

### FD Table During Fork/Clone

When processes are cloned, FD handling depends on the `CLONE_FILES` flag.

Title: FD Table Cloning Logic
```mermaid
flowchart TD
    CloneCall["Process::clone<br/>(src/sim/process.cc:168)"]
    CheckFiles{"flags &<br/>CLONE_FILES?"}
    
    ShareFDs["np->fds = fds<br/>(share FD table)"]
    
    CopyLoop["For each tgt_fd in fds"]
    CheckNull{"fds[tgt_fd]<br/>!= nullptr?"}
    CloneEntry["nfds->setFDEntry(tgt_fd,<br/>this_fde->clone())"]
    
    CloneCall --> CheckFiles
    CheckFiles -->|Yes| ShareFDs
    CheckFiles -->|No| CopyLoop
    
    CopyLoop --> CheckNull
    CheckNull -->|No| CopyLoop
    CheckNull -->|Yes| CloneEntry
```

**Sources:** [src/sim/process.cc:168-192]()

### Process Exit FD Cleanup

On process exit, file descriptors are systematically closed if it is the last thread in the group.

Title: Exit Implementation and FD Cleanup
```mermaid
flowchart LR
    ExitImpl["exitImpl<br/>(src/sim/syscall_emul.cc:126)"]
    CheckLast{"last_thread<br/>in process?"}
    CloseFDs["Close all FDs in fds"]
    Continue["Continue exit"]
    
    ExitImpl --> CheckLast
    CheckLast -->|Yes| CloseFDs
    CheckLast -->|No| Continue
```

**Sources:** [src/sim/syscall_emul.cc:126-214]()

## Memory Translation for I/O

All I/O operations involving simulated memory use `SETranslatingPortProxy` for virtual-to-physical address translation.

Title: SETranslatingPortProxy Memory Access
```mermaid
sequenceDiagram
    participant SysCall as System Call Handler
    participant BufferArg as BufferArg
    participant Proxy as SETranslatingPortProxy
    participant PageTable as Process PageTable
    participant PhysMem as Physical Memory
    
    SysCall->>BufferArg: BufferArg(vaddr, size)
    SysCall->>Proxy: proxy.readBlob(vaddr, ptr, size)
    Proxy->>PageTable: translate(vaddr)
    PageTable-->>Proxy: paddr
    Proxy->>PhysMem: Read from paddr
    PhysMem-->>Proxy: data
    Proxy-->>SysCall: data copied to ptr
```

**Sources:** [src/sim/syscall_emul.cc:58](), [src/sim/syscall_emul.cc:113-124]()

---

