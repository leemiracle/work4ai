<!-- source: DeepWiki mcp.deepwiki.com · repo cheat-engine/cheat-engine · page 6 Advanced Features · fetched 2026-11-16 -->

# Advanced Features

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Cheat Engine/NewKernelHandler.pas](Cheat Engine/NewKernelHandler.pas)
- [Cheat Engine/ceserver/.cproject](Cheat Engine/ceserver/.cproject)
- [Cheat Engine/ceserver/.project](Cheat Engine/ceserver/.project)
- [Cheat Engine/ceserver/Debug-linux/makefile](Cheat Engine/ceserver/Debug-linux/makefile)
- [Cheat Engine/ceserver/Debug-linux/sources.mk](Cheat Engine/ceserver/Debug-linux/sources.mk)
- [Cheat Engine/ceserver/Debug-linux/subdir.mk](Cheat Engine/ceserver/Debug-linux/subdir.mk)
- [Cheat Engine/ceserver/Release-android/makefile](Cheat Engine/ceserver/Release-android/makefile)
- [Cheat Engine/ceserver/Release-android/subdir.mk](Cheat Engine/ceserver/Release-android/subdir.mk)
- [Cheat Engine/ceserver/api.c](Cheat Engine/ceserver/api.c)
- [Cheat Engine/ceserver/api.h](Cheat Engine/ceserver/api.h)
- [Cheat Engine/ceserver/ceserver.c](Cheat Engine/ceserver/ceserver.c)
- [Cheat Engine/ceserver/ceserver.h](Cheat Engine/ceserver/ceserver.h)
- [Cheat Engine/ceserver/ceservertest.c](Cheat Engine/ceserver/ceservertest.c)
- [Cheat Engine/ceserver/context.c](Cheat Engine/ceserver/context.c)
- [Cheat Engine/ceserver/context.h](Cheat Engine/ceserver/context.h)
- [Cheat Engine/ceserver/extensionloader.c](Cheat Engine/ceserver/extensionloader.c)
- [Cheat Engine/ceserver/symbols.c](Cheat Engine/ceserver/symbols.c)
- [Cheat Engine/ceserver/symbols.h](Cheat Engine/ceserver/symbols.h)
- [Cheat Engine/dbk32/DBK32functions.pas](Cheat Engine/dbk32/DBK32functions.pas)
- [Cheat Engine/dbk32/vmxfunctions.pas](Cheat Engine/dbk32/vmxfunctions.pas)
- [Cheat Engine/frmUltimap2Unit.lfm](Cheat Engine/frmUltimap2Unit.lfm)
- [Cheat Engine/frmUltimap2Unit.pas](Cheat Engine/frmUltimap2Unit.pas)
- [Cheat Engine/libipt.pas](Cheat Engine/libipt.pas)
- [DBKKernel/DBKDrvr.h](DBKKernel/DBKDrvr.h)
- [DBKKernel/IOPLDispatcher.c](DBKKernel/IOPLDispatcher.c)
- [DBKKernel/IOPLDispatcher.h](DBKKernel/IOPLDispatcher.h)
- [DBKKernel/ultimap2.c](DBKKernel/ultimap2.c)
- [DBKKernel/ultimap2.h](DBKKernel/ultimap2.h)
- [dbvm/Makefile](dbvm/Makefile)
- [dbvm/vmm/common.c](dbvm/vmm/common.c)
- [dbvm/vmm/common.h](dbvm/vmm/common.h)
- [dbvm/vmm/epthandler.c](dbvm/vmm/epthandler.c)
- [dbvm/vmm/epthandler.h](dbvm/vmm/epthandler.h)
- [dbvm/vmm/eptstructs.h](dbvm/vmm/eptstructs.h)
- [dbvm/vmm/main.c](dbvm/vmm/main.c)
- [dbvm/vmm/main.h](dbvm/vmm/main.h)
- [dbvm/vmm/mm.c](dbvm/vmm/mm.c)
- [dbvm/vmm/mm.h](dbvm/vmm/mm.h)
- [dbvm/vmm/vmcall.c](dbvm/vmm/vmcall.c)
- [dbvm/vmm/vmcall.h](dbvm/vmm/vmcall.h)
- [dbvm/vmm/vmcallstructs.h](dbvm/vmm/vmcallstructs.h)
- [dbvm/vmm/vmeventhandler.c](dbvm/vmm/vmeventhandler.c)
- [dbvm/vmm/vmeventhandler.h](dbvm/vmm/vmeventhandler.h)
- [dbvm/vmm/vmeventhandler_amd.c](dbvm/vmm/vmeventhandler_amd.c)
- [dbvm/vmm/vmma.asm](dbvm/vmm/vmma.asm)
- [dbvm/vmm/vmmhelper.c](dbvm/vmm/vmmhelper.c)
- [dbvm/vmm/vmmhelper.h](dbvm/vmm/vmmhelper.h)
- [dbvm/vmm/vmxcontrolstructures.h](dbvm/vmm/vmxcontrolstructures.h)
- [dbvm/vmm/vmxsetup.c](dbvm/vmm/vmxsetup.c)
- [dbvm/vmm/vmxsetup.h](dbvm/vmm/vmxsetup.h)

</details>



This page documents the advanced platform-specific features of Cheat Engine that provide low-level system access and remote debugging capabilities. These features extend beyond basic memory scanning and modification to include hypervisor-based debugging, kernel-level access, and cross-platform remote debugging.

For basic memory manipulation and scanning features, see [Memory System](#2). For scripting and automation capabilities, see [Scripting System](#5).

## Remote Debugging Protocol

Cheat Engine provides cross-platform debugging capabilities through `ceserver`, a lightweight debugging server that runs on target systems. This enables debugging applications on Linux, Android, and other platforms from a Windows Cheat Engine client.

### CEServer Architecture

```mermaid
graph TB
    subgraph "Target System"
        CS["ceserver Process"]
        TP["Target Process"]
        PT["ptrace API"]
        
        CS --> PT
        PT --> TP
    end
    
    subgraph "Client System"
        CE["Cheat Engine"]
        NET["Network Interface"]
    end
    
    CE --> NET
    NET --> |"TCP/Socket"| CS
```

**CEServer Protocol Components**

The `ceserver` implements a command-based protocol for remote process manipulation:

| Component | Purpose | Key Functions |
|-----------|---------|---------------|
| Command Dispatcher | Handles client requests | `DispatchCommand()` |
| Memory Interface | Remote memory access | `CMD_READPROCESSMEMORY`, `CMD_WRITEPROCESSMEMORY` |
| Debug Interface | Remote debugging | `CMD_WAITFORDEBUGEVENT`, `CMD_SETBREAKPOINT` |
| Process Enumeration | Target discovery | `CMD_CREATETOOLHELP32SNAPSHOT` |

The protocol uses structured commands defined in [Cheat Engine/ceserver/ceserver.h:15-50]() with implementations in [Cheat Engine/ceserver/ceserver.c:213-1400]().

### Platform Abstraction Layer

CEServer abstracts platform differences through the API layer in [Cheat Engine/ceserver/api.c:1-2000](). Key abstractions include:

- **Memory Access**: `ReadProcessMemory()` and `WriteProcessMemory()` using `process_vm_readv`/`process_vm_writev` or `ptrace`
- **Debug Events**: Platform-specific debug event handling via `ptrace` on Linux
- **Process Control**: Thread suspension/resumption and context manipulation

Sources: [Cheat Engine/ceserver/api.c](), [Cheat Engine/ceserver/ceserver.c](), [Cheat Engine/ceserver/ceserver.h]()

## DBVM Hypervisor System

DBVM (Debug Virtual Machine) is a hypervisor-based debugging system that provides the deepest level of system access by running beneath the operating system. It supports both Intel VT-x and AMD SVM virtualization technologies.

### DBVM Architecture

```mermaid
graph TB
    subgraph "Ring 3 - User Mode"
        CE["Cheat Engine"]
        TA["Target Application"]
    end
    
    subgraph "Ring 0 - Kernel Mode"
        OS["Operating System"]
        DBK["DBK32 Driver"]
    end
    
    subgraph "Ring -1 - Hypervisor"
        DBVM["DBVM Hypervisor"]
        VMM["vmm_entry()"]
        EPT["EPT Handler"]
        VMCALL["VMCALL Interface"]
    end
    
    subgraph "Hardware"
        CPU["CPU with VT-x/SVM"]
        MEM["Physical Memory"]
    end
    
    CE --> DBK
    DBK --> VMCALL
    VMCALL --> DBVM
    DBVM --> VMM
    VMM --> EPT
    DBVM --> CPU
    EPT --> MEM
    
    TA --> OS
    OS --> CPU
```

**DBVM Core Components**

| Component | Location | Purpose |
|-----------|----------|---------|
| VM Entry Point | `vmm_entry()` in [dbvm/vmm/main.c:200-400]() | Hypervisor initialization |
| Event Handler | `vmeventhandler.c` | VM exit event processing |
| EPT Handler | `epthandler.c` | Extended Page Table management |
| VMCALL Interface | `vmcall.c` | Host-hypervisor communication |

### EPT-Based Memory Cloaking

DBVM provides advanced memory cloaking through Extended Page Tables (EPT) or Nested Page Tables (NPT):

```mermaid
graph LR
    subgraph "Guest View"
        GVA["Guest Virtual Address"]
        GPA["Guest Physical Address"]
    end
    
    subgraph "Host Control"
        HPA1["Host Physical Page 1<br/>(Original)"]
        HPA2["Host Physical Page 2<br/>(Modified)"]
        EPT["EPT/NPT Translation"]
    end
    
    GVA --> GPA
    GPA --> EPT
    EPT --> |"Read/Write"| HPA1
    EPT --> |"Execute"| HPA2
```

The EPT handler in [dbvm/vmm/epthandler.c:250-600]() implements memory cloaking by providing different physical pages for read/write versus execute access, enabling transparent code modification.

### VMCALL Operations

DBVM exposes functionality through VMCALL instructions with specific operation codes:

| VMCALL | Purpose | Implementation |
|--------|---------|----------------|
| `VMCALL_READPHYSICALMEMORY` | Direct physical memory access | [dbvm/vmm/vmcall.c:300-400]() |
| `VMCALL_CLOAK_ACTIVATE` | Enable memory cloaking | [dbvm/vmm/epthandler.c:800-900]() |
| `VMCALL_WATCH_WRITES` | Monitor memory writes | [dbvm/vmm/epthandler.c:1000-1100]() |
| `VMCALL_ULTIMAP_PAUSE` | Control execution tracing | [dbvm/vmm/vmcall.c:500-600]() |

Sources: [dbvm/vmm/main.c](), [dbvm/vmm/vmeventhandler.c](), [dbvm/vmm/epthandler.c](), [dbvm/vmm/vmcall.c]()

## Kernel Driver Interface

The DBK32 kernel driver provides Windows kernel-level access for operations requiring elevated privileges. It implements a comprehensive IOCTL interface for kernel operations.

### Driver Architecture

```mermaid
graph TB
    subgraph "User Mode"
        CE["Cheat Engine"]
        DBK32DLL["DBK32functions.pas"]
    end
    
    subgraph "Kernel Mode"
        DBK32SYS["DBK32.sys Driver"]
        IOPL["IOPLDispatcher.c"]
        DEEP["deepkernel.h"]
    end
    
    subgraph "Hardware/DBVM"
        VMX["VMX Operations"]
        PHYS["Physical Memory"]
    end
    
    CE --> DBK32DLL
    DBK32DLL --> |"DeviceIoControl()"| DBK32SYS
    DBK32SYS --> IOPL
    IOPL --> DEEP
    DEEP --> VMX
    DEEP --> PHYS
```

### IOCTL Command Categories

The driver implements over 50 IOCTL commands organized into functional categories:

| Category | IOCTL Examples | Purpose |
|----------|----------------|---------|
| Memory Operations | `IOCTL_CE_READMEMORY`, `IOCTL_CE_WRITEMEMORY` | Kernel memory access |
| Process Control | `IOCTL_CE_OPENPROCESS`, `IOCTL_CE_SUSPENDTHREAD` | Process manipulation |
| Debug Operations | `IOCTL_CE_DEBUGPROCESS`, `IOCTL_CE_SETBREAKPOINT` | Kernel debugging |
| DBVM Interface | `IOCTL_CE_LAUNCHDBVM`, `IOCTL_CE_VMXCONFIG` | Hypervisor control |
| Hardware Access | `IOCTL_CE_READMSR`, `IOCTL_CE_WRITEMSR` | MSR operations |

The complete IOCTL definitions are in [Cheat Engine/dbk32/DBK32functions.pas:34-120]() with implementations in [DBKKernel/IOPLDispatcher.c:200-2000]().

### Ultimap2 Integration

The kernel driver provides advanced code tracing through Ultimap2, which leverages Intel Processor Trace (IPT):

```mermaid
graph LR
    subgraph "Intel PT Hardware"
        PT["Processor Trace"]
        RTIT["RTIT Packets"]
    end
    
    subgraph "Kernel Driver"
        UM2["ultimap2.c"]
        DPC["DPC Handler"]
    end
    
    subgraph "User Mode"
        GUI["frmUltimap2Unit"]
        DECODER["Intel PT Decoder"]
    end
    
    PT --> RTIT
    RTIT --> UM2
    UM2 --> DPC
    DPC --> GUI
    GUI --> DECODER
```

Sources: [Cheat Engine/dbk32/DBK32functions.pas](), [DBKKernel/IOPLDispatcher.c](), [DBKKernel/ultimap2.c]()

## System Integration Overview

The following diagram shows how all advanced features integrate within the complete Cheat Engine architecture:

```mermaid
graph TB
    subgraph "User Interface"
        MAIN["TMainForm"]
        ULT2["frmUltimap2"]
    end
    
    subgraph "Core Engine"
        DBK32["DBK32functions"]
        VMX["vmxfunctions"]
        KERNEL["NewKernelHandler"]
    end
    
    subgraph "Local System Access"
        DRIVER["DBK32.sys"]
        DBVM_LOCAL["DBVM Hypervisor"]
    end
    
    subgraph "Remote System Access"
        CESERVER["ceserver"]
        TARGET["Target Process"]
    end
    
    MAIN --> DBK32
    MAIN --> CESERVER
    ULT2 --> DBK32
    
    DBK32 --> VMX
    DBK32 --> KERNEL
    VMX --> DRIVER
    DRIVER --> DBVM_LOCAL
    
    CESERVER --> TARGET
    
    style DBVM_LOCAL fill:#f9f9f9
    style CESERVER fill:#f9f9f9
    style DRIVER fill:#f9f9f9
```

**Integration Points**

1. **Local Advanced Access**: `DBK32functions.pas` provides the primary interface to kernel driver and DBVM functionality
2. **Remote Access**: Network communication through `ceserver` enables cross-platform debugging
3. **Hardware Interface**: Direct hardware access through DBVM hypervisor for maximum control
4. **Unified API**: `NewKernelHandler.pas` abstracts platform differences for consistent access patterns

Sources: [Cheat Engine/dbk32/vmxfunctions.pas](), [Cheat Engine/NewKernelHandler.pas](), [Cheat Engine/frmUltimap2Unit.pas](), [dbvm/vmm/vmxsetup.c]()

---

