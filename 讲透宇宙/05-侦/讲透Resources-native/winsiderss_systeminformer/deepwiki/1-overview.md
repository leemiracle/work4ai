<!-- source: DeepWiki mcp.deepwiki.com · repo winsiderss/systeminformer · page 1 Overview · fetched 2026-11-16 -->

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

