<!-- source: DeepWiki mcp.deepwiki.com · repo kpwn/iOSRE · page 3 iOS System Internals · fetched 2026-11-16 -->

# iOS System Internals

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [wiki/Mach-O.md](wiki/Mach-O.md)
- [wiki/Mach_and_BSD.md](wiki/Mach_and_BSD.md)
- [wiki/iBoot-RE.md](wiki/iBoot-RE.md)
- [wiki/images/mach_o_segments.png](wiki/images/mach_o_segments.png)

</details>



This document provides an architectural overview of iOS system internals, covering the fundamental components that comprise the iOS operating system from hardware boot through kernel space to user space. This serves as the foundational knowledge base for understanding iOS reverse engineering, exploitation, and system analysis.

For specific implementation details about XNU kernel components, see [XNU Kernel Architecture](#3.1). For comprehensive coverage of executable file formats, see [Mach-O File Format](#3.2). For detailed boot chain analysis, see [Boot Process and Firmware](#3.3). For security mechanism implementations, see [iOS Security Mitigations](#3.4). For kernel extension analysis, see [Kernel Extensions and IOKit](#3.5).

## iOS System Architecture Overview

iOS is built upon the XNU hybrid kernel, which combines the Mach microkernel with the BSD subsystem. The system architecture can be understood as a layered stack where each layer provides specific abstractions and services to the layers above it.

### System Layer Diagram

```mermaid
graph TD
    subgraph "User Space"
        Apps["Applications<br/>SpringBoard, Settings, etc."]
        Frameworks["System Frameworks<br/>UIKit, Foundation, etc."]
        UserLibs["User Libraries<br/>libSystem, libobjc"]
    end
    
    subgraph "Kernel Space (XNU)"
        BSD["BSD Layer<br/>POSIX APIs, VFS, Networking"]
        Mach["Mach Microkernel<br/>Tasks, Threads, IPC, VM"]
        IOKit["IOKit Framework<br/>Device Drivers, Power Management"]
    end
    
    subgraph "Hardware Abstraction"
        BootChain["Boot Chain<br/>BootROM → iBoot → Kernel"]
        Hardware["Hardware Platform<br/>ARM64 SoC, Secure Enclave"]
    end
    
    Apps --> Frameworks
    Frameworks --> UserLibs
    UserLibs --> BSD
    BSD --> Mach
    IOKit --> Mach
    Mach --> BootChain
    BootChain --> Hardware
    
    subgraph "File Formats"
        MachO["Mach-O Binaries<br/>mach_header_64, load_command"]
        IMG4["Firmware Images<br/>IMG4, IM4P containers"]
        Dyld["Dynamic Linker<br/>dyld_shared_cache"]
    end
    
    Apps -.-> MachO
    UserLibs -.-> MachO
    BootChain -.-> IMG4
    UserLibs -.-> Dyld
```

Sources: [wiki/Mach_and_BSD.md:1-50](), [wiki/Mach-O.md:1-25]()

## Boot Chain Architecture

The iOS boot process follows a secure chain of trust, where each stage verifies the cryptographic signature of the next stage before transferring control. This ensures system integrity from hardware reset through kernel initialization.

### Boot Process Flow

```mermaid
graph LR
    BootROM["BootROM<br/>Hardware Root of Trust"]
    LLB["LLB<br/>Low Level Bootloader"]
    iBoot["iBoot<br/>boot_check_panic()<br/>Loading Address Relocation"]
    Kernel["XNU Kernel<br/>_start, mach_init()"]
    Launchd["launchd<br/>PID 1 User Process"]
    
    BootROM --> LLB
    LLB --> iBoot
    iBoot --> Kernel
    Kernel --> Launchd
    
    subgraph "Verification"
        V1["RSA Signature Check"]
        V2["Code Signing Verification"]
        V3["AMFI Policy Enforcement"]
    end
    
    BootROM -.-> V1
    iBoot -.-> V2
    Kernel -.-> V3
```

The iBoot bootloader performs critical system initialization including memory setup, loading address relocation, and kernel verification before transferring control to XNU.

Sources: [wiki/iBoot-RE.md:8-60](), [wiki/iBoot-RE.md:69-143]()

## XNU Kernel Architecture

XNU (X is Not Unix) is a hybrid kernel that combines the Mach microkernel with BSD subsystem components. The kernel provides fundamental abstractions for process management, memory management, and inter-process communication.

### Kernel Component Relationships

```mermaid
graph TB
    subgraph "BSD Subsystem"
        VFS["Virtual File System<br/>vnode operations"]
        ProcMgmt["Process Management<br/>struct proc, fork()"]
        Network["Networking Stack<br/>socket(), TCP/IP"]
        POSIX["POSIX APIs<br/>syscall interface"]
    end
    
    subgraph "Mach Microkernel"
        TaskMgmt["Task Management<br/>struct task, thread_t"]
        IPC["Inter-Process Communication<br/>mach_msg(), mach_port_t"]
        VM["Virtual Memory<br/>vm_map_t, pmap"]
        Sched["Scheduler<br/>thread scheduling"]
    end
    
    subgraph "IOKit Framework"
        IOService["IOService Objects<br/>device tree registration"]
        IODrivers["Device Drivers<br/>interrupt handling"]
        PowerMgmt["Power Management<br/>sleep/wake coordination"]
    end
    
    POSIX --> TaskMgmt
    ProcMgmt --> TaskMgmt
    VFS --> VM
    Network --> IPC
    IOService --> TaskMgmt
    IODrivers --> IOService
    PowerMgmt --> IOService
```

Sources: [wiki/Mach_and_BSD.md:27-67](), [wiki/Mach_and_BSD.md:68-210]()

## Mach-O File Format Structure

Mach-O (Mach Object) files are the native executable format for XNU-based systems. These files contain executable code, dynamic libraries, and kernel extensions with specific header structures that describe memory layout and loading requirements.

### Mach-O File Layout

```mermaid
graph TD
    subgraph "Mach-O File Structure"
        Header["mach_header_64<br/>magic: MH_MAGIC_64<br/>cputype, filetype, ncmds"]
        LoadCmds["Load Commands<br/>LC_SEGMENT_64<br/>LC_LOAD_DYLIB<br/>LC_MAIN"]
        Segments["Segment Data<br/>__TEXT, __DATA<br/>__LINKEDIT"]
    end
    
    subgraph "Universal Binary"
        FatHeader["fat_header<br/>magic: FAT_MAGIC<br/>nfat_arch"]
        FatArch["fat_arch structures<br/>cputype, offset, size"]
        MachO1["Mach-O (arm64)"]
        MachO2["Mach-O (x86_64)"]
    end
    
    Header --> LoadCmds
    LoadCmds --> Segments
    
    FatHeader --> FatArch
    FatArch --> MachO1
    FatArch --> MachO2
    MachO1 --> Header
    MachO2 --> Header
```

The `struct mach_header_64` contains critical metadata including the magic number (`MH_MAGIC_64`), CPU architecture, file type, and the count of load commands that follow.

Sources: [wiki/Mach-O.md:99-122](), [wiki/Mach-O.md:144-188](), [wiki/Mach-O.md:25-58]()

## Inter-Process Communication

Mach IPC forms the foundation for communication between system components. The message-passing system uses ports and messages with specific data structures for reliable communication.

### IPC Message Structure

```mermaid
graph LR
    subgraph "Mach Message"
        Header["mach_msg_header_t<br/>msgh_size<br/>msgh_remote_port<br/>msgh_local_port<br/>msgh_id"]
        Body["mach_msg_body_t<br/>descriptor count"]
        Descriptors["Descriptors<br/>MACH_MSG_OOL_DESCRIPTOR<br/>MACH_MSG_PORT_DESCRIPTOR"]
        Trailer["mach_msg_trailer_t<br/>kernel-added metadata"]
    end
    
    subgraph "Port Rights"
        SendRight["MACH_PORT_RIGHT_SEND<br/>message sending"]
        ReceiveRight["MACH_PORT_RIGHT_RECEIVE<br/>message receiving"]
        SendOnce["MACH_PORT_RIGHT_SEND_ONCE<br/>single message"]
    end
    
    Header --> Body
    Body --> Descriptors
    Descriptors --> Trailer
    
    Header -.-> SendRight
    Header -.-> ReceiveRight
    Header -.-> SendOnce
```

The `mach_msg()` function provides the primary interface for sending and receiving messages between processes using the port-based communication model.

Sources: [wiki/Mach_and_BSD.md:71-183](), [wiki/Mach_and_BSD.md:184-210]()

## System Call Interface

iOS provides both Mach system calls and BSD system calls, with the BSD layer typically providing higher-level POSIX-compatible interfaces that internally utilize Mach primitives.

| Interface Type | Primary Functions | Data Structures |
|---------------|------------------|-----------------|
| Mach System Calls | `mach_msg()`, `task_for_pid()`, `vm_allocate()` | `mach_port_t`, `task_t`, `thread_t` |
| BSD System Calls | `open()`, `read()`, `fork()`, `execve()` | `struct proc`, `struct vnode` |
| IOKit Interface | `IOServiceOpen()`, `IOConnectCallMethod()` | `io_service_t`, `io_connect_t` |

## Dynamic Linking and Loading

The dynamic linker (`dyld`) manages the loading and linking of Mach-O executables and their dependent libraries at runtime. The dyld shared cache optimizes system library loading by pre-linking common libraries.

```mermaid
graph TB
    subgraph "Dynamic Linking Process"
        Executable["Main Executable<br/>LC_LOAD_DYLIB commands"]
        Dyld["dyld<br/>image loading and binding"]
        SharedCache["dyld_shared_cache<br/>pre-linked system libraries"]
        Libraries["Individual Libraries<br/>.dylib files"]
    end
    
    subgraph "Symbol Resolution"
        LazyBinding["Lazy Symbol Binding<br/>stub_helper routines"]
        EagerBinding["Eager Symbol Binding<br/>BIND_OPCODE_* opcodes"]
        Rebasing["Address Rebasing<br/>REBASE_OPCODE_* opcodes"]
    end
    
    Executable --> Dyld
    Dyld --> SharedCache
    Dyld --> Libraries
    Dyld --> LazyBinding
    Dyld --> EagerBinding
    Dyld --> Rebasing
```

Sources: [wiki/Mach-O.md:170-174](), [wiki/Mach-O.md:213-224]()

## Security Architecture Integration

iOS security mechanisms are integrated throughout the system stack, from hardware-based protections through kernel-level enforcement to userspace policy validation.

The Address Space Layout Randomization (ASLR) is controlled by the `MH_PIE` flag (value `0x200000`) in the Mach-O header, while code signing enforcement is handled by the Apple Mobile File Integrity (AMFI) kernel extension working in conjunction with the `__RESTRICT`/`__restrict` segments in Mach-O files.

Sources: [wiki/Mach-O.md:175-186]()

This architectural overview provides the foundation for understanding the detailed implementation of each subsystem covered in the following sections. Each component interoperates through well-defined interfaces and data structures that enable both normal system operation and reverse engineering analysis.

---

