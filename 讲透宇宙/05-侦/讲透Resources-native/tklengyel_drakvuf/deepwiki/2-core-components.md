<!-- source: DeepWiki mcp.deepwiki.com · repo tklengyel/drakvuf · page 2 Core Components · fetched 2026-11-16 -->

# Core Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [src/Makefile.am](src/Makefile.am)
- [src/exitcodes.h](src/exitcodes.h)
- [src/libdrakvuf/Makefile.am](src/libdrakvuf/Makefile.am)
- [src/libdrakvuf/drakvuf.c](src/libdrakvuf/drakvuf.c)
- [src/libdrakvuf/libdrakvuf.h](src/libdrakvuf/libdrakvuf.h)
- [src/libdrakvuf/os.c](src/libdrakvuf/os.c)
- [src/libdrakvuf/os.h](src/libdrakvuf/os.h)
- [src/libdrakvuf/private.h](src/libdrakvuf/private.h)
- [src/libdrakvuf/vmi.c](src/libdrakvuf/vmi.c)
- [src/libdrakvuf/vmi.h](src/libdrakvuf/vmi.h)
- [src/libdrakvuf/win-offsets-map.h](src/libdrakvuf/win-offsets-map.h)
- [src/libdrakvuf/win-offsets.h](src/libdrakvuf/win-offsets.h)
- [src/libdrakvuf/win-processes.c](src/libdrakvuf/win-processes.c)
- [src/libdrakvuf/win.c](src/libdrakvuf/win.c)
- [src/libdrakvuf/win.h](src/libdrakvuf/win.h)
- [src/plugins/plugin_utils_check.cpp](src/plugins/plugin_utils_check.cpp)
- [src/xen_helper/Makefile.am](src/xen_helper/Makefile.am)
- [src/xen_helper/private.h](src/xen_helper/private.h)
- [src/xen_helper/xen_helper.c](src/xen_helper/xen_helper.c)
- [src/xen_helper/xen_helper.h](src/xen_helper/xen_helper.h)

</details>



This document provides an overview of the core subsystems that make up DRAKVUF, focusing on the foundational libraries and components that enable virtual machine introspection and monitoring. It covers the internal architecture without delving deeply into plugins (covered in [Plugin System](#4)) or injection mechanisms (covered in [Injection System](#3)).

## Overview of DRAKVUF Architecture

DRAKVUF is built upon several key components that work together to enable dynamic analysis of guest virtual machines through virtual machine introspection (VMI). The core architecture follows a layered approach where each component has a specific responsibility.

### Core Components Architecture

```mermaid
graph TD
    subgraph "Core Components"
        LD[libdrakvuf]
        XH[xen_helper]
        VMI[LibVMI]
        OS[OS Abstraction Layer]
        TRAP[Trap System]
    end

    subgraph "External Interfaces"
        XEN[Xen Hypervisor]
        GUEST[Guest VM]
    end

    subgraph "Upper Layers"
        PLUGINS[Plugin System]
        INJ[Injection Mechanisms]
    end

    LD --> VMI
    LD --> XH
    LD --> OS
    LD --> TRAP
    XH --> XEN
    VMI --> XEN
    XEN --> GUEST
    PLUGINS --> LD
    INJ --> LD
```

Sources:
- [src/libdrakvuf/libdrakvuf.h:154-190]()
- [src/Makefile.am:129-142]()
- [src/libdrakvuf/private.h:169-193]()

## libdrakvuf - Core Library

The libdrakvuf library serves as the central orchestration component of DRAKVUF. It provides the API for interacting with virtual machines, setting traps, and accessing VM memory and state. The library abstracts the underlying VMI and hypervisor operations, providing a unified interface for plugins and other components.

### Library Structure

```mermaid
classDiagram
    class drakvuf_t {
        +vmi_instance_t vmi
        +xen_interface_t* xen
        +os_interface_t osi
        +GSList* breakpoint_lookup_trap
        +GHashTable* memaccess_lookup_gfn
        +vmi_event_t events[]
        +uint16_t altp2m_idx
    }
    
    class os_interface {
        +get_process_name()
        +get_current_process()
        +find_process()
        +get_current_thread()
        +enumerate_processes()
    }
    
    class drakvuf_trap_t {
        +trap_type_t type
        +callback function
        +data pointer
    }
    
    drakvuf_t --> os_interface
    drakvuf_t *-- drakvuf_trap_t
```

The `drakvuf_t` struct (defined in [src/libdrakvuf/private.h]()) is the main context object that contains:

- Pointers to VMI and Xen interfaces
- OS-specific function tables
- Hash tables for trap management
- Event handlers for different VMI events
- ALTP2M view information
- Process tracking information

Key functions:
- `drakvuf_init()`: Initialize the drakvuf library and setup VMI
- `drakvuf_close()`: Clean up resources
- `drakvuf_add_trap()`: Register a trap (breakpoint, memory access monitor, etc.)
- `drakvuf_loop()`: Main event loop that processes VMI events

Sources:
- [src/libdrakvuf/private.h:169-280]()
- [src/libdrakvuf/libdrakvuf.h:219-310]()
- [src/libdrakvuf/drakvuf.c:117-267]()

## VMI Interface

DRAKVUF uses the LibVMI library to perform Virtual Machine Introspection. This library provides functions to read memory from the guest VM, set memory hooks, and receive callbacks on various events like memory accesses, CR3 register changes, and more.

### Memory Access and Introspection

```mermaid
sequenceDiagram
    participant Plugin as "Plugin"
    participant Drakvuf as "libdrakvuf"
    participant VMI as "LibVMI"
    participant Xen as "Xen Hypervisor"
    participant VM as "Guest VM"
    
    Plugin->>Drakvuf: Request trap registration
    Drakvuf->>VMI: vmi_set_mem_event()
    VMI->>Xen: Configure EPT/ALTP2M
    
    VM->>Xen: Memory access triggers trap
    Xen->>VMI: Event callback
    VMI->>Drakvuf: Process VMI event
    Drakvuf->>Plugin: Execute plugin callback
```

The VMI component is responsible for:
1. Setting up memory access events
2. Receiving notifications for memory access, register changes, and breakpoints
3. Reading and writing VM memory
4. Translating between physical and virtual addresses
5. Managing ALTP2M views for memory monitoring

The VMI interface is primarily accessed through the `drakvuf->vmi` field, which is a `vmi_instance_t` handle provided by LibVMI.

Sources:
- [src/libdrakvuf/vmi.c:127-148]()
- [src/libdrakvuf/vmi.c:371-405]()
- [src/libdrakvuf/vmi.h:35-56]()

## Trap System

The trap system is a core mechanism in DRAKVUF that allows for intercepting and responding to various events in the guest VM. There are several types of traps:

```mermaid
graph TD
    subgraph "Trap Types"
        BP["Breakpoint Traps"]
        MEM["Memory Access Traps"]
        REG["Register Traps"]
        CR3["CR3/Context Traps"]
        DBG["Debug Exception Traps"]
        CPUID["CPUID Traps"]
        IO["I/O Traps"]
    end

    subgraph "Trap Management"
        ADD["drakvuf_add_trap()"]
        REMOVE["drakvuf_remove_trap()"]
        INJECT["inject_trap_pa()"]
        LOOKUP["Trap Lookup Tables"]
    end

    BP --> ADD
    MEM --> ADD
    REG --> ADD
    CR3 --> ADD
    DBG --> ADD
    CPUID --> ADD
    IO --> ADD
    
    ADD --> INJECT
    ADD --> LOOKUP
    REMOVE --> LOOKUP
```

The trap system features:

1. **Breakpoint traps**: Inject INT3 instruction at specific memory locations
2. **Memory access traps**: Monitor read/write/execute access to memory pages
3. **Register traps**: Intercept changes to specific registers (CR3, CR4, MSR)
4. **Debug exception traps**: Hook debug exception events
5. **Context-sensitive trapping**: Enable/disable traps based on the running process

Each trap includes a callback function that is executed when the trap is triggered, allowing plugins to perform custom actions in response to events.

Sources:
- [src/libdrakvuf/libdrakvuf.h:182-192]()
- [src/libdrakvuf/libdrakvuf.h:246-310]()
- [src/libdrakvuf/drakvuf.c:334-582]()
- [src/libdrakvuf/vmi.c:633-797]()

## OS Abstraction Layer

DRAKVUF includes an OS abstraction layer that normalizes access to different guest operating systems (Windows and Linux). This layer provides a consistent API for accessing OS-specific information regardless of the underlying OS.

### OS Interface Structure

```mermaid
graph TD
    subgraph "OS Interface"
        OSI["os_interface_t"]
        WIN["Windows Implementation"]
        LINUX["Linux Implementation"]
    end
    
    subgraph "Common Functions"
        PROC["Process Functions"]
        THREAD["Thread Functions"]
        MEM["Memory Functions"]
        MOD["Module Functions"]
    end
    
    OSI --> WIN
    OSI --> LINUX
    WIN --> PROC
    WIN --> THREAD
    WIN --> MEM
    WIN --> MOD
    LINUX --> PROC
    LINUX --> THREAD
    LINUX --> MEM
    LINUX --> MOD
```

The OS abstraction layer provides functions for:

1. **Process information**: Getting process names, IDs, and enumerating processes
2. **Thread information**: Getting current thread, thread stacks, and thread context
3. **Memory layout**: Accessing memory maps, module lists, and symbols
4. **OS-specific structures**: Understanding OS kernel structures and user-mode layouts

The `os_interface_t` structure (defined in [src/libdrakvuf/os.h]()) contains function pointers for all these operations, which are implemented differently for each supported OS.

Sources:
- [src/libdrakvuf/os.h:110-249]()
- [src/libdrakvuf/os.c:116-332]()
- [src/libdrakvuf/win.h:113-141]()
- [src/libdrakvuf/win-processes.c:152-308]()
- [src/libdrakvuf/win.c:125-208]()

## Xen Hypervisor Interface

DRAKVUF uses the Xen hypervisor as its virtualization backend. The `xen_helper` module provides functions to interact with Xen, control VM execution, and access VM memory.

### Xen Interaction

```mermaid
graph TD
    subgraph "xen_helper"
        INIT["xen_init_interface()"]
        FREE["xen_free_interface()"]
        PAUSE["xen_pause()"]
        RESUME["xen_resume()"]
        MEM["xen_access_memory()"]
        ALTP2M["xen_altp2m_functions"]
    end
    
    subgraph "Drakvuf Core"
        LD["libdrakvuf"]
        EVENTS["Event Handling"]
    end
    
    LD --> INIT
    LD --> PAUSE
    LD --> RESUME
    LD --> MEM
    LD --> ALTP2M
    EVENTS --> MEM
```

The Xen interface provides several key capabilities:

1. **VM control**: Pausing, resuming, and getting information about VMs
2. **Memory access**: Reading and writing VM physical memory
3. **ALTP2M support**: Creating and managing alternate memory views for stealthy monitoring
4. **Event channel**: Receiving notifications from Xen about VM events
5. **Domain management**: Getting information about Xen domains (VMs)

This interface is abstracted by the `xen_interface_t` type, which contains the necessary state for interacting with Xen.

Sources:
- [src/xen_helper/xen_helper.h:115-148]()
- [src/xen_helper/xen_helper.c]()
- [src/libdrakvuf/drakvuf.c:229-242]()

## Memory Management and ALTP2M

DRAKVUF relies heavily on the ALTP2M (Alternate p2m) feature of the Xen hypervisor to implement stealthy breakpoints and memory access monitoring.

### ALTP2M Views

```mermaid
graph TD
    subgraph "ALTP2M Views"
        VIEW0["View 0 (Original)"]
        VIEW1["View 1 (Monitoring)"]
        VIEWRX["View RX (Read/Execute)"]
    end
    
    subgraph "Memory Access"
        NORMAL["Normal Memory Access"]
        BREAK["Breakpoint Injection"]
        SHADOW["Shadow Page Copies"]
    end
    
    VIEW0 --> NORMAL
    VIEW1 --> BREAK
    VIEW1 --> SHADOW
    VIEWRX --> NORMAL
    
    subgraph "Switching Logic"
        EVENT["VM Event"]
        SINGLESTEP["Single-Step"]
        PROCESS["Process-Based"]
    end
    
    EVENT --> SINGLESTEP
    SINGLESTEP --> VIEW0
    SINGLESTEP --> VIEW1
    PROCESS --> VIEWRX
```

DRAKVUF uses multiple ALTP2M views to implement different monitoring capabilities:

1. **View 0**: Original/default view with unmodified memory
2. **View 1 (altp2m_idx)**: Modified view containing breakpoints and monitored pages
3. **View RX (altp2m_idrx)**: Used for process-based monitoring, active when irrelevant processes are running

Key features of the ALTP2M implementation include:

- **Shadow copies**: Creating copies of pages to inject breakpoints without modifying the original
- **On-demand view switching**: Changing between views based on events or process context
- **Single-stepping**: Using VM single-stepping to temporarily switch views and restore execution
- **Context-based interception**: Enabling/disabling monitoring based on the current process

The ALTP2M system provides a stealthy way to monitor memory without permanently modifying the guest VM's memory, making it harder for malware to detect the monitoring.

Sources:
- [src/libdrakvuf/private.h:183-187]()
- [src/libdrakvuf/vmi.c:204-281]()
- [src/libdrakvuf/vmi.c:431-486]()

## Event Loop and Signal Handling

At the core of DRAKVUF is an event loop that processes events from the Xen hypervisor and dispatches them to the appropriate handlers. This event loop is managed by the `drakvuf_loop()` function.

```mermaid
graph TD
    subgraph "Event Loop"
        LOOP["drakvuf_loop()"]
        POLL["poll() on event FDs"]
        PROCESS["Process Events"]
        SIGNAL["Check for Interrupts"]
    end
    
    subgraph "Event Sources"
        XEN_FD["Xen Event Channel"]
        USER_FD["User-Added Event FDs"]
    end
    
    subgraph "Signal Codes"
        ERROR["SIGDRAKVUFERROR"]
        TIMEOUT["SIGDRAKVUFTIMEOUT"]
        CRASH["SIGDRAKVUFCRASH"]
        PANIC["SIGDRAKVUFKERNELPANIC"]
    end
    
    XEN_FD --> POLL
    USER_FD --> POLL
    POLL --> PROCESS
    PROCESS --> SIGNAL
    SIGNAL --> LOOP
    ERROR --> SIGNAL
    TIMEOUT --> SIGNAL
    CRASH --> SIGNAL
    PANIC --> SIGNAL
```

The event loop handles:

1. **Xen events**: Memory accesses, breakpoints, register changes, and other VM events
2. **User-added events**: Custom file descriptors for integration with other event sources
3. **Signal handling**: Gracefully handling error conditions and timeouts
4. **Event dispatching**: Routing events to the appropriate trap handlers

DRAKVUF defines several custom signal codes to handle different error conditions:

- `SIGDRAKVUFERROR`: General error condition
- `SIGDRAKVUFTIMEOUT`: Timeout occurred
- `SIGDRAKVUFCRASH`: VM crash detected
- `SIGDRAKVUFKERNELPANIC`: Kernel panic detected
- `SIGDRAKVUFPOWEROFF`: VM power off or reboot detected

Sources:
- [src/libdrakvuf/libdrakvuf.h:156-161]()
- [src/exitcodes.h:42-62]()
- [src/libdrakvuf/drakvuf.c:324-332]()

## Summary

DRAKVUF's core components form a layered architecture that enables dynamic analysis of virtual machines:

1. **libdrakvuf**: The central library providing the main API
2. **VMI Interface**: Accessing and monitoring VM memory through LibVMI
3. **Trap System**: Setting and handling different types of monitoring traps
4. **OS Abstraction Layer**: Providing consistent access to OS-specific features
5. **Xen Interface**: Interacting with the Xen hypervisor
6. **ALTP2M Mechanism**: Implementing stealthy monitoring through alternate memory views
7. **Event Loop**: Coordinating events and dispatching them to handlers

These components work together to provide the foundation for DRAKVUF's advanced malware analysis capabilities, while maintaining a stealthy monitoring approach that is difficult for malware to detect.

---

