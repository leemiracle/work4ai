<!-- source: DeepWiki mcp.deepwiki.com · repo winsiderss/systeminformer · page 2 Architecture · fetched 2026-11-16 -->

# Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [SystemInformer/SystemInformer.def](SystemInformer/SystemInformer.def)
- [SystemInformer/actions.c](SystemInformer/actions.c)
- [SystemInformer/runas.c](SystemInformer/runas.c)
- [phlib/basesup.c](phlib/basesup.c)
- [phlib/include/phbasesup.h](phlib/include/phbasesup.h)
- [phlib/include/phnative.h](phlib/include/phnative.h)
- [phlib/include/phnativeinl.h](phlib/include/phnativeinl.h)
- [phlib/include/phsup.h](phlib/include/phsup.h)
- [phlib/include/phutil.h](phlib/include/phutil.h)
- [phlib/native.c](phlib/native.c)
- [phlib/util.c](phlib/util.c)
- [phnt/include/ntbcd.h](phnt/include/ntbcd.h)
- [phnt/include/ntdbg.h](phnt/include/ntdbg.h)
- [phnt/include/ntexapi.h](phnt/include/ntexapi.h)
- [phnt/include/ntioapi.h](phnt/include/ntioapi.h)
- [phnt/include/ntkeapi.h](phnt/include/ntkeapi.h)
- [phnt/include/ntldr.h](phnt/include/ntldr.h)
- [phnt/include/ntlpcapi.h](phnt/include/ntlpcapi.h)
- [phnt/include/ntmisc.h](phnt/include/ntmisc.h)
- [phnt/include/ntmmapi.h](phnt/include/ntmmapi.h)
- [phnt/include/ntobapi.h](phnt/include/ntobapi.h)
- [phnt/include/ntpebteb.h](phnt/include/ntpebteb.h)
- [phnt/include/ntpoapi.h](phnt/include/ntpoapi.h)
- [phnt/include/ntpsapi.h](phnt/include/ntpsapi.h)
- [phnt/include/ntregapi.h](phnt/include/ntregapi.h)
- [phnt/include/ntrtl.h](phnt/include/ntrtl.h)
- [phnt/include/ntsam.h](phnt/include/ntsam.h)
- [phnt/include/ntseapi.h](phnt/include/ntseapi.h)
- [phnt/include/nttmapi.h](phnt/include/nttmapi.h)
- [phnt/include/ntuser.h](phnt/include/ntuser.h)
- [phnt/include/ntwmi.h](phnt/include/ntwmi.h)
- [phnt/include/ntwow64.h](phnt/include/ntwow64.h)
- [phnt/include/ntxcapi.h](phnt/include/ntxcapi.h)
- [phnt/include/ntzwapi.h](phnt/include/ntzwapi.h)
- [phnt/include/phnt_ntdef.h](phnt/include/phnt_ntdef.h)

</details>



This document provides a high-level overview of the overall system architecture of System Informer. It explains how the major components—such as the kernel, native API wrappers, core library (`phlib`), the main application, plugins, and kernel driver—are organized into layers and how they interact. This page introduces the architecture’s main building blocks and inter-layer communication patterns, linking to child pages for detailed technical information.

For an in-depth exploration of specific architectural aspects, please refer to the following child pages:  
- [Layered Architecture](#2.1) — Detailed layer-by-layer design including kernel interfaces, phlib wrappers, application, and plugins  
- [NT API Integration](#2.2) — Integration with native NT APIs, phnt header usage, and wrapper strategies  
- [Security and Privilege Escalation](#2.3) — Management of security descriptors, privilege escalation, and the PhSvc service  

---

## System Overview

System Informer employs a **layered design** that organizes functionality into progressively higher abstraction levels, building on each other. The core layers include:

- **NT Kernel (Layer 1)**: The Windows kernel provides the essential system services, object manager, and security primitives.
- **User-Mode Native APIs and Runtime (Layer 2)**: Native APIs (e.g., `ntdll.dll`) accessible via system calls, along with Win32 API wrappers.
- **phnt Header Collection (Layer 3)**: Header files defining native API types, structures, and constants, enabling version-independent access to NT APIs.
- **phlib Core Library (Layer 4)**: The main user-mode library implementing object management, threading, native API wrappers, utilities, and GUI helpers.
- **System Informer Application, Plugins, and Tools (Layer 5)**: The main executable, auxiliary tools, UI, and plugins that provide monitoring, extensions, and user features.
- **Optional Kernel Driver (Layer 0)**: A signed kernel-mode driver providing privileged access to system internals and filtering capabilities.

### Layered Architecture Diagram

```mermaid
graph TB
    subgraph "Layer 5: Application/UI and Plugins"
        SystemInformerExe["SystemInformer.exe<br/>SystemInformer/main.c"]
        Plugins["Plugins<br/>ExtendedTools, Updater, ToolStatus, etc."]
        Tools["Auxiliary tools<br/>PE Viewer, simcp MCP broker, Build Tools"]
    end

    subgraph "Layer 4: phlib Core Library"
        NativeWrappers["phlib/native.c<br/>PhOpenProcess, PhGetObjectSecurity, etc."]
        Utilities["phlib/util.c<br/>UI helpers, string utilities, DPI and window management"]
        BaseSupport["phlib/basesup.c<br/>Memory, threading, object system"]
    end

    subgraph "Layer 3: NT Native API Headers (phnt)"
        NtApis["phnt/include/*.h<br/>NT API constants, types, and declarations"]
    end

    subgraph "Layer 2: Native APIs and Win32 Runtime"
        Ntdll["ntdll.dll<br/>Native system calls"]
        Kernel32["kernel32.dll<br/>Win32 API wrappers"]
    end

    subgraph "Layer 1: Windows NT Kernel"
        NtKernel["ntoskrnl.exe<br/>Kernel Executive, Object Manager, Security"]
    end

    subgraph "Layer 0: Kernel Driver (optional)"
        KsiDriver["KSystemInformer.sys<br/>Kernel driver for privileged monitoring and control"]
    end

    SystemInformerExe --> NativeWrappers
    SystemInformerExe --> Utilities
    SystemInformerExe --> Plugins
    SystemInformerExe --> Tools

    NativeWrappers --> BaseSupport
    Utilities --> BaseSupport

    NativeWrappers --> NtApis
    BaseSupport --> NtApis

    NtApis --> Ntdll
    Kernel32 --> NtKernel
    Ntdll --> NtKernel

    SystemInformerExe -.->|"Optional IPC communication"| KsiDriver
    KsiDriver --> NtKernel
```

**Sources:** [phlib/native.c:1-229](), [phlib/util.c:1-228](), [phlib/basesup.c:1-193](), [phlib/include/phnative.h:1-255](), [phlib/include/phutil.h:1-327](), [SystemInformer/main.c:50-208]()

---

## Core Architectural Components

### Application Entry Points and Initialization Flow

- The main executable `SystemInformer.exe` initializes the core `phlib` runtime, sets up GUI subsystems, optionally loads the kernel driver, and then loads plugins.
- Initialization occurs in stages: base support (memory, threading, objects), native API wrappers, GUI support, kernel driver initialization (if present), plugin loading, and main window creation.
- The kernel driver interaction is optional and enables enhanced system monitoring features inaccessible from user mode alone.
- Plugins extend functionality by registering callbacks and UI elements loaded after the core initialization.

#### Initialization Sequence Diagram

```mermaid
graph TB
    Start["wWinMain (SystemInformer/main.c:50)"]
    InitPhLib["PhBaseInitialization (phlib/basesup.c:134-166)"]
    InitGui["PhGuiSupportInitialization (phlib/guisup.c)"]
    InitKsi["PhInitializeKsi (SystemInformer/main.c:100)"]
    LoadPlugins["PhLoadPlugins (SystemInformer/main.c:127)"]
    InitMainWnd["PhMainWndInitialization (SystemInformer/main.c:187)"]
    RunLoop["PhMainMessageLoop (SystemInformer/main.c:218)"]

    Start --> InitPhLib
    InitPhLib --> InitGui
    InitGui --> InitKsi
    InitKsi --> LoadPlugins
    LoadPlugins --> InitMainWnd
    InitMainWnd --> RunLoop
```

**Sources:** [SystemInformer/main.c:50-208](), [phlib/basesup.c:134-166]()

---

## Layer Communication and Integration Patterns

### 1. NT API Wrapper Pattern

- `phlib/native.c` contains wrappers for NT Native API calls that encapsulate lower-level `Nt*` system calls. Examples include `PhOpenProcess`, `PhGetObjectSecurity`, and `PhSetObjectSecurity`.
- These wrappers provide stable, version-independent function signatures, manage error handling, and abstract access rights details.
- This reduces direct dependency on raw NT APIs, which may change between Windows versions.

```mermaid
graph LR
    Application["Application/Plugins"]
    PhlibNative["phlib/native.c<br/>PhOpenProcess(), PhGetObjectSecurity(), etc."]
    Ntdll["ntdll.dll<br/>NtOpenProcess(), NtQuerySecurityObject(), etc."]
    Kernel["Windows Kernel"]

    Application --> PhlibNative
    PhlibNative --> Ntdll
    Ntdll --> Kernel
```

**Sources:** [phlib/native.c:122-208](), [phlib/include/phnative.h:120-180]()

### 2. Provider-Consumer Data Flow Pattern

- Providers asynchronously collect system data (processes, threads, modules, network) at the core library or app layer.
- The UI subscribes to these providers to receive updates, ensuring responsive and live system state display.
- This pattern decouples data collection and UI presentation.

**Sources:** [SystemInformer/main.c:218-250]()

### 3. Object Model with Reference Counting

- Core data elements use reference-counted types managed by `phlib`.
- This includes strings, dynamic arrays (lists), pointer lists, and hashtables.
- Object types are created during initialization in `phlib/basesup.c`, and all memory is allocated on a central heap to simplify management and leak tracking.

```mermaid
graph LR
    CreateObjTypes["PhCreateObjectType (phlib/basesup.c:140-168)"]
    StringType["PhStringType"]
    ListType["PhListType"]
    PtrListType["PhPointerListType"]
    HashtableType["PhHashtableType"]

    CreateObjTypes --> StringType
    CreateObjTypes --> ListType
    CreateObjTypes --> PtrListType
    CreateObjTypes --> HashtableType
```

**Sources:** [phlib/basesup.c:134-168](), [phlib/include/phbasesup.h:15-50]()

---

## Key Data Structures and Concepts

| Component           | Purpose                                   | Source                             |
|---------------------|-------------------------------------------|----------------------------------|
| `PH_STRING`         | Reference-counted Unicode strings         | [phlib/basesup.c:98]()            |
| `PH_LIST`           | Resizable pointer arrays                   | [phlib/basesup.c:100-104]()       |
| `PH_HASHTABLE`      | Hashtable implementation with power-of-two buckets | [phlib/basesup.c:104]()      |
| `PH_RECTANGLE`      | UI geometry rectangle abstraction         | [phlib/include/phutil.h:56-74]() |
| NT API Structures    | E.g., `PROCESS_BASIC_INFORMATION`         | [phnt/include/ntpsapi.h:1-150]()  |

---

## Kernel Driver Architecture and Interaction

- The optional kernel-mode driver (`KSystemInformer.sys`) extends the system with privileged capabilities, including process and thread context tracking, event informing, and security enforcement.
- It interacts with the Windows kernel subsystems to inspect and filter sensitive data inaccessible to user-mode code.
- User-mode components communicate with the driver through IPC channels following the `kphcomms` protocol.
- The driver uses dynamic data structures and offset translation for compatibility across Windows versions.

```mermaid
graph LR
    UserApp["User-mode Application (SystemInformer.exe)"]
    IPC["IPC channels (kphcomms)"]
    KsiDriver["Kernel Driver (KSystemInformer.sys)"]
    NtKernel["Windows NT Kernel"]

    UserApp --> IPC --> KsiDriver --> NtKernel
```

**Sources:** [SystemInformer/main.c:97-101](), [phlib/native.c:15]()

---

## Inter-Layer Communication Examples

### Security Descriptor Management

- Functions such as `PhGetObjectSecurity` and `PhSetObjectSecurity` in `phlib/native.c` wrap native calls like `NtQuerySecurityObject` and `NtSetSecurityObject` to fetch and modify security descriptors.
- ACL merging functions like `PhMergeSystemAcls` handle the combination of SACLs for access control and auditing.
- These security abstractions play a crucial role in privilege management and object protection.

```mermaid
graph TB
    AppUI["Application UI"]
    GetSecurity["PhGetObjectSecurity (phlib/native.c:137-187)"]
    NtQuerySecObj["NtQuerySecurityObject (ntdll)"]
    MergeAcls["PhMergeSystemAcls (phlib/native.c)"]
    SetSecurity["PhSetObjectSecurity (phlib/native.c:197-208)"]

    AppUI --> GetSecurity --> NtQuerySecObj
    AppUI --> MergeAcls
    AppUI --> SetSecurity
```

**Sources:** [phlib/native.c:137-208]()

### GUI Utility Layer

- `phlib/util.c` provides window and rectangle management functions to ensure consistent UI element positioning.
- Functions like `PhCenterWindow`, `PhAdjustRectangleToBounds`, and `PhMoveWindowToMonitor` encapsulate complex Win32 APIs for use across the application and plugins.

```mermaid
graph LR
    AdjustRect["PhAdjustRectangleToBounds (phlib/util.c:61-79)"]
    CenterRect["PhCenterRectangle (phlib/util.c:82-95)"]
    CenterWindow["PhCenterWindow (phlib/util.c:136-193)"]
    MoveWindow["PhMoveWindowToMonitor (phlib/util.c:196-228)"]

    AdjustRect --> CenterRect --> CenterWindow --> MoveWindow
```

**Sources:** [phlib/util.c:61-228](), [phlib/include/phutil.h:56-185]()

---

## Thread and Memory Architecture

### Thread Management

- `phlib` offers thread APIs for creation and management: `PhCreateThread`, `PhCreateUserThread`, and a base thread start routine `PhpBaseThreadStart`.
- Threads created this way include initialization of debug information and COM in user mode.
- Base thread context and thread debugging are managed internally by `phlib`.

| Function           | Description                                 | Source                          |
|--------------------|---------------------------------------------|--------------------------------|
| `PhCreateUserThread` | Creates threads with security context and handle | [phlib/include/phbasesup.h:50-62]()  |
| `PhCreateThread`      | Simplified user thread start wrapper     | [phlib/include/phbasesup.h:67-71]()  |
| `PhpBaseThreadStart`  | Internal thread entry with initialization | [phlib/basesup.c:180-193]()            |

**Sources:** [phlib/basesup.c:180-193](), [phlib/include/phbasesup.h:47-96]()

### Memory Management

- Memory allocation is centralized in `phlib` and uses functions like `PhAllocate` (wrapping `RtlAllocateHeap`) and `PhAllocatePage` (wrapping `NtAllocateVirtualMemory`).
- Reference counting ensures safe memory and object lifetimes across threads and modules.

**Sources:** [phlib/basesup.c:13-50](), [phlib/include/phbasesup.h:228-350]()

---

## Plugin Integration

- Plugins extend System Informer with additional monitoring, UI, and control features.
- The main application loads plugins dynamically during startup after core initialization.
- Plugins register callbacks, add menu and tree elements, and interact with the application through defined interfaces.

```mermaid
graph TB
    LoadPlugins["PhLoadPlugins (SystemInformer/main.c:127)"]
    EnumeratePlugins["PhEnumeratePlugins"]
    GetCallbacks["PhGetPluginCallback"]

    LoadPlugins --> EnumeratePlugins --> GetCallbacks
```

**Sources:** [SystemInformer/main.c:120-130](), [SystemInformer/SystemInformer.def:212-232]()

---

## Summary

The System Informer architecture organizes system monitoring and control functionality through a clear layered approach:

- **Abstraction and Modularity:** Layers isolate kernel, native API access, core utilities, application logic, and plugins.
- **Stability:** Use of `phnt` headers and wrappers mitigates Windows-native API volatility.
- **Security:** Integrated security descriptor and privilege management support safe privilege elevation and object protection.
- **Extensibility:** Plugin architecture allows flexible feature enhancements.
- **Performance and Safety:** Threading, memory pooling, and reference counting ensure robust operation.
- **Kernel Integration:** Optional kernel driver extends capabilities with privileged monitoring features.

For detailed implementation of each architectural aspect, please see the child pages:

- [Layered Architecture](#2.1)  
- [NT API Integration](#2.2)  
- [Security and Privilege Escalation](#2.3)  

---

**Sources:**  
[phlib/native.c:1-228](), [phlib/util.c:1-228](), [phlib/basesup.c:1-193](), [phlib/include/phnative.h:1-255](), [phlib/include/phutil.h:1-327](), [SystemInformer/main.c:50-208](), [SystemInformer/SystemInformer.def:200-235]()

---

