<!-- source: DeepWiki mcp.deepwiki.com · repo winsiderss/systeminformer · page 3 Core Library (phlib) · fetched 2026-11-16 -->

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

