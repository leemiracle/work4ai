<!-- source: DeepWiki mcp.deepwiki.com · repo DynamoRIO/dynamorio · page 5 Platform-Specific Implementation Details · fetched 2026-11-16 -->

# Platform-Specific Implementation Details

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [core/dispatch.c](core/dispatch.c)
- [core/dynamo.c](core/dynamo.c)
- [core/globals.h](core/globals.h)
- [core/os_shared.h](core/os_shared.h)
- [core/synch.c](core/synch.c)
- [core/unix/os.c](core/unix/os.c)
- [core/unix/os_exports.h](core/unix/os_exports.h)
- [core/unix/os_private.h](core/unix/os_private.h)
- [core/unix/os_public.h](core/unix/os_public.h)
- [core/unix/signal.c](core/unix/signal.c)
- [core/unix/signal_macos.c](core/unix/signal_macos.c)
- [core/unix/signal_private.h](core/unix/signal_private.h)
- [core/win32/callback.c](core/win32/callback.c)
- [core/win32/os.c](core/win32/os.c)
- [core/win32/os_exports.h](core/win32/os_exports.h)
- [core/win32/os_private.h](core/win32/os_private.h)
- [core/win32/syscall.c](core/win32/syscall.c)
- [core/win32/syscallx.h](core/win32/syscallx.h)

</details>



This page explores the critical platform-specific implementation components of DynamoRIO, focusing on how DynamoRIO achieves cross-platform compatibility while addressing unique platform requirements. The platform-specific details documented here serve as a foundation for understanding how DynamoRIO operates across different operating systems and architectures. For information about OS abstraction layer architecture, see [Core Runtime Architecture](#2) and for detailed platform-specific API implementations, see [Unix and Linux Components](#5.1) and [Windows Components](#5.2).

## OS Abstraction Layer

DynamoRIO's ability to function across diverse platforms relies on its carefully designed OS abstraction layer, which isolates platform-specific functionality while presenting a uniform interface to the rest of the system.

### Abstraction Architecture

The following diagram illustrates how the core engine interacts with the OS abstraction layer to interface with platform-specific implementations.

**OS Abstraction Layer Interface**
```mermaid
graph TD
    subgraph "DynamoRIO Core Components"
        direction TB
        CoreEngine["d_r_dispatch()"]
        CodeCache["fcache_t"]
        Instrumentation["dr_register_event()"]
        FragmentManager["fragment_t"]
    end

    subgraph "OS Abstraction Layer" 
        direction TB
        ThreadMgmt["os_thread_init()"]
        MemoryMgmt["os_raw_mem_alloc()"]
        SignalExcept["main_signal_handler()"]
        TLSImpl["os_tls_init()"]
        SyscallInt["handle_system_call()"]
    end

    subgraph "Platform-Specific Implementations"
        direction TB
        UnixImpl["core/unix/os.c"]
        WindowsImpl["core/win32/os.c"]
    end

    CoreEngine --> ThreadMgmt
    CoreEngine --> MemoryMgmt
    CoreEngine --> SignalExcept
    CodeCache --> MemoryMgmt
    Instrumentation --> TLSImpl
    FragmentManager --> MemoryMgmt
    
    ThreadMgmt --> UnixImpl
    ThreadMgmt --> WindowsImpl
    
    MemoryMgmt --> UnixImpl
    MemoryMgmt --> WindowsImpl
    
    SignalExcept --> UnixImpl
    SignalExcept --> WindowsImpl
    
    TLSImpl --> UnixImpl
    TLSImpl --> WindowsImpl
    
    SyscallInt --> UnixImpl
    SyscallInt --> WindowsImpl
```

Sources:
- [core/unix/os.c:41-42]()
- [core/win32/os.c:39-40]()
- [core/os_shared.h:54-100]()
- [core/dispatch.c:131-133]()

### Key Abstraction Components

The OS abstraction layer provides unified interfaces for several critical platform-dependent functionalities defined in `core/os_shared.h`.

| Component | Purpose | Unix Implementation | Windows Implementation |
|-----------|---------|---------------------|------------------------|
| Thread Management | Initialize and track thread state | `os_thread_init` [core/unix/os.c:933]() | `os_thread_init` [core/win32/os.c:1658]() |
| Memory Management | Raw memory allocation | `os_raw_mem_alloc` [core/unix/os.c:151]() | `os_raw_mem_alloc` [core/win32/os.c:149]() |
| Signal/Exception | OS-specific fault handling | `main_signal_handler` [core/unix/signal.c:39]() | `KiUserExceptionDispatcher` [core/win32/callback.c:130]() |
| TLS Management | Thread-local storage setup | `os_tls_init` [core/unix/os.c:65]() | `os_tls_init` [core/win32/os.c:146]() |

Sources:
- [core/os_shared.h:55-151]()
- [core/unix/os.c:65-933]()
- [core/win32/os.c:146-1658]()

## Platform Detection and Initialization

DynamoRIO detects the underlying platform during initialization in `d_r_os_init` and configures its components accordingly.

### Platform Detection Flow

```mermaid
flowchart TD
    Init["d_r_os_init()"] --> CheckOS["Detect OS Version"]
    CheckOS --> IsUnix{"Is UNIX?"}
    IsUnix -->|Yes| UnixInit["Initialize Signals\nSet up TLS segments"]
    IsUnix -->|No| WinInit["Initialize NTDLL imports\nSet up PEB isolation"]
    
    UnixInit --> SyscallDetect["Detect Syscall Method\n(int 0x80/syscall/sysenter)"]
    WinInit --> VersionDetect["Detect Windows Build\n(e.g., Win10 1803)"]
    
    VersionDetect --> SyscallTable["Load syscall table\nfrom syscallx.h"]
```

Sources:
- [core/unix/os.c:836-975]()
- [core/win32/os.c:113-122]()
- [core/win32/syscall.c:88-97]()
- [core/os_shared.h:55-56]()

## Signal and Exception Handling

Signal handling is one of the most platform-divergent aspects. Unix platforms use a signal queue and mask emulation, while Windows uses callback interception for exceptions.

### Signal/Exception Delivery
Unix signals are intercepted via the `main_signal_handler` defined in `core/unix/signal.c`. Windows exceptions are intercepted by hooking `KiUserExceptionDispatcher` in `core/win32/callback.c`.

For details, see [Signal and Exception Handling](#5.3).

Sources:
- [core/unix/signal.c:39-40]()
- [core/win32/callback.c:130-131]()

## System Call Interception

Interception mechanisms vary by platform. Unix relies heavily on intercepting the `syscall` or `int 0x80` instructions within the code cache. Windows uses a combination of `ntdll.dll` hooks and landing pads for system call wrappers.

### Syscall Architecture Mapping

**Syscall Interception Code Mapping**
```mermaid
graph LR
    subgraph "Unix Space"
        USyscall["syscall instr"] --> UHandler["handle_system_call()"]
        UHandler --> USig["signal.c"]
    end

    subgraph "Windows Space"
        WSyscall["Nt* Wrapper"] --> WPad["Landing Pad"]
        WPad --> WHook["syscall.c"]
        WHook --> WTable["syscalls table"]
    end

    UHandler --- [core/unix/os.c:41]()
    WHook --- [core/win32/syscall.c:37]()
    WTable --- [core/win32/syscallx.h:1]()
```

For details, see [System Call Interception](#5.4).

Sources:
- [core/unix/os.c:41-42]()
- [core/win32/syscall.c:37-49]()
- [core/win32/syscallx.h:1-20]()

## Thread-Local Storage (TLS)

DynamoRIO must maintain its own TLS while remaining transparent to the application's TLS.

| Platform | Architecture | DR TLS Mechanism |
|----------|--------------|------------------|
| Linux | x86-64 | `SEG_GS` segment register [core/unix/os_exports.h:83-84]() |
| Linux | x86-32 | `SEG_FS` segment register [core/unix/os_exports.h:91-92]() |
| Windows | x86/x64 | TEB (Thread Environment Block) slots [core/win32/os.c:146-150]() |
| ARM64 | Linux | `TPIDRRO_EL0` register [core/unix/os_exports.h:112-113]() |

Sources:
- [core/unix/os_exports.h:69-131]()
- [core/win32/os.c:146-150]()

## Child Pages

- [Unix and Linux Components](#5.1) — Detail Unix-specific signal handling, clone/fork interception, TLS management, and safe read infrastructure.
- [Windows Components](#5.2) — Explain Windows-specific syscall interception, callback/APC handling, thread interception via `LdrInitializeThunk`, and `ntdll` imports.
- [Signal and Exception Handling](#5.3) — Document `main_signal_handler` flow, fault translation, context recreation, and cross-platform exception delivery.
- [System Call Interception](#5.4) — Explain syscall interception mechanisms (landing pads, trampolines), version detection, and pre/post syscall events.

---

