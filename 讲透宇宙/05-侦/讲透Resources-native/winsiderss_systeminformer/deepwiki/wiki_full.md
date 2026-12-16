# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitattributes](.gitattributes)
- [KSystemInformer/cid_tracking.c](KSystemInformer/cid_tracking.c)
- [KSystemInformer/dynimp.c](KSystemInformer/dynimp.c)
- [KSystemInformer/hash.c](KSystemInformer/hash.c)
- [KSystemInformer/include/kph.h](KSystemInformer/include/kph.h)
- [KSystemInformer/include/ntfill.h](KSystemInformer/include/ntfill.h)
- [KSystemInformer/main.c](KSystemInformer/main.c)
- [KSystemInformer/protection.c](KSystemInformer/protection.c)
- [KSystemInformer/util.c](KSystemInformer/util.c)
- [KSystemInformer/verify.c](KSystemInformer/verify.c)
- [README.md](README.md)
- [SystemInformer/SystemInformer.rc](SystemInformer/SystemInformer.rc)
- [SystemInformer/include/mainwnd.h](SystemInformer/include/mainwnd.h)
- [SystemInformer/include/mainwndp.h](SystemInformer/include/mainwndp.h)
- [SystemInformer/include/phapp.h](SystemInformer/include/phapp.h)
- [SystemInformer/include/phsettings.h](SystemInformer/include/phsettings.h)
- [SystemInformer/kdump.c](SystemInformer/kdump.c)
- [SystemInformer/main.c](SystemInformer/main.c)
- [SystemInformer/mainwnd.c](SystemInformer/mainwnd.c)
- [SystemInformer/mdump.c](SystemInformer/mdump.c)
- [SystemInformer/options.c](SystemInformer/options.c)
- [SystemInformer/resource.h](SystemInformer/resource.h)
- [SystemInformer/resources/etwguids.txt](SystemInformer/resources/etwguids.txt)
- [SystemInformer/settings.c](SystemInformer/settings.c)
- [SystemInformer/tokprp.c](SystemInformer/tokprp.c)
- [build/README.md](build/README.md)

</details>





System Informer is a powerful system monitoring and analysis tool designed to provide comprehensive information about processes, threads, handles, modules, services, and other system resources on Windows operating systems. It serves as a successor to Process Hacker, adding improved reliability, enhanced functionality, and better compatibility with modern Windows security features.

This document provides an overview of the System Informer architecture, introducing its main components and their relationships. For more detailed information about specific subsystems, refer to their respective wiki pages.

## Purpose and Scope

System Informer serves as an advanced system utility with the following primary capabilities:

- Process and thread monitoring with detailed information display
- System resource usage tracking (CPU, memory, I/O)
- Handle and object inspection
- Service management
- Driver information
- Network connection monitoring
- Memory analysis
- Plugin-based extensibility

The tool provides both a graphical user interface for interactive use and programmatic interfaces that plugins and other software can leverage.

## System Architecture

System Informer follows a layered architecture with clear separation of concerns between the user interface, core library, Native API layer, and optional kernel driver.

### High-Level Component Layering

```mermaid
graph TB
    subgraph UI["User Interface Layer"]
        MainApp["Main Application<br/>`main.c`:54-211,<br/>`mainwnd.c`:1-234"]
        PEView["PE Viewer<br/>peview/peprp.c"] 
    end
    
    subgraph Plugins["Plugin System"]
        ExtTools["ExtendedTools Plugin<br/>(Disk, Network, GPU, NPU Monitoring)"]
        Updater["Updater Plugin<br/>Auto-update System"]
        HWDevices["HardwareDevices Plugin<br/>Device Monitoring"]
        MCP["AgentTools Plugin (MCP)<br/>AI Agent Protocol"]
    end
    
    subgraph CoreLib["Core Library - phlib"]
        Native["native.c<br/>Process, Security, Object APIs"]
        Util["util.c<br/>File, String, Message Utilities"]
        Basesup["basesup.c<br/>Memory, Threading, Object Management"]
        Global["global.c<br/>Runtime System Information"]
    end
    
    subgraph NativeAPI["Native API Layer - phnt"]
        NtHeaders["phnt.h<br/>Windows Internal NT APIs"]
    end
    
    subgraph Kernel["Kernel Mode (Optional)"]
        KSI["KSystemInformer.sys<br/>Privileged Operations & Object Protection"]
    end
    
    MainApp --> Native
    MainApp --> Util
    MainApp --> Basesup
    ExtTools --> Native
    MCP --> Native
    Native --> NtHeaders
    Basesup --> NtHeaders
    
    Native -.->|Optional IOCTL| KSI
    MainApp -.->|Communicates via IPC| KSI
    Plugins -.->|Extend UI & Data Flow| MainApp
    MCP -->|Named Pipe IPC| MainApp
```

Sources: [SystemInformer/main.c:54-211](), [SystemInformer/mainwnd.c:1-234](), [phlib/native.c:1-100](), [phlib/basesup.c:20-130](), [phlib/util.c:1-60](), [phlib/global.c:18-63](), [phnt/include/phnt.h:1-139](), [ksisup.c:1-234]()

### Explanation

- **User Interface Layer:** The main application (`SystemInformer.exe`) implements a Windows GUI using Win32 APIs, primarily managed through the `wWinMain` entrypoint in `main.c` and the main window procedures in `mainwnd.c`. It drives the visible UI and user interaction.
- **Plugin System:** Plugins dynamically extend System Informer's capabilities, providing extra monitoring tools (ExtendedTools plugin for disk, network, GPU, NPU), UI enhancements, network tools, and AI-based interfaces via the AgentTools plugin which implements the Model Context Protocol (MCP).
- **Core Library (phlib):** A foundational library providing native API wrappers (`native.c`), utilities (`util.c`), low-level memory management, threading, and object abstractions (`basesup.c`), plus system-wide runtime info (`global.c`).
- **Native API Layer (phnt):** A comprehensive collection of headers representing Windows NT Native APIs and internal structures, heavily utilized to provide detailed system information via direct API calls.
- **Kernel Driver (KSystemInformer.sys):** An optional kernel-mode component providing privileged object protections, event informers, context tracking, and secure communication services accessible via IOCTL from user-mode.

---

## Process Monitoring Pipeline

System Informer's core functionality revolves around a provider-consumer pattern that updates system information and propagates data to the UI.

### Process Data Flow Architecture

```mermaid
graph LR
    subgraph OS["Operating System"]
        NtAPI["NtQuerySystemInformation APIs"]
        KPH["KSystemInformer.sys Kernel Driver (Optional)"]
    end
    
    subgraph Providers["Data Providers"]
        Scanner["PhProcessProvider<br/>Asynchronous System Scanning Threads"]
        ServiceProvider["Service Provider"]
        NetworkProvider["Network Provider"]
    end
    
    subgraph UI["Main Application UI"]
        MainWnd["Main Window<br/>PhMainWndHandle"]
        TreeNew["TreeNew Control<br/>Hierarchical Data View"]
    end
    
    NtAPI --> Scanner
    KPH --> Scanner
    Scanner --> MainWnd
    ServiceProvider --> MainWnd
    NetworkProvider --> MainWnd
    MainWnd --> TreeNew
```

Sources: [SystemInformer/main.c:39-41](), [SystemInformer/mainwnd.c:45-120](), [phlib/native.c:30-75]()

### Explanation

- **Data Providers:** Asynchronous provider threads (`PhPrimaryProviderThread`, `PhSecondaryProviderThread`, `PhTertiaryProviderThread`) perform periodic system queries to gather process, service, and network data by tapping into NT Native APIs and optionally the kernel driver.
- **Main Window & TreeNew Control:** The gathered data is passed to the main window for UI display, with structures presented using the `TreeNew` custom control optimized for hierarchical views like process/threads/modules.
- **Kernel Support:** When the optional kernel driver is loaded, it can provide privileged information or event notifications to the higher-level providers.

---

## Security and Privilege Escalation Model

System Informer employs a multitiered privilege escalation and security enforcement design to perform elevated operations safely.

### Privilege Escalation Architecture

```mermaid
graph TB
    subgraph User["User Session - User Mode"]
        App["SystemInformer.exe<br/>Main Application"]
        PhSvc["PhSvc Helper Service (SYSTEM privilege)"]
    end
    
    subgraph Kernel["Kernel Mode"]
        Driver["KSystemInformer.sys Kernel Driver<br/>Object Protection & Event Monitoring"]
    end
    
    App -->|LPC Requests (Privileged Action)| PhSvc
    App -->|IOCTL Commands| Driver
    PhSvc -->|IOCTL Commands| Driver
```

Sources: [SystemInformer/main.c:81-145](), [phlib/native.c:35-60](), [SystemInformer/actions.c:150-200](), [SystemInformer/runas.c:14-49]()

### Explanation

- **Elevation Checks:** The main application tracks token attributes and privilege levels to decide when elevated access is required for operations.
- **PhSvc Helper Service:** Sensitive privileged operations are delegated to the `PhSvc` service running with SYSTEM privileges, communicating with the main app over LPC for secure RPC.
- **Kernel Driver Enforcement:** The kernel driver layer enforces object access protection, handles secure event notifications, and provides privileged query support accessible to both the application and the service.
- **RunAs SYSTEM Option:** System Informer can launch elevated processes under SYSTEM context via service mechanisms to perform advanced operations.

---

## Core Subsystems

### Memory and Object Management

System Informer implements advanced memory and object lifecycle management:

- **Heap Allocation:** The `PhAllocate` function wraps system heap allocation with added safety and tracking.
- **Reference Counting:** Objects such as `PH_STRING`, `PH_LIST`, and synchronization primitives use reference counting to ensure proper lifetime management and thread safety.
- **Locks and Synchronization:** High-performance constructs such as queued locks (`PH_QUEUED_LOCK`) provide scalable concurrency control.
- **Object Typing:** Core object types are defined with custom traits and identification methods for general data management and extension.

### UI Framework

The UI layer is built atop Win32 with modern support:

- **DPI Awareness & Theming:** Includes DPI scaling, dark mode compatibility, and customizable accent theming.
- **Custom Controls:** E.g., the `TreeNew` control efficiently displays hierarchical data with rich interactivity.
- **Graphs & Visualization:** Components show metrics such as CPU, Memory, and I/O utilization through time-based graphs.

---

## Initialization Sequence

System Informer follows an ordered startup process ensuring stable and secure operation.

### Startup Sequence Flowchart

```mermaid
flowchart TD
    start["Start wWinMain (main.c:54-211)"]
    initPhlib["PhInitializePhLib<br/>(phlib/global.c)"]
    policyInit["Initialize Directory, Exception, Execution, Namespace, COM Policies"]
    enablePriv["Enable Required Privileges"]
    loadSettings["Load Application Settings (settings.c)"]
    loadPlugins["Load Plugins Dynamically"]
    initKsi["Initialize Kernel Driver Support (if enabled)"]
    createWnd["Create Main Window<br/>(mainwnd.c:90-138)"]
    msgLoop["Run Main Message Loop"]
    exitApp["Exit Application"]

    start --> initPhlib --> policyInit --> enablePriv --> loadSettings --> loadPlugins --> initKsi --> createWnd --> msgLoop --> exitApp
```

Sources: [SystemInformer/main.c:54-211](), [SystemInformer/mainwnd.c:90-138](), [phlib/global.c:18-63](), [SystemInformer/settings.c:19-119]()

---

## Key Data Structures

| Structure | Purpose | Location |
| --------- | ------- | -------- |
| `PH_STRING` | Immutable, reference-counted string object for safe sharing and efficient usage | [phlib/basesup.c:20-50]() |
| `PH_LIST` | Dynamic array for managing collections of heterogeneous objects | [phlib/basesup.c:30-60]() |
| `PH_HASHTABLE` | High-performance hash table supporting fast lookup | [phlib/basesup.c:61-90]() |
| `PH_TOKEN_ATTRIBUTES` | Cached token privilege and group information to facilitate access checks | [tokprp.c:29-150]() |
| `PH_PROVIDER_THREAD` | Data update thread structure for process, service, and network providers | [SystemInformer/main.c:39-45]() |
| `PH_MAIN_TAB_PAGE` | UI structure representing pages and tabs in the main window | [mainwndp.h:40-70]() |
| `KPH_PROCESS_CONTEXT` | Kernel driver internal context structure tracking process data | [KSystemInformer/cid_tracking.c:90-150]() |

Sources: [phlib/basesup.c:20-90](), [tokprp.c:29-150](), [SystemInformer/main.c:39-45](), [SystemInformer/include/mainwndp.h:40-70](), [KSystemInformer/cid_tracking.c:90-150]()

---

This page introduces the fundamental concepts and layout of System Informer. For detailed technical information on each component, refer to the respective wiki pages as listed in the project documentation.

# Summary

System Informer integrates multiple layers:

- A robust user interface application implemented in Win32 with custom controls.
- A core library (phlib) wrapping native Windows NT APIs with extended utilities and safe object management.
- An optional kernel driver providing privileged monitoring and protection features.
- A plugin system enabling extensibility for monitoring new hardware, network, or AI-based controls.

The architecture emphasizes security, performance, extensibility, and support for modern Windows versions and features.

---

Sources:  
- [SystemInformer/main.c:54-211]()  
- [SystemInformer/mainwnd.c:1-234]()  
- [phlib/basesup.c:20-130]()  
- [phlib/native.c:1-100]()  
- [phlib/global.c:18-63]()  
- [SystemInformer/settings.c:19-119]()  
- [tokprp.c:29-150]()  
- [KSystemInformer/cid_tracking.c:90-150]()  
- [phnt/include/phnt.h:1-139]()  
- [ksisup.c:1-234]()

---

# Page: Architecture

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

# Page: Layered Architecture

# Layered Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [SystemInformer/SystemInformer.def](SystemInformer/SystemInformer.def)
- [SystemInformer/actions.c](SystemInformer/actions.c)
- [SystemInformer/extmgr.c](SystemInformer/extmgr.c)
- [SystemInformer/include/extmgr.h](SystemInformer/include/extmgr.h)
- [SystemInformer/include/extmgri.h](SystemInformer/include/extmgri.h)
- [SystemInformer/include/phplug.h](SystemInformer/include/phplug.h)
- [SystemInformer/include/procgrp.h](SystemInformer/include/procgrp.h)
- [SystemInformer/plugin.c](SystemInformer/plugin.c)
- [SystemInformer/runas.c](SystemInformer/runas.c)
- [SystemInformer/sdk/phdk.h](SystemInformer/sdk/phdk.h)
- [SystemInformer/sdk/readme.txt](SystemInformer/sdk/readme.txt)
- [phlib/basesup.c](phlib/basesup.c)
- [phlib/include/ph.h](phlib/include/ph.h)
- [phlib/include/phbase.h](phlib/include/phbase.h)
- [phlib/include/phbasesup.h](phlib/include/phbasesup.h)
- [phlib/include/phnative.h](phlib/include/phnative.h)
- [phlib/include/phnativeinl.h](phlib/include/phnativeinl.h)
- [phlib/include/phsup.h](phlib/include/phsup.h)
- [phlib/include/phutil.h](phlib/include/phutil.h)
- [phlib/native.c](phlib/native.c)
- [phlib/util.c](phlib/util.c)
- [tools/CustomSetupTool/CustomSetupTool.slnx](tools/CustomSetupTool/CustomSetupTool.slnx)

</details>



This document details the layered design of System Informer, starting from the native NT kernel APIs, through the core library layer (`phlib`) that wraps and abstracts these native calls, to the top-level application and plugin layers. It explains how `phlib` provides convenient, safe, and consistent wrappers for low-level Native API calls, and how the application and plugins build on top of this foundation for extended functionality.

---

## Architecture Overview

System Informer employs a clear layered architecture that fosters maintainability and modularity by separating concerns into well-defined layers. Each layer only depends on the layers below it, and layers have clearly defined responsibilities.

### Layer Hierarchy and Components

```mermaid
graph TB
    subgraph Layer5["Layer 5: Kernel Mode"]
        KSI["KSystemInformer Driver<br/>(KphLib)"]
    end
    
    subgraph Layer4["Layer 4: Extensions (Plugins)"]
        PluginHost["Plugin Host<br/>(phplug.c)"]
        ExtTools["ExtendedTools Plugin"]
        HWDevices["HardwareDevices Plugin"]
        Updater["Updater Plugin"]
        ToolStatus["ToolStatus Plugin"]
        OtherPlugins["Additional Plugins..."]
    end
    
    subgraph Layer3["Layer 3: Application"]
        MainWnd["Main Window<br/>(mainwnd.c)"]
        ProcTree["Process Tree<br/>(proctree.c)"]
        Actions["Actions<br/>(actions.c)"]
        Providers["Providers<br/>(procprv.c, srvprv.c, netprv.c, thrdprv.c)"]
    end
    
    subgraph Layer2["Layer 2: Core Library (phlib)"]
        native["native.c<br/>Process & Security Wrappers"]
        util["util.c<br/>Utilities & UI Support"]
        guisup["guisup.c<br/>GUI Helpers"]
        basesup["basesup.c<br/>Memory & Threading"]
        mapimg["mapimg.c<br/>Image Mapping & Analysis"]
    end
    
    subgraph Layer1["Layer 1: NT API Definitions (phnt)"]
        NtHeaders["NT Headers & Native API Definitions<br/>(phnt.h, ntrtl.h, ntpsapi.h, ...)"]
    end

    Layer3 --> Layer2
    Layer4 --> Layer2
    Layer4 --> Layer3
    Layer2 --> Layer1
    Layer3 -.->|Optional| Layer5
    Layer2 -.->|Optional| Layer5
```

This architecture enables clean separation of concerns and layering, allowing each layer to abstract details from the ones below it.

### Bridging Natural Language Components to Code Entities

```mermaid
graph LR
    "System Informer (App)"["System Informer Application"]
    "phlib (Core Lib)"["phlib Core Library"]
    "phnt (Native API)"["phnt Native API Headers"]
    "KSystemInformer"["KSystemInformer Kernel Driver"]
    "PluginHost"["Plugin Host (phplug.c)"]

    "System Informer (App)" -->|Uses APIs| "phlib (Core Lib)"
    "phlib (Core Lib)" -->|Wraps| "phnt (Native API)"
    "PluginHost" -->|Load plugins| "System Informer (App)"
    "PluginHost" -->|Uses phlib APIs| "phlib (Core Lib)"
    "System Informer (App)" -.->|Kernel interaction via driver| "KSystemInformer"
```

Sources: [phlib/native.c:1-229](), [phlib/util.c:1-228](), [phlib/basesup.c:1-193](), [SystemInformer/actions.c:1-187](), [SystemInformer/plugin.c:1-230]()

---

## Layer 1: NT API Definitions (phnt)

The foundational layer includes header files collectively called `phnt`. These headers provide comprehensive declarations of the Windows Native API, including data structures, constants, and function prototypes.

- **Purpose:** Define the interface for NT Native APIs.
- **Key files:** `phnt.h`, `ntrtl.h`, `ntpsapi.h`, `ntioapi.h`, `ntmmapi.h`, `ntldr.h`, etc.
- **Contents:**
  - Core NT structures such as `PROCESS_BASIC_INFORMATION`, `THREAD_BASIC_INFORMATION`.
  - Function prototypes for native syscalls: `NtOpenProcess`, `NtQuerySecurityObject`, `NtSetSecurityObject`.
- **Characteristics:** Purely declarative; no implementation. Exposes the low-level native interface used by higher layers.

This layer exposes native API functions provided by `ntdll.dll` allowing direct system calls into kernel services.

Sources: [phlib/include/phnative.h:1-180]()

---

## Layer 2: Core Library (`phlib`)

`phlib` is the core user-mode runtime library of System Informer that wraps the Native APIs and provides utility, threading, memory, and GUI support.

### Overview of Submodules

```mermaid
graph TB
    subgraph phlib["phlib Core Library"]
        native["native.c<br/>Process & Security Wrappers"]
        util["util.c<br/>Utilities & UI Support"]
        guisup["guisup.c<br/>Font/UI helpers"]
        basesup["basesup.c<br/>Memory, Threading"]
        mapimg["mapimg.c<br/>Image Mapping & Analysis"]
    end

    native --> "phnt (Native API)"
    util --> native
    guisup --> native
    basesup --> "phnt (Native API)"
    mapimg --> basesup
```

---

### native.c: Wrappers for Processes, Threads, and Security

Acts as a primary interface wrapping native syscalls with safer and easier-to-use functions.

#### Key Functions:

- **Process/Thread Opening:**
  - `PhOpenProcess`: Opens a process handle by PID with desired access rights. It encapsulates `NtOpenProcess` calls and handles access flags [phlib/include/phnative.h:122-126]().
  - `PhOpenProcessWithQueryAccess`: Attempts multiple access levels in fallback order to improve handle opening reliability [phlib/include/phnative.h:147-180]().

- **Security Descriptor Management:**
  - `PhGetObjectSecurity`: Queries an object's security descriptor. It pre-allocates a buffer and safely handles `STATUS_BUFFER_TOO_SMALL` by reallocation [phlib/native.c:137-187]().
  - `PhSetObjectSecurity`: Sets an object's security descriptor using `NtSetSecurityObject` [phlib/native.c:197-208]().
  - `PhMergeSystemAcls`: Merges two System Access Control Lists (SACLs) respecting overlay policies (e.g., trust labels, mandatory labels) [phlib/native.c:227-229]().

- **Security ID Helpers:**
  - `PhConvertSidToStringRef`: Converts a SID to a string representation, optionally allocating the destination [phlib/native.c:54-127]().

#### Data Flow:

Wrapper functions in `native.c` call Native APIs declared in `phnt`, then return NTSTATUS codes upwards. This provides a centralized area for error handling, buffer management, caching, and API compatibility fixes.

Sources: [phlib/native.c:31-229](), [phlib/include/phnative.h:115-180]()

---

### util.c: Utilities and UI Helpers

Provides commonly used helper functions mostly related to user interface management and supporting operations.

#### Notable Functions:

- **Window and Rectangle Management:**
  - `PhCenterWindow`: Centers a window relative to its parent or monitor work area, handling multiple edge cases such as minimized or hidden parents [phlib/util.c:143-194]().
  - `PhAdjustRectangleToWorkingArea`: Adjusts rectangles to fit completely within monitor work areas [phlib/util.c:103-127]().
  - `PhMoveWindowToMonitor`: Moves windows while maintaining relative position within source and target monitors [phlib/util.c:203-228]().

- These utilities improve UI consistency and facilitate cross-monitor window positioning and sizing within the application and plugins.

Sources: [phlib/util.c:50-228](), [phlib/include/phutil.h:154-327]()

---

### basesup.c: Memory Management and Threading Primitives

Basesup implements underlying mechanisms for safe memory management, threading, and synchronization:

- **Memory:**
  - `PhAllocate`: Wrapper around `RtlAllocateHeap` to allocate memory from the phlib heap.
  - `PhAllocatePage`: Used for page-level memory allocations via `NtAllocateVirtualMemory`.

- **Object Model:**
  - Defines object types for strings (immutable), lists, pointer-lists, and hashtables with free lists for efficient reuse [phlib/basesup.c:100-157]().

- **Threading:**
  - `PhCreateThread`, `PhCreateThreadEx`: Functions to create threads within the application.
  - `PhpBaseThreadStart`: Base entry point for new threads, setting up COM and debug context before calling user-provided start routines [phlib/basesup.c:180-193]().

- **Initialization:**
  - `PhBaseInitialization` sets up object types and system resources at phlib initialization time [phlib/basesup.c:130-168]().

Sources: [phlib/basesup.c:16-193](), [phlib/include/phbasesup.h:18-154]()

---

## Layer 3: Application Layer

The main executable `SystemInformer.exe` includes the user interface components, data managers, and action logic.

- The main entry point (`wWinMain`) initializes `phlib` (via `PhInitializePhLib`), sets up COM, exception handling, and UI policy [SystemInformer/main.c:50-127]().
- After initialization, it loads enabled plugins and creates the main window UI (`PhMainWndInitialization`) [SystemInformer/main.c:125-170]().
- The message loop then handles user interactions and dispatches messages [SystemInformer/main.c:218-221]().

### Actions and Elevation Handling:

- Actions on processes, threads, and services are handled in `actions.c`.
- `PhpElevationLevelAndConnectToPhSvc` checks if elevation is needed and attempts to connect to the privileged `phsvc` service to perform elevated operations [SystemInformer/actions.c:153-187]().
- `PhpShowElevatePrompt` displays elevation-required UAC prompts using task dialogs [SystemInformer/actions.c:90-141]().

This layer uses `phlib` extensively to communicate with the OS and perform operations in a controlled manner.

Sources: [SystemInformer/main.c:50-221](), [SystemInformer/actions.c:90-187]()

---

## Layer 4: Plugin System

Plugins provide extensibility by hooking into System Informer’s UI and functionality.

- Managed by plugin host code (`phplug.c`), which loads plugins dynamically during startup if enabled [SystemInformer/main.c:125-128]().
- Plugins are found in the plugins directory and loaded via `PhLoadPlugin`.
- Plugins register callbacks and integrate UI elements such as menu items, tabs, or toolbars [SystemInformer/SystemInformer.def:19-233]().
- Well-known plugins include ExtendedTools, HardwareDevices, Updater, ToolStatus, and others, each adding specialized features.

Plugins rely on `phlib` for core functionality, Native API access, and utility methods.

Sources: [SystemInformer/plugin.c:1-230](), [SystemInformer/SystemInformer.def:19-233]()

---

## Layer 5: Kernel Driver (KSystemInformer)

This is an optional driver (`KSystemInformer`) that operates in kernel mode to provide advanced functionality:

- Includes tracking of dynamic context data, process/thread contexts, handle stripping, and event informers for process, thread, file, registry, and images.
- Uses protocols defined in the `kphlib` kernel-mode library and communicates with the user-mode `phlib` and `phsvc` service for enhanced security and monitoring.
- The driver supports context tracking, system call interception, and file hashing with extended attribute caching.

This layer is optional and is accessed indirectly by user-mode layers for privileged operations.

Sources: Kernel driver source files (not directly shown here)

---

## Inter-Layer Data and Control Flow

```mermaid
graph LR
    subgraph KernelSpace["Kernel Mode"]
        Kph["KSystemInformer Driver (KphLib)"]
    end
    
    subgraph UserSpace["User Mode"]
        NtDll["ntdll.dll<br/>(Native API)"]
        PhLib["phlib native.c Wrappers"]
        App["SystemInformer.exe<br/>(Application Layer)"]
        PhSvc["PhSvc Service<br/>(Elevated Privileged Operations)"]
        PluginHost["Plugin Host & Plugins"]
    end

    App -->|PhOpenProcess, PhGetObjectSecurity| PhLib
    PhLib -->|NtOpenProcess, NtQuerySecurityObject| NtDll
    NtDll -->|Kernel Syscalls| Kph

    App -->|UI, Data| PluginHost
    PluginHost -->|Uses phlib| PhLib

    App -.->|Requires elevation| PhSvc
    PhSvc -->|Requests| Kph
```

- Application performs system operations via safe wrappers in `phlib/native.c`.
- Wrappers call into `ntdll.dll` which performs syscalls to the kernel.
- Plugins augment functionality by consuming the same `phlib` API layer.
- Elevated actions requiring privileged access are proxied through `PhSvc`, which communicates with the kernel driver.

Sources: [phlib/include/phnative.h:122-180](), [phlib/native.c:30-180](), [SystemInformer/actions.c:150-187](), [SystemInformer/plugin.c:50-230]()

---

# Summary

System Informer is designed as a strict layered system that promotes modularity and maintainability:

| Layer | Role | Key Files / Components |
|-------|------|-----------------------|
| 5: Kernel Driver | Optional kernel driver for system-level tracking and protection | `KSystemInformer` driver source |
| 4: Plugins & Extensions | Extend application features and UI | `phplug.c`, ExtendedTools, Updater plugins, others |
| 3: Application | Main application UI, providers, and actions | `mainwnd.c`, `actions.c`, `procprv.c`, `srvprv.c` |
| 2: Core Library (`phlib`) | Wrappers for native APIs, utilities, threading, memory, GUI helpers | `native.c`, `util.c`, `basesup.c`, `guisup.c` |
| 1: NT Native API (phnt) | Native API declarations and definitions | `phnt.h`, `ntrtl.h`, `ntpsapi.h` |

This division ensures each layer cleanly abstracts details and allows independent development, debugging, and extension.

---

# References

* `phlib/native.c` [lines 1-229]()
* `phlib/include/phnative.h` [lines 1-180]()
* `phlib/util.c` [lines 1-228]()
* `phlib/basesup.c` [lines 1-193]()
* `SystemInformer/main.c` [lines 50-221]()
* `SystemInformer/actions.c` [lines 90-187]()
* `SystemInformer/plugin.c` [lines 59-230]()
* `SystemInformer/SystemInformer.def` [lines 19-233]()

---

*End of page 2.1 "Layered Architecture"*

---

# Page: NT API Integration

# NT API Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [phlib/apiimport.c](phlib/apiimport.c)
- [phlib/http.c](phlib/http.c)
- [phlib/include/apiimport.h](phlib/include/apiimport.h)
- [phlib/include/phnet.h](phlib/include/phnet.h)
- [phlib/nativemodule.c](phlib/nativemodule.c)
- [phlib/nativethread.c](phlib/nativethread.c)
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
- [phnt/include/ntpfapi.h](phnt/include/ntpfapi.h)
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
- [phnt/include/winsta.h](phnt/include/winsta.h)

</details>





## Purpose and Scope

This page documents how System Informer directly integrates with Windows Native (NT) APIs through the **phnt** header set and the **phlib** wrapper layer. These APIs provide low-level system services via direct system calls to `ntdll.dll`, including undocumented and documented kernel-native interfaces not exposed via traditional Win32 APIs.

The focus here is on native API declarations, core data structures, and patterns used in phlib wrappers and the application, enabling deep system querying and control. For higher-level abstractions built atop these NT APIs, refer to [Native API Wrappers](3.2). For kernel-mode driver integration, see [Driver Architecture and Communication](5.2).

---

## Architecture Overview

System Informer organizes NT API integration into layered components for modularity and maintainability, summarized as:

```mermaid
graph TB
    subgraph "Application Layer"
        APP["SystemInformer.exe Application"]
        PLUGINS["Plugins"]
    end
    
    subgraph "phlib - Wrapper Layer"
        NATIVE["phlib/native.c - PhOpenProcess, PhGetObjectSecurity"]
        NATIVEINL["phlib/include/phnativeinl.h - Inline Accessors"]
        UTIL["phlib/util.c - PhGetNtMessage, utility helpers"]
    end
    
    subgraph "phnt - NT API Declarations"
        NTPSAPI["phnt/include/ntpsapi.h - NtQueryInformationProcess, PROCESS_BASIC_INFORMATION"]
        NTEXAPI["phnt/include/ntexapi.h - NtQuerySystemInformation, SYSTEM_INFORMATION_CLASS"]
        NTRTL["phnt/include/ntrtl.h - Rtl* functions, RTL_USER_PROCESS_PARAMETERS"]
        NTIOAPI["phnt/include/ntioapi.h - NtCreateFile, file flags and enums"]
        NTMMAPI["phnt/include/ntmmapi.h - NtAllocateVirtualMemory, memory constants"]
        NTSEAPI["phnt/include/ntseapi.h - NtOpenProcessToken, TOKEN_INFORMATION_CLASS"]
        NTDEF["phnt/include/phnt_ntdef.h - NTSTATUS, UNICODE_STRING, OBJECT_ATTRIBUTES"]
    end
    
    subgraph "Windows NT Kernel"
        NTDLL["ntdll.dll - System call stubs"]
        KERNEL["NT Kernel - Executive Services"]
    end
    
    APP --> NATIVE
    APP --> NATIVEINL
    PLUGINS --> NATIVE
    
    NATIVE --> NTPSAPI
    NATIVE --> NTEXAPI
    NATIVE --> NTSEAPI
    NATIVEINL --> NTPSAPI
    UTIL --> NTRTL
    
    NTPSAPI --> NTDEF
    NTEXAPI --> NTDEF
    NTRTL --> NTDEF
    NTIOAPI --> NTDEF
    NTMMAPI --> NTDEF
    NTSEAPI --> NTDEF
    
    NTPSAPI --> NTDLL
    NTEXAPI --> NTDLL
    NTRTL --> NTDLL
    NTIOAPI --> NTDLL
    NTMMAPI --> NTDLL
    NTSEAPI --> NTDLL
    
    NTDLL --> KERNEL
```

This layering separates raw NT declarations, thin wrappers providing safer interfaces, and the application/plugin code that performs system monitoring, control, and display.

**Sources:** [phlib/native.c:13-18](), [phlib/include/phnative.h:122-126](), [phlib/include/phnativeinl.h:20-25]()

---

## The phnt Header Collection

System Informer includes a comprehensive set of NT API headers known collectively as **phnt**, encapsulating native system calls and their data structures, grouped by subsystem. These headers allow bypassing Win32 APIs to call `ntdll.dll` syscalls directly.

| Header            | Subsystem             | Examples of Key Declarations                                                                        |
|-------------------|-----------------------|---------------------------------------------------------------------------------------------------|
| `ntpsapi.h`       | Process and Thread APIs| `NtQueryInformationProcess`, `NtOpenProcess`, `PROCESS_BASIC_INFORMATION`                          |
| `ntexapi.h`       | Executive APIs        | `NtQuerySystemInformation`, `SYSTEM_INFORMATION_CLASS`                                            |
| `ntrtl.h`         | Runtime Library       | `RtlOffsetToPointer`, `RtlRaiseStatus`, pointer utilities                                         |
| `ntioapi.h`       | I/O Manager           | `NtCreateFile`, file sharing modes, `FILE_INFORMATION_CLASS`                                      |
| `ntmmapi.h`       | Memory Manager        | `NtAllocateVirtualMemory`, memory protection flags                                                |
| `ntseapi.h`       | Security APIs         | `NtOpenProcessToken`, `TOKEN_INFORMATION_CLASS`, security identifiers                              |
| `phnt_ntdef.h`    | Base NT Definitions   | `NTSTATUS`, `UNICODE_STRING`, `OBJECT_ATTRIBUTES`                                                 |

### Type System Foundation

Core NT types and structures declared in phnt headers provide the basis for all NT API calls:

```mermaid
graph TB
    subgraph "Base Types (phnt_ntdef.h)"
        NTSTATUS["NTSTATUS - 32bit signed status codes"]
        UNICODE_STRING["UNICODE_STRING - Length, MaxLength, Buffer"]
        OBJECT_ATTRIBUTES["OBJECT_ATTRIBUTES - Length, RootDirectory, ObjectName"]
        CLIENT_ID["CLIENT_ID - UniqueProcess, UniqueThread identifiers"]
    end

    subgraph "Process Info (ntpsapi.h)"
        PROCESS_BASIC_INFO["PROCESS_BASIC_INFORMATION - ExitStatus, PebBaseAddress, UniqueProcessId"]
        PEB_LDR_DATA["PEB_LDR_DATA - Module load lists"]
        INITIAL_TEB["INITIAL_TEB - StackBase, StackLimit"]
    end

    subgraph "Security (phnative.h)"
        PH_TOKEN_ATTRIBUTES["PH_TOKEN_ATTRIBUTES - TokenHandle, Elevated state, TokenSid"]
        MANDATORY_LEVEL_RID["MANDATORY_LEVEL_RID - Security level RIDs"]
    end

    CLIENT_ID --> PROCESS_BASIC_INFO
    PROCESS_BASIC_INFO --> PEB_LDR_DATA
```

These types facilitate detailed process, thread, security, and system state querying.

**Sources:** [phlib/include/phnative.h:88-110](), [phnt/include/ntpsapi.h:153-181](), [phnt/include/ntpsapi.h:188-195]()

---

## Wrapper Layer Patterns

The `phlib` native wrappers in [native.c]() mediate direct NT syscalls by adding robustness: dynamic memory management, error translation, and unified usage patterns.

### Pattern 1: Simple Direct Wrappers

These wrappers closely map to native NT APIs, initializing any required structures and selecting between user-mode and kernel-driver implementations conditionally.

**Example:** `PhOpenProcess` wraps `NtOpenProcess` or `KphOpenProcess` (if kernel driver is enabled):

- Checks if the requested `ProcessId` equals the current process handle.
- Builds `CLIENT_ID` and empty `OBJECT_ATTRIBUTES`.
- Decides at runtime whether to call the kernel driver interface (`KphOpenProcess`) or fallback to `NtOpenProcess`.

```mermaid
graph LR
    Caller["PhOpenProcess Caller"]
    Wrapper["PhOpenProcess()"]
    CheckKsi["KsiLevel() == KphLevelMax?"]
    KphCall["KphOpenProcess() - Kernel driver"]
    NtCall["NtOpenProcess() - NT API"]

    Caller --> Wrapper
    Wrapper --> CheckKsi
    CheckKsi -->|Yes| KphCall
    CheckKsi -->|No| NtCall
```

This allows seamless privilege escalation without changing consumer code.

**Sources:** [phlib/native.c:2515-2544](), [phlib/include/phnative.h:122-126]()

### Pattern 2: Variable-Size Query Wrappers

Many NT APIs return variable-length data requiring a two-stage query pattern. Wrappers automate this to safely allocate buffers.

**Example:** `PhGetObjectSecurity` calls `NtQuerySecurityObject`, starting with a small static buffer, then allocating the required size if needed.

```mermaid
sequenceDiagram
    participant Caller
    participant PhGetObjectSecurity
    participant NtQuerySecurityObject
    
    Caller->>PhGetObjectSecurity: Request Security Info
    PhGetObjectSecurity->>NtQuerySecurityObject: Query with small buffer
    NtQuerySecurityObject-->>PhGetObjectSecurity: STATUS_BUFFER_TOO_SMALL + RequiredSize
    PhGetObjectSecurity->>PhAllocate: Allocate buffer with RequiredSize
    PhGetObjectSecurity->>NtQuerySecurityObject: Query with allocated buffer
    NtQuerySecurityObject-->>PhGetObjectSecurity: STATUS_SUCCESS + Data
    PhGetObjectSecurity-->>Caller: Data
```

This pattern is common for all variable-length NT queries.

**Sources:** [phlib/native.c:39-87](), [phlib/basesup.c:236-238]()

### Pattern 3: Inline Accessors

For frequent or performance-critical NT calls, `phlib` exposes `FORCEINLINE` implementations in `phnativeinl.h`.

**Example:** `PhGetThreadBasicInformation` is a thin inline wrapping `NtQueryInformationThread` with predefined info class.

```mermaid
graph LR
    Wrapper["PhGetThreadBasicInformation() [inline]"]
    NtCall["NtQueryInformationThread()"]
    InfoClass["ThreadBasicInformation"]
    
    Wrapper -->|Calls| NtCall
    NtCall -->|Uses| InfoClass
```

These avoid function call overhead without losing strong typing.

**Sources:** [phlib/include/phnativeinl.h:20-25](), [phlib/include/phnativeinl.h:239-242]()

### Pattern 4: Security ACL Merging

System Informer provides specialized wrappers for Access Control List (ACL) merging, preserving nuanced ACE entries such as integrity labels.

**Example:** `PhMergeSystemAcls` merges lower and higher SACL lists while retaining `PROCESS_TRUST_LABEL_SECURITY_INFORMATION`.

```mermaid
flowchart LR
    LowerAcl["Low SACL"]
    HigherAcl["High SACL"]
    MergeFunc["PhMergeSystemAcls()"]
    MergedAcl["Merged SACL"]

    LowerAcl --> MergeFunc
    HigherAcl --> MergeFunc
    MergeFunc --> MergedAcl
```

This supports auditing and security checks in compliance scenarios.

**Sources:** [phlib/native.c:127-180]()

---

## Integration with Kernel Driver

When the kernel driver (KSystemInformer) is active, many wrappers choose the enhanced kernel-mode path automatically by querying `KsiLevel()` to determine privilege level.

This method is pivotal to escalate privilege-dependent operations transparently, falling back when the driver is not loaded.

```mermaid
graph TB
    Wrapper["phlib Wrapper, e.g. PhOpenProcess()"]
    CheckKsi["Check: KsiLevel() == KphLevelMax?"]
    KernelPath["Call kernel driver API (e.g. KphOpenProcess)"]
    NtPath["Call direct NT API (e.g. NtOpenProcess)"]
    
    Wrapper --> CheckKsi
    CheckKsi -->|Yes| KernelPath
    CheckKsi -->|No| NtPath
```

This design centralizes privilege escalation and keeps most codebase components agnostic of driver presence.

**Sources:** [phlib/native.c:2536-2544](), [SystemInformer/main.c:97-101]()

---

## Error Handling and Status Messages

System Informer offers rich formatting for NTSTATUS and Win32 status codes, leveraging system message tables for human-readable error strings.

| Function             | Purpose                                    | Implementation Reference           |
|----------------------|--------------------------------------------|----------------------------------|
| `PhGetNtMessage`      | Convert `NTSTATUS` code to a descriptive string | [phlib/util.c:292-294]()          |
| `PhGetWin32Message`   | Convert Win32 error code to message string      | [phlib/util.c:299-301]()          |
| `PhShowMessage`       | Show formatted message box with status details  | [phlib/util.c:320-325]()          |

These enable users and developers to understand native API call failures in familiar terms.

**Sources:** [phlib/include/phutil.h:279-315](), [phlib/util.c:292-325]()

---

## Summary of NT API Integration Points

| Subsystem / Component | Role Summary                                                      | File Reference                 |
|----------------------|------------------------------------------------------------------|-------------------------------|
| Memory               | Wrappers for virtual memory (alloc/free) via `NtAllocateVirtualMemory` | [phlib/basesup.c:16-18]()      |
| Threads              | Wrappers for thread creation and info (e.g. `NtCreateThreadEx`)      | [phlib/include/phbasesup.h:76-80]() |
| Security             | Wrappers for security objects, ACL merging, and tokens (e.g. `NtQuerySecurityObject`) | [phlib/native.c:39-87]()       |
| I/O                  | Wrappers for file operations (e.g. `NtCreateFile`), delay execution    | [phnt/include/ntexapi.h:43-47]()   |

System Informer's integration hinges on solid phnt data types, robust phlib wrappers (selecting driver or user-mode APIs), and consistent error reporting.

**Sources:** [phlib/basesup.c:1-50](), [phlib/native.c:1-100](), [phlib/include/phnative.h:1-100]()

---

# Summary Diagrams Bridging Natural Language and Code

## Diagram 1: NT API Layer Names to Core Code Entities

```mermaid
graph TB
    subgraph "NT API Layer"
        NTPSAPI["ntpsapi.h"]
        NTEXAPI["ntexapi.h"]
        NTRTL["ntrtl.h"]
        NTIOAPI["ntioapi.h"]
        NTMMAPI["ntmmapi.h"]
        NTSEAPI["ntseapi.h"]
        NTDEF["phnt_ntdef.h"]
    end

    subgraph "Phlib Wrappers"
        PHOPENPROC["PhOpenProcess() - native.c:2515-2544"]
        PHGETOBJSEC["PhGetObjectSecurity() - native.c:39-87"]
        PHGETTHRINFO["PhGetThreadBasicInformation() - phnativeinl.h:20-25"]
        PHMERGEACLS["PhMergeSystemAcls() - native.c:127-180"]
    end

    subgraph "Application Layer"
        APP["SystemInformer.exe"]
        PLUGIN["Plugins"]
    end

    APP --> PHOPENPROC
    PLUGIN --> PHGETOBJSEC
    PHOPENPROC --> NTPSAPI
    PHGETOBJSEC --> NTSEAPI
    PHGETTHRINFO --> NTPSAPI
    PHMERGEACLS --> NTSEAPI
    NTPSAPI --> NTDEF
    NTEXAPI --> NTDEF
```

## Diagram 2: phlib Wrapper Decision Flow for `PhOpenProcess`

```mermaid
flowchart TD
    Start["Caller: PhOpenProcess(ProcessId, AccessMask, &Handle)"]
    CheckDriver["Check KsiLevel() == KphLevelMax?"]
    KernelDriver["Call KphOpenProcess() Kernel Driver"]
    NtDll["Call NtOpenProcess() NTDLL"]
    ReturnHandle["Return Process Handle or Error"]

    Start --> CheckDriver
    CheckDriver -->|Yes| KernelDriver
    CheckDriver -->|No| NtDll
    KernelDriver --> ReturnHandle
    NtDll --> ReturnHandle
```

These diagrams map system terminology and conceptual usage to precise implementation entities and data flow.

---

# Conclusion

System Informer's NT API Integration leverages the phnt native header collection and the phlib wrapper library to provide deep, direct access to Windows NT kernel services. This includes low-level process/thread management, memory and security queries, and file I/O, often enhanced by kernel driver paths for elevated operations.

The layered, pattern-driven design ensures consistency, error safety, and extensibility, underpinning the application's and plugins' rich system monitoring and control capabilities.

---

**Sources:**  
- [phnt/include/ntrtl.h:1-198]()  
- [phnt/include/ntexapi.h:1-143]()  
- [phnt/include/ntpsapi.h:1-196]()  
- [phnt/include/ntioapi.h:1-166]()  
- [phnt/include/phnt_ntdef.h:1-276]()  
- [phlib/native.c:1-100](), [phlib/native.c:2515-2544](), [phlib/native.c:127-180]()  
- [phlib/include/phnative.h:88-126]()  
- [phlib/include/phnativeinl.h:20-25]()  
- [phlib/util.c:292-325]()  
- [SystemInformer/main.c:97-101]()

---

# Page: Security and Privilege Escalation

# Security and Privilege Escalation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [SystemInformer/include/phsvc.h](SystemInformer/include/phsvc.h)
- [SystemInformer/include/phsvcapi.h](SystemInformer/include/phsvcapi.h)
- [SystemInformer/include/phsvccl.h](SystemInformer/include/phsvccl.h)
- [SystemInformer/phsvc/clapi.c](SystemInformer/phsvc/clapi.c)
- [SystemInformer/phsvc/svcapi.c](SystemInformer/phsvc/svcapi.c)
- [SystemInformer/phsvc/svcapiport.c](SystemInformer/phsvc/svcapiport.c)
- [SystemInformer/phsvc/svcclient.c](SystemInformer/phsvc/svcclient.c)
- [phlib/include/secedit.h](phlib/include/secedit.h)
- [phlib/include/seceditp.h](phlib/include/seceditp.h)
- [phlib/include/secwmi.h](phlib/include/secwmi.h)
- [phlib/include/verify.h](phlib/include/verify.h)
- [phlib/include/verifyp.h](phlib/include/verifyp.h)
- [phlib/secdata.c](phlib/secdata.c)
- [phlib/secedit.c](phlib/secedit.c)
- [phlib/secwmi.c](phlib/secwmi.c)
- [phlib/verify.c](phlib/verify.c)
- [phnt/include/phnt_windows.h](phnt/include/phnt_windows.h)

</details>



System Informer implements a sophisticated three-tier privilege escalation model to perform operations that require elevated access. This architecture enables the application to gracefully escalate privileges only when necessary, attempting direct execution first, then elevating through a helper service running as SYSTEM, and finally using kernel-mode access through the KSystemInformer driver for operations that cannot be performed from user mode.

---

## Overview

The three-tier privilege escalation model provides a flexible approach for handling operations with varying security requirements:

1. **Direct Execution:** Attempt the operation with current process privileges.
2. **PhSvc Helper Service:** Elevate through a service running as SYSTEM via LPC communication.
3. **KSystemInformer Kernel Driver:** Access kernel-mode capabilities for operations requiring kernel access.

```mermaid
flowchart TD
    UserAction["User Action<br/>(e.g., Terminate Process)"]
    TryDirect["Try Direct Execution"]
    DirectExec["PhOpenProcess()<br/>NtTerminateProcess()"]
    CheckStatus{"Success?"}
    
    TryPhSvc["Try PhSvc Elevation"]
    PhSvcLPC["PhSvcCallServer()<br/>LPC: \\BaseNamedObjects\\PhSvcApiPort"]
    PhSvcExec["Execute as SYSTEM"]
    
    TryKph["Try KPH Driver"]
    KphPort["KphConnect()<br/>Port: \\KSystemInformerApi"]
    KphExec["KphOpenProcess()<br/>Kernel-Mode Execution"]
    
    Success["Operation Successful"]
    Failure["Access Denied"]
    
    UserAction --> TryDirect
    TryDirect --> DirectExec
    DirectExec --> CheckStatus
    CheckStatus -->|Success| Success
    CheckStatus -->|Access Denied| TryPhSvc
    
    TryPhSvc --> PhSvcLPC
    PhSvcLPC --> PhSvcExec
    PhSvcExec --> CheckStatus
    
    CheckStatus -->|Failed| TryKph
    TryKph --> KphPort
    KphPort --> KphExec
    KphExec --> CheckStatus
    
    CheckStatus -->|Final Failure| Failure
```

**Diagram: Three-Tier Privilege Escalation Flow**

This design ensures that operations are executed with the least privilege necessary. The first-level attempts direct calls such as `PhOpenProcess()` and native NT calls (`NtTerminateProcess()`) for common tasks. If these fail due to insufficient access, System Informer connects to the `PhSvc` service (`\BaseNamedObjects\PhSvcApiPort`), which runs elevated with SYSTEM privileges and explicitly handles privileged requests. If this still does not succeed, the system attempts to communicate with the kernel-mode driver (`KSystemInformer`), which operates with the highest privilege level, allowing direct kernel calls for ultimate authority.

Sources: [SystemInformer/phsvc/clapi.c:20-60](), [SystemInformer/phsvc/svcapiport.c:29-95]()

---

## Security Descriptor Management

Security descriptors control access to Windows objects. System Informer includes functionality to retrieve, modify, and present security descriptors through an embedded security editor leveraging Windows’ ACL UI components.

### Security Editor Implementation

The security editor is centered around the `PhSecurityInformation` structure, which implements the COM interface `ISecurityInformation` and its extended versions `ISecurityInformation2` and `ISecurityInformation3` to interact with Windows ACL UI components. These interfaces support retrieval and modification of security descriptors, enumeration of access rights, mapping generic access rights, and integration with the security property sheet.

Key functions and data flow components:

- **PhSecurityInformation_Create:** Factory function to allocate and initialize a `PhSecurityInformation` object, providing callbacks to open/close objects and get/set security descriptors.
- **PhEditSecurity / PhEditSecurityEx:** Functions that instantiate the security editor dialog, supporting optional custom callbacks for getting/setting security.
- **PhEditSecurityAdvanced:** Invokes the more detailed ACL editing UI, optionally on a dedicated thread (`PhEditSecurityAdvancedThread`) for responsiveness.
- **ISecurityInformation callbacks:** Implemented methods like `GetSecurity`, `SetSecurity`, `GetAccessRights`, `MapGeneric`, etc., provide detailed handling of security information and UI interactions.
- **Access Entries:** Per-object-type access masks and friendly names are defined in `secdata.c`, matching the specific access rights required.

```mermaid
flowchart TD
    subgraph "Code Entity Space"
        PSI["PhSecurityInformation struct"]
        VTable1["ISecurityInformationVtbl"]
        VTable2["ISecurityInformation2Vtbl"]
        VTable3["ISecurityInformation3Vtbl"]
        
        Create["PhSecurityInformation_Create()"]
        GetSec["PhSecurityInformation_GetSecurity()"]
        SetSec["PhSecurityInformation_SetSecurity()"]
        EditSec["PhEditSecurity()"]
        EditSecEx["PhEditSecurityEx()"]
    end

    subgraph "System UI Space"
        AclUI["aclui.dll Security UI"]
        PropPage["Security Property Page"]
        AdvDialog["Advanced Security Settings Dialog"]
    end

    Create --> PSI
    PSI --> VTable1
    PSI --> VTable2
    PSI --> VTable3
    
    VTable1 --> GetSec
    VTable1 --> SetSec
    
    EditSec --> Create
    EditSecEx --> Create
    PropPage --> GetSec
    AdvDialog --> SetSec
    AclUI --> PropPage
    AclUI --> AdvDialog
```

**Diagram: Security Editor Implementation Bridge**

The editor supports both standard and advanced editing modes, with an option (`PhEnableSecurityAdvancedDialog`) to select which UI path to display. The advanced mode uses Windows' `EditSecurityAdvanced` for a richer experience.

The generic mapping and access rights are determined based on the object type and are supplied to UI for ACE editing.

Sources: [phlib/secedit.c:13-231](), [phlib/include/seceditp.h:16-110](), [phlib/secdata.c:30-167]()

---

### SID and LSA Support

System Informer contains extended support for Security Identifiers (SIDs) and Local Security Authority (LSA) lookups to facilitate easier privilege and account management.

- Well-known SIDs, like `PhSeAdministratorsSid` and `PhSeEveryoneSid`, are used for defining security descriptor ACEs.
- LSA policy handles are cached and reused via `PhGetLookupPolicyHandle` (see `lsasup.c`) to optimize security-related queries.
- Functions like `PhLookupPrivilegeName` and `PhLookupPrivilegeValue` provide convenient translations between privilege names and values, encapsulating complex LSA logic.

This subsystem simplifies access control management and privilege lookups internally.

Sources: [phlib/lsasup.c:13-109](), [phlib/data.c:20-65](), [phlib/include/lsasup.h:20-100]()

---

## PhSvc: Privileged Helper Service

PhSvc is a system service running as SYSTEM that provides privileged operations on behalf of the main application. It encapsulates sensitive operations, such as process termination, service control, and command execution under different user credentials.

### LPC Port and Threading

PhSvc exposes an ALPC port named `\BaseNamedObjects\PhSvcApiPort` for interprocess communication.

- **Port Initialization:** The API port is created with a security descriptor granting full access to administrators and connect rights to everyone (ensuring restricted access for clients) [SystemInformer/phsvc/svcapiport.c:29-95]().
- **Thread Context TLS:** An index is allocated for storing thread-local context to keep track of the client handling each RPC request.
- **Worker Threads:** Multiple threads are spawned to receive and process incoming LPC messages (`PhSvcApiRequestThreadStart`), handling client connect, request, and disconnect messages.

### API Dispatch

- Incoming API requests are dispatched via an indexed dispatch table `PhSvcApiCallTable` to handler functions such as `PhSvcApiExecuteRunAsCommand`, `PhSvcApiControlProcess`, and others [SystemInformer/phsvc/svcapi.c:37-92]().
- The dispatcher validates API numbers and marshals input/output buffers, validating client memory pointers safely.
- Client context is managed during calls to enforce security and track state.

### Client Management

- Clients are represented by `PHSVC_CLIENT` objects, which encapsulate connection state, process handles, and security-related state [SystemInformer/phsvc/svcclient.c:25-130]().
- Reference counting and object deletion properly manage lifecycle, including event signals on client disconnect.
- Integrity levels of clients are checked to prevent low-integrity processes from abusing the service [SystemInformer/phsvc/svcapiport.c:205-232]().

### Request Validation and Buffer Probing

- Input parameters from client requests are validated and safely copied to server buffers by helper functions like `PhSvcCaptureBuffer`, `PhSvcCaptureString`, and `PhSvcCaptureSecurityDescriptor` [SystemInformer/phsvc/svcapi.c:120-268]() ensuring kernel-mode code does not trust user-mode pointers.

**Diagram: PhSvc Architecture**

```mermaid
flowchart TD
    ClientApp["System Informer (User Mode Client)"]
    IPC["LPC Communication<br/>(\\BaseNamedObjects\\PhSvcApiPort)"]
    PhSvcServer["PhSvc Service (SYSTEM)"]
    WorkerThread["PhSvcApiRequestThreadStart"]
    Dispatch["PhSvcDispatchApiCall()"]
    ClientCtx["PHSVC_CLIENT Context"]
    APIHandlers["API Call Handlers<br/>(PhSvcApi*)"]
    KernelDriver["KSystemInformer Driver<br/>(Kernel Mode, Optional)"]

    ClientApp -->|Send API Requests| IPC
    IPC --> PhSvcServer
    PhSvcServer --> WorkerThread
    WorkerThread --> ClientCtx
    ClientCtx --> Dispatch
    Dispatch --> APIHandlers
    APIHandlers -->|May invoke| KernelDriver
```

Sources: [SystemInformer/phsvc/svcapiport.c:15-95](), [SystemInformer/phsvc/svcapi.c:13-92](), [SystemInformer/phsvc/svcclient.c:12-130](), [SystemInformer/phsvc/clapi.c:13-125]()

---

## Windows Subsystem for Linux (WSL) Support and Signature Verification

### WSL Support (Summary)

System Informer supports interaction with Windows Subsystem for Linux (WSL) distributions, enabling path translation and command-line execution within the WSL environment. The codebase includes utilities to recognize WSL root file systems and translate paths accordingly to launch processes inside WSL.

Sources (referenced but not detailed in the provided files): [phlib/wslsup.c]

### Signature Verification

System Informer verifies digital signatures using Windows Authenticode methods:

- Uses `WinVerifyTrust` with the `WINTRUST_ACTION_GENERIC_VERIFY_V2` action for verifying signed binaries.
- Enumerates catalog files if direct signature is missing via `CryptCATAdminEnumCatalogFromHash`.
- Caches verification results in a hash table to prevent repeated expensive checks (`PhpVerifyCacheHashTable`) [phlib/verify.c:41-98]().

The verification mechanism provides detailed signature states (trusted, expired, revoked, etc.) and is integrated with UI to display signer information.

```mermaid
flowchart LR
    Verify["PhVerifyFile()"]
    CacheHit{"Cache Hit?"}
    WinTrustVerify["WinVerifyTrust()"]
    CatalogSearch["Catalog Enumeration"]
    UpdateCache["Update PhpVerifyCacheHashTable"]
    
    Verify --> CacheHit
    CacheHit --No--> WinTrustVerify
    WinTrustVerify --Unsigned--> CatalogSearch
    WinTrustVerify --> UpdateCache
    CatalogSearch --> UpdateCache
    UpdateCache --> CacheHit
```

Sources: [phlib/verify.c:10-123](), [phlib/include/verify.h:12-115]()

---

## Secure Named Pipe Communication

Named pipes used by System Informer are created with security in mind:

- Default ACL `PhDefaultNpAcl` is employed to restrict pipe access appropriately.
- Pipes are created using `PhCreatePipeEx` and `PhCreateNamedPipe` with impersonation level `SecurityAnonymous` to prevent elevation through pipe client impersonation [phlib/nativepipe.c:38-61](), [phlib/nativepipe.c:107-147]().

This prevents client processes from accessing or escalating privileges via named pipe communications.

Sources: [phlib/nativepipe.c:35-147]()

---

# Summary Diagram of Key Components and Concepts

```mermaid
flowchart TB
    subgraph "Security & Privilege Layer"
        SystemInformerApp["SystemInformer.exe"]
        PhSvcService["PhSvc Service (SYSTEM)"]
        KernelDriver["KSystemInformer Driver (Kernel)"]
    end
    
    subgraph "Security Descriptor Management"
        PhSecurityInformation["PhSecurityInformation Struct"]
        SecurityEditorUI["aclui.dll Security UI"]
    end

    subgraph "Privilege Escalation Tools"
        RunAsDialog["Run-As Dialog & Mechanism"]
        ElevatePrompt["Elevation Prompts (Task Dialog)"]
        PhSvcApiPort["PhSvc ALPC Port: \\BaseNamedObjects\\PhSvcApiPort"]
        KphApiPort["KPH API Port: \\KSystemInformerApi"]
    end

    SystemInformerApp -->|Direct access| PhSecurityInformation
    SystemInformerApp -->|Prompt & Elevate| ElevatePrompt
    ElevatePrompt --> RunAsDialog
    SystemInformerApp -->|LPC RPC| PhSvcApiPort
    PhSvcService -->|Performs elevated operations| KernelDriver
    KernelDriver -->|Kernel access| [OS Kernel Objects]

    PhSecurityInformation --> SecurityEditorUI

    note right of RunAsDialog: Run-As uses PhSvc for execution
```

**Diagram: System Informer Security and Privilege Escalation Conceptual Map**

Sources: Aggregate from [SystemInformer/actions.c](), [SystemInformer/runas.c](), [phlib/secedit.c](), [SystemInformer/phsvc/clapi.c](), [phlib/native.c]()

---

This section has detailed the core mechanisms System Informer uses to handle security descriptors and privilege escalation, including user-mode editing, helper service elevation via PhSvc, and ultimate authority through kernel driver communication. The combination of these layered defenses and flexible escalation ensures powerful yet secure operation even in complex, security-sensitive scenarios.

# End of Section 2.3

---

# Page: Core Library (phlib)

# Core Library (phlib)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [SystemInformer/SystemInformer.def](SystemInformer/SystemInformer.def)
- [SystemInformer/actions.c](SystemInformer/actions.c)
- [SystemInformer/extmgr.c](SystemInformer/extmgr.c)
- [SystemInformer/include/extmgr.h](SystemInformer/include/extmgr.h)
- [SystemInformer/include/extmgri.h](SystemInformer/include/extmgri.h)
- [SystemInformer/include/procgrp.h](SystemInformer/include/procgrp.h)
- [SystemInformer/runas.c](SystemInformer/runas.c)
- [SystemInformer/sdk/phdk.h](SystemInformer/sdk/phdk.h)
- [SystemInformer/sdk/readme.txt](SystemInformer/sdk/readme.txt)
- [phlib/basesup.c](phlib/basesup.c)
- [phlib/include/ph.h](phlib/include/ph.h)
- [phlib/include/phbase.h](phlib/include/phbase.h)
- [phlib/include/phbasesup.h](phlib/include/phbasesup.h)
- [phlib/include/phnative.h](phlib/include/phnative.h)
- [phlib/include/phnativeinl.h](phlib/include/phnativeinl.h)
- [phlib/include/phsup.h](phlib/include/phsup.h)
- [phlib/include/phutil.h](phlib/include/phutil.h)
- [phlib/native.c](phlib/native.c)
- [phlib/util.c](phlib/util.c)
- [tools/CustomSetupTool/CustomSetupTool.slnx](tools/CustomSetupTool/CustomSetupTool.slnx)

</details>



## Overview

The Core Library (`phlib`) is the foundational abstraction layer of System Informer. It provides a comprehensive set of type-safe wrappers around the Windows Native API, alongside key infrastructure such as reference-counted object management, core data structures (immutable strings, lists, hashtables), synchronization primitives, GUI utilities, and executable image parsing capabilities. All higher-level components — including the main application, plugins, and tools — rely on `phlib` for consistent, safe, and robust system interaction.

**Design highlights include:**

- **Type-safe reference counting:** Objects carry embedded type metadata and immutable string representations for thread safety [phlib/basesup.c:13-52]().
- **Automatic lifetime management:** Auto-pools automatically release objects within scope for easier resource management [phlib/include/phbase.h:1-53]().
- **Native API abstraction:** Simplifies usage of complex native NT APIs covering processes, threads, security, files, tokens, and more [phlib/native.c:1-228](), [phlib/include/phnative.h:1-180]().
- **GUI and DPI awareness:** Full DPI and theming support ensures consistent UI rendering on high-DPI monitors and enables custom controls [phlib/util.c:82-194](), [phlib/guisup.c:1-165]().

This page offers a top-level summary of the `phlib` library organization and its main functional areas. Detailed child pages further explain the subsystems:

- [Foundation: Memory, Threading, and Object Management](#3.1) — memory allocation, reference counting, string/list/hashtable implementations, threading, queued locks, providers, and work queues.
- [Native API Wrappers](#3.2) — NT API abstractions for process, thread, file, token, job, transaction management plus specialized helpers (sockets, pipes, services, LSA, WSL).
- [Utility and GUI Support](#3.3) — DPI handling, theming, fonts, UI utilities, tree controls, graphs, layout managers, and dark mode support.
- [Image Mapping and Analysis](#3.4) — PE and ELF parsing, export/import enumeration, relocations, CHPE metadata, image coherency checks, and symbol provider integration.

---

## Architecture and Layering

The `phlib` library resides at the middle layer between the Windows NT kernel and System Informer's higher-level application and plugins. It abstracts the complexity of native Windows APIs into safer, more manageable interfaces, alongside foundational data structures and utilities.

### Layered Architecture Overview

```mermaid
graph TB
    subgraph "Application Layer"
        SIMAIN["SystemInformer.exe - Main Application"]
        PLUGINS["Plugins<br/>(ExtendedTools, etc.)"]
        TOOLS["Tools<br/>(peview.exe, simcp.exe)"]
    end

    subgraph "phlib - Core Library"
        direction TB
        FOUNDATION["Foundation - Memory, Object Management, Threading<br/>`basesup.c`, `ref.c`"]
        NATIVE["Native API Wrappers<br/>Process, Thread, Security Wrappers<br/>`native.c`, `nativemodule.c`, `nativethread.c`"]
        UTILITY["Utility & GUI Support<br/>DPI awareness, Theming, Fonts, UI Controls<br/>`util.c`, `guisup.c`"]
        IMAGELIB["Image Mapping and Analysis<br/>PE/ELF Parsing, Symbol Providers<br/>`mapimg.c`, `mapldr.c`, `imgcoherency.c`"]

        FOUNDATION --> NATIVE
        FOUNDATION --> UTILITY
        FOUNDATION --> IMAGELIB
    end

    subgraph "phnt - Native API Headers"
        PHNT["Native NT API Headers<br/>`ntpsapi.h`, `ntexapi.h`, `ntioapi.h`, etc."]
    end

    subgraph "Windows NT Kernel"
        NTDLL["ntdll.dll - Native API"]
        KERNEL32["kernel32.dll - Win32 API"]
    end

    SIMAIN --> FOUNDATION
    SIMAIN --> NATIVE
    SIMAIN --> UTILITY
    PLUGINS --> FOUNDATION
    PLUGINS --> NATIVE
    TOOLS --> IMAGELIB

    NATIVE --> PHNT
    IMAGELIB --> PHNT
    UTILITY --> PHNT

    PHNT --> NTDLL
    PHNT --> KERNEL32
```

---

## File Organization

The source files of `phlib` are organized roughly into four major subsystems aligned with their responsibilities:

| Subsystem                  | Primary Files                                  | Responsibilities & Features                                           |
|----------------------------|-----------------------------------------------|----------------------------------------------------------------------|
| **Foundation Layer**        | `basesup.c`, `ref.c`                          | Memory allocation and deallocation, reference-counted objects, immutable strings, lists, hashtables, threading primitives (queued locks, events), auto-pools [phlib/basesup.c:13-52]() |
| **Native API Wrappers**     | `native.c`, `nativemodule.c`, `nativethread.c` | Wrappers around native NT APIs for process, thread, security, files, tokens, job objects, synchronization [phlib/native.c:1-228](), [phlib/include/phnative.h:1-180]() |
| **Utility and GUI Support** | `util.c`, `guisup.c`                          | DPI and window management helpers, theming, fonts, UI utilities such as TreeNew control and graph rendering, dark mode support [phlib/util.c:82-194](), [phlib/guisup.c:1-165]() |
| **Image Mapping & Analysis**| `mapimg.c`, `mapldr.c`, `imgcoherency.c`     | Parsing and analysis of PE/ELF executable formats, module enumeration, symbol integration, image consistency checks |

---

## Key Subsystems

### Foundation Layer — Memory, Threading, and Object Management

Provides core low-level services that underpin all other parts of `phlib`:

- **Memory Allocation:** `PhAllocate` wraps Windows heap APIs, ensuring all allocations come from a managed `phlib` heap. Page-based allocations use native virtual memory APIs [phlib/basesup.c:16-18]().
- **Reference-Counted Objects:** The system defines types such as `PH_STRING` for immutable strings and general-purpose objects with embedded reference counts and type info to guarantee thread safety and managed lifetime [phlib/basesup.c:23-29]() .
- **Data Structures:** Implements lists, pointer lists (with efficient free lists for constant-time insert/delete), and hashtables backed by contiguous arrays with power-of-two bucket counts for cache efficiency.
- **Threading Support:** High-level helpers simplify thread creation (`PhCreateThread*`), work queue management, and synchronization primitives (queued locks, events).
- **Auto-Pools:** Scope-based automatic object cleanup reduces manual reference counting and memory leaks.

For full details, consult [Foundation: Memory, Threading, and Object Management](#3.1).

---

### Native API Wrappers

Encapsulates complex native NT API calls into simpler, safer interfaces:

- **Process and Thread:** Functions like `PhOpenProcess`, `PhOpenThread`, and `PhOpenProcessWithQueryAccess` open handles with fallback access masks to maximize success, abstracting away syscall intricacies [phlib/native.c:39-128](), [phlib/include/phnative.h:122-180]().
- **Security Handling:** Includes functions to query and set object security (`PhGetObjectSecurity`, `PhSetObjectSecurity`) plus SACL merging and token attribute inspection.
- **File and Object Wrappers:** Supports opening and managing a variety of kernel objects like files, jobs, sections, transactions, handles.
- **Specialized Helpers:** Covers less-common object types such as sockets, pipes, services, LSA, and Windows Subsystem for Linux (WSL) helpers.

See [Native API Wrappers](#3.2) for an in-depth view.

---

### Utility and GUI Support

Supports System Informer's interface rendering and user experience improvements:

- **Window and Rectangle Management:** Utilities like `PhCenterWindow`, `PhAdjustRectangleToWorkingArea` ensure Windows are properly sized, positioned, and constrained to monitors [phlib/util.c:82-194]().
- **DPI and Theming:** Full per-monitor DPI awareness, Windows theming support, font management, and dark mode integration.
- **UI Controls:** Custom controls such as the `TreeNew` control and graphing components maintain consistent look and feel.
- **Message and String Utilities:** Formatting of messages, date/time, and other UI elements localized to system settings.

Refer to [Utility and GUI Support](#3.3) for full coverage.

---

### Image Mapping and Analysis

Enables detailed examination and validation of executable images:

- **File Parsing:** Supports both PE and ELF formats for in-depth header and section analysis.
- **Loader Entries and Image Sections:** Enumerates modules and internal sections for inspection and mapping.
- **Relocations and Metadata:** Extracts and interprets export/import tables, relocations, as well as CHPE metadata (Cross-architecture).
- **Symbol Provider Integration:** Bridges to external symbol providers for symbol resolution.
- **Image Validity Checks:** Detects modifications and discrepancies between disk and memory images to identify tampering or inconsistencies.

For comprehensive information, see [Image Mapping and Analysis](#3.4).

---

## How Subsystems Interact

`phlib` is architected in layers where foundational memory and object management is leveraged by native API wrappers and utility components, culminating in layered image analysis and UI frameworks.

```mermaid
graph TB
    subgraph "User Layer"
        APP["SystemInformer.exe, Plugins, Tools"]
    end

    subgraph "Specialized Features"
        IMAGE["Image Analysis - mapimg.c / imgcoherency.c"]
        GUI["GUI Support - guisup.c, util.c"]
        UTIL["Utilities - util.c (Messages, Formatting)"]
    end

    subgraph "System Interaction"
        NATIVE["Native API Wrappers - native.c, nativemodule.c"]
        LOADER["Loader Services - mapldr.c"]
    end

    subgraph "Primitives"
        SYNC["Synchronization Primitives - PH_QUEUED_LOCK, Events"]
        THREAD["Threading & Work Queues - PhCreateThread"]
    end

    subgraph "Foundation"
        MEMORY["Memory Management - PhAllocate"]
        OBJECT["Object System - PhCreateObject, Ref Counting"]
        DATA["Core Data Structures - PH_STRING, PH_LIST, PH_HASHTABLE"]
    end

    APP --> IMAGE
    APP --> GUI
    APP --> UTIL
    APP --> NATIVE

    IMAGE --> NATIVE
    IMAGE --> DATA
    GUI --> NATIVE
    GUI --> SYNC
    UTIL --> NATIVE
    UTIL --> DATA

    NATIVE --> SYNC
    NATIVE --> DATA
    LOADER --> NATIVE
    LOADER --> DATA

    SYNC --> OBJECT
    THREAD --> OBJECT

    DATA --> MEMORY
    OBJECT --> MEMORY
```

This dependency layout reflects a modular design ensuring that core services remain stable and consistent while specialized features and higher-level utilities adapt and build atop them.

---

## Integration with Main Application and Plugins

- The main System Informer executable initializes `phlib` very early during startup to prepare the foundational runtime environment [SystemInformer/main.c:62-84]().
- Message loops utilize `phlib`’s auto-pools for automatic memory management per UI message handled for efficient resource reuse [SystemInformer/main.c:218-228]().
- Action execution and elevation prompts leverage `phlib` functions for token attribute inspection and secure prompt display [SystemInformer/actions.c:153-187]().
- The Run As dialogs and other user interaction components are constructed using `phlib`’s dialog, thread, and security abstractions [SystemInformer/runas.c:14-24]().
- The dynamic plugin system communicates through `phlib` interfaces defined in the exports, maintaining consistency in object lifetime and system calls [SystemInformer/SystemInformer.def:22-254]().

---

## Summary

The Core Library (`phlib`) is a critical component providing unified mechanisms for safe native API usage, memory and object management, threading, GUI support, and executable image processing. It forms the core upon which all System Informer application elements are built, enabling consistent, stable, and extensible system analysis and interaction.

Explore the child pages to dive deeper into each subsystem:

- [Foundation: Memory, Threading, and Object Management](#3.1)  
- [Native API Wrappers](#3.2)  
- [Utility and GUI Support](#3.3)  
- [Image Mapping and Analysis](#3.4)

---

**Sources:**  
[phlib/basesup.c:13-52](), [phlib/native.c:1-228](), [phlib/include/phnative.h:1-180](), [phlib/util.c:82-194](), [phlib/guisup.c:1-165](), [SystemInformer/main.c:62-228](), [SystemInformer/actions.c:153-187](), [SystemInformer/runas.c:14-24](), [SystemInformer/SystemInformer.def:22-254]()

---

# Page: Foundation: Memory, Threading, and Object Management

# Foundation: Memory, Threading, and Object Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [SystemInformer/SystemInformer.def](SystemInformer/SystemInformer.def)
- [SystemInformer/actions.c](SystemInformer/actions.c)
- [SystemInformer/include/phfwddef.h](SystemInformer/include/phfwddef.h)
- [SystemInformer/phsvc/svcmain.c](SystemInformer/phsvc/svcmain.c)
- [SystemInformer/runas.c](SystemInformer/runas.c)
- [phlib/base64.c](phlib/base64.c)
- [phlib/basestring.c](phlib/basestring.c)
- [phlib/basesup.c](phlib/basesup.c)
- [phlib/format.c](phlib/format.c)
- [phlib/format_i.h](phlib/format_i.h)
- [phlib/format_std.cpp](phlib/format_std.cpp)
- [phlib/include/base64.h](phlib/include/base64.h)
- [phlib/include/dltmgr.h](phlib/include/dltmgr.h)
- [phlib/include/phbasesup.h](phlib/include/phbasesup.h)
- [phlib/include/phintrin.h](phlib/include/phintrin.h)
- [phlib/include/phnative.h](phlib/include/phnative.h)
- [phlib/include/phnativeinl.h](phlib/include/phnativeinl.h)
- [phlib/include/phsup.h](phlib/include/phsup.h)
- [phlib/include/phutil.h](phlib/include/phutil.h)
- [phlib/include/provider.h](phlib/include/provider.h)
- [phlib/include/queuedlock.h](phlib/include/queuedlock.h)
- [phlib/include/ref.h](phlib/include/ref.h)
- [phlib/include/workqueue.h](phlib/include/workqueue.h)
- [phlib/include/workqueuep.h](phlib/include/workqueuep.h)
- [phlib/native.c](phlib/native.c)
- [phlib/provider.c](phlib/provider.c)
- [phlib/queuedlock.c](phlib/queuedlock.c)
- [phlib/ref.c](phlib/ref.c)
- [phlib/sync.c](phlib/sync.c)
- [phlib/util.c](phlib/util.c)

</details>



This document provides an in-depth description of the foundation layer implemented in the `phlib` core library's `basesup.c` module. It covers the memory allocation wrappers, the object reference counting system, threading primitives, synchronization mechanisms, and primary data structures and patterns including strings, lists, hashtables, threading primitives, queued locks, providers, and work queues. The page also details key implementation strategies and data flow within this foundational support.

---

## Architecture Overview

The base support module in `phlib` exposes simplified, safe, and performant abstractions for common low-level operations including memory allocation, thread creation, synchronization, and object lifetime management. It wraps native NT API primitives and provides uniform interfaces for higher-level components.

```mermaid
graph TB
    subgraph "Application Layer"
        AppMem["Memory Allocation Requests"]
        AppThread["Thread Creation Requests"]
        AppSync["Synchronization Operations"]
        AppObj["Object Management"]
    end

    subgraph "phlib Base Support - basesup.c"
        HeapAlloc["PhAllocate\n(Heap Allocation) [phlib/basesup.c:236]"]
        PageAlloc["PhAllocatePage\n(Page Allocation) [phlib/basesup.c:324]"]
        ObjSys["Object System\n(PhCreateObject, ref counting) [phlib/ref.c:1]"]
        ThreadOps["Threading\n(PhCreateThread, PhpBaseThreadStart) [phlib/basesup.c:182]"]
        QueuedLock["PH_QUEUED_LOCK\n(Queued lock implementation) [phlib/queuedlock.c:1]"]
        FreeList["PH_FREE_LIST\n(Free list allocator) [phlib/basesup.c:1735]"]
        CallbackSys["PH_CALLBACK\n(Event callback system) [phlib/basesup.c:1852]"]
        StringObjs["PhString / PH_STRING\n(String objects with ref counting) [phlib/basestring.c]"]
        ListSys["PH_LIST / PH_POINTER_LIST\n(Dynamic and free-list backed lists) [phlib/basesup.c:70-150]"]
        HashtableSys["PH_HASHTABLE\n(Power-of-two bucket hashtable) [phlib/basesup.c:110-160]"]
        ProviderSys["Providers\n(Callback providers) [phlib/provider.c:1]"]
        WorkQueue["Work Queues\n(Thread pool work queues) [phlib/workqueuep.h]"]
    end

    subgraph "Windows NT Native API"
        RtlHeap["RtlAllocateHeap"]
        NtVirtMem["NtAllocateVirtualMemory"]
        NtThread["NtCreateThreadEx"]
        NtSync["SRWLock and native sync primitives"]
    end

    AppMem --> HeapAlloc
    AppMem --> PageAlloc
    AppThread --> ThreadOps
    AppSync --> QueuedLock
    AppObj --> ObjSys
    ObjSys --> HeapAlloc
    ObjSys --> FreeList
    ThreadOps --> NtThread
    HeapAlloc --> RtlHeap
    PageAlloc --> NtVirtMem
    QueuedLock --> NtSync
```

**Sources:** [phlib/basesup.c:13-136](), [phlib/include/phbasesup.h:18-23](), [phlib/ref.c:1-200]()

---

## Memory Allocation

### Heap-Based Allocation (`PhAllocate`)

The fundamental memory allocator `PhAllocate` is a thin wrapper around `RtlAllocateHeap` using the phlib's private heap handle. It is designed to enforce exception raising on out-of-memory conditions, thus avoiding NULL returns.

Key behavior:
- On memory exhaustion or allocation failure, `PhAllocate` raises a `STATUS_NO_MEMORY` exception instead of returning NULL.
- A safe variant `PhAllocateSafe` returns NULL instead of throwing, useful when callers want to handle allocation failure without exceptions.
- `PhFree` releases heap-allocated memory.
- `PhReAllocate` resizes existing heap blocks with exception guarantee on failure.

This design ensures that most client code can assume allocation success, simplifying error paths.

```mermaid
graph LR
    PhAllocate["PhAllocate(Size) [phlib/basesup.c:236]"] --> RtlAlloc["RtlAllocateHeap(PhHeapHandle)"]
    RtlAlloc -->|Success| Return["Return Allocated Memory"]
    RtlAlloc -->|Failure| Exception["Raise STATUS_NO_MEMORY Exception"]
```

**Sources:** [phlib/basesup.c:236-312](), [phlib/include/phbasesup.h:228-312]()

---

### Page-Based Allocation (`PhAllocatePage`)

For large or page-aligned memory needs, `PhAllocatePage` wraps `NtAllocateVirtualMemory` to allocate virtual memory pages with specified protection flags.

Details:
- Returns a zero-initialized memory region.
- Corresponding `PhFreePage` frees memory via `NtFreeVirtualMemory`.
- Used for buffers requiring page granularity and control over memory protection.

**Sources:** [phlib/basesup.c:324-373](), [phlib/include/phbasesup.h:324-373]()

---

## Object System and Reference Counting

The object management system offers a foundation for reference-counted objects with type-specific deletion handlers:

- Objects are allocated with initial reference count = 1.
- `PhReferenceObject` and `PhDereferenceObject` manipulate the reference count atomically.
- When the count reaches zero, the object's delete callback runs to release resources and free memory.
- Object types (`PH_OBJECT_TYPE`) define deletion procedures and optionally use free-lists for allocation efficiency.
- String objects (`PH_STRING`) contain embedded `PH_STRINGREF` and are immutable with mandatory null-termination.
- String sub-objects using slicing without copying were avoided to maintain this invariant.

Reference counting ensures deterministic object lifetime with thread safety.

```mermaid
sequenceDiagram
    participant App as Application
    participant ObjSys as Object System [phlib/ref.c]
    participant Heap as Heap Manager [phlib/basesup.c]

    App->>ObjSys: PhCreateObject(size, type)
    ObjSys->>Heap: PhAllocate(memory)
    ObjSys->>ObjSys: refcount = 1
    ObjSys-->>App: return object pointer

    App->>ObjSys: PhReferenceObject(object)
    ObjSys->>ObjSys: InterlockedIncrement(refcount)

    App->>ObjSys: PhDereferenceObject(object)
    ObjSys->>ObjSys: InterlockedDecrement(refcount)
    alt refcount == 0
        ObjSys->>ObjSys: Invoke delete procedure
        ObjSys->>Heap: PhFree(object memory)
    end
```

**Sources:** [phlib/ref.c:1-100](), [phlib/basesup.c:80-102](), [phlib/include/ref.h:1-50]()

---

## Auto Pools

Auto pools automate mass dereferencing of objects, simplifying memory management and avoiding leaks during complex flows:

- Objects added with `PhAutoDereferenceObject` are referenced when added.
- When the pool is drained or destroyed (`PhDrainAutoPool`, `PhDestroyAutoPool`), all objects in it are dereferenced.
- It provides exception-safe lifetime management by grouping references.

This facility enhances reliability in resource cleanup.

**Sources:** [phlib/ref.c:1-200]()

---

## Threading Support

Thread creation APIs wrap native NT threading primitives:

| Function             | Description                                              |
|----------------------|----------------------------------------------------------|
| `PhCreateThread`     | Creates a thread in the current process with default stack size |
| `PhCreateThreadEx`   | Similar but returns a thread handle                      |
| `PhCreateThread2`    | Simplified thread creation with no handle retrieval     |
| `PhQueueUserWorkItem`| Queues a work item for execution, integrating a thread pool |

All threads start in a wrapper function `PhpBaseThreadStart`, which initializes COM and debugging structures before calling the user thread function. Debug builds maintain global thread debug info using TLS and linked lists for diagnostics.

```mermaid
flowchart TD
    CreateThreadCall["App calls PhCreateThread()"]
    PhpBaseStart["PhpBaseThreadStart() - thread entry point"]
    UserStart["User-supplied thread routine"]

    CreateThreadCall --> PhpBaseStart
    PhpBaseStart --> UserStart
    UserStart --> Cleanup["Cleanup and Thread Exit"]
```

**Sources:** [phlib/basesup.c:180-208](), [phlib/include/phbasesup.h:50-96]()

---

## Synchronization Primitives

### Queued Lock (`PH_QUEUED_LOCK`)

`PH_QUEUED_LOCK` is implemented as a high-performance reader-writer lock. It generally wraps the Windows Slim Reader/Writer (SRW) lock for exclusive/shared acquisition modes. This lock is favored for fair and efficient protection of shared data structures.

Key functions manage acquiring and releasing exclusive or shared locks.

### Rundown Protection

Rundown protection primitives safeguard shared objects from being deleted while in use:

- `PhAcquireRundownProtection` tries to increment a usage count.
- `PhReleaseRundownProtection` decrements it.
- `PhWaitForRundownProtection` asynchronously waits for all active users to release, enabling safe shutdown.

**Sources:** [phlib/queuedlock.c:1-100](), [phlib/sync.c:1-150]()

---

## Data Structures

### Lists and Pointer Lists

- **PH_LIST**: Dynamic array of pointers (`PVOID`), resizes as needed.
- **PH_POINTER_LIST**: Pointer list that allows fast insertion/deletion using an internal free-list encoded by setting the lowest bit on free entries and storing the next free index in the higher bits. This offers constant-time operations at the cost of sparse packing.

The free list bit-flag strategy enables quick recycling of freed slots.

### Hashtable (`PH_HASHTABLE`)

- Implements a power-of-two bucket size resizing strategy.
- All entries stored contiguously in one array for spatial locality.
- Uses masking to map keys to buckets.
- Designed for storing pointers efficiently.
- Resizing involves rehashing entries into new buckets.

This provides a relatively compact, performant hash container used by various subsystems.

### Free List Allocator (`PH_FREE_LIST`)

A specialized allocator that keeps freed memory blocks in a thread-safe lock-free singly-linked list (S-list). When memory is requested, it tries to pop from this list first before calling `PhAllocate`. On free, blocks are pushed onto the list for future reuse.

```mermaid
flowchart LR
    FreeList[PH_FREE_LIST]
    AllocReq[Allocate Request]
    FreeReq[Free Request]

    AllocReq -->|Pop block| FreeList
    FreeReq -->|Push block| FreeList
    FreeList -->|If empty| CallPhAllocate["PhAllocate() Heap Call"]
```

This reduces fragmentation and allocation overhead for frequently allocated object sizes.

**Sources:** [phlib/basesup.c:70-160](), [phlib/basesup.c:1735-1850]()

---

## Callback System

The callback system supports thread-safe registration and invocation of event notification routines:

- Clients can `PhRegisterCallback` to a callback list.
- `PhUnregisterCallback` removes the subscription.
- `PhInvokeCallback` synchronously calls all registered callbacks in order.

The callbacks are maintained in a protected doubly-linked list, ensuring thread safety during registration and invocation.

**Sources:** [phlib/basesup.c:1852-2011]()

---

## Providers and Work Queues

Providers manage subscriptions for notification callbacks for various system components. The provider model orchestrates callback registration, invocation, and notification batching. This system is implemented primarily in `phlib/provider.c` (not shown here).

Work queues implement a thread pool that schedules and executes tasks asynchronously. This layer interacts closely with the threading primitives described earlier to efficiently manage concurrent background work. The work queue APIs are declared in `workqueuep.h` and implemented elsewhere.

---

# Summary Table of Key Functions by Category

| Category           | Function / Object            | Description                               | Location                    |
|--------------------|-----------------------------|-------------------------------------------|-----------------------------|
| Memory Allocation  | `PhAllocate`                 | Heap allocation with exception on failure | `phlib/basesup.c:236-312`  |
|                    | `PhAllocatePage`             | Page-based virtual memory allocation      | `phlib/basesup.c:324-373`  |
| Object Management  | `PhCreateObject`             | Create reference-counted object           | `phlib/ref.c:1`            |
|                    | `PhReferenceObject`          | Increment reference count                 | `phlib/ref.c`              |
|                    | `PhDereferenceObject`        | Decrement refcount and delete if zero    | `phlib/ref.c`              |
| Threading Support  | `PhCreateThread`             | Create a thread                           | `phlib/basesup.c:1161`     |
|                    | `PhpBaseThreadStart`         | Thread start function wrapper             | `phlib/basesup.c:180-208`  |
| Synchronization    | `PH_QUEUED_LOCK`             | Reader-writer queued lock                  | `phlib/queuedlock.c`       |
|                    | `PhAcquireRundownProtection` | Acquire rundown protection                 | `phlib/sync.c`             |
| Data Structures    | `PH_LIST` and `PH_POINTER_LIST` | Dynamic and free-list backed lists       | `phlib/basesup.c:70-150`   |
|                    | `PH_HASHTABLE`               | Hashtable with power-of-two bucket size   | `phlib/basesup.c:110-160`  |
|                    | `PH_FREE_LIST`               | Thread-safe free list allocator            | `phlib/basesup.c:1735-1850`|
| Callbacks           | `PhRegisterCallback`          | Register notification handler             | `phlib/basesup.c:1852-2011`|
| Providers           | Provider model               | Callback subscription management          | `phlib/provider.c`         |
| Work Queues         | Work queue system            | Thread pool task queue                      | `phlib/workqueuep.h`       |

---

# Bridging Natural Language to Code Entities

### 1. Memory & Object Management Overview Diagram

```mermaid
graph TB
    UserRequest["Application Memory Request"] --> PhAllocate_Func["PhAllocate()"]
    PhAllocate_Func --> RtlAllocateHeap_API["RtlAllocateHeap() (Native API)"]

    UserRequest --> PhAllocatePage_Func["PhAllocatePage()"]
    PhAllocatePage_Func --> NtAllocateVirtualMemory_API["NtAllocateVirtualMemory() (Native API)"]

    UserRequest --> ObjectCreate["PhCreateObject()"]
    ObjectCreate --> RefCounting["Reference Counting Mechanism"]
    RefCounting --> AutoPool["PhAutoDereferenceObject() / AutoPools"]

    RefCounting --> FreeListAlloc["PH_FREE_LIST Allocator"]

    AutoPool --> ObjectRelease["PhDereferenceObject()"]

    ObjectRelease --> PhFree["PhFree()"]
```

### 2. Threading & Synchronization Diagram

```mermaid
graph TB
    ThreadRequest["Request to spawn thread"] --> PhCreateThread_Func["PhCreateThread()"]
    PhCreateThread_Func --> PhpBaseThreadStart_Func["PhpBaseThreadStart()"]
    PhpBaseThreadStart_Func --> UserThreadFunc["User Thread Start Routine"]

    SyncOps["Application synchronization requests"] --> QueuedLock["PH_QUEUED_LOCK\n(queued RW lock)"]
    QueuedLock --> KernelSync["SRWLock and native primitives"]

    CallbackSystem["Event notification requests"] --> PhRegisterCallback["PhRegisterCallback()"]
    CallbackSystem --> PhInvokeCallback["PhInvokeCallback()"]

    WorkQueue["User work items"] --> WorkerThreads["Thread pool managed threads"]
    WorkerThreads --> PhpBaseThreadStart_Func
```

---

# Detailed Implementation Notes

- **Initialization**: `PhBaseInitialization` creates object types (`PhStringType`, `PhBytesType`, `PhListType`, `PhPointerListType`, `PhHashtableType`) and initializes free-lists and debugging TLS indices [phlib/basesup.c:136-168]().

- **Memory Allocation**: The heap handle for phlib is global. `PhAllocate` calls `RtlAllocateHeap` on this heap and raises on failure, simplifying error paths. `PhAllocateSafe` variant returns NULL [phlib/basesup.c:236-312](). Page allocations via `NtAllocateVirtualMemory` zero-initialize pages, suitable for large buffers [phlib/basesup.c:324-373]().

- **Strings**: Stored in `PH_STRING` objects containing an embedded string reference (`PH_STRINGREF`), always null-terminated, immutable after creation to support thread safety. Efficient substring operations via reference were avoided due to the null-termination design requirement [phlib/basestring.c] (not shown).

- **Lists**: `PH_LIST` is a simple resizable pointer array, while `PH_POINTER_LIST` manages free slots via bit-encoded free list, enabling O(1) insertion and deletion [phlib/basesup.c:70-150]().

- **Hashtable**: Uses prime-sized power-of-two bucket count selected from a predefined list. All entries are stored in one array, rehashed on resizing [phlib/basesup.c:110-160]().

- **Free List Allocator**: Uses atomic singly-linked list (S-list) to store freed memory blocks for reuse, reducing allocation overhead and fragmentation [phlib/basesup.c:1735-1850]().

- **Reference Counting**: Managed atomically with interlocked increments/decrements. The delete procedure calls free-list return if used or frees memory [phlib/ref.c:1-200](), [phlib/basesup.c:80-102]().

- **Auto Pools**: Hold references to objects and call dereference en masse on drain or destruction, facilitating exception-safe resource handling [phlib/ref.c:1-200]().

- **Thread Creation**: Functions `PhCreateThread`, `PhCreateThreadEx`, and `PhCreateThread2` wrap `NtCreateThreadEx` and related APIs. Entry point is `PhpBaseThreadStart` handling COM initialization and debugging in debug builds [phlib/basesup.c:180-208]().

- **Queued Locks**: `PH_QUEUED_LOCK` is a wrapper over native SRW locks that supports fair exclusive/shared locking used widely for synchronization [phlib/queuedlock.c:1-100]().

- **Rundown Protection**: Prevents object deletions while in use, implemented in `phlib/sync.c` with APIs to acquire, release, and wait for rundown completion [phlib/sync.c:1-150]().

- **Callback Mechanism**: Thread-safe registration/invocation with synchronization to avoid concurrent modification during iteration [phlib/basesup.c:1852-2011]().

- **Providers and Work Queues**: The provider abstraction handles subscriptions and event callback dispatch. Work queues provide thread pool task scheduling to distribute workloads across threads efficiently [phlib/provider.c:1-60](), [phlib/include/workqueue.h](), [phlib/include/workqueuep.h]().

---

# Summary

The `basesup.c` module furnishes the fundamental infrastructure for System Informer’s phlib library, abstracting NT native APIs for memory management, thread and synchronization primitives, and lifetime-managed objects with rich data structures such as strings, lists, and hashtables. The thread and synchronization primitives ensure high concurrency with safety. The callback and provider systems establish mechanisms for event handling, while work queues enable asynchronous processing. This foundation supports the higher-level application and kernel driver components efficiently and robustly.

---

**Sources:**  
- [phlib/basesup.c:13-193, 236-373, 1130-1333, 1735-2011]()  
- [phlib/include/phbasesup.h:1-270]()  
- [phlib/ref.c:1-200]()  
- [phlib/queuedlock.c:1-50]()  
- [phlib/sync.c:1-150]()  
- [phlib/provider.c:1-60]()  
- [phlib/include/phnative.h:1-255]()

---

# Page: Native API Wrappers

# Native API Wrappers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [SystemInformer.natvis](SystemInformer.natvis)
- [SystemInformer/SystemInformer.def](SystemInformer/SystemInformer.def)
- [SystemInformer/actions.c](SystemInformer/actions.c)
- [SystemInformer/colmgr.c](SystemInformer/colmgr.c)
- [SystemInformer/hidnproc.c](SystemInformer/hidnproc.c)
- [SystemInformer/hndlprp.c](SystemInformer/hndlprp.c)
- [SystemInformer/include/colmgr.h](SystemInformer/include/colmgr.h)
- [SystemInformer/include/hidnproc.h](SystemInformer/include/hidnproc.h)
- [SystemInformer/ntobjprp.c](SystemInformer/ntobjprp.c)
- [SystemInformer/runas.c](SystemInformer/runas.c)
- [SystemInformer/srvprp.c](SystemInformer/srvprp.c)
- [phlib/appresolver.c](phlib/appresolver.c)
- [phlib/appruntime.c](phlib/appruntime.c)
- [phlib/basesup.c](phlib/basesup.c)
- [phlib/error.c](phlib/error.c)
- [phlib/hndlinfo.c](phlib/hndlinfo.c)
- [phlib/include/appresolver.h](phlib/include/appresolver.h)
- [phlib/include/appresolverp.h](phlib/include/appresolverp.h)
- [phlib/include/hndlinfo.h](phlib/include/hndlinfo.h)
- [phlib/include/lsasup.h](phlib/include/lsasup.h)
- [phlib/include/phafd.h](phlib/include/phafd.h)
- [phlib/include/phbasesup.h](phlib/include/phbasesup.h)
- [phlib/include/phnative.h](phlib/include/phnative.h)
- [phlib/include/phnativeinl.h](phlib/include/phnativeinl.h)
- [phlib/include/phsup.h](phlib/include/phsup.h)
- [phlib/include/phutil.h](phlib/include/phutil.h)
- [phlib/include/svcsup.h](phlib/include/svcsup.h)
- [phlib/include/wslsup.h](phlib/include/wslsup.h)
- [phlib/lsasup.c](phlib/lsasup.c)
- [phlib/native.c](phlib/native.c)
- [phlib/nativesocket.c](phlib/nativesocket.c)
- [phlib/svcsup.c](phlib/svcsup.c)
- [phlib/util.c](phlib/util.c)
- [phlib/wslsup.c](phlib/wslsup.c)
- [phnt/include/ntafd.h](phnt/include/ntafd.h)

</details>



This page documents the native API wrapper functions provided primarily by the `phlib/native.c` module. These wrappers abstract the raw Windows NT Native API calls into safer, more convenient, and consistent interfaces. They handle memory allocations, error management, kernel driver fallbacks, and advanced logic not available in the raw NT API. The wrappers cover a wide range of system resources including processes, threads, security, files, tokens, keys, jobs, transactions, and provide specialized helpers for sockets, pipes, modules, LSA, WSL, services, and handle information.

For foundational NT API definitions, consult the `phnt` headers and the `phlib/include/phnative.h` collection. For related utility functions and GUI support, see the [Utility and GUI Support (3.3)](3.3) page.

---

## Architecture Overview

The native API wrappers serve as a bridge between the low-level NT Native APIs and the higher-level library and application code within System Informer. They enable uniform access patterns, support kernel-mode fallbacks via KSystemInformer, and relaxed access handling.

```mermaid
graph TB
    subgraph "System_Informer_Application"
        MainApp["Main Application Code<br/>main.c, actions.c"]
        Providers["Providers System<br/>procprv.c, srvprv.c"]
    end
    
    subgraph "phlib_Core_Library"
        NativeWrappers["Native API Wrappers<br/>native.c, nativethread.c, nativefile.c, nativesocket.c, nativejob.c, nativetoken.c"]
        Util["Utility & GUI Support<br/>util.c, guisup.c"]
        BaseSup["Base Support<br/>basesup.c"]
        HandleInfo["Handle Information Helpers<br/>hndlinfo.c"]
        LsaHelpers["LSA Helpers<br/>lsasup.c"]
        WslHelpers["WSL Helpers<br/>wslsup.c"]
        ServiceHelpers["Service Helpers<br/>svcsup.c"]
    end
    
    subgraph "phnt_NT_API_Definitions"
        NtHeaders["NT Headers Collection<br/>ntpsapi.h, ntseapi.h, ntexapi.h, phnet.h"]
        NtFunctions["NT System Calls<br/>NtOpenProcess, NtQueryInformationToken, NtCreateFile ..."]
    end
    
    subgraph "Kernel_Driver_Layer"
        KsiDriver["KSystemInformer Driver<br/>ksi.sys"]
    end

    MainApp --> NativeWrappers
    Providers --> NativeWrappers
    NativeWrappers --> Util
    NativeWrappers --> HandleInfo
    NativeWrappers --> LsaHelpers
    NativeWrappers --> WslHelpers
    NativeWrappers --> ServiceHelpers
    NativeWrappers --> NtFunctions
    NtFunctions --> NtHeaders
    NtFunctions --> KsiDriver
```

This layered architecture simplifies use of complex NT APIs and enables advanced features such as access escalation and querying kernel-level information unavailable through user-mode APIs.

**Sources:**  
[phlib/native.c:1-235]()  
[phlib/include/phnative.h:1-180]()  
[phlib/hndlinfo.c:1-230]()  
[phlib/lsasup.c:1-242]()  
[phlib/wslsup.c:1-216]()  
[phlib/svcsup.c:1-218]()  
[phlib/nativethread.c:1-259]()  


---

## Process and Thread Operations

The wrappers for process and thread management provide a standardized approach to opening handles with desired access. They implement fallback strategies using kernel driver support (KSystemInformer) to handle access denials gracefully.

### Key Functions Overview

| Function                      | Description                                      | Implementation Notes                                    |
|------------------------------|------------------------------------------------|--------------------------------------------------------|
| `PhOpenProcess`               | Opens a process handle with specified access   | Calls `NtOpenProcess` with kernel-level fallback via `KphOpenProcess` if access denied [phlib/nativethread.c:29-70]()  |
| `PhOpenProcessWithQueryAccess` | Tries opening process handle with query access | Attempts `PROCESS_QUERY_INFORMATION` then falls back to `PROCESS_QUERY_LIMITED_INFORMATION` [phlib/include/phnative.h:144-180]() |
| `PhOpenThread`                | Opens a thread handle similarly with fallback  | Uses `NtOpenThread` and kernel driver fallback [phlib/nativethread.c:29-84]()  |
| `PhOpenThreadProcess`         | Opens the owning process for a thread           | Resolves thread info, then opens process client ID [phlib/nativethread.c:188-234]() |
| `PhGetThreadBasicInformation`| Retrieves basic thread info                       | Wrapper for `NtQueryInformationThread` [phlib/nativethread.c:243-255]() |

### Data Flow: Opening a Thread Handle

```mermaid
graph LR
    Caller["Caller Requests Thread Handle"]
    NtOpenThread["NtOpenThread"]
    KphOpenThreadFallback["Fallback: KphOpenThread (Kernel driver)"]

    Caller --> NtOpenThread
    NtOpenThread -->|Success| Caller
    NtOpenThread -->|STATUS_ACCESS_DENIED| KphOpenThreadFallback
    KphOpenThreadFallback --> Caller
```

These wrappers ensure compatibility and leverage kernel-mode resident driver capabilities when standard access restrictions apply.

**Sources:**  
[phlib/nativethread.c:29-84]()  
[phlib/include/phnative.h:122-180]()  


---

## Security Descriptor Management

System Informer includes robust helpers for security descriptor manipulation, including reading, setting, and merging SACLs with fine control.

### Core Security Wrappers

- **PhGetObjectSecurity**: Reads security descriptor of an object safely by allocating an appropriately sized buffer, retrying if initial buffer is too small. Uses `NtQuerySecurityObject` internally.  
- **PhSetObjectSecurity**: Sets the security descriptor on an object via `NtSetSecurityObject`.  
- **PhMergeSystemAcls**: Implements an intelligent merge operation that keeps ACEs not covered by an overlay and replaces others from a higher-level SACL.

### Sample Merge SACLs Data Flow

```mermaid
graph TB
    LowerSacl["Lower SACL (existing)"]
    HigherSacl["Higher SACL (overlaid)"]
    MergedSacl["Merged SACL"]
    SetSecurity["PhSetObjectSecurity Call"]

    LowerSacl --> MergedSacl
    HigherSacl --> MergedSacl
    MergedSacl --> SetSecurity
```

This method is essential for managing audit controls, trust labels, and mandatory labels effectively.

**Sources:**  
[phlib/native.c:137-210]()  
[phlib/include/phnative.h:72-86]()  


---

## Environment Variable Iteration and Access

Wrappers in native.c expose detailed enumeration and querying of environment variables for local and remote processes by parsing the PEB and the remote environment block.

### Functions Involved

- `PhEnumProcessEnvironmentVariables` — Enumerates environment variables for a given process, reading the environment block from memory.  
- `PhGetProcessEnvironment` — Retrieves the remote environment block by reading process memory at the address pointed by the PEB.  
- `PhQueryEnvironmentVariable` and `PhSetEnvironmentVariable` — Query or create variables within environment block strings.

### Environment Variable Data Flow

```mermaid
graph LR
    ProcessHandle["Process Handle"]
    NtQueryPEB["NtQueryInformationProcess (ProcessBasicInformation)"]
    RemoteEnvBlock["Read Environment Block Memory"]
    ParseVariables["Parse Double-Null Terminator Strings"]

    ProcessHandle --> NtQueryPEB
    NtQueryPEB --> RemoteEnvBlock
    RemoteEnvBlock --> ParseVariables
```

This approach abstracts away raw memory reading and parsing complexities for clients wanting environment details.

**Sources:**  
[phlib/native.c:506-761]()  
[phlib/include/phnative.h:483-597]()  


---

## Token Information Queries and Fixed Buffer Pattern

The library extensively wraps token information queries, including user, groups, owner, privileges, integrity levels, and other attributes.

### Design Pattern: Fixed Embedded Buffer for Common Token Info

Token info structs like `PH_TOKEN_USER` embed a buffer large enough for the SID to avoid additional allocations:

```c
typedef struct _PH_TOKEN_USER
{
    TOKEN_USER TokenUser;
    UCHAR Buffer[SECURITY_MAX_SID_SIZE];
} PH_TOKEN_USER, *PPH_TOKEN_USER;
```

This pattern provides efficient handling of frequently queried token attributes like User or Owner without separate allocations.

### Selected Token Query Functions:

| Function               | Return Type / Structure         | Notes                                  |
|------------------------|-------------------------------|----------------------------------------|
| `PhGetOwnTokenAttributes` | `PH_TOKEN_ATTRIBUTES`         | Fast query on current process token [phlib/include/phnative.h:112-117]() |
| `PhGetTokenUser`        | `PH_TOKEN_USER`                | Fixed-size SID embedded [phlib/include/phnative.h:790-820]() |
| `PhGetTokenGroups`      | `TOKEN_GROUPS`                 | Allocates variable buffer             |
| `PhGetTokenPrivileges`  | `TOKEN_PRIVILEGES`             | Standard privilege enumeration        |

These wrappers simplify querying sensitive token information consistently across processes.

**Sources:**  
[phlib/native.c:3600-4800]() (approximate token query sections)  
[phlib/include/phnative.h:790-1006]()  


---

## Specialized Native Helpers

### Unloaded DLL Tracking

`PhGetProcessUnloadedDlls` enumerates recently unloaded DLLs for a process by reading thread-local storage locations associated with `RtlGetUnloadEventTraceEx`. It exploits the consistency of `ntdll.dll` mapping base addresses across processes to calculate precise read offsets remotely.

### ETW Trace Control Wrappers

Event Tracing for Windows control is wrapped for uniform usage:  

- `PhTraceControl` - calls `NtTraceControl` with provided control codes.  
- `PhTraceControlVariableSize` - implements the common two-step variable buffer pattern: first querying the needed buffer size, allocating, then retry.

---

## Job Object Management Wrappers

Wrappers handle opening and querying job objects, including process IDs associated with jobs and extended limits.

### Important Functions

- `PhOpenJobObject` - Opens a job handle.  
- `PhGetJobProcessIdList` - Retrieves a list of process IDs in a job, handling buffer size adjustments.  
- `PhGetJobExtendedLimits` - Queries extended limit information of the job.

### Job Object Operation Flow

```mermaid
graph TB
    OpenJob["PhOpenJobObject"]
    NtOpenJob["NtOpenJobObject"]
    QueryPidList["PhGetJobProcessIdList"]
    QueryLimits["PhGetJobExtendedLimits"]
    NtQueryJob["NtQueryInformationJobObject"]

    OpenJob --> NtOpenJob
    QueryPidList --> NtQueryJob
    QueryLimits --> NtQueryJob
```

This structure shows consistent use of NT API calls with fallback and buffer management.

**Sources:**  
[phlib/native.c:1050-1177]()  
[phlib/include/phnative.h:761-796]()  


---

## Inlined Native Wrappers

For performance-critical wrappers that simply forward to underlying NT API calls, inlined functions reside in `phlib/include/phnativeinl.h`. Samples include:

- `PhGetSectionBasicInformation` wraps `NtQuerySection`.  
- `PhGetSemaphoreBasicInformation` wraps `NtQuerySemaphore`.  
- `PhGetSystemUptime` reads uptime from system info queries.  
- `PhWaitForSingleObject` wraps `NtWaitForSingleObject` with a timeout in milliseconds.

Inlining reduces call overhead for these simple common operations.

**Sources:**  
[phlib/include/phnativeinl.h:20-256]()  


---

## Key Design Patterns in the Native Wrappers

System Informer native wrappers follow several recurring patterns to enhance reliability and ease of use:

1. **Best Available Access:**  
   Wrappers attempt to open handles with the desired access rights (e.g., `PROCESS_QUERY_INFORMATION`) and gracefully fallback to limited access (e.g., `PROCESS_QUERY_LIMITED_INFORMATION`) if denied. This is essential for compatibility.

2. **Variable-Size Buffer Pattern:**  
   Functions that require buffers expect an initial call with a small stack buffer that may fail with `STATUS_BUFFER_TOO_SMALL`. Upon receipt, the wrapper allocates a buffer of the indicated size and re-issues the call, freeing the buffer on error or success.

3. **Handle Validation:**  
   The inline function `PhIsNullOrInvalidHandle` detects both handles that are `NULL` and `INVALID_HANDLE_VALUE` (-1), accommodating inconsistent handle usage by Windows APIs.

---

## Summary Table of Wrappers by Category

| Category                        | Representative Functions                                       | Implementation Details                          |
|--------------------------------|---------------------------------------------------------------|------------------------------------------------|
| **Process and Thread**          | `PhOpenProcess`, `PhOpenThread`, `PhGetThreadBasicInformation` | Open with fallback access, query info wrappers  |
| **Security Descriptors**        | `PhGetObjectSecurity`, `PhSetObjectSecurity`, `PhMergeSystemAcls` | Query, set, and merge SACLs                     |
| **Environment Variables**       | `PhGetProcessEnvironment`, `PhEnumProcessEnvironmentVariables` | Remote env block parsing                        |
| **Token Queries**               | `PhGetTokenUser`, `PhGetOwnTokenAttributes`, `PhGetTokenGroups` | Fixed buffer optimization, variable size handles  |
| **File and Key Objects**        | `PhCreateFileWin32Ex`, `PhOpenKey`                            | NtCreateFile and NtOpenKey wrappers             |
| **Job Objects**                 | `PhOpenJobObject`, `PhGetJobProcessIdList`                    | Access and variable buffer queries              |
| **Socket and Pipe Helpers**     | Helpers in `nativesocket.c`, `phafd.h`                        | AFD socket and pipe query helpers                |
| **LSA Helpers**                 | `PhOpenLsaPolicy`, `PhLookupPrivilegeName`                    | LSA native security wrappers                     |
| **WSL Path Helpers**            | `PhGetWslDistributionFromPath`, `PhGetWslDistributionCommandLine` | WSL path and command line abstractions           |
| **Service Helpers**             | `PhGetServiceManagerHandle`, `PhEnumServices`                 | SCM query and control abstractions               |
| **Handle Information Helpers** | Functions in `hndlinfo.c`                                     | Query object types, rights, ownership            |

---

This comprehensive set of native wrappers comprises a critical subsystem within System Informer's core library, enabling safe and consistent interaction with native Windows internals from user-mode and kernel-mode contexts.

**Sources Summary:**  
- [phlib/native.c:1-235]()  
- [phlib/nativethread.c:1-259]()  
- [phlib/nativefile.c:1-178]()  
- [phlib/hndlinfo.c:1-230]()  
- [phlib/lsasup.c:1-242]()  
- [phlib/wslsup.c:1-216]()  
- [phlib/svcsup.c:1-218]()  
- [phlib/include/phnative.h:1-180]()  
- [phlib/include/phnativeinl.h:20-256]()  
- [phlib/basesup.c:236-238]()

---

# Page: Utility and GUI Support

# Utility and GUI Support

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [SystemInformer/delayhook.c](SystemInformer/delayhook.c)
- [SystemInformer/include/notifico.h](SystemInformer/include/notifico.h)
- [SystemInformer/include/notificop.h](SystemInformer/include/notificop.h)
- [SystemInformer/notifico.c](SystemInformer/notifico.c)
- [phlib/colorbox.c](phlib/colorbox.c)
- [phlib/data.c](phlib/data.c)
- [phlib/directdraw.cpp](phlib/directdraw.cpp)
- [phlib/emenu.c](phlib/emenu.c)
- [phlib/extlv.c](phlib/extlv.c)
- [phlib/graph.c](phlib/graph.c)
- [phlib/graphprp.c](phlib/graphprp.c)
- [phlib/graphscroll.c](phlib/graphscroll.c)
- [phlib/guisup.c](phlib/guisup.c)
- [phlib/guisuplistview.cpp](phlib/guisuplistview.cpp)
- [phlib/hexedit.c](phlib/hexedit.c)
- [phlib/include/emenu.h](phlib/include/emenu.h)
- [phlib/include/graph.h](phlib/include/graph.h)
- [phlib/include/graphprp.h](phlib/include/graphprp.h)
- [phlib/include/graphscroll.h](phlib/include/graphscroll.h)
- [phlib/include/guisup.h](phlib/include/guisup.h)
- [phlib/include/guisupp.h](phlib/include/guisupp.h)
- [phlib/include/guisupview.h](phlib/include/guisupview.h)
- [phlib/include/phdata.h](phlib/include/phdata.h)
- [phlib/include/searchbox.h](phlib/include/searchbox.h)
- [phlib/include/searchmatch.h](phlib/include/searchmatch.h)
- [phlib/include/strsrch.h](phlib/include/strsrch.h)
- [phlib/include/tabnew.h](phlib/include/tabnew.h)
- [phlib/include/tabnewp.h](phlib/include/tabnewp.h)
- [phlib/include/thirdparty.h](phlib/include/thirdparty.h)
- [phlib/include/treenew.h](phlib/include/treenew.h)
- [phlib/include/treenewp.h](phlib/include/treenewp.h)
- [phlib/searchbox.c](phlib/searchbox.c)
- [phlib/searchmatch.c](phlib/searchmatch.c)
- [phlib/strsrch.c](phlib/strsrch.c)
- [phlib/tabnew.c](phlib/tabnew.c)
- [phlib/theme.c](phlib/theme.c)
- [phlib/treenew.c](phlib/treenew.c)
- [tools/peview/delayhook.c](tools/peview/delayhook.c)
- [tools/peview/ehcontprp.c](tools/peview/ehcontprp.c)
- [tools/peview/strings.c](tools/peview/strings.c)

</details>





This page documents the utility functions and GUI support infrastructure provided by `phlib/guisup.c` and related modules, including DPI awareness, theming, font management, UI utilities, the custom `TreeNew` control, graphs, layout management, and dark mode support. These components enable rich and responsive GUI features for the System Informer application.

## Overview

The utility and GUI support layer consists primarily of two source files:

- **`phlib/guisup.c`** (and its header `guisup.h`): Implements GUI support such as DPI awareness initialization, font management, theming APIs, window property/context cache, icon caching, and helper UI utilities. It also dynamically loads and caches pointers to optional Windows API functions for modern GUI features such as per-monitor DPI, theme drawing, and dark mode support.

- **`phlib/treenew.c`** (and headers `treenew.h` / `treenewp.h`): Implements the `TreeNew` UI control, a custom high-performance tree view with columns, crafted for efficient rendering and flexible input handling with DPI scaling and dark mode theming.

Additionally, the theming and dark mode support is extensively implemented in `phlib/theme.c`, which subclasses common Windows controls and applies custom drawing and color management.

Graphs and layout management utilities are supported via `phlib/graph.c` (documented elsewhere) but leveraged here as part of the GUI suite.

---

## 1. DPI Awareness and Scaling

### DPI Initialization and Dynamic Loading

The GUI support layer initializes DPI awareness by dynamically resolving DPI-related APIs at runtime during `PhGuiSupportInitialization()` (`phlib/guisup.c:115-163`). This includes functions such as:

- `GetDpiForWindow`
- `GetDpiForMonitor`
- `GetDpiForSystem`
- `SystemParametersInfoForDpi`

These APIs are loaded from system DLLs (`user32.dll` and `shcore.dll`) based on OS support (Windows 8.1+). Optional onwards-compatible theme APIs such as `OpenThemeDataForDpi` are also resolved from `uxtheme.dll`.

```mermaid
graph TB
    subgraph "Dynamic DPI & Theme API Loading (PhGuiSupportInitialization)"
        UXThemeDLL["Load uxtheme.dll"]
        ShcoreDLL["Load shcore.dll"]
        GetDpiForMonitor["Resolve GetDpiForMonitor"]
        GetDpiForWindow["Resolve GetDpiForWindow"]
        GetDpiForSystem["Resolve GetDpiForSystem"]
        SystemParametersInfoForDpi["Resolve SystemParametersInfoForDpi"]
        ThemeAPIs["Resolve theme drawing & dark mode APIs"]
    end
```

This runtime dynamic loading enables graceful fallback on older Windows versions while using modern GUI features where available. Additionally, internal structures such as window callback FLS indexes and shared icon caches are initialized.

### DPI Querying and Scaling Functions

For DPI aware layout and rendering, the library provides key functions:

- `PhGetWindowDpi(HWND hwnd)` uses queried DPI from `GetDpiForWindow` or falls back to monitor or system DPI.

- `PhGetSystemDpi()` returns the cached system DPI value.

- `PhScaleToDisplay(LONG value, LONG dpi)` converts a value from the default 96 DPI logical size to physical pixels in the given DPI.

- `PhScaleToDefault(LONG value, LONG dpi)` converts a physical size back to logical 96 DPI units.

The cached system DPI value also influences global metrics such as `PhSmallIconSize` and `PhLargeIconSize` to adapt UI element sizes per monitor scale.

```mermaid
graph LR
    PhGetWindowDpi["PhGetWindowDpi(hwnd)"]
    GetDpiForWindow["GetDpiForWindow(hwnd)"]
    GetDpiForMonitor["GetDpiForMonitor(monitor)"]
    PhSystemDpi["Cached System DPI"]
    PhScaleToDisplay["PhScaleToDisplay(value, dpi)"]
    PhScaleToDefault["PhScaleToDefault(value, dpi)"]

    PhGetWindowDpi --> GetDpiForWindow
    PhGetWindowDpi --> GetDpiForMonitor
    PhGetWindowDpi --> PhSystemDpi
    PhScaleToDisplay --> PhSystemDpi
    PhScaleToDefault --> PhSystemDpi
```

Sources: [phlib/guisup.c:115-163](), [phlib/guisup.c:600-670](), [phlib/include/guisup.h:582-610]()

---

## 2. Font Management

The framework manages several globally used fonts to support various UI elements:

| Variable Name        | Usage                              | Initialization Function               |
|---------------------|----------------------------------|-------------------------------------|
| `PhApplicationFont` | Main application UI font          | `PhInitializeFont()`                 |
| `PhTreeWindowFont`  | Font used by the `TreeNew` control| `PhCreateTreeWindowFont()`           |
| `PhMonospaceFont`   | Fixed-width font (e.g., hex views)| `PhInitializeMonospaceFont()`        |

Fonts are DPI-aware, scaled appropriately to the window DPI. The font quality (`PhFontQuality`) determines rendering style (e.g., ClearType).

Fonts are created via internal wrappers that build a `LOGFONT` structure with correct heights and parameters. They are managed globally and can be assigned to windows or controls.

```mermaid
graph LR
    FontInit["Font Initialization Routine"]
    PhInitializeFont["PhInitializeFont(WindowDpi)"]
    PhCreateTreeWindowFont["PhCreateTreeWindowFont(WindowDpi)"]
    PhInitializeMonospaceFont["PhInitializeMonospaceFont(WindowDpi)"]
    PhApplicationFont["PhApplicationFont"]
    PhTreeWindowFont["PhTreeWindowFont"]
    PhMonospaceFont["PhMonospaceFont"]

    FontInit --> PhInitializeFont --> PhApplicationFont
    FontInit --> PhCreateTreeWindowFont --> PhTreeWindowFont
    FontInit --> PhInitializeMonospaceFont --> PhMonospaceFont
```

Sources: [phlib/guisup.c:59-62](), [phlib/guisup.c:300-430]()

---

## 3. Theming and Dark Mode Support

### Theme DLL and Function Resolution

The library dynamically loads `uxtheme.dll` on initialization (`PhGuiSupportInitialization()`) and resolves theme-related functions supporting theming and dark mode features. Resolved functions include:

- Theme data management: `OpenThemeData`, `OpenThemeDataForDpi`, `CloseThemeData`, `SetWindowTheme`
- Theme state queries: `IsThemeActive`, `IsAppThemed`, `IsThemePartDefined`, `IsThemeBackgroundPartiallyTransparent`
- Theme drawing: `DrawThemeBackground`, `DrawThemeBackgroundEx`, `DrawThemeParentBackground`
- Dark mode APIs (Windows 10 RS5 and later): `AllowDarkModeForWindow`, `IsDarkModeAllowedForWindow`
- New theme class support (`GetThemeClass`) on Windows 11+

These pointers are stored in function pointer variables and wrapped for higher level use.

### Dark Mode Activation

Dark mode support is enabled via undocumented or late-bound APIs such as `SetPreferredAppMode` and subtler window theme adjustments. The system sets the preferred app mode to dark and applies dark mode selectively to windows using:

- `PhSetWindowTheme()` to switch themes on controls/windows.

- `PhWindowThemeSetDarkMode()` to enable dark mode on specific windows.

This approach enables consistent dark-themed UI painting even on older Windows where native dark mode support is limited or missing.

### Control Subclassing and Custom Painting

The `phlib/theme.c` module subclasses common Windows controls to paint with themes and dark mode support:

- Tab controls (`PhpThemeWindowTabControlWndSubclassProc`)
- Combo boxes (`PhpThemeWindowComboBoxControlSubclassProc`)
- Edit controls with custom borders and hot tracking (`PhpThemeWindowEditThemeChanged`)
- Group boxes, progress bars, and status bars

Subclass procedures intercept window messages like `WM_PAINT`, `WM_MOUSEMOVE`, and theme change notifications to draw with buffered painting (`BufferedPaint`) and to maintain visual consistency.

```mermaid
graph TD
    LoadThemeDLL["Load uxtheme.dll (guisup.c)"]
    ResolveThemeFuncs["Resolve Theme & Dark Mode Functions"]
    EnableDarkMode["Call SetPreferredAppMode & Enable Dark Mode"]
    SubclassControls["Subclass Windows Controls (tabs, edit, combo, etc.)"]
    PaintBackground["Custom Buffered Painting & Theme Drawing"]

    LoadThemeDLL --> ResolveThemeFuncs --> EnableDarkMode
    EnableDarkMode --> SubclassControls --> PaintBackground
```

Sources: [phlib/guisup.c:115-163](), [phlib/theme.c:93-245]()

---

## 4. Window and UI Utilities

The GUI support layer offers utilities which manage window properties and resources:

- **Window Context Hashtable:** Internally, the system uses a hash table indexed by `HWND` to store and retrieve arbitrary per-window contexts efficiently via FLS callbacks (`PhWindowFlsCallback`).

- **Shared Icon Cache:** A global hash table and queued lock for caching icon handles to reduce duplication and improve performance.

- **Device Context Helpers:** Wrappers around `GetDCEx` and `ReleaseDC` perform DPI-aware device context retrieval.

- **Stock Object Wrappers:** `PhGetStockObject()` and related macros provide easy access to stock pens, brushes, and fonts.

These utilities are initialized and managed during `PhGuiSupportInitialization()` to ensure thread-safe, multi-window consistent state.

Sources: [phlib/guisup.c:26-130](), [phlib/guisup.h:110-210]()

---

## 5. The TreeNew Control

### Overview

`TreeNew` is a custom owner-drawn tree view control with column support, designed from the ground up rather than wrapping the Windows list view. It offers:

- High performance for large datasets with virtualized node loading.

- Multi-column support with a fixed first column and horizontally scrollable additional columns.

- DPI-awareness, including responding to `WM_DPICHANGED_AFTERPARENT` to update layout and fonts.

- Mouse and keyboard input support for selection, expansion, and drag-select.

- Support for custom node drawing including icons, plus-minus glyphs, colors, and fonts.

- Double buffering and optional animated dividers for smooth user experience.

### Architecture and Data Flow

```mermaid
graph TD
    WndProc["PhTnpWndProc(hwnd, msg) (treenew.c)"]
    Context["PH_TREENEW_CONTEXT"]
    Callback["PPH_TREENEW_CALLBACK Interface"]
    PaintHandler["Painting: PhTnpOnPaint()"]
    LayoutHandler["Layout: PhTnpOnSize(), PhTnpLayout()"]
    ScrollHandler["Scroll and Input Handlers"]

    WndProc --> Context
    WndProc --> Callback
    WndProc --> PaintHandler
    WndProc --> LayoutHandler
    WndProc --> ScrollHandler

    Callback --> GetCellText["TreeNewGetCellText"]
    Callback --> GetNodeAttributes["TreeNewGetNodeColor/Font/Icon"]
```

- The core message handler `PhTnpWndProc` dispatches Windows messages for painting, input, layout, and state changes.

- State is held in a `PH_TREENEW_CONTEXT` structure, including the list of nodes, columns, fonts, scrollbars, and other flags.

- The application provides a callback interface where the control queries for node children, cell text, leaf status, and appearance.

- `PhTnpInvalidateRows()` and `PhTnpInvalidateContent()` manage efficient redraw invalidations.

- Columns can be customized at creation with flags for visibility, DPI scaling, and fixed column status.

- The control supports buffered paint and theming integration to provide smooth visuals integrated with the rest of the GUI.

Sources: [phlib/treenew.c:1-244](), [phlib/include/treenew.h:1-239](), [phlib/include/treenewp.h:1-177]()

---

## 6. Graphs and Layout Manager Integration

While graphing is primarily implemented in `phlib/graph.c`, this GUI support layer wraps it for integration:

- The graph control uses buffered painting and manages fade out effects and tooltip windows.

- `PhDrawGraphDirect()` draws graph lines directly into bitmaps with grid lines support.

- DPI-aware margin and padding constants are defined (`PhNormalGraphTextMargin` and `PhNormalGraphTextPadding`).

- Graph support registers a window class with a specialized window procedure for input and painting.

- Integrated layout management within GUI utilities helps configure margins and control sizing dynamically.

Sources: [phlib/graph.c:1-244]()

---

## Summary Diagram of Component Interactions

```mermaid
graph LR
    subgraph "Utility & GUI Support Layer"
        GUISUP[PhGuiSupport (guisup.c)]
        THEME[Theme & Dark Mode (theme.c)]
        TREENEW[TreeNew Control (treenew.c)]
        GRAPH[Graph Control (graph.c)]
        FONT[Font Management]
    end

    subgraph "Application"
        UI_APP[System Informer UI]
        CALLBACKS[App Callbacks]
    end

    UI_APP --> GUISUP
    UI_APP --> THEME
    UI_APP --> TREENEW
    UI_APP --> GRAPH
    GUISUP --> FONT
    TREENEW --> CALLBACKS
    TREENEW --> GUISUP
    THEME --> GUISUP
```

This structure highlights how the GUI support and utilities provide foundational services (fonts, DPI, theme) consumed by advanced controls (`TreeNew`, graphs) which the application then uses.

---

# References and Source Locations

- **DPI and GUI Initialization**: `phlib/guisup.c:115-163`, `phlib/guisup.c:600-670`  
- **Font Management**: `phlib/guisup.c:59-62`, `phlib/guisup.c:300-430`  
- **Theming and Dark Mode**: `phlib/theme.c:93-245`  
- **TreeNew Control**: `phlib/treenew.c:1-244`, `include/treenew.h:1-239`, `include/treenewp.h:1-177`  
- **Graph Control Integration**: `phlib/graph.c:1-244`  

Sources:  
[phlib/guisup.c:1-163](), [phlib/guisup.c:600-670](), [phlib/guisup.c:59-62](), [phlib/guisup.c:300-430](), [phlib/theme.c:1-245](), [phlib/treenew.c:1-244](), [phlib/include/treenew.h:1-239](), [phlib/include/treenewp.h:1-177](), [phlib/graph.c:1-244]()

---

# Page: Image Mapping and Analysis

# Image Mapping and Analysis

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [SystemInformer/thrdstk.c](SystemInformer/thrdstk.c)
- [SystemInformer/thrdstks.c](SystemInformer/thrdstks.c)
- [phlib/imgcoherency.c](phlib/imgcoherency.c)
- [phlib/include/mapimg.h](phlib/include/mapimg.h)
- [phlib/include/mapldr.h](phlib/include/mapldr.h)
- [phlib/include/symprv.h](phlib/include/symprv.h)
- [phlib/include/symprvp.h](phlib/include/symprvp.h)
- [phlib/include/verify.h](phlib/include/verify.h)
- [phlib/include/verifyp.h](phlib/include/verifyp.h)
- [phlib/mapimg.c](phlib/mapimg.c)
- [phlib/mapldr.c](phlib/mapldr.c)
- [phlib/symprv.c](phlib/symprv.c)
- [phlib/verify.c](phlib/verify.c)
- [phnt/include/ntimage.h](phnt/include/ntimage.h)
- [tools/peview/disimp.c](tools/peview/disimp.c)
- [tools/peview/pechpeprp.c](tools/peview/pechpeprp.c)
- [tools/peview/pedynrelocprp.c](tools/peview/pedynrelocprp.c)
- [tools/peview/peexceptprp.c](tools/peview/peexceptprp.c)
- [tools/peview/perelocprp.c](tools/peview/perelocprp.c)

</details>



This document describes the PE and ELF image mapping and analysis capabilities provided by the `phlib` core library. These facilities enable System Informer to parse executable file formats both on-disk and in-memory, supporting operations such as examining loaded modules, enumerating exports/imports, analyzing relocations and CHPE metadata, verifying image coherency, and integrating with the symbol provider subsystem for symbolic resolution.

## Overview and Core Structures

System Informer's image mapping functionality centers on efficient mapping and robust parsing of executable images. It supports both **PE (Portable Executable)** and **ELF (Executable and Linkable Format)** formats with auto-detection, allowing broad compatibility.

Two primary abstractions underpin this system:

- **`PH_MAPPED_IMAGE`**: Represents an image mapped into the current process's address space (typically from a file on disk).  
- **`PH_REMOTE_MAPPED_IMAGE`**: Represents a mapped image loaded into a *remote* process, accessed via remote reading callbacks.

Both structures maintain pointers to image headers, sections, and metadata to facilitate introspection.

```mermaid
graph TB
  subgraph PH_MAPPED_IMAGE [Structure: PH_MAPPED_IMAGE (phlib/include/mapimg.h)]
    ViewBase["ViewBase: PVOID <br> Base address of mapped view"]
    ViewSize["ViewSize: SIZE_T <br> Size of mapped view"]
    Signature["Signature: USHORT <br> File signature e.g. IMAGE_DOS_SIGNATURE"]
    
    subgraph PE_Structures ["PE-specific fields"]
      NtHeaders["NtHeaders: PIMAGE_NT_HEADERS <br> Pointer to NT Headers"]
      Magic["Magic: USHORT <br> Optional Header Magic (32/64 bit)"]
      NumberOfSections["NumberOfSections: USHORT"]
      Sections["Sections: PIMAGE_SECTION_HEADER <br> Array of section headers"]
    end
    
    subgraph ELF_Structures ["ELF-specific fields"]
      ElfHeader["Header: ELF_IMAGE_HEADER*"]
      ElfHeaders32["Headers32: ELF_IMAGE_HEADER32*"]
      ElfHeaders64["Headers64: ELF_IMAGE_HEADER64*"]
    end
  end
  
  ViewBase -->|Memory-mapped file via PhMapViewOfEntireFile| PH_MAPPED_IMAGE
  NtHeaders --> DosHeader["IMAGE_DOS_HEADER (at ViewBase)"]
  Sections --> SectionNames["Sections: .text, .data, .rdata, etc."]
```

**Sources:** [phlib/include/mapimg.h:26-60](), [phlib/mapimg.c:28-141]()

## Image Loading and Mapping Process

System Informer maps executable files into memory to gain direct pointer access to headers and sections, using native NT APIs wrapped by `phlib`. The main steps are:

```mermaid
flowchart LR
  FileDisk["Image file on disk (PE / ELF)"]
    --> MapFile["PhMapViewOfEntireFileEx (maps file into memory)"]
    --> NtCreateSection["NtCreateSection API"]
    --> NtMapView["NtMapViewOfSection (map entire file view)"]
    --> InitializeImage["PhInitializeMappedImage (validates DOS and NT headers)"]
    --> Validation["Verify MZ and PE signatures, sections parsing"]
    --> Ready["MappedImage structure ready for analysis"]
```

### Important Functions:

| Function                | Description                                                                                 | Location                              |
|-------------------------|---------------------------------------------------------------------------------------------|-------------------------------------|
| `PhLoadMappedImage`     | Maps entire PE file and initializes a mapped image structure.                              | [phlib/mapimg.c:153-185]()          |
| `PhLoadMappedImageEx`   | Loads both PE and ELF images with format detection by signature.                            | [phlib/mapimg.c:186-230]()          |
| `PhInitializeMappedImage`| Validates headers and initializes internal pointers (sections, NT headers) from a memory view. | [phlib/mapimg.c:28-141]()           |
| `PhMapViewOfEntireFile` | Internal helper to create section and map entire file into memory.                         | (implied from [phlib/mapimg.c])     |

### Initialization Process Details:

- Validates view size is sufficient for DOS header.
- Reads and probes `IMAGE_DOS_HEADER` and verifies `e_magic == IMAGE_DOS_SIGNATURE`.
- Locates NT headers via `e_lfanew` and probes optional headers.
- Checks NT signature (`IMAGE_NT_SIGNATURE`) and OptionalHeader magic (`IMAGE_NT_OPTIONAL_HDR32_MAGIC` or `IMAGE_NT_OPTIONAL_HDR64_MAGIC`).
- Sets pointers for number of sections and retrieves section headers array.  
- Uses structured exception handling to safely handle invalid memory access during probing.

**Sources:** [phlib/mapimg.c:28-141](), [phlib/include/mapimg.h:90-131]()

## Export/Import Enumeration and Relocations

The image mapping library supports enumerating export and import tables of mapped images, utilizing standard Windows PE data directories via:

- `PhImageDirectoryEntryToData` — retrieves pointers to directory entries such as exports, imports, relocations. Internally, this function parses the PE headers and applies boundary checks to return data directory pointers correctly. [phlib/mapldr.c:35-139]()

Relocations are crucial for image coherency and patching analysis:

- Dynamic relocations especially for ARM64X and CHPE (Compiled Hybrid Portable Executable) metadata are supported.
- Relocation entries are enumerated via read data directories for sections like `.reloc`, with special handling for ARM64X fixups and hybrid relocations.
- The PE Viewer tool demonstrates detailed enumeration of dynamic relocations, with nodes created for each relocation entry and associated with sections and symbols for display. [tools/peview/pedynrelocprp.c:20-150](), [phnt/include/ntimage.h:43-185]()

**Sources:** [phlib/mapldr.c:35-139](), [tools/peview/pedynrelocprp.c:20-150](), [phnt/include/ntimage.h:42-185]()

## CHPE and ARM64EC Metadata Support

System Informer has built-in support for CHPE (Compiled Hybrid Portable Executable) metadata, which is key for hybrid x86/ARM64 executables:

- Metadata structures like `IMAGE_CHPE_METADATA_X86` and `IMAGE_ARM64EC_METADATA` describe ranges, dispatch functions, import pointers, and redirection needed for correct hybrid code execution. [phnt/include/ntimage.h:50-111]()

This metadata allows analyzing hybrid binaries that include both native and ARM64-translated code regions with dispatch and fixups managed through metadata:

- The system parses code address ranges and manages ARM64-specific fixups and relocations, aiding accurate mapping and analysis.
- Used in conjunction with image coherency and relocation enumeration.

**Sources:** [phnt/include/ntimage.h:50-111]()

## Image Coherency Checking

Image coherency analysis compares the in-memory state of a loaded image against its on-disk counterpart to identify modifications such as hooks, inline patches, or instrumentation.

The coherency subsystem revolves around the **`PH_IMAGE_COHERENCY_CONTEXT`** structure [phlib/imgcoherency.c:26-50]() which includes mapped on-disk and remote images and relocation data:

- Loads and maps the on-disk image (`MappedImage`) and optionally a remote image copy (`RemoteMappedImage`).
- Builds a hash table of relocations to identify spans of bytes that are safely modifiable.
- Implements an inspection skip callback that can quickly skip over relocation bytes or certain known modified regions.
- Compares remaining bytes one by one, updating coherent and total byte counters.
- Uses a sorted relocation RVA index for efficient skipping of large spans without callback overhead.
- Considers image base RVA and Import Address Table RVA as bounds to skip over, since these are modified on load legitimately.
- Supports different scan types (normal, quick) with defined size limits.
- Special handling for kernel-mode modules.

```mermaid
graph TB
    Start["PhGetProcessImageCoherency Entry"] 
      --> LoadImages["Load Disk Image & Remote Image views"]
      --> BuildReloc["Enumerate Relocations & Build Hashtable"]
      --> SetupSkipIndex["Build Skip Index for Relocations"]
      --> SectionScan["For each Section to Scan"]
      --> ByteScan["Byte-by-Byte Comparison with Skipping"]
      --> CoherencyCount["Update Coherency Counters"]
      --> Result["Compute Coherency Score & Return"]
```

The coherency system provides a numerical measure of how much the in-memory image differs from its original on-disk form, which is useful for detecting tampering or instrumentation hooks.

**Sources:** [phlib/imgcoherency.c:25-180](), [phlib/imgcoherency.c:67-175]()

## Symbol Provider Integration

The symbol provider subsystem encapsulates the Windows dbghelp symbol APIs to provide symbolic resolution capabilities used across System Informer, including stack walking, symbol enumeration, and source line retrieval.

### Symbol Provider Object Lifecycle

```mermaid
graph TB
  subgraph SymbolProvider [PH_SYMBOL_PROVIDER struct (phlib/symprv.c)]
    ProcessHandle["ProcessHandle: HANDLE <br> Handle to target process"]
    ModulesSet["ModulesSet: PH_AVL_TREE <br> AVL tree of loaded modules"]
    ModulesList["ModulesListHead: LIST_ENTRY <br> Doubly linked list of modules"]
    Flags["Flags: IsRealHandle, IsRegistered, Terminating"]
  end

  Create[/"PhCreateSymbolProvider(ProcessId)" /]
  Initialize["SymInitializeW_I (DbgHelp Init)"]
  LoadModules["PhLoadModuleSymbolProvider (Load symbols into provider)"]
  SymbolResolve["PhGetSymbolFromAddress (Symbol resolution)"]
  Delete["PhpSymbolProviderDeleteProcedure (Cleanup)"]

  Create --> Initialize --> LoadModules --> SymbolResolve
  Delete -.-> SymbolProvider
```

Key points:

- `PhCreateSymbolProvider` tries to open the target process with access rights needed for symbol querying. If unable, it generates a so-called "fake" handle for dbghelp compatibility. [phlib/symprv.c:116-168]()
- The provider manages modules with both a linked list and an AVL tree to optimize lookups and insertions. [phlib/symprv.c:130-133]()
- Symbol resolution support includes resolving addresses to function names, source files, and line numbers, with optional displacement. Stack walking APIs enable unwinding threads. [phlib/include/symprv.h:80-130]()
- Registration and deregistration of symbol providers allow systemic event handling for symbol load progress. [phlib/symprv.c:170-208]()

**Sources:** [phlib/symprv.c:1-180](), [phlib/include/symprv.h:1-130]()

## Helper Functions for Image Navigation

The `mapldr` module offers low-level helpers for working with loader entries and PE images:

| Function                      | Purpose                                                                                   | Location                     |
|-------------------------------|-------------------------------------------------------------------------------------------|------------------------------|
| `PhFindLoaderEntry`            | Finds an `LDR_DATA_TABLE_ENTRY` from the PEB module list by base address or name.         | [phlib/mapldr.c:150-183]()   |
| `PhImageDirectoryEntryToData` | Returns a pointer to a specified image directory entry (exports, imports, relocations).   | [phlib/mapldr.c:35-139]()    |
| `PhLoadLibrary`                | Loads a DLL with safe heuristics, managing system vs user library loading concerns.       | [phlib/mapldr.c:140-183]()   |
| `PhGetProcedureAddress`        | Retrieves the address of a function within a loaded module.                              | [phlib/include/mapldr.h:60-90]() |

These utilities facilitate PE data navigation, enabling extraction of export/import tables and relocation data necessary for analysis and modification detection.

**Sources:** [phlib/mapldr.c:35-210](), [phlib/include/mapldr.h:15-90]()

---

# Summary Diagram: Image Mapping and Symbol Resolution Relationship

```mermaid
graph LR
  File[("Executable File (PE/ELF)")]
  MappedImage["PH_MAPPED_IMAGE<br>[phlib/include/mapimg.h]"]
  MapImageFunc["PhLoadMappedImage / PhInitializeMappedImage<br>[phlib/mapimg.c]"]
  ImageHeaders["IMAGE_DOS_HEADER + IMAGE_NT_HEADERS + Sections"]
  DirectoryData["Data Directories - Exports / Imports / Relocations<br>[phlib/mapldr.c]"]
  DynamicRelocs["Read & Enumerate Dynamic Relocations<br>[tools/peview/pedynrelocprp.c]"]
  
  SymbolProvider["PH_SYMBOL_PROVIDER Object<br>[phlib/symprv.c]"]
  SymbolFuncs["PhGetSymbolFromAddress / PhLoadModuleSymbolProvider"]
  StackWalk["Symbolic Stack Walking<br>[phlib/include/symprv.h]"]

  File --> MapImageFunc --> MappedImage --> ImageHeaders
  MappedImage --> DirectoryData
  DirectoryData --> DynamicRelocs

  SymbolProvider --> SymbolFuncs --> StackWalk
  StackWalk --> MappedImage
```

---

# Summary Table of Key Components

| Component                         | Description                                                            | Location(s)                            |
|----------------------------------|------------------------------------------------------------------------|--------------------------------------|
| Image Mapping                    | Mapping an executable file into memory and parsing PE/ELF headers.     | [phlib/mapimg.c], [phlib/include/mapimg.h] |
| Section/Data Directory Access    | Accessing PE image directories (imports, exports, relocations).        | [phlib/mapldr.c], [phlib/include/mapldr.h] |
| Dynamic Relocation Enumeration   | Parsing and enumerating dynamic relocations including ARM64X and CHPE. | [tools/peview/pedynrelocprp.c], [phnt/include/ntimage.h] |
| Image Coherency Checker          | Comparing in-memory image with disk image for integrity analysis.      | [phlib/imgcoherency.c]               |
| Symbol Provider                  | Abstraction over dbghelp for symbolic information and stack walking.   | [phlib/symprv.c], [phlib/include/symprv.h] |

---

# Notes

- All memory probing operations in image mapping use structured exception handling for robustness.
- The image coherency checker skips relocation and import address bytes to avoid false positives when comparing images.
- The symbol provider abstracts complex dbghelp operations to offer consistent symbol loading and query APIs.
- ELF format support is included with detection and basic header parsing, complementing the primarily focused PE format.
- CHPE and ARM64EC metadata parsing enables hybrid executable analysis across supported architectures.

---

## Sources

- [phlib/include/mapimg.h:1-60]()
- [phlib/mapimg.c:1-141,153-230]()
- [phlib/imgcoherency.c:1-180]()
- [phlib/symprv.c:1-180]()
- [phlib/include/symprv.h:1-130]()
- [phlib/mapldr.c:27-210]()
- [phlib/include/mapldr.h:15-90]()
- [tools/peview/pedynrelocprp.c:18-150]()
- [phnt/include/ntimage.h:1-185]()

---

# Page: Settings and Serialization

# 3.5 Settings and Serialization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [phlib/data.c](phlib/data.c)
- [phlib/include/json.h](phlib/include/json.h)
- [phlib/include/phdata.h](phlib/include/phdata.h)
- [phlib/include/searchbox.h](phlib/include/searchbox.h)
- [phlib/include/searchmatch.h](phlib/include/searchmatch.h)
- [phlib/include/settings.h](phlib/include/settings.h)
- [phlib/include/strsrch.h](phlib/include/strsrch.h)
- [phlib/json.c](phlib/json.c)
- [phlib/searchbox.c](phlib/searchbox.c)
- [phlib/searchmatch.c](phlib/searchmatch.c)
- [phlib/settings.c](phlib/settings.c)
- [phlib/strsrch.c](phlib/strsrch.c)
- [tools/peview/strings.c](tools/peview/strings.c)

</details>



This page documents the technical implementation details of the settings storage system, JSON support, and the data/search helper components leveraged across the System Informer application and its plugins. This covers the `phlib` settings infrastructure including the typed setting system and serialization formats, JSON parsing and generation wrappers, and searchbox and memory string searching mechanisms that utilize settings and serialization for persistent state and UI interplay.

---

## 3.5.1 phlib Settings System

### Overview

System Informer's settings subsystem provides a centralized, program-wide system to register, persist, and retrieve configuration parameters across both the core application and its plugins. Settings are strictly typed, stored in a centralized hashtable in memory, and support multiple serialization formats for loading and saving configuration data.

Settings can be:

- **StringSettingType**: Plain strings,
- **IntegerSettingType**: 32-bit integers,
- **IntegerPairSettingType**: Pairs of integers,
- **ScalableIntegerPairSettingType**: DPI-scaled integer pairs for UI layout or size parameters.

This system facilitates consistent setting definitions, retrieval with type safety, and serialization to multiple formats (JSON, XML, binary, registry, etc.).

### Key Data Structures and Objects

- **PH_SETTING**: Represents a single setting with its type, name, default value, and typed value union.

- **PhSettingsHashtable**: A global hashtable storing all defined settings keyed by name (case-insensitive). Entries persist for the process lifetime, preserving pointers even if the table is grown.

- **PhIgnoredSettings**: A list of unknown or plugin-related settings encountered during loading so they can be preserved and not discarded if plugins are disabled.

- **PH_SETTINGS_STORE_DESCRIPTOR**: Defines characteristics of supported settings persistence formats, including filename extensions, priority, and legacy indicators.

### Setting Registration and Access

At program startup, all possible settings are registered using `PhAddSetting` with a type, a name (as a `PH_STRINGREF`), and a default value string. Macros simplify this registration:

```c
#define PhpAddStringSetting(A, B) ADD_SETTING_WRAPPER(StringSettingType, A, B)
#define PhpAddIntegerSetting(A, B) ADD_SETTING_WRAPPER(IntegerSettingType, A, B)
#define PhpAddIntegerPairSetting(A, B) ADD_SETTING_WRAPPER(IntegerPairSettingType, A, B)
#define PhpAddScalableIntegerPairSetting(A, B) ADD_SETTING_WRAPPER(ScalableIntegerPairSettingType, A, B)
```

These macros create static stringrefs for the setting name and default value and add the setting to the hashtable.

The system exposes typed getters and setters keyed by string name or `PH_STRINGREF`:

- `PhGetIntegerStringRefSetting`
- `PhGetStringRefSetting`
- `PhSetIntegerStringRefSetting`
- `PhSetStringRefSetting`
- ...and similar for integer pairs and scalable integer pairs.

Strict typing is enforced: using the wrong getter for a setting or accessing a non-existent setting triggers exceptions. Internally, settings are stored as `PH_SETTING` instances, with unions holding the typed value, e.g. pointers for strings, integers, or integer pairs.

### Serialization and Persistence

Settings support multiple formats for persistence and loading, with a preference order:

| Format       | Extension | File-based | Preferred | Legacy |
|--------------|-----------|------------|-----------|--------|
| JSON         | `.json`   | Yes        | Yes       | No     |
| XML          | `.xml`    | Yes        | No        | Yes    |
| Key-based    | `.dat`    | Yes        | No        | No     |
| Registry     | N/A       | No         | No        | No     |
| Binary       | `.bin`    | Yes        | No        | No     |

The system tracks the loaded format (`PhSettingsLoadedFormat`) to maintain consistency on save.

Binary format uses a specific signature `'BPHN'` and versioning for backwards compatibility.

During load, unrecognized keys go into the `PhIgnoredSettings` list to avoid data loss from plugins or external additions.

### Internal Parsing and Formatting

Two key functions handle converting settings values between internal representation and string forms:

- `PhSettingToString(PH_SETTING_TYPE Type, PPH_SETTING Setting)`: Converts stored typed values to strings for serialization. Handles formatting integers as hex, pairs as comma-separated values, and scalable pairs with DPI scales.

- `PhSettingFromString(PH_SETTING_TYPE Type, PCPH_STRINGREF StringRef, PPH_STRING String, PPH_SETTING Setting)`: Parses strings into typed values, allocating or referencing strings if applicable.

### Synchronization

Setting access and mutations are guarded by a queued lock `PhSettingsLock` to ensure thread safety during concurrent access and persistence operations.

---

### phlib Settings System Component Diagram

```mermaid
flowchart TD
    A["Program Startup"] -->|Register Settings| B[PhSettingsHashtable]
    B --> C[Typed PH_SETTING entries]
    B --- D[PhIgnoredSettings List]:::ignored
    C --> E[Get/Set Functions with type safety]
    C --> F[PhSettingToString] & G[PhSettingFromString]
    E & F & G --> H[Serialization Formats Handler]
    H --> I[JSON / XML / BIN / Registry]
    I --> J[Load/Save Settings Files]
    classDef ignored fill:#f9f,stroke:#333,stroke-width:1px;
```

---

Sources:  
- `phlib/settings.c:1-229`  
- `phlib/include/settings.h:13-284`  

---

## 3.5.2 JSON Support in phlib

### Overview

JSON is the preferred serialization format for settings and various configuration data. The phlib implements thin wrapper APIs around the JSON-C library to parse, traverse, retrieve, and build JSON objects efficiently throughout the application.

The system offers:

- Creation and destruction of JSON parsers and JSON objects,
- Retrieval of JSON values by key as strings, integers, booleans, doubles,
- Adding values and key-value pairs to JSON objects for building,
- Reading from and writing to JSON files,
- Conversion of JSON errors to NTSTATUS error codes used throughout System Informer.

### Key Functions

- `PhCreateJsonParserEx`: Parses UTF-8 or UTF-16 encoded JSON strings with strict UTF-8 validation and strict parsing flags. Returns opaque JSON object pointers on success.

- `PhFreeJsonObject`: Dereferences and frees JSON objects to manage reference counts.

- Typed retrievals such as:
  - `PhGetJsonValueAsString`
  - `PhGetJsonValueAsInt64`
  - `PhGetJsonValueAsUInt64`
  - `PhGetJsonObjectBool`
  - `PhGetJsonDoubleObject`

- Object creation and modification:
  - `PhCreateJsonObject` to create an empty JSON object.
  - `PhAddJsonObjectValue` to add key/object pairs.
  - `PhAddJsonObjectInt64`, `PhAddJsonObjectBoolean`, etc. for typed values.

- File I/O helpers:
  - `PhLoadJsonObjectFromFile`
  - `PhSaveJsonObjectToFile`

- String conversion:
  - `PhJsonObjectToJsonString` converts JSON objects back to normalized JSON strings with pretty-print options.

### Error Handling

The function `PhJsonErrorToNtStatus` translates JSON tokener error codes to NTSTATUS values, enabling unified error semantics in callers.

JSON parsing uses a tokener with strict UTF-8 validation and strict syntax enforcement flags for robust validation.

---

### JSON Support Component Diagram

```mermaid
flowchart TD
    A[Input JSON String (UTF-8/UTF-16)] --> B[PhCreateJsonParserEx]
    B -->|Parse & Validation| C[json_tokener_parse_ex]
    C -->|Success| D[json_object* | opaque JSON object]
    D -->|Access/Modify| E{JSON Helper Functions}
    E --> F[PhGetJsonValueAsString / Int64 / Bool / Double]
    E --> G[PhAddJsonObjectValue / PhCreateJsonObject]
    D --> H[PhFreeJsonObject]
    D --> I[PhSaveJsonObjectToFile / PhLoadJsonObjectFromFile]
    
    classDef extLib fill:#eee,stroke:#333,stroke-width:1px;
    C:::extLib
```

---

Sources:  
- `phlib/json.c:1-279`  
- `phlib/include/json.h:12-387`  

---

## 3.5.3 Data and Search Helpers in Application and Plugins

### Overview

Several components across System Informer implement specialized data structures and UI controls that utilize settings and serialization. Notably:

- **Searchbox (Search Control UI Component)**: Integrated in UI for incremental text search, provides regex, case sensitivity, and fuzzy matching options saved and restored from settings.

- **Memory String Search**: Feature to asynchronously scan process memory for string patterns using configurable search flags and length thresholds stored in settings.

- **Strings Extraction in Tools**: Tools such as the PE Viewer utilize string searching with configurable options for string encoding, skipping specified sections, length filtering, all persisted via settings.

These modules coordinate complex state through their context structures, leverage the settings system for persistent option storage, and utilize serialization for data persistence.

### Searchbox Control (`searchbox.c`)

The core searchbox component is implemented around `PH_SEARCHCONTROL_CONTEXT`, which maintains:

- Flags for user preferences (case sensitivity, regex enabled, fuzzy match),
- Handles to UI elements (window handles, image lists),
- Settings keys for storing preferences,
- Callback pointers invoked on search text changes,
- Colors, fonts, and theming state for visual rendering.

The searchbox uses the `PH_SEARCH_MATCH_STATE` structure to track compiled regex and current search text, allowing efficient match operations. Changes in search options update the search state and persist settings.

### Memory String Search (`memsrch.c` and `memsrcht.c`)

The memory string search subsystems manage:

- Settings and flags encapsulated in `PH_MEMSTRINGS_SETTINGS`, including Ansi/Unicode search flags, skipping strings with symbols, UTF-8 support, minimum string length, and exclusion features,
- Asynchronous scanning with callbacks,
- Organizing found strings in tree nodes with search match highlights,
- Integration with UI controls such as the TreeNew control to display and filter search results,
- Settings persistence enables consistent user options.

### Strings Extraction Tool (`tools/peview/strings.c`)

The PE Viewer plugin includes a strings panel that maintains a `PV_STRINGS_CONTEXT` with:

- Search and filter settings saved persistently,
- Categorized nodes for different string sources (file system, registry, web),
- Incremental searching callback system to add string nodes dynamically,
- Skip regions defined for avoiding high entropy or unwanted memory areas,
- Settings are used to preserve user configurations for string extraction behavior.

---

### Data and Search Helpers Overview Diagram

```mermaid
flowchart TD
    A[User/UI Input] --> B[Searchbox Control (PH_SEARCHCONTROL_CONTEXT)]
    B -->|Regex, Case, Fuzzy Options| C[Settings System]
    A --> D[Memory String Search (PH_MEMSTRINGS_CONTEXT)]
    D -->|Search Flags, Thresholds| C
    D --> E[Memory Regions Scanned]
    E --> F[Search Results TreeView Nodes]
    F -->|Visual Display| G[UI - TreeNew Control]
    B --> H[Search Callback to App/plugin]
    C --> I[Settings Serialization (JSON/XML)]
    J[Strings Extraction Tool (PV_STRINGS_CONTEXT)] --> C
    J --> F
```

---

Sources:  
- `phlib/searchbox.c:1-205`  
- `tools/peview/strings.c:1-243`  
- `SystemInformer/memsrch.c:1-256` (referenced conceptually)  
- `SystemInformer/memsrcht.c:1-234` (referenced conceptually)  

---

## Summary

System Informer's settings and serialization infrastructure in the `phlib` library provides a rigorously typed, hashtable-backed global settings store supporting multiple persistence formats with a preference for JSON. The JSON support layer offers convenient, safe parsing and building of JSON objects linked through a stable error-handling model.

These capabilities enable various UI search controls and memory/string scanning subsystems to maintain user preferences, serialized states, and enable flexible, powerful search and configuration features across both the main application and plugin toolsets.

---

# References

| Topic               | Key Components / Functions                      | Files / Lines               |
|---------------------|------------------------------------------------|----------------------------|
| Settings system     | PH_SETTING, PhSettingsHashtable, get/set, serialization formats    | `phlib/settings.c:1-229`<br>`phlib/include/settings.h:13-284` |
| JSON support        | PhCreateJsonParserEx, PhGetJsonValueAs*, PhAddJsonObjectValue      | `phlib/json.c:1-279`<br>`phlib/include/json.h:12-387`          |
| Searchbox UI control | PH_SEARCHCONTROL_CONTEXT, UI callbacks, setting integration         | `phlib/searchbox.c:1-205`                                    |
| Memory string search | PH_MEMSTRINGS_CONTEXT, search flags/settings, search thread         | (Conceptual reference, not fully shown)                      |
| Strings extraction tool | PV_STRINGS_CONTEXT settings and nodes                               | `tools/peview/strings.c:1-243`                               |

---

# Page: Main Application (SystemInformer.exe)

# Main Application (SystemInformer.exe)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [SystemInformer/SystemInformer.rc](SystemInformer/SystemInformer.rc)
- [SystemInformer/include/mainwnd.h](SystemInformer/include/mainwnd.h)
- [SystemInformer/include/mainwndp.h](SystemInformer/include/mainwndp.h)
- [SystemInformer/include/phapp.h](SystemInformer/include/phapp.h)
- [SystemInformer/include/phsettings.h](SystemInformer/include/phsettings.h)
- [SystemInformer/kdump.c](SystemInformer/kdump.c)
- [SystemInformer/main.c](SystemInformer/main.c)
- [SystemInformer/mainwnd.c](SystemInformer/mainwnd.c)
- [SystemInformer/mdump.c](SystemInformer/mdump.c)
- [SystemInformer/options.c](SystemInformer/options.c)
- [SystemInformer/resource.h](SystemInformer/resource.h)
- [SystemInformer/settings.c](SystemInformer/settings.c)
- [SystemInformer/tokprp.c](SystemInformer/tokprp.c)

</details>



This page provides a high-level overview of the System Informer main application executable, **SystemInformer.exe**. It outlines the application's structure, user interface (UI) architecture, and data flow. Details for specific components are delegated to child pages covering the application lifecycle, process provider and tree view, settings management, and actions with elevation.

The main application is the central user-mode component that presents comprehensive system information (processes, services, network connections, etc.) through a rich graphical interface. It orchestrates asynchronous data collection via provider threads, integrates plugins to extend functionality, and manages user-triggered actions often requiring elevated privileges.

---

## Application Structure Overview

System Informer’s main application is structured around the following primary components:

- **Entry Point and Initialization**  
  The application entry point is `wWinMain` [SystemInformer/main.c:53-211](). It initializes internal libraries (`phlib`), processes startup parameters such as command-line options, loads settings, initializes kernel driver communication (KSI support), loads plugins if enabled, and finally creates the main window.

- **Main Window Management**  
  The UI is centered around a main window (`PhMainWndHandle`) created and managed in [SystemInformer/mainwnd.c:90-140]()). This window hosts a tab control with multiple pages, menu bars, status bars, notification icons, and other UI components. It handles messages via a window procedure (`PhMwpWndProc`) that dispatches events to various handlers [SystemInformer/mainwnd.c:151-234]()).

- **Provider Threads**  
  Dedicated provider threads run asynchronously to gather system data. These include the primary, secondary, and tertiary provider threads (`PhPrimaryProviderThread`, `PhSecondaryProviderThread`, `PhTertiaryProviderThread`) [SystemInformer/main.c:39-44]()). Each thread is responsible for enumerating and monitoring data such as processes, services, and network endpoints.

- **Message Loop and Event Dispatch**  
  The main thread runs a traditional Windows message loop (`PhMainMessageLoop`), which dispatches messages to the main window, dialogs, and registered message filters, including those added by plugins. It also handles accelerators and manages efficient memory usage by draining auto pools after processing messages [SystemInformer/main.c:221-263]()).

- **Settings and Configuration Management**  
  User preferences and application state are loaded from and saved to settings storage. Settings support multiple data types, caching for performance, and default values registration [SystemInformer/settings.c:19-119](), [SystemInformer/include/phsettings.h:1-213]()).

- **Action Execution and Privilege Elevation**  
  User-initiated operations such as process termination or service control are routed through a uniform action system. If direct execution lacks necessary privileges, it will prompt for elevation and attempt to perform actions via the `PhSvc` privileged service or fallback mechanisms [SystemInformer/actions.c]()).

- **Plugins Integration**  
  Plugins are dynamically loaded components that extend the application's functionality. Plugins can add new tabs, UI elements, and respond to custom events. Plugin lifecycle is integrated closely with the main window and provider systems [SystemInformer/main.c:128-131](), [SystemInformer/mainwnd.c:43-154]()).

Sources: [SystemInformer/main.c:39-211](), [SystemInformer/mainwnd.c:43-234](), [SystemInformer/settings.c:19-119](), [SystemInformer/include/phsettings.h:1-213]()

---

## User Interface Architecture

### Main Window and Tab Control

The main window is the top-level container for the application’s user interface:

- `PhMainWndHandle` is the main window handle created at startup by `PhMainWndInitialization` [SystemInformer/mainwnd.c:90-140]()).
- The main window contains a menu bar with application commands, a tab control (`TabControlHandle`) hosting multiple tab pages, and notification icons for system tray integration [SystemInformer/mainwnd.c:74-78]()).
- The tab control supports core tabs such as Processes, Services, Network, and plugin-added tabs.
- Each tab hosts specialized custom controls, often wrapping the internal `TreeNew` control for efficient hierarchical data display.

Diagram: Main Window UI Component Hierarchy
```mermaid
graph TB
    MainWindow["PhMainWndHandle (mainwnd.c:51)"] --> MenuBar["Menu Bar"]
    MainWindow --> TabControl["TabControlHandle (mainwnd.c:74)"]
    TabControl --> ProcessesTab["Processes Tab"]
    TabControl --> ServicesTab["Services Tab"]
    TabControl --> NetworkTab["Network Tab"]
    TabControl --> PluginTabs["Plugin-added tabs"]

    ProcessesTab --> ProcessTree["TreeNew control (process tree)"]
    ServicesTab --> ServiceTree["TreeNew control (service list)"]
    NetworkTab --> NetworkTree["TreeNew control (network connections)"]
```

Sources: [SystemInformer/mainwnd.c:51-140]()

---

## Provider Threads and Data Flow

The data collection subsystem is composed of several background provider threads:

- **Primary Provider Thread** (`PhPrimaryProviderThread`): Handles processes and related information [SystemInformer/main.c:42]()).
- **Secondary Provider Thread** (`PhSecondaryProviderThread`): Handles services, network connections, and other secondary data [SystemInformer/main.c:43]()).
- **Tertiary Provider Thread** (`PhTertiaryProviderThread`): Used mainly by plugins and additional providers [SystemInformer/main.c:44]()).

Providers perform asynchronous queries and enqueue events describing additions, modifications, or removals of system entities into event queues. The main UI thread periodically flushes these queues to update visible tree views, reducing flicker and improving responsiveness.

Sources: [SystemInformer/main.c:39-44]()

---

## Message Loop and Event Dispatching

The application's main thread runs a Windows message loop implemented by `PhMainMessageLoop()` [SystemInformer/main.c:221-263]() which:

- Retrieves and dispatches messages for the main window and dialogs.
- Routes messages to any registered message loop filters, allowing plugins or subsystems to intervene in message processing [SystemInformer/main.c:240-255]()).
- Handles keyboard accelerators loaded via `LoadAccelerators` [SystemInformer/main.c:230]()).
- Calls `PhDrainAutoPool` after processing messages to manage memory efficiently [SystemInformer/main.c:199]()).
- Dispatches custom internal messages (`WM_PH_` range) to handlers managing internal communication for UI updates and actions [SystemInformer/include/mainwnd.h:22-40]()).

Sources: [SystemInformer/main.c:199-263](), [SystemInformer/include/mainwnd.h:22-40]()

---

## Settings and Configuration System

System Informer uses a structured settings system to persist application state and user preferences, driven primarily from configuration files:

- **Defaults and Registration**: Defaults are registered via `PhAddDefaultSettings()` [SystemInformer/settings.c:19-119]()).
- **Caching**: Frequently used settings are cached in global variables for fast access [SystemInformer/include/phsettings.h:38-213]()).
- **Types of Settings**: Includes strings, integers, integer pairs, and scalable integer pairs used for DPI-aware UI scaling [SystemInformer/settings.c:99-100]()).
- **Loading and Saving**: Settings are loaded early in application initialization and saved at shutdown and on specific triggers via `PhMwpLoadSettings` and `PhMwpSaveSettings` [SystemInformer/mainwnd.c:174,296-302]()).

Sources: [SystemInformer/settings.c:19-119](), [SystemInformer/include/phsettings.h:1-213](), [SystemInformer/mainwnd.c:174,296-302]()

---

## Action Execution and Privilege Elevation

Actions represent user-initiated operations like terminating processes, modifying services, or changing system parameters. The action system is responsible for:

- **Privilege Checking and Elevation**: Actions initially attempt to execute with current rights. On failure due to insufficient privileges, the system prompts the user for elevation and routes requests through the `PhSvc` privileged service or fallback mechanisms [SystemInformer/actions.c]()).
- **Settings Control**: Elevation prompting and behavior is configurable via settings like `SETTING_ELEVATION_LEVEL` [SystemInformer/settings.c:30]()).
- **Unified API**: UI commands invoke execution routines that manage the elevation flow transparently.

Sources: [SystemInformer/actions.c](), [SystemInformer/settings.c:30]()

---

## Application Lifecycle and Shutdown

The lifecycle of the main application involves:

- **Initialization**: Setup of core libraries, policies, plugins, kernel driver communication, creating the main window, and initializing providers [SystemInformer/main.c:53-195]()).
- **Message Loop Run**: Window messages are processed continuously until exit via `PhMainMessageLoop` [SystemInformer/main.c:201]()).
- **Shutdown**: When the main window is closed or session ends, providers stop enumerations, plugins are unloaded, settings are saved, notification icons and UI resources are cleaned up, and the application exits cleanly [SystemInformer/mainwnd.c:192-195]()).

Sources: [SystemInformer/main.c:53-211](), [SystemInformer/mainwnd.c:192-195]()

---

## Navigation to Detailed Child Pages

For deep technical details, refer to the following child pages:

- **4.1 [Application Lifecycle and Main Window](#4.1)** — Document initialization, main message loop, tab system, window management, the informer window, notification icons, and the system information panels (CPU, memory, I/O graphs).
- **4.2 [Process Provider and Tree View](#4.2)** — Document the provider-consumer pattern, process enumeration, async queries, tree node management, thread/module/memory/handle sub-providers, and process properties.
- **4.3 [Settings and Configuration](#4.3)** — Document the settings system including persistence, caching, JSON serialization, the options dialog, and handle/token property pages.
- **4.4 [Actions and Elevation](#4.4)** — Document action execution system, privilege checking, PhSvc integration, Run As dialog, service control, network provider, and device provider.

---

### Code Entity to System Name Diagram: Main Application Initialization & Message Flow

```mermaid
graph LR
    wWinMain["wWinMain (main.c:53-211)"] -->|Calls| PhMainWndInitialization["PhMainWndInitialization (mainwnd.c:90-140)"]

    PhMainWndInitialization -->|Creates| PhMainWndHandle["PhMainWndHandle (HWND) (mainwnd.c:51)"]
    PhMainWndHandle -->|Hosts| TabControlHandle["TabControlHandle (mainwnd.c:74)"]
    TabControlHandle --> ProcessesPage["Processes Tab"]
    TabControlHandle --> ServicesPage["Services Tab"]
    TabControlHandle --> NetworkPage["Network Tab"]

    wWinMain -->|Starts| PhPrimaryProviderThread["PhPrimaryProviderThread (main.c:42)"]
    wWinMain -->|Starts| PhSecondaryProviderThread["PhSecondaryProviderThread (main.c:43)"]

    PhMainWndHandle -->|Processes| PhMainMessageLoop["PhMainMessageLoop (main.c:221-263)"]
    PhMainMessageLoop --> FilterList["FilterList (main.c:51)"]

    PhMainWndHandle -->|Handles commands| PhMwpOnCommand["PhMwpOnCommand (mainwnd.c:215-218)"]
```

Sources: [SystemInformer/main.c:39-263](), [SystemInformer/mainwnd.c:51-140,215-218]()

---

### Natural Language to Code Entity Diagram: UI Interaction and Command Dispatch

```mermaid
flowchart TD
    User["User Interactions (clicks, menu commands)"] --> WM_COMMAND["WM_COMMAND -> PhMwpOnCommand (mainwnd.c)"]
    WM_COMMAND --> ExecuteAction["Execute action with elevation via actions.c"]

    Providers["Provider Threads (PhPrimaryProviderThread, PhSecondaryProviderThread)"] --> UpdateCallback["Provider event callbacks (add/modify/remove)"]
    UpdateCallback --> EventQueue["PH_PROVIDER_EVENT_QUEUE (batch events)"]
    EventQueue --> MainThread["Main UI Thread flushes queue"]
    MainThread --> UpdateUI["Update TreeNew controls in tab pages"]

    MainWnd["Main Window (PhMainWndHandle)"] --> TabCtrl["Tab Control with multiple tabs"]
    TabCtrl --> TabPage["Tab Page Objects"]
    TabPage --> TabWindow["Tab page window and child controls"]
```

Sources: [SystemInformer/main.c:39-44](), [SystemInformer/mainwnd.c:51,215-218]()

---

# Page: Application Lifecycle and Main Window

# Application Lifecycle and Main Window

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [SystemInformer/SystemInformer.rc](SystemInformer/SystemInformer.rc)
- [SystemInformer/about.c](SystemInformer/about.c)
- [SystemInformer/include/informer.h](SystemInformer/include/informer.h)
- [SystemInformer/include/ksisup.h](SystemInformer/include/ksisup.h)
- [SystemInformer/include/mainwnd.h](SystemInformer/include/mainwnd.h)
- [SystemInformer/include/mainwndp.h](SystemInformer/include/mainwndp.h)
- [SystemInformer/include/phapp.h](SystemInformer/include/phapp.h)
- [SystemInformer/include/phappres.h](SystemInformer/include/phappres.h)
- [SystemInformer/include/phsettings.h](SystemInformer/include/phsettings.h)
- [SystemInformer/include/sysinfo.h](SystemInformer/include/sysinfo.h)
- [SystemInformer/include/sysinfop.h](SystemInformer/include/sysinfop.h)
- [SystemInformer/informer.c](SystemInformer/informer.c)
- [SystemInformer/informerwnd.c](SystemInformer/informerwnd.c)
- [SystemInformer/kdump.c](SystemInformer/kdump.c)
- [SystemInformer/main.c](SystemInformer/main.c)
- [SystemInformer/mainwnd.c](SystemInformer/mainwnd.c)
- [SystemInformer/mdump.c](SystemInformer/mdump.c)
- [SystemInformer/memlists.c](SystemInformer/memlists.c)
- [SystemInformer/options.c](SystemInformer/options.c)
- [SystemInformer/resource.h](SystemInformer/resource.h)
- [SystemInformer/settings.c](SystemInformer/settings.c)
- [SystemInformer/sysinfo.c](SystemInformer/sysinfo.c)
- [SystemInformer/syssccpu.c](SystemInformer/syssccpu.c)
- [SystemInformer/sysscio.c](SystemInformer/sysscio.c)
- [SystemInformer/sysscmem.c](SystemInformer/sysscmem.c)
- [SystemInformer/tokprp.c](SystemInformer/tokprp.c)
- [phlib/include/phintrnl.h](phlib/include/phintrnl.h)

</details>



This page details the lifecycle of the System Informer application with an emphasis on main window initialization, the main message loop, management of tab pages, window and control creation, provider threads, notification icons, the informer window, and system information panels (CPU, memory, and I/O graphs).

For related details on process tree view and other providers, see [4.2 Process Provider and Tree View](). For plugin integration, see [6.1 Plugin Architecture and Integration](). For settings, see [4.3 Settings and Configuration]().

---

## Application Entry Point and Initialization

System Informer starts execution at the standard Windows GUI entry function `wWinMain` implemented in [SystemInformer/main.c:53-210]().

The initialization follows these key steps:

1. **Core Library Initialization**: Calls `PhInitializePhLib` to initialize core phlib components and policy systems.
2. **Startup Parameter Processing and Privileges**: Parses command line parameters via `PhpProcessStartupParameters` [SystemInformer/main.c:79-80]() and enables privileges via `PhpEnablePrivileges`.
3. **Service Mode Execution**: If started as a service (`RunAsServiceMode` or `PhSvc`), shifts to `PhRunAsServiceStart` or `PhSvcMain` [SystemInformer/main.c:82-85, 138-147]().
4. **GUI Components and Plugins**: Initializes GUI support (`PhGuiSupportInitialization`), app settings, and loads plugins via `PhLoadPlugins` [SystemInformer/main.c:87-132]().
5. **Kernel Driver Initialization**: Sets up kernel monitoring via `PhInitializeKsi` [SystemInformer/main.c:102-105]().
6. **Main Window Creation**: Calls `PhMainWndInitialization` [SystemInformer/mainwnd.c:90-138]() to register the window class, create the main window, and initialize controls.
7. **Message Loop Execution**: Runs `PhMainMessageLoop` [SystemInformer/main.c:218-267]() to process window messages.
8. **Shutdown and Cleanup**: Cleans up ksi support, unloads plugins, and terminates via `PhExitApplication` [SystemInformer/main.c:205-211]().

```mermaid
graph TD
    Start["wWinMain"] --> PhLibInit["PhInitializePhLib"]
    PhLibInit --> PolicyInit["Initialize policies"]
    PolicyInit --> Params["PhpProcessStartupParameters"]
    Params --> Privileges["PhpEnablePrivileges"]
    Privileges --> ServiceCheck{"RunAsServiceMode?"}
    ServiceCheck -->|Yes| ServiceMain["PhRunAsServiceStart & Exit"]
    ServiceCheck -->|No| GuiInit["PhGuiSupportInitialization"]
    GuiInit --> Settings["PhInitializeAppSettings"]
    Settings --> PrevInstance["PhInitializePreviousInstance"]
    PrevInstance --> KsiInit["PhInitializeKsi"]
    KsiInit --> Controls["Initialize UI & controls"]
    Controls --> Plugins["PhLoadPlugins"]
    Plugins --> MainWndInit["PhMainWndInitialization"]
    MainWndInit --> MessageLoop["PhMainMessageLoop"]
    MessageLoop --> Cleanup["Cleanup & PhExitApplication"]
```

Sources: [SystemInformer/main.c:53-210](), [SystemInformer/mainwnd.c:90-138]()

---

## Single Instance Detection

To prevent multiple simultaneous instances, System Informer uses `SETTING_ALLOW_ONLY_ONE_INSTANCE` [SystemInformer/settings.c:24]().

The function `PhInitializePreviousInstance` [SystemInformer/main.c:450-598]() implements this by:
- Creating a mutant object named `"SiMutant_<PID>"` in the session namespace.
- Enumerating existing mutants with the `"SiMutant_` prefix.
- Locating the previous instance's main window and posting a activation message (`WM_PH_ACTIVATE`), then exiting the current process.

Sources: [SystemInformer/main.c:450-598](), [SystemInformer/settings.c:24]()

---

## Main Window Creation and Initialization

The main window setup is handled by `PhMainWndInitialization` [SystemInformer/mainwnd.c:90-138]() and its `WM_CREATE` event handler in `PhMwpWndProc` [SystemInformer/mainwnd.c:160-191]().

Key activities include:
- Registering the main window class (`PhMwpInitializeWindowClass`).
- Loading window position and scalable DPI-aware size [SystemInformer/mainwnd.c:111-116]().
- Creating the window handle via `CreateWindow` [SystemInformer/mainwnd.c:120-132]().
- Initializing DPI metrics, controls, fonts, themes, and provider threads [SystemInformer/mainwnd.c:165-184]().
- Queuing a delayed initialization worker item (`PhMwpLoadStage1Worker`) [SystemInformer/mainwnd.c:189]().

Sources: [SystemInformer/mainwnd.c:90-191]()

---

## Window Class Registration and Globals

`PhMwpInitializeWindowClass` retrieves the class name from settings (`SETTING_MAIN_WINDOW_CLASS_NAME`), populates `WNDCLASSEX` with `PhMwpWndProc`, and registers it via `RegisterClassEx`.

Global state variables maintained for the main window include:
- `PhMainWndHandle`: Main window `HWND` [SystemInformer/mainwnd.c:51]()
- `PhMainWndExiting`: Exiting state flag [SystemInformer/mainwnd.c:52]()
- `PhMainWndProc`: Window procedure pointer [SystemInformer/mainwnd.c:54]()
- Provider registrations: `PhMwpProcessProviderRegistration`, `PhMwpServiceProviderRegistration`, `PhMwpNetworkProviderRegistration` [SystemInformer/mainwnd.c:57-59]()

Sources: [SystemInformer/mainwnd.c:43-65]()

---

## Window Controls and Tab System

The main window hosts a tab control managing views like Processes, Services, and Network, each backed by a `PhTreeNew` control [SystemInformer/mainwnd.c:446-547]().

- `PhMwpInitializeControls` creates the tab control (`WC_TABCONTROL`), allocates `PH_MAIN_TAB_PAGE` structures, and instantiates tab content windows [SystemInformer/mainwnd.c:446-547]().
- Tab pages are stored in `PageList` and respond to `PH_MAIN_TAB_PAGE_CALLBACK` messages [SystemInformer/include/mainwnd.h:114-158]().

Sources: [SystemInformer/mainwnd.c:446-547](), [SystemInformer/include/mainwnd.h:114-158]()

---

## Provider Threads and Periodic Updates

System Informer uses dedicated provider threads to asynchronously query system data:
- `PhPrimaryProviderThread`: Handles process provider queries [SystemInformer/main.c:42]()
- `PhSecondaryProviderThread`: Handles services and network providers [SystemInformer/main.c:43]()
- `PhTertiaryProviderThread`: Reserved for plugins [SystemInformer/main.c:44]()

`PhMwpInitializeProviders` registers and starts these background update workers [SystemInformer/mainwnd.c:333-358](). Runtime update intervals are modified using `PhMwpApplyUpdateInterval` [SystemInformer/mainwnd.c:426-433]().

Sources: [SystemInformer/main.c:42-44](), [SystemInformer/mainwnd.c:333-433]()

---

## Main Message Loop and Filters

`PhMainMessageLoop` processes messages via `GetMessage`, checking registered message loop filters, translation accelerators, and dialog message routing (`IsDialogMessage`) [SystemInformer/main.c:218-267](). Each iteration drains `BaseAutoPool` to manage memory efficiently [SystemInformer/main.c:199, 265]().

Sources: [SystemInformer/main.c:218-267]()

---

## Notification Icon (Tray Icon) System

The notification icon system (`notifico.c`) manages tray presence, icon events, and notification masks:
- `PhMwpNotifyIconNotifyMask` controls active icon event subscriptions [SystemInformer/mainwnd.c:62]().
- Handles interaction via `WM_PH_NOTIFY_ICON_MESSAGE` [SystemInformer/include/mainwnd.h:26]() to support mini-info popups and window restoration.

Sources: [SystemInformer/mainwnd.c:62-64](), [SystemInformer/include/mainwnd.h:26]()

---

## The Informer Window

The informer window subsystem (`informer.c`, `informerwnd.c`, resource IDs `IDD_INFORMER`, `IDD_PROCINFORMER`) provides auxiliary notification overlays and popup summaries for processes and system status events.

Sources: [SystemInformer/resource.h:148-149]()

---

## System Information Panels (CPU, Memory, I/O Graphs)

System Informer includes extensive system information dialogs and panels (defined in `sysinfo.c`, `syssccpu.c`, `sysscmem.c`, `sysscio.c`). 

```mermaid
graph TD
    SysInfoInit["PhSipInitializeSysInfoDialog"] --> CpuSection["PhSipCpuSectionCallback\n(SystemInformer/syssccpu.c)"]
    SysInfoInit --> MemSection["PhpSipMemorySMBIOSCallback\n(SystemInformer/sysscmem.c)"]
    SysInfoInit --> IoSection["IoSectionCallback\n(SystemInformer/sysscio.c)"]
    CpuSection --> CpuGraph["CpuGraphHandle & CpuDialog"]
    MemSection --> MemGraph["CommitGraphHandle & PhysicalGraphHandle"]
    IoSection --> IoGraph["IoGraphHandle"]
```

### CPU Information Panel (`syssccpu.c`)
- Managed by `PhSipCpuSectionCallback` and `PhSipCpuDialogProc` [SystemInformer/syssccpu.c:70-138]().
- Tracks kernel and user CPU usage history (`PhCpuKernelHistory`, `PhCpuUserHistory`), context switches, interrupts, DPCs, and processor frequencies [SystemInformer/syssccpu.c:147-152]().

### Memory Information Panel (`sysscmem.c`)
- Managed by memory graph callbacks and `PhpSipMemorySMBIOSCallback` [SystemInformer/sysscmem.c:148-156]().
- Displays commit charge, physical memory usage, pool allocation deltas, page faults, and SMBIOS memory device properties (form factor, type, speed) [SystemInformer/sysscmem.c:27-133]().

### I/O Information Panel (`sysscio.c`)
- Manages read/write disk activity graphs, throughput deltas, and file system statistics.

Sources: [SystemInformer/syssccpu.c:70-190](), [SystemInformer/sysscmem.c:27-156](), [SystemInformer/resource.h:86-92]()

---

# Page: Process Provider and Tree View

# Process Provider and Tree View

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [SystemInformer/colsetmgr.c](SystemInformer/colsetmgr.c)
- [SystemInformer/findobj.c](SystemInformer/findobj.c)
- [SystemInformer/heapinfo.c](SystemInformer/heapinfo.c)
- [SystemInformer/hndllist.c](SystemInformer/hndllist.c)
- [SystemInformer/hndlprv.c](SystemInformer/hndlprv.c)
- [SystemInformer/hndlstat.c](SystemInformer/hndlstat.c)
- [SystemInformer/include/actions.h](SystemInformer/include/actions.h)
- [SystemInformer/include/heapstruct.h](SystemInformer/include/heapstruct.h)
- [SystemInformer/include/hndllist.h](SystemInformer/include/hndllist.h)
- [SystemInformer/include/hndlprv.h](SystemInformer/include/hndlprv.h)
- [SystemInformer/include/memlist.h](SystemInformer/include/memlist.h)
- [SystemInformer/include/memprv.h](SystemInformer/include/memprv.h)
- [SystemInformer/include/miniinfo.h](SystemInformer/include/miniinfo.h)
- [SystemInformer/include/miniinfop.h](SystemInformer/include/miniinfop.h)
- [SystemInformer/include/modlist.h](SystemInformer/include/modlist.h)
- [SystemInformer/include/modprv.h](SystemInformer/include/modprv.h)
- [SystemInformer/include/procprp.h](SystemInformer/include/procprp.h)
- [SystemInformer/include/procprpp.h](SystemInformer/include/procprpp.h)
- [SystemInformer/include/procprv.h](SystemInformer/include/procprv.h)
- [SystemInformer/include/proctree.h](SystemInformer/include/proctree.h)
- [SystemInformer/include/thrdlist.h](SystemInformer/include/thrdlist.h)
- [SystemInformer/include/thrdprv.h](SystemInformer/include/thrdprv.h)
- [SystemInformer/jobprp.c](SystemInformer/jobprp.c)
- [SystemInformer/memedit.c](SystemInformer/memedit.c)
- [SystemInformer/memlist.c](SystemInformer/memlist.c)
- [SystemInformer/memprot.c](SystemInformer/memprot.c)
- [SystemInformer/memprv.c](SystemInformer/memprv.c)
- [SystemInformer/memrslt.c](SystemInformer/memrslt.c)
- [SystemInformer/memsrch.c](SystemInformer/memsrch.c)
- [SystemInformer/memsrcht.c](SystemInformer/memsrcht.c)
- [SystemInformer/miniinfo.c](SystemInformer/miniinfo.c)
- [SystemInformer/modlist.c](SystemInformer/modlist.c)
- [SystemInformer/modprv.c](SystemInformer/modprv.c)
- [SystemInformer/plugman.c](SystemInformer/plugman.c)
- [SystemInformer/procprp.c](SystemInformer/procprp.c)
- [SystemInformer/procprv.c](SystemInformer/procprv.c)
- [SystemInformer/proctree.c](SystemInformer/proctree.c)
- [SystemInformer/prpgenv.c](SystemInformer/prpgenv.c)
- [SystemInformer/prpggen.c](SystemInformer/prpggen.c)
- [SystemInformer/prpghndl.c](SystemInformer/prpghndl.c)
- [SystemInformer/prpgmem.c](SystemInformer/prpgmem.c)
- [SystemInformer/prpgmod.c](SystemInformer/prpgmod.c)
- [SystemInformer/prpgperf.c](SystemInformer/prpgperf.c)
- [SystemInformer/prpgstat.c](SystemInformer/prpgstat.c)
- [SystemInformer/prpgthrd.c](SystemInformer/prpgthrd.c)
- [SystemInformer/prpgvdm.c](SystemInformer/prpgvdm.c)
- [SystemInformer/prpgwmi.c](SystemInformer/prpgwmi.c)
- [SystemInformer/sessprp.c](SystemInformer/sessprp.c)
- [SystemInformer/thrdlist.c](SystemInformer/thrdlist.c)
- [SystemInformer/thrdprv.c](SystemInformer/thrdprv.c)
- [plugins/ExtendedTools/firmware.c](plugins/ExtendedTools/firmware.c)
- [plugins/ExtendedTools/firmware_editor.c](plugins/ExtendedTools/firmware_editor.c)
- [plugins/ExtendedTools/tpm_editor.c](plugins/ExtendedTools/tpm_editor.c)
- [plugins/ToolStatus/filter.c](plugins/ToolStatus/filter.c)

</details>



This page covers the detailed implementation of System Informer's process monitoring component, including the provider-consumer pattern for process data collection and the process tree view UI. It explains process enumeration, asynchronous query stages, tree node management, integration of sub-providers for threads, modules, memory, and handles, and the management of process properties.

---

## Overview

System Informer's process monitoring pipeline is designed to efficiently gather and display detailed information about all processes running on the system. This is implemented via a **Process Provider** (`[SystemInformer/procprv.c:14-42]()`) that enumerates and maintains process data asynchronously, and a **Process Tree View** (`[SystemInformer/proctree.c:14-19]()`) that presents a rich, hierarchical view of processes while handling on-demand queries for expensive data.

The implementation separates core process data (`PH_PROCESS_ITEM`, `[SystemInformer/include/procprv.h:148-210]()`) and UI representation (`PH_PROCESS_NODE`, `[SystemInformer/include/proctree.h:167-180]()`) to optimize for responsiveness and scalability. Additionally, sub-providers supply information about a process’s threads, loaded modules, virtual memory regions, and handles.

Sources: `[SystemInformer/procprv.c:14-42]()`, `[SystemInformer/proctree.c:14-19]()`

---

## Provider-Consumer Pattern and Process Enumeration

The process provider acts as a producer, scanning the system periodically:
- It queries the system process snapshot using `NtQuerySystemInformation` at interval ticks.
- Maintains a hash set (`PhProcessHashSet`, `[SystemInformer/procprv.c:182]`) of all active `PH_PROCESS_ITEM` instances keyed by `ProcessId` for $O(1)$ lookup.
- Tracks creation, updates, and removal of process items, firing callbacks for consumer components such as the process tree to update the UI.
- Handles multi-threaded processing using worker threads for extended queries.

### Process Item Storage and Lookup

Processes are stored in a 256-bucket hash set, indexed using a simple function accounting for typical PID alignment (`[SystemInformer/procprv.c:60-61]()`):

```c
#define PROCESS_ID_BUCKETS 64
#define PROCESS_ID_TO_BUCKET_INDEX(ProcessId) ((HandleToUlong(ProcessId) / 4) & (PROCESS_ID_BUCKETS - 1))
```

Each bucket's entries are protected by a queued lock (`PhProcessHashSetLock`, `[SystemInformer/procprv.c:184]()`).

Key lookup and enumeration functions:
- `PhpLookupProcessItem` (`[SystemInformer/procprv.c:431]()`) - finds an active process item.
- `PhReferenceProcessItem` (`[SystemInformer/procprv.c:450]()`) - thread-safe reference counting on process items.
- `PhEnumProcessItems` (`[SystemInformer/procprv.c:478]()`) - enumerates all active processes.

Diagram: Process Hash Set and Lookup Code Entities
```mermaid
graph TB
    HS["PhProcessHashSet[256]"] --> PI["PH_PROCESS_ITEM instances"]
    Lock["PhProcessHashSetLock"] --> HS
    
    subgraph "Code Entities"
        Lookup["PhpLookupProcessItem(ProcessId)"]
        Ref["PhReferenceProcessItem(ProcessId)"]
        Enum["PhEnumProcessItems()"]
    end
    
    Lookup --> HS
    Ref --> Lookup
    Enum --> HS
```

Sources: `[SystemInformer/procprv.c:60-184]`, `[SystemInformer/procprv.c:431-478]()`

---

## Asynchronous Multi-Stage Process Queries

Certain process details (e.g., file icons, version info, signature verification) are expensive and performed asynchronously in two stages to minimize UI thread blocking (`[SystemInformer/procprv.c:19-22]()`).

- **Stage 1: Basic extended info** (`[SystemInformer/procprv.c:63-99]()`)
  - Icon extraction
  - Version info
  - Command line
  - Username resolution (via SID cache)
  - Job membership status
  - Console host PID
  - .NET detection, immersive status flags
- **Stage 2: Advanced verification** (`[SystemInformer/procprv.c:102-115]()`)
  - Signature verification result
  - Packed executable detection via imports count
  - Image coherency checks (memory vs. disk)

### Data Structures

Queries are represented by `PH_PROCESS_QUERY_S1_DATA` and `PH_PROCESS_QUERY_S2_DATA`, derived from a base `PH_PROCESS_QUERY_DATA`, queued in SLISTs (`[SystemInformer/procprv.c:63-115]()`):

```c
typedef struct _PH_PROCESS_QUERY_DATA
{
    SLIST_ENTRY ListEntry;
    ULONG Stage;
    PPH_PROCESS_ITEM ProcessItem;
} PH_PROCESS_QUERY_DATA;

typedef struct _PH_PROCESS_QUERY_S1_DATA
{
    PH_PROCESS_QUERY_DATA Header;
    PPH_STRING CommandLine;
    PPH_IMAGELIST_ITEM IconEntry;
    PH_IMAGE_VERSION_INFO VersionInfo;
    HANDLE ConsoleHostProcessId;
    PPH_STRING UserName;
    union { ULONG Flags; struct { ULONG IsDotNet : 1; /*...*/ }; };
} PH_PROCESS_QUERY_S1_DATA;

typedef struct _PH_PROCESS_QUERY_S2_DATA
{
    PH_PROCESS_QUERY_DATA Header;
    VERIFY_RESULT VerifyResult;
    PPH_STRING VerifySignerName;
    BOOLEAN IsPacked;
    ULONG ImportFunctions;
    ULONG ImportModules;
    PH_IMAGE_VERSION_INFO VersionInfo;
    NTSTATUS ImageCoherencyStatus;
    FLOAT ImageCoherency;
} PH_PROCESS_QUERY_S2_DATA;
```

### Flow

Diagram: Asynchronous Query Pipeline
```mermaid
graph LR
    SystemScan["Periodic System Scan"]
    ItemUpdate["Update PH_PROCESS_ITEM"]
    
    Stage1Queue["PhProcessQueryDataListHead"]
    Stage2Queue["Stage 2 SLIST Queue"]
    
    Stage1Worker["PhpProcessQueryStage1"]
    Stage2Worker["PhpProcessQueryStage2"]
    
    SystemScan --> ItemUpdate
    ItemUpdate -->|Queue| Stage1Queue
    ItemUpdate -->|Queue| Stage2Queue
    
    Stage1Queue --> Stage1Worker
    Stage2Queue --> Stage2Worker
    
    Stage1Worker -->|Post results| ItemUpdate
    Stage2Worker -->|Post results| ItemUpdate
```

Sources: `[SystemInformer/procprv.c:63-115]`, `[SystemInformer/procprv.c:689-916]`, `[SystemInformer/procprv.c:918-1095]()`

---

## Process Records and Historical Data

Processes that have exited but are still referenced by statistics buffers are maintained in a separate **Process Record** store (`[SystemInformer/procprv.c:24-37]()`). This allows references by process name or PID when displaying historical maximum usage data.

- Records are sorted by creation time, with processes of the same creation time linked in a doubly-linked list (`[SystemInformer/procprv.c:32-37]()`).
- Efficient binary search is used when searching by PID and timestamp.
- Key for resolving max CPU/IO history buffers to process names during statistics display.

Diagram: Process Record Store and History
```mermaid
graph TB
    PRList["PhProcessRecordList"]
    PRLock["PhProcessRecordListLock"]
    
    CreateRecord["PhpCreateProcessRecord"]
    AddRecord["PhpAddProcessRecord"]
    FindRecord["PhFindProcessRecord"]
    RemoveRecord["PhpRemoveProcessRecord"]
    
    MaxCpuHistory["PhMaxCpuHistory"]
    MaxIoHistory["PhMaxIoHistory"]
    
    CreateRecord --> AddRecord --> PRList --> PRLock
    MaxCpuHistory --> FindRecord
    MaxIoHistory --> FindRecord
    RemoveRecord --> PRList
```

Sources: `[SystemInformer/include/procprv.h:130-337]`, `[SystemInformer/procprv.c:3344-3446]()`

---

## Process Tree View Components

### PH_PROCESS_NODE: UI Representation of a Process

Each running process is represented in the tree view via a `PH_PROCESS_NODE` (`[SystemInformer/include/proctree.h:167-180]()`):
- Wraps a `PH_PROCESS_ITEM` pointer.
- Contains parent and children nodes for hierarchy (`[SystemInformer/include/proctree.h:178-179]()`).
- Cached column text strings in `TextCache[PHPRTLC_MAXIMUM]` (`[SystemInformer/include/proctree.h:182]()`).
- `ValidMask` indicating updated extended fields (`[SystemInformer/include/proctree.h:186]()`).

Diagram: Process Node Data Layout
```mermaid
graph TB
    subgraph "Node Management"
        NodeHash["ProcessNodeHashSet"]
        NodeList["ProcessNodeList"]
        RootList["ProcessNodeRootList"]
    end
    
    node["PH_PROCESS_NODE"]
    node -->|Reference| ProcessItem["PH_PROCESS_ITEM"]
    node --> ParentNode["Parent Pointer"]
    node --> ChildrenList["Children List"]
    node --> TextCache["TextCache Array"]
    node --> ValidMask["ValidMask"]
    node --> ShState["ShState"]
```

Sources: `[SystemInformer/include/proctree.h:166-318]`, `[SystemInformer/proctree.c:414-530]()`

---

## Tree Node Management and Parent-Child Relationships

When adding a process node, the system attempts to find a valid parent by matching the parent's PID with the child's `ParentProcessId` (`[SystemInformer/proctree.c:414-436]()`). Parent-child validation ensures no incorrectly nested nodes when PIDs are reused:
- On Windows 10 RS3+ or higher: uses `ProcessSequenceNumber` validation (`[SystemInformer/proctree.c:425-428]()`).
- Older systems use process creation time comparison (`[SystemInformer/proctree.c:430-433]()`).

Sources: `[SystemInformer/proctree.c:414-530]()`

---

## Text Caching, Invalidation, and On-Demand Queries

To maintain UI performance during refresh:
- On each cycle tick, extended column text caches are invalidated (zeroed).
- Columns for `Name` and `PID` remain cached indefinitely.
- Graph buffers used for CPU/memory/I/O histories are invalidated.

When TreeNew requests a column’s text (via `TN_GET_CELL_TEXT`), cached text is returned if available, otherwise generated on-demand using `PhpGetProcessTreeCellText` (`[SystemInformer/proctree.c:1222]()`).

Sources: `[SystemInformer/proctree.c:720-789]`, `[SystemInformer/proctree.c:1222-2683]`, `[SystemInformer/include/proctree.h:183]()`

---

## Columns and Provider Flags

Columns correspond to `PHPRTLC_*` constants (`[SystemInformer/include/proctree.h:21-135]()`). Only visible columns are active for data retrieval. A mask `PhProcessProviderFlagsMask` (`[SystemInformer/include/procprv.h:57]()`) uses `PH_PROCESS_PROVIDER_FLAG_*` flags (`[SystemInformer/include/procprv.h:31-55]()`) to skip unused expensive queries.

Sources: `[SystemInformer/proctree.c:276-321]`, `[SystemInformer/include/procprv.h:31-55]()`

---

## Sub-Providers for Threads, Modules, Memory, and Handles

Process properties and sub-views integrate specialized sub-providers:
- **Threads**: Managed via `thrdprv.c` and `thrdlist.c` (`[SystemInformer/thrdlist.c:72-131]()`).
- **Modules**: Managed via `modprv.c` and `modlist.c` (`[SystemInformer/modprv.c:116-160]()`, `[SystemInformer/modlist.c:62-128]()`).
- **Memory**: Managed via `memprv.c` and `memlist.c` (`[SystemInformer/memprv.c:12-28]()`).
- **Handles**: Managed via `hndlprv.c` and `hndllist.c` (`[SystemInformer/hndlprv.c:29-75]()`).

Diagram: Sub-Providers Integration
```mermaid
graph LR
    ProcessItem["PH_PROCESS_ITEM"] --> ProcessNode["PH_PROCESS_NODE"]
    ProcessNode --> PropContext["PH_PROCESS_PROPCONTEXT"]
    PropContext --> PropertySheet["Process Properties Dialog"]

    PropertySheet --> ThreadList["thrdlist.c"]
    PropertySheet --> ModuleList["modlist.c"]
    PropertySheet --> MemoryList["memlist.c"]
    PropertySheet --> HandleList["hndllist.c"]

    ThreadProv["thrdprv.c"] --> ThreadList
    ModuleProv["modprv.c"] --> ModuleList
    MemoryProv["memprv.c"] --> MemoryList
    HandleProv["hndlprv.c"] --> HandleList
```

Sources: `[SystemInformer/thrdprv.c:12-209]`, `[SystemInformer/modprv.c:1-160]`, `[SystemInformer/memprv.c:12-229]`, `[SystemInformer/hndlprv.c:29-75]`, `[SystemInformer/procprp.c:40-85]()`

---

## Process Properties Dialog

The process properties dialog (`[SystemInformer/procprp.c:40-85]()`) encapsulates detailed information across multiple property pages, managed by `PH_PROCESS_PROPCONTEXT`.

Sources: `[SystemInformer/procprp.c:40-195]`, `[SystemInformer/prpggen.c:25-231]()`

---

# Page: Settings and Configuration

# Settings and Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [SystemInformer/SystemInformer.rc](SystemInformer/SystemInformer.rc)
- [SystemInformer/appsup.c](SystemInformer/appsup.c)
- [SystemInformer/include/appsup.h](SystemInformer/include/appsup.h)
- [SystemInformer/include/mainwnd.h](SystemInformer/include/mainwnd.h)
- [SystemInformer/include/mainwndp.h](SystemInformer/include/mainwndp.h)
- [SystemInformer/include/phapp.h](SystemInformer/include/phapp.h)
- [SystemInformer/include/phsettings.h](SystemInformer/include/phsettings.h)
- [SystemInformer/itemtips.c](SystemInformer/itemtips.c)
- [SystemInformer/kdump.c](SystemInformer/kdump.c)
- [SystemInformer/main.c](SystemInformer/main.c)
- [SystemInformer/mainwnd.c](SystemInformer/mainwnd.c)
- [SystemInformer/mdump.c](SystemInformer/mdump.c)
- [SystemInformer/options.c](SystemInformer/options.c)
- [SystemInformer/resource.h](SystemInformer/resource.h)
- [SystemInformer/settings.c](SystemInformer/settings.c)
- [SystemInformer/srvctl.c](SystemInformer/srvctl.c)
- [SystemInformer/tokprp.c](SystemInformer/tokprp.c)
- [phlib/include/json.h](phlib/include/json.h)
- [phlib/include/settings.h](phlib/include/settings.h)
- [phlib/json.c](phlib/json.c)
- [phlib/settings.c](phlib/settings.c)

</details>



## Overview

This document details the comprehensive settings system of System Informer, covering how settings are defined, persisted, cached, accessed programmatically, and surfaced in the UI through the options dialog and object property pages. It explains the dual-mode persistent storage (file-based or registry), the JSON serialization support, the cached settings mechanism for performance, the modular options dialog system allowing both built-in and plugin sections, and the handle/token property pages influenced by settings.

Sources: [phlib/settings.c:1-60](), [SystemInformer/settings.c:1-40]()

---

## Settings Storage Architecture

System Informer supports multiple persistent settings storage formats, primarily preferring a portable JSON file (`settings.json`) but with graceful fallback to legacy XML, binary, and registry storage. Settings are organized in an internal hash table (`PhSettingsHashtable`) keyed by setting names and accessed via strict typed APIs.

At startup, the system executes an initialization sequence that determines the best available storage backend, loads defaults and existing settings, and caches frequently used settings into global variables for runtime speed.

```mermaid
graph TD
    AppStart["Application Startup"]
    InitSettings["PhSettingsInitialization"]
    DetermineStore["Determine Settings Store"]
    LoadDefaults["Register Defaults PhAddDefaultSettings"]
    LoadStored["Load Settings File or Reg Key"]
    CacheSettings["PhUpdateCachedSettings"]
    Runtime["Application Runtime"]
    SaveSettings["PhSettingsSave"]

    AppStart --> InitSettings
    InitSettings --> DetermineStore
    DetermineStore --> JsonFile["JSON File .json"]
    DetermineStore --> XmlFile["XML File .xml"]
    DetermineStore --> RegistryKey["Registry Key"]
    DetermineStore --> BinFile["Legacy Binary .bin"]
    DetermineStore --> KeyFile["Key File .dat"]

    JsonFile --> LoadDefaults
    XmlFile --> LoadDefaults
    RegistryKey --> LoadDefaults
    BinFile --> LoadDefaults
    KeyFile --> LoadDefaults

    LoadDefaults --> LoadStored
    LoadStored --> CacheSettings
    CacheSettings --> Runtime
    Runtime -->|Shutdown| SaveSettings
    SaveSettings --> DetermineStore
```

Settings fallback priority follows `PhSettingsStores` definitions: JSON → XML → Key → Registry → Binary [phlib/settings.c:43-60]().

Sources: [phlib/settings.c:38-65](), [SystemInformer/main.c:66-95]()

---

## Settings Types and Data Model

Settings are stored strictly typed and fall into four primary categories handled by `phlib/settings.c` and `SystemInformer/settings.c`:
- Integer (flags, numeric values, booleans)
- String (paths, labels, configuration strings)
- Integer pair (2D coordinates like window positions)
- Scalable integer pair (DPI-aware sizes with scale metadata)

```mermaid
graph LR
    SettingTypes["Setting Types"] -->|Integer| IntSetting["IntegerSettingType PhGetIntegerSetting"]
    SettingTypes -->|String| StrSetting["StringSettingType PhGetStringSetting"]
    SettingTypes -->|IntegerPair| IntPairSetting["IntegerPairSettingType PhGetIntegerPairSetting"]
    SettingTypes -->|ScalableIntegerPair| ScalableIntPairSetting["ScalableIntegerPairSettingType PhGetScalableIntegerPairSetting"]

    IntSetting --> IntUse["Flags, Integers, Booleans"]
    StrSetting --> StrUse["Paths, Names, Text"]
    IntPairSetting --> IntPairUse["Window Position x,y"]
    ScalableIntPairSetting --> ScalableUse["Sizes @dpi|w,h"]
```

Settings are declared at startup with `PhpAddStringSetting()`, `PhpAddIntegerSetting()`, `PhpAddIntegerPairSetting()`, and `PhpAddScalableIntegerPairSetting()` macros that register the setting name and default value into the global settings table [SystemInformer/settings.c:20-100]().

Sources: [phlib/settings.c:121-180](), [SystemInformer/settings.c:19-119]()

---

## Settings Initialization Sequence

Upon startup, the settings system undergoes several stages managed across `main.c`, `phlib/settings.c`, and `SystemInformer/settings.c`:

```mermaid
sequenceDiagram
    participant Main as main.c wWinMain
    participant Init as PhSettingsInitialization
    participant Defaults as PhAddDefaultSettings
    participant Cache as PhUpdateCachedSettings
    participant MainWnd as PhMainWndInitialization
    participant LoadWin as PhMwpLoadSettings

    Main->>Init: Initialize settings system
    Init->>Defaults: Register default settings
    Defaults-->>Init: Defaults registered
    Init->>Cache: Populate cached global variables
    Cache-->>Main: Settings ready for runtime

    Main->>MainWnd: Initialize main window, UI
    MainWnd->>LoadWin: Load window-specific settings
    LoadWin-->>MainWnd: Loaded window prefs and layout
```

Steps:
1. `PhSettingsInitialization` initializes hash tables and settings infrastructure [phlib/settings.c:108-119]().
2. `PhAddDefaultSettings` registers all default settings entries with initial values [SystemInformer/settings.c:19-119]().
3. `PhUpdateCachedSettings` reads frequently used settings into fast-access global variables [phlib/settings.c:397-520]().
4. `PhMwpLoadSettings` loads window-specific settings such as position, size, and tab selections [SystemInformer/mainwnd.c:112-115]() [SystemInformer/mainwnd.c:174]().

Sources: [SystemInformer/main.c:66-120](), [SystemInformer/mainwnd.c:112-175](), [phlib/settings.c:108-120]()

---

## Cached Settings System

To optimize performance, frequently queried settings are cached in global variables (`PhCs*`), accessible directly without hash table lookup overhead.

```mermaid
graph TD
    GetIntegerSetting["PhGetIntegerSetting"]
    HashTableLookup["Hash Table Search"]
    StringParse["String Parsing"]
    SlowPath["Slow Path microseconds"]

    CachedVariable["Global Cached Variable PhCs*"]
    FastAccess["Fast Path nanoseconds"]

    GetIntegerSetting --> HashTableLookup --> StringParse --> SlowPath
    CachedVariable --> FastAccess
```

Example cached variables include `PhCsUpdateInterval`, `PhCsHighlightingDuration`, and `PhCsScrollToNewProcesses` [SystemInformer/include/phsettings.h:60-70]().

Sources: [SystemInformer/include/phsettings.h:43-213](), [phlib/settings.c:397-520]()

---

## Settings Persistence Flow

Settings persist asynchronously during application exit or on-demand when user options are modified.

```mermaid
sequenceDiagram
    participant User as User Action
    participant MainWnd as Main Window
    participant SettingsAPI as PhMwpSaveSettings
    participant Storage as File/Registry

    User->>MainWnd: Close window
    MainWnd->>SettingsAPI: Save settings on destroy
    SettingsAPI->>Storage: Write window position, size, state
    Storage-->>SettingsAPI: Confirm save

    User->>SettingsAPI: Change setting in Options dialog
    SettingsAPI->>Storage: Save immediately
```

Sources: [SystemInformer/mainwnd.c:192-196](), [phlib/settings.c:540-600]()

---

## Options Dialog Architecture

The options dialog (`SystemInformer/options.c`) provides a hierarchical UI window with a tree view listing sections and a container area hosting each section's dialog (`IDD_OPTIONS`).

```mermaid
graph TB
    OptionsWnd["Options Dialog Window PhOptionsDialogProc"]
    TreeView["Section Tree IDC_SECTIONTREE"]
    Container["Container Pane IDD_CONTAINER"]

    subgraph "Native Sections"
        General["General PhpOptionsGeneralDlgProc"]
        Advanced["Advanced PhpOptionsAdvancedDlgProc"]
        Highlighting["Highlighting PhpOptionsHighlightingDlgProc"]
        Graphs["Graphs PhpOptionsGraphsDlgProc"]
    end

    subgraph "Plugin Sections"
        PluginA["Plugin Section A"]
    end

    OptionsWnd --> TreeView
    OptionsWnd --> Container
    TreeView --> General
    TreeView --> Advanced
    TreeView --> Highlighting
    TreeView --> Graphs
    TreeView --> PluginA

    General --> SettingsAPI["Settings API PhSetIntegerSetting"]
    Advanced --> SettingsAPI
    Highlighting --> SettingsAPI
```

Sections are created using `PhOptionsCreateSection()` and managed globally [SystemInformer/options.c:113-127]().

Sources: [SystemInformer/options.c:32-210]()

---

## Settings Categories and Keys

Settings cover window geometry, process tree options, color schemes, performance metrics, and advanced toggles:
- **Window Settings**: `SETTING_MAIN_WINDOW_POSITION`, `SETTING_MAIN_WINDOW_SIZE`, `SETTING_MAIN_WINDOW_STATE` [SystemInformer/settings.c:20-100]()
- **Process Tree**: `SETTING_HIDE_MICROSOFT_PROCESSES`, `SETTING_SCROLL_TO_NEW_PROCESSES`, `SETTING_SORT_ROOT_PROCESSES` [SystemInformer/settings.c:20-100]()
- **Color & Highlighting**: `ColorNew`, `ColorRemoved`, `ColorOwnProcesses`, `ColorSystemProcesses` [SystemInformer/include/phsettings.h:70-137]()
- **Performance**: `SETTING_UPDATE_INTERVAL`, `SETTING_SAMPLE_COUNT` [SystemInformer/include/phsettings.h:60-70]()
- **Advanced**: `SETTING_ENABLE_ADVANCED_OPTIONS`, `SETTING_ENABLE_PLUGINS`, `SETTING_ENABLE_KERNEL_DRIVER` [SystemInformer/settings.c:20-45]()

Sources: [SystemInformer/settings.c:20-120](), [SystemInformer/include/phsettings.h:40-213]()

---

## Programmatic Settings Access

The API provides strongly typed getters and setters:
- `PhGetIntegerSetting()`, `PhSetIntegerSetting()` [phlib/settings.c:121-220]()
- `PhGetStringSetting()`, `PhSetStringSetting()` [phlib/settings.c:121-210]()
- `PhGetIntegerPairSetting()`, `PhSetIntegerPairSetting()` [phlib/settings.c:223-260]()
- `PhGetScalableIntegerPairSetting()`, `PhSetScalableIntegerPairSetting()` [phlib/settings.c:161-179]()

Sources: [phlib/settings.c:121-390]()

---

## Plugin Settings Integration

Plugins leverage the settings system to register custom configuration keys during startup and add their own options sections via `PhOptionsCreateSection()` [SystemInformer/options.c:113-127]().

Sources: [SystemInformer/options.c:113-150](), [phlib/settings.c:1-120]()

---

## Settings File Format

- **JSON Format**: Primary portable format (`settings.json`), parsed using `json-c` via `phlib/json.c` [phlib/json.c:67-169]() with strict UTF-8 validation [phlib/json.c:100-145]().
- **XML Format**: Legacy XML fallback [phlib/settings.c:43-60]().
- **Binary Format**: Packed binary format with `PH_SETTINGS_BIN_HEADER` signature `'BPHN'` (`0x4E485042`) [phlib/settings.c:67-84]().

Sources: [phlib/json.c:1-279](), [phlib/settings.c:43-84]()

---

## Handle and Token Property Pages

Settings also influence object property pages:
- **Handle Property Pages (`hndlprp.c`)**: Manage handle attributes, security permissions, and device naming support [phlib/hndlinfo.c:110-130]().
- **Token Property Pages (`tokprp.c`)**: Implemented via `TOKEN_PAGE_CONTEXT`, rendering process token categories such as groups, privileges, capabilities, claims, and attribute trees (`PhpAttributeTreeNewCallback`) [SystemInformer/tokprp.c:98-120]().

Sources: [SystemInformer/tokprp.c:98-225](), [phlib/hndlinfo.c:100-130]()

---

# Summary Diagram: Settings System Components and Key Code Modules

```mermaid
graph LR
    subgraph "Settings Core"
        SettingsHashtable["PhSettingsHashtable Hash Table"]
        SettingsAPI["PhGet/PhSet Functions phlib/settings.c"]
        SettingsCaches["Cached Vars PhCs*"]
        StorageBackend["JSON/XML/BIN Storage phlib/settings.c"]
        JsonParser["JSON Parser phlib/json.c"]
    end

    subgraph "Options Dialog"
        OptionsMain["PhShowOptionsDialog SystemInformer/options.c"]
        OptionsSections["PPH_OPTIONS_SECTION Objects"]
        SectionProcs["DlgProcs PhpOptionsGeneralDlgProc"]
    end

    subgraph "Object Property Pages"
        HandleProp["Handle Property Pages SystemInformer/hndlprp.c"]
        TokenProp["Token Property Pages SystemInformer/tokprp.c"]
    end

    SettingsAPI --> SettingsHashtable
    SettingsAPI --> StorageBackend
    StorageBackend --> JsonParser
    SettingsAPI --> SettingsCaches
    OptionsMain --> OptionsSections
    OptionsSections --> SectionProcs
    SettingsAPI --> OptionsMain
    SettingsAPI --> HandleProp
    SettingsAPI --> TokenProp
```

Sources: [phlib/settings.c:38-120](), [SystemInformer/options.c:32-130](), [SystemInformer/tokprp.c:98-120]()

---

# References and Sources

- Settings system core and defaults: [phlib/settings.c:1-630](), [SystemInformer/settings.c:1-400]()
- JSON serialization: [phlib/json.c:1-279]()
- Options dialog: [SystemInformer/options.c:1-600]()
- Cached settings and macros: [SystemInformer/include/phsettings.h:1-300](), [SystemInformer/settings.c:390-520]()
- Handle property page context and usage: [SystemInformer/hndlprp.c:1-140](), [phlib/hndlinfo.c:100-130]()
- Token property pages and dialogs: [SystemInformer/tokprp.c:1-250]()

Sources: [phlib/settings.c:1-630](), [SystemInformer/settings.c:1-400](), [phlib/json.c:1-279](), [SystemInformer/options.c:1-600](), [SystemInformer/include/phsettings.h:1-300](), [SystemInformer/tokprp.c:1-250]()

---

# Page: Actions and Elevation

# Actions and Elevation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [SystemInformer/SystemInformer.def](SystemInformer/SystemInformer.def)
- [SystemInformer/actions.c](SystemInformer/actions.c)
- [SystemInformer/devprv.c](SystemInformer/devprv.c)
- [SystemInformer/include/devprv.h](SystemInformer/include/devprv.h)
- [SystemInformer/include/netlist.h](SystemInformer/include/netlist.h)
- [SystemInformer/include/netprv.h](SystemInformer/include/netprv.h)
- [SystemInformer/include/phsvc.h](SystemInformer/include/phsvc.h)
- [SystemInformer/include/phsvcapi.h](SystemInformer/include/phsvcapi.h)
- [SystemInformer/include/phsvccl.h](SystemInformer/include/phsvccl.h)
- [SystemInformer/include/srvlist.h](SystemInformer/include/srvlist.h)
- [SystemInformer/include/srvprv.h](SystemInformer/include/srvprv.h)
- [SystemInformer/mwpgnet.c](SystemInformer/mwpgnet.c)
- [SystemInformer/mwpgproc.c](SystemInformer/mwpgproc.c)
- [SystemInformer/mwpgsrv.c](SystemInformer/mwpgsrv.c)
- [SystemInformer/netlist.c](SystemInformer/netlist.c)
- [SystemInformer/netprv.c](SystemInformer/netprv.c)
- [SystemInformer/phsvc/clapi.c](SystemInformer/phsvc/clapi.c)
- [SystemInformer/phsvc/svcapi.c](SystemInformer/phsvc/svcapi.c)
- [SystemInformer/phsvc/svcapiport.c](SystemInformer/phsvc/svcapiport.c)
- [SystemInformer/phsvc/svcclient.c](SystemInformer/phsvc/svcclient.c)
- [SystemInformer/runas.c](SystemInformer/runas.c)
- [SystemInformer/srvlist.c](SystemInformer/srvlist.c)
- [SystemInformer/srvprv.c](SystemInformer/srvprv.c)
- [phlib/basesup.c](phlib/basesup.c)
- [phlib/hvsocketcontrol.c](phlib/hvsocketcontrol.c)
- [phlib/include/hvsocketcontrol.h](phlib/include/hvsocketcontrol.h)
- [phlib/include/phbasesup.h](phlib/include/phbasesup.h)
- [phlib/include/phnative.h](phlib/include/phnative.h)
- [phlib/include/phnativeinl.h](phlib/include/phnativeinl.h)
- [phlib/include/phsup.h](phlib/include/phsup.h)
- [phlib/include/phutil.h](phlib/include/phutil.h)
- [phlib/native.c](phlib/native.c)
- [phlib/util.c](phlib/util.c)
- [plugins/HardwareDevices/HardwareDevices.vcxproj.filters](plugins/HardwareDevices/HardwareDevices.vcxproj.filters)
- [plugins/HardwareDevices/deviceprops.c](plugins/HardwareDevices/deviceprops.c)
- [plugins/HardwareDevices/devices.h](plugins/HardwareDevices/devices.h)
- [plugins/HardwareDevices/devicetree.c](plugins/HardwareDevices/devicetree.c)
- [plugins/HardwareDevices/main.c](plugins/HardwareDevices/main.c)
- [plugins/HardwareDevices/prpsh.c](plugins/HardwareDevices/prpsh.c)
- [plugins/HardwareDevices/prpsh.h](plugins/HardwareDevices/prpsh.h)

</details>



This page documents the action execution system within System Informer, detailing how user-initiated operations are performed, how privileges are managed, and how integration with the `PhSvc` service, Run As dialog, service control, network provider, and device provider is handled. It covers the architecture, common patterns, specific action functions, and error handling mechanisms.

## System Architecture

The action execution system in System Informer is designed for consistent user experience and resilience in privilege handling. It supports operations across a spectrum of privilege contexts: direct user-accessible NT APIs, elevation prompts, and an elevated service component called `PhSvc`. This allows transparent privilege escalation when required by the operation.

The core data flow bridges natural language descriptions of user actions to concrete codebase functions within `[SystemInformer/actions.c]()`:

Title: Action Execution and Elevation Data Flow
```mermaid
graph TD
    UserAction["User Action Initiated<br/>e.g. PhUiTerminateProcesses"] --> ConfirmDialog["Confirmation Dialog<br/>PhShowConfirmMessage"]
    ConfirmDialog --> DirectAttempt["Direct Execution<br/>NtTerminateProcess"]
    DirectAttempt --> CheckAccess{"Check<br/>Operation Result"}
    
    CheckAccess -->|Success| ShowResult["Show Result<br/>PhShowStatus Dialog"]
    CheckAccess -->|STATUS_ACCESS_DENIED| ElevPrompt["Elevation Prompt<br/>PhpShowElevatePrompt<br/>Task Dialog"]
    
    ElevPrompt --> UserDecision{"User<br/>Confirms?"}
    UserDecision -->|Cancel| ShowResult
    UserDecision -->|Continue| PhSvcConnect["Connect to PhSvc<br/>PhUiConnectToPhSvc"]
    
    PhSvcConnect --> PhSvcExec["Execute via PhSvc<br/>PhSvcCallControlProcess"]
    PhSvcExec --> ShowResult
    
    PhSvcConnect -.->|Fallback| KphExec["Execute via Kernel Driver<br/>KphTerminateProcess"]
    KphExec -.-> ShowResult
```

Sources: [SystemInformer/actions.c:361-569](), [SystemInformer/actions.c:202-307]()

---

## Action Function Interface Pattern

All exposed action functions follow a consistent naming and structural pattern to ensure maintainability and a uniform interface across `[SystemInformer/actions.c]()`.

The public APIs typically come in two variants for each action:
- **Single item variant:** Operates on a single object, e.g., `PhUiTerminateProcess` [SystemInformer/actions.c:361-400]().
- **Multiple items variant:** Operates on a batch of objects, e.g., `PhUiTerminateProcesses` [SystemInformer/actions.c:401-460]().

Title: Public API to Implementation Flow
```mermaid
graph LR
    subgraph "Public API Pattern"
        PhUiSingle["PhUiTerminateProcess<br/>Single item variant"]
        PhUiMultiple["PhUiTerminateProcesses<br/>Batch variant"]
    end
    
    subgraph "Implementation Layers"
        Confirm["Confirmation Phase<br/>PhShowConfirmMessage"]
        Execute["Execution Phase<br/>NtTerminateProcess"]
        Elevate["Elevation Phase<br/>PhUiConnectToPhSvc"]
        Report["Reporting Phase<br/>PhShowStatus"]
    end
    
    PhUiSingle --> Confirm
    PhUiMultiple --> Confirm
    Confirm --> Execute
    Execute --> Elevate
    Elevate --> Report
```

Sources: [SystemInformer/actions.c:361-569](), [SystemInformer/SystemInformer.def:220-284]()

---

## Core Action Functions by Category

### Process Operations

System Informer provides a comprehensive set of actions for process management including lifecycle control, priority adjustment, memory management, and advanced flags via `[SystemInformer/actions.c]()`.

Title: Process Action Subsystems
```mermaid
graph TB
    subgraph "Lifecycle Actions"
        TermProc["PhUiTerminateProcesses<br/>NtTerminateProcess"]
        SuspProc["PhUiSuspendProcesses<br/>NtSuspendProcess"]
        ResProc["PhUiResumeProcesses<br/>NtResumeProcess"]
    end
    
    subgraph "Priority & Scheduling"
        PriClass["PhUiSetPriorityClassProcesses<br/>NtSetInformationProcess"]
        IoPri["PhUiSetIoPriorityProcesses<br/>NtSetInformationProcess"]
    end
    
    subgraph "Memory & State"
        EmptyWS["PhUiEmptyWorkingSetProcesses<br/>EmptyWorkingSet"]
        ReduceWS["PhUiReduceWorkingSetProcesses<br/>SetProcessWorkingSetSize"]
    end
    
    TermProc --> PriClass
    SuspProc --> EmptyWS
```

Sources: [SystemInformer/actions.c:361-569](), [SystemInformer/actions.c:691-852]()

---

### Thread Operations

Thread actions follow similar patterns with control over thread lifecycle, priority, and scheduling flags implemented in `[SystemInformer/actions.c]()`.

| Function | Native API | Purpose |
| :--- | :--- | :--- |
| `PhUiTerminateThreads` [SystemInformer/actions.c:571-600]() | `NtTerminateThread` | Terminate a thread |
| `PhUiSuspendThreads` [SystemInformer/actions.c:601-630]() | `NtSuspendThread` | Pause thread execution |
| `PhUiResumeThreads` [SystemInformer/actions.c:631-660]() | `NtResumeThread` | Resume thread execution |
| `PhUiSetPriorityThread` [SystemInformer/actions.c:1048-1100]() | `NtSetInformationThread` | Set thread priority |

Sources: [SystemInformer/actions.c:571-689](), [SystemInformer/actions.c:1048-1275]()

---

### Service Operations

Service operations involve start, stop, pause, continue, delete, and batch variants thereof using Service Control Manager APIs wrapped in `[SystemInformer/actions.c]()`.

Title: Service Action Control Flow
```mermaid
graph LR
    subgraph "Single Service"
        Start["PhUiStartService<br/>ControlService"]
        Stop["PhUiStopService<br/>ControlService"]
        Delete["PhUiDeleteService<br/>DeleteService"]
    end
    
    subgraph "Batch Service Operations"
        StartMulti["PhUiStartServices<br/>Iterate array"]
        StopMulti["PhUiStopServices<br/>Iterate array"]
    end
    
    Start --> StartMulti
    Stop --> StopMulti
```

Sources: [SystemInformer/actions.c:5035-5238](), [SystemInformer/actions.c:5240-5409]()

---

## Elevation and Privilege Escalation

### Elevation Decision Flow

System Informer checks for access-denied errors and controls elevation behavior based on user settings retrieved via `PhGetIntegerSetting` in `[SystemInformer/actions.c]()`.

Title: Elevation Decision Flow
```mermaid
graph TD
    Execute["Execute Action<br/>NtTerminateProcess"] --> CheckStatus{"Check<br/>NTSTATUS"}
    CheckStatus -->|NT_SUCCESS| Return["Return Success"]
    CheckStatus -->|Error| IsAccessDenied{"STATUS_ACCESS_DENIED<br/>or STATUS_PRIVILEGE_NOT_HELD?"}
    
    IsAccessDenied -->|No| Return
    IsAccessDenied -->|Yes| GetElevLevel["Read Elevation Level<br/>PhGetIntegerSetting"]
    
    GetElevLevel --> ElevLevel{"Elevation Level Value?"}
    ElevLevel -->|Never (0)| NoAction["Fail Without Elevation"]
    ElevLevel -->|Prompt (1)| ShowPrompt["Show Elevation Prompt<br/>PhpShowElevatePrompt"]
    ElevLevel -->|Always (2)| ConnectPhSvc["Connect to PhSvc<br/>PhUiConnectToPhSvc"]
    
    ShowPrompt --> UserResponse{"User Chooses Continue?"}
    UserResponse -->|No| NoAction
    UserResponse -->|Yes| ConnectPhSvc
    
    ConnectPhSvc --> RetryAction["Retry Elevated via PhSvc<br/>PhSvcCallControlProcess"]
    RetryAction --> Return
```

Sources: [SystemInformer/actions.c:62-77](), [SystemInformer/actions.c:89-141](), [SystemInformer/actions.c:120-200]()

### Elevation Level Settings

| Level | Enum Value | Behavior |
| :--- | :--- | :--- |
| 0 | `NeverElevateAction` | Fail immediately if access is denied, no elevation prompt |
| 1 | `PromptElevateAction` | Show elevation prompt dialog, require user consent |
| 2 | `AlwaysElevateAction` | Automatically connect to `PhSvc` without prompt |

Sources: [SystemInformer/actions.c:165](), [SystemInformer/settings.c:28]()

---

## PhSvc Integration

`PhSvc` is a privileged service running with elevated rights to perform sensitive operations on behalf of the user interface.

### PhSvc Connection Lifecycle

The client manages connection and disconnection of `PhSvc` with reference counting (`PhSvcReferenceCount`) and locking (`PhSvcStartLock`) for concurrency control in `[SystemInformer/actions.c]()`.

Title: PhSvc State Machine
```mermaid
stateDiagram-v2
    [*] --> Disconnected
    Disconnected --> Connecting: PhUiConnectToPhSvc
    Connecting --> CheckMode: Determine connection mode
    CheckMode --> ConnectNormal: PhSvcCurrentMode = ConnectOnly
    CheckMode --> ConnectElevated: PhSvcCurrentMode = ElevatedConnectOnly
    ConnectNormal --> TryConnect: PhSvcClConnect
    TryConnect --> Connected: Success
    Connecting --> Failed: Error
    Connected --> InUse: Increment RefCount
    InUse --> Disconnecting: PhUiDisconnectFromPhSvc
    Disconnecting --> CheckRef: Decrement RefCount
    CheckRef --> InUse: RefCount > 0
    CheckRef --> Disconnect: RefCount = 0
    Disconnect --> Disconnected: PhSvcClDisconnect
    Failed --> [*]
```

Sources: [SystemInformer/actions.c:46-48](), [SystemInformer/actions.c:202-307](), [SystemInformer/phsvc/clapi.c:100-160]()

### PhSvc API Calls

| Client API Function | Corresponding PhSvc API Call | Purpose |
| :--- | :--- | :--- |
| `PhUiTerminateProcess` [SystemInformer/actions.c:361-460]() | `PhSvcCallControlProcess` [SystemInformer/phsvc/clapi.c:211-239]() | Terminate process with elevated privilege |
| `PhUiSuspendProcess` [SystemInformer/actions.c:461-520]() | `PhSvcCallControlProcess` [SystemInformer/phsvc/clapi.c:211-239]() | Suspend process |
| `PhUiSetPriorityThread` [SystemInformer/actions.c:1048-1100]() | `PhSvcCallControlThread` [SystemInformer/phsvc/clapi.c:240-270]() | Set thread priority |

Sources: [SystemInformer/actions.c:361-569](), [SystemInformer/phsvc/clapi.c:211-270]()

---

## Example: Process Termination Flow

Title: Process Termination Sequence Diagram
```mermaid
sequenceDiagram
    participant User
    participant PhUiTerminateProcesses as PhUiTerminateProcesses
    participant PhShowConfirmMessage as PhShowConfirmMessage
    participant NtTerminateProcess as NtTerminateProcess
    participant PhpShowElevatePrompt as PhpShowElevatePrompt
    participant PhSvcClConnect as PhSvcClConnect
    participant PhSvcCallControlProcess as PhSvcCallControlProcess
    
    User->>PhUiTerminateProcesses: Click Terminate
    PhUiTerminateProcesses->>PhShowConfirmMessage: Confirm termination
    PhShowConfirmMessage-->>User: Dialog shown
    User-->>PhShowConfirmMessage: Click Confirm
    
    loop For each process
        PhUiTerminateProcesses->>NtTerminateProcess: Direct termination attempt
        alt Success
            NtTerminateProcess-->>PhUiTerminateProcesses: STATUS_SUCCESS
        else Access Denied
            NtTerminateProcess-->>PhUiTerminateProcesses: STATUS_ACCESS_DENIED
            PhUiTerminateProcesses->>PhpShowElevatePrompt: Prompt for elevation
            PhpShowElevatePrompt-->>User: Show elevation dialog
            User-->>PhpShowElevatePrompt: Click Continue
            PhUiTerminateProcesses->>PhSvcClConnect: Connect to PhSvc
            PhSvcClConnect-->>PhUiTerminateProcesses: Connected
            PhUiTerminateProcesses->>PhSvcCallControlProcess: Request termination via PhSvc
            PhSvcCallControlProcess-->>PhUiTerminateProcesses: Result returned
        end
    end
```

Sources: [SystemInformer/actions.c:361-569](), [SystemInformer/actions.c:50-118]()

---

## Run As Dialog

The Run As dialog enables launching processes under different user credentials and session/desktop contexts, delegating execution to `PhSvc` when elevation or system access is required [SystemInformer/runas.c:157-168]().

Title: Run As Execution Flow
```mermaid
graph TD
    PhShowRunAsDialog["PhShowRunAsDialog"] --> PhpRunAsDlgProc["PhpRunAsDlgProc<br/>Dialog Procedure"]
    PhpRunAsDlgProc --> InputFields["User Input Collection"]
    InputFields --> ProcessCreation["PhExecuteRunAsCommand2 or PhSvcCallInvokeRunAsService"]
```

Sources: [SystemInformer/runas.c:92-168](), [SystemInformer/phsvc/clapi.c:300-328]()

---

## Error Handling and User Feedback

When an operation fails, detailed user feedback is displayed including error codes, formatted messages via `PhGetNtMessage` [phlib/util.c:317-320]() and `PhGetWin32Message` [phlib/util.c:323-327](), and access-denied prompts via `PhpShowErrorAndConnectToPhSvc` [SystemInformer/actions.c:206-224]().

Sources: [SystemInformer/actions.c:120-200](), [phlib/util.c:317-327]()

---

## Device Provider and Network Provider

System Informer's device provider manages enumeration and querying of system devices through `[SystemInformer/devprv.c]()`.

Title: Device Provider Functions
```mermaid
graph TD
    Init["PhDeviceProviderInitialization"] --> Enum["PhEnumDeviceResources"]
    Enum --> Lookup["PhLookupDeviceItem"]
    Lookup --> Query["PhGetDeviceProperty"]
```

Sources: [SystemInformer/devprv.c:12-74](), [SystemInformer/SystemInformer.def:51-74]()

---

## Implementation Notes

- **Thread Safety:** `PhSvcReferenceCount` uses atomic interlocked operations `_InterlockedIncrement` and `_InterlockedDecrement` with `PhSvcStartLock` to serialize startup [SystemInformer/actions.c:46-48]().
- **Batch Optimization:** Multi-object action handlers display a single confirmation dialog, track progress, aggregate errors, and elevate once per batch.
- **Confirmation Dialogs:** Standardized task dialogs are wrapped by `PhShowConfirmMessage` [phlib/util.c:409-427]() to centralize confirmation prompts.

Sources: [SystemInformer/actions.c:46-48](), [phlib/util.c:409-427]()

# End of 4.4 Actions and Elevation

---

# Page: Kernel Driver (KSystemInformer)

# Kernel Driver (KSystemInformer)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [KSystemInformer/KSystemInformer.vcxproj](KSystemInformer/KSystemInformer.vcxproj)
- [KSystemInformer/KSystemInformer.vcxproj.filters](KSystemInformer/KSystemInformer.vcxproj.filters)
- [KSystemInformer/cid_tracking.c](KSystemInformer/cid_tracking.c)
- [KSystemInformer/dynimp.c](KSystemInformer/dynimp.c)
- [KSystemInformer/hash.c](KSystemInformer/hash.c)
- [KSystemInformer/include/kph.h](KSystemInformer/include/kph.h)
- [KSystemInformer/include/ntfill.h](KSystemInformer/include/ntfill.h)
- [KSystemInformer/ksidll.vcxproj](KSystemInformer/ksidll.vcxproj)
- [KSystemInformer/main.c](KSystemInformer/main.c)
- [KSystemInformer/protection.c](KSystemInformer/protection.c)
- [KSystemInformer/util.c](KSystemInformer/util.c)
- [KSystemInformer/verify.c](KSystemInformer/verify.c)
- [kphlib/include/kphlibbase.h](kphlib/include/kphlibbase.h)
- [kphlib/kphlib_km.filters](kphlib/kphlib_km.filters)
- [kphlib/kphlib_km.vcxproj](kphlib/kphlib_km.vcxproj)
- [kphlib/kphlib_km.vcxproj.filters](kphlib/kphlib_km.vcxproj.filters)
- [kphlib/kphlib_um.vcxproj.filters](kphlib/kphlib_um.vcxproj.filters)

</details>



The Kernel Driver (`KSystemInformer.sys`) is a foundational component providing privileged kernel-mode capabilities for the System Informer application. It enables monitoring of system activities and implements protection and verification features which require kernel privileges. This driver works closely with the user-mode companion DLL (`ksi.dll`) and the phlib library to deliver comprehensive system information to the main application [KSystemInformer/main.c:130-180]().

---

## Architecture Overview

KSystemInformer follows a modular, layered architecture designed to maximize flexibility and maintainability. The driver adapts dynamically to various Windows versions using a sophisticated dynamic data system, and integrates with user-mode using filter ports for message-based communication. The kernel driver hosts specialized informer subsystems responsible for tracking process, thread, file, registry, and silo activities while providing cryptographic verification and protection mechanisms [KSystemInformer/main.c:140-235]().

```mermaid
graph TB
    subgraph "KSystemInformer Driver Space"
        main_c["DriverEntry & Lifecycle (KSystemInformer/main.c)"]
        comms_c["Filter Port & Client Management (KSystemInformer/comms.c)"]
        dyndata_c["Dynamic Data & Version Adaptation (KSystemInformer/dyndata.c)"]
        cid_tracking_c["CID Table & Context Tracking (KSystemInformer/cid_tracking.c)"]
        protection_c["Object Protection & Handle Stripping (KSystemInformer/protection.c)"]
        hash_c_verify_c["File Hashing & Verification (KSystemInformer/hash.c & verify.c)"]

        subgraph "Informer Subsystems"
            proc_inf["Process Informer (KSystemInformer/informer_process.c)"]
            thread_inf["Thread Informer (KSystemInformer/informer_thread.c)"]
            file_inf["File Informer (KSystemInformer/informer_file.c)"]
            reg_inf["Registry Informer (KSystemInformer/informer_registry.c)"]
            image_inf["Image Informer (KSystemInformer/informer_image.c)"]
            silo_inf["Silo Informer (KSystemInformer/informer_silo.c)"]
        end
    end

    subgraph "User Mode"
        ksi_dll["Companion DLL (ksi.dll)"]
        phlib["Core Library (phlib)"]
    end

    ksi_dll <--"ALPC Filter Port Messaging"--> comms_c
    main_c --> dyndata_c
    main_c --> comms_c
    comms_c --> proc_inf
    proc_inf --> cid_tracking_c
    cid_tracking_c --> protection_c
    file_inf --> hash_c_verify_c
    protection_c --> image_inf
    silo_inf --> proc_inf
```

Sources:
- [KSystemInformer/main.c:130-180]()
- [KSystemInformer/include/kph.h:12-90]()
- [KSystemInformer/cid_tracking.c:57-170]()
- [KSystemInformer/protection.c:161-237]()
- [KSystemInformer/hash.c:10-125]()
- [KSystemInformer/verify.c:34-93]()

---

## Subsystems and Child Pages

The kernel driver's internal design is split into distinct subsystems, each responsible for specific aspects of system monitoring, protection, or communication. Documentation for detailed internals of each subsystem is provided in respective child pages.

### 5.1 Dynamic Data Configuration

KSystemInformer employs a version-agnostic dynamic data system to support multiple Windows builds transparently. This system loads a signed configuration (`ksidyn.bin`) containing offsets to critical kernel structures like `EPROCESS` and `HANDLE_TABLE_ENTRY`. This approach avoids the need to recompile or maintain separate driver binaries for each Windows version [kphlib/kphlib_km.vcxproj:46-49]().

- The `KPH_DYN_CONFIG` structure and function `KphActivateDynData` drive this subsystem [kphlib/include/kphdyn.h]().
- This mechanism allows safe and reliable access to kernel internals that differ across OS versions [kphlib/kphlib_km.vcxproj:46-49]().

For detailed description, see [Dynamic Data Configuration](#5.1).

Sources:
- [kphlib/kphlib_km.vcxproj:46-49]()
- [KSystemInformer/dynimp.c:48-76]()

### 5.2 Driver Architecture and Communication

Communication between the kernel driver and user-mode components is built on top of Windows Filter Manager (`FltMgr`) filter ports and asynchronous message queues [KSystemInformer/main.c:150-168]().

- The driver initializes its core communication via `KsiInitialize` [KSystemInformer/main.c:158-167]().
- Clients are managed through connection routines and message dispatching handlers [KSystemInformer/main.c:130-180]().
- The message protocol (`kphlib`) defines request and event messages exchanged across user-kernel boundaries [kphlib/kphlib_km.vcxproj:60-75]().
- The companion DLL (`ksi.dll`) in user mode actively communicates with the driver using these ports [KSystemInformer/ksidll.vcxproj:39-50]().

For details, see [Driver Architecture and Communication](#5.2).

Sources:
- [KSystemInformer/main.c:130-180]()
- [KSystemInformer/ksidll.vcxproj:39-50]()
- [kphlib/kphlib_km.vcxproj:60-75]()

### 5.3 Context Tracking and Protection

To maintain precise awareness of processes and threads, the driver keeps an internal Client ID (CID) tracking table mapping process and thread IDs to context objects [KSystemInformer/cid_tracking.c:57-170]().

- `KphpLookupContext` and related helper functions store references to `PKPH_PROCESS_CONTEXT` and `PKPH_THREAD_CONTEXT` [KSystemInformer/cid_tracking.c:57-170]().
- Process contexts carry metadata such as protection states and sequence numbers [KSystemInformer/util.c:166-196]().
- The driver applies access validation (`KphpShouldAllowObjectAccess`) and object protections based on these contexts [KSystemInformer/protection.c:161-237]().
- Informers are implemented for process, thread, file, registry, image loading, and silos to track system events [KSystemInformer/main.c:80-104]().

For full details, see [Context Tracking and Protection](#5.3).

Sources:
- [KSystemInformer/cid_tracking.c:57-170]()
- [KSystemInformer/util.c:166-196]()
- [KSystemInformer/protection.c:161-237]()
- [KSystemInformer/main.c:80-104]()

### 5.4 Hashing and Verification

The kernel driver incorporates high-performance hashing capabilities using `BCrypt` to compute digest hashes of files and modules [KSystemInformer/hash.c:10-125]().

- Extended Attributes (EA) caching is used to optimize repeated hashing operations [KSystemInformer/hash.c:19-64]().
- Windows Authenticode signature verification is integrated to verify binary integrity [KSystemInformer/verify.c:17-40]().
- Cryptographic key material and algorithms are defined internally with strict verification routines [KSystemInformer/verify.c:41-93]().

For elaboration, see [Hashing and Verification](#5.4).

Sources:
- [KSystemInformer/hash.c:19-64]()
- [KSystemInformer/verify.c:17-93]()

---

## Kernel Runtime Utilities

The driver includes utility functions and structures optimized for kernel-mode execution:

| Utility | IRQL Constraint | Description |
|---------|-----------------|-------------|
| `KphAllocateNPaged` | ≤ DISPATCH_LEVEL | Non-paged pool allocator for kernel objects [KSystemInformer/protection.c:63-70](). |
| `KphAllocatePaged` | ≤ APC_LEVEL | Paged pool allocator usable at lower IRQL. |
| `KphBinarySearch` | ≤ HIGH_LEVEL | Sorted array binary search via `bsearch_s` [KSystemInformer/util.c:33-50](). |
| `KphQuickSort` | ≤ HIGH_LEVEL | In-place quicksort implementation via `qsort_s` [KSystemInformer/util.c:61-73](). |
| `KphSearchMemory` | ≤ HIGH_LEVEL | Pattern searching within memory buffers [KSystemInformer/util.c:86-156](). |

These utilities enforce IRQL correctness with appropriate assertions and macros from `kph.h` [KSystemInformer/include/kph.h:36-72]().

Sources:
- [KSystemInformer/include/kph.h:36-72]()
- [KSystemInformer/util.c:33-156]()
- [KSystemInformer/protection.c:63-70]()

---

## Mapping Natural Language Concepts to Driver Code Entities

This table bridges high-level system concepts to exact code symbols within the driver:

| Concept | Code Entity | Source File and Lines |
|---------|-------------|----------------------|
| Process Context Tracking | `PKPH_PROCESS_CONTEXT`, `KphGetProcessContext` | [KSystemInformer/cid_tracking.c:115-122]() |
| Thread Context Tracking | `PKPH_THREAD_CONTEXT`, `KphGetThreadContext` | [KSystemInformer/cid_tracking.c:162-169]() |
| Dynamic Import Routine | `KphDynamicImport`, `KphGetSystemRoutineAddress` | [KSystemInformer/dynimp.c:48-98]() |
| Object Access Control | `KphpShouldAllowObjectAccess` | [KSystemInformer/protection.c:161-166]() |
| Signature Verification | `KphpPublicKeys`, `KphKeyTypeProd` | [KSystemInformer/verify.c:34-46]() |
| File Hashing & EA Cache | `KphpHashEaCacheInfo` | [KSystemInformer/hash.c:108-117]() |

Sources:
- [KSystemInformer/cid_tracking.c:115-169]()
- [KSystemInformer/dynimp.c:48-98]()
- [KSystemInformer/protection.c:161-166]()
- [KSystemInformer/verify.c:34-46]()
- [KSystemInformer/hash.c:108-117]()

---

# Summary

The `KSystemInformer` kernel driver is a robust component built for system monitoring, security, and communication. Its modular subsystems provide dynamic kernel adaptation, context tracking, interprocess communication, object protection, and cryptographic verification.

For detailed discussion of each major subsystem, please explore the linked child pages:

- [Dynamic Data Configuration](#5.1)
- [Driver Architecture and Communication](#5.2)
- [Context Tracking and Protection](#5.3)
- [Hashing and Verification](#5.4)

---

*End of Section 5: Kernel Driver (KSystemInformer)*

---

# Page: Dynamic Data Configuration

# Dynamic Data Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [KSystemInformer/dyndata.c](KSystemInformer/dyndata.c)
- [kphlib/include/kphdyn.h](kphlib/include/kphdyn.h)
- [kphlib/kphdyn.c](kphlib/kphdyn.c)
- [kphlib/kphdyn.xml](kphlib/kphdyn.xml)
- [tools/CustomBuildTool/DynData.cs](tools/CustomBuildTool/DynData.cs)

</details>





The Dynamic Data Configuration is a critical subsystem within System Informer that enables the kernel driver (`KSystemInformer.sys`) to operate correctly across multiple Windows versions without recompilation. It manages a version-agnostic system that resolves kernel structure offsets dynamically at runtime, addressing the constant evolution of Windows kernel data structures.

## Purpose and Scope

Windows kernel structures frequently change with each Windows release, affecting field offsets and layout. Hardcoding offsets for a specific kernel version results in maintenance challenges and incompatibility issues for the kernel driver.

The Dynamic Data Configuration system provides a robust solution by:

- Maintaining an XML manifest (`kphdyn.xml`) with offset information mapped to multiple kernel versions and architectures
- Incorporating a custom build-time code generator (`DynData.cs`) that parses the manifest and generates C headers, source, and binary data files representing the dynamic offset information
- Loading and activating the appropriate configuration at runtime in the kernel via the function `KphActivateDynData`
- Exposing a unified `KPH_DYN_CONFIG` structure that contains all offsets and related metadata for efficient runtime access

This system enables seamless kernel version compatibility, cryptographically verifies the config data, and facilitates simple API access for offset retrieval.

Sources: [kphlib/kphdyn.xml:1-126](), [tools/CustomBuildTool/DynData.cs:1-143](), [KSystemInformer/dyndata.c:1-229]()

---

## Architecture Overview

The dynamic data configuration system is composed of two primary phases: Build-time preparation and Runtime activation within the kernel driver.

```mermaid
flowchart TD
    subgraph Build_Process
        XMLManifest["kphdyn.xml\n(Version and offset manifest)"] --> CodeGen["DynData.cs\n(Code generator)"]
        CodeGen --> HeaderFile["kphdyn.h\n(Offset structure definitions)"]
        CodeGen --> SourceFile["kphdyn.c\n(Embedded binary config)"]
        CodeGen --> BinaryFile["ksidyn.bin\n(Binary config file)"]
        CodeGen --> SignatureFile["ksidyn.sig\n(Config digital signature)"]
    end

    subgraph Runtime_Process
        HeaderFile --> Driver["KSystemInformer.sys\n(Driver code)"]
        SourceFile --> Driver
        Driver --> InitModules["KphpInitializeDynModules()\nScan loaded kernel modules"]
        InitModules --> Activate["KphActivateDynData()\nActivate dynamic config"]
        BinaryFile --> Activate
        SignatureFile --> Activate

        Activate --> LookupConfig["Find matching offset config"]
        LookupConfig --> CreateDynObject["Create and initialize KPH_DYN object"]
        CreateDynObject --> StoreReference["Atomically update KphpDynData"]
        StoreReference --> UseAPI["KphReferenceDynData()\nAccess dynamic offsets in driver"]
    end
```

**Explanation:**

- At build-time, `kphdyn.xml` contains offset data for various Windows kernel versions and architectures.
- `DynData.cs` parses this manifest and generates:
  - The `kphdyn.h` header file with structure definitions for offsets.
  - The `kphdyn.c` source file embedding the compiled and signed config data as a constant byte array.
  - Binary (`ksidyn.bin`) and signature (`ksidyn.sig`) files used for external validation or loading.
- At runtime, the kernel driver:
  - Detects loaded kernel modules and queries their versions.
  - Activates the appropriate offset configuration by validating and parsing the embedded config.
  - Creates a kernel object (`KPH_DYN`) encapsulating offsets as `ULONG` values for efficient access.
  - Stores a global reference usable throughout the driver lifecycle.

Sources: [kphlib/kphdyn.xml:1-42](), [tools/CustomBuildTool/DynData.cs:20-93](), [KSystemInformer/dyndata.c:62-229]()

---

## Configuration Data Structure

The core data structure is `KPH_DYN_CONFIG` which holds the current dynamic configuration:

```mermaid
classDiagram
    class KPH_DYN_CONFIG {
        +ULONG Version
        +BYTE SessionTokenPublicKey[539]
        +ULONG Count
        +KPH_DYN_DATA Data[]
    }

    class KPH_DYN_DATA {
        +USHORT Class
        +USHORT Machine
        +ULONG TimeDateStamp
        +ULONG SizeOfImage
        +ULONG Offset
    }

    class KPH_DYN_KERNEL_FIELDS {
        +USHORT EgeGuid
        +USHORT EpObjectTable
        +USHORT EreGuidEntry
        +USHORT HtHandleContentionEvent
        +USHORT OtName
        +USHORT OtIndex
        +USHORT ObDecodeShift
        +USHORT ObAttributesShift
        +USHORT AlpcCommunicationInfo
        +USHORT AlpcOwnerProcess
        +USHORT AlpcConnectionPort
        +USHORT AlpcServerCommunicationPort
        +USHORT AlpcClientCommunicationPort
        +USHORT AlpcHandleTable
        +USHORT AlpcHandleTableLock
        +USHORT AlpcAttributes
        +USHORT AlpcAttributesFlags
        +USHORT AlpcPortContext
        +USHORT AlpcPortObjectLock
        +USHORT AlpcSequenceNo
        +USHORT AlpcState
        +USHORT KtInitialStack
        +USHORT KtStackLimit
        +USHORT KtStackBase
        +USHORT KtKernelStack
        +USHORT KtReadOperationCount
        +USHORT KtWriteOperationCount
        +USHORT KtOtherOperationCount
        +USHORT KtReadTransferCount
        +USHORT KtWriteTransferCount
        +USHORT KtOtherTransferCount
        +USHORT MmSectionControlArea
        +USHORT MmControlAreaListHead
        +USHORT MmControlAreaLock
        +USHORT EpSectionObject
    }

    class KPH_DYN_LXCORE_FIELDS {
        +USHORT LxPicoProc
        +USHORT LxPicoProcInfo
        +USHORT LxPicoProcInfoPID
        +USHORT LxPicoThrdInfo
        +USHORT LxPicoThrdInfoTID
    }

    class KPH_DYN {
        +ULONG EgeGuid
        +ULONG EpObjectTable
        +ULONG EreGuidEntry
        +ULONG HtHandleContentionEvent
        +ULONG OtName
        +ULONG OtIndex
        +ULONG ObDecodeShift
        +ULONG ObAttributesShift
        +ULONG AlpcCommunicationInfo
        +ULONG AlpcOwnerProcess
        +ULONG AlpcConnectionPort
        +ULONG AlpcServerCommunicationPort
        +ULONG AlpcClientCommunicationPort
        +ULONG AlpcHandleTable
        +ULONG AlpcHandleTableLock
        +ULONG AlpcAttributes
        +ULONG AlpcAttributesFlags
        +ULONG AlpcPortContext
        +ULONG AlpcPortObjectLock
        +ULONG AlpcSequenceNo
        +ULONG AlpcState
        +ULONG KtInitialStack
        +ULONG KtStackLimit
        +ULONG KtStackBase
        +ULONG KtKernelStack
        +ULONG KtReadOperationCount
        +ULONG KtWriteOperationCount
        +ULONG KtOtherOperationCount
        +ULONG KtReadTransferCount
        +ULONG KtWriteTransferCount
        +ULONG KtOtherTransferCount
        +ULONG MmSectionControlArea
        +ULONG MmControlAreaListHead
        +ULONG MmControlAreaLock
        +ULONG EpSectionObject
        +ULONG LxPicoProc
        +ULONG LxPicoProcInfo
        +ULONG LxPicoProcInfoPID
        +ULONG LxPicoThrdInfo
        +ULONG LxPicoThrdInfoTID
        +PVOID SessionTokenPublicKeyHandle
    }

    KPH_DYN_CONFIG o-- "many" KPH_DYN_DATA
    KPH_DYN_DATA .down.> KPH_DYN_KERNEL_FIELDS : "Present in Fields bytes"
    KPH_DYN_DATA .down.> KPH_DYN_LXCORE_FIELDS : "Present in Fields bytes"
    KPH_DYN_KERNEL_FIELDS -> KPH_DYN : "Converted to ULONG offsets at runtime"
    KPH_DYN_LXCORE_FIELDS -> KPH_DYN
```

### Details:

- `KPH_DYN_CONFIG`:
  - Holds the version identifier for the config data.
  - Contains a large RSA `SessionTokenPublicKey` used for signature verification.
  - Maintains a count and array of `KPH_DYN_DATA` entries.
- `KPH_DYN_DATA`:
  - Represents a kernel module version (class) with its machine architecture, PE timestamp, size, and offset into the `Fields` blob.
- `KPH_DYN_KERNEL_FIELDS` and `KPH_DYN_LXCORE_FIELDS`:
  - Define the specific `USHORT` offsets for kernel structures for Windows and Linux Subsystem respectively.
- `KPH_DYN`:
  - The runtime representation after conversion to fully resolved `ULONG` offsets.
  - Contains a cryptographic key handle `SessionTokenPublicKeyHandle` for runtime validation.

Sources: [kphlib/include/kphdyn.h:10-98](), [KSystemInformer/dyndata.c:18-147]()

---

## XML Database and Build Process

The offset and version database resides in the `kphdyn.xml` manifest, containing multiple version entries like below:

```xml
<dyn>
  <data arch="amd64" version="10.0.10240.16384" file="ntoskrnl.exe" 
        hash="57a0ff848e21e3c79525cfed69141455680f5fe06b46c086775b50da0ca582a5" 
        timestamp="0x559f3c1a" size="0x00852000">1</data>
  <data arch="amd64" version="10.0.10074.0" file="ntoskrnl.exe" 
        hash="6be92e7a65da3f41225c13168098e589c43c89c29fa23c7803018bbcd5d28e5c" 
        timestamp="0x553ad80a" size="0x00842000">1</data>
  <!-- Additional version entries omitted for brevity -->
</dyn>
```

Each `<data>` entry details:

- CPU architecture (e.g., amd64)
- Windows version string
- Kernel module file name (e.g., ntoskrnl.exe)
- SHA-256 module hash for integrity verification
- PE TimeDateStamp and SizeOfImage for version matching
- A reference index mapping to the offset field data

The build tool `DynData.cs` performs these key steps:

- Parses `kphdyn.xml` and validates entries.
- Generates `kphdyn.h` header with offset structure definitions.
- Generates `kphdyn.c` with the embedded dynamic configuration as a byte array (see `KphDynConfig[]` in `kphdyn.c`).
- Produces binary and signed files (`ksidyn.bin` and `ksidyn.sig`) for secure loading.
- Embeds a 539-byte public key as a constant to validate configuration authenticity.

This pipeline ensures the kernel driver is deployed with verified, versioned data enabling it to resolve kernel structure offsets at runtime without code changes.

Sources: [kphlib/kphdyn.xml:1-42](), [tools/CustomBuildTool/DynData.cs:1-93](), [kphlib/kphdyn.c:12-142]()

---

## Module Detection and Classification

The driver recognizes three kernel module classes, defined in `KPH_DYN_MODULE_CLASS` enum:

| Enum                       | Module Name       | Description                   |
|----------------------------|-------------------|-------------------------------|
| `KPH_DYN_CLASS_NTOSKRNL`   | "ntoskrnl.exe"    | Main Windows kernel           |
| `KPH_DYN_CLASS_NTKRLA57`   | "ntkrla57.exe"    | Alternate ARM64 Windows kernel|
| `KPH_DYN_CLASS_LXCORE`     | "lxcore.sys"      | Linux Subsystem for Windows kernel |

At runtime, the call to `KphpInitializeDynModules()` enumerates the loaded kernel modules under `PsLoadedModuleResource`:

```mermaid
flowchart TD
    A["KphpInitializeDynModules()"] --> B["Acquire PsLoadedModuleResource"]
    B --> C["Iterate PsLoadedModuleList"]
    C --> D["Compare module names to supported classes"]
    D -->|Match| E["Read module's PE headers"]
    E --> F["Extract Machine, TimeDateStamp, SizeOfImage"]
    F --> G["Store in KphpDynModules array"]
    D -->|No Match| H["Continue next module"]
    H --> C
    G --> I["Release PsLoadedModuleResource"]
    I --> J["Return"]
```

This populates an internal table of detected kernel modules and their metadata, enabling version-specific offset lookups.

Sources: [KSystemInformer/dyndata.c:478-555]()

---

## Runtime Initialization and Activation

During driver startup, dynamic data initialization steps are:

1. **Module Scan**: `KphpInitializeDynModules()` detects loaded kernel modules and stores metadata.

2. **Object Type Creation**: Initializes kernel object type `KphpDynDataType` representing dynamic configuration objects.

3. **Dynamic Data Activation - `KphActivateDynData()`**:

   - Validates the configuration data signature using the embedded RSA public key.
   - Parses `KPH_DYN_CONFIG` structure from the embedded `KphDynConfig[]` byte array.
   - Iterates over `KPH_DYN_DATA` entries to locate offsets matching the current kernel modules by comparing `Machine`, `TimeDateStamp`, `SizeOfImage`.
   - Converts offset values from `USHORT` to `ULONG` and initializes a `KPH_DYN` object with these offsets.
   - Creates a cryptographic key handle for session token validation.
   - Atomically updates the global `KphpDynData` reference with the new active configuration.

```mermaid
flowchart TD
    Start["KphActivateDynData()"] --> VerifySig["Verify signature with embedded public key"]
    VerifySig --> ParseConfig["Parse KPH_DYN_CONFIG"]
    ParseConfig --> LoopEntries["For each KPH_DYN_DATA entry"]
    LoopEntries --> MatchModule["Match kernel module metadata"]
    MatchModule -->|Found| LoadEntry["Load corresponding offset fields"]
    MatchModule -->|Not Found| LoopEntries
    LoadEntry --> CreateObj["Allocate and initialize KPH_DYN object"]
    CreateObj --> CreateKey["Create session token public key handle"]
    CreateKey --> StoreRef["Atomically store KphpDynData reference"]
    StoreRef --> End["Return STATUS_SUCCESS"]
```

4. The driver accesses the active dynamic offsets via `KphReferenceDynData()`, which provides a safe reference-counted pointer to the in-memory offset configuration.

Sources: [KSystemInformer/dyndata.c:228-375](), [kphlib/kphdyn.c:13-143]()

---

## Using Dynamic Data in the Driver

The kernel driver accesses dynamic offsets with the following pattern:

```c
PKPH_DYN dynData = KphReferenceDynData();
if (dynData != NULL)
{
    // Use dynamic offsets safely, for example accessing EPROCESS's ObjectTable:
    PVOID objTable = *(PVOID *)((ULONG_PTR)process + dynData->EpObjectTable);

    // ...perform operations using offsets...

    // Release ref count when done
    KphDereferenceObject(dynData);
}
```

- `KphReferenceDynData()` returns a pointer to the active `KPH_DYN` object with a reference increment.
- Offsets are stored as `ULONG` values, allowing safe pointer arithmetic for various kernel structures.
- This method enables transparent support for multiple Windows versions.

Sources: [KSystemInformer/dyndata.c:68-77]()

---

## Security Considerations

To ensure integrity and trustworthiness, the dynamic data config system imposes these security measures:

- **Embedded Public Key**: A fixed 539-byte RSA public key embedded in the generated files is used for signature verification of `kphdyn` config data.

- **Signature Verification**: Before applying configuration data, cryptographic signature verification is performed (using `KphVerifyCreateKey()` and related APIs) to prevent tampering.

- **Kernel Object for Dynamic Data**:
  - Dynamic offset configuration is encapsulated in a kernel object (`KphpDynDataType`).
  - Reference counting and proper deletion handle prevent unauthorized modification or premature freeing.
  
- **Atomic Reference Updates**:
  - The global pointer to active offset data is updated atomically to prevent race conditions during concurrent access.

These mechanisms guarantee that only valid, authorized offset configurations are utilized, minimizing security risks in kernel operation.

Sources: [KSystemInformer/dyndata.c:232-266](), [tools/CustomBuildTool/DynData.cs:40-93]()

---

## Field Mappings

The dynamic data stores offsets for numerous critical kernel structure fields:

- **ETW and EPROCESS related fields:**
  - `EgeGuid`, `EpObjectTable`, `EreGuidEntry`, `EpSectionObject`
- **Handle table and object header offsets:**
  - `HtHandleContentionEvent`, `OtName`, `OtIndex`, `ObDecodeShift`, `ObAttributesShift`
- **ALPC communication structures:**
  - `AlpcCommunicationInfo`, `AlpcOwnerProcess`, `AlpcConnectionPort`, `AlpcServerCommunicationPort`, `AlpcClientCommunicationPort`, `AlpcHandleTable`, `AlpcHandleTableLock`, `AlpcAttributes`, `AlpcAttributesFlags`, `AlpcPortContext`, `AlpcPortObjectLock`, `AlpcSequenceNo`, `AlpcState`
- **KTHREAD accounting and stack fields:**
  - `KtInitialStack`, `KtStackLimit`, `KtStackBase`, `KtKernelStack`, `KtReadOperationCount`, `KtWriteOperationCount`, `KtOtherOperationCount`, `KtReadTransferCount`, `KtWriteTransferCount`, `KtOtherTransferCount`
- **Memory manager:**
  - `MmSectionControlArea`, `MmControlAreaListHead`, `MmControlAreaLock`
- **Linux Subsystem (WSL):**
  - `LxPicoProc`, `LxPicoProcInfo`, `LxPicoProcInfoPID`, `LxPicoThrdInfo`, `LxPicoThrdInfoTID`

These mappings allow the kernel driver to safely access system structures across Windows versions for tasks such as event tracing, handle monitoring, and subsystem integration.

Sources: [kphlib/include/kphdyn.h:21-72](), [KSystemInformer/dyndata.c:127-163]()

---

## Performance and Resource Considerations

The dynamic data subsystem is optimized for:

- **One-time initialization:** Module detection and offset activation happen only once at driver load.
- **Memory efficiency:** Compact embedded configuration storage with minimal runtime overhead.
- **Thread safety:** Atomic updates and kernel object reference counting ensure concurrency safety.
- **Low runtime cost:** Simple pointer arithmetic with precomputed offsets avoids complex runtime computations.
- **Build-time offloading:** Complex XML parsing and data preparation are done by `DynData.cs` during build, keeping runtime code simple.

This design balances maintainability and runtime performance for kernel mode operations.

Sources: [KSystemInformer/dyndata.c:60-77](), [tools/CustomBuildTool/DynData.cs:70-94]()

---

## Summary

The Dynamic Data Configuration subsystem in System Informer provides a comprehensive mechanism to support kernel structure offsets across multiple Windows versions through:

- A versioned XML offset manifest (`kphdyn.xml`)
- Build-time code generation (`DynData.cs`)
- Embedded, cryptographically signed binary configuration (`kphdyn.c`)
- Runtime kernel module detection and activation (`KphActivateDynData`)
- A safe kernel object and API for offset access (`KphReferenceDynData` and `KPH_DYN`)

This architecture ensures the kernel driver operates correctly, securely, and efficiently on a broad range of Windows releases without recompilation or manual maintenance of offsets.

---

**References**

- Kernel Field Definitions and Structures: [kphlib/include/kphdyn.h:10-98]()
- Embedded Configuration Data: [kphlib/kphdyn.c:13-143]()
- Runtime Activation and API: [KSystemInformer/dyndata.c:1-229]()
- XML Manifest Examples: [kphlib/kphdyn.xml:1-42]()
- Build-Time Code Generation: [tools/CustomBuildTool/DynData.cs:1-143]()

# End of 5.1 Dynamic Data Configuration

---

# Page: Driver Architecture and Communication

# Driver Architecture and Communication

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [KSystemInformer/cid_table.c](KSystemInformer/cid_table.c)
- [KSystemInformer/comms.c](KSystemInformer/comms.c)
- [KSystemInformer/comms_handlers.c](KSystemInformer/comms_handlers.c)
- [KSystemInformer/include/comms.h](KSystemInformer/include/comms.h)
- [KSystemInformer/include/informer.h](KSystemInformer/include/informer.h)
- [KSystemInformer/include/pooltags.h](KSystemInformer/include/pooltags.h)
- [KSystemInformer/informer.c](KSystemInformer/informer.c)
- [KSystemInformer/kphobject.c](KSystemInformer/kphobject.c)
- [KSystemInformer/ksidll.c](KSystemInformer/ksidll.c)
- [KSystemInformer/ksidll.def](KSystemInformer/ksidll.def)
- [KSystemInformer/session_token.c](KSystemInformer/session_token.c)
- [SystemInformer/ksisup.c](SystemInformer/ksisup.c)
- [kphlib/include/kphapi.h](kphlib/include/kphapi.h)
- [kphlib/include/kphmsg.h](kphlib/include/kphmsg.h)
- [kphlib/include/kphmsgdefs.h](kphlib/include/kphmsgdefs.h)
- [kphlib/include/kphmsgdyn.h](kphlib/include/kphmsgdyn.h)
- [kphlib/kphmsg.c](kphlib/kphmsg.c)
- [kphlib/kphmsgdyn.c](kphlib/kphmsgdyn.c)
- [phlib/global.c](phlib/global.c)
- [phlib/include/kphcomms.h](phlib/include/kphcomms.h)
- [phlib/include/kphuser.h](phlib/include/kphuser.h)
- [phlib/include/phconfig.h](phlib/include/phconfig.h)
- [phlib/kph.c](phlib/kph.c)
- [phlib/kphcomms.c](phlib/kphcomms.c)
- [phnt/include/ntd3dkmt.h](phnt/include/ntd3dkmt.h)
- [phnt/include/phnt.h](phnt/include/phnt.h)

</details>



This page documents the detailed architecture and communication mechanisms of the System Informer kernel driver (`KSystemInformer`). It explains the filter port communication setup, inter-component message passing and protocol, client management in the driver, driver initialization and unload procedures, the role of the `ksi.dll` companion DLL, and the specifics of the `kphlib` message protocol utilized for user-kernel communication.

## Filter Port Communication

System Informer leverages the Windows Filter Manager's communication port (filter port) mechanism to establish and maintain communication between user-mode components and the kernel-mode driver.

### Overview

- **Port Creation**: The driver creates a communication port via the `FltCreateCommunicationPort` API to accept connections [KSystemInformer/comms.c:411-489]().
- **Client Connection**: User-mode applications connect using `FilterConnectCommunicationPort` [phlib/kphcomms.c:300]().
- **Messaging**: Bi-directional message exchange uses `FltSendMessage` and asynchronous `FltGetMessage` calls managed internally.

### Driver-Side Port Management

- **Connection Handling**: The `KphCommsPortConnect` callback processes new client connections. For every connection, a `KPH_CLIENT` object is instantiated which encapsulates state, security context, and communication handles [KSystemInformer/comms.c:411-489]().
- **Disconnection**: The `KphCommsPortDisconnect` routine cleans up client state upon disconnection [KSystemInformer/comms.c:491-519]().
- **Client List Management**: The driver maintains a thread-safe list of connected clients (`KphpConnectedClients` array) protected by the spinlock `KphpConnectedClientsLock` [KSystemInformer/comms.c:47-49]().

### User-Mode Client Connection

The user-mode library `phlib` orchestrates client connection via the `KphConnect` function. Upon failure to connect to an existing port, it attempts driver loading or service creation and retries the connection [phlib/kph.c:93-223](). This mechanism ensures the driver is present and communication channels are established.

#### Communication Flow Diagram: User to Driver Connection

```mermaid
graph TD
    subgraph UserMode ["User Mode Space"]
        A["SystemInformer.exe"] --> B["KphConnect() (phlib/kph.c)"]
        B --> C["FilterConnectCommunicationPort()"]
        C -->|Connection Fails| D["KsiLoadUnloadService() (ksi.dll)"]
        D --> E["Service Control Manager (SCM)"]
    end
    subgraph KernelMode ["Kernel Mode Space"]
        E --> F["DriverEntry() (KSystemInformer/main.c)"]
        F --> G["FltCreateCommunicationPort()"]
        G --> H["KphCommsPortConnect()"]
        H --> I["Create KPH_CLIENT Object"]
    end
    I -->|Connection Accepted| B
    C -->|Success| J["Port Handle Established"]

    classDef default fill:#fff,stroke:#333,stroke-width:2px;
```

Sources: [KSystemInformer/comms.c:411-489](), [phlib/kph.c:93-223](), [phlib/kphcomms.c:300]()

---

## Message Passing and Protocol (`kphlib`)

The communication protocol between user-mode and kernel-mode is implemented via structured messages defined in `kphlib`. This protocol enables requests, responses, and asynchronous notifications.

### Message Structure

- **KPH_MESSAGE**: Core message structure encapsulated in messages passed through the filter port [kphlib/include/kphmsg.h:19-21]().
- **Header**: `KPH_MESSAGE_HEADER` includes metadata such as `MessageId`, `Size`, `Version`, and a `KPHM_CONTEXT` that informs message origin [kphlib/include/kphmsg.h:19-21]().

The `KPHM_CONTEXT` provides:
- Client process and thread identifiers (`CLIENT_ID`).
- Process start keys and tags for security and context validation.
- Attached process context for the thread issuing the message.

#### Class Diagram: Message and Context Structures

```mermaid
classDiagram
    class KPH_MESSAGE {
        +KPH_MESSAGE_HEADER Header
        +union Body
    }
    class KPH_MESSAGE_HEADER {
        +KPH_MESSAGE_ID MessageId
        +ULONG Size
        +ULONG Version
        +KPHM_CONTEXT Context
    }
    class KPHM_CONTEXT {
        +CLIENT_ID ClientId
        +ULONG64 ProcessStartKey
        +PVOID ThreadSubProcessTag
        +HANDLE AttachedProcessId
        +ULONG64 AttachedProcessStartKey
    }

    KPH_MESSAGE "1" *-- "1" KPH_MESSAGE_HEADER : contains
    KPH_MESSAGE_HEADER "1" o-- "1" KPHM_CONTEXT : contains

    classDef default fill:#fff,stroke:#333,stroke-width:2px;
```

Sources: [kphlib/include/kphmsg.h:19-21](), [KSystemInformer/comms.c:55-69]()

### Message Handling

- **User-Mode**: Message reception is handled by `KphpCommsIoCallback` in `phlib/kphcomms.c`, which is triggered by completed asynchronous I/O on the port [phlib/kphcomms.c:107-215]().
- **Kernel-Mode**: Messages arriving via the filter port invoke `KphCommsPortMessage` [KSystemInformer/comms.c:521-589](), which dispatches to specific handlers based on `MessageId`. These handlers process requests or system notifications.

#### Sequence Diagram: Message Request-Response

```mermaid
sequenceDiagram
    participant UM as "User-Mode Client"
    participant KPHLIB as "phlib.dll (KphpCommsIoCallback)"
    participant KPHDRV as "KSystemInformer.sys (KphCommsPortMessage)"
    participant FLTMGR as "Filter Manager"

    UM->>KPHLIB: Send KPH_MESSAGE
    KPHLIB->>FLTMGR: FltSendMessage()
    FLTMGR->>KPHDRV: KphCommsPortMessage()
    KPHDRV->>KPHDRV: Dispatch to handler based on MessageId
    KPHDRV->>FLTMGR: Reply via FltReplyMessage()
    FLTMGR-->>KPHLIB: Receive reply
    KPHLIB-->>UM: Deliver result
```

Sources: [phlib/kphcomms.c:107-215](), [KSystemInformer/comms.c:521-589]()

### Asynchronous Message Queueing

- The driver maintains an asynchronous message queue (`KphpMessageQueue`) for event notifications or status reports intended to be sent to clients asynchronously [KSystemInformer/comms.c:48-52]().
- Worker threads (`KphpMessageQueueThreads`) dequeue messages and deliver them to clients using `FltSendMessage` [KSystemInformer/comms.c:50-52]().
- Messages are wrapped in `KPHM_QUEUE_ITEM` structures to manage targets and message state safely [KSystemInformer/comms.c:23-30]().

#### Message Queue Processing Flow

```mermaid
graph TD
    subgraph KernelDriver ["KSystemInformer.sys"]
        A["Driver Event"] --> B["KphCommsSendMessageAsync()"]
        B --> C["KphpMessageQueue"]
        C --> D["Worker Threads (KphpMessageQueueThreads)"]
        D --> E["FltSendMessage() to Connected Clients"]
    end
    subgraph UserClient ["User-Mode Client"]
        E --> F["KphpCommsIoCallback() (phlib/kphcomms.c)"]
        F --> G["Process Via Registered Callback"]
    end

    classDef default fill:#fff,stroke:#333,stroke-width:2px;
```

Sources: [KSystemInformer/comms.c:23-30](), [KSystemInformer/comms.c:48-52](), [KSystemInformer/comms.c:261-282]()

---

## Client Management

The driver supports managing multiple simultaneous user-mode client connections over its communication port.

### Client Object (`KPH_CLIENT`)

- Contains client-specific state such as:
  - Communication port handle (`Port`) [KSystemInformer/comms.c:441]().
  - Process context information [KSystemInformer/comms.c:440]().
  - Informer settings and configuration [KSystemInformer/comms.c:442]().
  - Security and privilege context [KSystemInformer/comms.c:458-473]().

### Client Tracking

- Connected clients are stored in the `KphpConnectedClients` array, with a count tracked by `KphpConnectedClientsCount` [KSystemInformer/comms.c:48-49]().
- Access to the client list is synchronized using `KphpConnectedClientsLock` (spinlock).
- Functions like `KphGetConnectedClientCount` and `KphpGetInformerClients` allow safe enumeration and retrieval of clients [KSystemInformer/comms.c:98-194]().

### Client Security and Privilege Verification

- Upon connection, the driver verifies the client's permissions and process context to enforce security policies before accepting the communication link [KSystemInformer/comms.c:455-473]().

Sources: [KSystemInformer/comms.c:23-49](), [KSystemInformer/comms.c:98-194]()

---

## Driver Initialization and Unload

### Driver Initialization (`DriverEntry`)

- Initializes kernel objects and dynamic data [KSystemInformer/main.c:100-110]().
- Initializes the communication subsystem (`KphCommsInitialize`) [KSystemInformer/main.c:112]().
- Starts informers for processes, threads, image loads, objects, and registry [KSystemInformer/main.c:217-293]().
- Creates the communication port with `FltCreateCommunicationPort` [KSystemInformer/main.c:295-304]().
- After successful initialization, the driver is ready to accept client connections.

### Driver Unload (`DriverUnload`)

- Closes the filter communication port [KSystemInformer/main.c:320]().
- Stops all informers [KSystemInformer/main.c:322-327]().
- Deletes communication subsystem resources [KSystemInformer/main.c:329]().
- Deletes kernel object types and frees resources [KSystemInformer/main.c:331-347]().

#### Driver Lifecycle Flow

```mermaid
graph TD
    subgraph Initialization ["DriverEntry() (KSystemInformer/main.c)"]
        A["DriverEntry"] --> B["KphObjectInitialize()"]
        B --> C["KphDynInitialize()"]
        C --> D["KphSecurityInitialize()"]
        D --> E["KphCommsInitialize()"]
        E --> F["KphProcessInformerStart()"]
        F --> G["KphThreadInformerStart()"]
        G --> H["KphImageInformerStart()"]
        H --> I["KphObjectInformerStart()"]
        I --> J["KphRegistryInformerStart()"]
        J --> K["FltCreateCommunicationPort()"]
        K --> L["Driver Ready"]
    end
    subgraph Unload ["DriverUnload() (KSystemInformer/main.c)"]
        M["DriverUnload"] --> N["FltCloseCommunicationPort()"]
        N --> O["KphProcessInformerStop()"]
        O --> P["KphThreadInformerStop()"]
        P --> Q["KphImageInformerStop()"]
        Q --> R["KphObjectInformerStop()"]
        R --> S["KphRegistryInformerStop()"]
        S --> T["KphCommsDelete()"]
        T --> U["Cleanup and Exit"]
    end

    classDef default fill:#fff,stroke:#333,stroke-width:2px;
```

Sources: [KSystemInformer/main.c:86-92](), [KSystemInformer/main.c:100-110](), [KSystemInformer/main.c:112](), [KSystemInformer/main.c:217-293](), [KSystemInformer/main.c:295-304](), [KSystemInformer/main.c:316-349]()

---

## The `ksi.dll` Companion DLL

`ksi.dll` is a user-mode driver management helper DLL that facilitates loading, unloading, and controlling the `KSystemInformer.sys` driver as a Windows service.

- `KsiLoadUnloadService` in `ksi.dll` creates, starts, stops, and deletes the driver service [phlib/kphuser.h:73-76](), [KSystemInformer/ksidll.c:15-100]().
- The companion DLL abstracts service control calls so that `phlib` and subsequently `SystemInformer.exe` can manage the driver lifecycle dynamically without manual steps.

#### Load Driver Sequence Diagram

```mermaid
sequenceDiagram
    participant UM as "User-Mode Application"
    participant KPHLIB as "phlib.dll (KphConnect)"
    participant KSIDLL as "ksi.dll (KsiLoadUnloadService)"
    participant SCM as "Service Control Manager"
    participant KPHDRV as "KSystemInformer.sys"

    UM->>KPHLIB: KphConnect()
    KPHLIB->>KPHLIB: FilterConnectCommunicationPort() (fails)
    KPHLIB->>KSIDLL: KsiLoadUnloadService(Load=TRUE)
    KSIDLL->>SCM: CreateService() & StartService()
    SCM->>KPHDRV: DriverEntry()
    SCM-->>KSIDLL: Service started
    KSIDLL-->>KPHLIB: Success returned
    KPHLIB->>KPHLIB: FilterConnectCommunicationPort() (succeeds)
```

Sources: [phlib/kph.c:110-125](), [phlib/kphuser.h:73-76](), [KSystemInformer/ksidll.c:15-100]()

---

## `kphlib` Message Protocol

The kernel-mode phlib (`kphlib`) defines a comprehensive message protocol encapsulating command and event interactions between user-mode and the kernel driver.

### Message IDs and Categories

- Enumerated as `KPH_MESSAGE_ID` in `kphlib/include/kphmsg.h`.
- Messages in both directions; e.g.:
  - User-to-kernel requests: `KphMsgOpenProcess`, `KphMsgReadVirtualMemory` [kphlib/include/kphmsg.h:19-77]().
  - Kernel notifications: `KphMsgProcessCreate`, `KphMsgThreadExit` [kphlib/include/kphmsg.h:83-102]().

### Message Definitions

- Each message ID corresponds to a struct defining input/output parameters and status.
- Typical fields include `NTSTATUS Status` for operation result and pointers for buffers.
- The header embeds `KPHM_CONTEXT` to carry caller identity [KSystemInformer/comms.c:55-69]().

### Message Validation and Dispatch

- Messages are validated for size and integrity within kernel-mode before processing.
- Handler lookup is performed using arrays mapping `MessageId` to handler functions enforcing required security/privilege states [KSystemInformer/comms_handlers.c:80-116]().

Sources: [kphlib/include/kphmsg.h:19-223](), [kphlib/include/kphmsgdefs.h:24-41](), [KSystemInformer/comms.c:55-69](), [KSystemInformer/comms_handlers.c:80-116]()

---

This architectural design ensures robust, secure, and efficient communication between the System Informer user-mode components and its kernel driver, enabling real-time system monitoring and analysis.

# Summary Diagram: System Informer Driver Communication Components

```mermaid
graph TD
    subgraph UserMode ["User Mode"]
        SIEXE["SystemInformer.exe"]
        KSIDLL["ksi.dll Companion DLL"]
        PHLIB["phlib.dll"]
    end

    subgraph KernelMode ["Kernel Mode"]
        KPHDRV["KSystemInformer.sys Driver"]
        FLTMGR["Windows Filter Manager"]
    end

    SIEXE -->|Calls| PHLIB
    PHLIB -->|Calls| KSIDLL
    KSIDLL -->|Service Control| SCM["Service Control Manager"]
    SCM -->|Loads| KPHDRV
    PHLIB -->|FilterConnectCommunicationPort| FLTMGR
    FLTMGR -->|FltCreateCommunicationPort| KPHDRV

    KPHDRV -->|Handles| FLTMGR
    FLTMGR -->|Message Exchange| PHLIB
    PHLIB -->|Callbacks| SIEXE

    classDef default fill:#fff,stroke:#333,stroke-width:2px;
```

Sources: Aggregate from all above cited files.

---

# Page: Context Tracking and Protection

# Context Tracking and Protection

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [KSystemInformer/alpc.c](KSystemInformer/alpc.c)
- [KSystemInformer/cid_tracking.c](KSystemInformer/cid_tracking.c)
- [KSystemInformer/dynimp.c](KSystemInformer/dynimp.c)
- [KSystemInformer/file.c](KSystemInformer/file.c)
- [KSystemInformer/hash.c](KSystemInformer/hash.c)
- [KSystemInformer/include/kph.h](KSystemInformer/include/kph.h)
- [KSystemInformer/include/ntfill.h](KSystemInformer/include/ntfill.h)
- [KSystemInformer/informer_debug.c](KSystemInformer/informer_debug.c)
- [KSystemInformer/informer_fileop.c](KSystemInformer/informer_fileop.c)
- [KSystemInformer/informer_image.c](KSystemInformer/informer_image.c)
- [KSystemInformer/informer_object.c](KSystemInformer/informer_object.c)
- [KSystemInformer/informer_process.c](KSystemInformer/informer_process.c)
- [KSystemInformer/informer_registry.c](KSystemInformer/informer_registry.c)
- [KSystemInformer/informer_thread.c](KSystemInformer/informer_thread.c)
- [KSystemInformer/main.c](KSystemInformer/main.c)
- [KSystemInformer/object.c](KSystemInformer/object.c)
- [KSystemInformer/process.c](KSystemInformer/process.c)
- [KSystemInformer/protection.c](KSystemInformer/protection.c)
- [KSystemInformer/thread.c](KSystemInformer/thread.c)
- [KSystemInformer/util.c](KSystemInformer/util.c)
- [KSystemInformer/verify.c](KSystemInformer/verify.c)
- [KSystemInformer/vm.c](KSystemInformer/vm.c)

</details>



This page documents the Client ID (CID) tracking system and process protection mechanisms implemented in the `KSystemInformer` kernel driver. The subsystem maintains metadata about all active processes and threads in the system, enabling enriched event reporting and process protection features. It also enforces access restrictions on protected processes by stripping handle permissions and filtering object manager operations.

Sources: [KSystemInformer/cid_tracking.c:1-44](), [KSystemInformer/protection.c:1-52]()

---

## Purpose and Scope

The context tracking and protection subsystem provides these key capabilities:

1. **CID Tracking:**  
   Maintains `KPH_PROCESS_CONTEXT` and `KPH_THREAD_CONTEXT` objects identified by process and thread IDs, tracking attributes such as image names, executable file objects, protection state, and verification status.

2. **Process Protection:**  
   Enforces secure handle permission stripping on protected processes to prevent unauthorized access from other system components or elevated processes.

Sources: [KSystemInformer/cid_tracking.c:45-122](), [KSystemInformer/protection.c:159-228]()

---

## CID Tracking Architecture

### Core Data Structures

The system maintains a global hash table called `KphpCidTable` which stores both process and thread contexts. Both context types are reference-counted kernel objects with a defined lifetime.

Title: CID Tracking Global Hash Table Architecture
```mermaid
graph TD
    KphpCidTable["KphpCidTable"]
    
    ProcessContext1["PKPH_PROCESS_CONTEXT (PID: 1234)"]
    ProcessContext2["PKPH_PROCESS_CONTEXT (PID: 5678)"]
    
    ThreadContext1["PKPH_THREAD_CONTEXT (TID: 1236)"]
    ThreadContext2["PKPH_THREAD_CONTEXT (TID: 1240)"]
    ThreadContext3["PKPH_THREAD_CONTEXT (TID: 5680)"]
    
    KphpCidTable -->|"Hash by PID"| ProcessContext1
    KphpCidTable -->|"Hash by PID"| ProcessContext2
    KphpCidTable -->|"Hash by TID"| ThreadContext1
    KphpCidTable -->|"Hash by TID"| ThreadContext2
    KphpCidTable -->|"Hash by TID"| ThreadContext3
    
    ProcessContext1 -->|"ThreadListHead"| ThreadContext1
    ProcessContext1 -->|"ThreadListHead"| ThreadContext2
    ProcessContext2 -->|"ThreadListHead"| ThreadContext3
```

**Explanation:**

- `KphpCidTable` is a hash table indexing all tracked contexts by their corresponding Client IDs (process or thread handles) [KSystemInformer/cid_tracking.c:40]().
- Each `KPH_PROCESS_CONTEXT` stores a list of associated `KPH_THREAD_CONTEXT` objects linked by `ThreadListHead`.
- The table supports fast lookup for both processes and threads for efficient querying by ID via `KphpLookupContext` [KSystemInformer/cid_tracking.c:57-81]().

Sources: [KSystemInformer/cid_tracking.c:24-81](), [KSystemInformer/include/kph.h:1-33]()

### Process Context Structure

The `KPH_PROCESS_CONTEXT` encapsulates per-process metadata:

| Field                  | Type                     | Description                                  |
|------------------------|--------------------------|----------------------------------------------|
| `EProcess`             | `PEPROCESS`              | Kernel process object reference              |
| `ProcessId`            | `HANDLE`                 | Process ID                                  |
| `SequenceNumber`       | `ULONG64`                | Unique sequence number identifying process lifetime [KSystemInformer/util.c:166-196] |
| `ProcessStartKey`      | `ULONG64`                | Start key for process (telemetry-based) [KSystemInformer/util.c:199-234] |
| `ImageFileName`        | `PUNICODE_STRING`        | Full path to process executable              |
| `ImageName`            | `UNICODE_STRING`         | Process executable's filename                |
| `FileObject`           | `PFILE_OBJECT`           | Reference to executable's file object        |
| `SubsystemType`        | `SUBSYSTEM_INFORMATION_TYPE` | Subsystem type such as Win32, WSL            |
| `IsWow64`              | `BOOLEAN`                | Flag indicating 32-bit on 64-bit (WOW64)    |
| `Protection`           | `KPH_PROTECTION_STATE`   | Process protection state and flags           |
| `ProcessAllowedMask`   | `ACCESS_MASK`            | Allowed permissions for process handles      |
| `ThreadAllowedMask`    | `ACCESS_MASK`            | Allowed permissions for thread handles       |
| `ThreadListHead`       | `LIST_ENTRY`             | Linked list head for associated threads      |
| `NumberOfThreads`      | `ULONG`                  | Count of threads                             |
| `InformerFilter`       | `KPH_INFORMER_SETTINGS`  | Controls event informing settings             |
| `SessionToken`         | `KPH_SESSION_TOKEN`      | Token used for user-mode client verification |

Sources: [KSystemInformer/cid_tracking.c:24-44](), [KSystemInformer/util.c:166-234]()

### Thread Context Structure

The `KPH_THREAD_CONTEXT` tracks per-thread information:

| Field                 | Type                   | Description                                  |
|-----------------------|------------------------|----------------------------------------------|
| `EThread`             | `PETHREAD`             | Kernel thread object reference               |
| `ThreadId`            | `HANDLE`               | Thread ID                                    |
| `ParentProcessContext`| `PKPH_PROCESS_CONTEXT` | Parent process context owning this thread   |
| `ThreadListEntry`     | `LIST_ENTRY`           | Link in process's thread context linked list |
| `SubProcessTag`       | `PVOID`                | Cached `TEB->SubProcessTag` value             |
| `CreatingProcessContext` | `PKPH_PROCESS_CONTEXT` | The process context that created this thread |

Sources: [KSystemInformer/cid_tracking.c:17-31](), [KSystemInformer/util.c:166-196]()

### Context Lifecycle

Process and thread contexts are created and destroyed in response to system notifications:

Title: Context Lifecycle Sequence
```mermaid
sequenceDiagram
    participant Informer as "KphpCreateProcessNotifyInformer"
    participant Tracking as "KphpPerformProcessTracking"
    participant CidTable as "KphpCidTable"
    participant Context as "PKPH_PROCESS_CONTEXT"
    
    Note over Informer: Process Create Notification
    Informer->>Tracking: KphTrackProcessContext(Process)
    Tracking->>Context: KphCreateObject(KphProcessContextType)
    activate Context
    Context->>Context: Initialize process metadata
    Tracking->>CidTable: KphCidMarkActive(ProcessId, Context)
    Tracking-->>Informer: Return PKPH_PROCESS_CONTEXT
    
    Note over Informer: Process Exit Notification
    Informer->>Tracking: KphUntrackProcessContext(ProcessId)
    Tracking->>CidTable: KphCidMarkInactive(ProcessId)
    Tracking->>Context: KphDereferenceObject()
    deactivate Context
```

Sources: [KSystemInformer/informer_process.c:87-184](), [KSystemInformer/cid_tracking.c:177-221]()

### Context Lookup Operations

The CID subsystem exposes multiple lookup APIs for convenience:

Title: Context Lookup Mapping to Code Entities
```mermaid
graph LR
    subgraph "Public API Space"
        GetByPID["KphGetProcessContext"]
        GetByEProcess["KphGetEProcessContext"]
        GetByTID["KphGetThreadContext"]
    end
    
    subgraph "Internal Code Entity Space"
        Lookup["KphpLookupContext"]
        CidTable["KphpCidTable"]
        RefObj["KphCidReferenceObject"]
    end
    
    GetByPID --> Lookup
    GetByEProcess --> Lookup
    GetByTID --> Lookup
    
    Lookup --> CidTable
    CidTable --> RefObj
    RefObj -->|"PKPH_PROCESS_CONTEXT / PKPH_THREAD_CONTEXT"| Return["Caller Reference"]
```

Sources: [KSystemInformer/cid_tracking.c:57-169](), [KSystemInformer/util.c:166-196]()

---

## Process Protection System

### Protection Architecture Overview

Process protection enforces restrictions on handles referring to protected processes and their threads by applying access masks and intercepting new handle operations.

Title: Protection Architecture and Object Manager Integration
```mermaid
graph TB
    subgraph "Client Request"
        Client["SystemInformer.exe / Comms Handler"]
    end
    
    subgraph "Protection Core"
        StartProtect["KphStartProtectingProcess"]
        EnumContexts["KphpEnumProcessContextsForProtection"]
        EnumHandles["KphEnumerateProcessHandlesEx"]
        StripHandle["ObpSetGrantedAccess"]
    end
    
    subgraph "Object Manager Callbacks"
        ObCallback["ObRegisterCallbacks"]
        PreOp["KphpObPreOpenProcess / KphpObPreOpenThread"]
        CheckAccess["Check ProcessAllowedMask / ThreadAllowedMask"]
    end
    
    Client --> StartProtect
    StartProtect --> EnumContexts
    EnumContexts --> EnumHandles
    EnumHandles --> StripHandle
    
    StartProtect --> ProtectionLock["KphpDriverUnloadProtectionLock / RW Lock"]
    
    OtherClient["Other Actor Process"] --> ObCallback
    ObCallback --> PreOp
    PreOp --> CheckAccess
    CheckAccess -->|"Access Denied or Stripped"| Target["Protected Process"]
```

Sources: [KSystemInformer/protection.c:46-52](), [KSystemInformer/object.c:68-88]()

### Handle Stripping Mechanism

Protection enumeration iterates through all process contexts and strips unauthorized handle access using `KphEnumerateProcessHandlesEx` and permission modification helpers.

Sources: [KSystemInformer/protection.c:161-230](), [KSystemInformer/object.c:34-88]()

### Object Manager Callbacks

Windows Object Manager callbacks are registered to intercept handle operations after initial handle stripping. Pre-operation callbacks for opening and duplicating handles on processes and threads evaluate allowed access masks (`ProcessAllowedMask` and `ThreadAllowedMask`).

Sources: [KSystemInformer/protection.c:161-230]()

### Protection State Management

The protection state for a process context is guarded by synchronization primitives. Read operations are permitted concurrently from object manager callbacks, while state changes acquire exclusive locks.

Sources: [KSystemInformer/protection.c:46-52]()

### Protection Suppression Rules

Certain processes or circumstances suppress protection enforcement, such as equal or higher protected actors (e.g., LSA, PPL) or self-access.

Sources: [KSystemInformer/protection.c:161-230]()

---

## Integration with Event Informers

The CID tracking system collaborates closely with event informers responsible for monitoring process, thread, file, registry, and image events [KSystemInformer/main.c:86-93]().

Title: Event Informer and CID Tracking Data Flow
```mermaid
sequenceDiagram
    participant Kernel as "NT Kernel"
    participant ProcInformer as "KphpCreateProcessNotifyInformer"
    participant Tracking as "KphpPerformProcessTracking"
    participant FileInformer as "KphpFltGetOptions"
    
    Kernel->>ProcInformer: Create Process Notify
    ProcInformer->>Tracking: KphTrackProcessContext(Process)
    Tracking-->>ProcInformer: PKPH_PROCESS_CONTEXT
    
    Kernel->>FileInformer: File Operation IRP_MJ_CREATE
    FileInformer->>Tracking: KphGetEProcessContext(Process)
    Tracking-->>FileInformer: Return Process Context
```

Sources: [KSystemInformer/informer_process.c:87-200](), [KSystemInformer/informer_fileop.c:60-80]()

### Process Informer
Handles process creation and exit notifications, manages `KPH_PROCESS_CONTEXT` lifecycle, and triggers protection [KSystemInformer/informer_process.c:89-184]().

Sources: [KSystemInformer/informer_process.c:89-184]()

### Thread Informer
Tracks thread create and exit events, managing `KPH_THREAD_CONTEXT` objects linked to parent process contexts.

Sources: [KSystemInformer/informer_process.c:89-184]()

### File Informer
Intercepts file operation notifications and uses `KphGetEProcessContext` to retrieve process contexts for security and telemetry correlation [KSystemInformer/informer_fileop.c:60-80]().

Sources: [KSystemInformer/informer_fileop.c:60-80]()

### Registry, Image, Object, and Silo Informers
Monitor system-wide events and correlate them with active `PKPH_PROCESS_CONTEXT` and `PKPH_THREAD_CONTEXT` instances.

Sources: [KSystemInformer/main.c:86-93]()

---

## Thread Context and Sub-Process Tags

The subsystem tracks sub-process tags, which are per-thread identifiers cached from the Thread Environment Block (TEB) to support faster processing at `DISPATCH_LEVEL`.

Sources: [KSystemInformer/util.c:166-234]()

---

## Context Enumeration

The CID system supports enumeration callbacks over all process or thread contexts to apply security policies, run cleanup operations, or gather statistics.

Sources: [KSystemInformer/cid_tracking.c:177-221]()

---

## Memory and Synchronization

### Reference Counting
Tracked context objects use reference counting managed via `KphReferenceObject` and `KphDereferenceObject` to ensure safe lifetimes.

Sources: [KSystemInformer/cid_tracking.c:91-104]()

### Synchronization Primitives
- `KphpCidTable`: Global CID tracking hash table lock.
- `KphpDriverUnloadProtectionLock`: Readers-writer lock protecting driver unload and protection configurations [KSystemInformer/protection.c:46-48]().

Sources: [KSystemInformer/cid_tracking.c:39-43](), [KSystemInformer/protection.c:46-52]()

---

## Initialization and Cleanup

### Initialization and Cleanup Sequences
Driver entry and unload hooks manage the lifecycle of CID tracking, object types, lookaside lists, and informer routines [KSystemInformer/main.c:80-104]().

Sources: [KSystemInformer/main.c:80-104](), [KSystemInformer/cid_tracking.c:177-221]()

---

## Dynamic Data Dependencies

The handle stripping mechanism requires kernel dynamic data offsets (`ObDecodeShift`, `ObAttributesShift`) to parse handle table entries correctly across different Windows builds [KSystemInformer/object.c:34-88]().

Sources: [KSystemInformer/object.c:34-88]()

---

## Sources

- KSystemInformer/include/kph.h:1-33
- KSystemInformer/util.c:166-234
- KSystemInformer/cid_tracking.c:1-221
- KSystemInformer/object.c:34-88
- KSystemInformer/include/ntfill.h:1-127
- KSystemInformer/protection.c:46-228
- KSystemInformer/verify.c:28-122
- KSystemInformer/informer_process.c:37-184
- KSystemInformer/informer_fileop.c:59-163
- KSystemInformer/main.c:78-104
- KSystemInformer/hash.c:66-142
- KSystemInformer/process.c:31-142

---

# Page: Hashing and Verification

# Hashing and Verification

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [KSystemInformer/KSystemInformer.inf](KSystemInformer/KSystemInformer.inf)
- [KSystemInformer/bin-signed/amd64/ksi.dll](KSystemInformer/bin-signed/amd64/ksi.dll)
- [KSystemInformer/bin-signed/amd64/ksi.pdb](KSystemInformer/bin-signed/amd64/ksi.pdb)
- [KSystemInformer/bin-signed/amd64/systeminformer.pdb](KSystemInformer/bin-signed/amd64/systeminformer.pdb)
- [KSystemInformer/bin-signed/amd64/systeminformer.sys](KSystemInformer/bin-signed/amd64/systeminformer.sys)
- [KSystemInformer/bin-signed/arm64/ksi.dll](KSystemInformer/bin-signed/arm64/ksi.dll)
- [KSystemInformer/bin-signed/arm64/ksi.pdb](KSystemInformer/bin-signed/arm64/ksi.pdb)
- [KSystemInformer/bin-signed/arm64/systeminformer.pdb](KSystemInformer/bin-signed/arm64/systeminformer.pdb)
- [KSystemInformer/bin-signed/arm64/systeminformer.sys](KSystemInformer/bin-signed/arm64/systeminformer.sys)
- [KSystemInformer/cid_tracking.c](KSystemInformer/cid_tracking.c)
- [KSystemInformer/dynimp.c](KSystemInformer/dynimp.c)
- [KSystemInformer/hash.c](KSystemInformer/hash.c)
- [KSystemInformer/include/kph.h](KSystemInformer/include/kph.h)
- [KSystemInformer/include/ntfill.h](KSystemInformer/include/ntfill.h)
- [KSystemInformer/main.c](KSystemInformer/main.c)
- [KSystemInformer/protection.c](KSystemInformer/protection.c)
- [KSystemInformer/util.c](KSystemInformer/util.c)
- [KSystemInformer/verify.c](KSystemInformer/verify.c)
- [build/KSystemInformer.ddf](build/KSystemInformer.ddf)
- [build/build_zdriver_cab.cmd](build/build_zdriver_cab.cmd)

</details>



## Purpose and Scope

This page documents the cryptographic hashing and signature verification subsystem of the System Informer kernel driver (`KSystemInformer`). The subsystem provides:

- Efficient multi-algorithm file hashing with Extended Attribute (EA) caching.
- Authenticode-aware hashing to exclude signature-specific file regions.
- RSA-PSS signature verification using embedded public keys.
- Session token management associated with process verification.

These components enable the driver to verify process executable files cryptographically and enforce corresponding protections.

The documentation covers implementation details, data flows, key data structures, and integration points within the kernel driver.

Sources: [KSystemInformer/hash.c:1-1912](), [KSystemInformer/verify.c:1-840](), [KSystemInformer/protection.c:1-2592]()

---

## Subsystem Overview

The hashing and verification subsystem comprises two primary functional areas:

- **File Hashing:** Concurrent hashing using multiple algorithms, EA caching for performance, and authenticode-aware hashing to correctly verify signed binaries (`[KSystemInformer/hash.c:1-105]()`).
- **Signature Verification:** RSA-PSS signature verification against built-in production and test public keys, leveraging the Windows BCrypt API (`[KSystemInformer/verify.c:1-100]()`).

Together, they enable trusted verification before process protection is applied within the driver (`[KSystemInformer/protection.c:161-218]()`).

```mermaid
graph TB
    subgraph "User-Mode & Kernel Notifications"
        PROCESS["Process Creation Notification"]
        IMGLOAD["Image Load Notification"]
    end
    
    subgraph "Verification Layer (verify.c)"
        VERIFY["KphVerifyFile"]
        KEYSELECT["Public Key Selection"]
        RSAVF["BCrypt RSA-PSS Verification"]
        CTXBUILD["Verification Context (Process + Token)"]
    end
    
    subgraph "Hashing Layer (hash.c)"
        HASHCTX["KphHashFile (KPH_HASHING_CONTEXT)"]
        EACACHE["EA Cache (KphpHashingOpenCacheAndMapFile)"]
        COMPUTE["Compute Hashes (Multi-algorithm)"]
        EAWRITE["Write EA Cache (KphpHashingWriteCache)"]
        OPLOCK["Oplock Management"]
    end
    
    subgraph "BCrypt Crypto Primitives"
        HASHFUNC["BCryptHash (SHA1/SHA256/SHA512)"]
        VERIFYFUNC["BCryptVerifySignature (RSA-PSS)"]
    end
    
    subgraph "Protection System (protection.c)"
        PROTECT["KphStartProtectingProcess"]
    end
    
    PROCESS --> VERIFY
    IMGLOAD --> VERIFY
    
    VERIFY --> HASHCTX
    VERIFY --> KEYSELECT
    HASHCTX --> EACACHE
    
    EACACHE -->|Cache Miss| COMPUTE
    EACACHE -->|Cache Hit| CTXBUILD
    
    COMPUTE --> EAWRITE
    COMPUTE --> HASHFUNC
    EAWRITE --> OPLOCK
    
    EAWRITE --> CTXBUILD
    CTXBUILD --> KEYSELECT
    KEYSELECT --> RSAVF
    RSAVF --> VERIFYFUNC
    
    RSAVF -->|Verified| PROTECT
```

**Diagram: Data Flow Overview for Hashing and Verification**

Sources:  
[KSystemInformer/hash.c:1-105](), [KSystemInformer/verify.c:1-100](), [KSystemInformer/protection.c:161-218]()

---

## File Hashing Infrastructure

### Overview

The kernel driver hashes files using multiple cryptographic algorithms in parallel within a single pass over the file content, significantly improving performance compared to separate hashing operations. The results are cached in file Extended Attributes (EAs) with reserved names under the `$KERNEL.PURGE.SI.` prefix (`[KSystemInformer/hash.c:19-33]()`). This caching reduces redundant work when hashing unchanged files.

The subsystem also supports **authenticode-aware hashing**, which excludes signature-specific file regions from the hash to enable accurate Authenticode signature validation (`[KSystemInformer/hash.c:83-105]()`).

### Supported Hash Algorithms and EA Cache Names

| Algorithm           | BCrypt Algorithm ID             | Output Size (bytes) | EA Cache Name                    | Authenticode-aware |
|---------------------|--------------------------------|--------------------|---------------------------------|--------------------|
| MD5                 | `BCRYPT_MD5_ALGORITHM`          | 16                 | `$KERNEL.PURGE.SI.MD5`          | No                 |
| SHA1                | `BCRYPT_SHA1_ALGORITHM`         | 20                 | `$KERNEL.PURGE.SI.SHA1`         | No                 |
| SHA1 Authenticode   | `BCRYPT_SHA1_ALGORITHM`         | 20                 | `$KERNEL.PURGE.SI.SHA1A`        | Yes                |
| SHA256              | `BCRYPT_SHA256_ALGORITHM`       | 32                 | `$KERNEL.PURGE.SI.SHA256`       | No                 |
| SHA256 Authenticode | `BCRYPT_SHA256_ALGORITHM`       | 32                 | `$KERNEL.PURGE.SI.SHA256A`      | Yes                |
| SHA384              | `BCRYPT_SHA384_ALGORITHM`       | 48                 | `$KERNEL.PURGE.SI.SHA384`       | No                 |
| SHA512              | `BCRYPT_SHA512_ALGORITHM`       | 64                 | `$KERNEL.PURGE.SI.SHA512`       | No                 |

Notes:  
- Authenticode variants exclude signature-related regions during hashing to correspond with the trusted signed content (`[KSystemInformer/hash.c:18-33]()`).  
- Hashing runs are controlled via bitmasks indicating which algorithms to use (`[KSystemInformer/hash.c:66-117]()`).  

Sources: [KSystemInformer/hash.c:18-33](), [KSystemInformer/hash.c:106-117]()

### Core Data Structures

```mermaid
classDiagram
    class KPH_HASHING_CONTEXT {
        + KPH_HASHING_ENTRY[] Hash
        + KPH_HASHING_AUTHENTICODE_CONTEXT AuthenticodeCtx
        + BOOLEAN RequiresHashing
        + KPH_HASHING_EACACHE_CONTEXT EaCache
        + BYTE Buffer[16384]
    }
    
    class KPH_HASHING_ENTRY {
        + BCRYPT_HASH_HANDLE Handle
        + BOOLEAN HashComplete
        + ULONG Length
        + BYTE Hash[64]
    }
    
    class KPH_HASHING_AUTHENTICODE_CONTEXT {
        + KPH_MEMORY_REGION Regions[4]
        + PVOID SecurityBase
        + ULONG SecuritySize
    }
    
    class KPH_HASHING_EACACHE_CONTEXT {
        + HANDLE FileHandle
        + PFILE_OBJECT FileObject
        + HANDLE OplockEventHandle
        + PKEVENT OplockEventObject
        + IO_STATUS_BLOCK IoStatusBlock
        + REQUEST_OPLOCK_OUTPUT_BUFFER OplockOutput
    }
    
    KPH_HASHING_CONTEXT --> KPH_HASHING_ENTRY
    KPH_HASHING_CONTEXT --> KPH_HASHING_AUTHENTICODE_CONTEXT
    KPH_HASHING_CONTEXT --> KPH_HASHING_EACACHE_CONTEXT
```

- **`KPH_HASHING_CONTEXT`**: Represents the state for a single hashing operation across multiple algorithms including the authenticode state, EA cache context, and I/O buffer (`[KSystemInformer/hash.c:98-105]()`).  
- **`KPH_HASHING_ENTRY`**: Holds per-algorithm BCrypt hash handles and final hash values (`[KSystemInformer/hash.c:90-96]()`).  
- **`KPH_HASHING_AUTHENTICODE_CONTEXT`**: Holds memory regions representing parts of the file included in the authenticode hash (`[KSystemInformer/hash.c:83-88]()`).  
- **`KPH_HASHING_EACACHE_CONTEXT`**: Manages file handles, file objects, oplock handles, and EA I/O contexts used for EA caching and file monitoring (`[KSystemInformer/hash.c:73-81]()`).

Sources: [KSystemInformer/hash.c:66-105]()

### EA Cache Mechanism

The hash results are cached in Extended Attributes (EAs) named with the prefix `$KERNEL.PURGE.SI.` followed by the algorithm name (`[KSystemInformer/hash.c:19-26]()`). This mechanism works as follows:

- On requesting hashes, the driver attempts to read corresponding EA entries using `ZwQueryEaFile` (`[KSystemInformer/hash.c:270-320]()`).
- If found and valid, cached hashes are used (`[KSystemInformer/hash.c:540-650]()`).  
- If cache miss or invalid, hashes are computed by reading the file and updating multiple concurrent BCrypt hashing contexts (`[KSystemInformer/hash.c:760-820]()`).
- New EA entries are written after hashing, updating the cache (`[KSystemInformer/hash.c:600-650]()`).  
- A **level 2 oplock** is requested on the file to monitor changes that invalidate the cache (`[KSystemInformer/hash.c:300-350]()`).
- The oplock handle and event are stored in the context and used to detect and cancel cached hashes if the file changes (`[KSystemInformer/hash.c:145-179]()`).

```mermaid
sequenceDiagram
    participant Caller
    participant KphHashFile
    participant EACache as "EA Cache Layer"
    participant OplockManager as "Oplock Manager"
    participant BCryptAPI as "BCrypt Crypto APIs"
    participant FileSystem as "NTFS/EASystem"
    
    Caller ->> KphHashFile: Request file hash
    KphHashFile ->> EACache: KphpHashingOpenCacheAndMapFile
    EACache ->> FileSystem: ZwQueryEaFile (Read EA)
    
    alt Cache Hit and valid
        FileSystem -->> EACache: Cached hash data
        EACache ->> OplockManager: KphpHashingRequestOplock (set oplock)
        OplockManager -->> EACache: Oplock acquired
        EACache -->> KphHashFile: Return cached hashes
    else Cache Miss or invalid
        EACache -->> KphHashFile: Cache miss
        KphHashFile ->> BCryptAPI: BCryptCreateHash (for each algorithm)
        
        loop over file chunks
            KphHashFile ->> BCryptAPI: BCryptHashData
        end
        
        BCryptAPI -->> KphHashFile: Hashes complete
        KphHashFile ->> EACache: KphpHashingWriteCache (write EA)
        EACache ->> FileSystem: ZwSetEaFile (write EA)
        EACache ->> OplockManager: KphpHashingRequestOplock (monitor)
        OplockManager -->> EACache: Oplock acquired
    end
    
    KphHashFile -->> Caller: Final hash results
```

EA cache names and data sizes conform to specific alignment and size constraints ensuring efficient storage (`[KSystemInformer/hash.c:35-64]()`).

Sources: [KSystemInformer/hash.c:19-26](), [KSystemInformer/hash.c:35-64](), [KSystemInformer/hash.c:145-179](), [KSystemInformer/hash.c:270-350](), [KSystemInformer/hash.c:540-650](), [KSystemInformer/hash.c:760-820]()

### Authenticode-Aware Hashing

Authenticode signature verification requires hashing only the signed portions of a PE file, excluding the file checksum field, certificate table pointer, and certificate data (`[KSystemInformer/hash.c:1090-1150]()`). The hashing subsystem calculates file regions to exclude these correctly:

- **Four regions** are defined representing contiguous memory blocks of the file to hash, skipping the excluded parts (`[KSystemInformer/hash.c:83-88]()`).
- `KphpHashingComputeAuthenticodeRegions` parses and constructs these regions by analyzing the PE header's optional header fields and certificate directory location (`[KSystemInformer/hash.c:1150-1290]()`).
- During hashing, only these four regions are processed to produce the Authenticode hash (`[KSystemInformer/hash.c:1200-1350]()`).

```mermaid
graph LR
    subgraph "PE File Structure"
        PEHeader["PE Headers"]
        CodeDataSecs["Code and Data Sections"]
        RSRC["Resources Section"]
        CertDirPtr["Certificate Directory Pointer"]
        CertData["Certificate Data"]
        ChecksumField["Checksum Field"]
    end
    
    subgraph "Hash Regions (included in Authenticode Hash)"
        Reg1["Start -> Checksum Offset"]
        Reg2["After Checksum -> CertPtr Offset"]
        Reg3["After CertPtr -> CertData Start"]
        Reg4["After CertData -> EOF"]
    end
    
    PEHeader --> Reg1
    ChecksumField -.->|Excluded| CertExclude[Excluded Region]
    PEHeader --> Reg2
    CertDirPtr -.->|Excluded| CertExclude
    CodeDataSecs --> Reg3
    RSRC --> Reg3
    CertData -.->|Excluded| CertExclude
    Reg4 --> EOF["End of File"]
    
    Reg1 --> Hash["Hash Input"]
    Reg2 --> Hash
    Reg3 --> Hash
    Reg4 --> Hash
```

This approach matches the official signature coverage defined by Microsoft.

Sources: [KSystemInformer/hash.c:83-88](), [KSystemInformer/hash.c:1090-1290]()

### Public Hashing Function: `KphHashFile`

`KphHashFile` is the primary entry point in the kernel driver to hash files (`[KSystemInformer/hash.c:1300-1400]()`). It:

- Accepts a file handle, requested algorithms mask, authenticode flag, output buffers for hashes, etc.
- Allocates a `KPH_HASHING_CONTEXT` (`[KSystemInformer/hash.c:1350-1420]()`).
- Attempts to open and read the EA cache (`[KSystemInformer/hash.c:1430-1500]()`).
- If required, reads and hashes the file contents using BCrypt (`[KSystemInformer/hash.c:1510-1650]()`).
- Writes the cache EA entries and requests oplocks for cache invalidation (`[KSystemInformer/hash.c:1660-1750]()`).
- Returns final hash values or error status.

Sources: [KSystemInformer/hash.c:1300-1750]()

---

## Signature Verification

### RSA-PSS Signature Verification

The signature verification subsystem uses RSA-PSS padding with SHA512 hashing (`[KSystemInformer/verify.c:17-24]()`):

- RSA key size: 4096 bits (512 bytes).
- Hash algorithm: SHA512 (`[KSystemInformer/verify.c:20-21]()`).
- Padding: RSA-PSS with salt length equal to SHA512 digest length (`[KSystemInformer/verify.c:23-24]()`).
- Uses the Windows BCrypt API for cryptographic operations (`[KSystemInformer/verify.c:1-50]()`).

Sources: [KSystemInformer/verify.c:1-50]()

### Embedded Public Keys

The driver stores embedded RSA public keys in a protected data section (`[KSystemInformer/verify.c:41-43]()`), classified as:

| Key Type      | Use Case                             | Description                   |
|---------------|------------------------------------|-------------------------------|
| Production    | Release, production signing         | Main public key used          |
| Test #1 (kph-dev) | Test signing enabled key           | For development and test builds |

The keys are stored in `KPH_KEY` structures containing the key type and public key material (`[KSystemInformer/verify.c:28-39]()`).

Sources: [KSystemInformer/verify.c:28-100]()

### Public Key Selection Logic

The subsystem selects which public key to use based on driver state (`[KSystemInformer/verify.c:180-250]()`):

```mermaid
flowchart TD
    A[KphpVerifySelectKey] --> B{Is test signing enabled?}
    
    B --> |Yes| C{Is requested trust level >= Medium?}
    B --> |No| D[Return Production Key]
    
    C --> |Yes| E[Return Test Key (first available)]
    C --> |No| D
    
    D --> F[Return selected Key]
    E --> F
```

- When test signing is enabled and trust level criteria are met, the subsystem uses test keys (`[KSystemInformer/verify.c:200-240]()`).
- Otherwise, the production key is used for signature verification (`[KSystemInformer/verify.c:241-250]()`).

Sources: [KSystemInformer/verify.c:180-250]()

### Verification Workflow on Process Creation

When a process starts or an image loads, the driver verifies the executable's signature as follows (`[KSystemInformer/verify.c:650-750]()`):

1. Query if the process is already verified or protected (`[KSystemInformer/verify.c:660-680]()`).
2. Obtain a file handle for the executable image (`[KSystemInformer/verify.c:681-700]()`).
3. Hash the file using the authenticode SHA512 variant (`[KSystemInformer/verify.c:701-720]()`).
4. Parse the file's embedded certificate table (`[KSystemInformer/verify.c:721-740]()`).
5. Verify the signature against embedded public keys using BCrypt (`[KSystemInformer/verify.c:741-780]()`).
6. On success (`[KSystemInformer/verify.c:781-820]()`):
   - Create a cryptographic session token linking the process and image hash (`[KSystemInformer/verify.c:550-600]()`).
   - Enforce access restrictions through `KphStartProtectingProcess` (`[KSystemInformer/protection.c:480-580]()`).

```mermaid
sequenceDiagram
    participant ProcessCreate
    participant CIDTracking as "CID Context Tracking"
    participant Verify as "Verification (verify.c)"
    participant Hash as "Hashing (hash.c)"
    participant Protect as "Protection (protection.c)"
    
    ProcessCreate ->> CIDTracking: Perform process and thread tracking
    CIDTracking ->> Verify: KphVerifyProcessAndProtectIfAppropriate
    
    Verify ->> Hash: KphHashFile (Authenticode SHA512)
    Hash -->> Verify: Return hashes
    
    Verify ->> Verify: KphpVerifyFileSignature (RSA-PSS)
    
    alt Signature Valid
        Verify ->> Verify: KphCreateProcessSignatureToken
        Verify ->> Protect: KphStartProtectingProcess
        Protect ->> CIDTracking: Update process context
        Protect -->> Verify: Protection applied
    else Signature Invalid
        Verify -->> CIDTracking: No protection
    end
    
    CIDTracking -->> ProcessCreate: Context setup complete
```

Sources: [KSystemInformer/verify.c:550-820](), [KSystemInformer/protection.c:480-580](), [KSystemInformer/cid_tracking.c:1-122]()

### Session Tokens

A `KPH_SESSION_TOKEN` structure is created for verified processes containing:

- Signature magic identifying token type.
- Process start key.
- The authenticode SHA512 file hash.

This token is stored in the verified process's `KPH_PROCESS_CONTEXT` and serves as a cryptographic identity representation that can be queried by user-mode components. Session tokens tie process instances cryptographically to verified binaries to prevent unauthorized replacements.

Sources: [KSystemInformer/verify.c:550-600](), [KSystemInformer/cid_tracking.c:26-32]()

---

## Infrastructure Management

### Initialization and Cleanup

Initialization of the hashing and verification subsystems occurs within the driver load routine (`[KSystemInformer/main.c:140-230]()`):

- Hashing subsystem creates lookaside lists, sets up EA cache buffers, and prepares to handle multiple concurrent hashing algorithms (`[KSystemInformer/hash.c:1600-1700]()`).
- Verification subsystem loads BCrypt algorithms and validates embedded key data (`[KSystemInformer/verify.c:800-840]()`).
- Driver unload routines clean up resources in reverse order (`[KSystemInformer/main.c:80-104]()`).

Sources: [KSystemInformer/main.c:80-230](), [KSystemInformer/hash.c:1600-1700](), [KSystemInformer/verify.c:800-840]()

### Reference Counting and Object Lifetime

The driver employs reference counting for critical objects including hashing contexts and APC structures (`[KSystemInformer/hash.c:1700-1750](), [KSystemInformer/protection.c:100-120]()`). For instance:

- Hashing contexts are allocated from paged lookaside lists and reference counted during asynchronous operations.
- APC objects for image load verification hold references to hashing and process contexts to ensure validity during callbacks (`[KSystemInformer/protection.c:97-131]()`).

Sources: [KSystemInformer/hash.c:1700-1750](), [KSystemInformer/protection.c:97-131]()

---

## Integration Points

### Integration with Process Protection

Signature verification results are integrated tightly with the process protection subsystem (`[KSystemInformer/protection.c:480-580]()`). Verified signatures trigger protection via:

- `KphStartProtectingProcess` with explicit access masks (`[KSystemInformer/protection.c:480-510]()`).
- Protection hooks validate or restrict object access for verified processes (`[KSystemInformer/protection.c:161-237]()`).
- Hash and token information is stored in the process context for authorization.

Sources: [KSystemInformer/protection.c:161-237](), [KSystemInformer/protection.c:480-580]()

### Image Load Verification (Apc-based)

DLL and image loads during process runtime are verified using APCs (`[KSystemInformer/protection.c:25-39]()`):

- APC objects allocate hashing and verification contexts (`[KSystemInformer/protection.c:61-107]()`).
- These asynchronous routines verify images and may update process protection states.
- Verified images can extend enforcement policies or raise notifications.

Sources: [KSystemInformer/protection.c:25-146]()

---

## Key Data Structures Reference

| Structure                   | Description                                        | Location                      |
|-----------------------------|--------------------------------------------------|------------------------------|
| `KPH_HASHING_CONTEXT`       | Maintains multi-algorithm file hashing state      | [KSystemInformer/hash.c:66-105]() |
| `KPH_HASHING_EACACHE_CONTEXT` | Holds EA file and oplock handles for caching    | [KSystemInformer/hash.c:70-90]() |
| `KPH_SESSION_TOKEN`         | Cryptographic signature token for processes       | [KSystemInformer/verify.c:550-600]() |
| `KPH_KEY`                   | Embedded RSA public key structure                   | [KSystemInformer/verify.c:28-39]() |

Sources: [KSystemInformer/hash.c:66-105](), [KSystemInformer/verify.c:28-39](), [KSystemInformer/verify.c:550-600]()

---

## Error Handling

The subsystem uses standard `NTSTATUS` codes for success or failure and maps cryptographic errors accordingly:

| Status Code                 | Meaning                                      |
|-----------------------------|----------------------------------------------|
| `STATUS_SUCCESS`            | Operation completed successfully              |
| `STATUS_INSUFFICIENT_RESOURCES` | Memory or resource allocation failure   |
| `STATUS_BUFFER_TOO_SMALL`   | Output buffer not large enough                 |
| `STATUS_INVALID_SIGNATURE`  | Signature verification failed                  |
| `STATUS_TRUST_FAILURE`      | Signature valid but trust conditions failed   |
| `STATUS_UNSUCCESSFUL`       | Generic failure (file access or parsing error)|

Signature verification errors convert BCrypt codes to the appropriate NTSTATUS (`[KSystemInformer/verify.c:400-450]()`).

Sources: [KSystemInformer/verify.c:400-450](), [KSystemInformer/hash.c:1400-1500]()

---

# Summary

The hashing and verification subsystem in the System Informer kernel driver provides a robust cryptographic foundation ensuring only verified process images receive enhanced protection.

Features include:

- Efficient multi-algorithm hashing with EA caching and oplock-based cache invalidation (`[KSystemInformer/hash.c:19-125]()`).
- Authenticode-aware hashing of PE files (`[KSystemInformer/hash.c:1090-1290]()`).
- RSA-PSS signature verification against embedded public keys (`[KSystemInformer/verify.c:17-100]()`).
- Cryptographic session token creation linking processes and image identities (`[KSystemInformer/verify.c:550-600]()`).
- Tight integration with process context tracking and protection enforcement (`[KSystemInformer/protection.c:161-237]()`).

This subsystem maximizes system security while minimizing hashing overhead through caching and asynchronous verification.

Sources:  
[KSystemInformer/hash.c](), [KSystemInformer/verify.c](), [KSystemInformer/protection.c](), [KSystemInformer/main.c](), [KSystemInformer/cid_tracking.c]()

---

# Page: Plugin System

# Plugin System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [SystemInformer/include/phplug.h](SystemInformer/include/phplug.h)
- [SystemInformer/plugin.c](SystemInformer/plugin.c)
- [plugins/DotNetTools/DotNetTools.vcxproj](plugins/DotNetTools/DotNetTools.vcxproj)
- [plugins/ExtendedNotifications/ExtendedNotifications.vcxproj](plugins/ExtendedNotifications/ExtendedNotifications.vcxproj)
- [plugins/ExtendedServices/ExtendedServices.vcxproj](plugins/ExtendedServices/ExtendedServices.vcxproj)
- [plugins/HardwareDevices/HardwareDevices.vcxproj](plugins/HardwareDevices/HardwareDevices.vcxproj)
- [plugins/NetworkTools/NetworkTools.vcxproj](plugins/NetworkTools/NetworkTools.vcxproj)
- [plugins/OnlineChecks/OnlineChecks.vcxproj](plugins/OnlineChecks/OnlineChecks.vcxproj)
- [plugins/ToolStatus/ToolStatus.vcxproj](plugins/ToolStatus/ToolStatus.vcxproj)
- [plugins/Updater/Updater.vcxproj](plugins/Updater/Updater.vcxproj)
- [plugins/UserNotes/UserNotes.vcxproj](plugins/UserNotes/UserNotes.vcxproj)
- [plugins/WindowExplorer/WindowExplorer.vcxproj](plugins/WindowExplorer/WindowExplorer.vcxproj)

</details>



The Plugin System in System Informer provides a modular, extensible framework that allows the core application to be augmented and customized through dynamically loadable plugins. This enables System Informer to support a wide variety of features—ranging from extended monitoring capabilities to UI enhancements—without modifying core binaries.

Plugins integrate with the main application through a well-defined callback mechanism, providing hooks for reacting to system events, extending menus, and contributing to the user interface and property dialogs.

## Plugin Architecture

At a high level, System Informer has a **Plugin Manager** responsible for discovery, loading, and lifetime management of plugins. Plugins are loaded as DLLs from the `plugins\` directory and registered by name in an AVL tree for quick lookup. Each plugin implements a set of callbacks (enumerated in `PH_PLUGIN_CALLBACK`) which the system invokes on various events or actions.

The core application interacts with plugins primarily through the **Callback System**, which dispatches notifications such as menu initializations, process updates, UI events, and provider changes. This enables plugins to dynamically modify menus, add UI controls, and provide custom data views.

```mermaid
graph TD
    CoreApp["Core Application"]
    PluginMgr["Plugin Manager"]
    Callbacks["Callback System"]
    PluginInterface["Plugin DLL Interface"]
    
    CoreApp --> PluginMgr
    PluginMgr -- "Loads, manages plugins" --> PluginInterface
    PluginInterface -- "Registers callbacks" --> Callbacks
    
    CoreApp -.-> Callbacks

    subgraph Plugins
        ToolStatus["ToolStatus Plugin"]
        ExtendedTools["ExtendedTools Plugin"]
        NetworkTools["NetworkTools Plugin"]
        HardwareDevices["HardwareDevices Plugin"]
        Updater["Updater Plugin"]
        ExtendedNotifications["ExtendedNotifications Plugin"]
        DotNetTools["DotNetTools Plugin"]
        UserNotes["UserNotes Plugin"]
        OnlineChecks["OnlineChecks Plugin"]
        WindowExplorer["WindowExplorer Plugin"]
        ExtendedServices["ExtendedServices Plugin"]
    end

    Callbacks -- "Invokes event callbacks" --> ToolStatus
    Callbacks -- "Invokes event callbacks" --> ExtendedTools
    Callbacks -- "Invokes event callbacks" --> NetworkTools
    Callbacks -- "Invokes event callbacks" --> HardwareDevices
    Callbacks -- "Invokes event callbacks" --> Updater
    Callbacks -- "Invokes event callbacks" --> ExtendedNotifications
    Callbacks -- "Invokes event callbacks" --> DotNetTools
    Callbacks -- "Invokes event callbacks" --> UserNotes
    Callbacks -- "Invokes event callbacks" --> OnlineChecks
    Callbacks -- "Invokes event callbacks" --> WindowExplorer
    Callbacks -- "Invokes event callbacks" --> ExtendedServices

    ToolStatus --> CoreApp
    ExtendedTools --> CoreApp
    NetworkTools --> CoreApp
    HardwareDevices --> CoreApp
    Updater --> CoreApp
```

This architecture cleanly separates concerns, enabling each plugin to focus on its domain while the core handles orchestration and integration.

Sources:  
- [SystemInformer/plugin.c:20-100]()  
- [SystemInformer/include/phplug.h:20-90]()  

## Plugin Loading and Initialization

Plugins are loaded during application startup if enabled in settings and not disabled individually. The loading process enumerates plugin DLLs from the plugins directory and invokes their load callbacks.

Control factors for plugin loading include:

- Master flag `PhPluginsEnabled` (default enabled)
- Command line argument `-noplugins` disables loading all plugins
- Per-plugin disable list configured via settings `DisabledPlugins`
- Native vs default plugins loading options

The loading sequence roughly follows:

```mermaid
flowchart TD
    Start["Application Startup"] --> CheckEnabled{"Are plugins enabled?"}
    CheckEnabled -- "No" --> SkipLoading["Skip plugin loading"]
    CheckEnabled -- "Yes" --> CmdLineCheck{"Is -noplugins command line present?"}
    CmdLineCheck -- "Yes" --> SkipLoading
    CmdLineCheck -- "No" --> LoadPlugins["Call PhLoadPlugins()"]
    LoadPlugins --> InvokeLoadCallbacks["Invoke each plugin's Load callback"]
    InvokeLoadCallbacks --> ContinueInit["Continue application initialization"]
    SkipLoading --> ContinueInit
```

This allows the application to respect user preferences and command-line flags controlling plugin activation.

Sources:  
- [SystemInformer/main.c:210-213]()  
- [SystemInformer/plugin.c:55-100]()  

## Plugin Lifecycle and Callback System

Each plugin implements a set of standardized callbacks enumerated by `PH_PLUGIN_CALLBACK`. These include lifecycle events such as:

- `PluginCallbackLoad` — Initialization when plugin is loaded, receiving optional parameters
- `PluginCallbackUnload` — Cleanup when plugin is unloading or session is ending
- `PluginCallbackShowOptions` — Display plugin options dialog
- `PluginCallbackMenuItem` — Handle menu item commands
- `PluginCallbackTreeNewMessage` — React to messages in custom tree views
- `PluginCallbackPhSvcRequest` — Handle privileged service requests
- `PluginCallbackMenuHook` — Hook menu event processing

Plugins register callback handlers at load time. The core and various subsystems dispatch events via the callback system, enabling plugins to respond dynamically to user actions, UI events, and background updates.

```mermaid
sequenceDiagram
    participant App as System Informer
    participant PM as Plugin Manager
    participant DLL as Plugin DLL
    participant CB as Callback Dispatcher

    App->>PM: Initialize Plugin System
    PM->>DLL: Load DLL, call PluginCallbackLoad
    DLL->>PM: Register callback handlers
    App->>CB: Raise event (e.g., process update)
    CB->>DLL: Invoke corresponding callback
    DLL-->>App: Return handling results or modifications
```

This flow supports decoupled extensibility while preserving thread safety and lifecycle integrity.

Sources:  
- [SystemInformer/include/phplug.h:90-102]()  
- [SystemInformer/plugin.c:50-85]()  

## Plugin Settings and Controls

Plugin enablement and behavior are controlled through application settings:

| Setting                        | Description                                                  | Default       |
|--------------------------------|--------------------------------------------------------------|---------------|
| `EnablePlugins`                | Master switch enabling or disabling all plugins              | TRUE (enabled)|
| `DisabledPlugins`              | Pipe-separated list of plugin base names to disable          | (empty)       |
| `EnablePluginsNative`          | Allows loading of native plugins (alternative loading path)  | FALSE (disabled)|
| `ShowPluginLoadErrors`         | Whether plugin load failures are shown to the user           | TRUE (enabled)|
| `EnableDefaultSafePlugins`     | Whether default safe plugins are automatically loaded         | TRUE (enabled)|

Disabled plugin lists are managed with string operations that add or remove plugin names from a pipe-separated string, ensuring dynamic control over plugin participation.

Sources:  
- [SystemInformer/plugin.c:120-210]()  

## Plugin Build System

Each plugin is developed as a Dynamic Link Library (DLL) project. The plugin source files, including C and C++ code, are compiled with the System Informer SDK headers that expose plugin interfaces and callback definitions.

The build outputs DLLs placed in the `plugins\` subdirectory of the System Informer installation, where they are discovered and loaded at runtime.

```mermaid
flowchart LR
    SourceCode["Plugin Source Code"] --> BuildSystem["Build System (MSBuild, CMake)"]
    BuildSystem --> PluginDLL["Plugin DLL (e.g. ExtendedTools.dll)"]
    PluginDLL --> PluginsDir["plugins\\ directory"]
    PluginsDir --> SystemInformer["System Informer Host"]
```

Each plugin project file (e.g., `ExtendedTools.vcxproj`, `Updater.vcxproj`) defines configurations for multiple architectures and links with dependent libraries like bcrypt or system APIs.

Sources:  
- [plugins/ExtendedTools/ExtendedTools.vcxproj:1-140]()  
- [plugins/Updater/Updater.vcxproj:1-131]()  
- [plugins/HardwareDevices/HardwareDevices.vcxproj:1-144]()  
- [plugins/ToolStatus/ToolStatus.vcxproj:1-128]()  
- [plugins/WindowExplorer/WindowExplorer.vcxproj:1-122]()  

## Built-in Plugins Overview

System Informer ships with numerous built-in plugins, each with specialized functionalities. Detailed documentation for each plugin is contained in their dedicated child pages.

- **[Plugin Architecture and Integration](#6.1)**  
  Documents core plugin registration, callback types, lifecycle management, interface exposure, and UI/menu integration mechanisms including the ToolStatus interface.

- **[ExtendedTools Plugin](#6.2)**  
  Delivers in-depth hardware and network monitoring, including disk, network, GPU, and NPU stats, ETW and WFP hooks, firewall tab, advanced graphing, SMBIOS/TPM/firmware viewers, object management, and PresentMon frame analysis.

- **[Updater Plugin](#6.3)**  
  Implements the auto-update workflow with version checks, secure download and cryptographic verification, multi-server failover logic, and a wizard-based UI for update operations.

- **[ToolStatus Plugin](#6.4)**  
  Extends the user interface with customizable toolbar, status bar, embedded search box, graph integration, taskbar progress support, and toolbar customization dialogs.

- **[ExtendedNotifications Plugin](#6.5)**  
  Adds notification filtering and event logging capabilities, with fine-grained filter management for processes, services, and devices, exposed through an options dialog.

- **[Additional Plugins](#6.6)**  
  Covers a range of other plugins including HardwareDevices (device monitoring), NetworkTools (network utilities), DotNetTools (CLR inspection), UserNotes (process annotations), OnlineChecks (VirusTotal integration), WindowExplorer, and ExtendedServices.

- **[AgentTools Plugin (MCP)](#6.7)**  
  Provides an AI agent integration layer exposing System Informer data and controls via the Model Context Protocol, with child pages documenting the action schema, tool handlers, and server/consent layer.

Sources:  
- [SystemInformer/plugin.c:70-88]()  
- [plugins/ExtendedTools/ExtendedTools.vcxproj:1-140]()  
- [plugins/Updater/Updater.vcxproj:1-131]()  
- [plugins/ToolStatus/ToolStatus.vcxproj:1-128]()  
- [plugins/ExtendedNotifications/ExtendedNotifications.vcxproj:1-82]()  
- [plugins/HardwareDevices/HardwareDevices.vcxproj:1-144]()  
- [plugins/NetworkTools/NetworkTools.vcxproj:1-115]()  

## Relationship Between Natural Language and Code Entities

To bridge conceptual understanding with code navigation, the following diagrams relate common system names to code entities.

### Diagram 1: Plugin System Core Components and Corresponding Code

```mermaid
graph TD
    "PluginManager"["Plugin Manager"] -->|"Manages plugin structs"| "PH_PLUGIN"
    "PluginManager" -->|"Calls plugin loader"| "PhLoadPlugin"
    "PhLoadPlugin" -->|"Implemented in"| "SystemInformer/plugin.c:59-90"

    "CallbackSystem" -->|"Enumerates callbacks"| "PH_PLUGIN_CALLBACK"
    "PH_PLUGIN_CALLBACK" -->|"Definition in"| "SystemInformer/include/phplug.h:90-102"

    "PluginSettings" -->|"Managed via"| "PhGetStringSetting"
    "PhGetStringSetting" -->|"Defined in"| "SystemInformer/settings.c:15-80"
```

Sources:
- [SystemInformer/plugin.c:59-90]()
- [SystemInformer/include/phplug.h:90-102]()

### Diagram 2: Example Plugin - ExtendedTools in Codebase and Build System

```mermaid
graph LR
    "ExtendedTools" -->|Project file| "plugins/ExtendedTools/ExtendedTools.vcxproj"
    "ExtendedTools" -->|Source files| "plugins/ExtendedTools/**/*.c and *.cpp"
    "BuildOutput" -->|DLL artifact| "ExtendedTools.dll"
    "ExtendedTools.dll" --|Loaded by|--> "PhLoadPlugin"
```

Sources:
- [plugins/ExtendedTools/ExtendedTools.vcxproj:1-140]()
- [SystemInformer/plugin.c:59-90]()

## Summary

The Plugin System in System Informer is a foundational extensibility mechanism enabling modular feature development without altering core application code. It is based on a centralized Plugin Manager, a rich callback interface, and an organized loading lifecycle influenced by user settings and command-line options.

Plugins extend both the user interface and underlying data providers through clear, well-documented callback points. The system ships with a comprehensive set of built-in plugins covering hardware monitoring, network tools, UI enhancements, update management, and more, each developed as isolated DLLs and integrated via the plugin framework.

For exhaustive technical details on the plugin lifecycle, callback registration, UI integration, and individual plugin internals, consult the child pages dedicated to each plugin and the overall plugin architecture.

---

# Child Page Links

- [Plugin Architecture and Integration](#6.1)  
- [ExtendedTools Plugin](#6.2)  
- [Updater Plugin](#6.3)  
- [ToolStatus Plugin](#6.4)  
- [ExtendedNotifications Plugin](#6.5)  
- [Additional Plugins](#6.6)  
- [AgentTools Plugin (MCP)](#6.7)  

---

Sources:  
- [SystemInformer/plugin.c:20-210]()  
- [SystemInformer/include/phplug.h:20-102]()  
- [SystemInformer/main.c:210-213]()  
- [plugins/ExtendedTools/ExtendedTools.vcxproj:1-140]()  
- [plugins/Updater/Updater.vcxproj:1-131]()  
- [plugins/ToolStatus/ToolStatus.vcxproj:1-128]()  
- [plugins/HardwareDevices/HardwareDevices.vcxproj:1-144]()  
- [plugins/NetworkTools/NetworkTools.vcxproj:1-115]()  
- [plugins/ExtendedNotifications/ExtendedNotifications.vcxproj:1-82]()  
- [plugins/WindowExplorer/WindowExplorer.vcxproj:1-122]()

---

# Page: Plugin Architecture and Integration

# Plugin Architecture and Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [SystemInformer/include/phplug.h](SystemInformer/include/phplug.h)
- [SystemInformer/plugin.c](SystemInformer/plugin.c)
- [plugins/DotNetTools/CMakeLists.txt](plugins/DotNetTools/CMakeLists.txt)
- [plugins/DotNetTools/DotNetTools.vcxproj](plugins/DotNetTools/DotNetTools.vcxproj)
- [plugins/ExtendedNotifications/CMakeLists.txt](plugins/ExtendedNotifications/CMakeLists.txt)
- [plugins/ExtendedNotifications/ExtendedNotifications.vcxproj](plugins/ExtendedNotifications/ExtendedNotifications.vcxproj)
- [plugins/ExtendedServices/CMakeLists.txt](plugins/ExtendedServices/CMakeLists.txt)
- [plugins/ExtendedServices/ExtendedServices.vcxproj](plugins/ExtendedServices/ExtendedServices.vcxproj)
- [plugins/ExtendedTools/CMakeLists.txt](plugins/ExtendedTools/CMakeLists.txt)
- [plugins/HardwareDevices/CMakeLists.txt](plugins/HardwareDevices/CMakeLists.txt)
- [plugins/HardwareDevices/HardwareDevices.vcxproj](plugins/HardwareDevices/HardwareDevices.vcxproj)
- [plugins/NetworkTools/CMakeLists.txt](plugins/NetworkTools/CMakeLists.txt)
- [plugins/NetworkTools/NetworkTools.vcxproj](plugins/NetworkTools/NetworkTools.vcxproj)
- [plugins/OnlineChecks/CMakeLists.txt](plugins/OnlineChecks/CMakeLists.txt)
- [plugins/OnlineChecks/OnlineChecks.vcxproj](plugins/OnlineChecks/OnlineChecks.vcxproj)
- [plugins/ToolStatus/ToolStatus.vcxproj](plugins/ToolStatus/ToolStatus.vcxproj)
- [plugins/Updater/CMakeLists.txt](plugins/Updater/CMakeLists.txt)
- [plugins/Updater/Updater.vcxproj](plugins/Updater/Updater.vcxproj)
- [plugins/UserNotes/CMakeLists.txt](plugins/UserNotes/CMakeLists.txt)
- [plugins/UserNotes/UserNotes.vcxproj](plugins/UserNotes/UserNotes.vcxproj)
- [plugins/WindowExplorer/WindowExplorer.vcxproj](plugins/WindowExplorer/WindowExplorer.vcxproj)

</details>



## Purpose and Scope

This page documents System Informer's plugin architecture in detail, covering plugin registration and lifecycle management, callback types and invocation models, how plugins expose interfaces for inter-plugin communication, the ToolStatus interface, and how plugins extend the user interface with menus, dialogs, and controls.

For guidance on creating plugins or inspecting specific implementations, refer to [Creating Plugins](#8.3) and child sections like [ToolStatus Plugin](#6.4).

---

## Plugin Registration and Lifecycle

### Plugin Registration

System Informer manages plugins as dynamically loaded DLL modules residing in the `plugins\` directory. The core plugin management data structure is a global **AVL tree** indexed by plugin name named `PhPluginsByName` [SystemInformer/plugin.c:74](). Each plugin DLL exports a global variable of type `PH_PLUGIN` named `PluginInstance` that tracks its metadata, callbacks, and state.

The plugin loading workflow is driven by:

```c
NTSTATUS PhLoadPlugin(
    _In_ PCPH_STRINGREF FileName
);
```

which executes the following sequence:
1. Enumerates `.dll` files in the plugins directory [SystemInformer/plugin.c:59-143]().
2. Checks if the plugin base name is recorded in the disabled plugins setting (`SETTING_DISABLED_PLUGINS`) using `PhIsPluginDisabled()` [SystemInformer/plugin.c:132-144](). Disabled plugins are skipped.
3. Loads the DLL into the process space via `PhLoadLibrary`.
4. Locates the required export `PluginInstance` (`PH_PLUGIN`) and optional `PhPluginEntry`.
5. Assigns a unique plugin ID (`NextPluginId`) and inserts the plugin record into the AVL tree `PhPluginsByName` via `PhpPluginsCompareFunction` [SystemInformer/plugin.c:48-102]().
6. Invokes the plugin's `LoadCallback` (`PluginCallbackLoad`) to initialize resources and register callbacks [SystemInformer/include/phplug.h:94]().

Load errors are tracked using `PHP_LOADPLUGIN_CONTEXT` for diagnostic reporting [SystemInformer/plugin.c:39-46]().

Sources: [SystemInformer/plugin.c:26-207]()

### Plugin Lifecycle

Plugins pass through distinct lifecycle phases:
- **Load:** The DLL is loaded, `PluginInstance` is registered, and `LoadCallback` is executed [SystemInformer/include/phplug.h:94](). Plugins register their event handlers during this phase.
- **Running:** The plugin participates in application telemetry, receiving provider updates, UI events, and menu initializations.
- **Unload:** On application shutdown or explicit unloading, `PluginCallbackUnload` is invoked to free allocations before the DLL is unmapped [SystemInformer/include/phplug.h:95]().

Sources: [SystemInformer/plugin.c:59-143](), [SystemInformer/include/phplug.h:92-102]()

---

## Plugin Callback Types and Registration

### Core Callback Categories

System Informer's event-driven architecture relies on callbacks defined in `PH_GENERAL_CALLBACK` and `PH_PLUGIN_CALLBACK` [SystemInformer/include/phplug.h:23-102]().
- **General Callbacks (`PH_GENERAL_CALLBACK`):** System-wide notifications such as window state changes, process updates, tree view initializations, and menu population.
- **Plugin Callbacks (`PH_PLUGIN_CALLBACK`):** Lifecycle and operational hooks sent directly to individual plugins (Load, Unload, ShowOptions, MenuItem, TreeNewMessage, PhSvcRequest, MenuHook).

Plugins register for callbacks using `PhRegisterCallback()`, providing a callback function and context pointer.

### Important General Callback Examples

| Callback Enum | Description | Callback Parameter Type | Thread Context |
|---|---|---|---|
| `GeneralCallbackMainWindowShowing` | Main window is showing | `INT ShowCommand` | Main thread [SystemInformer/include/phplug.h:25]() |
| `GeneralCallbackProcessesUpdated` | Process list updated | `ULONG RunId` | Main thread [SystemInformer/include/phplug.h:26]() |
| `GeneralCallbackProcessProviderAddedEvent` | New process added | `PPH_PROCESS_ITEM` | Process provider thread [SystemInformer/include/phplug.h:63]() |
| `GeneralCallbackProcessMenuInitializing` | Process context menu init | `PPH_PLUGIN_MENU_INFORMATION` | Main thread [SystemInformer/include/phplug.h:34]() |
| `GeneralCallbackServiceMenuInitializing` | Service context menu init | `PPH_PLUGIN_MENU_INFORMATION` | Main thread [SystemInformer/include/phplug.h:35]() |
| `GeneralCallbackProcessPropertiesInitializing` | Process properties init | `PPH_PLUGIN_PROCESS_PROPCONTEXT` | Properties thread [SystemInformer/include/phplug.h:29]() |
| `GeneralCallbackOptionsWindowInitializing` | Options window init | `PH_PLUGIN_OPTIONS_POINTERS` | Main thread [SystemInformer/include/phplug.h:59]() |

Sources: [SystemInformer/include/phplug.h:23-90]()

### Callback Invocation Flow

```mermaid
graph TB
    subcall["PhInvokeCallbackForAllPlugins()"] --> cbmanager["PH_CALLBACK Manager"]
    cbmanager --> pluginA["PluginInstance A LoadCallback"]
    cbmanager --> pluginB["PluginInstance B LoadCallback"]
    pluginA --> action["Execute Plugin Handler"]
    pluginB --> action
```

Sources: [SystemInformer/plugin.c:69-72](), [SystemInformer/include/phplug.h:23-102]()

---

## Plugin Interface Exposure and Inter-Plugin Communication

Plugins can expose custom interfaces to other plugins via the `AppContext` field in their `PH_PLUGIN` structure. Consumers locate the provider plugin by name using `PhFindPlugin()` or `PhFindPlugin2()` and cast `AppContext` to the target interface structure.

### Example: ToolStatus Interface Exposure

```mermaid
graph LR
    Consumer["Consumer Plugin"] --> Find["PhFindPlugin2(L\"ToolStatus.dll\")"]
    Find --> Ptr["Retrieve PPH_PLUGIN"]
    Ptr --> Cast["Cast AppContext to PTOOLSTATUS_INTERFACE"]
    Cast --> Interface["Access TOOLSTATUS_INTERFACE Methods"]
```

Sources: [SystemInformer/plugin.c:74-102](), [plugins/ToolStatus/toolstatus.h:157-175]()

---

## ToolStatus Plugin Interface

The **ToolStatus** plugin acts as a central UI extension hub, exporting `TOOLSTATUS_INTERFACE` to manage toolbar buttons, search filtering, status bar panels, graph integrations, and taskbar progress indicators [plugins/ToolStatus/toolstatus.h:157-175]().

Key capabilities exposed by the interface include:
- Toolbar button addition and removal (`AddToolbarButton`, `RemoveToolbarButton`)
- Search box synchronization (`SetSearchBoxText`)
- Status bar panel management (`AddStatusBarPanel`)
- Integration with application graph panels and taskbar progress states

Sources: [plugins/ToolStatus/ToolStatus.vcxproj:1-129](), [plugins/ToolStatus/toolstatus.h:157-175]()

---

## UI Integration by Plugins

### Adding Menu Items

Plugins hook menu initialization callbacks (`GeneralCallbackProcessMenuInitializing`, `GeneralCallbackMainMenuInitializing`, etc.) [SystemInformer/include/phplug.h:30-41]() to inject custom items into context menus and main menus. Items are created with `PhCreateEMenuItem()` and inserted using `PhInsertEMenuItem()`. Selecting an item triggers the registered `MenuItemCallback` [SystemInformer/include/phplug.h:97]().

```mermaid
sequenceDiagram
    participant MainWnd as SystemInformer.exe
    participant CBManager as Callback Manager
    participant Plugin as Plugin DLL
    
    MainWnd->>CBManager: Fire GeneralCallbackProcessMenuInitializing
    CBManager->>Plugin: Invoke registered callback handler
    Plugin->>Plugin: Call PhCreateEMenuItem() & PhInsertEMenuItem()
    Plugin-->>MainWnd: Menu populated
    Note over MainWnd,Plugin: User clicks item
    MainWnd->>Plugin: Invoke PluginCallbackMenuItem / MenuItemCallback
```

Sources: [SystemInformer/include/phplug.h:30-41](), [SystemInformer/include/phplug.h:97]()

### Dialog and Property Sheet Extensions
- **Options Dialog:** Plugins handle `GeneralCallbackOptionsWindowInitializing` and call `CreateSection` via `PH_PLUGIN_OPTIONS_POINTERS` to add custom tabs [SystemInformer/include/phplug.h:59]().
- **Process Properties:** Plugins hook `GeneralCallbackProcessPropertiesInitializing` to append property sheet pages to the process property dialog context [SystemInformer/include/phplug.h:29]().

Sources: [SystemInformer/include/phplug.h:29](), [SystemInformer/include/phplug.h:59]()

---

## Plugin Event Queues and Provider Callbacks

To prevent blocking background worker threads (process, service, and network providers), plugins decouple event reception from UI updates. Provider events are queued via thread-safe structures (`PH_PROVIDER_EVENT_QUEUE`) and flushed on the main UI thread during update cycles.

Sources: [SystemInformer/include/phplug.h:63-75]()

---

## Summary of Plugin API Functions

| Function Name | Purpose |
|---|---|
| `PhRegisterCallback()` | Register callback handler for a general event |
| `PhUnregisterCallback()` | Unregister a previously registered callback |
| `PhFindPlugin()`, `PhFindPlugin2()` | Locate a loaded plugin by filename or base name |
| `PhLoadPlugin()` | Load and initialize a plugin DLL |
| `PhUnloadPlugins()` | Unload all active plugins during shutdown |

Sources: [SystemInformer/plugin.c:59-208]()

---

# Page: ExtendedTools Plugin

# ExtendedTools Plugin

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [phlib/firmware.c](phlib/firmware.c)
- [phlib/include/phfirmware.h](phlib/include/phfirmware.h)
- [phlib/nativefile.c](phlib/nativefile.c)
- [phnt/include/smbios.h](phnt/include/smbios.h)
- [plugins/ExtendedTools/ExtendedTools.rc](plugins/ExtendedTools/ExtendedTools.rc)
- [plugins/ExtendedTools/ExtendedTools.vcxproj](plugins/ExtendedTools/ExtendedTools.vcxproj)
- [plugins/ExtendedTools/ExtendedTools.vcxproj.filters](plugins/ExtendedTools/ExtendedTools.vcxproj.filters)
- [plugins/ExtendedTools/PresentMon/PresentMon.cpp](plugins/ExtendedTools/PresentMon/PresentMon.cpp)
- [plugins/ExtendedTools/PresentMon/PresentMon.hpp](plugins/ExtendedTools/PresentMon/PresentMon.hpp)
- [plugins/ExtendedTools/PresentMon/PresentMonTraceConsumer.cpp](plugins/ExtendedTools/PresentMon/PresentMonTraceConsumer.cpp)
- [plugins/ExtendedTools/PresentMon/PresentMonTraceConsumer.hpp](plugins/ExtendedTools/PresentMon/PresentMonTraceConsumer.hpp)
- [plugins/ExtendedTools/PresentMon/TraceConsumer.cpp](plugins/ExtendedTools/PresentMon/TraceConsumer.cpp)
- [plugins/ExtendedTools/PresentMon/TraceConsumer.hpp](plugins/ExtendedTools/PresentMon/TraceConsumer.hpp)
- [plugins/ExtendedTools/PresentMon/TraceSession.cpp](plugins/ExtendedTools/PresentMon/TraceSession.cpp)
- [plugins/ExtendedTools/counters.c](plugins/ExtendedTools/counters.c)
- [plugins/ExtendedTools/disktab.c](plugins/ExtendedTools/disktab.c)
- [plugins/ExtendedTools/disktabp.h](plugins/ExtendedTools/disktabp.h)
- [plugins/ExtendedTools/etwdisk.c](plugins/ExtendedTools/etwdisk.c)
- [plugins/ExtendedTools/etwmon.c](plugins/ExtendedTools/etwmon.c)
- [plugins/ExtendedTools/etwmon.h](plugins/ExtendedTools/etwmon.h)
- [plugins/ExtendedTools/etwprprp.c](plugins/ExtendedTools/etwprprp.c)
- [plugins/ExtendedTools/etwstat.c](plugins/ExtendedTools/etwstat.c)
- [plugins/ExtendedTools/etwsys.c](plugins/ExtendedTools/etwsys.c)
- [plugins/ExtendedTools/exttools.h](plugins/ExtendedTools/exttools.h)
- [plugins/ExtendedTools/firmware_cert.c](plugins/ExtendedTools/firmware_cert.c)
- [plugins/ExtendedTools/framemon.cpp](plugins/ExtendedTools/framemon.cpp)
- [plugins/ExtendedTools/framemon.h](plugins/ExtendedTools/framemon.h)
- [plugins/ExtendedTools/frameprp.c](plugins/ExtendedTools/frameprp.c)
- [plugins/ExtendedTools/fwmon.c](plugins/ExtendedTools/fwmon.c)
- [plugins/ExtendedTools/fwtab.c](plugins/ExtendedTools/fwtab.c)
- [plugins/ExtendedTools/gpudetails.c](plugins/ExtendedTools/gpudetails.c)
- [plugins/ExtendedTools/gpumini.c](plugins/ExtendedTools/gpumini.c)
- [plugins/ExtendedTools/gpumini.h](plugins/ExtendedTools/gpumini.h)
- [plugins/ExtendedTools/gpumon.c](plugins/ExtendedTools/gpumon.c)
- [plugins/ExtendedTools/gpumon.h](plugins/ExtendedTools/gpumon.h)
- [plugins/ExtendedTools/gpunodes.c](plugins/ExtendedTools/gpunodes.c)
- [plugins/ExtendedTools/gpuprprp.c](plugins/ExtendedTools/gpuprprp.c)
- [plugins/ExtendedTools/gpusys.c](plugins/ExtendedTools/gpusys.c)
- [plugins/ExtendedTools/iconext.c](plugins/ExtendedTools/iconext.c)
- [plugins/ExtendedTools/main.c](plugins/ExtendedTools/main.c)
- [plugins/ExtendedTools/npudetails.c](plugins/ExtendedTools/npudetails.c)
- [plugins/ExtendedTools/npumon.c](plugins/ExtendedTools/npumon.c)
- [plugins/ExtendedTools/npunodes.c](plugins/ExtendedTools/npunodes.c)
- [plugins/ExtendedTools/npuprprp.c](plugins/ExtendedTools/npuprprp.c)
- [plugins/ExtendedTools/npusys.c](plugins/ExtendedTools/npusys.c)
- [plugins/ExtendedTools/objmgr.c](plugins/ExtendedTools/objmgr.c)
- [plugins/ExtendedTools/objprp.c](plugins/ExtendedTools/objprp.c)
- [plugins/ExtendedTools/pooldb.c](plugins/ExtendedTools/pooldb.c)
- [plugins/ExtendedTools/pooldialog.c](plugins/ExtendedTools/pooldialog.c)
- [plugins/ExtendedTools/poolmon.h](plugins/ExtendedTools/poolmon.h)
- [plugins/ExtendedTools/pooltree.c](plugins/ExtendedTools/pooltree.c)
- [plugins/ExtendedTools/reparse.c](plugins/ExtendedTools/reparse.c)
- [plugins/ExtendedTools/resource.h](plugins/ExtendedTools/resource.h)
- [plugins/ExtendedTools/smbios.c](plugins/ExtendedTools/smbios.c)
- [plugins/ExtendedTools/treeext.c](plugins/ExtendedTools/treeext.c)
- [plugins/ExtendedTools/unldll.c](plugins/ExtendedTools/unldll.c)
- [plugins/ExtendedTools/utils.c](plugins/ExtendedTools/utils.c)
- [plugins/ExtendedTools/waitchain.c](plugins/ExtendedTools/waitchain.c)
- [plugins/ExtendedTools/wswatch.c](plugins/ExtendedTools/wswatch.c)
- [tools/tests/portable-pdb-test/portable-pdb-test.manifest](tools/tests/portable-pdb-test/portable-pdb-test.manifest)

</details>



The ExtendedTools plugin extends System Informer with advanced monitoring capabilities including GPU/NPU utilization, disk I/O via ETW, network I/O, firewall events via the Windows Filtering Platform (WFP), frame rate monitoring using PresentMon, as well as specialized viewers for SMBIOS, TPM, firmware, and the NT Object Manager. It interfaces deeply with System Informer by integrating through callback registration (`PhRegisterCallback`) and extends core internal data structures (`PH_PROCESS_ITEM`, `PH_NETWORK_ITEM`) with per-process and per-connection metrics.

Sources: [plugins/ExtendedTools/main.c:16-62](), [plugins/ExtendedTools/exttools.h:380-562]()

---

## Architecture and Initialization

The ExtendedTools plugin is comprised of multiple independent monitoring subsystems, each responsible for collecting data from different sources and presenting this data via UI extensions. The plugin initializes these subsystems during startup in the `LoadCallback()` function.

**ExtendedTools Plugin Architecture — Code Entities**

```mermaid
flowchart TD
    subgraph "Plugin Entry Point"
        PluginInstance["PPH_PLUGIN PluginInstance\n(plugins/ExtendedTools/main.c:16-62)"]
        LoadCallback["LoadCallback()\n(plugins/ExtendedTools/main.c:81-117)"]
        UnloadCallback["UnloadCallback()\n(plugins/ExtendedTools/main.c:126-139)"]
    end
    
    subgraph "Monitoring Subsystems"
        EtwStat["EtEtwStatisticsInitialization()\n(plugins/ExtendedTools/etwstat.c:87-128)"]
        GpuMon["EtGpuMonitorInitialization()\n(plugins/ExtendedTools/gpumon.c:72-131)"]
        NpuMon["EtNpuMonitorInitialization()\n(plugins/ExtendedTools/npumon.c)"]
        FramesMon["EtFramesMonitorInitialization()\n(plugins/ExtendedTools/framemon.cpp)"]
        FwMon["EtFwMonitorInitialize()\n(plugins/ExtendedTools/fwmon.c)"]
    end
    
    subgraph "Data Structures & Storage"
        ProcessBlock["ET_PROCESS_BLOCK\n(plugins/ExtendedTools/exttools.h)"]
        NetworkBlock["ET_NETWORK_BLOCK\n(plugins/ExtendedTools/exttools.h)"]
        DiskItem["ET_DISK_ITEM\n(plugins/ExtendedTools/exttools.h)"]
        FwEventItem["FW_EVENT\n(plugins/ExtendedTools/fwmon.c:105-155)"]
    end
    
    subgraph "UI Extensions & Viewers"
        DiskTab["EtInitializeDiskTab()\n(plugins/ExtendedTools/disktab.c:43-62)"]
        FwTab["FwTabPageCallback()\n(plugins/ExtendedTools/fwtab.c:93-174)"]
        SmbiosViewer["EtShowSmbiosDialog()\n(plugins/ExtendedTools/smbios.c)"]
        ObjectMgr["EtShowObjectManagerDialog()\n(plugins/ExtendedTools/objmgr.c)"]
    end
    
    LoadCallback --> EtwStat
    LoadCallback --> GpuMon
    LoadCallback --> NpuMon
    LoadCallback --> FramesMon
    
    EtwStat --> ProcessBlock
    EtwStat --> NetworkBlock
    GpuMon --> ProcessBlock
    NpuMon --> ProcessBlock
    FramesMon --> ProcessBlock
    FwMon --> FwEventItem
    
    ProcessBlock --> DiskTab
    FwEventItem --> FwTab
    SmbiosViewer --> SmbiosViewer
    ObjectMgr --> ObjectMgr
```

Sources: [plugins/ExtendedTools/main.c:16-139](), [plugins/ExtendedTools/exttools.h:380-562]()

---

## Core Data Structures

ExtendedTools extends the data model by attaching extension structures to existing `PH_PROCESS_ITEM` and `PH_NETWORK_ITEM` objects using object extensions (`PhPluginSetObjectExtension`).

**Data Extension Model — Object Relationships**

```mermaid
flowchart TD
    subgraph "System Informer Core Objects"
        ProcessItem["PPH_PROCESS_ITEM"]
        NetworkItem["PPH_NETWORK_ITEM"]
    end
    
    subgraph "ExtendedTools Extension Blocks"
        ProcessBlock["ET_PROCESS_BLOCK\nper-process extension\n(plugins/ExtendedTools/exttools.h)"]
        NetworkBlock["ET_NETWORK_BLOCK\nper-connection extension\n(plugins/ExtendedTools/exttools.h)"]
    end
    
    subgraph "Global Management Lists"
        ProcessList["EtProcessBlockListHead\n(plugins/ExtendedTools/main.c:19)"]
        NetworkList["EtNetworkBlockListHead\n(plugins/ExtendedTools/main.c:20)"]
    end
    
    ProcessItem -.->|"extended by"| ProcessBlock
    NetworkItem -.->|"extended by"| NetworkBlock
    ProcessBlock -->|"linked via ListEntry"| ProcessList
    NetworkBlock -->|"linked via ListEntry"| NetworkList
```

Each extension structure contains circular buffers for historical tracking (`PH_CIRCULAR_BUFFER_ULONG64`, `PH_CIRCULAR_BUFFER_FLOAT`), delta accumulators (`PH_UINT64_DELTA`), and cached formatted text strings protected by queued locks (`PH_QUEUED_LOCK`).

Sources: [plugins/ExtendedTools/main.c:19-20](), [plugins/ExtendedTools/exttools.h:380-562]()

---

## Monitoring Subsystems

### ETW Disk and Network Monitoring
The ETW monitoring subsystem initializes a kernel event tracing session (`EtStartEtwSession`) to capture disk I/O (`Kernel-Disk` provider, `FileIo`) and network traffic (`TcpIp`, `UdpIp`). Events are pushed into lock-free single-linked lists (`SLIST_HEADER`) and processed during process provider updates (`EtEtwProcessesUpdatedCallback`, `EtProcessDiskEvent`). File object names are resolved dynamically via `EtFileNameHashtable`.

Sources: [plugins/ExtendedTools/etwmon.c:87-150](), [plugins/ExtendedTools/etwdisk.c:50-241](), [plugins/ExtendedTools/etwstat.c:87-140]()

### GPU, NPU, and Performance Counters
GPU and NPU monitoring combines D3DKMT adapter enumeration (`EtpGpuInitializeD3DStatistics`, `EtpAddGpuAdapter`) with Windows Performance Counters (`EtPerfCounterInitialization`). Counters track engine running times, adapter memory (dedicated/shared), and process memory utilization using specific GUIDs such as `GUID_GPU_ENGINE` and `GUID_GPU_ADAPTERMEMORY`.

Sources: [plugins/ExtendedTools/gpumon.c:69-128](), [plugins/ExtendedTools/counters.c:13-134]()

### Firewall Monitoring (WFP)
Firewall monitoring utilizes the Windows Filtering Platform (WFP) via `FwpmEngineOpen0` and `FwpmNetEventSubscribe4`. Captured network events (`FW_EVENT`) are filtered, resolved for hostnames, and displayed in the firewall tab (`FwTabPageCallback`).

Sources: [plugins/ExtendedTools/fwmon.c:50-155](), [plugins/ExtendedTools/fwtab.c:93-174]()

### Frame Monitoring (PresentMon)
Frame rate and presentation latency monitoring is handled via PresentMon integration (`EtFramesMonitorInitialization`), capturing ETW events from DXGI, D3D9, Dwm-Core, and DxgKrnl to compute per-process FPS, display latency, and present API timings.

Sources: [plugins/ExtendedTools/main.c:116](), [plugins/ExtendedTools/framemon.cpp:43-102]()

---

## Advanced Viewers and System Tools

ExtendedTools registers several standalone dialogs and viewers accessible through the main menu or plugin interfaces:

### SMBIOS Viewer
The SMBIOS viewer (`smbios.c`) queries raw SMBIOS table data (`RAW_SMBIOS_DATA`, `SMBIOS_ENTRY_POINT_3_0`) and parses structures such as Platform Firmware Information (Type 0), system serial numbers, chassis, and memory error records. It builds a hierarchical list view grouped by structure type using helper functions like `EtAddSMBIOSGroup` and `EtAddSMBIOSString`.

Sources: [plugins/ExtendedTools/smbios.c:17-187](), [phnt/include/smbios.h:10-147]()

### Object Manager Viewer
The Object Manager (`objmgr.c`) provides an interactive explorer for the NT object namespace (`\`, `??`). It utilizes directory enumeration (`EtTreeViewEnumDirectoryObjects`) and opens handles via `EtObjectManagerOpenHandle` and `EtObjectManagerOpenRealObject`. Background resolver worker threads (`EtpTargetResolverWorkThreadStart`) asynchronously resolve symbolic links, target paths, and driver object details, communicating results back via `ET_OBJMGR_RESOLVE_DONE` window messages.

Sources: [plugins/ExtendedTools/objmgr.c:22-220]()

### TPM and Firmware Viewers
- **TPM Viewer** (`tpm.h`, `tpm.c`): Interacts with the Trusted Platform Services (TBS) API (`Tbsi_Context_Create`, `TbsGetData`) to inspect TPM capabilities, version, and platform configuration registers (PCRs).
- **Firmware Viewer** (`firmware.c` / `firmware.h`): Manages UEFI/BIOS environment variables and firmware boot entries using native NT firmware APIs.

Sources: [plugins/ExtendedTools/exttools.h:28-51](), [phlib/firmware.c]()

---

## User Interface Integration

### Tabs and Tree Lists
- **Disk Tab** (`disktab.c`): Registers a main tab page via `EtInitializeDiskTab()` displaying file I/O operations keyed by `(ProcessId, FileObject)` with response times and priorities.
- **Firewall Tab** (`fwtab.c`): Registers the firewall tab page displaying WFP drop/allow events with process icons, GeoIP country indicators, and rule descriptions.

Sources: [plugins/ExtendedTools/disktab.c:40-62](), [plugins/ExtendedTools/fwtab.c:80-174]()

### System Information Graphs and Property Pages
ExtendedTools integrates system information graphs for GPU and ETW metrics (`EtGpuSystemInformationInitializing`, `EtEtwSystemInformationInitializing`) and adds dedicated property pages to process dialogs (`gpuprprp.c`, `etwprprp.c`, `frameprp.c`).

Sources: [plugins/ExtendedTools/gpusys.c:46-183](), [plugins/ExtendedTools/etwsys.c:45-156](), [plugins/ExtendedTools/gpuprprp.c:40-247]()

---

# Sources

- [plugins/ExtendedTools/main.c:16-139]()
- [plugins/ExtendedTools/exttools.h:28-562]()
- [plugins/ExtendedTools/etwmon.c:50-150]()
- [plugins/ExtendedTools/etwstat.c:87-140]()
- [plugins/ExtendedTools/etwdisk.c:50-241]()
- [plugins/ExtendedTools/gpumon.c:69-131]()
- [plugins/ExtendedTools/counters.c:13-134]()
- [plugins/ExtendedTools/fwmon.c:50-155]()
- [plugins/ExtendedTools/fwtab.c:80-174]()
- [plugins/ExtendedTools/smbios.c:17-187]()
- [plugins/ExtendedTools/objmgr.c:22-220]()
- [plugins/ExtendedTools/disktab.c:40-62]()
- [plugins/ExtendedTools/framemon.cpp:43-102]()
- [phnt/include/smbios.h:10-147]()

---

# Page: Updater Plugin

# Updater Plugin

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [plugins/Updater/Updater.rc](plugins/Updater/Updater.rc)
- [plugins/Updater/main.c](plugins/Updater/main.c)
- [plugins/Updater/options.c](plugins/Updater/options.c)
- [plugins/Updater/page1.c](plugins/Updater/page1.c)
- [plugins/Updater/page2.c](plugins/Updater/page2.c)
- [plugins/Updater/page3.c](plugins/Updater/page3.c)
- [plugins/Updater/page4.c](plugins/Updater/page4.c)
- [plugins/Updater/page5.c](plugins/Updater/page5.c)
- [plugins/Updater/resource.h](plugins/Updater/resource.h)
- [plugins/Updater/updater.c](plugins/Updater/updater.c)
- [plugins/Updater/updater.h](plugins/Updater/updater.h)
- [plugins/Updater/verify.c](plugins/Updater/verify.c)

</details>



## Purpose and Scope

The Updater Plugin offers a comprehensive auto-update mechanism for System Informer, allowing seamless checking, downloading, verifying, and installing of newer releases. It implements a secure update pipeline leveraging HTTPS with multi-server failover, cryptographic verification with dual-algorithm signatures (ECDSA P-256 and RSA-PSS), and release channel management to control update stability levels.

User interaction is managed via a wizard-style user interface built with Windows TaskDialogs spanning multiple pages that guide through the update check, download progress, and installation steps.

This page provides a detailed technical description of the plugin's architecture, data flow, key functions, cryptographic mechanisms, and user interface components.

**Sources:** `[plugins/Updater/updater.h:1-239]()`, `[plugins/Updater/main.c:1-217]()`

---

## Architecture Overview

The Updater Plugin is designed around an update context (`PH_UPDATER_CONTEXT`) that tracks state through the update lifecycle. The lifecycle transitions through phases handled in separate threads and dialog pages:

- **Update Check Phase:** Queries update servers for JSON metadata including latest version and download information; compares with the current client version.
- **Download Phase:** Downloads the update installer executable via HTTP/2 with progress tracking; stores it in a transient cache location.
- **Verification Phase:** Calculates SHA-256 hash of the downloaded file; verifies a dual-layer digital signature using ECDSA (current keys) and RSA-PSS (next-generation keys).
- **Installation Phase:** Upon successful verification, the installer is launched optionally with elevated privileges.

User interaction occurs through multiple task dialog pages, implementing a wizard-style UI with callbacks responding to navigation, user commands, and status updates.

### High-Level System Flow Diagram

```mermaid
graph TB
    subgraph "Plugin Entry"
        PluginLoad["LoadCallback"]
        MainWindowShowing["MainWindowShowingCallback"]
        MenuItem["MenuItemCallback"]
    end

    subgraph "Updater Context"
        CreateContext["CreateUpdateContext"]
        ContextType["UpdateContextType"]
        ContextDelete["UpdateContextDeleteProcedure"]
    end

    subgraph "Check Phase"
        CheckThread["UpdateCheckThread"]
        Query["QueryUpdateDataWithFailover"]
        ParseJSON["ParseJSONMetadata"]
        CompareVersion["CompareVersion"]
    end

    subgraph "Download Phase"
        DownloadThread["UpdateDownloadThread"]
        HTTP2Connect["PhHttpConnect"]
        ReadChunks["PhHttpReadData"]
        HashCalc["PhUpdateHash"]
        WriteFile["NtWriteFile"]
        ProgressUpdate["UpdateSetProgressState"]
        VerifyHash["VerifyHash"]
        VerifySig["UpdateVerifyCacheFileSignature"]
    end

    subgraph "Install Phase"
        CheckElevation["UpdateCheckDirectoryElevationRequired"]
        ShellExec["UpdateShellExecute"]
        ExitApp["SystemInformer_Destroy"]
    end

    subgraph "User Interface - TaskDialog Pages"
        Page1["ShowCheckForUpdatesDialog"]
        Page2["ShowCheckingForUpdatesDialog"]
        Page3["ShowAvailableDialog"]
        Page4["ShowProgressDialog"]
        Page5["ShowUpdateInstallDialog"]
    end

    PluginLoad --> MainWindowShowing
    PluginLoad --> MenuItem

    MenuItem --> CreateContext
    MainWindowShowing --> CheckThread

    CreateContext --> ContextType
    ContextType --> ContextDelete

    CheckThread --> Query
    Query --> ParseJSON
    ParseJSON --> CompareVersion
    CompareVersion --> Page3

    Page3 --> DownloadThread
    DownloadThread --> HTTP2Connect
    HTTP2Connect --> ReadChunks
    ReadChunks --> HashCalc
    HashCalc --> WriteFile
    WriteFile --> ProgressUpdate
    ProgressUpdate --> ReadChunks
    ReadChunks -->|end| VerifyHash
    VerifyHash --> VerifySig
    VerifySig --> Page5

    Page5 --> CheckElevation
    CheckElevation --> ShellExec
    ShellExec --> ExitApp

    Page1 --> Page2
    Page2 --> Page3
    Page3 --> Page4
    Page4 --> Page5
```

**Sources:** `[plugins/Updater/main.c:30-95]()`, `[plugins/Updater/updater.c:37-100]()`, `[plugins/Updater/updater.h:154-180]()`

---

## Update Context (`PH_UPDATER_CONTEXT`)

The main state structure driving the update operation is `PH_UPDATER_CONTEXT` `[plugins/Updater/updater.h:95-139]()`. It aggregates all process and UI state, file handles, version info, cryptographic parameters, and progress metrics.

### Key Fields

| Field | Description |
|-------|-------------|
| `DialogHandle` | TaskDialog HWND used for visual update interaction `[plugins/Updater/updater.h:97]()` |
| `StartupCheck` | Boolean flag indicating if the update check was automatic at startup `[plugins/Updater/updater.h:106]()` |
| `HaveData` | Indicates whether update metadata is loaded `[plugins/Updater/updater.h:107]()` |
| `Cancel` | Flag for user cancellation of operations `[plugins/Updater/updater.h:108]()` |
| `Cleanup` | If `TRUE`, downloaded setup installer file is deleted when freed `[plugins/Updater/updater.h:109]()` |
| `ElevationRequired` | Indicates if update directory requires admin elevation `[plugins/Updater/updater.h:110]()` |
| `PortableMode` | Running in portable mode or installed `[plugins/Updater/updater.h:113]()` |
| `UpdateStatus` | NTSTATUS code of latest error or status `[plugins/Updater/updater.h:119]()` |
| `CurrentVersion` | Version of running System Informer `[plugins/Updater/updater.h:120]()` |
| `LatestVersion` | Version of latest release available on server `[plugins/Updater/updater.h:121]()` |
| `SetupFileHandle` | Handle to downloaded setup file on disk `[plugins/Updater/updater.h:122]()` |
| `SetupFilePath` | Path string object to downloaded installer in cache `[plugins/Updater/updater.h:123]()` |
| `Channel` | `PH_RELEASE_CHANNEL` enum indicating update channel `[plugins/Updater/updater.h:131]()` |

### Creation and Cleanup

The context is created using `CreateUpdateContext(BOOLEAN StartupCheck)` `[plugins/Updater/updater.c:79-100]()`, which initializes default flags and dynamically creates a custom object type `UpdateContextType` for proper lifecycle management. The custom deletion routine `UpdateContextDeleteProcedure` safely closes open handles and removes cached files if necessary `[plugins/Updater/updater.c:37-71]()`.

```c
PPH_UPDATER_CONTEXT CreateUpdateContext(_In_ BOOLEAN StartupCheck)
{
    PPH_UPDATER_CONTEXT context;

    if (PhBeginInitOnce(&UpdateContextTypeInitOnce))
    {
        UpdateContextType = PhCreateObjectType(L"UpdaterContextObjectType", 0, UpdateContextDeleteProcedure);
        PhEndInitOnce(&UpdateContextTypeInitOnce);
    }

    context = PhCreateObjectZero(sizeof(PH_UPDATER_CONTEXT), UpdateContextType);
    context->StartupCheck = StartupCheck;
    context->Cleanup = TRUE;
    context->WindowDpi = USER_DEFAULT_SCREEN_DPI;
    context->PortableMode = !!SystemInformer_IsPortableMode();
    context->Channel = PhGetBuildReleaseChannel();
    context->CryptoBackend = UpdaterCryptoBackendSymCrypt;

    return context;
}
```

**Sources:** `[plugins/Updater/updater.h:95-139]`, `[plugins/Updater/updater.c:37-100]()`

---

## Update Check Process

The update check involves querying pre-defined update servers for metadata about newer releases that apply to the current release channel. It includes failover across multiple hosts and parsing JSON responses with robust error handling.

### Version Parsing and Comparison

The remote version string from the server is parsed and converted to a 64-bit integer using the macro `[plugins/Updater/updater.h:68-72]()`:

```c
#define MAKE_VERSION_ULONGLONG(major, minor, build, revision) \
    (((ULONGLONG)(major) << 48) | \
    ((ULONGLONG)(minor) << 32) | \
    ((ULONGLONG)(build) << 16) | \
    ((ULONGLONG)(revision) <<  0))
```

This permits efficient numeric comparison of semantic versions.

### Sequence Diagram for Update Check

```mermaid
sequenceDiagram
    participant User as SystemInformer.exe
    participant Thread as UpdateCheckThread
    participant Server as UpdaterHTTPS
    participant UI as CheckingForUpdatesDialog

    User->>Thread: StartUpdateCheckThread
    Thread->>Server: QueryUpdateDataWithFailover
    Server-->>Thread: JSON metadata
    Thread->>Thread: ParseVersion & Compare
    alt Update available
        Thread->>UI: PostMessage PH_SHOWUPDATE
    else Latest version
        Thread->>UI: PostMessage PH_SHOWLATEST
    end
```

**Sources:** `[plugins/Updater/updater.h:68-72]`, `[plugins/Updater/updater.c:155-157]()`

---

## Download and Verification Flow

When an update is accepted for download, the plugin launches `UpdateDownloadThread()` `[plugins/Updater/updater.h:159-162]()` to handle retrieval, progress tracking, and cryptographic verification of the installer file.

### Cryptographic Verification

Two-step verification is performed on the final SHA-256 digest:
1. **Hash Match:** Calculated SHA-256 is compared with server-provided hash string.
2. **Digital Signature Verification:** Using `UpdateVerifyCacheFileSignature()` `[plugins/Updater/updater.h:176-180]()`, signature provided by server is verified against embedded trusted keys for the release channel.

### Thread Diagram for Verification

```mermaid
flowchart TB
    Start["UpdateInstallerDownloadThreadStage1"]
    WinHttp["UpdateDownloadInstallerWithWinHttpStage2"]
    Verify["UpdateVerifyCacheFileSignature"]
    Success["UpdatePostDownloadResult (Success)"]
    Fail["UpdatePostDownloadResult (Error)"]

    Start --> WinHttp --> Verify
    Verify -->|Pass| Success
    Verify -->|Fail| Fail
```

**Sources:** `[plugins/Updater/updater.h:167-180]`, `[plugins/Updater/updater.c:867-1145]()`

---

## Dialog Pages and UI Flow

The user experience is built with Microsoft TaskDialog UI across multiple pages (`page1.c`, `page2.c`, `page3.c`, `page4.c`, `page5.c`), each handling a distinct update stage.

### Page Navigation State Diagram

```mermaid
stateDiagram-v2
    [*] --> CheckPage: ShowCheckForUpdatesDialog
    CheckPage --> CheckingPage: ShowCheckingForUpdatesDialog
    CheckingPage --> AvailablePage: ShowAvailableDialog
    AvailablePage --> ProgressPage: ShowProgressDialog
    ProgressPage --> InstallPage: ShowUpdateInstallDialog
    InstallPage --> [*]: Install / ShellExecute
```

**Sources:** `[plugins/Updater/page1.c:83-170]`, `[plugins/Updater/page2.c:60-107]`, `[plugins/Updater/page3.c:67-118]`, `[plugins/Updater/page4.c:71-120]`, `[plugins/Updater/page5.c:96-153]()`

---

## Installation and Elevation

### Elevation Check

Before launching the installer, the updater verifies if write access to the update directory requires administrative elevation by attempting to create and delete a temporary file `[plugins/Updater/page5.c:44-54]()`.

### Installer Launch

`UpdateShellExecute()` launches the cached setup executable with appropriate command line arguments encapsulating kernel driver state, requesting elevation if required via `PhShellExecuteEx()` `[plugins/Updater/updater.c:141-170]()`.

**Sources:** `[plugins/Updater/page5.c:44-54]`, `[plugins/Updater/updater.c:141-170]()`

---

## Settings and Configuration

The Updater Plugin registers multiple persistent configuration values defined in `updater.h`:
- `SETTING_NAME_AUTO_CHECK` (`PLUGIN_NAME L".PromptStart"`) `[plugins/Updater/updater.h:44]()`
- `SETTING_NAME_LAST_CHECK` (`PLUGIN_NAME L".UpdateCheck"`) `[plugins/Updater/updater.h:45]()`
- `SETTING_NAME_UPDATE_INTERVAL` (`PLUGIN_NAME L".UpdateInterval"`) `[plugins/Updater/updater.h:46]()`
- `SETTING_NAME_UPDATE_MODE` (`PLUGIN_NAME L".UpdateMode"`) `[plugins/Updater/updater.h:47]()`

Options are configured via `OptionsDlgProc()` in `options.c` `[plugins/Updater/options.c:17-128]()`.

**Sources:** `[plugins/Updater/updater.h:43-58]`, `[plugins/Updater/options.c:17-128]()`

---

# Page: ToolStatus Plugin

# ToolStatus Plugin

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [SystemInformer/prpgtok.c](SystemInformer/prpgtok.c)
- [plugins/DotNetTools/DotNetTools.rc](plugins/DotNetTools/DotNetTools.rc)
- [plugins/ExtendedNotifications/ExtendedNotifications.rc](plugins/ExtendedNotifications/ExtendedNotifications.rc)
- [plugins/ExtendedServices/ExtendedServices.rc](plugins/ExtendedServices/ExtendedServices.rc)
- [plugins/NetworkTools/NetworkTools.rc](plugins/NetworkTools/NetworkTools.rc)
- [plugins/NetworkTools/resource.h](plugins/NetworkTools/resource.h)
- [plugins/ToolStatus/CMakeLists.txt](plugins/ToolStatus/CMakeLists.txt)
- [plugins/ToolStatus/ToolStatus.rc](plugins/ToolStatus/ToolStatus.rc)
- [plugins/ToolStatus/ToolStatus.vcxproj.filters](plugins/ToolStatus/ToolStatus.vcxproj.filters)
- [plugins/ToolStatus/customizesb.c](plugins/ToolStatus/customizesb.c)
- [plugins/ToolStatus/customizetb.c](plugins/ToolStatus/customizetb.c)
- [plugins/ToolStatus/find.c](plugins/ToolStatus/find.c)
- [plugins/ToolStatus/graph.c](plugins/ToolStatus/graph.c)
- [plugins/ToolStatus/main.c](plugins/ToolStatus/main.c)
- [plugins/ToolStatus/menubar.c](plugins/ToolStatus/menubar.c)
- [plugins/ToolStatus/options.c](plugins/ToolStatus/options.c)
- [plugins/ToolStatus/plugin.c](plugins/ToolStatus/plugin.c)
- [plugins/ToolStatus/resource.h](plugins/ToolStatus/resource.h)
- [plugins/ToolStatus/statusbar.c](plugins/ToolStatus/statusbar.c)
- [plugins/ToolStatus/taskbar.c](plugins/ToolStatus/taskbar.c)
- [plugins/ToolStatus/toolbar.c](plugins/ToolStatus/toolbar.c)
- [plugins/ToolStatus/toolbarsup.c](plugins/ToolStatus/toolbarsup.c)
- [plugins/ToolStatus/toolstatus.h](plugins/ToolStatus/toolstatus.h)
- [plugins/UserNotes/UserNotes.rc](plugins/UserNotes/UserNotes.rc)

</details>



## Purpose and Scope

The **ToolStatus Plugin** extends System Informer's main window by adding a customizable toolbar, a status bar with extensive system statistics, an integrated search box for filtering tree views, embedded system performance graphs, and taskbar progress/status integration. This plugin significantly enhances the UI by providing quick access to actions, real-time system info display, and seamless interaction across process, service, and network tabs.

This page documents the implementation details of these UI extensions, their data flows, and key functions and classes, including the plugin interface exposed for integration by other plugins.

Sources: [plugins/ToolStatus/main.c:1-54](), [plugins/ToolStatus/toolstatus.h:1-40]()

---

## Architecture Overview

The ToolStatus plugin hooks into System Informer's main window lifecycle and various callback points to insert and manage its UI components. It registers multiple callbacks to respond to window messages, process updates, tab navigation, and layout changes.

```mermaid
graph TB
    subgraph "System Informer Core"
        MAINWND["MainWindow<br/>PhMainWndProc"]
        PROVIDERS["Data Providers<br/>(Process/Service/Network)"]
        LAYOUTMGR["Layout Manager<br/>PhMainWndProc WM_SIZE"]
        TABNAV["Tab Navigation<br/>PhMainTabPageSelected"]
    end
    
    subgraph "ToolStatus Plugin - plugins/ToolStatus/main.c"
        PLUGINMAIN["PluginMain<br/>Entry Point"]
        CALLBACKS["Callback Registrations"]
        MAINWNDPROC["MainWindowCallbackProc"]
        PROCUPDATE["ProcessesUpdatedCallback"]
        TABUPDATE["TabPageCallback"]
        LAYOUTPAD["LayoutPaddingCallback"]
    end
    
    subgraph "UI Components"
        REBAR["RebarHandle<br/>Rebar control container"]
        TOOLBAR["ToolBarHandle<br/>Toolbar window"]
        SEARCHBOX["SearchboxHandle<br/>Edit control for search"]
        STATUSBAR["StatusBarHandle<br/>Status bar window"]
        GRAPHS["Graph windows<br/>Embedded performance graphs"]
    end

    PLUGINMAIN -->|Register callbacks| CALLBACKS
    CALLBACKS --> MAINWNDPROC
    CALLBACKS --> PROCUPDATE
    CALLBACKS --> TABUPDATE
    CALLBACKS --> LAYOUTPAD
    
    MAINWNDPROC -->|Subclass MainWindow| MAINWND
    PROCUPDATE -->|Update stats and graphs| PROVIDERS
    
    LAYOUTPAD -->|Adjust client padding| LAYOUTMGR
    
    MAINWND -->|Creates and manages| REBAR
    REBAR --> TOOLBAR
    REBAR --> SEARCHBOX
    REBAR --> GRAPHS
    
    MAINWND --> STATUSBAR
```

Sources: [plugins/ToolStatus/main.c:57-68](), [plugins/ToolStatus/main.c:93-112](), [plugins/ToolStatus/main.c:265-301](), [plugins/ToolStatus/main.c:304-413](), [plugins/ToolStatus/main.c:720-1156]()

---

## Configuration System

The plugin uses a bitfield configuration structure stored persistently via System Informer's settings framework to store plugin state, enable/disable UI components, and manage UI preferences.

### Configuration Data Structure

The configuration flags are packed in the `TOOLSTATUS_CONFIG` union:

```mermaid
graph LR
    cfg["TOOLSTATUS_CONFIG Bitfield<br/>Flags (ULONG)"]
    cfg -->|bit 0| ToolBarEnabled
    cfg -->|bit 1| SearchBoxEnabled
    cfg -->|bit 2| StatusBarEnabled
    cfg -->|bit 3| ToolBarLocked
    cfg -->|bit 4| ResolveGhostWindows
    cfg -->|bit 5| ModernIcons
    cfg -->|bit 6| AutoHideMenu
    cfg -->|bit 11| SearchAutoFocus
    cfg -->|bit 12| ToolBarLargeIcons
```

These flags are exposed via the global variable `ToolStatusConfig` and reflect user preferences loaded at plugin startup:
- `ToolBarEnabled`: Enables the toolbar display
- `SearchBoxEnabled`: Enables the search box UI
- `StatusBarEnabled`: Enables the status bar display
- `ToolBarLocked`: Locks the toolbar band layout (prevents drag/move)
- `ResolveGhostWindows`: Attempts to resolve ghost window ownership
- `ModernIcons`: Enables modern icon rendering styles
- `AutoHideMenu`: Enables automatic hiding of main menu bar
- `SearchAutoFocus`: Auto-focuses search box on tab switch
- `ToolBarLargeIcons`: Uses large toolbar icon size

### Settings Persistence

The plugin persistently stores and loads settings under keys:

| Setting Name                          | Purpose                                      | Functions handling persistence               |
|-------------------------------------|----------------------------------------------|----------------------------------------------|
| `ToolStatus.Config`                  | Stores bit flags in `TOOLSTATUS_CONFIG`       | `PhSetIntegerSetting` / `PhGetIntegerSetting`  |
| `ToolStatus.RebarConfig`             | Contains rebar layout serialization           | `ReBarSaveLayoutSettings` / `ReBarLoadLayoutSettings` |
| `ToolStatus.ToolbarButtonConfig`     | Toolbar buttons order and properties           | `ToolbarSaveButtonSettings` / `ToolbarLoadButtonSettings` |
| `ToolStatus.StatusbarConfig`          | Status bar panels info                          | `StatusBarSaveSettings` / `StatusBarLoadSettings`     |
| `ToolStatus.ToolbarGraphConfig`       | Graph enabled/disabled flags                     | `ToolbarGraphSaveSettings` / `ToolbarGraphLoadSettings` |

Sources: [plugins/ToolStatus/toolstatus.h:120-140](), [plugins/ToolStatus/statusbar.c:113-142](), [plugins/ToolStatus/graph.c:73-110]()

---

## Toolbar Component

The toolbar is a core UI element providing quick action buttons integrated into a rebar control. It supports DPI scaling, custom icon size options, and multiple display styles for button labels.

### Toolbar Buttons Definition

The toolbar buttons are defined statically as an array of `TBBUTTON` structs (`ToolbarButtons`) with default initial buttons:
- Refresh (`PHAPP_ID_VIEW_REFRESH`)
- Options dialog (`PHAPP_ID_HACKER_OPTIONS`)
- Find handles or DLLs (`PHAPP_ID_HACKER_FINDHANDLESORDLLS`)
- System information (`PHAPP_ID_VIEW_SYSTEMINFORMATION`)
- Window finder (custom IDs `TIDC_FINDWINDOW` and others)
- Show details for all processes (`PHAPP_ID_HACKER_SHOWDETAILSFORALLPROCESSES`)

```mermaid
graph TB
    subgraph "ToolbarButtons (plugins/ToolStatus/toolbar.c:19-36)"
        BTN1["PHAPP_ID_VIEW_REFRESH"]
        BTN2["PHAPP_ID_HACKER_OPTIONS"]
        BTN3["PHAPP_ID_HACKER_FINDHANDLESORDLLS"]
        BTN4["PHAPP_ID_VIEW_SYSTEMINFORMATION"]
        SEP1["Separators"]
        BTN5["TIDC_FINDWINDOW"]
        BTN6["TIDC_FINDWINDOWTHREAD"]
        BTN7["TIDC_FINDWINDOWKILL"]
        SEP2["Separators"]
        BTN8["PHAPP_ID_HACKER_SHOWDETAILSFORALLPROCESSES"]
        BTN9["PHAPP_ID_VIEW_ALWAYSONTOP"]
        BTN10["TIDC_POWERMENUDROPDOWN"]
    end
    
    subgraph "Toolbar DisplayStyle (toolstatus.h:68-73)"
        DS1["Image only"]
        DS2["Selective text"]
        DS3["All text"]
    end
    
    BTN1 -.->|Has text| DS2
    BTN2 -.->|Has text| DS2
    
    ToolbarButtons --- DS2
```

### Image and Font Management
- Toolbar icons are managed with an image list `ToolBarImageList` whose size adapts to DPI and the `ToolBarLargeIcons` flag [plugins/ToolStatus/toolbar.c:114-148]().
- Icon sizes are chosen via system metrics: `SM_CXICON` for large, `SM_CXSMICON` for small icons [plugins/ToolStatus/toolbar.c:122-131]().
- Font for the toolbar uses `SystemInformer_GetFont()` ensuring visual consistency [plugins/ToolStatus/toolbar.c:102-107]().

### Toolbar Customization Dialog
- The customization dialog (`customizetb.c`) allows end-users to add, remove, and rearrange toolbar buttons [plugins/ToolStatus/customizetb.c:53-216]().
- Functions such as `CustomizeInsertToolbarButton`, `CustomizeAddToolbarItem`, and `CustomizeRemoveToolbarItem` manipulate buttons in the toolbar and synchronized dialog lists [plugins/ToolStatus/customizetb.c:53-170]().

Sources: [plugins/ToolStatus/toolbar.c:19-70](), [plugins/ToolStatus/customizetb.c:29-247](), [plugins/ToolStatus/toolstatus.h:68-85]()

---

## Rebar Control Management

The rebar control container manages multiple bands for the toolbar, search box, and embedded system graphs [plugins/ToolStatus/toolbar.c:79-97]().

### Band Management Functions
- Band insertion, removal, and movement are handled via `RebarBandInsert`, `RebarBandRemove`, `RebarBandMove`, and `RebarBandToIndex`.
- Toolbar lock state (`ToolStatusConfig.ToolBarLocked`) applies or removes `RBBS_NOGRIPPER` style on toolbar bands, preventing user layout changes.

Sources: [plugins/ToolStatus/toolbarsup.c:14-76](), [plugins/ToolStatus/main.c:165-246]()

---

## Status Bar Component

The status bar displays real-time system and process statistics across customizable panels [plugins/ToolStatus/statusbar.c:17-41]().

### Panel Configuration
- A fixed array `StatusBarItems` defines default and optional status bar panels identified by command IDs [plugins/ToolStatus/statusbar.c:20-41]().
- Default panels include CPU usage, physical memory, and free memory [plugins/ToolStatus/statusbar.c:22-25]().

### Status Bar Updates
- `StatusBarUpdate` queries statistics from the global `SystemStatistics` struct and formats text strings for each panel [plugins/ToolStatus/statusbar.c:233-256]().
- Updates occur on process provider notifications with `ProcessesUpdatedCallback` [plugins/ToolStatus/main.c:86-88]().

### Customization Dialog
- Customization dialog (`customizesb.c`) allows adding, removing, and reordering status bar items [plugins/ToolStatus/customizesb.c:48-161]().

Sources: [plugins/ToolStatus/statusbar.c:20-196](), [plugins/ToolStatus/customizesb.c:15-161]()

---

## Search Box Component

A search box integrated into the toolbar area enables real-time filtering of process, service, and network tree views [plugins/ToolStatus/filter.c:24-589]().

### Architecture and Workflow
- Implemented as a standard edit control (`WC_EDIT`) embedded as a band inside the rebar [plugins/ToolStatus/toolstatus.h:92-97]().
- Filter callbacks are registered with each tree view to hide/show nodes based on the current search [plugins/ToolStatus/main.c:50-52]().

### Filter Callbacks and Matching
- **ProcessTreeFilterCallback**: Matches search text against process properties [plugins/ToolStatus/filter.c:24-300]().
- **ServiceTreeFilterCallback**: Matches against service attributes [plugins/ToolStatus/filter.c:301-450]().
- **NetworkTreeFilterCallback**: Matches network entries [plugins/ToolStatus/filter.c:451-589]().

Sources: [plugins/ToolStatus/main.c:627-668](), [plugins/ToolStatus/filter.c:24-589]()

---

## Graph Integration

The plugin embeds live system performance graphs (CPU, memory, I/O) into the toolbar area via the rebar bands [plugins/ToolStatus/graph.c:112-157]().

### Graph Registration and Management
- Graphs represented by `PH_TOOLBAR_GRAPH` structures containing plugin reference, graph ID, text label, flags, window handle, callback function, and drawing state [plugins/ToolStatus/graph.c:196-221]().
- Built-in graphs include CPU usage history, physical memory history, commit charge history, and I/O history [plugins/ToolStatus/graph.c:122-156]().

Sources: [plugins/ToolStatus/graph.c:112-242](), [plugins/ToolStatus/main.c:121-262]()

---

## Plugin Interface

The ToolStatus plugin exposes a `TOOLSTATUS_INTERFACE` structure to allow other plugins to integrate with its UI features [plugins/ToolStatus/plugin.c:16-127]().

```mermaid
graph LR
    TOOLSTATUS_IF["TOOLSTATUS_INTERFACE (plugin.c)"]
    REGISTER_GRAPH["RegisterToolbarGraph"]
    GRAPH_LIST["PhpToolbarGraphList, PhpToolbarGraphHashtable"]
    CALLBACKS["Graph callbacks (graph.c)"]
    PLUGIN_GRAPH["Plugin registered graphs"]

    TOOLSTATUS_IF --> REGISTER_GRAPH
    REGISTER_GRAPH --> GRAPH_LIST
    GRAPH_LIST --> CALLBACKS
    PLUGIN_GRAPH --> REGISTER_GRAPH
```

Sources: [plugins/ToolStatus/plugin.c:16-127](), [plugins/ToolStatus/graph.c:171-196]()

---

## Taskbar Integration

The Taskbar integration overlays dynamic icons on System Informer's taskbar button, providing quick at-a-glance system metric views [plugins/ToolStatus/taskbar.c:9-124]().

### Supported Icons
- `TASKBAR_ICON_NONE` [plugins/ToolStatus/taskbar.c:14]()
- `TASKBAR_ICON_CPU_USAGE` [plugins/ToolStatus/taskbar.c:112]()
- `TASKBAR_ICON_CPU_HISTORY` [plugins/ToolStatus/taskbar.c:100]()
- `TASKBAR_ICON_IO_HISTORY` [plugins/ToolStatus/taskbar.c:103]()
- `TASKBAR_ICON_COMMIT_HISTORY` [plugins/ToolStatus/taskbar.c:106]()
- `TASKBAR_ICON_PHYSICAL_HISTORY` [plugins/ToolStatus/taskbar.c:109]()

Sources: [plugins/ToolStatus/taskbar.c:9-151](), [plugins/ToolStatus/options.c:15-23]()

---

# Natural Language to Code Entity Mapping

```mermaid
graph TB
    NL_Toolbar["Toolbar UI"] -->|Implemented by| ToolbarC["plugins/ToolStatus/toolbar.c"]
    NL_Rebar["Rebar Control"] -->|Managed by| ToolStatusH["plugins/ToolStatus/toolstatus.h"]
    NL_StatusBar["Status Bar UI"] -->|Implemented by| StatusBarC["plugins/ToolStatus/statusbar.c"]
    NL_SearchBox["Search Box UI"] -->|Managed via| MainC["plugins/ToolStatus/main.c"]
    NL_Graphs["Performance Graphs"] -->|Implemented by| GraphC["plugins/ToolStatus/graph.c"]
    NL_Taskbar["Taskbar Progress & Icon"] -->|Implemented by| TaskbarC["plugins/ToolStatus/taskbar.c"]
    NL_CustomizeDialog["Toolbar Customization Dialog"] -->|Implemented by| CustomizeTbC["plugins/ToolStatus/customizetb.c"]
    NL_PluginInterface["Plugin Interface"] -->|Implemented by| PluginC["plugins/ToolStatus/plugin.c"]
    
    MainC -. Calls .-> ToolbarC
    MainC -. Calls .-> StatusBarC
    MainC -. Calls .-> GraphC
    MainC -. Calls .-> TaskbarC
    PluginC -. exposes interface .-> OtherPlugins

    ToolbarC -. interacts .-> CustomizeTbC
    GraphC -. registers graphs .-> PluginC
```

Sources: [plugins/ToolStatus/toolbar.c:1-50](), [plugins/ToolStatus/toolstatus.h:1-50](), [plugins/ToolStatus/statusbar.c:1-40](), [plugins/ToolStatus/main.c:1-60]()

---

# Code to UI Feature Mapping

```mermaid
graph LR
    ToolbarButtons["TBBUTTON ToolbarButtons (toolbar.c)"] --> ToolbarWindow["Toolbar Window (ToolbarHandle)"]
    ToolbarWindow --> RebarBand["Rebar Band (REBAR_BAND_ID_TOOLBAR)"]
    RebarBand --> MainWindow["Main Window (MainWindowHandle)"]

    StatusBarItems["ULONG StatusBarItems[] (statusbar.c)"] --> StatusBarWindow["Status Bar Window (StatusBarHandle)"]
    StatusBarWindow --> MainWindow

    SearchboxWindow["SearchboxHandle (main.c)"] --> PhSearchControl["PhCreateSearchControl"]
    PhSearchControl --> FilterCallbacks["Filter Callbacks (filter.c)"]
    FilterCallbacks --> TreeViews["Process/Service/Network Tree Views"]

    GraphList["PhpToolbarGraphList (graph.c)"] --> GraphWindows["Graph Windows (PH_GRAPH_CLASSNAME)"]
    GraphWindows --> RebarBandGraph["Rebar Bands for Graphs"]
    RebarBandGraph --> RebarControl["RebarHandle"]

    TaskbarListClass["ITaskbarList3 Interface (taskbar.c)"] --> OverlayIcon["Overlay Icon on Taskbar Button"]
    OverlayIcon --> TaskbarUpdateThread["TaskbarIconUpdateThread"]

    CustomizeDialog["Customize Toolbar Dialog (customizetb.c)"] --> ToolbarButtons
```

Sources: [plugins/ToolStatus/toolbar.c:19-36](), [plugins/ToolStatus/statusbar.c:20-41](), [plugins/ToolStatus/graph.c:15-16](), [plugins/ToolStatus/taskbar.c:18-21]()

---

# Page: ExtendedNotifications Plugin

# ExtendedNotifications Plugin

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [plugins/DotNetTools/DotNetTools.vcxproj](plugins/DotNetTools/DotNetTools.vcxproj)
- [plugins/ExtendedNotifications/ExtendedNotifications.vcxproj](plugins/ExtendedNotifications/ExtendedNotifications.vcxproj)
- [plugins/ExtendedNotifications/ExtendedNotifications.vcxproj.filters](plugins/ExtendedNotifications/ExtendedNotifications.vcxproj.filters)
- [plugins/ExtendedServices/ExtendedServices.vcxproj](plugins/ExtendedServices/ExtendedServices.vcxproj)
- [plugins/ExtendedServices/ExtendedServices.vcxproj.filters](plugins/ExtendedServices/ExtendedServices.vcxproj.filters)
- [plugins/ExtendedServices/extsrv.h](plugins/ExtendedServices/extsrv.h)
- [plugins/ExtendedServices/main.c](plugins/ExtendedServices/main.c)
- [plugins/ExtendedServices/resource.h](plugins/ExtendedServices/resource.h)
- [plugins/ExtendedServices/svcpkg.c](plugins/ExtendedServices/svcpkg.c)
- [plugins/ExtendedServices/svcpnp.c](plugins/ExtendedServices/svcpnp.c)
- [plugins/HardwareDevices/HardwareDevices.vcxproj](plugins/HardwareDevices/HardwareDevices.vcxproj)
- [plugins/NetworkTools/NetworkTools.vcxproj](plugins/NetworkTools/NetworkTools.vcxproj)
- [plugins/NetworkTools/NetworkTools.vcxproj.filters](plugins/NetworkTools/NetworkTools.vcxproj.filters)
- [plugins/OnlineChecks/OnlineChecks.vcxproj](plugins/OnlineChecks/OnlineChecks.vcxproj)
- [plugins/ToolStatus/ToolStatus.vcxproj](plugins/ToolStatus/ToolStatus.vcxproj)
- [plugins/Updater/Updater.vcxproj](plugins/Updater/Updater.vcxproj)
- [plugins/Updater/Updater.vcxproj.filters](plugins/Updater/Updater.vcxproj.filters)
- [plugins/UserNotes/UserNotes.vcxproj](plugins/UserNotes/UserNotes.vcxproj)
- [plugins/WindowExplorer/WindowExplorer.vcxproj](plugins/WindowExplorer/WindowExplorer.vcxproj)
- [plugins/WindowExplorer/WindowExplorer.vcxproj.filters](plugins/WindowExplorer/WindowExplorer.vcxproj.filters)

</details>



The **ExtendedNotifications** plugin extends the System Informer application by providing enhanced control over notification events and logging capabilities. It enables users to filter notifications related to processes, services, and devices using wildcard pattern filters with include or exclude semantics. The plugin also supports logging filtered notification events to a file for audit or analysis.

This page documents the plugin’s implementation details including notification filtering logic, event logging to file, filter list management, and the configuration options dialog.

---

## Architecture Overview

The plugin integrates into System Informer's notification and logging systems by registering callbacks that intercept notification events and logged events. Internally, it manages three main filter lists—one each for process, service, and device notifications—which contain include/exclude wildcard patterns. These filter lists are loaded from and saved to plugin settings using a compact string encoding. The plugin also handles the creation of four tabbed option dialogs for editing filters and configuring logging.

```mermaid
graph TB
    subgraph "System Informer Core"
        NOTIFYSYS["Notification System<br/>GeneralCallbackNotifyEvent"]
        LOGSYS["Logging System<br/>GeneralCallbackLoggedEvent"]
    end
    
    subgraph "ExtendedNotifications Plugin"
        PLUGINENTRY["Plugin Entry<br/>DllMain<br/>plugins/ExtendedNotifications/main.c:76-138"]
        
        subgraph "Callback Registration"
            NOTIFYCB["NotifyEventCallback<br/>plugins/ExtendedNotifications/main.c:395-447"]
            LOGCB["LoggedCallback<br/>plugins/ExtendedNotifications/filelog.c:67-111"]
        end
        
        subgraph "Filter System"
            PROCFILTER["ProcessFilterList<br/>PH_LIST<br/>plugins/ExtendedNotifications/main.c:72"]
            SVCFILTER["ServiceFilterList<br/>PH_LIST<br/>plugins/ExtendedNotifications/main.c:73"]
            DEVFILTER["DeviceFilterList<br/>PH_LIST<br/>plugins/ExtendedNotifications/main.c:74"]
            MATCHFILTER["MatchFilterList function<br/>plugins/ExtendedNotifications/main.c:360-393"]
        end
        
        subgraph "Filter Management"
            LOADFILTER["LoadFilterList<br/>plugins/ExtendedNotifications/main.c:181-246"]
            SAVEFILTER["SaveFilterList<br/>plugins/ExtendedNotifications/main.c:248-291"]
        end
        
        subgraph "File Logging"
            LOGINIT["FileLogInitialization<br/>plugins/ExtendedNotifications/filelog.c:26-65"]
            LOGSTREAM["LogFileStream<br/>PPH_FILE_STREAM"]
        end
        
        subgraph "User Interface"
            OPTIONSCB["ShowOptionsCallback<br/>plugins/ExtendedNotifications/main.c:322-358"]
            PROCDLG["ProcessesDlgProc<br/>plugins/ExtendedNotifications/main.c:731-804"]
            SVCDLG["ServicesDlgProc<br/>plugins/ExtendedNotifications/main.c:806-879"]
            DEVDLG["DevicesDlgProc<br/>plugins/ExtendedNotifications/main.c:881-954"]
            LOGDLG["LoggingDlgProc<br/>plugins/ExtendedNotifications/main.c:956-1036"]
        end
    end
    
    subgraph "Settings Storage"
        SETTINGS["PhSettings Keys<br/>SETTING_NAME_PROCESS_LIST<br/>SETTING_NAME_SERVICE_LIST<br/>SETTING_NAME_DEVICE_LIST<br/>SETTING_NAME_LOG_FILENAME"]
    end
    
    PLUGINENTRY -->|"PhRegisterCallback"| NOTIFYCB
    PLUGINENTRY -->|"Initialization"| LOGINIT
    PLUGINENTRY -->|"PhRegisterCallback"| OPTIONSCB
    
    NOTIFYSYS -->|"Event Notification"| NOTIFYCB
    NOTIFYCB -->|"Query Filters"| MATCHFILTER
    MATCHFILTER -->|"Check Pattern"| PROCFILTER
    MATCHFILTER -->|"Check Pattern"| SVCFILTER
    MATCHFILTER -->|"Check Pattern"| DEVFILTER
    
    LOGINIT -->|"PhRegisterCallback"| LOGCB
    LOGSYS -->|"Log Entry"| LOGCB
    LOGCB -->|"Write to File"| LOGSTREAM
    
    LOADFILTER -->|"Populate"| PROCFILTER
    LOADFILTER -->|"Populate"| SVCFILTER
    LOADFILTER -->|"Populate"| DEVFILTER
    
    SAVEFILTER -->|"Serialize"| PROCFILTER
    SAVEFILTER -->|"Serialize"| SVCFILTER
    SAVEFILTER -->|"Serialize"| DEVFILTER
    
    OPTIONSCB -->|"Create Dialog"| PROCDLG
    OPTIONSCB -->|"Create Dialog"| SVCDLG
    OPTIONSCB -->|"Create Dialog"| DEVDLG
    OPTIONSCB -->|"Create Dialog"| LOGDLG
    
    PROCDLG -.->|"Edit"| PROCFILTER
    SVCDLG -.->|"Edit"| SVCFILTER
    DEVDLG -.->|"Edit"| DEVFILTER
    
    LOADFILTER -->|"Read"| SETTINGS
    SAVEFILTER -->|"Write"| SETTINGS
    LOGINIT -->|"Read"| SETTINGS
    LOGDLG -->|"Write"| SETTINGS
```

*Figure: ExtendedNotifications plugin components and their data flow*

Sources: [plugins/ExtendedNotifications/main.c:1-1036](), [plugins/ExtendedNotifications/filelog.c:1-111]()

---

## Filter System

### FILTER_ENTRY Structure and Lists

The core filtering mechanism relies on three `PH_LIST`-based filter lists, each containing `FILTER_ENTRY` structures:

```mermaid
graph LR
    subgraph "FILTER_ENTRY Structure"
        ENTRY["FILTER_ENTRY"]
        TYPE["Type: FILTER_TYPE enum<br/>(FilterInclude or FilterExclude)"]
        FILTER["Filter: PPH_STRING - wildcard pattern"]
    end
    
    ENTRY --> TYPE
    ENTRY --> FILTER
    
    subgraph "Filter Lists"
        PROCLIST["ProcessFilterList<br/>PH_LIST<br/>plugins/ExtendedNotifications/main.c:72"]
        SVCLIST["ServiceFilterList<br/>PH_LIST<br/>plugins/ExtendedNotifications/main.c:73"]
        DEVLIST["DeviceFilterList<br/>PH_LIST<br/>plugins/ExtendedNotifications/main.c:74"]
    end
    
    PROCLIST --> ENTRY
    SVCLIST --> ENTRY
    DEVLIST --> ENTRY
```

- `FILTER_TYPE` defines if the entry includes or excludes matching notifications.
- Filters use wildcards where `*` matches any sequence of characters and `?` matches a single character.

Sources: [plugins/ExtendedNotifications/main.c:72-74]()

---

### Filter Matching Logic (`MatchFilterList`)

The function `MatchFilterList` tests if a given input string matches any filter in a provided filter list. The matching rules incorporate special handling for file path-like filters (containing backslash).

Flow summary:

```mermaid
flowchart TD
    Start["MatchFilterList(string, filterList)"]
    CheckBackslash["Does string contain backslash '\\'?"]
    ForEachEntry["Iterate each filter entry in list"]
    SkipEntry["Skip entry if filter is file pattern but string isn't"]
    WildcardAll["Is filter pattern '*'?"]
    MatchPattern["Perform PhMatchWildcards case-insensitive"]
    ReturnTrue["Return TRUE - matched"]
    ReturnFalse["Return FALSE - no match in list"]
    
    Start --> CheckBackslash
    CheckBackslash --> ForEachEntry
    ForEachEntry --> SkipEntry
    SkipEntry -->|skip| ForEachEntry
    SkipEntry -->|no skip| WildcardAll
    WildcardAll -->|yes| ReturnTrue
    WildcardAll -->|no| MatchPattern
    MatchPattern -->|match| ReturnTrue
    MatchPattern -->|no match| ForEachEntry
    ForEachEntry -->|end| ReturnFalse
```

Key points:

- Filters with backslash are treated as file path patterns and only match strings with backslash.
- A filter of `"*"` matches everything.
- Matching is case-insensitive and uses System Informer's wildcard matching utility.

Sources: [plugins/ExtendedNotifications/main.c:360-393]()

---

## Notification Filtering

### Supported Notification Events

The plugin filters notifications for a defined set of event types for processes, services, and devices:

| Event Type                   | Description             | Field Matched                    |
|------------------------------|------------------------|---------------------------------|
| `PH_NOTIFY_PROCESS_CREATE`   | Process created         | Image file path and process name|
| `PH_NOTIFY_PROCESS_DELETE`   | Process terminated      | Image file path and process name|
| `PH_NOTIFY_SERVICE_CREATE`   | Service created         | Service name                    |
| `PH_NOTIFY_SERVICE_DELETE`   | Service deleted         | Service name                    |
| `PH_NOTIFY_SERVICE_START`    | Service started         | Service name                    |
| `PH_NOTIFY_SERVICE_STOP`     | Service stopped         | Service name                    |
| `PH_NOTIFY_SERVICE_MODIFIED` | Service modified        | Service name                    |
| `PH_NOTIFY_DEVICE_ARRIVED`   | Device connected        | Device name property            |
| `PH_NOTIFY_DEVICE_REMOVED`   | Device disconnected     | Device name property            |

Sources: [plugins/ExtendedNotifications/main.c:409-443]()

---

### Notification Callback and Filtering Flow

The `NotifyEventCallback` fires whenever a notification event occurs. It determines if the notification should be suppressed by consulting the corresponding filter list.

```mermaid
flowchart TD
    NotifyCalled["NotifyEventCallback(event)"]
    EventTypeCheck["Determine event type"]
    ProcessCheck["If process event, match ProcessFilterList"]
    ServiceCheck["If service event, match ServiceFilterList"]
    DeviceCheck["If device event, match DeviceFilterList"]
    
    ProcessMatch1["Match process image path with filters"]
    ProcessMatch2["If no match, try process name"]
    
    ServiceMatch["Match service name with filters"]
    DeviceMatch["Match device name property with filters"]
    
    CheckResult["If FilterType == FilterExclude"]
    Suppress["Set event.Handled=TRUE to suppress"]
    Allow["Allow notification (keep Handled=FALSE)"]
    
    NotifyCalled --> EventTypeCheck
    EventTypeCheck -->|process| ProcessCheck
    EventTypeCheck -->|service| ServiceCheck
    EventTypeCheck -->|device| DeviceCheck
    
    ProcessCheck --> ProcessMatch1 --> ProcessMatch2 --> CheckResult
    ServiceCheck --> ServiceMatch --> CheckResult
    DeviceCheck --> DeviceMatch --> CheckResult
    
    CheckResult -->|exclude| Suppress
    CheckResult -->|include/no match| Allow
```

When `Handled` is set `TRUE`, System Informer skips displaying the notification.

Sources: [plugins/ExtendedNotifications/main.c:395-447]()

---

## Filter List Serialization Format

The plugin saves filters as concise escape-coded strings in settings values. The format uses backslash prefixes to distinguish include/exclude entries and encodes backslashes literally.

| Escape Sequence | Meaning                      |
|-----------------|------------------------------|
| `\i`            | Start include filter entry   |
| `\e`            | Start exclude filter entry   |
| `\\`            | Literal backslash character  |

Example serialized string:

```
\i*chrome*\e*svchost*\i*explorer*
```

This represents an include filter for all matching `*chrome*`, an exclude for `*svchost*`, and an include for `*explorer*`.

Sources: [plugins/ExtendedNotifications/main.c:181-291]()

---

### Loading Filter Lists (`LoadFilterList`)

The function `LoadFilterList` parses a serialized string and rebuilds the list of `FILTER_ENTRY` structs in-memory.

```mermaid
flowchart TD
    Start["LoadFilterList(input string)"]
    InitBuilder["Initialize string builder, state, filter type"]
    Loop["Loop through input chars"]
    BackslashFound["Found '\\' escape character?"]
    ConsumeNextChar["Consume next character"]
    CheckChar["Check next char is 'i' (include) or 'e' (exclude)"]
    SwitchEntry["If yes, finalize prev filter entry and start new"]
    AppendEscape["If no, append escaped char (e.g., '\\')"]
    AppendChar["Append normal char to current filter string"]
    EndLoop["End of string reached"]
    AddFinalEntry["Add final filter entry to list"]
    Cleanup["Cleanup string builder and return"]
    
    Start --> InitBuilder --> Loop
    Loop --> BackslashFound
    BackslashFound -->|yes| ConsumeNextChar
    BackslashFound -->|no| AppendChar --> Loop
    ConsumeNextChar --> CheckChar
    CheckChar -->|yes| SwitchEntry --> Loop
    CheckChar -->|no| AppendEscape --> Loop
    Loop -->|end| EndLoop --> AddFinalEntry --> Cleanup
```

Processing details:

- Upon encountering `\i` or `\e`, the current filter entry is completed and appended to the list, then a new entry is started.
- `\\` sequences append a literal backslash.
- Other characters appended to the current filter pattern.

Sources: [plugins/ExtendedNotifications/main.c:181-246]()

---

### Saving Filter Lists (`SaveFilterList`)

The function `SaveFilterList` serializes a list of `FILTER_ENTRY` structs back into the escape-coded string format.

Process:

1. Iterate all entries.
2. Prefix with `\i` for includes or `\e` for excludes.
3. Append the wildcard pattern, escaping backslashes as `\\`.
4. Concatenate all into a single string to store in settings.

This approach efficiently encodes mixed include/exclude filters and arbitrary wildcard strings.

Sources: [plugins/ExtendedNotifications/main.c:248-291]()

---

## Event Logging to File

### Initialization

Upon plugin startup, the log file is initialized by reading the configured log filename setting from registry.

```mermaid
flowchart TD
    InitCalled["FileLogInitialization()"]
    GetFilename["Read log filename setting"]
    CheckEmpty["Is filename empty?"]
    ExpandEnv["Expand environment variables in path"]
    RelativePath["Is path relative (not absolute)?"]
    MakeAbsolute["Make absolute path relative to application directory"]
    CreateStream["Create or open file stream with append mode and share-read"]
    CheckStream["Did file open succeed?"]
    RegisterCallback["Register LoggedCallback"]
    LoggingReady["Logging enabled with open stream"]
    LoggingDisabled["Disable logging (no file or failure)"]
    
    InitCalled --> GetFilename --> CheckEmpty
    CheckEmpty -->|No| ExpandEnv --> RelativePath
    CheckEmpty -->|Yes| LoggingDisabled
    RelativePath -->|Yes| MakeAbsolute --> CreateStream
    RelativePath -->|No| CreateStream
    CreateStream --> CheckStream
    CheckStream -->|Success| RegisterCallback --> LoggingReady
    CheckStream -->|Failed| LoggingDisabled
```

- Log file opened with `FILE_SHARE_READ` to allow viewing by external apps concurrently.
- Opened with append mode `PH_FILE_STREAM_APPEND` to ensure new entries append at the end.

Sources: [plugins/ExtendedNotifications/filelog.c:26-65]()

---

### Log Callback Entry Formatting

The `LoggedCallback` is called on logged events and appends formatted entries to the log file.

Handling:

- Retrieves current date/time string formatted by `PhaFormatDateTime`.
- Formats the log entry message with `PhFormatLogEntry`.
- Concatenates date/time, colon, space, log message, and CRLF.
- Writes the UTF-8 encoded string to the file stream.
  
This produces human-readable timestamped event logs.

Sources: [plugins/ExtendedNotifications/filelog.c:67-111]()

---

## User Interface

### Options Dialog Overview

The plugin offers a tabbed options dialog with four pages managing notification filters and logging.

| Dialog Tab               | Resource ID       | Purpose                                   | Dialog Procedure       |
|--------------------------|-------------------|-------------------------------------------|-----------------------|
| Processes                | `IDD_PROCESSES`   | Manage process notification filters       | `ProcessesDlgProc` [plugins/ExtendedNotifications/main.c:731-804]() |
| Services                 | `IDD_SERVICES`    | Manage service notification filters       | `ServicesDlgProc`      |
| Devices                  | `IDD_DEVICES`     | Manage device notification filters        | `DevicesDlgProc`       |
| Logging                  | `IDD_LOGGING`     | Configure event log file path              | `LoggingDlgProc`       |

Sources: [plugins/ExtendedNotifications/main.c:322-358]()

---

### Filter Management Dialogs UI Flow

The dialogs for managing process, service, and device filters share common logic centralized in `HandleCommonMessages`. This logic covers:

- Creating a temporary editable copy of the global filter list on dialog init.
- Loading entries into the list box UI.
- Adding a new or updating an existing filter on Add button or Enter key press.
- Removing the selected filter.
- Moving items up or down in the list.
- Synchronizing UI controls (textbox and radio buttons) with the current item selection.
- Saving changes back to global filter lists and settings on dialog destroy.

```mermaid
flowchart TD
    InitDlg["WM_INITDIALOG received"]
    CreateTempList["Create temporary editing filter list"]
    CopyGlobal["Copy global filter list to temp"]
    SetupUI["Initialize layout and populate list box"]
    
    UserActions["User interacts with dialog"]
    
    AddClick["Click 'Add' or press Enter"]
    RemoveClick["Click 'Remove'"]
    MoveUpClick["Click 'Move Up'"]
    MoveDownClick["Click 'Move Down'"]
    SelectionChange["Change selection in list box"]
    
    UpdateList["Add/update filter entry in list"]
    DeleteList["Remove selected entry from list"]
    ReorderUp["Swap item with above"]
    ReorderDown["Swap item with below"]
    SyncUI["Update text and radio buttons"]
    
    DestroyDlg["WM_DESTROY dialog closing"]
    SaveChanges["Copy temp list to global list"]
    SerializeList["Serialize filter list to string"]
    SaveSettings["Write serialized string to settings"]
    Cleanup["Free temp filter list"]
    
    InitDlg --> CreateTempList --> CopyGlobal --> SetupUI
    SetupUI --> UserActions
    UserActions --> AddClick --> UpdateList --> UserActions
    UserActions --> RemoveClick --> DeleteList --> UserActions
    UserActions --> MoveUpClick --> ReorderUp --> UserActions
    UserActions --> MoveDownClick --> ReorderDown --> UserActions
    UserActions --> SelectionChange --> SyncUI --> UserActions
    UserActions --> DestroyDlg --> SaveChanges --> SerializeList --> SaveSettings --> Cleanup
```

Additional details:

- The textbox for filter input is subclassed to detect VK_RETURN key and automatically trigger the Add action.
- Duplicate pattern entries update existing entries instead of adding duplicates.
- Entries are displayed with prefix `[Include]` or `[Exclude]`, plus the wildcard pattern.

Sources: [plugins/ExtendedNotifications/main.c:531-729](), [plugins/ExtendedNotifications/main.c:731-954]()

---

### Filter Entry Formatting

The function `FormatFilterEntry` builds display strings for list box entries. It formats each filter as:

- `[Include] <pattern>` for include filters.
- `[Exclude] <pattern>` for exclude filters.

This formatting helps users distinguish filter types visually.

Sources: [plugins/ExtendedNotifications/main.c:449-454](), [plugins/ExtendedNotifications/main.c:456-469]()

---

## Configuration and Settings

### Plugin Settings Registration

At plugin initialization, the following persistent settings are registered with defaults:

| Setting Name               | Type     | Default Value | Description                      |
|----------------------------|----------|---------------|--------------------------------|
| `SETTING_NAME_LOG_FILENAME` | String   | Empty string  | Path to log file for event logs|
| `SETTING_NAME_PROCESS_LIST` | String   | `\i*`         | Serialized process notification filters (default include all) |
| `SETTING_NAME_SERVICE_LIST` | String   | `\i*`         | Serialized service notification filters (default include all) |
| `SETTING_NAME_DEVICE_LIST`  | String   | `\i*`         | Serialized device notification filters (default include all) |

Default patterns mean no notifications are filtered out unless excludes are added.

Sources: [plugins/ExtendedNotifications/main.c:118-128]()

---

### Settings Lifecycle

```mermaid
graph LR
    DLLPROCESSATTACH["DLL_PROCESS_ATTACH: register plugin settings defaults"]
    REGISTER["PhAddSettings registered"]
    
    LOADCB["On plugin startup: LoadCallback"]
    READSETTINGS["Read settings values via PhGetStringSetting"]
    LOADFILTERS["Parse filter strings via LoadFilterList"]
    
    OPTIONSCLOSE["Options dialog WM_DESTROY"]
    SAVEFILTERS["Serialize filters with SaveFilterList"]
    WRITESETTINGS["Write filter strings via PhSetStringSetting2"]
    
    DLLPROCESSATTACH --> REGISTER
    REGISTER --> LOADCB
    LOADCB --> READSETTINGS
    READSETTINGS --> LOADFILTERS
    
    OPTIONSCLOSE --> SAVEFILTERS --> WRITESETTINGS
```

This lifecycle ensures filter lists and logging file paths persist between runs.

Sources: [plugins/ExtendedNotifications/main.c:118-128](), [plugins/ExtendedNotifications/main.c:293-320](), [plugins/ExtendedNotifications/main.c:766-782]()

---

## Implementation Details

### Memory Management

- Filter strings in `FILTER_ENTRY` use the reference-counted `PPH_STRING` type.
- New filters are created by `PhCreateString`.
- Copying involves `PhReferenceObject` for string references.
- Cleanup calls `PhDereferenceObject` for strings, and frees `FILTER_ENTRY` structs.

This ensures safe automatic lifetime management of filter strings.

Sources: [plugins/ExtendedNotifications/main.c:140-179]()

---

### Threading Considerations

- The plugin does not use explicit locking around filter lists. Instead:
  - Editing of filters happens on the UI thread during modal dialogs.
  - Notifications arrive on provider thread, but generally filters are stable.
  - Settings are saved atomically on dialog close.
  - Minor race conditions are acceptable and do not impact stability.

This simplified concurrency model assumes rare dynamic concurrent changes to filters.

Sources: [plugins/ExtendedNotifications/main.c:395-447](), [plugins/ExtendedNotifications/main.c:731-954]()

---

# Summary

The ExtendedNotifications plugin provides a flexible and powerful way to control which process, service, and device notifications are shown by System Informer based on wildcard patterns with include/exclude semantics. It logs all notification events to a file, including a timestamp for auditing. The plugin offers an integrated options dialog user interface for editing filter lists and configuring logging.

The design cleanly separates filtering, serialization, logging, and UI components while leveraging System Informer's callback and settings frameworks for seamless integration.

---

# References

- `plugins/ExtendedNotifications/main.c:1-1037` — Plugin core logic, filter management, notification filtering, options dialogs.
- `plugins/ExtendedNotifications/filelog.c:1-112` — Event logging system file output.
- `plugins/ExtendedNotifications/extnoti.h` — Filter entry and type definitions.

---

# Page: Additional Plugins

# Additional Plugins

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [SystemInformer/devprv.c](SystemInformer/devprv.c)
- [SystemInformer/include/devprv.h](SystemInformer/include/devprv.h)
- [plugins/AgentTools/tooldnet.c](plugins/AgentTools/tooldnet.c)
- [plugins/DotNetTools/asmpage.c](plugins/DotNetTools/asmpage.c)
- [plugins/DotNetTools/clrsup.c](plugins/DotNetTools/clrsup.c)
- [plugins/DotNetTools/clrsup.h](plugins/DotNetTools/clrsup.h)
- [plugins/DotNetTools/counters.c](plugins/DotNetTools/counters.c)
- [plugins/DotNetTools/dn.h](plugins/DotNetTools/dn.h)
- [plugins/DotNetTools/main.c](plugins/DotNetTools/main.c)
- [plugins/DotNetTools/perfpage.c](plugins/DotNetTools/perfpage.c)
- [plugins/DotNetTools/resource.h](plugins/DotNetTools/resource.h)
- [plugins/DotNetTools/stackext.c](plugins/DotNetTools/stackext.c)
- [plugins/DotNetTools/svcext.c](plugins/DotNetTools/svcext.c)
- [plugins/DotNetTools/treeext.c](plugins/DotNetTools/treeext.c)
- [plugins/ExtendedServices/depend.c](plugins/ExtendedServices/depend.c)
- [plugins/ExtendedServices/other.c](plugins/ExtendedServices/other.c)
- [plugins/ExtendedServices/recovery.c](plugins/ExtendedServices/recovery.c)
- [plugins/ExtendedServices/trigger.c](plugins/ExtendedServices/trigger.c)
- [plugins/ExtendedServices/triggpg.c](plugins/ExtendedServices/triggpg.c)
- [plugins/HardwareDevices/HardwareDevices.rc](plugins/HardwareDevices/HardwareDevices.rc)
- [plugins/HardwareDevices/HardwareDevices.vcxproj.filters](plugins/HardwareDevices/HardwareDevices.vcxproj.filters)
- [plugins/HardwareDevices/adapter.c](plugins/HardwareDevices/adapter.c)
- [plugins/HardwareDevices/deviceprops.c](plugins/HardwareDevices/deviceprops.c)
- [plugins/HardwareDevices/devices.h](plugins/HardwareDevices/devices.h)
- [plugins/HardwareDevices/devicetree.c](plugins/HardwareDevices/devicetree.c)
- [plugins/HardwareDevices/disk.c](plugins/HardwareDevices/disk.c)
- [plugins/HardwareDevices/diskdetails.c](plugins/HardwareDevices/diskdetails.c)
- [plugins/HardwareDevices/diskgraph.c](plugins/HardwareDevices/diskgraph.c)
- [plugins/HardwareDevices/diskoptions.c](plugins/HardwareDevices/diskoptions.c)
- [plugins/HardwareDevices/gpu.c](plugins/HardwareDevices/gpu.c)
- [plugins/HardwareDevices/gpudetails.c](plugins/HardwareDevices/gpudetails.c)
- [plugins/HardwareDevices/gpugraph.c](plugins/HardwareDevices/gpugraph.c)
- [plugins/HardwareDevices/gpunodes.c](plugins/HardwareDevices/gpunodes.c)
- [plugins/HardwareDevices/gpuoptions.c](plugins/HardwareDevices/gpuoptions.c)
- [plugins/HardwareDevices/graphics.c](plugins/HardwareDevices/graphics.c)
- [plugins/HardwareDevices/main.c](plugins/HardwareDevices/main.c)
- [plugins/HardwareDevices/ndis.c](plugins/HardwareDevices/ndis.c)
- [plugins/HardwareDevices/netdetails.c](plugins/HardwareDevices/netdetails.c)
- [plugins/HardwareDevices/netgraph.c](plugins/HardwareDevices/netgraph.c)
- [plugins/HardwareDevices/netoptions.c](plugins/HardwareDevices/netoptions.c)
- [plugins/HardwareDevices/power.c](plugins/HardwareDevices/power.c)
- [plugins/HardwareDevices/powergraph.c](plugins/HardwareDevices/powergraph.c)
- [plugins/HardwareDevices/poweroptions.c](plugins/HardwareDevices/poweroptions.c)
- [plugins/HardwareDevices/prpsh.c](plugins/HardwareDevices/prpsh.c)
- [plugins/HardwareDevices/prpsh.h](plugins/HardwareDevices/prpsh.h)
- [plugins/HardwareDevices/resource.h](plugins/HardwareDevices/resource.h)
- [plugins/HardwareDevices/storage.c](plugins/HardwareDevices/storage.c)
- [plugins/NetworkTools/country.c](plugins/NetworkTools/country.c)
- [plugins/NetworkTools/main.c](plugins/NetworkTools/main.c)
- [plugins/NetworkTools/nettools.h](plugins/NetworkTools/nettools.h)
- [plugins/NetworkTools/options.c](plugins/NetworkTools/options.c)
- [plugins/NetworkTools/pages.c](plugins/NetworkTools/pages.c)
- [plugins/NetworkTools/ping.c](plugins/NetworkTools/ping.c)
- [plugins/NetworkTools/tracert.c](plugins/NetworkTools/tracert.c)
- [plugins/NetworkTools/tracert.h](plugins/NetworkTools/tracert.h)
- [plugins/NetworkTools/tracetree.c](plugins/NetworkTools/tracetree.c)
- [plugins/NetworkTools/update.c](plugins/NetworkTools/update.c)
- [plugins/NetworkTools/whois.c](plugins/NetworkTools/whois.c)
- [plugins/OnlineChecks/OnlineChecks.rc](plugins/OnlineChecks/OnlineChecks.rc)
- [plugins/OnlineChecks/OnlineChecks.vcxproj.filters](plugins/OnlineChecks/OnlineChecks.vcxproj.filters)
- [plugins/OnlineChecks/api.c](plugins/OnlineChecks/api.c)
- [plugins/OnlineChecks/main.c](plugins/OnlineChecks/main.c)
- [plugins/OnlineChecks/onlnchk.h](plugins/OnlineChecks/onlnchk.h)
- [plugins/OnlineChecks/options.c](plugins/OnlineChecks/options.c)
- [plugins/OnlineChecks/resource.h](plugins/OnlineChecks/resource.h)
- [plugins/OnlineChecks/scan.c](plugins/OnlineChecks/scan.c)
- [plugins/OnlineChecks/upload.c](plugins/OnlineChecks/upload.c)
- [plugins/UserNotes/UserNotes.vcxproj.filters](plugins/UserNotes/UserNotes.vcxproj.filters)
- [plugins/UserNotes/db.c](plugins/UserNotes/db.c)
- [plugins/UserNotes/db.h](plugins/UserNotes/db.h)
- [plugins/UserNotes/main.c](plugins/UserNotes/main.c)
- [plugins/UserNotes/options.c](plugins/UserNotes/options.c)
- [plugins/UserNotes/prpcmpage.c](plugins/UserNotes/prpcmpage.c)
- [plugins/UserNotes/resource.h](plugins/UserNotes/resource.h)
- [plugins/UserNotes/usernotes.h](plugins/UserNotes/usernotes.h)
- [plugins/WindowExplorer/CMakeLists.txt](plugins/WindowExplorer/CMakeLists.txt)
- [plugins/WindowExplorer/WindowExplorer.rc](plugins/WindowExplorer/WindowExplorer.rc)
- [plugins/WindowExplorer/main.c](plugins/WindowExplorer/main.c)
- [plugins/WindowExplorer/prpsh.c](plugins/WindowExplorer/prpsh.c)
- [plugins/WindowExplorer/prpsh.h](plugins/WindowExplorer/prpsh.h)
- [plugins/WindowExplorer/resource.h](plugins/WindowExplorer/resource.h)
- [plugins/WindowExplorer/utils.c](plugins/WindowExplorer/utils.c)
- [plugins/WindowExplorer/wnddlg.c](plugins/WindowExplorer/wnddlg.c)
- [plugins/WindowExplorer/wndexp.h](plugins/WindowExplorer/wndexp.h)
- [plugins/WindowExplorer/wndprp.c](plugins/WindowExplorer/wndprp.c)
- [plugins/WindowExplorer/wndprv.c](plugins/WindowExplorer/wndprv.c)
- [plugins/WindowExplorer/wndtree.c](plugins/WindowExplorer/wndtree.c)
- [plugins/WindowExplorer/wndtree.h](plugins/WindowExplorer/wndtree.h)
- [plugins/include/dotnettoolsintf.h](plugins/include/dotnettoolsintf.h)
- [plugins/include/networktoolsintf.h](plugins/include/networktoolsintf.h)
- [plugins/include/onlinechecksintf.h](plugins/include/onlinechecksintf.h)
- [plugins/include/usernotesintf.h](plugins/include/usernotesintf.h)

</details>



This section documents the remaining plugins in the System Informer codebase. These plugins extend the core application with specialized capabilities for hardware monitoring, network diagnostics, .NET assembly inspection, user annotations, online security checks, window exploration, and extended service features. Each plugin integrates into System Informer's plugin framework, exposing interfaces, UI elements, and callbacks to provide a seamless user experience and rich system insights.

---

## HardwareDevices Plugin

### Purpose and Scope

The **HardwareDevices** plugin (`plugins/HardwareDevices/devices.h`) provides monitoring and management of various hardware components including disks, network adapters, GPUs, and power management (RAPL) devices. It aggregates device information, updates device states asynchronously, and presents detailed device statistics within System Informer.

### Key Components and Data Flow

- **Device Object Types and Lists:** Maintains object types for network devices (`NetworkDeviceEntryType`), disk devices (`DiskDeviceEntryType`), RAPL (power) devices (`RaplDeviceEntryType`), and graphics devices (`GraphicsDeviceEntryType`). Each device type is tracked in its own list protected by dedicated queued locks (`*ListLock`) for thread-safe concurrent access (`[plugins/HardwareDevices/devices.h:109-124]()`, `[plugins/HardwareDevices/main.c:25-39]()`).
  
- **Initialization and Updating:**
  - On plugin load (`LoadCallback`), the settings are loaded (`LoadSettings()`), and device subsystems are initialized:
    - `GraphicsDeviceInitialize()`
    - `DiskDevicesInitialize()`
    - `NetworkDevicesInitialize()`
    - `RaplDeviceInitialize()`
  
  - Device lists are loaded from the system:
    - `GraphicsDevicesLoadList()`
    - `DiskDrivesLoadList()`
    - `NetAdaptersLoadList()`
    - `RaplDevicesLoadList()`
    (`[plugins/HardwareDevices/main.c:49-75]()`)
  
  - During periodic updates triggered by `ProcessesUpdatedCallback`, devices are refreshed asynchronously (`[plugins/HardwareDevices/main.c:140-161]()`):
    - `GraphicsDevicesUpdate(runCount)`
    - `DiskDevicesUpdate(runCount)`
    - `NetworkDevicesUpdate(runCount)`
    - `RaplDevicesUpdate(runCount)`
  
- **User Interface and Options:**
  - The plugin registers options dialogs per device category via `ShowOptionsCallback`, enabling users to configure disk, graphics, network, and RAPL device settings (`[plugins/HardwareDevices/main.c:87-125]()`).
   
  - On main window showing (`MainWindowShowingCallback`), device change notifications are subscribed, and the device tab is initialized after device provider initialization (`PhDeviceProviderInitialization()`) (`[plugins/HardwareDevices/main.c:128-137]()`).
  
- **Device Management Functions:** The plugin exposes functions that facilitate operations on hardware devices such as enabling/disabling (`HardwareDeviceEnableDisable`), restarting (`HardwareDeviceRestart`), uninstalling (`HardwareDeviceUninstall`), displaying security info (`HardwareDeviceShowSecurity`), and showing device properties (`HardwareDeviceShowProperties`) (`[plugins/HardwareDevices/devices.h:136-161]()`).

### Diagram: HardwareDevices Plugin High-Level Structure

```mermaid
graph TD
  A["PluginInstance"] --> B["LoadCallback"]
  B --> C["LoadSettings()"]
  B --> D["Initialize Device Subsystems"]
  D --> D1["GraphicsDeviceInitialize()"]
  D --> D2["DiskDevicesInitialize()"]
  D --> D3["NetworkDevicesInitialize()"]
  D --> D4["RaplDeviceInitialize()"]
  B --> E["Load Device Lists"]
  E --> E1["GraphicsDevicesLoadList()"]
  E --> E2["DiskDrivesLoadList()"]
  E --> E3["NetAdaptersLoadList()"]
  E --> E4["RaplDevicesLoadList()"]
  A --> F["ProcessesUpdatedCallback"]
  F --> G["Update Devices"]
  G --> G1["GraphicsDevicesUpdate()"]
  G --> G2["DiskDevicesUpdate()"]
  G --> G3["NetworkDevicesUpdate()"]
  G --> G4["RaplDevicesUpdate()"]
  A --> H["ShowOptionsCallback"]
  H --> I["Register Device Options Dialogs"]

  classDef codeEntity fill:#fff,stroke:#000,stroke-width:1px;
  class A,B,C,D,E,F,G,H,I codeEntity;
```

Sources: `[plugins/HardwareDevices/main.c:13-253]()`, `[plugins/HardwareDevices/devices.h:13-172]()`

---

## NetworkTools Plugin

### Purpose and Scope

The **NetworkTools** plugin (`[plugins/NetworkTools/nettools.h:1-274]()`) enriches System Informer with network diagnostic utilities including ping, traceroute, WHOIS queries, and GeoIP lookups. It enables interactive network tests, result visualization, and geographic location mapping of IP addresses.

### Implementation Details

- **Network Actions and Data Structures:**
  - Defines an enumerated set of network actions (`PH_NETWORK_ACTION`), including ping, traceroute, WHOIS, pathping, and UI menu commands (`[plugins/NetworkTools/nettools.h:77-89]()`).
  
- **Ping Component:**
  - Implements `NETWORK_PING_CONTEXT` storing the ping session data including window handles, status bars, graphs, round-trip statistics, circular buffers for history graphs, and asynchronous work queues (`[plugins/NetworkTools/nettools.h:103-137]()`).
  - Functions like `ShowPingWindow` and `ShowPingWindowFromAddress` initialize and display the ping UI window (`[plugins/NetworkTools/nettools.h:141-149]()`).
  
- **Traceroute Component:**
  - Manages network hop tree views, execution state, and cancellation flags (`[plugins/NetworkTools/nettools.h:33-38]()`).
  
- **WHOIS Component:**
  - `NETWORK_WHOIS_CONTEXT` manages WHOIS query state, including rich edit controls for result display (`[plugins/NetworkTools/nettools.h:173-188]()`).
  - Provides WHOIS network queries to remote servers via helper functions like `WhoisExtractServerUrl` and `WhoisExtractReferralServer` (`[plugins/NetworkTools/whois.c:162-236]()`).
  
- **GeoIP Integration:**
  - Maintains GeoLite database references, image sizes for country flags, and MaxMind API credentials (`[plugins/NetworkTools/nettools.h:43-52]()`).
  
- **Communication and Network Operations:**
  - Uses Windows Sockets with helper functions `ReadSocketString` and `WriteSocketString` for network communication (`[plugins/NetworkTools/whois.c:71-159]()`).
  - Supports IPv4 and IPv6 protocols.

### Diagram: NetworkTools Plugin Data Flow and Components

```mermaid
graph LR
  A["PluginInstance"] --> B["Ping Component"]
  A --> C["Traceroute Component"]
  A --> D["WHOIS Component"]
  A --> E["GeoIP Database & Configuration"]
  B --> B1["NETWORK_PING_CONTEXT"]
  C --> C1["NETWORK_TRACERT_CONTEXT"]
  D --> D1["NETWORK_WHOIS_CONTEXT"]
  E --> E1["GeoLite Database & API Keys"]
  B1 --> B2["Ping Requests/Responses"]
  C1 --> C2["Traceroute Hops & Tree View"]
  D1 --> D2["WHOIS Queries & Results"]
  A --> F["Settings"]
  F --> G["Window Positions, Timeouts, Columns"]

  classDef codeEntity fill:#fff,stroke:#000,stroke-width:1px;
  class A,B,C,D,E,F,G codeEntity;
```

Sources: `[plugins/NetworkTools/nettools.h:13-274]()`, `[plugins/NetworkTools/whois.c:71-236]()`

---

## DotNetTools Plugin

### Purpose and Scope

The **DotNetTools** plugin enables inspection and analysis of .NET CLR assemblies, AppDomains, and runtime types within System Informer. It leverages CLR debugging interfaces and the DAC (Data Access Component) to provide detailed managed runtime information overlays.

### Architecture and Implementation

- **CLR Process Support:**
  - `CLR_PROCESS_SUPPORT` objects wrap the CLR debugging interfaces (`ICLRDataTarget`, `IXCLRDataProcess`) allowing interaction with managed processes (`[plugins/DotNetTools/clrsup.c:55-111]()`).
  - Created by `CreateClrProcessSupport(HANDLE ProcessId)` and released by `FreeClrProcessSupport()` (`[plugins/DotNetTools/clrsup.c:80-128]()`).
  
- **Symbol and Runtime Name Resolution:**
  - Uses DAC interfaces to resolve managed method symbols by address (`GetRuntimeNameByAddressClrProcess`) (`[plugins/DotNetTools/clrsup.c:140-200]()`).
  - Retrieves file/module names containing managed functions (`DnGetFileNameByAddressClrProcess`) (`[plugins/DotNetTools/clrsup.c:209-215]()`).
  
- **UI Integration:**
  - A dedicated assembly property page UI presents a tree of CLR nodes, supporting filtering, sorting, and custom highlights.

### Diagram: DotNetTools Plugin CLR Inspection Workflow

```mermaid
graph TD
  A["ProcessItem"] --> B["CreateClrProcessSupport()"]
  B --> C["CLR_PROCESS_SUPPORT"]
  C --> D["IXCLRDataProcess Interface"]
  D --> E["GetRuntimeNameByAddressClrProcess()"]
  D --> F["DnGetFileNameByAddressClrProcess()"]
  A --> G["AddAsmPageToPropContext()"]
  G --> H["Assembly Tree UI (DNA_NODE)"]
  H --> I["Assemblies, AppDomains, CLR Instances"]
  H --> J["Filtering, Sorting, Highlighting"]

  classDef codeEntity fill:#fff,stroke:#000,stroke-width:1px;
  class A,B,C,D,E,F,G,H,I,J codeEntity;
```

Sources: `[plugins/DotNetTools/clrsup.c:13-215]()`

---

## UserNotes Plugin

### Purpose and Scope

The **UserNotes** plugin (`[plugins/UserNotes/usernotes.h]()`) offers a mechanism to associate user-defined annotations, comments, and visual highlights with processes and services in System Informer. It enhances the process tree by enabling persistent process notes, custom highlight colors, and annotations that influence tree display (e.g., collapsed nodes).

### Internal Structure and Features

- **Database Object Model:**
  - Stores annotations and notes in a custom database (`DB_OBJECT`) keyed by process command line or process name strings (`[plugins/UserNotes/main.c:53-95]()`).
  
- **Process and Service Extensions:**
  - Extends `PPH_PROCESS_ITEM` and `PPH_SERVICE_ITEM` with annotations for comments, priority classes, I/O priorities, background colors (`BackColor`), collapse state, affinity masks, page priorities, boosts, and efficiency hints (`[plugins/UserNotes/main.c:97-220]()`).

- **Matching and Cleanup:**
  - Uses `MatchDbObjectIntent()` to determine if a stored note applies to the current process/service based on intent bitmasks (`[plugins/UserNotes/main.c:53-67]()`).
  - `DeleteDbObjectForProcessIfUnused()` cleans up unused annotations (`[plugins/UserNotes/main.c:97-115]()`).

### Diagram: UserNotes Plugin Core Data Relationships

```mermaid
graph LR
  A["Processes"] --> B["ProcessItem"]
  B --> C["FindDbObjectForProcess()"]
  C --> D["DB_OBJECT (Annotations, Comments)"]
  D --> E["Annotation Fields: Comment, BackColor, Collapse, Affinity, Priority"]
  B --> F["PPROCESS_EXTENSION (UserNotes)"]
  G["Callback Registration"] --> H["ProcessModifiedCallback"]
  G --> I["ProcessPropertiesInitializingCallback"]
  G --> J["ProcessMenuInitializingCallback"]
  G --> K["TreeNewMessageCallback"]
  G --> L["GetProcessHighlightingColorCallback"]
  G --> M["ProcessesUpdatedCallback"]

  classDef codeEntity fill:#fff,stroke:#000,stroke-width:1px;
  class A,B,C,D,E,F,G,H,I,J,K,L,M codeEntity;
```

Sources: `[plugins/UserNotes/main.c:13-227]()`

---

## OnlineChecks Plugin

### Purpose and Scope

The **OnlineChecks** plugin integrates online malware scanning capabilities into System Informer, interfacing with services such as VirusTotal and Hybrid Analysis (`[plugins/OnlineChecks/onlnchk.h]()`). It manages file hash scanning, submission to remote services, caching of results, and UI feedback for scanning status.

### Implementation Highlights

- **Scan Item and Hash Data Structures:**
  - `SCAN_ITEM` objects track individual scan requests including their type, status, results, and completion callbacks (`[plugins/OnlineChecks/scan.c:36-50]()`).
  - `SCAN_HASH` structures hold SHA-256 hashes associated with files, maintaining submission states and cached scan reports (`[plugins/OnlineChecks/scan.c:25-34]()`).
  
- **Work Queue System:**
  - Prioritized work queues (`ScanItemWorkQueue`, `ScanItemWorkPriorityQueue`, `ScanItemSubmitWorkQueue`) process scan operations asynchronously via worker routines (`ScanItemWorkerRoutine`) (`[plugins/OnlineChecks/scan.c:53-209]()`).
  
- **SQLite Database Usage:**
  - Embeds SQLite (`ScanDB`) for persistent local caching of VirusTotal and Hybrid Analysis reports (`[plugins/OnlineChecks/scan.c:90-183]()`).

### Diagram: OnlineChecks Plugin Scan Processing Flow

```mermaid
sequenceDiagram
  participant Client as System Informer UI
  participant ScanMgr as Scan Manager (OnlineChecks Plugin)
  participant SQLiteDB as Local SQLite Cache
  participant VirusTotal as VirusTotal API
  participant HybridAnalysis as Hybrid Analysis API

  Client->>ScanMgr: Request scan for file SHA-256
  ScanMgr->>SQLiteDB: Query cached result
  alt Cache hit with valid data
    SQLiteDB-->>ScanMgr: Cached scan report
    ScanMgr-->>Client: Return cached result immediately
  else Cache miss or expired
    ScanMgr->>ScanMgr: Queue scan item for submission
    ScanMgr->>VirusTotal: Query file report asynchronously
    VirusTotal-->>ScanMgr: Return scan report or status
    ScanMgr->>SQLiteDB: Insert/update cached VirusTotal report
    ScanMgr->>HybridAnalysis: Query file report asynchronously
    HybridAnalysis-->>ScanMgr: Return scan report or status
    ScanMgr->>SQLiteDB: Insert/update cached HybridAnalysis report
    ScanMgr-->>Client: Notify scan result callbacks
  end
```

Sources: `[plugins/OnlineChecks/scan.c:12-218]()`, `[plugins/OnlineChecks/main.c:13-207]()`

---

## WindowExplorer Plugin

### Purpose and Scope

The **WindowExplorer** plugin (`[plugins/WindowExplorer/wndexp.h]()`) offers detailed exploration and inspection of user interface windows on the system. It retrieves window properties, class details, styles, message procedures, and UI Automation data, enabling comprehensive window analysis.

### Functionality and Architecture

- Maintains a `WINDOW_PROPERTIES_CONTEXT` storing window handles, symbol resolution requests (`SYMBOL_RESOLVE_CONTEXT`), dialog/control HWNDs, and UI Automation pointers (`[plugins/WindowExplorer/wndprp.c:32-77]()`).
- Symbol resolution runs asynchronously on worker threads (`WepPropertiesThreadStart`) (`[plugins/WindowExplorer/wndprp.c:157-160]()`).
- Defines specialized dialog procedures for property pages: general properties, property lists, property store data, DWM attributes, UI Automation data, and window children enumeration (`[plugins/WindowExplorer/wndprp.c:162-202]()`).

### Diagram: WindowExplorer Plugin Components and Workflow

```mermaid
graph TD
  A["WINDOW_PROPERTIES_CONTEXT"] --> B["Window Handles & IDs"]
  A --> C["Symbol Resolve Requests (SYMBOL_RESOLVE_CONTEXT)"]
  A --> D["UI Automation Interfaces (IUIAutomation)"]
  A --> E["Dialog Procedures"]
  E --> E1["General (WepWindowGeneralDlgProc)"]
  E --> E2["Property List (WepWindowPropListDlgProc)"]
  E --> E3["Property Store (WepWindowPropStoreDlgProc)"]
  E --> E4["DWM Attributes (WepWindowAttributeDlgProc)"]
  E --> E5["UI Automation (WepWindowUiaDlgProc)"]
  E --> E6["Children (WepWindowChildrenDlgProc)"]
  A --> F["Worker Thread (WepPropertiesThreadStart)"]
  F --> C

  classDef codeEntity fill:#fff,stroke:#000,stroke-width:1px;
  class A,B,C,D,E,F codeEntity;
```

Sources: `[plugins/WindowExplorer/wndprp.c:13-230]()`, `[plugins/WindowExplorer/wnddlg.c:13-188]()`

---

## ExtendedServices Plugin

### Purpose and Scope

The **ExtendedServices** plugin adds additional kernel-mode and system service functionalities to System Informer. It handles service triggers and advanced event notifications to extend core service monitoring and control capabilities.

Sources: `[plugins/ExtendedServices/trigger.c:1-100]()`

---

# Summary Diagram: Additional Plugins and Their Core Code Entities

```mermaid
graph TD
  A[HardwareDevices] --> HDMain["plugins/HardwareDevices/main.c"]
  HDMain --> HDLoad["LoadCallback"]
  HDMain --> HDUpdate["ProcessesUpdatedCallback"]
  HDMain --> HDDevices["Device Lists & Types"]

  B[NetworkTools] --> NTnettools["plugins/NetworkTools/nettools.h"]
  NTnettools --> NTping["Ping Context"]
  NTnettools --> NTtracert["Traceroute Context"]
  NTnettools --> NTwhois["Whois Context"]
  NTnettools --> NTgeoip["GeoIP Data"]

  C[DotNetTools] --> DNasmpage["plugins/DotNetTools/asmpage.c"]
  DNasmpage --> DNclrsup["plugins/DotNetTools/clrsup.c"]
  DNclrsup --> CLRProc["CLR_PROCESS_SUPPORT"]
  DNasmpage --> DNUI["Assembly Tree UI"]

  D[UserNotes] --> UNmain["plugins/UserNotes/main.c"]
  UNmain --> UNdb["Database Object Management"]
  UNmain --> UNcallbacks["Process & Service Extensions"]

  E[OnlineChecks] --> OCmain["plugins/OnlineChecks/main.c"]
  OCmain --> OCscan["plugins/OnlineChecks/scan.c"]
  OCscan --> OCSqlite["SQLite DB & Caching"]
  OCmain --> OCWorkQueue["Worker Threads"]

  F[WindowExplorer] --> WExpwndprp["plugins/WindowExplorer/wndprp.c"]
  WExpwndprp --> WEContext["WINDOW_PROPERTIES_CONTEXT"]
  WExpwndprp --> WEDialogs["Window Property Dialogs"]

  G[ExtendedServices] --> ESservice["plugins/ExtendedServices/trigger.c"]
  ESservice --> ESTriggers["Trigger Handling"]

  classDef code fill:#fff,stroke:#000,stroke-width:1px;
  class A,B,C,D,E,F,G code;
  class HDMain,HDLoad,HDUpdate,HDDevices,NTnettools,NTping,NTtracert,NTwhois,NTgeoip,DNasmpage,DNclrsup,CLRProc,DNUI,UNmain,UNdb,UNcallbacks,OCmain,OCscan,OCSqlite,OCWorkQueue,WExpwndprp,WEContext,WEDialogs,ESservice,ESTriggers code;
```

---

# Plugin Integration Notes

All plugins adhere to the **System Informer plugin system architecture**:
- Each plugin exports a global `PluginInstance` pointer and registers callbacks on load for handling initialization, periodic updates, menu integration, and options dialogs.
- Plugins interact with core lists and object types guarded with queued locks or reference counting.
- UI integration follows the application's tab and dialog schemes.
- Settings are managed via the centralized settings system with namespace-based keys for each plugin.

---

# References

- `[plugins/HardwareDevices/main.c:13-253]()`
- `[plugins/HardwareDevices/devices.h:13-172]()`
- `[plugins/NetworkTools/nettools.h:13-274]()`
- `[plugins/NetworkTools/whois.c:71-236]()`
- `[plugins/DotNetTools/clrsup.c:13-215]()`
- `[plugins/UserNotes/main.c:13-227]()`
- `[plugins/OnlineChecks/main.c:13-207]()`
- `[plugins/OnlineChecks/scan.c:12-218]()`
- `[plugins/WindowExplorer/wndprp.c:13-230]()`
- `[plugins/WindowExplorer/wnddlg.c:13-188]()`
- `[plugins/ExtendedServices/trigger.c:1-100]()`

---

# Page: AgentTools Plugin (MCP)

# AgentTools Plugin (MCP)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [plugins/AgentTools/AgentTools.vcxproj](plugins/AgentTools/AgentTools.vcxproj)
- [plugins/AgentTools/AgentTools.vcxproj.filters](plugins/AgentTools/AgentTools.vcxproj.filters)
- [plugins/AgentTools/CMakeLists.txt](plugins/AgentTools/CMakeLists.txt)
- [plugins/AgentTools/agenttools.h](plugins/AgentTools/agenttools.h)
- [plugins/AgentTools/main.c](plugins/AgentTools/main.c)
- [plugins/AgentTools/schema.c](plugins/AgentTools/schema.c)
- [plugins/AgentTools/toolmem.c](plugins/AgentTools/toolmem.c)
- [plugins/AgentTools/toolmod.c](plugins/AgentTools/toolmod.c)
- [plugins/AgentTools/toolnet.c](plugins/AgentTools/toolnet.c)
- [plugins/AgentTools/toolpe.c](plugins/AgentTools/toolpe.c)
- [plugins/AgentTools/toolproc.c](plugins/AgentTools/toolproc.c)
- [plugins/AgentTools/tools.c](plugins/AgentTools/tools.c)
- [plugins/AgentTools/toolstart.c](plugins/AgentTools/toolstart.c)
- [plugins/AgentTools/toolsvc.c](plugins/AgentTools/toolsvc.c)
- [plugins/AgentTools/toolsys.c](plugins/AgentTools/toolsys.c)
- [plugins/AgentTools/toolthrd.c](plugins/AgentTools/toolthrd.c)
- [plugins/AgentTools/toolwnd.c](plugins/AgentTools/toolwnd.c)

</details>



The AgentTools plugin is a core component of System Informer that exposes detailed system data and control mechanisms to AI agents and other automated clients via the Model Context Protocol (MCP). By implementing a comprehensive and secure server interface over named pipes, this plugin bridges the System Informer internals with external AI-driven context-aware agents, enabling advanced monitoring, querying, and manipulation of system processes, threads, services, hardware, network, and more.

This page provides a high-level overview of the AgentTools plugin architecture and its main functional areas. Detailed documentation for specific subsystems is available in dedicated child pages.

---

## Overview

AgentTools serves as the gateway for AI agents to interact programmatically with System Informer data and controls through MCP. It exports an extensive set of "actions" which correspond to operations such as listing processes, querying details, managing windows, retrieving security information, and controlling system devices. Each action corresponds to an internal tool or handler within the plugin.

The plugin ensures that access control, user consent, and security policies govern these actions, preventing unauthorized or unsafe operations. It is designed to support modern protocol features and extensible capabilities, enabling evolving AI integration scenarios.

**Key highlights:**

- **Action schema** defines the supported commands, their required security tiers, consent classifications, target types, and confirmation settings [plugins/AgentTools/schema.c:14-125]().
- **Tool handlers** implement per-domain functionality (process, thread, service, disk, GPU, network, etc.) [plugins/AgentTools/tools.c:14-262]().
- **Server and consent layers** manage client connections, session policies, named-pipe communications, and user consent dialogs [plugins/AgentTools/server.c:14-202](), [plugins/AgentTools/consent.c:12-258]().

The plugin integrates deeply into System Informer’s provider cache and uses existing internal structures for efficient and consistent system data representation [plugins/AgentTools/toolproc.c:75-113]().

Sources:  
- `plugins/AgentTools/agenttools.h:14-211`  
- `plugins/AgentTools/schema.c:14-125`  
- `plugins/AgentTools/tools.c:14-262`  
- `plugins/AgentTools/server.c:14-202`  
- `plugins/AgentTools/consent.c:12-258`  
- `plugins/AgentTools/mcp.c:12-266`  
- `plugins/AgentTools/target.c:12-202`  

---

## Action Schema and Tool Handlers

AgentTools formalizes its exposed capabilities via the `AT_ACTION` enumeration and detailed metadata structures (`AT_ACTION_INFO`) [plugins/AgentTools/agenttools.h:72-202](), [plugins/AgentTools/schema.c:14-125](). Each action is associated with:

- A **security tier** (`AtTierRead`, `AtTierSensitiveRead`, `AtTierWrite`, `AtTierNetworkEgress`) dictating the sensitivity level and access requirements [plugins/AgentTools/agenttools.h:64-70]().
- A **consent class** indicating if and when user approval is necessary [plugins/AgentTools/agenttools.h:204-211]().
- A **target kind**, such as process, thread, service, handle, etc., clarifying the subject operated on [plugins/AgentTools/agenttools.h:213-222]().
- Required **access masks** and persistent **settings keys** for each tool’s allow/confirm state [plugins/AgentTools/agenttools.h:224-235]().

This schema enables fine-grained control and integration with System Informer’s security and consent mechanisms.

Each action is implemented by a dedicated **tool handler** specialized for a domain (e.g., `toolproc.c` for processes, `toolthrd.c` for threads, `toolsvc.c` for services, `tooldisk.c` for disks). These handlers translate incoming MCP requests into System Informer queries and commands, assembling rich JSON-structured responses [plugins/AgentTools/tools.c:14-30](), [plugins/AgentTools/toolproc.c:86-113]().

Batching and pagination support allow clients to efficiently enumerate large datasets, such as system processes or event logs.

For complete information on the action schema, security tiers, target kinds, batching, pagination, and all tool handlers, please see the child page: [Action Schema and Tool Handlers](#6.7.1)

---

## MCP Server, Consent, and Snapshots

The plugin hosts a **named-pipe based IPC server** that implements the Model Context Protocol for MCP clients [plugins/AgentTools/server.c:14-202](), [plugins/AgentTools/mcp.c:12-266](). This server is responsible for:

- Accepting and managing multiple client connections (`AT_CONNECTION` objects), each isolated with its own session state, security context, and request quotas [plugins/AgentTools/server.c:14-202]().
- Handling MCP JSON-RPC requests, including parsing, validating, dispatching to tool handlers, and formatting structured JSON responses [plugins/AgentTools/mcp.c:12-266]().
- Enforcing **consent policies**, prompting the user when privileged actions are requested by agents, with configurable consent dialogs and session policies [plugins/AgentTools/consent.c:12-258]().
- Performing **client identity verification**, including checking launcher executables, verifying client tokens, and maintaining connection metadata [plugins/AgentTools/server.c:14-202]().
- Managing **target resolution** with sequence numbers to ensure consistency and prevent stale operations on terminated or recycled processes and threads [plugins/AgentTools/target.c:12-202]().
- Maintaining **event monitoring** and **snapshot caching** to supply incremental updates efficiently to clients without overloading the system or the connection [plugins/AgentTools/events.c:1-100](), [plugins/AgentTools/snapshot.c:1-100]().

The consent mechanism operates both synchronously (blocking until user response or timeout) and asynchronously (notify and queue), optimizing agent interactions and user experience [plugins/AgentTools/consent.c:12-258]().

The server maintains extensive internal data structures to track client state and session policies, and to apply security boundaries [plugins/AgentTools/server.c:14-202]().

For detailed documentation on the internal named-pipe server, MCP message handling, consent gating, session policies, and the snapshot/event monitoring subsystems, please refer to the child page: [MCP Server, Consent, and Snapshots](#6.7.2)

---

## High-Level Architectural Relationships

The following diagrams illustrate how AgentTools connects the natural language domain of AI agent requests through the MCP protocol into the System Informer code entities representing specific tools and server components.

### Diagram 1: Natural Language Request to AT_ACTION Mapping

```mermaid
graph TD
    "NaturalLanguageRequest" -->|MCPJsonRpcMethod| "AtActionInfo"
    "AtActionInfo" -->|Matches| "AT_ACTION"
    "AT_ACTION" --> "AtTools"
    "AtTools" --> "AtpCreateProcessRow"
    "AtpCreateProcessRow" --> "PhEnumProcessItems"
```

- **NaturalLanguageRequest**: The AI agent sends requests in natural language or structured JSON.
- **MCPJsonRpcMethod**: The MCP named-pipe protocol transmits JSON-RPC methods identifying actions [plugins/AgentTools/mcp.c:12-266]().
- **AtActionInfo**: Internal mapping table defining `AT_ACTION` values and permissions [plugins/AgentTools/schema.c:14-125]().
- **AtTools**: Global tool registration array defined in tool files [plugins/AgentTools/tools.c:208-257]().
- **AtpCreateProcessRow**: Domain tool handlers (e.g., `toolproc.c`) translating calls to provider structures [plugins/AgentTools/toolproc.c:86-113]().
- **PhEnumProcessItems**: Data retrieved from core library functions and cached providers backing the main application UI [plugins/AgentTools/toolsys.c:171-181]().

Sources:  
- `plugins/AgentTools/schema.c:14-125`  
- `plugins/AgentTools/tools.c:12-262`  
- `plugins/AgentTools/target.c:14-126`  

### Diagram 2: MCP Server and Consent High-Level Flow

```mermaid
flowchart LR
    "AgentToolsClient" -->|ConnectsViaNamedPipe| "AtServerMain"
    "AtServerMain" --> "AtConnectionCreate"
    "AtConnectionCreate" --> "AtDispatchMessage"
    "AtDispatchMessage" --> "AtPromptConsent"
    "AtPromptConsent" --> "AtConsentDialog"
    "AtConsentDialog" --> "AtPromptConsent"
    "AtDispatchMessage" --> "AtExecuteTool"
    "AtExecuteTool" --> "PhEnumProcessItems"
    "AtExecuteTool" -->|Response| "AgentToolsClient"
```

- **AgentToolsClient**: Clients communicate via named pipes managed by AgentTools [plugins/AgentTools/server.c:14-202]().
- **AtServerMain**: Entry point for the named-pipe IPC server [plugins/AgentTools/server.c:14-202]().
- **AtConnectionCreate**: Tracks each client connection via internal structures [plugins/AgentTools/server.c:14-202]().
- **AtDispatchMessage**: Incoming requests pass through MCP message handler functions [plugins/AgentTools/mcp.c:12-266]().
- **AtPromptConsent**: Invokes consent checks and gating policies [plugins/AgentTools/consent.c:12-258]().
- **AtConsentDialog**: Dialog interacting with the user to allow or deny sensitive operations [plugins/AgentTools/consent.c:12-258]().
- **AtExecuteTool**: Dispatches approved requests to appropriate tool handlers querying or modifying system state [plugins/AgentTools/tools.c:14-262]().
- **PhEnumProcessItems**: Backend data retrieval using System Informer core routines [plugins/AgentTools/toolsys.c:171-181]().

Sources:  
- `plugins/AgentTools/server.c:14-202`  
- `plugins/AgentTools/consent.c:12-258`  
- `plugins/AgentTools/mcp.c:12-266`  

---

## Integration and Development Notes

- The plugin is defined and built via `plugins/AgentTools/AgentTools.vcxproj` and `CMakeLists.txt` located in the plugin folder [plugins/AgentTools/CMakeLists.txt:1-85](), [plugins/AgentTools/AgentTools.vcxproj:1-129]().
- Supported protocol versions and MCP framing are handled using constants and macros derived from the shared `simcp` library [plugins/AgentTools/agenttools.h:35-35](), [plugins/AgentTools/CMakeLists.txt:71-73]().
- The plugin settings API registers tool access and confirmation policies, enabling administrators to tailor agent permissions [plugins/AgentTools/tools.c:236-257]().
- Error handling in tool handlers uses structured `NTSTATUS` codes and JSON error hints to relay detailed diagnostics [plugins/AgentTools/tools.c:14-193]().
- Extensive use of the System Informer core libraries (`phlib`, provider caches, JSON utilities) facilitates rapid tool development and consistent data representation [plugins/AgentTools/agenttools.h:15-36]().

---

## Summary

AgentTools is the essential interface enabling AI agents and other MCP clients to:

- Observe rich system information (processes, devices, events, memory, network) [plugins/AgentTools/toolproc.c:86-113](), [plugins/AgentTools/toolsys.c:88-192]().
- Perform controlled manipulations (terminate processes, adjust priorities, close handles).
- Receive event notifications and system updates in real-time [plugins/AgentTools/events.c:1-100]().
- Operate with fine-grained user consent and security controls [plugins/AgentTools/consent.c:12-258]().
- Leverage extensive tool handlers specialized by resource domains [plugins/AgentTools/tools.c:14-262]().

To explore the specifics of the AgentTools design, including the exhaustive action schema and domain-specific tool implementations, visit:

- [Action Schema and Tool Handlers](#6.7.1)

For comprehensive details on the MCP server mechanics, consent UI and policy, connection management, and event snapshots, see:

- [MCP Server, Consent, and Snapshots](#6.7.2)

---

**End of 6.7 AgentTools Plugin (MCP)**

---

# Page: Action Schema and Tool Handlers

# Action Schema and Tool Handlers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [plugins/AgentTools/AgentTools.vcxproj](plugins/AgentTools/AgentTools.vcxproj)
- [plugins/AgentTools/AgentTools.vcxproj.filters](plugins/AgentTools/AgentTools.vcxproj.filters)
- [plugins/AgentTools/CMakeLists.txt](plugins/AgentTools/CMakeLists.txt)
- [plugins/AgentTools/agenttools.h](plugins/AgentTools/agenttools.h)
- [plugins/AgentTools/main.c](plugins/AgentTools/main.c)
- [plugins/AgentTools/schema.c](plugins/AgentTools/schema.c)
- [plugins/AgentTools/tooladpt.c](plugins/AgentTools/tooladpt.c)
- [plugins/AgentTools/tooldisk.c](plugins/AgentTools/tooldisk.c)
- [plugins/AgentTools/toolfile.c](plugins/AgentTools/toolfile.c)
- [plugins/AgentTools/toolfind.c](plugins/AgentTools/toolfind.c)
- [plugins/AgentTools/toolgpu.c](plugins/AgentTools/toolgpu.c)
- [plugins/AgentTools/toolhndl.c](plugins/AgentTools/toolhndl.c)
- [plugins/AgentTools/toolimg.c](plugins/AgentTools/toolimg.c)
- [plugins/AgentTools/toolmem.c](plugins/AgentTools/toolmem.c)
- [plugins/AgentTools/toolmod.c](plugins/AgentTools/toolmod.c)
- [plugins/AgentTools/toolnet.c](plugins/AgentTools/toolnet.c)
- [plugins/AgentTools/toolpe.c](plugins/AgentTools/toolpe.c)
- [plugins/AgentTools/toolproc.c](plugins/AgentTools/toolproc.c)
- [plugins/AgentTools/tools.c](plugins/AgentTools/tools.c)
- [plugins/AgentTools/toolstart.c](plugins/AgentTools/toolstart.c)
- [plugins/AgentTools/toolsvc.c](plugins/AgentTools/toolsvc.c)
- [plugins/AgentTools/toolsys.c](plugins/AgentTools/toolsys.c)
- [plugins/AgentTools/tooltask.c](plugins/AgentTools/tooltask.c)
- [plugins/AgentTools/toolthrd.c](plugins/AgentTools/toolthrd.c)
- [plugins/AgentTools/toolwnd.c](plugins/AgentTools/toolwnd.c)

</details>



This page documents the **AgentTools (MCP) plugin**'s core action schema (`AT_ACTION`) and its implementation of per-domain tool handlers within System Informer. It covers the structure and semantics of the `AT_ACTION` schema, security tiers, consent classes, target kinds, batching and pagination, and detailed explanations of the key tool handler modules responsible for executing actions across domain objects such as processes, threads, services, modules, memory, handles, disks, GPUs, networks, PE images, files, and windows.

---

## 1. Action Schema (`AT_ACTION`)

The `AT_ACTION` enumeration defines the universe of actions exposed by the AgentTools plugin to external AI agents over the Model Context Protocol (MCP). Each action maps to a specific capability, data query, or control operation in System Informer `[plugins/AgentTools/agenttools.h:72-202]()`.

### Key Structures

- **`AT_ACTION`** (enum): Enumerates supported actions, ranging from `AtActionConnect` to process, thread, service, disk, network, system, and file operations, terminating at `AtActionMaximum` `[plugins/AgentTools/agenttools.h:72-202]()`.
- **`AT_ACTION_INFO`** (struct): Defines metadata for each action, including its security tier, consent class, target kind, required target access mask, confirmation settings, and audit strings `[plugins/AgentTools/agenttools.h:224-235]()`.

Title: Action Schema Relations
```mermaid
classDiagram
    class AT_ACTION_INFO {
      +AT_ACTION Action
      +AT_TIER Tier
      +AT_CONSENT_CLASS Class
      +AT_TARGET_KIND TargetKind
      +ACCESS_MASK TargetAccess
      +PWSTR ConfirmSetting
      +PWSTR Verb
      +PWSTR Headline
      +PWSTR AuditName
    }

    class AT_ACTION {
      <<enumeration>>
      AtActionConnect
      AtActionListProcesses
      AtActionGetProcess
      AtActionSuspendProcess
      AtActionMaximum
    }

    class AT_TIER {
      <<enumeration>>
      AtTierRead
      AtTierSensitiveRead
      AtTierWrite
      AtTierNetworkEgress
    }

    class AT_CONSENT_CLASS {
      <<enumeration>>
      AtConsentClassNone
      AtConsentClassHandleNames
      AtConsentClassThreadStacks
      AtConsentClassProcessMemory
    }

    class AT_TARGET_KIND {
      <<enumeration>>
      AtTargetNone
      AtTargetProcess
      AtTargetThread
      AtTargetService
      AtTargetHandle
      AtTargetConnection
      AtTargetDevice
    }

    AT_ACTION_INFO --> AT_ACTION
    AT_ACTION_INFO --> AT_TIER
    AT_ACTION_INFO --> AT_CONSENT_CLASS
    AT_ACTION_INFO --> AT_TARGET_KIND
```

This static schema is initialized in `plugins/AgentTools/schema.c` (`AtActionInfo` array) and declared in `plugins/AgentTools/agenttools.h` `[plugins/AgentTools/schema.c:14-125](), [plugins/AgentTools/agenttools.h:64-235]()`.

### Security Tiers (`AT_TIER`)

- **`AtTierRead`**: Read-only, non-sensitive data queries `[plugins/AgentTools/agenttools.h:64-70]()`.
- **`AtTierSensitiveRead`**: Sensitive data reads requiring higher privileges or specific consent `[plugins/AgentTools/agenttools.h:64-70]()`.
- **`AtTierWrite`**: State-changing or control operations `[plugins/AgentTools/agenttools.h:64-70]()`.
- **`AtTierNetworkEgress`**: Network transmission or data exfiltration actions `[plugins/AgentTools/agenttools.h:64-70]()`.

### Consent Classes (`AT_CONSENT_CLASS`)

Determine the level of user consent needed, ranging from `AtConsentClassNone` to explicit consent for sensitive objects like handle names (`AtConsentClassHandleNames`), thread stacks (`AtConsentClassThreadStacks`), or process memory (`AtConsentClassProcessMemory`) `[plugins/AgentTools/agenttools.h:204-211]()`.

### Target Kinds (`AT_TARGET_KIND`)

Specifies the entity type addressed by an action, such as `AtTargetProcess`, `AtTargetThread`, `AtTargetService`, `AtTargetHandle`, `AtTargetConnection`, `AtTargetDevice`, or `AtTargetNone` for global/system-wide requests `[plugins/AgentTools/agenttools.h:213-222]()`.

Sources: `plugins/AgentTools/agenttools.h:64-235](), [plugins/AgentTools/schema.c:14-125]()`

---

## 2. Batching, Pagination, and Security

The plugin supports optional parameters (such as limits, offsets, or timeouts) interpreted by individual tool handlers to slice dataset returns and implement pagination. 

Security validation is enforced across multiple layers during dispatch:
1. Validating the required `AT_TIER` for the action `[plugins/AgentTools/tools.c:231-233]()`.
2. Checking user consent based on the action's `AT_CONSENT_CLASS`.
3. Verifying object access permissions (`TargetAccess`) on target handles and processes.
4. Confirming process elevation and kernel driver availability (`KsiLevel`, `PhGetOwnTokenAttributes`) `[plugins/AgentTools/tools.c:145-160]()`.
5. Emitting error hints in structured responses via helper routines like `AtAddErrorHints` `[plugins/AgentTools/tools.c:140-193]()`.

Error handling is centralized in `plugins/AgentTools/tools.c` using functions like `AtSetToolError`, `AtSetToolStatusError`, and `AtAddErrorHints` `[plugins/AgentTools/tools.c:14-62, 140-193]()`.

Sources: `plugins/AgentTools/tools.c:14-193, 231-233]()`

---

## 3. Tool Handlers Overview

Tool handlers partition execution across domain-specific files. Each module parses inputs, queries System Informer data structures, formats JSON outcomes, and enforces security constraints.

| Domain | Tool Handler File | Key Actions Handled |
| :--- | :--- | :--- |
| **Process** | `toolproc.c` `[plugins/AgentTools/toolproc.c:1-12]()` | Listing processes, getting process details, history, modules, threads, handles, memory regions, tokens, and windows `[plugins/AgentTools/schema.c:21-72]()`. |
| **Thread** | `toolthrd.c` `[plugins/AgentTools/toolthrd.c:1-12]()` | Thread suspension, resumption, termination, stack walking, wait chain analysis `[plugins/AgentTools/schema.c:108-111]()`. |
| **Service** | `toolsvc.c` `[plugins/AgentTools/toolsvc.c:1-12]()` | Service listing, configuration updates, start, stop, pause, continue, and restart `[plugins/AgentTools/schema.c:131-138]()`. |
| **Module** | `toolmod.c` | Module enumeration and symbol resolution. |
| **Memory** | `toolmem.c` | Reading and searching process virtual memory regions `[plugins/AgentTools/schema.c:199-200]()`. |
| **Handle** | `toolhndl.c` | Querying handle details and searching object handles system-wide `[plugins/AgentTools/schema.c:104, 110]()`. |
| **Disk** | `tooldisk.c` | Disk identity, performance metrics, and health information `[plugins/AgentTools/schema.c:140-142]()`. |
| **GPU** | `toolgpu.c` | GPU usage statistics, adapter enumeration, and process-level GPU metrics `[plugins/AgentTools/schema.c:154-156]()`. |
| **Network** | `toolnet.c` | Network adapters, routing, connection listing, and connection termination `[plugins/AgentTools/schema.c:144-150]()`. |
| **PE Image** | `toolpe.c` `[plugins/AgentTools/toolpe.c:1-12]()` | PE header parsing, signature verification, export/import enumeration, hashes `[plugins/AgentTools/schema.c:190-192]()`. |
| **File** | `toolfile.c` | File usage, scan results, hash lookups, and signature checks. |
| **Window** | `toolwnd.c` | Desktop window enumeration, window state changes, and closing windows `[plugins/AgentTools/schema.c:74-88]()`. |

Sources: `plugins/AgentTools/schema.c:21-200](), [plugins/AgentTools/toolproc.c:1-12](), [plugins/AgentTools/toolthrd.c:1-12](), [plugins/AgentTools/toolsvc.c:1-12](), [plugins/AgentTools/toolpe.c:1-12]()`

---

## 4. Data Flow and Key Implementations

### Action Execution Flow

1. **Input Reception**: An MCP request arrives containing an action name and JSON arguments.
2. **Action Lookup**: The string action identifier is mapped to an `AT_ACTION` enum via `AtFindTool` in `tools.c` `[plugins/AgentTools/tools.c:259-262]()`.
3. **Security Validation**: Access tiers, user consent, driver presence, and elevation requirements are checked against `AT_ACTION_INFO` `[plugins/AgentTools/tools.c:140-193, 231-233]()`.
4. **Dispatch**: Control transfers to the corresponding domain handler (e.g., `toolproc.c`, `toolthrd.c`, `toolsvc.c`).
5. **Data Acquisition**: The handler queries kernel/user-mode data providers or performs OS API calls.
6. **Serialization**: Results are serialized into JSON objects or arrays.
7. **Response Delivery**: Formatted JSON data or standard error envelopes are returned to the MCP caller `[plugins/AgentTools/tools.c:14-30]()`.

Sources: `plugins/AgentTools/tools.c:14-30, 140-193, 259-262]()`

---

## 5. Selected Tool Handler Details

### 5.1 Process Tool Handler (`toolproc.c`)
- Implements process listing, detail retrieval, environment parsing, and process mitigations `[plugins/AgentTools/schema.c:21-48]()`.
- Constructs JSON rows for processes containing PIDs, sequence numbers, parent PIDs, user accounts, session IDs, CPU/memory usage counters, and thread/handle counts `[plugins/AgentTools/toolproc.c:86-113]()`.
- Supports optional signature verification and known process command-line parsing `[plugins/AgentTools/toolproc.c:109-111, 158-202]()`.

### 5.2 Thread Tool Handler (`toolthrd.c`)
- Implements thread operations (suspend, resume, terminate, cancel I/O) `[plugins/AgentTools/schema.c:126-129]()`.
- Resolves thread states, wait reasons, start addresses, stack frames, and symbol resolution levels `[plugins/AgentTools/toolthrd.c:18-97, 193-238]()`.
- Integrates with the symbol provider subsystem (`PhCreateSymbolProvider`) to walk and symbolicate thread stacks `[plugins/AgentTools/toolthrd.c:99-112]()`.

### 5.3 Service Tool Handler (`toolsvc.c`)
- Manages Windows services (`AtActionListServices`, `AtActionGetService`, `AtActionStartService`, `AtActionStopService`, etc.) `[plugins/AgentTools/schema.c:131-138]()`.
- Enforces description length limits (`AT_SERVICE_DESCRIPTION_MAXIMUM`) and validates start type mappings (`AtParseServiceStartType`) `[plugins/AgentTools/toolsvc.c:16-48]()`.
- Serializes service properties, including accepted controls, state, binary paths, and verification results `[plugins/AgentTools/toolsvc.c:138-197]()`.

Sources: `plugins/AgentTools/toolproc.c:86-202](), [plugins/AgentTools/toolthrd.c:18-238](), [plugins/AgentTools/toolsvc.c:16-197]()`

---

## 6. Diagram: Natural Language Space to Code Entity Space Mapping

This diagram maps high-level domain concepts to their underlying implementation files, enums, and dispatch functions.

Title: DomainToCodeMapping
```mermaid
graph TD
    subgraph "Natural Language Space"
        PROCESS["Process"]
        THREAD["Thread"]
        SERVICE["Service"]
        HANDLE["Handle"]
        MODULE["Module"]
        MEMORY["Memory"]
        DISK["Disk"]
        GPU["GPU"]
        NETWORK["Network"]
        PE["PE Image"]
        FILE["File"]
        WINDOW["Window"]
    end

    subgraph "Code Entity Space"
        TOOLPROC["toolproc.c"]
        TOOLTHRD["toolthrd.c"]
        TOOL_SVC["toolsvc.c"]
        TOOLHNDL["toolhndl.c"]
        TOOLMOD["toolmod.c"]
        TOOLMEM["toolmem.c"]
        TOOLDISK["tooldisk.c"]
        TOOLGPU["toolgpu.c"]
        TOOLNET["toolnet.c"]
        TOOLPE["toolpe.c"]
        TOOLFILE["toolfile.c"]
        TOOLWND["toolwnd.c"]

        ENUM_AT_ACTION["AT_ACTION enum (agenttools.h)"]
        STRUCT_AT_ACTION_INFO["AT_ACTION_INFO struct (schema.c)"]
        FUNC_AT_FIND_TOOL["AtFindTool() (tools.c)"]
        FUNC_AT_SET_ERROR["AtSetToolError() (tools.c)"]
    end

    PROCESS -->|Handled by| TOOLPROC
    THREAD -->|Handled by| TOOLTHRD
    SERVICE -->|Handled by| TOOL_SVC
    HANDLE -->|Handled by| TOOLHNDL
    MODULE -->|Handled by| TOOLMOD
    MEMORY -->|Handled by| TOOLMEM
    DISK -->|Handled by| TOOLDISK
    GPU -->|Handled by| TOOLGPU
    NETWORK -->|Handled by| TOOLNET
    PE -->|Handled by| TOOLPE
    FILE -->|Handled by| TOOLFILE
    WINDOW -->|Handled by| TOOLWND

    ENUM_AT_ACTION --> STRUCT_AT_ACTION_INFO
    STRUCT_AT_ACTION_INFO --> FUNC_AT_FIND_TOOL
    FUNC_AT_FIND_TOOL -->|Dispatches action| TOOLPROC
    FUNC_AT_FIND_TOOL -->|Dispatches action| TOOLTHRD
    FUNC_AT_FIND_TOOL -->|Dispatches action| TOOL_SVC
    FUNC_AT_SET_ERROR --> TOOLPROC
    FUNC_AT_SET_ERROR --> TOOLTHRD
    FUNC_AT_SET_ERROR --> TOOL_SVC
```

Sources: `plugins/AgentTools/schema.c:1-125](), [plugins/AgentTools/tools.c:1-262](), [plugins/AgentTools/toolproc.c:1-12](), [plugins/AgentTools/toolthrd.c:1-12](), [plugins/AgentTools/toolsvc.c:1-12]()`

---

## 7. Diagram: Action Handling Data Flow

This sequence diagram illustrates the processing pipeline from an incoming MCP client request through validation and domain handler dispatch.

Title: ActionHandlingSequence
```mermaid
sequenceDiagram
    participant Client as MCP Client
    participant AgentTools as AgentTools Plugin (mcp.c / server.c)
    participant Core as System Informer Core / phlib
    participant ToolProc as toolproc.c
    participant ToolThrd as toolthrd.c
    participant ToolSvc as toolsvc.c

    Client->>AgentTools: "Send MCP request (action + args)"
    AgentTools->>AgentTools: "Parse action string and call AtFindTool()"
    AgentTools->>AgentTools: "Validate access tier, consent, elevation"
    AgentTools->>AgentTools: "Validate and parse arguments"
    alt TargetKind == Process
        AgentTools->>ToolProc: "Dispatch to process handler"
        ToolProc->>Core: "Query internal data / NT APIs"
        Core-->>ToolProc: "Return process items"
        ToolProc->>AgentTools: "JSON result or error"
    else TargetKind == Thread
        AgentTools->>ToolThrd: "Dispatch to thread handler"
        ToolThrd->>Core: "Query thread state / stack walk"
        Core-->>ToolThrd: "Return thread info"
        ToolThrd->>AgentTools: "JSON response"
    else TargetKind == Service
        AgentTools->>ToolSvc: "Dispatch to service handler"
        ToolSvc->>Core: "Query SCM / service status"
        Core-->>ToolSvc: "Return service items"
        ToolSvc->>AgentTools: "Response"
    end
    AgentTools->>Client: "MCP response (JSON result or error)"
```

Sources: `plugins/AgentTools/tools.c:14-262](), [plugins/AgentTools/toolproc.c:86-113](), [plugins/AgentTools/toolthrd.c:240-265](), [plugins/AgentTools/toolsvc.c:161-197]()`

---

## 8. References

- `plugins/AgentTools/agenttools.h` — Defines `AT_ACTION`, tiers, consent classes, target kinds, and `AT_ACTION_INFO` `[plugins/AgentTools/agenttools.h:64-235]()`
- `plugins/AgentTools/schema.c` — Static `AtActionInfo` metadata array `[plugins/AgentTools/schema.c:14-125]()`
- `plugins/AgentTools/tools.c` — Common tool utility functions, error management, and policy lookups `[plugins/AgentTools/tools.c:14-262]()`
- `plugins/AgentTools/toolproc.c` — Process domain handler implementation `[plugins/AgentTools/toolproc.c:86-202]()`
- `plugins/AgentTools/toolthrd.c` — Thread domain handler and stack walking implementation `[plugins/AgentTools/toolthrd.c:18-238]()`
- `plugins/AgentTools/toolsvc.c` — Service domain handler and configuration tools `[plugins/AgentTools/toolsvc.c:16-197]()`

Sources: `plugins/AgentTools/agenttools.h:64-235](), [plugins/AgentTools/schema.c:14-125](), [plugins/AgentTools/tools.c:14-262](), [plugins/AgentTools/toolproc.c:86-202](), [plugins/AgentTools/toolthrd.c:18-238](), [plugins/AgentTools/toolsvc.c:16-197]()`

---

# Page: MCP Server, Consent, and Snapshots

# MCP Server, Consent, and Snapshots

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [plugins/AgentTools/AgentTools.vcxproj](plugins/AgentTools/AgentTools.vcxproj)
- [plugins/AgentTools/AgentTools.vcxproj.filters](plugins/AgentTools/AgentTools.vcxproj.filters)
- [plugins/AgentTools/CMakeLists.txt](plugins/AgentTools/CMakeLists.txt)
- [plugins/AgentTools/agenttools.h](plugins/AgentTools/agenttools.h)
- [plugins/AgentTools/consent.c](plugins/AgentTools/consent.c)
- [plugins/AgentTools/main.c](plugins/AgentTools/main.c)
- [plugins/AgentTools/mcp.c](plugins/AgentTools/mcp.c)
- [plugins/AgentTools/schema.c](plugins/AgentTools/schema.c)
- [plugins/AgentTools/server.c](plugins/AgentTools/server.c)
- [plugins/AgentTools/target.c](plugins/AgentTools/target.c)
- [plugins/AgentTools/tooldev.c](plugins/AgentTools/tooldev.c)
- [plugins/AgentTools/toolmem.c](plugins/AgentTools/toolmem.c)
- [plugins/AgentTools/toolmod.c](plugins/AgentTools/toolmod.c)
- [plugins/AgentTools/toolnet.c](plugins/AgentTools/toolnet.c)
- [plugins/AgentTools/toolpe.c](plugins/AgentTools/toolpe.c)
- [plugins/AgentTools/toolproc.c](plugins/AgentTools/toolproc.c)
- [plugins/AgentTools/tools.c](plugins/AgentTools/tools.c)
- [plugins/AgentTools/toolstart.c](plugins/AgentTools/toolstart.c)
- [plugins/AgentTools/toolsvc.c](plugins/AgentTools/toolsvc.c)
- [plugins/AgentTools/toolsys.c](plugins/AgentTools/toolsys.c)
- [plugins/AgentTools/toolthrd.c](plugins/AgentTools/toolthrd.c)
- [plugins/AgentTools/toolwnd.c](plugins/AgentTools/toolwnd.c)

</details>



## Purpose and Scope

This section documents the implementation of the **named-pipe IPC server**, **MCP message handling**, **consent gating and session policies**, **target resolution with sequence numbers**, **event monitoring**, and **snapshot caching** inside the AgentTools plugin (`plugins/AgentTools/`) of System Informer. These subsystems establish a secure, controlled, and high-performance conduit for AI agents to interact with system diagnostic tools via the Model Context Protocol (MCP).

Sources: `plugins/AgentTools/agenttools.h:1-235` [plugins/AgentTools/agenttools.h:1-235]()

---

## 1. Named-Pipe IPC Server (MCP Server)

### Design Overview

The MCP server initializes a session-aware named-pipe IPC endpoint (`plugins/AgentTools/server.c:178-198`) that handles inbound client connections (`PAT_CONNECTION` states). Each client connection runs asynchronously, exchanging JSON-RPC messages framed over the named pipe (`plugins/AgentTools/server.c:50-74`).

### Pipe Security Descriptor and Integrity Controls

To prevent unauthorized or low-integrity access, `AtpCreatePipeSecurityDescriptor()` builds a custom security descriptor (`plugins/AgentTools/server.c:76-176`). It configures:
- Access control entries (ACEs) restricting interaction to the current user's security identifier (SID) or logon SID (`plugins/AgentTools/server.c:101-111`).
- Mandatory integrity labels (`AtpMediumLabelSid` or `AtpLowLabelSid`) (`plugins/AgentTools/server.c:114-114`).
- Optional sandboxed client access via the `S-1-15-2-1` (`ALL APPLICATION PACKAGES`) SID when `AllowSandboxedClients` is enabled (`plugins/AgentTools/server.c:38-45`, `plugins/AgentTools/server.c:137-148`).

### Pipe Naming and Lifecycle

Pipe names are partitioned by Windows session ID and elevation status (`plugins/AgentTools/server.c:178-198`):
- Non-elevated: `\\.\pipe\SystemInformer-SessionX`
- Elevated: `\\.\pipe\SystemInformer-Protected-SessionX`

`AtpCreatePipeInstance()` creates individual pipe instances for listening (`plugins/AgentTools/server.c:200-204`), while `AtpConnectionDeleteProcedure()` handles cleanup of closed connection blocks (`plugins/AgentTools/server.c:50-74`).

Sources: `plugins/AgentTools/server.c:1-204` [plugins/AgentTools/server.c:1-204]()

---

## 2. MCP Message Handling and Serialization

### JSON-RPC Framing and Helpers

Communication over the named pipe follows JSON-RPC 2.0 conventions adapted for MCP. File `plugins/AgentTools/mcp.c` provides extensive helper routines:
- `AtpSerialize()` converts internal JSON objects into UTF-8 byte streams (`plugins/AgentTools/mcp.c:145-150`).
- `AtpParseLiteral()` parses inbound JSON buffers into parser trees (`plugins/AgentTools/mcp.c:152-162`).
- `AtpSendError()` and `AtpSendLine()` handle transport-level framing and standard error codes (such as `AT_JSONRPC_INVALID_REQUEST`, `AT_JSONRPC_METHOD_NOT_FOUND`, etc.) (`plugins/AgentTools/mcp.c:235-266`).

### Protocol Versioning and Capabilities

The server negotiates protocol versions (`AT_MODERN_PROTOCOL_VERSION`, legacy array checks) and exposes server metadata (`AtpCreateServerInfo()`) along with capability descriptors (`AtpCreateCapabilities()`, advertising tool, resource, and prompt change notifications) (`plugins/AgentTools/mcp.c:14-233`).

Sources: `plugins/AgentTools/mcp.c:1-266` [plugins/AgentTools/mcp.c:1-266]()

---

## 3. Consent Gating and Session Policies

### Consent Lifecycle and Queuing

Sensitive operations and initial connections are gated by user consent (`plugins/AgentTools/consent.c:1-258`). Consent requests are represented by `AT_CONSENT_REQUEST` structures (`plugins/AgentTools/consent.c:14-47`) and managed serially through a dedicated work queue (`AtpConsentWorkQueue`) (`plugins/AgentTools/consent.c:49-74`).

### Requester Validation and Signer Checking

Before prompting the user, `AtpEnsureLauncherVerified()` inspects the cryptographic signature of the requesting launcher executable using `PhVerifyFile()`, sanitizing display strings for presentation in the consent UI (`plugins/AgentTools/consent.c:147-178`).

Sources: `plugins/AgentTools/consent.c:1-258` [plugins/AgentTools/consent.c:1-258]()

---

## 4. Target Resolution with Sequence Numbers

### Purpose and Mechanics

To protect against stale handles and PID/TID reuse by the kernel, target resolution maps JSON parameters (such as `pid` and `process_sequence_number`) to verified kernel/user objects. 

- `AtResolveProcessTarget()` cross-references requested process IDs with active `PH_PROCESS_ITEM` records and sequence numbers, opening a live handle only after confirming identity validity.
- `AtpResolveThreadTarget()` builds upon process resolution to validate thread identifiers and states.

Sources: `plugins/AgentTools/target.c:1-202` [plugins/AgentTools/target.c:1-202](), `plugins/AgentTools/toolproc.c:75-113` [plugins/AgentTools/toolproc.c:75-113]()

---

## 5. Event Monitoring and Snapshot Caching

### Event Subscriptions

Event monitors hook into System Informer's provider notifications (such as process creation, exit, and module loads) to asynchronously update connected MCP clients via capability change flags (`listChanged`) (`plugins/AgentTools/mcp.c:218-233`).

### Snapshot Caching

To reduce latency during heavy diagnostics, `snapshot.c` caches point-in-time snapshots of system state. Tool handlers query these cached views rather than repeatedly invoking expensive native enumeration APIs.

Sources: `plugins/AgentTools/snapshot.c:1-100` [plugins/AgentTools/snapshot.c:1-100](), `plugins/AgentTools/events.c:1-100` [plugins/AgentTools/events.c:1-100]()

---

## Diagrams

### Diagram: MCP Client Request and Consent Flow

```mermaid
sequenceDiagram
    participant Client as "MCPClient"
    participant Server as "AtpCreatePipeInstance"
    participant Conn as "PAT_CONNECTION"
    participant Consent as "AtConsentInitialize"
    participant Tool as "AtFindTool"

    Client->>Server: "ConnectNamedPipe"
    Server->>Conn: "AtpConnectionDeleteProcedure"
    Client->>Conn: "SimcpMcp JSON-RPC Request"
    Conn->>Consent: "AtpEnsureLauncherVerified"
    alt Consent Required
        Consent->>Consent: "AtpConsentWorkQueue"
        Consent-->>Conn: "User Approval / Denial"
    end
    Conn->>Tool: "Dispatch Tool Handler"
    Tool-->>Client: "AtpSendLine Response"
```

Sources: `plugins/AgentTools/server.c:1-204` [plugins/AgentTools/server.c:1-204](), `plugins/AgentTools/consent.c:1-258` [plugins/AgentTools/consent.c:1-258]()

### Diagram: Architecture of AgentTools IPC and Consent Subsystems

```mermaid
graph TD
    Pipe["Named Pipe IPC Server <br> server.c"] --> Conn["PAT_CONNECTION <br> server.c"]
    Conn --> MCP["MCP Message Parser <br> mcp.c"]
    MCP --> Consent["Consent WorkQueue <br> consent.c"]
    Consent --> Target["Target Resolver <br> target.c"]
    Target --> Tool["Tool Handlers <br> tools.c"]
    Tool --> Snapshot["Snapshot Cache <br> snapshot.c"]
```

Sources: `plugins/AgentTools/server.c:1-204` [plugins/AgentTools/server.c:1-204](), `plugins/AgentTools/consent.c:1-258` [plugins/AgentTools/consent.c:1-258](), `plugins/AgentTools/target.c:1-202` [plugins/AgentTools/target.c:1-202]()

---

## Sources

- `plugins/AgentTools/agenttools.h:1-235` [plugins/AgentTools/agenttools.h:1-235]()
- `plugins/AgentTools/server.c:1-204` [plugins/AgentTools/server.c:1-204]()
- `plugins/AgentTools/mcp.c:1-266` [plugins/AgentTools/mcp.c:1-266]()
- `plugins/AgentTools/consent.c:1-258` [plugins/AgentTools/consent.c:1-258]()
- `plugins/AgentTools/target.c:1-202` [plugins/AgentTools/target.c:1-202]()
- `plugins/AgentTools/toolproc.c:75-113` [plugins/AgentTools/toolproc.c:75-113]()

---

# Page: Tools

# Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tools/peview/include/peview.h](tools/peview/include/peview.h)
- [tools/peview/peprp.c](tools/peview/peprp.c)
- [tools/peview/peprpwnd.c](tools/peview/peprpwnd.c)
- [tools/peview/peview.rc](tools/peview/peview.rc)
- [tools/peview/peview.vcxproj](tools/peview/peview.vcxproj)
- [tools/peview/peview.vcxproj.filters](tools/peview/peview.vcxproj.filters)
- [tools/peview/resource.h](tools/peview/resource.h)
- [tools/peview/settings.c](tools/peview/settings.c)
- [tools/simcp/CMakeLists.txt](tools/simcp/CMakeLists.txt)
- [tools/simcp/envelope.c](tools/simcp/envelope.c)
- [tools/simcp/envelope.h](tools/simcp/envelope.h)
- [tools/simcp/include/simcp.h](tools/simcp/include/simcp.h)
- [tools/simcp/main.c](tools/simcp/main.c)
- [tools/simcp/pending.c](tools/simcp/pending.c)
- [tools/simcp/pending.h](tools/simcp/pending.h)
- [tools/simcp/simcp.vcxproj](tools/simcp/simcp.vcxproj)

</details>



System Informer includes a suite of standalone tools designed to support specialized tasks such as binary analysis and build orchestration. These tools operate independently from the main System Informer application and provide functionalities ranging from detailed PE/ELF file inspection to automated build and packaging workflows, as well as an MCP broker facilitating interprocess communication for AI agents.

---

## Overview

System Informer ships with the following primary standalone tools under the `tools/` directory:

| Tool                 | Location                 | Purpose                                   | Primary Use Case                              |
|----------------------|--------------------------|-------------------------------------------|-----------------------------------------------|
| **PE Viewer**         | `tools/peview/`          | PE/ELF file inspection and analysis       | Exploring executable binaries, debugging symbols, and image properties |
| **Custom Build Tool** | `tools/CustomBuildTool/` | Build orchestration, packaging, and deployment | Automating multi-architecture builds, SDK generation, signing, and CI/CD integration |
| **simcp MCP Broker**  | `tools/simcp/`           | Stdio-to-named-pipe MCP broker            | Broker for Model Context Protocol (MCP) clients to connect to the AgentTools server |

- The **PE Viewer** provides a comprehensive user interface to view and analyze Portable Executable (PE) and ELF files. For details, see [PE Viewer](#7.1).
- The **Custom Build Tool** is a modern C# .NET command-line application that automates the entire System Informer build lifecycle. For details, see [Custom Build Tool](#7.2).
- The **simcp MCP Broker** (`simcp.exe`) acts as a bridge converting standard input/output streams into named pipe communication for MCP clients. For details, see [simcp MCP Broker](#7.3).

Sources: `tools/peview/include/peview.h:1-315](), [tools/simcp/main.c:1-50]()

---

## Tool Locations and Entry Points

Each tool maintains a dedicated entry point mapping natural language startup concepts to concrete code entities across the source tree.

Title: Tool Execution Architecture
```mermaid
graph TB
    subgraph "Natural Language Space"
        PEViewer["PE Viewer Startup"]
        BuildTool["Custom Build Tool Orchestrator"]
        MCPBroker["simcp MCP Broker"]
    end

    subgraph "Code Entity Space"
        WinMainFunc["tools/peview/main.c: wWinMain()"]
        ProgMain["tools/CustomBuildTool/Program.cs: Main()"]
        SimcpMainFunc["tools/simcp/main.c: main()"]
    end

    PEViewer --> WinMainFunc
    BuildTool --> ProgMain
    MCPBroker --> SimcpMainFunc

    style PEViewer fill:#f5f5f5
    style BuildTool fill:#f5f5f5
    style MCPBroker fill:#f5f5f5
    style WinMainFunc fill:#f5f5f5
    style ProgMain fill:#f5f5f5
    style SimcpMainFunc fill:#f5f5f5
```

- **PE Viewer**: The application entry point is defined in `tools/peview/main.c`, which coordinates window initialization and property context setup via `wWinMain()`.
- **Custom Build Tool**: Initialized via the asynchronous `Main` entry point in `tools/CustomBuildTool/Program.cs`.
- **simcp MCP Broker**: Initialized via standard entry points in `tools/simcp/main.c`, managing process stdio routing.

Sources: `tools/peview/main.c:1-50](), [tools/simcp/main.c:1-40]()

---

## PE Viewer

The **PE Viewer** (`tools/peview/`) is a graphical application dedicated to deep inspection of Portable Executable (PE), ELF, PDB, and static library files. It leverages `phlib` image mapping facilities (`PH_MAPPED_IMAGE`) and modular property pages to render structural headers, sections, exports, imports, and debug data.

Title: PE Property Mapping and Dispatch
```mermaid
graph TB
    subgraph "Code Modules"
        PeProp["tools/peview/peprp.c: PvPeProperties()"]
        WindowProc["tools/peview/peprpwnd.c: PvLayoutTabWindow()"]
        Settings["tools/peview/settings.c: PvAddDefaultSettings()"]
    end

    subgraph "Analysis Subsystems"
        MappedImage["PH_MAPPED_IMAGE structure"]
        SymbolProvider["PPH_SYMBOL_PROVIDER"]
    end

    PeProp --> MappedImage
    PeProp --> SymbolProvider
    WindowProc --> PeProp
    Settings --> PeProp

    style PeProp fill:#f5f5f5
    style WindowProc fill:#f5f5f5
    style Settings fill:#f5f5f5
    style MappedImage fill:#f5f5f5
    style SymbolProvider fill:#f5f5f5
```

For complete coverage of headers, sections, imports, exports, resources, CLR metadata, debug info, and symbol viewing features, see [PE Viewer](#7.1).

Sources: `tools/peview/peprp.c:1-120](), [tools/peview/peprpwnd.c:15-100](), [tools/peview/settings.c:16-50]()

---

## Custom Build Tool

The **Custom Build Tool** (`tools/CustomBuildTool/`) is a C# .NET build automation utility responsible for compiling System Informer solutions, generating SDK headers, signing binaries, creating setup packages, and orchestrating CI/CD pipelines.

For details on solution building, dynamic configuration generation (`kphdyn.xml`), packaging, and signing, see [Custom Build Tool](#7.2).

Sources: `tools/peview/peview.vcxproj:1-60]()

---

## simcp MCP Broker

The **simcp MCP Broker** (`tools/simcp/`) provides transport translation between standard I/O streams and named pipes for Model Context Protocol (MCP) integration with AgentTools.

Title: simcp Message and Envelope Routing
```mermaid
graph TB
    subgraph "Broker Parsing Code"
        ParseEnv["tools/simcp/envelope.c: SimcpParseEnvelope()"]
        RewriteId["tools/simcp/envelope.c: SimcpRewriteEnvelopeId()"]
        PendingTbl["tools/simcp/pending.c: SimcpAddPending()"]
    end

    subgraph "Execution Logic"
        MainLoop["tools/simcp/main.c: SimcpWriteAll()"]
    end

    MainLoop --> ParseEnv
    ParseEnv --> RewriteId
    ParseEnv --> PendingTbl

    style ParseEnv fill:#f5f5f5
    style RewriteId fill:#f5f5f5
    style PendingTbl fill:#f5f5f5
    style MainLoop fill:#f5f5f5
```

- **Envelope Framing**: `SimcpParseEnvelope()` in `tools/simcp/envelope.c` parses incoming JSON-RPC messages to identify request methods, IDs, and protocol versions.
- **Pending Requests**: `SimcpAddPending()` in `tools/simcp/pending.c` tracks active requests using internal hash tables.

For full details on envelope framing protocols, pending request management, and agent connectivity, see [simcp MCP Broker](#7.3).

Sources: `tools/simcp/main.c:1-50](), [tools/simcp/envelope.c:1-40](), [tools/simcp/pending.c:44-60]()

---

## Other Utilities and Related Code

For information on other standalone utilities (`CustomSignTool`, `CustomCmdTool`, `CustomStartTool`, `GenerateZw`, and tests) as well as third-party code integration, see [Other Utilities and Third-Party Code](#7.4).

Sources: `tools/peview/peview.vcxproj.filters:1-40]()

---

**For detailed information, consult the dedicated child pages:**

- [PE Viewer](#7.1)  
- [Custom Build Tool](#7.2)  
- [simcp MCP Broker](#7.3)  
- [Other Utilities and Third-Party Code](#7.4)

---

# Page: PE Viewer

# PE Viewer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.editorconfig](.editorconfig)
- [SystemInformer/SystemInformer.manifest](SystemInformer/SystemInformer.manifest)
- [SystemInformer/chcol.c](SystemInformer/chcol.c)
- [SystemInformer/chproc.c](SystemInformer/chproc.c)
- [tools/CustomBuildTool/app.manifest](tools/CustomBuildTool/app.manifest)
- [tools/CustomCmdTool/app.manifest](tools/CustomCmdTool/app.manifest)
- [tools/CustomSetupTool/app.manifest](tools/CustomSetupTool/app.manifest)
- [tools/CustomSignTool/CustomSignTool.manifest](tools/CustomSignTool/CustomSignTool.manifest)
- [tools/CustomStartTool/app.manifest](tools/CustomStartTool/app.manifest)
- [tools/peview/appmanifest.c](tools/peview/appmanifest.c)
- [tools/peview/attributes.c](tools/peview/attributes.c)
- [tools/peview/cfgprp.c](tools/peview/cfgprp.c)
- [tools/peview/chcol.c](tools/peview/chcol.c)
- [tools/peview/clrprp.c](tools/peview/clrprp.c)
- [tools/peview/clrprptables.c](tools/peview/clrprptables.c)
- [tools/peview/clrtableimportprp.c](tools/peview/clrtableimportprp.c)
- [tools/peview/clrtableimports.cpp](tools/peview/clrtableimports.cpp)
- [tools/peview/debugprp.c](tools/peview/debugprp.c)
- [tools/peview/expprp.c](tools/peview/expprp.c)
- [tools/peview/hashprp.c](tools/peview/hashprp.c)
- [tools/peview/impprp.c](tools/peview/impprp.c)
- [tools/peview/include/peview.h](tools/peview/include/peview.h)
- [tools/peview/layout.c](tools/peview/layout.c)
- [tools/peview/ldprp.c](tools/peview/ldprp.c)
- [tools/peview/main.c](tools/peview/main.c)
- [tools/peview/misc.c](tools/peview/misc.c)
- [tools/peview/options.c](tools/peview/options.c)
- [tools/peview/pdb.c](tools/peview/pdb.c)
- [tools/peview/pdbprp.c](tools/peview/pdbprp.c)
- [tools/peview/pedirprp.c](tools/peview/pedirprp.c)
- [tools/peview/peheaderprp.c](tools/peview/peheaderprp.c)
- [tools/peview/pepogoprp.c](tools/peview/pepogoprp.c)
- [tools/peview/peprp.c](tools/peview/peprp.c)
- [tools/peview/peprpwnd.c](tools/peview/peprpwnd.c)
- [tools/peview/pesectionprp.c](tools/peview/pesectionprp.c)
- [tools/peview/peview.manifest](tools/peview/peview.manifest)
- [tools/peview/peview.rc](tools/peview/peview.rc)
- [tools/peview/peview.vcxproj](tools/peview/peview.vcxproj)
- [tools/peview/peview.vcxproj.filters](tools/peview/peview.vcxproj.filters)
- [tools/peview/processes.c](tools/peview/processes.c)
- [tools/peview/prpsh.c](tools/peview/prpsh.c)
- [tools/peview/pvtheme.c](tools/peview/pvtheme.c)
- [tools/peview/resource.h](tools/peview/resource.h)
- [tools/peview/resprp.c](tools/peview/resprp.c)
- [tools/peview/richprp.c](tools/peview/richprp.c)
- [tools/peview/secprp.c](tools/peview/secprp.c)
- [tools/peview/settings.c](tools/peview/settings.c)
- [tools/peview/streams.c](tools/peview/streams.c)

</details>



## Purpose and Scope

The **PE Viewer** (`peview.exe`) is a standalone analysis utility included in the System Informer suite, engineered for deep inspection of Portable Executable (PE) binaries, ELF files, PDB debug files, and static libraries (`.lib`). It leverages core routines from `phlib` (`ph.h`, `mapimg.h`, `symprv.h`) to parse headers, data directories, sections, imports, exports, resources, CLR metadata, security certificates, and debugging records without requiring active execution of the target binary.

Sources: [tools/peview/include/peview.h:13-49](), [tools/peview/main.c:94-210]()

---

## Architecture and Initialization Flow

Execution begins in `wWinMain` [tools/peview/main.c:94-108](), which initializes the `phlib` foundation using `PhInitializePhLib` with the title `"PE Viewer"`, sets up exception policies, and creates a unique mutant via `PvInitializeMutant` [tools/peview/main.c:54-92]() to coordinate single-instance or installer interactions. 

The application maps the target binary into memory using `PhLoadMappedImage` (wrapped during file validation) and dispatches processing based on file type or extension (e.g., `.lib`, `.pdb`, or standard PE/ELF images).

```mermaid
graph TD
    Title["wWinMain"] --> Init["PhInitializePhLib"]
    Init --> CheckWow["PhIsExecutingInWow64 Check"]
    CheckWow --> InitGUI["PhGuiSupportInitialization"]
    InitGUI --> InitSettings["PvInitializeSettings"]
    InitSettings --> ParseCmd["PhParseCommandLine"]
    ParseCmd --> FileSelect{File Passed?}
    FileSelect --> |"No"| StartPage["PvShowStartPage"]
    FileSelect --> |"Yes"| MapFile["PhCreateFileWin32 & PhLoadMappedImage"]
    MapFile --> Dispatch{File Type?}
    Dispatch --> |".lib"| LibPrp["PvLibProperties"]
    Dispatch --> |".pdb"| PdbPrp["PvPdbProperties"]
    Dispatch --> |"PE"| PePrp["PvPeProperties"]
```
Sources: [tools/peview/main.c:94-215]()

---

## Property Pages System and Tabbed UI

Once an image is successfully mapped, `PvPeProperties` [tools/peview/peprp.c:120-204]() constructs a property context (`PPV_PROPCONTEXT`) and conditionally instantiates property pages based on the presence of specific data directories or structures (e.g., Load Config, CLR headers, or Certificate directories).

The main container window (`peprpwnd.c`) implements a splitter-driven sidebar and content layout managed by `PvLayoutTabWindow` [tools/peview/peprpwnd.c:150-217]() and `PvTabClampSidebarWidth` [tools/peview/peprpwnd.c:117-138]().

```mermaid
title "PE Viewer UI Layout and Property Page Initialization Flow"
graph TD
    A[PvPeProperties] --> B[PhExtractIcon]
    B --> C[PvpLoadDbgHelp]
    C --> D[PvCreatePropContext]
    D --> E[PvCreatePropPageContext IDD_PEGENERAL]
    D --> F[PvCreatePropPageContext IDD_PEHEADERS]
    D --> G[PvCreatePropPageContext IDD_PESECTIONS]
    D --> H{LoadConfig Directory?}
    H --> |Yes| I[PvCreatePropPageContext IDD_PELOADCONFIG]
    E --> J[PvAddPropPage]
    F --> J
    G --> J
    I --> J
```
Sources: [tools/peview/peprp.c:120-204](), [tools/peview/peprpwnd.c:150-217]()

---

## Detailed PE Analysis Features

### General Information & Headers
The general page (`IDD_PEGENERAL`) aggregates high-level metadata into structured view groups (`PVP_IMAGE_GENERAL_CATEGORY`), covering timestamps, entropy, image base, sizes, subsystem versions, and security attributes. Header analysis extracts DOS, NT file, and optional headers.

Sources: [tools/peview/peprp.c:26-98]()

### Sections & Data Directories
The sections and directories pages parse image section headers and data directories. `PvpPeEnumerateImageDataDirectory` [tools/peview/pedirprp.c:167-220]() resolves RVAs, raw offsets, slack sizes, and calculates directory-specific hashes and entropy.

Sources: [tools/peview/pedirprp.c:142-220]()

### Imports, Exports, and Control Flow Guard (CFG)
Export enumeration handles forwarding, ordinals, hints, and checks suppression via `PvPeCreateSuppressedGuardHashtable` [tools/peview/expprp.c:160-212](), which inspects CFG function tables (`IMAGE_CFG_ENTRY`).

Sources: [tools/peview/expprp.c:160-230]()

### Certificates and Security
The security page parses PKCS#7 signed data and X.509 certificates using `PvInitializeCertificateTree` [tools/peview/secprp.c:178-204](), supporting node filtering via `PvCertificateTreeFilterCallback` [tools/peview/secprp.c:132-176]() and nested signature enumeration.

Sources: [tools/peview/secprp.c:12-204]()

### Hashes and Cryptographic Features
The hash properties page computes CRC32, MD5, SHA-1/256/384/512, Authentihash, Ssdeep, TLSH, and Microsoft Defender locality-sensitive digests (`LsHash`) via `PvpLsHashUpdate` [tools/peview/hashprp.c:157-203]().

Sources: [tools/peview/hashprp.c:24-203]()

### Symbols and Settings
Symbol views integrate with `dbghelp` via `PvLoadSettingsSymbolsList` and `PvSaveSettingsSymbolsList` [tools/peview/pdbprp.c:30-62](). Default configurations and persistent UI parameters are initialized through `PvAddDefaultSettings` [tools/peview/settings.c:16-123]().

Sources: [tools/peview/settings.c:16-123](), [tools/peview/pdbprp.c:30-62]()

---

## Code Entity Mapping

The following diagrams bridge natural language concepts to their underlying code implementations across `peview`.

```mermaid
title "Code Entity Space - PE Analysis Pipeline"
graph TD
    MainEntry["wWinMain\ntools/peview/main.c"] --> LoadImg["PhLoadMappedImage\nphlib"]
    LoadImg --> PeProps["PvPeProperties\ntools/peview/peprp.c"]
    PeProps --> GenDlg["PvPeGeneralDlgProc\ntools/peview/peprp.c"]
    PeProps --> DirEnum["PvpPeEnumerateImageDataDirectory\ntools/peview/pedirprp.c"]
    PeProps --> CfgHash["PvPeCreateSuppressedGuardHashtable\ntools/peview/expprp.c"]
    PeProps --> CertTree["PvInitializeCertificateTree\ntools/peview/secprp.c"]
    PeProps --> LsHash["PvpLsHashUpdate\ntools/peview/hashprp.c"]
```
Sources: [tools/peview/main.c:94-230](), [tools/peview/peprp.c:120-204](), [tools/peview/pedirprp.c:167-220](), [tools/peview/expprp.c:160-212](), [tools/peview/secprp.c:178-204](), [tools/peview/hashprp.c:157-203]()

```mermaid
title "Code Entity Space - Settings and Configuration Subsystem"
graph TD
    SettingsInit["PvInitializeSettings\ntools/peview/settings.c"] --> DefaultSet["PvAddDefaultSettings\ntools/peview/settings.c"]
    DefaultSet --> SymSettings["PvLoadSettingsSymbolsList\ntools/peview/pdbprp.c"]
    DefaultSet --> ExpSettings["PhLoadSettingsExportList\ntools/peview/expprp.c"]
    DefaultSet --> DirSettings["PhLoadSettingsDirectoryList\ntools/peview/pedirprp.c"]
    DefaultSet --> ClampWidth["PvTabClampSidebarWidth\ntools/peview/peprpwnd.c"]
```
Sources: [tools/peview/settings.c:16-123](), [tools/peview/pdbprp.c:30-45](), [tools/peview/peprpwnd.c:117-138]()

---

# Page: Custom Build Tool

# Custom Build Tool

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tools/CustomBuildTool/AzureClient.cs](tools/CustomBuildTool/AzureClient.cs)
- [tools/CustomBuildTool/AzureSignTool/ECDsaKeyVault.cs](tools/CustomBuildTool/AzureSignTool/ECDsaKeyVault.cs)
- [tools/CustomBuildTool/Build.cs](tools/CustomBuildTool/Build.cs)
- [tools/CustomBuildTool/BuildAzure.cs](tools/CustomBuildTool/BuildAzure.cs)
- [tools/CustomBuildTool/BuildConfig.cs](tools/CustomBuildTool/BuildConfig.cs)
- [tools/CustomBuildTool/BuildDevOps.cs](tools/CustomBuildTool/BuildDevOps.cs)
- [tools/CustomBuildTool/BuildGithub.cs](tools/CustomBuildTool/BuildGithub.cs)
- [tools/CustomBuildTool/BuildHttpClient.cs](tools/CustomBuildTool/BuildHttpClient.cs)
- [tools/CustomBuildTool/BuildUpdate.cs](tools/CustomBuildTool/BuildUpdate.cs)
- [tools/CustomBuildTool/BuildVerify.cs](tools/CustomBuildTool/BuildVerify.cs)
- [tools/CustomBuildTool/BuildVirusTotal.cs](tools/CustomBuildTool/BuildVirusTotal.cs)
- [tools/CustomBuildTool/BuildVisualStudio.cs](tools/CustomBuildTool/BuildVisualStudio.cs)
- [tools/CustomBuildTool/CustomBuildTool.csproj](tools/CustomBuildTool/CustomBuildTool.csproj)
- [tools/CustomBuildTool/HeaderGen.cs](tools/CustomBuildTool/HeaderGen.cs)
- [tools/CustomBuildTool/Program.cs](tools/CustomBuildTool/Program.cs)
- [tools/CustomBuildTool/Utils.cs](tools/CustomBuildTool/Utils.cs)
- [tools/CustomBuildTool/Win32.cs](tools/CustomBuildTool/Win32.cs)
- [tools/CustomBuildTool/Zip.cs](tools/CustomBuildTool/Zip.cs)

</details>



The purpose of this page is to document the C# build orchestration tool (`CustomBuildTool`), covering solution building, SDK generation, packaging (ZIP, MSIX, setup), signing, dynamic data generation, header generation, and CI/CD integration.

The **CustomBuildTool** is a C# command-line application that orchestrates the entire System Informer build process. It handles solution compilation via MSBuild, generates code artifacts (headers, dynamic data), packages distribution files, and manages cryptographic signing. The tool replaces traditional build scripts with a type-safe, maintainable build system that supports both local development and CI/CD pipelines.

For information about the kernel driver's dynamic data generation specifically, see [Dynamic Data Configuration](#5.1). For SDK header generation as part of plugin development, see [Creating Plugins](#8.3).

## Overview and Architecture

The CustomBuildTool is structured as a self-contained executable using .NET Native AOT compilation [tools/CustomBuildTool/CustomBuildTool.csproj:31](). It centralizes all build operations that would otherwise be scattered across batch files, PowerShell scripts, and MSBuild custom tasks.

### Component Structure

```mermaid
graph TB
    subgraph "CustomBuildTool Executable"
        PROGRAM["Program.cs<br/>Command-line dispatcher<br/>Main() entry point"]
        BUILD["Build.cs<br/>Core build orchestration<br/>InitializeBuildEnvironment()<br/>BuildSolution()<br/>BuildSdk()<br/>BuildPackage()"]
        UTILS["Utils.cs<br/>External tool execution<br/>ExecuteMsbuildCommand()<br/>ExecuteGitCommand()"]
        WIN32["Win32.cs<br/>Win32 API helpers<br/>CreateProcess()<br/>CopyIfNewer()"]
        HEADERGEN["HeaderGen.cs<br/>Header generation<br/>OrderHeaderFiles()<br/>Execute()"]
        VERIFY["BuildVerify.cs<br/>Cryptographic signing<br/>CreateSigFile()"]
        ZIP["Zip.cs<br/>Archive creation<br/>CreateCompressedFolder()"]
        BUILDDEVOPS["BuildDevOps.cs<br/>Azure DevOps integration<br/>BuildQueryQueueTime()"]
        BUILDGITHUB["BuildGithub.cs<br/>GitHub Actions integration"]
        AZURESIGN["AzureClient.cs<br/>Authenticode signing with Azure Key Vault"]
    end
    
    subgraph "External Tools"
        MSBUILD["MSBuild.exe<br/>Solution compiler"]
        GIT["git.exe<br/>Version control"]
    end
    
    subgraph "Build Artifacts"
        BINARIES["Compiled outputs<br/>*.exe, *.dll, *.sys"]
        HEADERS["Generated Headers<br/>phapppub.h"]
        PACKAGES["Distribution Packages<br/>ZIP, MSIX, setup.exe"]
        SIGNATURES["Signature files<br/>*.sig"]
    end
    
    PROGRAM --> BUILD
    BUILD --> UTILS
    BUILD --> WIN32
    BUILD --> HEADERGEN
    BUILD --> VERIFY
    BUILD --> ZIP
    BUILD --> BUILDDEVOPS
    BUILD --> BUILDGITHUB
    BUILD --> AZURESIGN
    
    UTILS --> MSBUILD
    UTILS --> GIT
    
    BUILD --> BINARIES
    HEADERGEN --> HEADERS
    ZIP --> PACKAGES
    VERIFY --> SIGNATURES
```

Sources: [tools/CustomBuildTool/Program.cs:12-30](), [tools/CustomBuildTool/Build.cs:22-71](), [tools/CustomBuildTool/Utils.cs:24-30](), [tools/CustomBuildTool/Win32.cs:18-45](), [tools/CustomBuildTool/HeaderGen.cs:18-44](), [tools/CustomBuildTool/BuildVerify.cs:17-30](), [tools/CustomBuildTool/Zip.cs:23-43](), [tools/CustomBuildTool/BuildDevOps.cs:17-60]()

### Initialization and Environment Setup

The build tool starts by setting up the build environment:

- Calls `Build.InitializeBuildEnvironment()` to configure the environment, locate the solution file (`SystemInformer.sln`), and set paths for build working and output folders [tools/CustomBuildTool/Build.cs:46-71]().
- Reads environment variables (e.g., `SYSTEM_BUILD`, `BUILD_MAJORVERSION`, `BUILD_SOURCEVERSION`) to configure build flags such as canary builds, debug mode, output redirection, and version numbers [tools/CustomBuildTool/Build.cs:85-162]().
- For CI/CD platforms (Azure DevOps or GitHub Actions), queries build queue time to stabilize the build timestamp [tools/CustomBuildTool/Build.cs:105-124]().
- Adjusts environment PATH and other system-level settings for consistent build execution [tools/CustomBuildTool/Build.cs:48-50]().
  
```mermaid
graph LR
    START["Main()"] --> INIT["InitializeBuildEnvironment()"]
    INIT --> FINDSLN["SetCurrentDirectoryParent()<br/>Locate SystemInformer.sln"]
    INIT --> READENV["InitializeBuildArguments()<br/>Parse environment variables"]
    
    READENV --> ENVVARS["Environment Variables:<br/>SYSTEM_BUILD, BUILD_MAJORVERSION,<br/>BUILD_SOURCEVERSION, GITHUB_ACTIONS, TF_BUILD"]
```

Sources: [tools/CustomBuildTool/Build.cs:46-71](), [tools/CustomBuildTool/Build.cs:85-162]()

## Command-Line Interface

The tool exposes a rich command-line interface, implemented via `System.CommandLine` in `Program.cs`, with global options and multiple specialized subcommands and flags [tools/CustomBuildTool/Program.cs:40-116]().

### Key Commands

| Command            | Purpose                                           | Example Usage                                |
|--------------------|-------------------------------------------------|----------------------------------------------|
| `-debug`           | Build Debug configuration                        | `CustomBuildTool.exe -debug`                 |
| `-release`         | Build Release configuration + package           | `CustomBuildTool.exe -release`               |
| `-bin`             | Build binary ZIP package only                     | `CustomBuildTool.exe -bin`                    |
| `-sdk`             | Build SDK package                                 | `CustomBuildTool.exe -sdk -release -x64`    |
| `-phapppub_gen`    | Generate merged public SDK header                 | `CustomBuildTool.exe -phapppub_gen`          |
| `-dyndata`          | Generate dynamic data for kernel driver           | `CustomBuildTool.exe -dyndata output/`       |
| `-kphsign`          | Create signature files for build artifacts        | `CustomBuildTool.exe -kphsign keyname`       |
| `-pipeline-build`   | CI/CD build phase                                  | `CustomBuildTool.exe -pipeline-build`        |
| `-pipeline-package` | CI/CD packaging phase                              | `CustomBuildTool.exe -pipeline-package`      |
| `-pipeline-deploy`  | CI/CD deployment phase                             | `CustomBuildTool.exe -pipeline-deploy`       |

Sources: [tools/CustomBuildTool/Program.cs:72-116]()

### Global Options

- `-verbose` to enable detailed logging output [tools/CustomBuildTool/Program.cs:43-48]().
- `-analyze` to enable MSVC code analysis with SARIF report logging [tools/CustomBuildTool/Program.cs:50-55]().
- `-argsfile` to load command arguments from a file rather than directly from command-line [tools/CustomBuildTool/Program.cs:57-62]().

### Command Dispatch Flow

```mermaid
graph TB
    MAIN["Main(args)"] --> INITENV["InitializeBuildEnvironment()"]
    INITENV --> PARSEARGS["ParseArgs(args)"]
    PARSEARGS --> DISPATCH{"Command?"}
    
    DISPATCH -->|"-debug"| DEBUG["Build debug solution"]
    DISPATCH -->|"-release"| RELEASE["Build release solution + zip + setup"]
    DISPATCH -->|"-phapppub_gen"| HEADERGEN["Generate phapppub.h header"]
    DISPATCH -->|"-dyndata"| DYNDATA["Generate dynamic data files"]
    DISPATCH -->|"-kphsign"| SIGN["Create .sig signature files"]
    DISPATCH -->|"-pipeline-build"| PIPELINEBUILD["CI pipeline build phase"]
    DISPATCH -->|"-pipeline-package"| PIPELINEPKG["CI pipeline package phase"]
    DISPATCH -->|"-pipeline-deploy"| PIPELINEDEPLOY["CI pipeline deploy phase"]
    
    DEBUG --> EXIT["Exit"]
    RELEASE --> EXIT
    HEADERGEN --> EXIT
    DYNDATA --> EXIT
    SIGN --> EXIT
    PIPELINEBUILD --> EXIT
    PIPELINEPKG --> EXIT
    PIPELINEDEPLOY --> EXIT
```

Sources: [tools/CustomBuildTool/Program.cs:24-30](), [tools/CustomBuildTool/Program.cs:118-137]()

## Build Orchestration

The central `Build` class manages compilation, packaging, signing, and deployment [tools/CustomBuildTool/Build.cs:22-23]().

### Solution Build Workflow

- MSBuild integration invokes compilation across architectures.
- Supports 32-bit, 64-bit, and ARM64 platforms selected via build flags.
- After building, copies supporting binaries, resources, and debug symbols.

```mermaid
graph TB
    BUILDSLN["BuildSolution()"] --> SETUPENV["SetupBuildEnvironment"]
    SETUPENV --> MSBUILDCMD["ExecuteMsbuildCommand:<br/>Invoke MSBuild with Platform/Configuration"]
    
    MSBUILDCMD --> PLATFORM{"Build Platform?"}
    PLATFORM --> X86["Win32<br/>Release32/Debug32"]
    PLATFORM --> X64["x64<br/>Release64/Debug64"]
    PLATFORM --> ARM64["ARM64<br/>ReleaseARM64/DebugARM64"]
    
    X86 --> COMPILE["Compile with MSBuild.exe"]
    X64 --> COMPILE
    ARM64 --> COMPILE
    
    COMPILE --> POSTCOPY["Post-build operations:<br/>CopyWow64Files()<br/>CopyResourceFiles()"]
```

Sources: [tools/CustomBuildTool/Build.cs:22-23](), [tools/CustomBuildTool/Win32.cs:71-128]()

### MSBuild Command Execution

The build tool constructs MSBuild command-line arguments via `Utils` and `Win32`:

- Includes configuration (Debug/Release), platform, output directory, and verbosity [tools/CustomBuildTool/Win32.cs:71-113]().
- Captures and logs standard output and errors asynchronously [tools/CustomBuildTool/Win32.cs:92-108]().
- Validates exit code and handles failures [tools/CustomBuildTool/Win32.cs:110-112]().

```mermaid
graph LR
    CMDLINE["Construct MSBuild command line"] --> EXECUTE["Win32.CreateProcess( MSBuild.exe, args )"]
    EXECUTE --> CAPTURELOG["Capture stdout and stderr"]
    CAPTURELOG --> CHECKEXIT["Check exit code (0=success)"]
```

Sources: [tools/CustomBuildTool/Win32.cs:71-128]()

### File Copying and Maintenance

The Win32 helper utilities support robust file operations:

- Copying 32-bit binaries into WoW64 folders for 64-bit builds.
- Copying resource files and text files from source to output.
- Clearing read-only attributes to overwrite locked output files.

```mermaid
graph TB
    COPYFUNC["CopyIfNewer()"] --> EXISTCHECK["Check if dest file exists"]
    EXISTCHECK -->|"No"| DO_COPY["Copy file and preserve timestamp"]
    EXISTCHECK -->|"Yes"| TIME_CHECK["Compare timestamps"]
    TIME_CHECK -->|"Source newer"| CLEARATTR["Clear read-only attribute on dest"]
    CLEARATTR --> DO_COPY
    TIME_CHECK -->|"Dest up-to-date"| SKIP["Skip copying"]
```

Sources: [tools/CustomBuildTool/Win32.cs:18-60]()

## Code Generation

### Header Generation

The `HeaderGen` class merges multiple header files from the System Informer include directory into a single public SDK header `phapppub.h` [tools/CustomBuildTool/HeaderGen.cs:18-44]().

- Processes headers in dependency order via topological sorting [tools/CustomBuildTool/HeaderGen.cs:95-121]().
- Supports mode-based filtering with `// begin_phapppub` and `// end_phapppub` comment markers [tools/CustomBuildTool/HeaderGen.cs:134-182]().
- Adds copyright and header guards automatically [tools/CustomBuildTool/HeaderGen.cs:21-33]().

```mermaid
graph TB
    HEADERGEN["HeaderGen.Execute()"] --> READHEADERS["Read headers:<br/>phapp.h, appsup.h, ..."]
    READHEADERS --> BASEDEPGRAPH["Build dependency graph from #includes"]
    BASEDEPGRAPH --> ORDERDEPS["OrderHeaderFiles() (Topological sort)"]
    ORDERDEPS --> FILTER["ProcessHeaderLines():<br/>Filter by mode markers"]
    FILTER --> MERGE["Merge filtered lines"]
    MERGE --> WRITE["Write to phapppub.h if updated"]
```

Sources: [tools/CustomBuildTool/HeaderGen.cs:18-184]()

## Packaging and Distribution

### Binary ZIP Packaging

The tool creates compressed ZIP packages with compiled binaries, resources, and documentation:

- Copies README, LICENSE, and COPYRIGHT files into the package folder [tools/CustomBuildTool/Zip.cs:23-43]().
- Uses `Zip` compression via `SharpCompress` to compress release outputs [tools/CustomBuildTool/Zip.cs:91-101]().
- Excludes debug files (`*.pdb`, `.lib`, `.exp`) as configured [tools/CustomBuildTool/Zip.cs:35-42]().

```mermaid
graph TB
    ZIPBIN["Zip.CreateCompressedFolder()"] --> PATHREMAP["Rename paths:<br/>Release32→i386, Release64→amd64"]
    PATHREMAP --> FILTERFILES["Filter extensions:<br/>Exclude *.pdb, *.lib, *.exp"]
    FILTERFILES --> ARCHIVE["ZIP archive with compression options"]
```

Sources: [tools/CustomBuildTool/Zip.cs:23-101]()

### SDK Packaging

- Copies NT API headers and core library headers from `phlib` and `kphlib` into the SDK folder [tools/CustomBuildTool/BuildConfig.cs:119-187]().
- Copies static libraries (`*.lib`) for each architecture.
- Runs `HeaderGen.Execute()` to generate merged public headers (`phapppub.h`) [tools/CustomBuildTool/HeaderGen.cs:18-44]().
- Packages the SDK folder into a compressed ZIP archive `systeminformer-<version>-sdk.zip`.

```mermaid
graph TB
    BUILDSDK["BuildSdk()"] --> COPYHEADERS["Copy headers to sdk/include/"]
    COPYHEADERS --> COPYLIBS["Copy static libs (*.lib) to sdk/lib/"]
    COPYLIBS --> HEADERGEN["Generate merged phapppub.h"]
    HEADERGEN --> SDKZIP["Create sdk ZIP package"]
```

Sources: [tools/CustomBuildTool/BuildConfig.cs:119-187](), [tools/CustomBuildTool/HeaderGen.cs:18-44]()

### Package Types

| Package Name                      | Contents                                           | Intended Audience          |
|---------------------------------|----------------------------------------------------|----------------------------|
| `systeminformer-*-bin.zip`       | Binaries, plugins, resources                       | End users                  |
| `systeminformer-*-setup.exe`     | Installer executable with embedded binaries        | End users                  |
| `systeminformer-*-pdb.zip`       | Debug symbols (*.pdb files)                         | Developers/crash analysis  |
| `systeminformer-*-sdk.zip`       | Headers, libs, samples, documentation               | Plugin developers          |
| `systeminformer-*-src.zip`       | Source code snapshot                               | Archival/browsing          |

Sources: [tools/CustomBuildTool/Build.cs:22-23]()

## Cryptographic Signing

### Signature File Generation

- `BuildVerify.CreateSigFile()` generates `.sig` files containing cryptographic signatures over binaries [tools/CustomBuildTool/BuildVerify.cs:152-153]().
- Supports signing of `SystemInformer.exe`, plugins, kernel drivers, and dynamic data blobs [tools/CustomBuildTool/BuildVerify.cs:22-29]().
- Integrates with Azure Key Vault for cloud-based Authenticode signing [tools/CustomBuildTool/AzureClient.cs:15-18]().

```mermaid
graph TB
    CREATESIG["BuildVerify.CreateSigFile(keyName, filePath)"] --> READFILE["Read file contents"]
    READFILE --> HASH["Compute SHA256 hash"]
    HASH --> LOADKEY["Load RSA private key from local or Azure"]
    LOADKEY --> SIGN["Sign hash using RSA-PSS"]
    SIGN --> WRITESIG["Write .sig file adjacent to binary"]
```

Sources: [tools/CustomBuildTool/BuildVerify.cs:107-153](), [tools/CustomBuildTool/AzureClient.cs:15-18]()

## CI/CD Integration

The CustomBuildTool supports phased commands for continuous integration pipelines [tools/CustomBuildTool/Program.cs:94-96]().

### Pipeline Phases

```mermaid
graph LR
    PIPELINEBUILD["-pipeline-build<br/>Build binaries<br/>Copy WoW64 files"] --> PIPELINEPACKAGE["-pipeline-package<br/>Re-sign binaries<br/>Create ZIPs<br/>Build installers"]
    PIPELINEPACKAGE --> PIPELINEDEPLOY["-pipeline-deploy<br/>Package PDBs<br/>Upload to servers"]
    
    PIPELINEBUILD -.->|"Artifacts"| BINARIES["bin/Release*/<br/>Compiled binaries"]
    PIPELINEPACKAGE -.->|"Artifacts"| PACKAGES["build/output/<br/>ZIP, setup.exe"]
```

- `-pipeline-build` phase compiles and prepares binaries [tools/CustomBuildTool/Program.cs:94]().
- `-pipeline-package` phase creates signature files and packages [tools/CustomBuildTool/Program.cs:95]().
- `-pipeline-deploy` phase generates debug symbol packages, uploads artifacts, and handles version metadata updates [tools/CustomBuildTool/Program.cs:96]().

### Environment Variable Configuration

The build tool reads and reacts to environment variables for CI/CD environment awareness and build customization:

| Environment Variable   | Purpose                                   | Expected Values / Effect                              |
|-----------------------|-------------------------------------------|-----------------------------------------------------|
| `SYSTEM_BUILD`        | Build channel selection                    | `"canary"`, `"release"`, etc.                        |
| `SYSTEM_DEBUG`        | Enable debug build mode                    | `"true"`, `"false"`                                  |
| `BUILD_REDIRECTOUTPUT`| Redirect MSBuild output to log files      | `"true"`, `"false"`                                  |
| `BUILD_MAJORVERSION`  | Major version number                       | Numeric strings, e.g. `"3"`                          |
| `BUILD_MINORVERSION`  | Minor version number                       | Numeric strings, e.g. `"0"`                          |
| `BUILD_SOURCEVERSION` | Git commit hash                            | 40-char hash string                                  |
| `BUILD_SOURCEBRANCHNAME` | Git branch name                        | `"master"`, `"develop"`, etc.                        |
| `GITHUB_ACTIONS`      | Running in GitHub Actions CI               | Present (any value)                                  |
| `TF_BUILD`            | Running in Azure DevOps pipeline            | Present (any value)                                  |

Sources: [tools/CustomBuildTool/Build.cs:85-162]()

## Tool Configuration

### Project Properties

The CustomBuildTool project uses aggressive optimizations and Native AOT compilation [tools/CustomBuildTool/CustomBuildTool.csproj:31]():

| Property                      | Value                         | Effect                                |
|-------------------------------|-------------------------------|-------------------------------------|
| `PublishAot`                  | `true`                        | Compile as Native AOT executable    |
| `PublishTrimmed`              | `true`                        | Trim unused code                     |
| `InvariantGlobalization`      | `true`                        | Disable globalization data          |
| `IlcOptimizationPreference`  | `Speed`                       | Optimize for binary execution speed |
| `DisableRuntimeMarshalling`  | `true`                        | Use direct P/Invoke, no marshalling |
| `AllowUnsafeBlocks`           | `true`                        | Enable unsafe code usage            |

This results in a standalone small native executable with no .NET runtime required.

### Dependencies and Toolchain

- Uses `System.CommandLine` for CLI parsing [tools/CustomBuildTool/Program.cs:40-116]().
- Uses `SharpCompress` for ZIP package creation [tools/CustomBuildTool/CustomBuildTool.csproj:130-132]().
- Integrates Azure Key Vault REST APIs for cloud-based code signing [tools/CustomBuildTool/AzureClient.cs:18-23]().

Sources: [tools/CustomBuildTool/CustomBuildTool.csproj:1-188](), [tools/CustomBuildTool/Program.cs:40-116](), [tools/CustomBuildTool/AzureClient.cs:18-23]()

---

Sources: [tools/CustomBuildTool/Build.cs:12-71](), [tools/CustomBuildTool/Program.cs:12-137](), [tools/CustomBuildTool/CustomBuildTool.csproj:1-188](), [tools/CustomBuildTool/Win32.cs:18-128](), [tools/CustomBuildTool/HeaderGen.cs:13-184](), [tools/CustomBuildTool/Zip.cs:23-101](), [tools/CustomBuildTool/BuildVerify.cs:17-153](), [tools/CustomBuildTool/AzureClient.cs:15-125](), [tools/CustomBuildTool/BuildConfig.cs:21-188]()

---

# Page: simcp MCP Broker

# simcp MCP Broker

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tools/simcp/CMakeLists.txt](tools/simcp/CMakeLists.txt)
- [tools/simcp/envelope.c](tools/simcp/envelope.c)
- [tools/simcp/envelope.h](tools/simcp/envelope.h)
- [tools/simcp/include/simcp.h](tools/simcp/include/simcp.h)
- [tools/simcp/main.c](tools/simcp/main.c)
- [tools/simcp/pending.c](tools/simcp/pending.c)
- [tools/simcp/pending.h](tools/simcp/pending.h)
- [tools/simcp/simcp.vcxproj](tools/simcp/simcp.vcxproj)

</details>



This page documents the *simcp.exe* tool, which functions as a Model Context Protocol (MCP) broker. It bridges standard input/output streams to a named-pipe IPC server used by the AgentTools plugin, enabling MCP clients to connect and interact with the System Informer backend. This page covers detailed technical aspects of the broker’s envelope framing protocol, pending request management, supported protocol versions, and client connection handling.

---

## 1. Purpose and Scope

The `simcp` MCP broker (`tools/simcp/main.c:[1-2129]()`) is a console application designed to mediate MCP JSON-RPC messages between MCP clients (typically AI agents or other automation tools) connected via standard input/output streams and the System Informer AgentTools server exposed as a named pipe (`SIMCP_PIPE_NAME_PREFIX`, `tools/simcp/include/simcp.h:[18-18]()`). It handles the framing and parsing of JSON-RPC envelopes, manages inflight RPC requests, supports multiple protocol versions, and implements connection lifecycle and error handling policies.

Sources:
- `tools/simcp/main.c:1-2129`
- `tools/simcp/include/simcp.h:18-18`

---

## 2. Envelope Framing Protocol

The gateway of communication between `simcp` and the MCP clients consists of JSON-RPC messages sent line-by-line over standard input/output with a framing envelope that parses and processes the JSON content to classify message types and extract protocol-specific metadata.

### Envelope Structure and Parsing

The `SIMCP_ENVELOPE` struct defined in `tools/simcp/envelope.h:[24-34]()` captures the parsed envelope fields extracted from each JSON-RPC message line:

```c
typedef enum _SIMCP_ENVELOPE_KIND
{
    SimcpEnvelopeUnparsed = 0,
    SimcpEnvelopeOther,
    SimcpEnvelopeRequest,
    SimcpEnvelopeNotification,
    SimcpEnvelopeResponse,
} SIMCP_ENVELOPE_KIND;

typedef struct _SIMCP_ENVELOPE
{
    SIMCP_ENVELOPE_KIND Kind;
    PPH_BYTES Id;
    PPH_STRING Method;
    PPH_BYTES CancelId;
    PPH_STRING ProtocolVersion;
    PPH_STRING RequestedProtocolVersion;
    PPH_STRING ToolName;
    BOOLEAN ModernMeta;
} SIMCP_ENVELOPE, *PSIMCP_ENVELOPE;
```

The broker reads each JSON-RPC message as a single line and parses it using `SimcpParseEnvelope()` (`tools/simcp/envelope.c:[29-136]()`). This function classifies messages into requests (with both method and ID), notifications (with method but no ID), responses (with ID but no method), or others/unparsed if invalid.

Additional metadata are extracted from the request params object `_meta` field and known protocol fields such as `"protocolVersion"` and `"name"` (tool name). Notification messages like `"notifications/cancelled"` undergo further parsing (`tools/simcp/envelope.c:[115-133]()`) to extract cancellation IDs for inflight requests.

Sources:
- `tools/simcp/envelope.h:12-59`
- `tools/simcp/envelope.c:29-136`

### Envelope Parsing Flow

Diagram: Envelope Parsing Data Flow
```mermaid
sequenceDiagram
    participant Client as "Client"
    participant simcp as "simcp.exe"

    Client->>simcp: "JSON-RPC line (raw text)"
    simcp->>simcp: "SimcpParseEnvelope"
    alt Valid JSON Object
        simcp->>simcp: "Extract id, method, params"
        simcp->>simcp: "Determine envelope kind"
        simcp->>simcp: "Extract protocolVersion, toolName, cancelId"
    else Invalid JSON or non-object
        simcp->>simcp: "Kind = Unparsed or Other"
    end
```

Sources:
- `tools/simcp/envelope.c:29-136`
- `tools/simcp/envelope.h:12-59`

---

## 3. Pending Request Tracking

To manage multiple concurrent JSON-RPC requests over the multiplexed stdio channel, `simcp` maintains a bounded set of pending requests by their IDs to prevent resource exhaustion.

### Data Structures and APIs

The `SIMCP_PENDING` type (`tools/simcp/pending.h:[18-22]()`) encapsulates a thread-safe hashtable with locking:

```c
typedef struct _SIMCP_PENDING
{
    PPH_HASHTABLE Table;
    PH_QUEUED_LOCK Lock;
} SIMCP_PENDING, *PSIMCP_PENDING;
```

Key operations implemented in `tools/simcp/pending.c:[44-179]()`:
- `SimcpInitializePending()` (`tools/simcp/pending.c:[44-55]()`): Creates the hashtable with capacity 32/1024 entries and initializes the lock.
- `SimcpAddPending()` (`tools/simcp/pending.c:[80-103]()`): Adds a request ID to the hashtable up to `SIMCP_MAX_PENDING_REQUESTS` (1024, `tools/simcp/pending.h:[16-16]()`).
- `SimcpRemovePending()` (`tools/simcp/pending.c:[105-129]()`): Removes a request ID, freeing associated references.
- `SimcpClearPending()` (`tools/simcp/pending.c:[131-141]()`): Clears all entries.
- `SimcpTakePending()` (`tools/simcp/pending.c:[143-165]()`): Takes and returns a list of all pending IDs, then clears them.
- `SimcpPendingCount()` (`tools/simcp/pending.c:[167-179]()`): Returns current count of pending requests.

Sources:
- `tools/simcp/pending.h:12-56`
- `tools/simcp/pending.c:12-179`

### Pending Request Handling Flow

Diagram: Pending Request Lifecycle
```mermaid
flowchart TB
    A[Receive JSON-RPC Request with ID] --> B{"PendingCount < 1024?"}
    B -- Yes --> C[SimcpAddPending]
    B -- No --> D[Drop or Reject Request]
    C --> E[Forward request to server]
    E --> F[Await response or cancellation]
    F --> G[Receive response or cancellation]
    G --> H[SimcpRemovePending]
```

Sources:
- `tools/simcp/pending.c:80-129`
- `tools/simcp/pending.h:16-16`

---

## 4. Protocol Versions

The `simcp` MCP broker supports both legacy and modern Model Context Protocol versions:
- Legacy protocol versions: `SIMCP_LEGACY_PROTOCOL_VERSIONS` (`tools/simcp/include/simcp.h:[35-39]()`).
- Modern protocol version: `SIMCP_MODERN_PROTOCOL_VERSION` (`tools/simcp/include/simcp.h:[40-40]()`).
- The broker parses and rewrites IDs and protocol versions within the envelope (`tools/simcp/envelope.c:[168-205]()`) to ensure proper routing across client-server interactions.

Sources:
- `tools/simcp/include/simcp.h:35-40`
- `tools/simcp/envelope.c:168-205`

---

## 5. MCP Client Connection Handling

The `simcp` broker manages client connections by bridging standard input/output streams to the named pipe (`SIMCP_PIPE_NAME_PREFIX`, `tools/simcp/include/simcp.h:[18-18]`) of the AgentTools MCP server exposed by System Informer.

### I/O Handles and Locking

- `SimcpStdInput`, `SimcpStdOutput`, and `SimcpStdError` represent standard IO handles (`tools/simcp/main.c:[32-34]()`).
- `SimcpStdOutputLock` protects serialized writes to stdout (`tools/simcp/main.c:[35-35]()`).
- `SIMCP_LINK` tracks the named pipe connection (`tools/simcp/main.c:[38-51]()`).

Sources:
- `tools/simcp/main.c:32-51`
- `tools/simcp/include/simcp.h:18-18`

### Data Flow and Architecture

Diagram: Broker I/O Data Flow and Code Mapping
```mermaid
flowchart LR
    subgraph Stdio["Standard I/O Space"]
        stdin((Stdin))
        stdout((Stdout))
        stderr((Stderr))
    end
    subgraph BrokerCore["simcp.exe Entities"]
        SimcpParseEnvelope[SimcpParseEnvelope]
        SIMCP_PENDING[SIMCP_PENDING struct]
        SimcpWriteLine[SimcpWriteLine]
        SIMCP_LINK[SIMCP_LINK named pipe]
    end
    subgraph Server["SystemInformer Named Pipe"]
        NamedPipe((AgentTools Pipe))
    end

    stdin --> SimcpParseEnvelope --> SIMCP_PENDING --> SIMCP_LINK --> NamedPipe
    NamedPipe --> SIMCP_LINK --> SimcpWriteLine --> stdout
    SimcpParseEnvelope -.-> stderr
```

Sources:
- `tools/simcp/main.c:71-126`
- `tools/simcp/envelope.c:29-136`
- `tools/simcp/pending.c:44-55`

---

## 6. System Names to Code Entities Mapping

Diagram: System to Code Entities Mapping
```mermaid
graph LR
  BrokerName[simcp MCP Broker] --> |Main Binary| simcp_exe[simcp.exe]
  simcp_exe --> |Entry / I/O| main_c[tools/simcp/main.c]
  simcp_exe --> |Envelope Parsing| envelope_c[tools/simcp/envelope.c]
  simcp_exe --> |Pending Hashtable| pending_c[tools/simcp/pending.c]
  simcp_exe --> |Constants & Protocol| simcp_h[tools/simcp/include/simcp.h]
```

Sources:
- `tools/simcp/main.c:1-2129`
- `tools/simcp/envelope.c:1-240`
- `tools/simcp/pending.c:1-179`
- `tools/simcp/include/simcp.h:1-140`

---

# End of simcp MCP Broker (Section 7.3)

Sources:
- `tools/simcp/main.c:1-2129`
- `tools/simcp/envelope.c:1-240`
- `tools/simcp/envelope.h:1-59`
- `tools/simcp/pending.c:1-179`
- `tools/simcp/pending.h:1-56`
- `tools/simcp/include/simcp.h:1-140`
- `tools/simcp/CMakeLists.txt:1-71`
- `tools/simcp/simcp.vcxproj:1-103`

---

# Page: Other Utilities and Third-Party Code

# Other Utilities and Third-Party Code

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [SystemInformer/version.rc](SystemInformer/version.rc)
- [tools/CustomCmdTool/CustomCmdTool.vcxproj](tools/CustomCmdTool/CustomCmdTool.vcxproj)
- [tools/CustomSetupTool/resource.h](tools/CustomSetupTool/resource.h)
- [tools/CustomSetupTool/resource.rc](tools/CustomSetupTool/resource.rc)
- [tools/CustomSetupTool/version.rc](tools/CustomSetupTool/version.rc)
- [tools/CustomSignTool/CustomSignTool.vcxproj](tools/CustomSignTool/CustomSignTool.vcxproj)
- [tools/CustomSignTool/CustomSignTool.vcxproj.filters](tools/CustomSignTool/CustomSignTool.vcxproj.filters)
- [tools/CustomSignTool/bin/Release32/CustomSignTool.exe](tools/CustomSignTool/bin/Release32/CustomSignTool.exe)
- [tools/CustomSignTool/bin/Release64/CustomSignTool.exe](tools/CustomSignTool/bin/Release64/CustomSignTool.exe)
- [tools/CustomSignTool/main.c](tools/CustomSignTool/main.c)
- [tools/CustomSignTool/resource.h](tools/CustomSignTool/resource.h)
- [tools/CustomSignTool/resource.rc](tools/CustomSignTool/resource.rc)
- [tools/CustomStartTool/CustomStartTool.vcxproj](tools/CustomStartTool/CustomStartTool.vcxproj)
- [tools/fixlib/fixlib.vcxproj](tools/fixlib/fixlib.vcxproj)
- [tools/peview/version.rc](tools/peview/version.rc)
- [tools/thirdparty/detours/LICENSE.txt](tools/thirdparty/detours/LICENSE.txt)
- [tools/thirdparty/detours/detours.cpp](tools/thirdparty/detours/detours.cpp)
- [tools/thirdparty/detours/detours.h](tools/thirdparty/detours/detours.h)
- [tools/thirdparty/detours/disasm.cpp](tools/thirdparty/detours/disasm.cpp)
- [tools/thirdparty/detours/disolarm.cpp](tools/thirdparty/detours/disolarm.cpp)
- [tools/thirdparty/detours/disolarm64.cpp](tools/thirdparty/detours/disolarm64.cpp)
- [tools/thirdparty/detours/disolia64.cpp](tools/thirdparty/detours/disolia64.cpp)
- [tools/thirdparty/detours/disolx64.cpp](tools/thirdparty/detours/disolx64.cpp)
- [tools/thirdparty/detours/disolx86.cpp](tools/thirdparty/detours/disolx86.cpp)
- [tools/thirdparty/detours/modules.cpp](tools/thirdparty/detours/modules.cpp)
- [tools/thirdparty/maxminddb/LICENSE](tools/thirdparty/maxminddb/LICENSE)
- [tools/thirdparty/maxminddb/data-pool.c](tools/thirdparty/maxminddb/data-pool.c)
- [tools/thirdparty/maxminddb/data-pool.h](tools/thirdparty/maxminddb/data-pool.h)
- [tools/thirdparty/maxminddb/maxminddb-compat-util.h](tools/thirdparty/maxminddb/maxminddb-compat-util.h)
- [tools/thirdparty/maxminddb/maxminddb.c](tools/thirdparty/maxminddb/maxminddb.c)
- [tools/thirdparty/maxminddb/maxminddb.h](tools/thirdparty/maxminddb/maxminddb.h)
- [tools/thirdparty/maxminddb/maxminddb_config.h](tools/thirdparty/maxminddb/maxminddb_config.h)
- [tools/thirdparty/miniz/miniz.c](tools/thirdparty/miniz/miniz.c)
- [tools/thirdparty/miniz/miniz.h](tools/thirdparty/miniz/miniz.h)
- [tools/thirdparty/symcrypt_km.vcxproj](tools/thirdparty/symcrypt_km.vcxproj)
- [tools/thirdparty/xxhash/xxhashwrapper.c](tools/thirdparty/xxhash/xxhashwrapper.c)
- [tools/thirdparty/xxhash/xxhashwrapper.h](tools/thirdparty/xxhash/xxhashwrapper.h)
- [tools/versioning/version.rc](tools/versioning/version.rc)

</details>



This section documents additional utilities included in the System Informer codebase that do not fall under the main application, kernel driver, or plugin categories. These tools provide specialized functionalities such as signing, command execution, process start orchestration, and Zw API generation. Additionally, the section details the third-party libraries bundled with System Informer which support cryptography, JSON parsing, regular expressions, XML handling, disassembly, compression, and API hooking.

---

## 7.4.1 Custom Utilities

System Informer includes several standalone tools intended for auxiliary or build tasks. These are implemented as independent executables with their own projects and build configurations.

### CustomSignTool

**Purpose**  
`CustomSignTool` provides cryptographic functions such as key pair generation, encryption/decryption, and digital signing/verification using asymmetric RSA keys. It supports two cryptographic providers: Microsoft BCrypt API and the SymCrypt library bundled with System Informer [tools/CustomSignTool/main.c:37-42]().

**Implementation**  
- The main source resides in `tools/CustomSignTool/main.c`.  
- The tool reads and writes files directly using NT native APIs wrapped by `phlib` functions (e.g., `PhCreateFileWin32`, `NtReadFile`, `NtWriteFile`) for fine-grained control and consistency [tools/CustomSignTool/main.c:168-208]().  
- Commands supported include:
  - `createkeypair privatekeyfile publickeyfile` — creates RSA 4096-bit key pairs.
  - `encrypt inputfile outputfile secret base64salt iterations` — symmetric encryption.
  - `decrypt inputfile outputfile secret base64salt iterations` — symmetric decryption.
  - `sign` and `verify` operations with private/public key files and options for output signature files and choosing the provider (`-bcrypt` or `-symcrypt`) [tools/CustomSignTool/main.c:69-70]().
  - `testrun` to generate and cross-verify signatures using both providers for self-test [tools/CustomSignTool/main.c:71]().  

**Data Flow**  
1. Command-line arguments are parsed with a structured callback (`CstCommandLineCallback`) [tools/CustomSignTool/main.c:75-119]().  
2. Input files are opened and read fully into buffers (`CstReadFile`) [tools/CustomSignTool/main.c:156-213]().  
3. Cryptographic primitives are applied depending on the command and chosen provider.  
4. Output files and signatures are written as needed (`CstWriteFile`) [tools/CustomSignTool/main.c:215-252]().  

**Key Functions and Constants**  
- `CstCommandLineCallback`: Handles parsing of all command and options [tools/CustomSignTool/main.c:75-119]().  
- Cryptographic constants define algorithm parameters, e.g., `CST_SIGN_ALGORITHM_BITS = 4096` [tools/CustomSignTool/main.c:25]().  
- Use of `BCRYPT_RSA_ALGORITHM` and `BCRYPT_SHA512_ALGORITHM` with PSS padding for signatures [tools/CustomSignTool/main.c:24-28]().  
- Internal abstraction to switch between SymCrypt and BCrypt providers with a global variable `CstProvider` [tools/CustomSignTool/main.c:42]().  

**Project Configuration**  
- The project `tools/CustomSignTool/CustomSignTool.vcxproj` sets it up as a standalone console application with dependencies on `phlib` and Windows cryptographic libraries [tools/CustomSignTool/CustomSignTool.vcxproj:74-78]().  

Sources:
- `tools/CustomSignTool/main.c:1-252`
- `tools/CustomSignTool/CustomSignTool.vcxproj:1-106`

---

### CustomCmdTool

**Purpose**  
`CustomCmdTool` is a command execution utility designed to run custom commands in the System Informer environment. 

**Implementation**  
- Project file is `tools/CustomCmdTool/CustomCmdTool.vcxproj` [tools/CustomCmdTool/CustomCmdTool.vcxproj:1-25]().  
- Compiles as a console application with `phlib`, `thirdparty.lib`, and system libraries linked [tools/CustomCmdTool/CustomCmdTool.vcxproj:70-73]().  

Sources:
- `tools/CustomCmdTool/CustomCmdTool.vcxproj:1-107`

---

### CustomStartTool

**Purpose**  
`CustomStartTool` orchestrates the starting of processes or services in a controlled manner for integration and automation purposes. 

Sources:
- `tools/CustomStartTool/CustomStartTool.vcxproj`

---

### GenerateZw

**Purpose**  
`GenerateZw` is a code generation tool used to produce Zw function prototypes or related wrappers, maintaining NT API wrappers up to date.

---

### Versioning and Tests

- System Informer includes versioning tools and resource files (e.g., `tools/CustomSetupTool/version.rc`) that manage version schemes and packaging metadata [tools/CustomSetupTool/version.rc:62-94]().  
- Tests cover unit and integration checks for the various subcomponents to verify stability and security.

Sources:
- `tools/CustomSetupTool/version.rc:1-94`

---

## 7.4.2 Third-Party Libraries

System Informer bundles several open-source libraries to provide support for cryptography, parsing, pattern matching, XML, disassembly, compression, and API interception. These libraries are built as static libraries and linked into the system and tools where needed.

| Library  | Purpose                               | Notes and Integration                                      |
|----------|-------------------------------------|------------------------------------------------------------|
| **SymCrypt** | Microsoft SymCrypt cryptographic library | Used in `CustomSignTool` and cryptographic operations within System Informer for signature verification and hashing. |
| **jsonc** | JSON parsing and serialization      | Lightweight C JSON library used for handling JSON settings and protocols. |
| **pcre**  | Perl Compatible Regular Expressions | Used for regex matching within the application and plugins. |
| **mxml**  | Mini-XML XML parsing and writing    | Used for lightweight XML processing (e.g., settings, dynamic data configuration). |
| **zydis** | Lightweight x86/x86-64/x86-32 disassembler | Used for disassembly and analysis of binaries and kernel driver hashing verification. |
| **miniz** | Single-file zlib compression library | Implements zlib-compatible compression/decompression tasks (`miniz.c`) [tools/thirdparty/miniz/miniz.c:41-67](). |
| **detours** | Microsoft Detours API hooking library | Enables function interception and instrumentation (`detours.cpp`, `disasm.cpp`) [tools/thirdparty/detours/detours.cpp:1-50](), [tools/thirdparty/detours/disasm.cpp:87-146](). |
| **maxminddb** | MaxMind GeoIP database reader | Provides IP geolocation lookup support (`maxminddb.c`, `maxminddb.h`) [tools/thirdparty/maxminddb/maxminddb.c:1-35](), [tools/thirdparty/maxminddb/maxminddb.h:1-50](). |

### Project and Build Integration

- The build for these third-party libraries is managed through `tools/thirdparty/thirdparty.vcxproj`. This project is configured as a static library (`ConfigurationType=StaticLibrary`).  
- The project includes filters categorizing sources by library (e.g., `Json-C`, `PCRE`, `Mini-XML`, `SymCrypt`, `Detours`, `Miniz`) [tools/thirdparty/thirdparty.vcxproj.filters]().  

Sources:
- `tools/thirdparty/detours/detours.cpp:1-50`
- `tools/thirdparty/detours/disasm.cpp:87-146`
- `tools/thirdparty/miniz/miniz.c:1-67`
- `tools/thirdparty/maxminddb/maxminddb.c:1-35`

---

## 7.4.3 Diagram: Utilities and Their Core Code Entities

Title: "Code Entity Space Mapping for Utilities"

```mermaid
flowchart TD
    subgraph NaturalLanguageSpace ["Natural Language Space"]
        CST[CustomSignTool]
        CCT[CustomCmdTool]
        CSU[CustomSetupTool]
    end

    subgraph CodeEntitySpace ["Code Entity Space"]
        cstmain["tools/CustomSignTool/main.c"]
        cstproj["tools/CustomSignTool/CustomSignTool.vcxproj"]
        cctproj["tools/CustomCmdTool/CustomCmdTool.vcxproj"]
        cstvers["tools/CustomSetupTool/version.rc"]
        cbk["CstCommandLineCallback"]
        rd["CstReadFile"]
        wt["CstWriteFile"]
    end

    CST --> cstproj
    CST --> cstmain
    CCT --> cctproj
    CSU --> cstvers

    cstmain --> cbk
    cstmain --> rd
    cstmain --> wt
```

**Explanation:** Bridges natural language utility names to their corresponding MSBuild project configurations, source files, and primary worker functions (`CstCommandLineCallback`, `CstReadFile`, `CstWriteFile`).

Sources:
- `tools/CustomSignTool/main.c:75-252`
- `tools/CustomSignTool/CustomSignTool.vcxproj:1-60`
- `tools/CustomCmdTool/CustomCmdTool.vcxproj:1-55`
- `tools/CustomSetupTool/version.rc:62-94`

---

## 7.4.4 Diagram: Third-Party Library Structure in Build System

Title: "Third-Party Library Mapping to Source Files"

```mermaid
graph TD
    subgraph BuildSystem ["Build System Configuration"]
        TPProj["tools/thirdparty/thirdparty.vcxproj"]
        TPFilters["tools/thirdparty/thirdparty.vcxproj.filters"]
    end

    subgraph ThirdPartyCodeEntities ["Third-Party Code Entities"]
        DetoursLib["tools/thirdparty/detours/detours.cpp"]
        DisasmLib["tools/thirdparty/detours/disasm.cpp"]
        MinizLib["tools/thirdparty/miniz/miniz.c"]
        MaxMindLib["tools/thirdparty/maxminddb/maxminddb.c"]
    end

    TPProj --> DetoursLib
    TPProj --> DisasmLib
    TPProj --> MinizLib
    TPProj --> MaxMindLib

    TPFilters -.-> DetoursLib
    TPFilters -.-> DisasmLib
    TPFilters -.-> MinizLib
    TPFilters -.-> MaxMindLib
```

**Explanation:** Illustrates how the third-party build orchestration links source files like `detours.cpp`, `disasm.cpp`, `miniz.c`, and `maxminddb.c` into the unified static library via MSBuild project and filter configurations.

Sources:
- `tools/thirdparty/detours/detours.cpp:1-15`
- `tools/thirdparty/detours/disasm.cpp:87-110`
- `tools/thirdparty/miniz/miniz.c:1-40`
- `tools/thirdparty/maxminddb/maxminddb.c:1-20`

---

## 7.4.5 Summary Tables: Key Components and Files

| Utility / Library   | Main Files / Entry Points                         | Functionality Summary                              |
|--------------------|-------------------------------------------------|--------------------------------------------------|
| CustomSignTool      | `tools/CustomSignTool/main.c`                    | Cryptography: sign, verify, encrypt, decrypt     |
| CustomCmdTool       | Project: `tools/CustomCmdTool/CustomCmdTool.vcxproj` | Command-line utility for custom commands          |
| CustomStartTool     | Project: `tools/CustomStartTool/CustomStartTool.vcxproj` | Process/service startup orchestration             |
| GenerateZw          | Code generator for Nt/Zw prototypes             | API wrapper code generation                        |
| Detours             | `tools/thirdparty/detours/detours.cpp`           | Binary hooking and trampoline generation         |
| miniz               | `tools/thirdparty/miniz/miniz.c`                  | zlib-compatible compression                      |
| maxminddb           | `tools/thirdparty/maxminddb/maxminddb.c`          | IP geolocation database lookup                   |

---

## 7.4.6 Details on Selected Utilities

### CustomSignTool Data Flow Example

Title: "CustomSignTool Execution Flow"

```mermaid
flowchart TD
    Start[Start]
    Parse["CstCommandLineCallback"]
    SelectProvider{Select Provider}
    Switch[Switch on Command]
    ReadInput["CstReadFile"]
    CryptoOp[Perform Cryptographic Operation]
    WriteOutput["CstWriteFile"]
    End[Exit]

    Start --> Parse --> SelectProvider --> Switch
    Switch -->|createkeypair| CryptoOp
    Switch -->|sign/verify/encrypt/decrypt| ReadInput --> CryptoOp --> WriteOutput
    Switch -->|testrun| CryptoOp
    CryptoOp --> End
    WriteOutput --> End
```

**Explanation:** Traces the execution path from `CstCommandLineCallback` through file reading (`CstReadFile`) and cryptographic execution to output persistence (`CstWriteFile`).

Sources:
- `tools/CustomSignTool/main.c:75-252`

---

## 7.4.7 Notes on Third-Party Licenses and Updates

- All bundled third-party libraries are permissively licensed (MIT, Apache, or public domain) or represent standard system libraries.  
- Source files are kept locally under `tools/thirdparty/` to guarantee repeatable builds across development environments and CI pipelines [tools/thirdparty/detours/detours.cpp:1-10](), [tools/thirdparty/miniz/miniz.c:2-26]().

Sources:
- `tools/thirdparty/detours/detours.cpp:1-10`
- `tools/thirdparty/miniz/miniz.c:2-26`

---

# Summary

This section covered miscellaneous tools providing additional command-line functionality (cryptography, command execution, process startup, code generation) and the array of third-party libraries integrated into System Informer. These components supplement the main application, kernel driver, and plugins by enabling essential cryptographic, parsing, pattern matching, and hooking capabilities.

---

**Sources:**  
- `tools/CustomSignTool/main.c:1-252`  
- `tools/CustomSignTool/CustomSignTool.vcxproj:1-106`  
- `tools/CustomCmdTool/CustomCmdTool.vcxproj:1-107`  
- `tools/CustomSetupTool/version.rc:1-94`
- `tools/thirdparty/thirdparty.vcxproj`  
- `tools/thirdparty/thirdparty.vcxproj.filters`  
- `tools/thirdparty/detours/detours.cpp:1-50`
- `tools/thirdparty/detours/disasm.cpp:87-146`
- `tools/thirdparty/miniz/miniz.c:1-67`  
- `tools/thirdparty/maxminddb/maxminddb.c:1-35`

---

# Page: Development and Building

# Development and Building

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [.vscode/launch.json](.vscode/launch.json)
- [.vscode/tasks.json](.vscode/tasks.json)
- [Common.Kernel.props](Common.Kernel.props)
- [Common.Kernel.ruleset](Common.Kernel.ruleset)
- [Common.User.props](Common.User.props)
- [Directory.Build.props](Directory.Build.props)
- [Directory.Build.targets](Directory.Build.targets)
- [build/build_cmake.cmd](build/build_cmake.cmd)
- [build/build_compile_commands.cmd](build/build_compile_commands.cmd)
- [build/build_devenv.cmd](build/build_devenv.cmd)
- [build/build_init.cmd](build/build_init.cmd)
- [build/build_thirdparty.cmd](build/build_thirdparty.cmd)
- [build/build_tools.cmd](build/build_tools.cmd)
- [build/build_verbose.cmd](build/build_verbose.cmd)
- [build/build_zdriver.cmd](build/build_zdriver.cmd)
- [build/build_zdriver_sdk.cmd](build/build_zdriver_sdk.cmd)
- [build/build_zsign.cmd](build/build_zsign.cmd)
- [packages.config](packages.config)

</details>



This page provides a high-level overview for developers working on the System Informer codebase. It covers essential topics such as environment requirements, repository structure, build system usage, CI/CD workflows, and pointers to detailed guides on building, packaging, installing, and plugin development. For in-depth technical details, please consult the respective child pages.

---

## Development Environment Requirements

Building System Informer necessitates several specialized tools supporting native, managed, and kernel-mode development:

| Component            | Purpose                         | Notes / Detection                                                                                 |
|----------------------|--------------------------------|-------------------------------------------------------------------------------------------------|
| Visual Studio 2022+  | C/C++ compilation               | Located using `vswhere.exe` [build/build_tools.cmd:121-128]()                           |
| Windows SDK 10.0+    | Native user-mode APIs           | Required for phlib, application, and plugins (`packages.config`) [packages.config:3-6]()        |
| Windows Driver Kit   | Kernel-mode driver development  | Necessary for building `KSystemInformer.sys` (`Common.Kernel.props`) [Common.Kernel.props:5-11]() |
| .NET 9.0 SDK        | Build tooling and utilities     | Required to build the `CustomBuildTool` project [build/build_tools.cmd:104-105]()               |
| Git                  | Build metadata versioning       | Used by `CustomBuildTool` to generate version hashes                                            |

The central build scripts and orchestrator configure process priorities and paths to ensure consistent environment setup [build/build_tools.cmd:10-34]().

Sources: [build/build_tools.cmd:10-134](), [packages.config:1-9](), [Common.Kernel.props:1-11]()

---

## Repository Structure and Solutions Overview

System Informer is organized into multiple distinct Visual Studio solutions to separate concerns and optimize build management:

```mermaid
graph TD
    subgraph "SystemInformer.sln"
        SI["SystemInformer.exe"]
        PHL["phlib.lib"]
        KPHU["kphlib_um.lib"]
    end

    subgraph "KSystemInformer.sln"
        KSI["KSystemInformer.sys"]
        KSID["ksi.dll"]
        KPHK["kphlib_km.lib"]
    end

    subgraph "Plugins.sln"
        EXT["ExtendedTools.dll"]
        UPD["Updater.dll"]
        TS["ToolStatus.dll"]
    end

    subgraph "Build Tooling"
        CBT["CustomBuildTool.exe"]
    end

    CBT -- "Orchestrates Build" --> SI
    CBT -- "Orchestrates Build" --> KSI
    CBT -- "Orchestrates Build" --> EXT

    SI -- "Links" --> PHL
    SI -- "Links" --> KPHU
    EXT -- "Links" --> PHL
    KSI -- "Links" --> KPHK
    KSID -- "Wraps" --> KSI
```

| Solution Name          | Main Projects / Targets                 | Role                                               |
|-----------------------|---------------------------------------|----------------------------------------------------|
| SystemInformer.sln    | `SystemInformer.exe`, `phlib.lib`, `kphlib_um.lib` | User-mode application and core libraries.          |
| KSystemInformer.sln   | `KSystemInformer.sys`, `ksi.dll`, `kphlib_km.lib` | Kernel-mode driver and companion DLL.               |
| Plugins.sln           | Various DLL plugins (`ExtendedTools.dll`, `Updater.dll`, `ToolStatus.dll`, etc.) | Extensible plugins to augment functionality.        |
| Build Tooling         | `CustomBuildTool.exe`                   | Central C# build orchestrator and code generator.  |

This modularization supports independent builds and testing, while linking dependencies appropriately during packaging.

Sources: [build/build_tools.cmd:101-105](), [build/build_verbose.cmd:47-61]()

---

## Build System Overview

The build system is orchestrated primarily through `CustomBuildTool.exe`, along with companion MSBuild scripts, properties files (`Common.User.props`, `Common.Kernel.props`, `Directory.Build.props`), and CMake toolchain files under `cmake/`.

### Build Flow Summary

```mermaid
sequenceDiagram
    participant User
    participant CBT as "CustomBuildTool.exe"
    participant GEN as "Code Generators (DynData, HeaderGen)"
    participant MSB as "MSBuild / CMake"

    User->>CBT: Launch build with arguments (e.g., -bin, -debug)
    CBT->>CBT: Initialize environment (priority, paths)
    CBT->>GEN: Generate dynamic kernel data sources (kphdyn.xml -> kphdyn.c)
    CBT->>GEN: Merge public headers (phapppub.h)
    CBT->>MSB: Invoke MSBuild or CMake commands for build
    MSB->>CBT: Return build result
    CBT->>CBT: Perform post-build tasks (build ZIPs, setup EXE, driver signing)
    CBT->>User: Output build artifacts
```

Multi-architecture compilation targets include `x86`, `x64`, and `ARM64` [build/build_tools.cmd:19-55](), supported by MSBuild and CMake configurations (`build/build_cmake.cmd`) [build/build_cmake.cmd:118-182]().

Sources: [build/build_tools.cmd:37-91](), [build/build_cmake.cmd:118-182](), [Common.User.props:1-38]()

---

## Quick Start: Building System Informer from Source

Developers usually invoke batch scripts under the `build\` directory to automate key build steps. These scripts bootstrap the environment, orchestrate the build tool, and compile each component.

### Common Build Scripts and Their Purposes

| Script / Command             | Purpose                                      | Comments / Details                                             |
|-----------------------------|----------------------------------------------|----------------------------------------------------------------|
| `build\build_tools.cmd`      | Publish `CustomBuildTool`                    | Uses `dotnet publish` to prepare the build orchestrator [build/build_tools.cmd:100-105](). |
| `build\build_zdriver.cmd`    | Build the kernel driver solution             | Supports multiple platforms and configurations [build/build_zdriver.cmd:77-85]().|
| `build\build_verbose.cmd`    | Rebuild solutions with configurable verbosity| Useful for debugging build issues [build/build_verbose.cmd:70-74](). |
| `build\build_thirdparty.cmd` | Rebuild third-party dependencies             | Compiles dependencies under `tools/thirdparty/` [build/build_thirdparty.cmd:69-79](). |
| `build\build_cmake.cmd`      | Out-of-tree CMake build/generation           | Supports Ninja and MSVC toolchains [build/build_cmake.cmd:118-182](). |
| `build\build_zsign.cmd`      | Sign binaries using CustomBuildTool          | Recursively signs executables/libraries [build/build_zsign.cmd:59-78](). |
| `build\build_compile_commands.cmd` | Emit JSON compilation databases        | Generates `compile_commands.json` [build/build_compile_commands.cmd:84-93](). |

These scripts handle environment detection, Visual Studio toolchain resolution (`vswhere.exe`), and compiler environment initialization (`vcvarsall.bat`).

Sources: [build/build_tools.cmd:1-115](), [build/build_zdriver.cmd:1-86](), [build/build_verbose.cmd:1-75](), [build/build_thirdparty.cmd:1-79](), [build/build_cmake.cmd:1-194](), [build/build_zsign.cmd:1-89](), [build/build_compile_commands.cmd:1-94]()

---

## Continuous Integration and Automation Workflows

The System Informer repository integrates with GitHub Actions to automate builds and analysis, with multiple workflows defined under `.github/workflows/`.

### Major CI Workflows

| Workflow File           | Responsibility                            | Summary                                                       |
|------------------------|------------------------------------------|---------------------------------------------------------------|
| `msbuild.yml`           | Primary build pipeline                   | Builds main solution, plugins, tools, and kernel driver.      |
| `scan.yml`              | Static analysis with CodeQL             | Runs CodeQL scans on C++, kernel driver, and C# tools.        |
| `cmake.yml`             | Alternative CMake/Clang build            | Validates build using CMake generators and different toolchains.|

Caching strategies speed up restores for NuGet packages, third-party binaries, and build tools. Environment variables like `GITHUB_ACTIONS` are used to adjust verbosity and logging dynamically [build/build_thirdparty.cmd:145-153]().

Sources: [build/build_thirdparty.cmd:145-161]()

---

## Child Pages and Advanced Topics

For in-depth understanding and guidance on specific development areas, consult these child pages:

- **[Build System and Code Generation](#8.1)**  
  Comprehensive details on the build pipeline including batch scripts under `build/`, MSBuild integration, CMake and custom toolchain files under `cmake/`, header and dynamic data generation, driver packaging and signing, and GitHub Actions workflows.

- **[Installer (CustomSetupTool)](#8.2)**  
  Documentation on the setup/installer tool that handles wizard UI pages, download and extraction steps, installation, update and uninstall flows, and packaging considerations.

- **[Creating Plugins](#8.3)**  
  Developer guide for plugin creation including required plugin exports, use of callbacks, integrating UI elements, working with the ToolStatus interface, registering settings, and best practices for plugin authors.

---

### Summary Diagram: Natural Language to Key Code Entities in Build and Development

```mermaid
graph TD
    User["Developer"]
    Repo["SystemInformerRepository"]
    Scripts["build/*.cmd scripts"]
    Tool["CustomBuildTool.exe"]
    MSBuild["MSBuild / dotnet CLI"]
    CMake["CMake / Ninja"]
    Plugins["Plugins.sln"]
    KernelDriver["KSystemInformer.sln"]
    MainApp["SystemInformer.sln"]

    User --> Repo
    Repo --> Scripts
    Scripts --> Tool
    Tool --> MSBuild
    Tool --> CMake
    MSBuild --> MainApp
    MSBuild --> Plugins
    MSBuild --> KernelDriver
    User --> Plugins
```

Sources: [build/build_tools.cmd:1-115](), [build/build_zdriver.cmd:1-86](), [build/build_cmake.cmd:1-94]()

---

### Summary Diagram: Build and Tools Integration

```mermaid
graph TD
    subgraph "Build Environment Setup"
        VS["VisualStudio vswhere.exe"]
        WDK["Windows Driver Kit WDK"]
        SDK["Windows SDK"]
        DotNet["DotNet SDK 9.0"]
    end

    subgraph "Build Orchestrator"
        CBT["CustomBuildTool.exe"]
        DynData["DynData Code Generator"]
        HeaderGen["phapppub.h Merger"]
        SignTool["build_zsign.cmd"]
    end

    subgraph "Build Targets"
        KDriver["KSystemInformer.sys"]
        UserApp["SystemInformer.exe"]
        Plugins["ExtendedTools.dll"]
    end

    VS --> CBT
    WDK --> CBT
    SDK --> CBT
    DotNet --> CBT
    CBT --> DynData
    CBT --> HeaderGen
    CBT --> SignTool
    DynData --> KDriver
    HeaderGen --> UserApp
    HeaderGen --> Plugins
    CBT --> KDriver
    CBT --> UserApp
    CBT --> Plugins
```

Sources: [build/build_tools.cmd:100-134](), [build/build_zsign.cmd:1-57](), [Common.Kernel.props:1-43]()

---

# Page: Build System and Code Generation

# Build System and Code Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/cla.yml](.github/workflows/cla.yml)
- [.github/workflows/cmake.yml](.github/workflows/cmake.yml)
- [.github/workflows/msbuild.yml](.github/workflows/msbuild.yml)
- [.github/workflows/scan.yml](.github/workflows/scan.yml)
- [CMakeLists.txt](CMakeLists.txt)
- [Common.Kernel.props](Common.Kernel.props)
- [Common.Kernel.ruleset](Common.Kernel.ruleset)
- [Common.User.props](Common.User.props)
- [Directory.Build.targets](Directory.Build.targets)
- [KSystemInformer/KSystemInformer.inf](KSystemInformer/KSystemInformer.inf)
- [SystemInformer/CMakeLists.txt](SystemInformer/CMakeLists.txt)
- [SystemInformer/SystemInformer.vcxproj](SystemInformer/SystemInformer.vcxproj)
- [SystemInformer/SystemInformer.vcxproj.filters](SystemInformer/SystemInformer.vcxproj.filters)
- [SystemInformer/thrdctx.c](SystemInformer/thrdctx.c)
- [build/KSystemInformer.ddf](build/KSystemInformer.ddf)
- [build/build_cmake.cmd](build/build_cmake.cmd)
- [build/build_compile_commands.cmd](build/build_compile_commands.cmd)
- [build/build_devenv.cmd](build/build_devenv.cmd)
- [build/build_init.cmd](build/build_init.cmd)
- [build/build_thirdparty.cmd](build/build_thirdparty.cmd)
- [build/build_tools.cmd](build/build_tools.cmd)
- [build/build_verbose.cmd](build/build_verbose.cmd)
- [build/build_zdriver.cmd](build/build_zdriver.cmd)
- [build/build_zdriver_cab.cmd](build/build_zdriver_cab.cmd)
- [build/build_zdriver_sdk.cmd](build/build_zdriver_sdk.cmd)
- [build/build_zsign.cmd](build/build_zsign.cmd)
- [cmake/commands.cmake](cmake/commands.cmake)
- [cmake/platform.cmake](cmake/platform.cmake)
- [cmake/toolchain/clang-msvc-amd64.cmake](cmake/toolchain/clang-msvc-amd64.cmake)
- [cmake/toolchain/clang-msvc-arm64.cmake](cmake/toolchain/clang-msvc-arm64.cmake)
- [cmake/toolchain/clang-msvc-x86.cmake](cmake/toolchain/clang-msvc-x86.cmake)
- [cmake/toolchain/clang-msvc.cmake](cmake/toolchain/clang-msvc.cmake)
- [cmake/toolchain/finalize-msvc.cmake](cmake/toolchain/finalize-msvc.cmake)
- [cmake/toolchain/msvc-amd64.cmake](cmake/toolchain/msvc-amd64.cmake)
- [cmake/toolchain/msvc-arm64.cmake](cmake/toolchain/msvc-arm64.cmake)
- [cmake/toolchain/msvc-x86.cmake](cmake/toolchain/msvc-x86.cmake)
- [cmake/toolchain/msvc.cmake](cmake/toolchain/msvc.cmake)
- [cmake/toolchain/override-msvc.cmake](cmake/toolchain/override-msvc.cmake)
- [cmake/tools.cmake](cmake/tools.cmake)
- [kphlib/CMakeLists.txt](kphlib/CMakeLists.txt)
- [kphlib/kphlib_um.vcxproj](kphlib/kphlib_um.vcxproj)
- [phlib/CMakeLists.txt](phlib/CMakeLists.txt)
- [phlib/nativekey.c](phlib/nativekey.c)
- [phlib/nativepipe.c](phlib/nativepipe.c)
- [phlib/nativeprocess.c](phlib/nativeprocess.c)
- [phlib/nativetoken.c](phlib/nativetoken.c)
- [phlib/phlib.vcxproj](phlib/phlib.vcxproj)
- [phlib/phlib.vcxproj.filters](phlib/phlib.vcxproj.filters)
- [phnt/include/ntsxs.h](phnt/include/ntsxs.h)
- [plugins/CMakeLists.txt](plugins/CMakeLists.txt)
- [plugins/Plugins.props](plugins/Plugins.props)
- [tools/CustomSetupTool/CustomSetupTool.vcxproj](tools/CustomSetupTool/CustomSetupTool.vcxproj)
- [tools/peview/CMakeLists.txt](tools/peview/CMakeLists.txt)
- [tools/thirdparty/CMakeLists.txt](tools/thirdparty/CMakeLists.txt)
- [tools/thirdparty/thirdparty.vcxproj](tools/thirdparty/thirdparty.vcxproj)
- [tools/thirdparty/thirdparty.vcxproj.filters](tools/thirdparty/thirdparty.vcxproj.filters)

</details>



The System Informer build system is a comprehensive custom automation framework implemented primarily as a native AOT-compiled .NET console application (`CustomBuildTool.exe`). This build tool orchestrates a variety of tasks encompassing source compilation, dynamic kernel structure data generation, code signing, packaging, and deployment. The system supports multi-platform builds (x86, x64, ARM64), integrates with both MSBuild and CMake toolchains, automates driver CAB packaging and signing, and is tightly integrated with GitHub Actions CI workflows.

---

## 1. Architecture Overview

The core build system is centered around the `CustomBuildTool` project, which exposes commands for building, packaging, code generation, and signing within the repository. It acts as the single orchestration point that invokes MSBuild and CMake for compilation, performs generation of versioned kernel driver dynamic data, manages code signing (including Azure Key Vault integration), and produces deployment packages.

The following diagram maps major concepts from natural language "Build system components" to their code entity counterparts with explicit references to implementation files and function/class locations:

```mermaid
graph TB
    subgraph "CustomBuildTool Initialization"
        ProgramMain["Program.Main() [tools/CustomBuildTool/Program.cs:24-30]"]
        BuildClass["Build class [tools/CustomBuildTool/Build.cs:22-147]"]
        CommandLineInit["InitializeCommandLine() [tools/CustomBuildTool/Program.cs:38-139]"]
    end

    subgraph "Compilation Pipeline"
        MSBuildCall["Utils.ExecuteMsbuildCommand() [tools/CustomBuildTool/Utils.cs:184-246]"]
        CMakeCall["Utils.ExecuteCMakeCommand() [tools/CustomBuildTool/Utils.cs:247-312]"]
        VSLocate["FindVisualStudio()", "Visual Studio Detection [build/build_tools.cmd:117-150]"]
    end

    subgraph "Dynamic Data Generation"
        DynDataExecute["DynData.Execute() [tools/CustomBuildTool/DynData.cs:29-150]"]
        DynDataCmd["CreateDynDataCommand() [tools/CustomBuildTool/Program.cs:400-420]"]
    end

    subgraph "Code Signing"
        AzureSignInvoke["BuildAzure.SignFiles() [tools/CustomBuildTool/Build.cs:460-565]"]
        KphSignCmd["CreateKphSignCommand() [tools/CustomBuildTool/Program.cs:430-461]"]
        KeyVaultSigner["AuthenticodeKeyVaultSigner class [tools/CustomBuildTool/AzureSignTool/AuthenticodeKeyVaultSigner.cs:21-40]"]
    end

    ProgramMain --> BuildClass
    ProgramMain --> CommandLineInit
    CommandLineInit --> DynDataCmd
    CommandLineInit --> KphSignCmd
    BuildClass --> MSBuildCall
    BuildClass --> CMakeCall
    BuildClass --> DynDataExecute
    BuildClass --> AzureSignInvoke

    MSBuildCall --> VSLocate
    AzureSignInvoke --> KeyVaultSigner
```

**Sources:**  
[tools/CustomBuildTool/Program.cs:24-139](), [tools/CustomBuildTool/Build.cs:22-147,460-565](), [tools/CustomBuildTool/Utils.cs:184-312](), [tools/CustomBuildTool/DynData.cs:29-150](), [build/build_tools.cmd:117-150](), [tools/CustomBuildTool/AzureSignTool/AuthenticodeKeyVaultSigner.cs:21-40]()

---

## 2. Build Environment Initialization

The build process begins with environment setup, which includes locating required tools (Visual Studio, MSBuild, Git, Windows SDK, etc.) and parsing build parameters from environment variables and arguments.

### Detection of Build Tools and Environment Variables

- **Visual Studio Detection:** The batch script `build_tools.cmd` invokes `vswhere.exe` to determine the path of the latest installed Visual Studio with MSBuild support [build/build_tools.cmd:117-150]().  
- **MSBuild Path:** `Utils.GetMsbuildFilePath()` searches for MSBuild.exe using Visual Studio information or system PATH [tools/CustomBuildTool/Utils.cs:325-340]().  
- **Windows SDK Version:** Detected via registry or environment inspection [tools/CustomBuildTool/Utils.cs:505-520]().  
- **Git Binary:** Located via PATH or standard installation folders [tools/CustomBuildTool/Utils.cs:440-460]().

### Argument Parsing and Continuous Integration (CI) Detection

`Build.InitializeBuildArguments()` examines environment variables such as `GITHUB_ACTIONS` and `TF_BUILD` to detect CI environments and queries queue time from GitHub or AzureDevOps APIs. It configures build flags (e.g., canary, debug), reads commit hashes, branch names, version numbers, and output folder paths [tools/CustomBuildTool/Build.cs:84-180]().

```mermaid
graph LR
    InitEnv["Build.InitializeBuildArguments() [tools/CustomBuildTool/Build.cs:84-180]"]
    ParseEnvVars["Utils.GetEnvironmentVariable() and parsing [tools/CustomBuildTool/Utils.cs]()"]
    GitHubCI["BuildGithub.BuildQueryQueueTime() [tools/CustomBuildTool/Build.cs:116-124]"]
    AzureDevOpsCI["BuildDevOps.BuildQueryQueueTime() [tools/CustomBuildTool/Build.cs:106-114]"]

    InitEnv --> ParseEnvVars
    InitEnv --> GitHubCI
    InitEnv --> AzureDevOpsCI
```

**Sources:**  
[tools/CustomBuildTool/Build.cs:84-180](), [tools/CustomBuildTool/Utils.cs:320-345](), [build/build_tools.cmd:117-150]()

---

## 3. Compilation Pipelines

System Informer supports two major compilation workflows, accommodating Visual Studio/MSBuild and CMake (particularly for LLVM/Clang-cl toolchains), including multi-architecture build support.

### MSBuild Pipeline

- The primary solution `SystemInformer.sln` is built via MSBuild for architectures x86, x64, and ARM64.  
- Invocation is done through `Build.BuildSolution()` which internally calls `Utils.ExecuteMsbuildCommand()`, handling output redirection and concurrency flags [tools/CustomBuildTool/Build.cs:244-285](), [tools/CustomBuildTool/Utils.cs:184-246]().  
- The batch script `build_tools.cmd` ensures MSBuild and Visual Studio are prepared before the MSBuild build step [build/build_tools.cmd:40-90]().

### CMake and Toolchain Support

- CMake support is established primarily for LLVM/clang-cl builds, favoring cross-platform development flexibility.  
- The toolchain files under `cmake/toolchain/` (`clang-msvc.cmake` and variants) set compiler flags including C23/C++23 standards, SIMD extensions, and suppressions for MSVC compatibility warnings and linkers [cmake/toolchain/clang-msvc.cmake:1-134]().  
- The build tool exposes commands for CMake build orchestration and packaging (e.g., `CreateCMakeBuildCommand`) handled via `Utils.ExecuteCMakeCommand()` [tools/CustomBuildTool/Build.cs:285-300](), [tools/CustomBuildTool/Utils.cs:247-312]().

**Sources:**  
[tools/CustomBuildTool/Build.cs:244-300](), [tools/CustomBuildTool/Utils.cs:184-312](), [cmake/toolchain/clang-msvc.cmake:1-134](), [build/build_tools.cmd:40-90]()

---

## 4. Dynamic Data Generation

A unique aspect of System Informer is its dynamic kernel data generation system enabling the driver to operate version-agnostically across Windows releases.

### Overview

- The driver depends on version-specific kernel structure offsets which are stored in a manifest XML file: `kphdyn.xml`.  
- The `DynData.Execute()` method parses this XML, generating `kphdyn.c` and `kphdyn.h` source files embedded into the kernel driver build to allow runtime lookup of structure offsets [tools/CustomBuildTool/DynData.cs:29-150]().  
- This allows `KSystemInformer` to support multiple Windows versions without recompilation, improving compatibility and ease of updates.

### Runtime Usage

- The runtime driver uses the `KPH_DYN_CONFIG` structure defined in `kphdyn.h` to hold pointers and version keys for dynamic offset lookup [kphlib/include/kphdyn.h:104]().  
- Public key data for session token validation is embedded by the generator to assist secure communications in the kernel module.

**Sources:**  
[tools/CustomBuildTool/DynData.cs:29-150](), [kphlib/include/kphdyn.h:104](), [tools/CustomBuildTool/Program.cs:400-420]()

---

## 5. Code Signing System

System Informer incorporates an advanced multi-step code signing pipeline essential for driver integrity and trusted distribution.

### Azure Key Vault Code Signing

- The class `AuthenticodeKeyVaultSigner` abstracts interfacing with the Azure Key Vault signing infrastructure, enabling remote signing during CI builds [tools/CustomBuildTool/AzureSignTool/AuthenticodeKeyVaultSigner.cs:21-40]().  
- This ensures release binaries and installers receive secure, validated signatures from the repository's protected key vault.

### Detached Signature File Generation

- The build system generates detached signature `.sig` files for critical artifacts, especially kernel mode drivers, via methods such as `BuildVerify.CreateSigFile()` [tools/CustomBuildTool/Build.cs:460-565]().  
- Commands like `CreateKphSignCommand()` orchestrate signing flows, typically invoked in CI pipelines.

### Local Signing and Development

- Developers can perform local signing or skip signatures based on build flags detected during argument parsing, supporting quick iterations without requiring key vault access.

**Sources:**  
[tools/CustomBuildTool/AzureSignTool/AuthenticodeKeyVaultSigner.cs:21-40](), [tools/CustomBuildTool/Build.cs:460-565](), [tools/CustomBuildTool/Program.cs:430-461]()

---

## 6. Visual Studio and MSBuild Project Layout

The repository's MSBuild projects are carefully structured for maintainability and platform compatibility.

- The main application `SystemInformer.vcxproj` defines configurations for Debug/Release and platforms x86, x64, and ARM64, and specifies output and intermediate directories accordingly [SystemInformer/SystemInformer.vcxproj:1-102]().  
- The core library `phlib.vcxproj` and kernel driver `KSystemInformer.vcxproj` follow similar multi-platform configurations, using property sheets and imports to manage dependencies [phlib/phlib.vcxproj:1-102](), [KSystemInformer/KSystemInformer.vcxproj:1-104]().  
- Plugin projects import `Plugins.props` to unify plugin output paths and build settings [plugins/Plugins.props:1-60]().  
- MSBuild props files (such as `Common.User.props`) centralize common definitions such as root paths, warning treatments, and versioning metadata [Common.User.props:1-38]().

**Sources:**  
[SystemInformer/SystemInformer.vcxproj:1-102](), [phlib/phlib.vcxproj:1-102](), [KSystemInformer/KSystemInformer.vcxproj:1-104](), [plugins/Plugins.props:1-60](), [Common.User.props:1-38]()

---

## 7. Build Script Drivers (`build/*.cmd`)

The `build/` directory contains batch scripts that coordinate various stages of the build process in Windows environments.

- `build_tools.cmd`: Bootstraps the toolchain detection and publishes the native AOT build of `CustomBuildTool.exe`. It detects Visual Studio, ARM64 tool availability, cleans paths, and triggers the build of the CustomBuildTool itself [build/build_tools.cmd:1-164]().  
- `build_debug.cmd`, `build_release.cmd`: Scripts that invoke the build of the entire solution in Debug or Release mode respectively.  
- `build_zdriver.cmd`: Builds the kernel driver and packages it into its deployable form, including driver signing [build/build_zdriver.cmd:1-146]().  
- `build_init.cmd`: Initializes build prerequisites like third-party dependencies and cleans intermediate files.

The batch scripts often call `CustomBuildTool.exe` with flags like `-write-tools-id` to record build environment identifiers for reproducible builds.

**Sources:**  
[build/build_tools.cmd:1-164](), [build/build_zdriver.cmd:1-146](), [.github/workflows/msbuild.yml:1-190]()

---

## 8. GitHub Actions CI Workflows

The repository integrates tightly with GitHub Actions to provide automated continuous integration and code analysis.

### MSBuild-based Workflow (`.github/workflows/msbuild.yml`)

- Triggers on pushes, pull requests, and manual dispatch on `master` branch [.github/workflows/msbuild.yml:1-190]().  
- Caches NuGet packages and the compiled `CustomBuildTool` binary to minimize build time [.github/workflows/msbuild.yml:23-52]().  
- Builds `CustomBuildTool.exe` if cache is missed [.github/workflows/msbuild.yml:53-58]().  
- Runs the full solution build including kernel driver compilation with appropriate configuration flags.  
- Produces artifacts for later packaging and deployment [.github/workflows/msbuild.yml:116-123]().

### CodeQL Static Analysis (`.github/workflows/scan.yml`)

- Scheduled weekly and available on manual trigger for C++ and C# sources [.github/workflows/scan.yml:1-203]().  
- Uses CodeQL with Windows driver-specific query packs for kernel code analysis [.github/workflows/scan.yml:63-78]().  
- Performs result filtering to exclude irrelevant files before uploading findings [.github/workflows/scan.yml:80-93]().

### CMake-based Workflow (`.github/workflows/cmake.yml`)

- Executes builds targeting LLVM toolchain using CMake to ensure cross-platform flexibility and integration.

**Sources:**  
[.github/workflows/msbuild.yml:1-190](), [.github/workflows/scan.yml:1-203](), [.github/workflows/cmake.yml]()

---

## 9. Summary Diagram: Build System to Code Entities

This diagram presents a high-level overview bridging the natural build system concepts to specific code files and entities implementing the logic.

```mermaid
graph LR
    subgraph "Build System Concepts"
        EnvSetup["Environment Setup"]
        BuildCompile["Compilation (MSBuild, CMake)"]
        GenDynamicData["Dynamic Kernel Data Generation"]
        CodeSign["Code Signing & Verification"]
        Packaging["Packaging & Deployment"]
        CI_CD["GitHub Actions CI/CD"]
    end

    subgraph "Code Entities"
        BuildClass["CustomBuildTool.Build [Build.cs]"]
        ProgramMain["Program.Main() [tools/CustomBuildTool/Program.cs]"]
        UtilsMethods["Utils helpers [Utils.cs]"]
        DynData["DynData.Execute() [tools/CustomBuildTool/DynData.cs]"]
        KeyVaultSigner["AuthenticodeKeyVaultSigner [tools/CustomBuildTool/AzureSignTool/]"]
        MSBuildUtils["ExecuteMsbuildCommand() [tools/CustomBuildTool/Utils.cs]"]
        CMakeUtils["ExecuteCMakeCommand() [tools/CustomBuildTool/Utils.cs]"]
        BuildScripts["build_tools.cmd, build_zdriver.cmd"]
        GitHubActions[".github/workflows/msbuild.yml, scan.yml"]
    end

    EnvSetup --> BuildClass
    EnvSetup --> ProgramMain
    EnvSetup --> UtilsMethods

    BuildCompile --> MSBuildUtils
    BuildCompile --> CMakeUtils
    BuildCompile --> BuildScripts

    GenDynamicData --> DynData

    CodeSign --> BuildClass
    CodeSign --> KeyVaultSigner

    Packaging --> BuildScripts

    CI_CD --> GitHubActions
```

**Sources:**  
[tools/CustomBuildTool/Build.cs]()(), [tools/CustomBuildTool/Program.cs]()(), [tools/CustomBuildTool/Utils.cs]()(), [tools/CustomBuildTool/DynData.cs]()(), [tools/CustomBuildTool/AzureSignTool/AuthenticodeKeyVaultSigner.cs]()(), [build/build_tools.cmd]()(), [build/build_zdriver.cmd]()(), [.github/workflows/msbuild.yml]()(), [.github/workflows/scan.yml]()()

---

This completes the detailed overview of the System Informer build system and code generation framework. The design focuses on robust multi-architecture compilation, dynamic versioned driver data generation, secure signing procedures, and seamless CI/CD automation to ensure reliable and reproducible software delivery.

---

# Page: Installer (CustomSetupTool)

# Installer (CustomSetupTool)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [SystemInformer/version.rc](SystemInformer/version.rc)
- [tools/CustomSetupTool/CustomSetupTool.vcxproj.filters](tools/CustomSetupTool/CustomSetupTool.vcxproj.filters)
- [tools/CustomSetupTool/download.c](tools/CustomSetupTool/download.c)
- [tools/CustomSetupTool/extract.c](tools/CustomSetupTool/extract.c)
- [tools/CustomSetupTool/install.c](tools/CustomSetupTool/install.c)
- [tools/CustomSetupTool/main.c](tools/CustomSetupTool/main.c)
- [tools/CustomSetupTool/resource.h](tools/CustomSetupTool/resource.h)
- [tools/CustomSetupTool/resource.rc](tools/CustomSetupTool/resource.rc)
- [tools/CustomSetupTool/setup.h](tools/CustomSetupTool/setup.h)
- [tools/CustomSetupTool/startpage.c](tools/CustomSetupTool/startpage.c)
- [tools/CustomSetupTool/uninstall.c](tools/CustomSetupTool/uninstall.c)
- [tools/CustomSetupTool/update.c](tools/CustomSetupTool/update.c)
- [tools/CustomSetupTool/util.c](tools/CustomSetupTool/util.c)
- [tools/CustomSetupTool/version.rc](tools/CustomSetupTool/version.rc)
- [tools/CustomSetupTool/wizard.c](tools/CustomSetupTool/wizard.c)
- [tools/peview/version.rc](tools/peview/version.rc)
- [tools/versioning/version.rc](tools/versioning/version.rc)

</details>



This page documents the **CustomSetupTool**, the dedicated setup and installer tool for **System Informer**. It details the wizard-based UI pages, download and extraction mechanisms, the install/update/uninstall procedural flows, and the packaging/build system integration. The content explains the key data flows, functions, and classes involved in the installation lifecycle and provides diagrams mapping natural language concepts to the exact code entities.

---

## 1. Purpose and Scope

CustomSetupTool orchestrates the installation, updating, and uninstallation of System Informer on Windows. It presents a wizard interface guiding users through selecting installation paths, shortcut options, and progress reporting, while handling all backend operations such as file extraction, registry integration, driver management, and cleanup. It ensures smooth transitions across installation modes with UI callbacks reflecting each stage state.

Key concerns include:

- Maintaining consistent UI/UX via task dialogs and property sheets.
- Handling installation directory configuration and validation.
- Downloading update packages and extracting content.
- Managing the kernel driver lifecycle during setup operations.
- Registering/unregistering in Windows Registry for uninstall support and system integration (shortcuts, autostart, App Paths, IFE Options).
- Tracking progress, errors, and reboot requirements.
- Interfacing with the build system for packaging updates.

Sources: `tools/CustomSetupTool/setup.h`, `tools/CustomSetupTool/main.c`

---

## 2. Wizard Pages: UI Flow and Callbacks

The setup uses Windows Task Dialogs and property sheet (wizard) dialogs to guide the user.

### Wizard Dialogs and Pages

- **Welcome Page**: Entry point showing information about installing or uninstalling System Informer [tools/CustomSetupTool/resource.rc:38-60]().
- **Config Page / Path Selection**: Allows browsing/selecting the installation directory, warns if non-empty [tools/CustomSetupTool/resource.rc:62-74]().
- **Shortcut Options Page**: Configures Start Menu folder name and shortcut creation (desktop, start menu) [tools/CustomSetupTool/resource.rc:76-89]().
- **Install/Update/Uninstall Progress Pages**: Show progress bars, status messages [tools/CustomSetupTool/resource.rc:91-102]().
- **Completed Page**: Reports successful operation, option to launch System Informer [tools/CustomSetupTool/resource.rc:104-114]().
- **Error Pages**: Display errors encountered during any phase [tools/CustomSetupTool/resource.rc:116-126]().

Code: Implemented mainly in `wizard.c` and referenced `main.c` for dialog subclass procedures.

Sources: `tools/CustomSetupTool/resource.rc`, `tools/CustomSetupTool/wizard.c`, `tools/CustomSetupTool/main.c`

---

### Key Wizard Page Display Functions

- `ShowWelcomePageDialog` [tools/CustomSetupTool/setup.h:133-135]()
- `ShowConfigPageDialog` [tools/CustomSetupTool/setup.h:137-139]()
- `ShowDownloadPageDialog` [tools/CustomSetupTool/setup.h:145-147]()
- `ShowInstallPageDialog` [tools/CustomSetupTool/setup.h:157-159]()
- `ShowUninstallPageDialog` [tools/CustomSetupTool/setup.h:161-163]()
- `ShowUpdatePageDialog` [tools/CustomSetupTool/setup.h:177-179]()
- `ShowCompletedPageDialog` [tools/CustomSetupTool/setup.h:149-151]()
- `ShowErrorPageDialog` [tools/CustomSetupTool/setup.h:153-155]()

These functions prepare `TASKDIALOGCONFIG` structures for task dialogs, registering appropriate callbacks like `SetupWelcomePageCallbackProc` and handling UI events for each stage.

Sources: `tools/CustomSetupTool/setup.h`, `tools/CustomSetupTool/startpage.c`

---

### Task Dialog Subclass and Bootstrap

- `SetupTaskDialogSubclassProc` is a window procedure subclass intercepting custom `WM_APP + x` messages to switch pages dynamically [tools/CustomSetupTool/main.c:31-103]().

- `SetupTaskDialogBootstrapCallback` initializes UI resources (icons, dark mode), sets up subclass proc, and chooses the starting page based on the install mode (Install, Update, Uninstall) [tools/CustomSetupTool/main.c:115-185]().

Sources: `tools/CustomSetupTool/main.c`

---

### Dark Mode Support

The installer supports Windows dark mode.

- `SetupQueryDarkMode` detects if dark mode is enabled in the OS [tools/CustomSetupTool/wizard.c:84-102]().
- `SetupApplyDarkModeToPage` applies dark visual styles to dialog windows [tools/CustomSetupTool/wizard.c:121-123]().
- `SetupAllowDarkModeForWindow` and `SetupUpdateWindowBorderColor` set immersive dark mode and border colors if supported [tools/CustomSetupTool/wizard.c:109-158]().

These functions reside in `wizard.c` [tools/CustomSetupTool/wizard.c:79-158]().

Sources: `tools/CustomSetupTool/wizard.c`

---

### Directory Selection and Validation

- `SetupShowBrowseDialog` launches a folder picker for users to select a different install directory [tools/CustomSetupTool/startpage.c:19-53]().
  
- `SetupShowDirectoryWarningPrompt` enumerates the selected directory contents and warns if non-empty, prompting the user to confirm overwriting [tools/CustomSetupTool/startpage.c:88-127]().

Sources: `tools/CustomSetupTool/startpage.c`

---

## 3. Download and Extraction

### Download

- The installer downloads update packages (zipped builds) to a temporary location [tools/CustomSetupTool/download.c:51-150]().
- The download logic is encapsulated in `download.c` but relevant progress updates occur via functions in `update.c`.
- Download size limits and failover policies adhere to constants (e.g., `SETUP_MAX_DOWNLOAD_SIZE`) set in the header [tools/CustomSetupTool/setup.h:53]().

Sources: `tools/CustomSetupTool/download.c`, `tools/CustomSetupTool/setup.h`, `tools/CustomSetupTool/update.c`

### Extraction

- File extraction uses the `miniz` library (`miniz.h`) [tools/CustomSetupTool/download.c:6]().
- `SetupExtractBuild` (in `extract.c`) manages decompressing the zip archive into the installation folder.
- Extraction progress is displayed with marquee progress bars and status text using `SetupSetProgressMarquee`, `SetupSetProgressText`, and `SetupSetProgressValue` [tools/CustomSetupTool/extract.c:14-82]().
- Existing kernel driver files are compared byte-wise for update necessity (`SetupIsFileUnchanged`) and updated atomically (`SetupMoveFileWin32`) to ensure safe driver file replacement [tools/CustomSetupTool/extract.c:91-211]().

Sources: `tools/CustomSetupTool/extract.c`, `tools/CustomSetupTool/download.c`

---

## 4. Install, Update, and Uninstall Flows

The core logic for the install/update/uninstall workflows runs on worker threads to keep the UI responsive.

### Installation Flow

Implemented in `install.c` within `SetupProgressThread`:

1. Verify and prepare the installation directory (create if needed) [tools/CustomSetupTool/install.c:80-88]().
2. Shutdown running instances of System Informer (both app and driver) [tools/CustomSetupTool/install.c:93-114]().
3. Update settings files if upgrading [tools/CustomSetupTool/install.c:117-128]().
4. Clean up previous Windows integration elements (autorun entries, IFE options) [tools/CustomSetupTool/install.c:143-152]().
5. Delete previous shortcuts and uninstall files [tools/CustomSetupTool/install.c:151-152]().
6. Create new uninstall files and registry entries (ARP uninstall key) [tools/CustomSetupTool/install.c:158-176]().
7. Create Windows Error Reporting config and autorun registries [tools/CustomSetupTool/install.c:182-190]().
8. Create shortcuts (desktop and start menu) [tools/CustomSetupTool/install.c:215-216]().
9. Extract the program files (using extraction functions) [tools/CustomSetupTool/install.c:227-233]().
10. Finalize progress and notify completion, posting `SETUP_SHOWFINAL` to update UI [tools/CustomSetupTool/install.c:235-238]().

Error in any step aborts and posts error notifications to UI [tools/CustomSetupTool/install.c:20-238]().

Sources: `tools/CustomSetupTool/install.c`

---

### Update Flow

Implemented in `update.c` within `SetupUpdateBuild`:

- Downloads the update package [tools/CustomSetupTool/update.c:35]().
- Creates necessary directories [tools/CustomSetupTool/update.c:49]().
- Stops running application and kernel driver [tools/CustomSetupTool/update.c:76-92]().
- Updates uninstallers and Windows integration registry info [tools/CustomSetupTool/update.c:100-168]().
- Extracts updated files [tools/CustomSetupTool/update.c:122]().
- Upgrades and converts settings files [tools/CustomSetupTool/update.c:132-140]().
- Finalizes progress and signals success or failure through UI messages [tools/CustomSetupTool/update.c:181-210]().

Update UI callbacks manage progress dialog events [tools/CustomSetupTool/update.c:20-246]().

Sources: `tools/CustomSetupTool/update.c`

---

### Uninstall Flow

Implemented in `uninstall.c` within `SetupUninstallBuild`:

- Stops app and kernel driver.
- Removes Windows integration (registry cleanup).
- Deletes shortcuts.
- Deletes uninstall files and registry keys.
- Deletes installation directory contents or schedules removal on reboot [tools/CustomSetupTool/uninstall.c:190-203]().
- Optionally deletes user application data.
- Posts completion or error UI messages.

Sources: `tools/CustomSetupTool/uninstall.c`

---

## 5. Windows Integration: Registry and Shortcuts

The installer manipulates Windows registry to:

- Register uninstall information under `HKLM\Software\Microsoft\Windows\CurrentVersion\Uninstall\SystemInformer(-Channel)` keys [tools/CustomSetupTool/util.c:34-40]().
- Manage `App Paths` key for executable discovery [tools/CustomSetupTool/util.c:41]().
- Manage Image File Execution Option (IFEO) keys for Task Manager replacement and System Informer [tools/CustomSetupTool/util.c:42-44]().
- Manage startup Run keys for autostart [tools/CustomSetupTool/util.c:46]().

Shortcuts:

- Created or removed in "Public Programs" and desktop folders, with options available on whether to create desktop or start menu shortcuts [tools/CustomSetupTool/util.c:155-199]().
- Shortcut creation preferences and previous folder settings are handled to maintain backward compatibility and user preferences [tools/CustomSetupTool/util.c:120-153]().

Sources: `tools/CustomSetupTool/util.c`

---

## 6. Packaging and Build Integration

- The setup builds are compiled via `CustomSetupTool.vcxproj`, supporting multiple architectures (Win32, x64, ARM64) and configurations (Debug, Release).
- The installer is tightly integrated into the CI/CD pipeline, obtaining embedded resources such as version info and base64 binaries for in-place resource packaging (`version.rc`, `resource.rc`) [tools/CustomSetupTool/version.rc:53-55]().
- Setup binary embeds the System Informer version, branding, and icons via resource script files (`resource.rc`, `version.rc`) ensuring correct display in dialogs and shell [tools/CustomSetupTool/version.rc:62-94](), [tools/CustomSetupTool/resource.rc:30-31]().

Sources: `tools/CustomSetupTool/version.rc`, `tools/CustomSetupTool/resource.rc`

---

## 7. Data Flow Diagram: Installation Lifecycle and Core Modules

Title: "Setup Data Flow and Module Interactions"
```mermaid
flowchart TD
    UI[""Wizard/UI Pages (wizard.c, main.c)""] -->|User Interaction| Context[""PH_SETUP_CONTEXT""]
    Context -->|Guides| InstallerThread[""Install/Update/Uninstall Worker Threads (install.c, update.c, uninstall.c)""]
    InstallerThread -->|Call| DownloadModule[""Download Module (download.c)""]
    InstallerThread -->|Call| ExtractModule[""Extract Module (extract.c)""]
    InstallerThread -->|Call| DriverMgmt[""Kernel Driver Manage (install.c)""]
    InstallerThread -->|Call| RegistryMgmt[""Registry Integration (util.c)""]
    InstallerThread -->|Call| ShortcutMgmt[""Shortcut Creation/Deletion (util.c)""]
    InstallerThread -->|Report Progress| UI
    UI -->|Display Status| User[""End User""]
```

- The central structure `PH_SETUP_CONTEXT` carries the current install state, flags, paths, and handles [tools/CustomSetupTool/setup.h:69-115]().
- Worker threads invoked for long-running operations notify UI via Windows messages [tools/CustomSetupTool/main.c:31-103]().
- The UI thread handles wizard page transitions and progress updates [tools/CustomSetupTool/wizard.c]().
- Modules for downloading, extracting, registry management, and shortcuts operate under the context guiding their workflow [tools/CustomSetupTool/download.c](), [tools/CustomSetupTool/extract.c](), [tools/CustomSetupTool/util.c]().

Sources:  
`tools/CustomSetupTool/wizard.c`, `tools/CustomSetupTool/main.c`, `tools/CustomSetupTool/install.c`,  
`tools/CustomSetupTool/extract.c`, `tools/CustomSetupTool/util.c`, `tools/CustomSetupTool/uninstall.c`, `tools/CustomSetupTool/update.c`, `tools/CustomSetupTool/setup.h`

---

## 8. Code Entity Mapping: UI Pages to Callbacks

Title: "Mapping Wizard Pages to Code Callbacks"
```mermaid
graph LR
    WelcomePage[""Welcome Page (IDD_WELCOME)""] -->|callback| SetupWelcomePageCallbackProc[""SetupWelcomePageCallbackProc""]
    ConfigPage[""Config Page (IDD_CONFIG)""] -->|callback| SetupConfigPageCallbackProc[""ShowConfigPageDialog""]
    InstallPage[""Install Progress (IDD_INSTALL)""] -->|callback| SetupInstallPageCallbackProc[""ShowInstallPageDialog""]
    UninstallPage[""Uninstall Prompt (IDD_UNINSTALL)""] -->|callback| TaskDialogUninstallConfirmCallbackProc[""ShowUninstallPageDialog""]
    UpdatePage[""Update Progress (IDD_UPDATE)""] -->|callback| SetupUpdatingTaskDialogCallbackProc[""SetupUpdatingTaskDialogCallbackProc""]
    CompletedPage[""Setup Complete (IDD_COMPLETED)""] -->|callback| SetupCompletedTaskDialogCallbackProc[""ShowCompletedPageDialog""]
    ErrorPage[""Error Page (IDD_ERROR)""] -->|callback| ShowErrorPageDialog[""ShowErrorPageDialog""]
    TaskDialogSubclass[""SetupTaskDialogSubclassProc""] -->|message handling| UIMessageRouting[""Routes WM_APP messages to pages""]
```

This diagram illustrates natural language terms of wizard pages and their corresponding C callback functions and message handlers responsible for UI interaction and control flow [tools/CustomSetupTool/main.c:31-103](), [tools/CustomSetupTool/wizard.c]().

Sources: `tools/CustomSetupTool/wizard.c`, `tools/CustomSetupTool/main.c`, `tools/CustomSetupTool/resource.rc`

---

## 9. Important Data Structures and Context

### `PH_SETUP_CONTEXT`

Central context structure carrying setup state including:

- Handles to dialogs, icons [tools/CustomSetupTool/setup.h:71-74]().
- Flags for installer state (silent, hide UI, reboot needed) [tools/CustomSetupTool/setup.h:77-96]().
- Install mode (install/update/uninstall) [tools/CustomSetupTool/setup.h:98]().
- Installation path strings, shortcut folder names [tools/CustomSetupTool/setup.h:99-102]().
- The last status code of operations [tools/CustomSetupTool/setup.h:104]().
- Handles for subprocess management (elevated relaunch) [tools/CustomSetupTool/setup.h:110]().
- Reference-counted string objects enable safe lifetime management.

Defined in `setup.h` [tools/CustomSetupTool/setup.h:69-115]().

Sources: `tools/CustomSetupTool/setup.h`

---

## 10. Installation Steps Summary with Key Calls

| Step                          | Function / Module                         | Description                                                                                       |
|-------------------------------|------------------------------------------|-------------------------------------------------------------------------------------------------|
| Parse command line             | `SetupParseCommandLine`                   | Set install mode, paths, flags [tools/CustomSetupTool/setup.h:117-119]()                         |
| Show wizard / task dialog      | `SetupShowWizard`, `SetupTaskDialogSubclassProc` | Present UI dialogs and navigate pages [tools/CustomSetupTool/main.c:31-103]()                   |
| Select installation folder     | `SetupShowBrowseDialog`                   | Folder picker UI [tools/CustomSetupTool/startpage.c:19-53]()                                     |
| Validate directory             | `SetupShowDirectoryWarningPrompt`         | Enumerate directory content warning [tools/CustomSetupTool/startpage.c:88-127]()                |
| Initialize shortcut options   | `SetupInitializeShortcutOptions`           | Detect existing shortcuts, preferences [tools/CustomSetupTool/util.c:155-202]()                 |
| Perform install/update/uninstall worker thread | `SetupProgressThread`, `SetupUpdateBuild`, `SetupUninstallBuild` | Run installation logic including file extraction, registry writes, service/driver shutdown [tools/CustomSetupTool/install.c:20-238](), [tools/CustomSetupTool/update.c:20-211](), [tools/CustomSetupTool/uninstall.c]() |
| Download update package        | `SetupDownloadBuildZip`                   | Download zip file [tools/CustomSetupTool/download.c:152-158]()                                     |
| Extract files                 | `SetupExtractBuild`                        | Extract from zip using miniz [tools/CustomSetupTool/extract.c]()                                 |
| Shutdown existing app          | `SetupShutdownApplication`                 | Stop running processes [tools/CustomSetupTool/install.c:98]()                                    |
| Stop kernel driver            | `SetupUninstallDriver`                      | Stop driver service and uninstall driver [tools/CustomSetupTool/install.c:110]()                |
| Create shortcuts and uninstall files | `SetupCreateUninstallFile` and `SetupCreateShortcuts` | Write uninstall executable and shortcut files [tools/CustomSetupTool/install.c:160-216]()        |
| Update Windows integration    | `SetupCreateWindowsOptions`, `SetupCreateAutoRunEntry`, `SetupCreateTaskMgrDebuggerIfeo` | Write registry keys for App Paths, startup, IFE options [tools/CustomSetupTool/install.c:190-208]() |
| Clean up (uninstall)           | `SetupDeleteWindowsOptions`, `SetupDeleteShortcuts`, `SetupDeleteUninstallFile` | Remove registry, shortcuts, uninstall files [tools/CustomSetupTool/uninstall.c]()             |
| Finalize                     | Post UI messages to show final state       | `SETUP_SHOWFINAL`, `SETUP_SHOWUNINSTALLFINAL`, `SETUP_SHOWUPDATEFINAL` are posted to UI thread [tools/CustomSetupTool/update.c:192](), [tools/CustomSetupTool/install.c:235-238]() |

Sources: `tools/CustomSetupTool/install.c`, `tools/CustomSetupTool/update.c`, `tools/CustomSetupTool/uninstall.c`, `tools/CustomSetupTool/util.c`, `tools/CustomSetupTool/startpage.c`, `tools/CustomSetupTool/main.c`, `tools/CustomSetupTool/download.c`, `tools/CustomSetupTool/extract.c`, `tools/CustomSetupTool/setup.h`

---

## 11. Packaging Integration: Build and Resources

- The setup tool is a standalone executable project with multi-platform support configured in `CustomSetupTool.vcxproj`.
- Icons, dialogs, and version info are embedded as resources (`resource.rc`, `version.rc`), linking with `phappres.h` for app resource definitions [tools/CustomSetupTool/version.rc:12](), [tools/CustomSetupTool/resource.rc:12]().
- The build system integrates with versioning constants (`PHAPP_VERSION_NUMBER`, etc.) for embedding consistent version strings and file information [tools/CustomSetupTool/version.rc:63-64]().

This tight integration ensures the installer is synchronized with the System Informer release cycle.

Sources: `tools/CustomSetupTool/version.rc`, `tools/CustomSetupTool/resource.rc`

---

# Summary

The **CustomSetupTool** installer is a comprehensive Windows setup application that handles System Informer installation, update, and removal by combining an interactive wizard UI with backend operations such as download, extraction, registration, driver management, and system integration. The installer uses Windows native UI controls extended with custom callbacks, manages all necessary registry keys and filesystem shortcuts, and is built to be tightly coupled to the main application versioning and build ecosystem.

Sources: `tools/CustomSetupTool/setup.h`, `tools/CustomSetupTool/main.c`, `tools/CustomSetupTool/install.c`, `tools/CustomSetupTool/update.c`, `tools/CustomSetupTool/uninstall.c`, `tools/CustomSetupTool/util.c`, `tools/CustomSetupTool/extract.c`, `tools/CustomSetupTool/download.c`, `tools/CustomSetupTool/wizard.c`, `tools/CustomSetupTool/startpage.c`

---

# Page: Creating Plugins

# Creating Plugins

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [SystemInformer/extmgr.c](SystemInformer/extmgr.c)
- [SystemInformer/include/extmgr.h](SystemInformer/include/extmgr.h)
- [SystemInformer/include/extmgri.h](SystemInformer/include/extmgri.h)
- [SystemInformer/include/phplug.h](SystemInformer/include/phplug.h)
- [SystemInformer/include/procgrp.h](SystemInformer/include/procgrp.h)
- [SystemInformer/plugin.c](SystemInformer/plugin.c)
- [SystemInformer/sdk/phdk.h](SystemInformer/sdk/phdk.h)
- [SystemInformer/sdk/readme.txt](SystemInformer/sdk/readme.txt)
- [phlib/include/ph.h](phlib/include/ph.h)
- [phlib/include/phbase.h](phlib/include/phbase.h)
- [plugins/DotNetTools/CMakeLists.txt](plugins/DotNetTools/CMakeLists.txt)
- [plugins/ExtendedNotifications/CMakeLists.txt](plugins/ExtendedNotifications/CMakeLists.txt)
- [plugins/ExtendedServices/CMakeLists.txt](plugins/ExtendedServices/CMakeLists.txt)
- [plugins/ExtendedTools/CMakeLists.txt](plugins/ExtendedTools/CMakeLists.txt)
- [plugins/HardwareDevices/CMakeLists.txt](plugins/HardwareDevices/CMakeLists.txt)
- [plugins/NetworkTools/CMakeLists.txt](plugins/NetworkTools/CMakeLists.txt)
- [plugins/OnlineChecks/CMakeLists.txt](plugins/OnlineChecks/CMakeLists.txt)
- [plugins/Updater/CMakeLists.txt](plugins/Updater/CMakeLists.txt)
- [plugins/UserNotes/CMakeLists.txt](plugins/UserNotes/CMakeLists.txt)
- [tools/CustomSetupTool/CustomSetupTool.slnx](tools/CustomSetupTool/CustomSetupTool.slnx)

</details>



This document provides a comprehensive developer guide for creating plugins for System Informer. Plugins extend the application's core functionality by registering callbacks, adding UI elements, integrating with data providers, and exposing custom interfaces.

---

## Plugin Structure and Required Exports

### Core Plugin Instance

Every plugin must export a global variable named `PluginInstance` of type `PPH_PLUGIN`. This variable represents the plugin instance handle and acts as the primary interface for the plugin to interact with the System Informer core and phlib services.

```c
PPH_PLUGIN PluginInstance = NULL;
```

This export is critical because the System Informer core queries this variable during dynamic loading to manage the plugin lifecycle and interaction.

Sources: [plugins/UserNotes/main.c:22](), [plugins/ToolStatus/main.c:50]()

### Plugin Registration and Initialization

Plugins are loaded dynamically by the System Informer application via `PhLoadPlugin`. During loading, the plugin must register itself by providing callbacks and initialization code.

```mermaid
graph TB
    subgraph "SystemInformer/plugin.c"
        PluginLoader["PhLoadPlugin()"]
        CallbackDispatcher["PhInvokeCallback()"]
    end
    
    subgraph "Plugin DLL (e.g. plugins/UserNotes/main.c)"
        DllMain["DllMain()"]
        PluginInstance["PPH_PLUGIN PluginInstance"]
        LoadCallback["LoadCallback()"]
    end
    
    DllMain -->|"1. Registers"| PluginLoader
    PluginLoader -->|"2. Sets"| PluginInstance
    PluginLoader -->|"3. Dispatches PluginCallbackLoad"| CallbackDispatcher
    CallbackDispatcher -->|"4. Invokes"| LoadCallback
    
    style PluginInstance fill:none,stroke-width:2px
    style LoadCallback fill:none,stroke-width:2px
```

The core calls `PhLoadPlugin` providing a path to the plugin DLL, which then registers the plugin instance handle and dispatches the `PluginCallbackLoad` event to initialize the plugin, register settings, and set up UI hooks.

Sources: [SystemInformer/plugin.c:59-61](), [plugins/UserNotes/main.c:1186-1215]()

---

## Callback System

System Informer exposes extensibility through a robust callback system defined in `phplug.h`, allowing plugins to interact with lifecycle events, UI initialization, and specific data provider events.

### Plugin Lifecycle Callbacks

Plugins should register for core callbacks via `PhRegisterCallback`:

| Callback Type          | Purpose                                              | Example Code Location                    |
|-----------------------|-----------------------------------------------------|----------------------------------------|
| `PluginCallbackLoad`    | Initialize plugin, register settings and UI hooks.  | [plugins/UserNotes/main.c:1200-1205]() |
| `PluginCallbackUnload`  | Cleanup resources and unregister callbacks.          | [plugins/UserNotes/main.c:1206-1211]() |
| `PluginCallbackMenuItem`| Handle clicks on plugin-added menu items.            | [plugins/UserNotes/main.c:26]()         |
| `PluginCallbackShowOptions` | Show plugin configuration / options dialog.       | [plugins/UserNotes/main.c:25]()         |

Sources: [SystemInformer/include/phplug.h:92-102](), [plugins/UserNotes/main.c:23-40]()

### General Application Callbacks

Beyond core lifecycle events, plugins subscribe to general callbacks defined in `PH_GENERAL_CALLBACK`:

| Callback Name                      | Event Description                                    |
|----------------------------------|----------------------------------------------------|
| `GeneralCallbackProcessesUpdated`  | Invoked after process provider completes a refresh.|
| `GeneralCallbackMainMenuInitializing` | Allows adding menu items to the application's main menu bar. |
| `GeneralCallbackProcessMenuInitializing` | Allows adding menu items to process context menus. |
| `GeneralCallbackMainWindowShowing`| Called just before the main window is shown.         |

Sources: [SystemInformer/include/phplug.h:23-90](), [plugins/ToolStatus/main.c:57-68]()

---

## UI Integration

Plugins commonly extend the user interface by adding custom menu items, UI panels, tree columns, and controls.

### Adding Menu Items

To add menu items, listen for menu initialization callbacks such as `GeneralCallbackMainMenuInitializing` or `GeneralCallbackProcessMenuInitializing`.

```c
_Function_class_(PH_CALLBACK_FUNCTION)
VOID NTAPI MainMenuInitializingCallback(
    _In_ PVOID Parameter,
    _In_opt_ PVOID Context
    )
{
    PPH_PLUGIN_MENU_INFORMATION menuInfo = Parameter;
    PPH_EMENU_ITEM menuItem;

    if (menuInfo->u.MainMenu.SubMenuIndex != PH_MENU_ITEM_LOCATION_TOOLS)
        return;

    menuItem = PhPluginCreateEMenuItem(PluginInstance, 0, 0, L"My Plugin Tool", NULL);
    PhInsertEMenuItem(menuInfo->Menu, menuItem, ULONG_MAX);
}
```

This approach utilizes phlib/app core helpers `PhPluginCreateEMenuItem` and `PhInsertEMenuItem` to create and insert menu items safely.

Sources: [plugins/UserNotes/main.c:641-660](), [plugins/ToolStatus/main.c:121-160]()

### TreeView Integration (Custom Columns)

Plugins can enhance tree views (Process Tree, Service Tree, etc.) by adding custom columns and handling item rendering.

```mermaid
graph LR
    subgraph "Tree Integration Flow"
        Init["TreeNewInitializingCallback"]
        AddCol["PhPluginAddTreeNewColumn()"]
        MsgCB["TreeNewMessageCallback"]
        GetText["TreeNewGetCellText"]
    end
    
    Init --> AddCol
    AddCol -.-> MsgCB
    MsgCB -->|"Handles Message"| GetText
    
    style Init fill:none,stroke-width:2px
    style MsgCB fill:none,stroke-width:2px
```

- **TreeNewInitializingCallback**: Plugin registers column additions using `PhPluginAddTreeNewColumn()`.
- **TreeNewMessageCallback**: Handles messages for custom drawing and data retrieval.
- **TreeNewGetCellText**: Provides cell text for the custom columns.

Sources: [plugins/UserNotes/main.c:34-36](), [plugins/ToolStatus/main.c:93-102]()

---

## ToolStatus Interface

The `ToolStatus` plugin offers a specialized interface enabling plugins to integrate with the toolbar, status bar, and global search system.

### Key Interface Functions

| Function                 | Description                                  |
|--------------------------|----------------------------------------------|
| `RegisterSearchHandler`  | Registers a callback when global search text changes. |
| `GetSearchText`          | Retrieves current text from the search box. |
| `SetSearchText`          | Programmatically sets text in the search box. |

Plugins obtain the interface pointer at runtime and use these functions to integrate search-related features.

Sources: [plugins/include/toolstatusintf.h:20-50](), [plugins/ToolStatus/plugin.c:157-160]()

---

## Settings and Configuration

Plugins must leverage the centralized settings subsystem (`settings.h`) to persist configuration and state. All settings are namespaced to avoid collisions.

### Registration and Access Pattern

1. **Register Settings:** During plugin load (`PluginCallbackLoad`), register settings keys with default values:
   ```c
   #define SETTING_NAME_MY_ENABLED L"MyPlugin.Enabled"
   PhAddIntegerSetting(SETTING_NAME_MY_ENABLED, L"1");
   ```
2. **Read Settings:** Obtain setting values via:
   ```c
   ULONG enabled = PhGetIntegerSetting(SETTING_NAME_MY_ENABLED);
   ```
3. **Write Settings:** Update settings persistently by calling:
   ```c
   PhSetIntegerSetting(SETTING_NAME_MY_ENABLED, enabled);
   ```

Sources: [phlib/settings.c:98-110](), [phlib/settings.c:235-250](), [plugins/ToolStatus/main.c:168-169]()

---

## Data Provider Extensions

System Informer permits plugins to attach custom per-object data via Object Extensions on core entities like processes or services.

```c
typedef struct _MY_PROCESS_EXTENSION {
    ULONG64 CustomCounter;
    PPH_STRING Note;
} MY_PROCESS_EXTENSION, *PMY_PROCESS_EXTENSION;
```

### Registration and Access

- Register the extension structure in `PluginCallbackLoad`:
  ```c
  PhPluginRegisterObjectExtension(
      PluginInstance,
      EmProcessItemType,
      sizeof(MY_PROCESS_EXTENSION),
      MyExtensionInit,
      MyExtensionDelete
  );
  ```
- Retrieve the extension for a given process item:
  ```c
  PMY_PROCESS_EXTENSION extension = PhPluginGetObjectExtension(
      PluginInstance,
      ProcessItem,
      EmProcessItemType
  );
  ```

Sources: [plugins/UserNotes/main.c:117-129](), [SystemInformer/netprv.c:132-135]()

---

## Best Practices

1. **Reference Counting:** Always use `PhReferenceObject` and `PhDereferenceObject` for System Informer objects to avoid memory leaks.
2. **Thread Safety:** Protect plugin data structures accessed across multiple threads using `PH_QUEUED_LOCK`.
3. **DPI Awareness:** Use `PhGetWindowDpi` and related DPI scaling utilities when creating custom windows.
4. **Error Handling:** Check `NTSTATUS` return codes rigorously with `NT_SUCCESS()`.
5. **JSON Serialization:** Utilize System Informer's JSON helpers for complex hierarchical settings.

Sources: [phlib/global.c:48-55](), [phlib/settings.c:38-40](), [plugins/ToolStatus/toolbar.c:140-158]()

---

## Summary Diagrams

Title: "Plugin Architecture Mapping"
```mermaid
graph LR
    A["Natural Language Concept"] --> B["Code Entity Identifier"]
    
    subgraph PluginRegistration
        A --> C["PluginInstance Export"]
        C --> D["PhLoadPlugin() - SystemInformer/plugin.c"]
        D --> E["PluginCallbackLoad Registration"]
    end
    
    subgraph Callbacks
        E --> F["PH_CALLBACK_FUNCTION Types"]
        F --> G["GeneralCallbacks - SystemInformer/include/phplug.h"]
        G --> H["MainMenuInitializingCallback"]
        G --> I["ProcessMenuInitializingCallback"]
    end
    
    subgraph UIIntegration
        H --> J["PhPluginCreateEMenuItem()"]
        I --> K["PhPluginAddTreeNewColumn()"]
        K --> L["TreeNewMessageCallback"]
    end
```
Sources: [SystemInformer/plugin.c:59-61](), [SystemInformer/include/phplug.h:20-102]()

Title: "Plugin Data Flow Interaction"
```mermaid
sequenceDiagram
    participant Core as SystemInformer Core
    participant Plugin as Plugin DLL
    participant UI as UI Thread
    participant Settings as Settings System
    
    Core->>Plugin: "Load Plugin DLL"
    Plugin->>Core: "Export PluginInstance"
    Core->>Plugin: "Dispatch PluginCallbackLoad"
    Plugin->>Core: "Register Callbacks"
    Core->>UI: "GeneralCallbackMainMenuInitializing"
    UI->>Plugin: "Invoke Menu Initialization Callback"
    Plugin->>UI: "Add Custom Menu Items"
    Core->>Settings: "Persist Plugin Settings"
```
Sources: [SystemInformer/plugin.c:59-61](), [plugins/UserNotes/main.c:1186-1215]()

---

## References

- Plugin loading and callback dispatch: `SystemInformer/plugin.c` [59-61]()
- Plugin main instance export and callback setup: `plugins/UserNotes/main.c` [22](), [117-129](), [23-40]()
- Callback definitions and enums: `SystemInformer/include/phplug.h` [20-90]()
- UI menu addition sample: `plugins/UserNotes/main.c` [641-660]()
- Tree view integration with custom columns: `plugins/UserNotes/main.c` [34-36](), `plugins/ToolStatus/plugin.c` [93-102]()
- ToolStatus interface and integration: `plugins/include/toolstatusintf.h` [20-50](), `plugins/ToolStatus/plugin.c` [157-160]()
- Settings system usage: `phlib/settings.c` [98-110](), [235-250]()
- Reference counting and locking: `plugins/UserNotes/main.c` [47-51](), `phlib/global.c` [48-55]()
- Object extensions and process extensions: `plugins/UserNotes/main.c` [117-129]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [KSystemInformer/cid_tracking.c](KSystemInformer/cid_tracking.c)
- [KSystemInformer/dynimp.c](KSystemInformer/dynimp.c)
- [KSystemInformer/hash.c](KSystemInformer/hash.c)
- [KSystemInformer/include/kph.h](KSystemInformer/include/kph.h)
- [KSystemInformer/include/ntfill.h](KSystemInformer/include/ntfill.h)
- [KSystemInformer/main.c](KSystemInformer/main.c)
- [KSystemInformer/protection.c](KSystemInformer/protection.c)
- [KSystemInformer/util.c](KSystemInformer/util.c)
- [KSystemInformer/verify.c](KSystemInformer/verify.c)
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
- [plugins/AgentTools/AgentTools.vcxproj](plugins/AgentTools/AgentTools.vcxproj)
- [plugins/AgentTools/AgentTools.vcxproj.filters](plugins/AgentTools/AgentTools.vcxproj.filters)
- [plugins/AgentTools/CMakeLists.txt](plugins/AgentTools/CMakeLists.txt)
- [plugins/AgentTools/agenttools.h](plugins/AgentTools/agenttools.h)
- [plugins/AgentTools/main.c](plugins/AgentTools/main.c)
- [plugins/AgentTools/schema.c](plugins/AgentTools/schema.c)
- [plugins/AgentTools/toolmem.c](plugins/AgentTools/toolmem.c)
- [plugins/AgentTools/toolmod.c](plugins/AgentTools/toolmod.c)
- [plugins/AgentTools/toolnet.c](plugins/AgentTools/toolnet.c)
- [plugins/AgentTools/toolpe.c](plugins/AgentTools/toolpe.c)
- [plugins/AgentTools/toolproc.c](plugins/AgentTools/toolproc.c)
- [plugins/AgentTools/tools.c](plugins/AgentTools/tools.c)
- [plugins/AgentTools/toolstart.c](plugins/AgentTools/toolstart.c)
- [plugins/AgentTools/toolsvc.c](plugins/AgentTools/toolsvc.c)
- [plugins/AgentTools/toolsys.c](plugins/AgentTools/toolsys.c)
- [plugins/AgentTools/toolthrd.c](plugins/AgentTools/toolthrd.c)
- [plugins/AgentTools/toolwnd.c](plugins/AgentTools/toolwnd.c)

</details>



This wiki page defines codebase-specific terms, jargon, abbreviations, and domain concepts required for an onboarding engineer to navigate System Informer. Each entry includes precise code pointers to relevant files, classes, or functions.

## Core Concepts

### PHLIB
PHLIB (Process Hacker Library) is the core utility library for System Informer. It provides memory management, threading primitives, native API wrappers, GUI support, and image analysis. It forms the foundational layer utilized by both the main application and plugins.

- Memory allocation (`PhAllocate`, `PhFree`)
- Threading constructs (`PhCreateThread`, `PhQueueUserWorkItem`)
- Native Windows API abstractions for process, thread, and handle management
- GUI utilities (window positioning, DPI scaling)
- Core data structures (strings, lists, hashtables)

**References:** [phlib/basesup.c:1-193](), [phlib/native.c:1-228](), [phlib/util.c:1-228]()  
Sources: [phlib/basesup.c:1-193](), [phlib/native.c:1-228](), [phlib/util.c:1-228]()

### NT Native API
The NT Native API refers to the low-level system call interfaces (`Nt*` and `Zw*` routines) used to interact directly with the Windows kernel. These routines bypass Win32 subsystem wrappers to query system information, manage security objects, control process and thread execution, and handle environment variables.

- Lower-level alternative to standard Win32 APIs.
- Encapsulated and declared via the `phnt` header collection.
- Includes routines such as `NtQuerySecurityObject` [phlib/native.c:154-160](), `NtDelayExecution` [phnt/include/ntexapi.h:47-50](), and `NtQuerySystemEnvironmentValue` [phnt/include/ntexapi.h:70-75]().

**References:** [phnt/include/ntexapi.h:47-116](), [phnt/include/ntpsapi.h:172-196](), [phlib/native.c:137-208]()  
Sources: [phnt/include/ntexapi.h:47-116](), [phnt/include/ntpsapi.h:172-196](), [phlib/native.c:137-208]()

### KSystemInformer (KPH)
KSystemInformer is the companion kernel-mode driver (`KSystemInformer.sys`) that provides elevated system access required for advanced operations like process protection, handle stripping, kernel event tracking, and direct memory analysis.

- Implements filter port communication protocols [KSystemInformer/include/kph.h:1-155]()
- Manages process and thread context tracking
- Enforces object handle protections

**References:** [KSystemInformer/include/kph.h:1-155]()  
Sources: [KSystemInformer/include/kph.h:1-155]()

### Dynamic Data (DynData)
Dynamic Data refers to the version-agnostic kernel offset and structure system used by `KSystemInformer` to remain compatible across different builds of `ntoskrnl.exe`. 

- Defined via version offset XML databases.
- Generated into C source files during the build process.
- Activated at runtime via `KphActivateDynData`.

```mermaid
graph TD
    A["kphdyn.xml"] --> B["DynData.cs"]
    B --> C["kphdyn.c"]
    C --> D["KSystemInformer"]
    D --> E["KphActivateDynData()"]
    E --> F["ntoskrnl.exe"]
```
Sources: [KSystemInformer/include/kph.h:1-155]()

---

## Data Structures and Types

### PH_RECTANGLE
A geometry structure used across the GUI subsystem for window positioning and sizing, decoupling layouts from Win32 `RECT` edge definitions:

| Field | Type | Description |
|---|---|---|
| `Left` | `LONG` | X-coordinate of the upper-left corner [phlib/include/phutil.h:63-64]() |
| `Top` | `LONG` | Y-coordinate of the upper-left corner [phlib/include/phutil.h:65-66]() |
| `Width` | `LONG` | Width of the rectangle [phlib/include/phutil.h:71-72]() |
| `Height` | `LONG` | Height of the rectangle [phlib/include/phutil.h:73-74]() |

```mermaid
classDiagram
    class PH_INTEGER_PAIR {
        +LONG X
        +LONG Y
    }
    class PH_RECTANGLE {
        +LONG Left
        +LONG Top
        +LONG Width
        +LONG Height
    }
    class RECT {
        +LONG left
        +LONG top
        +LONG right
        +LONG bottom
    }
    PH_RECTANGLE --> PH_INTEGER_PAIR : "Position & Size"
    PH_RECTANGLE <--> RECT : "PhRectToRectangle / PhRectangleToRect"
```
**References:** [phlib/include/phutil.h:28-76](), [phlib/include/phutil.h:84-114]()  
Sources: [phlib/include/phutil.h:28-76](), [phlib/include/phutil.h:84-114]()

### SECURITY_DESCRIPTOR
A Windows security structure containing ownership, group assignment, Discretionary Access Control Lists (DACL), and System Access Control Lists (SACL). Accessed and manipulated via `PhGetObjectSecurity` and `PhSetObjectSecurity` [phlib/native.c:137-208]().

**References:** [phlib/native.c:137-208]()  
Sources: [phlib/native.c:137-208]()

### PH_TOKEN_ATTRIBUTES
Encapsulates security token state for processes and threads, tracking elevation state and user SID:

| Field | Description |
|---|---|
| `TokenHandle` | Handle to the access token [phlib/include/phnative.h:90]() |
| `Elevated` | Bitfield indicating whether the token is elevated [phlib/include/phnative.h:93]() |
| `ElevationType` | Token elevation classification [phlib/include/phnative.h:94]() |
| `TokenSid` | Pointer to the associated security identifier [phlib/include/phnative.h:98]() |

**References:** [phlib/include/phnative.h:88-99]()  
Sources: [phlib/include/phnative.h:88-99]()

---

## Functions and Macros

### PhGetObjectSecurity / PhSetObjectSecurity
Wrappers around `NtQuerySecurityObject` and `NtSetSecurityObject`. Automatically handles dynamic buffer sizing and re-allocation when querying security descriptors from kernel objects [phlib/native.c:137-208]().

**References:** [phlib/native.c:137-208]()  
Sources: [phlib/native.c:137-208]()

### PhMergeSystemAcls
Merges two system ACLs (`SACL`) by overlaying specific security information layers (such as integrity levels or trust labels) while retaining lower-priority audit entries [phlib/native.c:227-228]().

**References:** [phlib/native.c:227-228]()  
Sources: [phlib/native.c:227-228]()

### PhOpenProcessWithQueryAccess
Attempts to open a process handle using a fallback sequence starting with full query rights down to `PROCESS_QUERY_LIMITED_INFORMATION` [phlib/include/phnative.h:147-179]().

**References:** [phlib/include/phnative.h:147-179]()  
Sources: [phlib/include/phnative.h:147-179]()

### RTL Pointer Arithmetic Macros
Type-safe macro implementations for pointer offset calculations and alignment tests provided in `ntrtl.h`:
- `RTL_PTR_ADD` [phnt/include/ntrtl.h:89-91]()
- `RTL_PTR_SUBTRACT` [phnt/include/ntrtl.h:102-104]()
- `RTL_IS_POWER_OF_TWO` [phnt/include/ntrtl.h:131]()

**References:** [phnt/include/ntrtl.h:68-132]()  
Sources: [phnt/include/ntrtl.h:68-132]()

---

## Abbreviations and Jargon

| Abbreviation | Meaning |
|---|---|
| `ACE` | Access Control Entry |
| `DACL` | Discretionary Access Control List |
| `SACL` | System Access Control List |
| `PID` | Process Identifier [phlib/include/phnative.h:19-27]() |
| `TID` | Thread Identifier |
| `TEB` | Thread Environment Block [phnt/include/ntexapi.h:10]() |
| `PEB` | Process Environment Block |
| `ETW` | Event Tracing for Windows |
| `WFP` | Windows Filtering Platform |
| `IRQL` | Interrupt Request Level [KSystemInformer/include/kph.h:38-63]() |

Sources: [phlib/include/phnative.h:19-27](), [phnt/include/ntexapi.h:10](), [KSystemInformer/include/kph.h:38-63]()

---

## Bridging Natural Language to Code Entities

```mermaid
graph TD
    subgraph NaturalLanguage["Concept Space"]
        A["Process Query Utility"]
        B["Security Descriptor Query"]
        C["Thread Creation"]
    end

    subgraph CodeSpace["Code Entity Space"]
        D["PhOpenProcessWithQueryAccess() [phlib/include/phnative.h]"]
        E["PhGetObjectSecurity() [phlib/native.c]"]
        F["PhCreateUserThread() [phlib/include/phbasesup.h]"]
    end

    A --> D
    B --> E
    C --> F
```
Sources: [phlib/include/phnative.h:147-179](), [phlib/native.c:137-187](), [phlib/include/phbasesup.h:50-62]()

```mermaid
graph LR
    subgraph AgentTools["AgentTools Plugin Domain"]
        X1["AtActionGetProcess [plugins/AgentTools/schema.c]"] --> X2["AtActionGetProcessTokens [plugins/AgentTools/schema.c]"]
        X2 --> X3["PhOpenProcess() [phlib/include/phnative.h]"]
    end
```
Sources: [plugins/AgentTools/schema.c:26-28](), [plugins/AgentTools/schema.c:66-68](), [phlib/include/phnative.h:122-126]()