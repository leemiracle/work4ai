<!-- source: DeepWiki mcp.deepwiki.com · repo ziglang/zig · extra page Platform-Specific Implementations · fetched 2026-11-17 -->

# Platform-Specific Implementations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lib/std/Progress.zig](lib/std/Progress.zig)
- [lib/std/Thread.zig](lib/std/Thread.zig)
- [lib/std/Thread/Futex.zig](lib/std/Thread/Futex.zig)
- [lib/std/c.zig](lib/std/c.zig)
- [lib/std/c/darwin.zig](lib/std/c/darwin.zig)
- [lib/std/c/dragonfly.zig](lib/std/c/dragonfly.zig)
- [lib/std/c/freebsd.zig](lib/std/c/freebsd.zig)
- [lib/std/c/haiku.zig](lib/std/c/haiku.zig)
- [lib/std/c/netbsd.zig](lib/std/c/netbsd.zig)
- [lib/std/c/openbsd.zig](lib/std/c/openbsd.zig)
- [lib/std/fs.zig](lib/std/fs.zig)
- [lib/std/fs/test.zig](lib/std/fs/test.zig)
- [lib/std/os.zig](lib/std/os.zig)
- [lib/std/os/linux.zig](lib/std/os/linux.zig)
- [lib/std/os/linux/IoUring.zig](lib/std/os/linux/IoUring.zig)
- [lib/std/os/linux/io_uring_sqe.zig](lib/std/os/linux/io_uring_sqe.zig)
- [lib/std/os/linux/test.zig](lib/std/os/linux/test.zig)
- [lib/std/os/plan9.zig](lib/std/os/plan9.zig)
- [lib/std/os/plan9/x86_64.zig](lib/std/os/plan9/x86_64.zig)
- [lib/std/os/windows.zig](lib/std/os/windows.zig)
- [lib/std/os/windows/advapi32.zig](lib/std/os/windows/advapi32.zig)
- [lib/std/os/windows/kernel32.zig](lib/std/os/windows/kernel32.zig)
- [lib/std/os/windows/ntdll.zig](lib/std/os/windows/ntdll.zig)
- [lib/std/os/windows/ws2_32.zig](lib/std/os/windows/ws2_32.zig)
- [lib/std/process.zig](lib/std/process.zig)
- [lib/std/unicode.zig](lib/std/unicode.zig)

</details>



This document describes the platform-specific implementations of operating system interfaces in the Zig standard library. These implementations provide the actual system call interfaces, API wrappers, and C bindings that enable portable code to interact with different operating systems.

For information about the cross-platform OS abstraction layer that uses these implementations, see [Cross-Platform Abstractions](#4.5.1). For file system operations built on top of these interfaces, see [File System Operations](#4.5.3). For threading and concurrency primitives, see [Threading and Concurrency](#4.5.4).

## Platform Module Organization

The standard library organizes platform-specific code into separate modules under `lib/std/os/` and `lib/std/c/`, which are imported by `std.os` as public declarations. Each platform module provides the lowest-level interface to that operating system.

```mermaid
graph TB
    subgraph "std.os Dispatcher"
        OS["std.os<br/>(lib/std/os.zig)"]
    end
    
    subgraph "Direct OS Implementations"
        LINUX["linux<br/>(lib/std/os/linux.zig)"]
        WINDOWS["windows<br/>(lib/std/os/windows.zig)"]
        WASI["wasi<br/>(lib/std/os/wasi.zig)"]
        PLAN9["plan9<br/>(lib/std/os/plan9.zig)"]
        UEFI["uefi<br/>(lib/std/os/uefi.zig)"]
    end
    
    subgraph "C Binding Implementations"
        DARWIN["darwin.zig<br/>(lib/std/c/darwin.zig)"]
        FREEBSD["freebsd.zig<br/>(lib/std/c/freebsd.zig)"]
        NETBSD["netbsd.zig<br/>(lib/std/c/netbsd.zig)"]
        OPENBSD["openbsd.zig<br/>(lib/std/c/openbsd.zig)"]
        DRAGONFLY["dragonfly.zig<br/>(lib/std/c/dragonfly.zig)"]
        HAIKU["haiku.zig<br/>(lib/std/c/haiku.zig)"]
        ILLUMOS["illumos.zig<br/>(lib/std/c/illumos.zig)"]
    end
    
    OS -->|"pub const"| LINUX
    OS -->|"pub const"| WINDOWS
    OS -->|"pub const"| WASI
    OS -->|"pub const"| PLAN9
    OS -->|"pub const"| UEFI
    
    OS -.->|"via std.c"| DARWIN
    OS -.->|"via std.c"| FREEBSD
    OS -.->|"via std.c"| NETBSD
    OS -.->|"via std.c"| OPENBSD
    OS -.->|"via std.c"| DRAGONFLY
    OS -.->|"via std.c"| HAIKU
    OS -.->|"via std.c"| ILLUMOS
```

Sources: [lib/std/os.zig:28-35](), [lib/std/c.zig:17-24]()

The `std.os` module acts as a dispatcher, exposing platform-specific modules as public constants. For example, `std.os.linux` provides direct access to Linux syscalls, while `std.os.windows` provides Windows API wrappers.

## Platform Dispatch Strategy

Different platforms require different implementation strategies based on their API design and Zig's compilation model:

| Platform | Strategy | Reason |
|----------|----------|--------|
| Linux | Direct syscalls | No libc dependency required; syscalls are stable ABI |
| Windows | NT API wrappers | Direct syscall numbers are unstable; ntdll.dll provides stable interface |
| Darwin/BSD | C bindings | Syscalls are private API; must use libc |
| WASI | Import functions | WebAssembly host provides functions |
| Plan 9 | Direct syscalls | Stable syscall interface |

Sources: [lib/std/os/linux.zig:1-6](), [lib/std/os/windows.zig:1-6]()

## Linux Implementation

The Linux implementation provides direct system call interfaces without requiring libc. This is possible because Linux syscalls are a stable ABI across kernel versions.

### Architecture-Specific Syscall Dispatch

Linux syscall numbers and calling conventions vary by CPU architecture. The implementation selects the appropriate architecture-specific module at compile time:

```mermaid
graph TB
    LINUX["std.os.linux"]
    
    subgraph "Architecture Selection"
        ARCH_BITS["arch_bits<br/>compile-time selection"]
    end
    
    subgraph "Architecture Implementations"
        X86_64["linux/x86_64.zig<br/>syscall0-7<br/>x86_64 calling convention"]
        AARCH64["linux/aarch64.zig<br/>syscall0-7<br/>ARM64 calling convention"]
        ARM["linux/arm.zig<br/>syscall0-7<br/>ARM calling convention"]
        RISCV64["linux/riscv64.zig<br/>syscall0-7<br/>RISC-V calling convention"]
        MIPS64["linux/mips64.zig<br/>syscall0-7<br/>MIPS64 calling convention"]
        PPC64["linux/powerpc64.zig<br/>syscall0-7<br/>PowerPC64 calling convention"]
        S390X["linux/s390x.zig<br/>syscall0-7<br/>s390x calling convention"]
    end
    
    subgraph "Syscall Number Tables"
        SYSCALLS["linux/syscalls.zig"]
        X64_NUMS["X64: syscall numbers"]
        ARM64_NUMS["Arm64: syscall numbers"]
        ARM_NUMS["Arm: syscall numbers"]
    end
    
    LINUX --> ARCH_BITS
    
    ARCH_BITS -->|"x86_64"| X86_64
    ARCH_BITS -->|"aarch64"| AARCH64
    ARCH_BITS -->|"arm"| ARM
    ARCH_BITS -->|"riscv64"| RISCV64
    ARCH_BITS -->|"mips64"| MIPS64
    ARCH_BITS -->|"powerpc64"| PPC64
    ARCH_BITS -->|"s390x"| S390X
    
    LINUX --> SYSCALLS
    SYSCALLS --> X64_NUMS
    SYSCALLS --> ARM64_NUMS
    SYSCALLS --> ARM_NUMS
```

Sources: [lib/std/os/linux.zig:32-56](), [lib/std/os/linux.zig:116-144]()

Each architecture module provides `syscall0` through `syscall7` functions corresponding to syscalls with 0-7 arguments. These are inline assembly functions that use the correct registers and instructions for each architecture.

### Linux-Specific Features

The Linux implementation includes several platform-specific subsystems:

**Thread-Local Storage (TLS)**
```mermaid
graph LR
    TLS["linux/tls.zig"]
    
    subgraph "TLS Variants"
        VARIANT1["Variant I<br/>ARM, MIPS, PowerPC"]
        VARIANT2["Variant II<br/>x86_64, AArch64"]
    end
    
    subgraph "Operations"
        INIT["initTLS<br/>Set up TLS block"]
        TCB["prepareTLS<br/>Prepare TCB"]
        CLONE["cloneTLS<br/>Clone for new thread"]
    end
    
    TLS --> VARIANT1
    TLS --> VARIANT2
    
    TLS --> INIT
    TLS --> TCB
    TLS --> CLONE
```

Sources: [lib/std/os/linux.zig:110]()

**Virtual Dynamic Shared Object (vDSO)**

Linux provides a virtual shared object mapped into every process that contains optimized implementations of certain syscalls (like `clock_gettime`, `gettimeofday`) that can be called directly without a context switch.

Sources: [lib/std/os/linux.zig:11]()

**BPF (Berkeley Packet Filter)**

The `linux/bpf.zig` module provides types and constants for interacting with the Linux BPF subsystem, which is used for packet filtering, tracing, and security.

Sources: [lib/std/os/linux.zig:111]()

**I/O Interfaces**

- `linux/ioctl.zig`: ioctl request codes and structures
- `linux/IoUring.zig`: io_uring async I/O interface

Sources: [lib/std/os/linux.zig:112](), [lib/std/os/linux/IoUring.zig:1-22]()

### Syscall Error Handling

Linux syscalls return error codes as negative values. The `errno` function converts syscall return values to error enums:

```mermaid
graph LR
    SYSCALL["syscallN<br/>returns usize"]
    ERRNO["errno<br/>converts to E enum"]
    POSIX["std.posix<br/>error handling"]
    
    SYSCALL -->|"negative value"| ERRNO
    ERRNO -->|".BADF, .NOMEM, etc"| POSIX
    ERRNO -->|".SUCCESS"| POSIX
```

Sources: [lib/std/os/linux.zig:572-576]()

The implementation checks if the signed return value is between -4096 and 0, which indicates an error. This range covers all Linux error codes while avoiding false positives.

## Windows Implementation

The Windows implementation wraps NT API functions from `ntdll.dll` and higher-level APIs from `kernel32.dll`. Unlike Linux, Windows syscall numbers are not stable, so direct syscalls are not used.

### Windows API Layering

```mermaid
graph TB
    subgraph "Zig Standard Library"
        STD_OS["std.os.windows"]
    end
    
    subgraph "Windows API Wrappers"
        NTDLL_ZIG["windows/ntdll.zig<br/>NT API wrappers"]
        KERNEL32_ZIG["windows/kernel32.zig<br/>Win32 API wrappers"]
        WS2_32_ZIG["windows/ws2_32.zig<br/>Winsock wrappers"]
        ADVAPI32_ZIG["windows/advapi32.zig<br/>Registry wrappers"]
    end
    
    subgraph "Windows DLLs"
        NTDLL["ntdll.dll<br/>NT API"]
        KERNEL32["kernel32.dll<br/>Win32 API"]
        WS2_32["ws2_32.dll<br/>Winsock"]
        ADVAPI32["advapi32.dll<br/>Registry/Security"]
    end
    
    STD_OS -->|"pub const"| NTDLL_ZIG
    STD_OS -->|"pub const"| KERNEL32_ZIG
    STD_OS -->|"pub const"| WS2_32_ZIG
    STD_OS -->|"pub const"| ADVAPI32_ZIG
    
    NTDLL_ZIG -->|"extern calls"| NTDLL
    KERNEL32_ZIG -->|"extern calls"| KERNEL32
    WS2_32_ZIG -->|"extern calls"| WS2_32
    ADVAPI32_ZIG -->|"extern calls"| ADVAPI32
```

Sources: [lib/std/os/windows.zig:24-29]()

### NT API (ntdll.dll)

The NT API is the lowest-level stable Windows API. Key functions include:

| Function | Purpose |
|----------|---------|
| `NtCreateFile` | Create/open files and devices |
| `NtReadFile` / `NtWriteFile` | Read/write operations |
| `NtDeviceIoControlFile` | Device control operations |
| `NtQueryInformationFile` | Query file attributes |
| `NtSetInformationFile` | Set file attributes |
| `NtClose` | Close handles |

Sources: [lib/std/os/windows/ntdll.zig:1-200]()

### File Path Handling

Windows uses several path formats that must be handled correctly:

```mermaid
graph TB
    subgraph "Path Types"
        DOS["DOS Path<br/>C:\\foo\\bar"]
        UNC["UNC Path<br/>\\\\server\\share\\foo"]
        NT["NT Path<br/>\\??\\C:\\foo\\bar"]
        DEVICE["Device Path<br/>\\Device\\HarddiskVolume1"]
    end
    
    subgraph "Encoding"
        WTF16["WTF-16LE<br/>Windows native"]
        WTF8["WTF-8<br/>Zig internal"]
    end
    
    subgraph "Conversion Functions"
        SLICE_TO_W["sliceToPrefixedFileW<br/>Add NT prefix"]
        WTF8_TO_16["wtf8ToWtf16Le<br/>Encode"]
        WTF16_TO_8["wtf16LeToWtf8<br/>Decode"]
    end
    
    DOS --> SLICE_TO_W
    UNC --> SLICE_TO_W
    SLICE_TO_W --> NT
    
    WTF8 --> WTF8_TO_16
    WTF8_TO_16 --> WTF16
    WTF16 --> WTF16_TO_8
    WTF16_TO_8 --> WTF8
```

Sources: [lib/std/os/windows.zig:74-158](), [lib/std/unicode.zig:1-100]()

Windows paths in Zig are represented as WTF-8 (Wobbly Transformation Format-8) internally, which extends UTF-8 to handle unpaired surrogates. When calling Windows APIs, paths are converted to WTF-16LE using `wtf8ToWtf16Le`.

### File Operations

The Windows implementation wraps NT API file operations into higher-level abstractions:

**OpenFile Pattern**
```mermaid
graph LR
    INPUT["OpenFileOptions<br/>access_mask<br/>creation<br/>filter"]
    UNICODE["UNICODE_STRING<br/>NT path structure"]
    OBJ_ATTR["OBJECT_ATTRIBUTES<br/>security + attributes"]
    NT_CREATE["NtCreateFile"]
    HANDLE["HANDLE<br/>returned"]
    ERROR["Error mapping<br/>NTSTATUS to Zig errors"]
    
    INPUT --> UNICODE
    UNICODE --> OBJ_ATTR
    OBJ_ATTR --> NT_CREATE
    NT_CREATE --> HANDLE
    NT_CREATE --> ERROR
```

Sources: [lib/std/os/windows.zig:51-158]()

Key aspects:
- Paths are converted to `UNICODE_STRING` structures
- Security attributes and flags are encoded in `OBJECT_ATTRIBUTES`
- `NtCreateFile` is called with appropriate flags
- NTSTATUS return codes are mapped to Zig error types

### Error Handling

Windows APIs return `NTSTATUS` codes (NT API) or Win32 error codes (Win32 API). The implementation provides conversion functions:

Sources: [lib/std/os/windows.zig:1-50]()

## Darwin and BSD Implementations

Darwin (macOS, iOS) and BSD systems (FreeBSD, NetBSD, OpenBSD, DragonFly BSD) use C bindings because their syscalls are private implementation details that may change between releases.

### Darwin-Specific Features

Darwin includes both BSD APIs and Mach kernel APIs:

```mermaid
graph TB
    subgraph "Darwin Subsystems"
        DARWIN["std.c.darwin"]
    end
    
    subgraph "Mach Kernel"
        MACH_PORT["mach_port_t<br/>IPC port type"]
        MACH_MSG["MACH.MSG<br/>message passing"]
        MACH_TASK["MACH.TASK<br/>task operations"]
        MACH_THREAD["MACH.THREAD<br/>thread operations"]
        EXCEPTION["EXC<br/>exception handling"]
    end
    
    subgraph "BSD Layer"
        KEVENT["KEVENT<br/>kqueue constants"]
        SYSCTL["sysctl<br/>system information"]
        STAT["Stat<br/>file metadata"]
    end
    
    subgraph "Darwin Specific"
        VM_INHERIT["VM.INHERIT<br/>memory inheritance"]
        MATTR["MATTR<br/>memory attributes"]
        OS_LOG["OS.LOG_CATEGORY<br/>logging"]
    end
    
    DARWIN --> MACH_PORT
    DARWIN --> MACH_MSG
    DARWIN --> MACH_TASK
    DARWIN --> MACH_THREAD
    DARWIN --> EXCEPTION
    
    DARWIN --> KEVENT
    DARWIN --> SYSCTL
    DARWIN --> STAT
    
    DARWIN --> VM_INHERIT
    DARWIN --> MATTR
    DARWIN --> OS_LOG
```

Sources: [lib/std/c/darwin.zig:1-350]()

**Mach Exception Handling**

Darwin's Mach kernel provides a sophisticated exception handling mechanism:

| Exception Type | Description |
|----------------|-------------|
| `EXC.BAD_ACCESS` | Memory access violation |
| `EXC.BAD_INSTRUCTION` | Invalid instruction |
| `EXC.ARITHMETIC` | Arithmetic exception |
| `EXC.BREAKPOINT` | Debugger breakpoint |
| `EXC.CRASH` | Abnormal process exit |
| `EXC.GUARD` | Guarded resource violation |

Sources: [lib/std/c/darwin.zig:23-55]()

**Mach Message Passing**

The Mach kernel uses message passing for IPC. The implementation defines constants for message flags:

Sources: [lib/std/c/darwin.zig:144-221]()

### BSD Variants

Each BSD variant has its own quirks and platform-specific features:

**FreeBSD**
```mermaid
graph LR
    FREEBSD["std.c.freebsd"]
    
    subgraph "FreeBSD Specific"
        CAP_RIGHTS["cap_rights<br/>Capsicum capabilities"]
        KINFO_FILE["kinfo_file<br/>file descriptor info"]
        UMTX["UMTX_OP<br/>userspace mutex"]
        COPY_FILE["copy_file_range<br/>efficient copying"]
    end
    
    FREEBSD --> CAP_RIGHTS
    FREEBSD --> KINFO_FILE
    FREEBSD --> UMTX
    FREEBSD --> COPY_FILE
```

Sources: [lib/std/c/freebsd.zig:1-216]()

FreeBSD's Capsicum provides fine-grained capability-based security. The `cap_rights` structure and related operations allow restricting file descriptor capabilities.

**OpenBSD**

OpenBSD provides security-focused system calls:

| Function | Purpose |
|----------|---------|
| `pledge` | Restrict system call access |
| `unveil` | Restrict filesystem access |
| `getthrid` | Get thread ID |
| `futex` | Fast userspace mutex |

Sources: [lib/std/c/openbsd.zig:1-47]()

**NetBSD**

NetBSD provides detailed signal information through `_ksiginfo`:

Sources: [lib/std/c/netbsd.zig:23-66]()

## Special Platforms

### WASI (WebAssembly System Interface)

WASI provides a capability-based system interface for WebAssembly. Instead of syscalls, WASI imports functions from the host:

```mermaid
graph TB
    subgraph "Zig WASI Implementation"
        WASI["std.os.wasi"]
    end
    
    subgraph "WASI Imports"
        FD_READ["fd_read<br/>Read from fd"]
        FD_WRITE["fd_write<br/>Write to fd"]
        FD_CLOSE["fd_close<br/>Close fd"]
        PATH_OPEN["path_open<br/>Open file"]
        CLOCK["clock_time_get<br/>Get time"]
    end
    
    subgraph "Host Environment"
        HOST["WASI Host<br/>Browser/Runtime"]
    end
    
    WASI --> FD_READ
    WASI --> FD_WRITE
    WASI --> FD_CLOSE
    WASI --> PATH_OPEN
    WASI --> CLOCK
    
    FD_READ -.->|"import"| HOST
    FD_WRITE -.->|"import"| HOST
    FD_CLOSE -.->|"import"| HOST
    PATH_OPEN -.->|"import"| HOST
    CLOCK -.->|"import"| HOST
```

Sources: [lib/std/os/wasi.zig:1-50]()

WASI uses capability-based security where file descriptors are capabilities that grant access to resources. The `preopens` mechanism allows the host to provide initial directory access.

### Plan 9

Plan 9 uses a unique everything-is-a-file approach with 9P protocol:

Sources: [lib/std/os/plan9.zig:1-12]()

## Architecture-Specific Considerations

Different CPU architectures require different calling conventions and register usage for system calls:

### Syscall Argument Registers

| Architecture | Syscall # | arg0 | arg1 | arg2 | arg3 | arg4 | arg5 |
|--------------|-----------|------|------|------|------|------|------|
| x86_64 | rax | rdi | rsi | rdx | r10 | r8 | r9 |
| aarch64 | x8 | x0 | x1 | x2 | x3 | x4 | x5 |
| arm | r7 | r0 | r1 | r2 | r3 | r4 | r5 |
| riscv64 | a7 | a0 | a1 | a2 | a3 | a4 | a5 |
| powerpc64 | r0 | r3 | r4 | r5 | r6 | r7 | r8 |
| s390x | r1 | r2 | r3 | r4 | r5 | r6 | r7 |
| mips64 | v0 | a0 | a1 | a2 | a3 | a4 | a5 |

Sources: [lib/std/os/linux.zig:32-56]()

### Endianness Handling

Some architectures support both big-endian and little-endian modes. The implementation accounts for this:

Sources: [lib/std/os/linux.zig:13-15]()

### 32-bit vs 64-bit

Many syscalls require special handling on 32-bit systems, particularly those involving 64-bit values like offsets or timestamps:

```mermaid
graph LR
    VALUE["64-bit value<br/>e.g. offset"]
    
    subgraph "32-bit Systems"
        SPLIT["splitValue64<br/>Split into two u32"]
        LOW["Low 32 bits<br/>in register N"]
        HIGH["High 32 bits<br/>in register N+1"]
    end
    
    subgraph "64-bit Systems"
        DIRECT["Pass directly<br/>in one register"]
    end
    
    VALUE -->|"usize_bits < 64"| SPLIT
    SPLIT --> LOW
    SPLIT --> HIGH
    
    VALUE -->|"usize_bits >= 64"| DIRECT
```

Sources: [lib/std/os/linux.zig:533-569]()

The `splitValue64` function handles endianness correctly when splitting 64-bit values for 32-bit syscalls.

### Register Pair Alignment

Some architectures (ARM, MIPS32, PowerPC32, Hexagon) require 64-bit values to be passed in even-aligned register pairs:

Sources: [lib/std/os/linux.zig:534-539]()

This affects syscalls like `fallocate`, `pread64`, and `pwrite64` which take 64-bit offset parameters.

## Platform Feature Detection

The implementation includes runtime and compile-time feature detection:

### Compile-Time Detection

```mermaid
graph TB
    TARGET["builtin.target"]
    
    subgraph "OS Tag"
        OS_TAG["os.tag<br/>.linux, .windows, .macos, etc"]
    end
    
    subgraph "CPU Architecture"
        CPU_ARCH["cpu.arch<br/>.x86_64, .aarch64, etc"]
    end
    
    subgraph "ABI"
        ABI["abi<br/>.gnu, .musl, .msvc, etc"]
    end
    
    subgraph "Version Range"
        VERSION["os.version_range<br/>minimum OS version"]
    end
    
    TARGET --> OS_TAG
    TARGET --> CPU_ARCH
    TARGET --> ABI
    TARGET --> VERSION
```

Sources: [lib/std/os.zig:15-27]()

### Runtime Feature Detection

Linux provides auxiliary vectors (auxv) for runtime feature detection:

Sources: [lib/std/os/linux.zig:497-531]()

The `getauxval` function retrieves values from the auxiliary vector, which includes information like:
- Page size (`AT_PAGESZ`)
- CPU features (`AT_HWCAP`)
- vDSO address (`AT_SYSINFO_EHDR`)
- Secure execution flag (`AT_SECURE`)

## Platform-Specific Type Definitions

Each platform defines types according to its ABI:

### Stat Structure

The `stat` structure varies significantly across platforms:

| Platform | inode size | offset size | time type |
|----------|-----------|-------------|-----------|
| Linux | 64-bit | 64-bit | timespec |
| FreeBSD | 64-bit | 64-bit | timespec |
| Darwin | 64-bit | 64-bit | timespec |
| Windows | LARGE_INTEGER | LARGE_INTEGER | FILETIME |

Sources: [lib/std/os/linux.zig:95-108](), [lib/std/c/freebsd.zig:85-137](), [lib/std/c/darwin.zig:1-350]()

### File Descriptor Types

| Platform | Type |
|----------|------|
| Linux | `i32` |
| Windows | `HANDLE` (pointer) |
| WASI | `u32` (capability) |
| Plan 9 | `i32` |

Sources: [lib/std/c.zig:249-255]()

## Thread and Synchronization Primitives

### Futex Implementations

Different platforms provide different futex-like mechanisms:

```mermaid
graph TB
    subgraph "Futex Interface"
        FUTEX["std.Thread.Futex"]
    end
    
    subgraph "Linux"
        LINUX_FUTEX["futex syscall<br/>v1: futex<br/>v2: futex2_wait/wake"]
    end
    
    subgraph "Windows"
        WIN_WAIT["WaitOnAddress"]
        WIN_WAKE["WakeByAddress*"]
    end
    
    subgraph "Darwin"
        DARWIN_ULOCK["__ulock_wait<br/>__ulock_wake"]
    end
    
    subgraph "FreeBSD"
        FREEBSD_UMTX["_umtx_op<br/>UMTX_OP.WAIT/WAKE"]
    end
    
    subgraph "OpenBSD"
        OPENBSD_FUTEX["futex<br/>FUTEX_WAIT/WAKE"]
    end
    
    FUTEX --> LINUX_FUTEX
    FUTEX --> WIN_WAIT
    FUTEX --> WIN_WAKE
    FUTEX --> DARWIN_ULOCK
    FUTEX --> FREEBSD_UMTX
    FUTEX --> OPENBSD_FUTEX
```

Sources: [lib/std/Thread/Futex.zig:1-50](), [lib/std/os/linux.zig:685-833](), [lib/std/c/freebsd.zig:44-82](), [lib/std/c/openbsd.zig:27-33]()

Each platform's futex implementation has different features:
- **Linux**: Supports futex v1 (original) and futex v2 (improved) APIs
- **Windows**: Uses `WaitOnAddress` family (Windows 8+)
- **FreeBSD**: Uses `_umtx_op` with various operations
- **OpenBSD**: Provides a Linux-compatible `futex` interface
- **Darwin**: Uses private `__ulock_wait`/`__ulock_wake` APIs

### Platform Threading Models

| Platform | Thread ID Type | Create Function | Notes |
|----------|----------------|-----------------|-------|
| POSIX | `pthread_t` | `pthread_create` | Opaque handle |
| Windows | `HANDLE` | `CreateThread` | Kernel object |
| Linux | `i32` (tid) | `clone` | Direct syscall available |
| WASI | N/A | N/A | Single-threaded only |

Sources: [lib/std/Thread.zig:1-50](), [lib/std/Thread.zig:144-153]()

---

