<!-- source: DeepWiki mcp.deepwiki.com · repo tklengyel/drakvuf · page 1 Overview · fetched 2026-11-16 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitmodules](.gitmodules)
- [configure.ac](configure.ac)
- [src/libdrakvuf/drakvuf.c](src/libdrakvuf/drakvuf.c)
- [src/libdrakvuf/private.h](src/libdrakvuf/private.h)
- [src/libdrakvuf/vmi.c](src/libdrakvuf/vmi.c)
- [src/libdrakvuf/vmi.h](src/libdrakvuf/vmi.h)
- [src/main.cpp](src/main.cpp)
- [src/plugins/Makefile.am](src/plugins/Makefile.am)
- [src/plugins/plugins.cpp](src/plugins/plugins.cpp)
- [src/plugins/plugins.h](src/plugins/plugins.h)

</details>



DRAKVUF is a dynamic malware analysis system based on virtual machine introspection (VMI). It provides a framework for analyzing the behavior of guest virtual machines without requiring agents inside the VM, ensuring that the analysis remains transparent to the potentially malicious code being examined.

This page introduces the high-level architecture and core concepts of DRAKVUF. For more detailed information about specific components, please refer to the respective sections in this wiki.

## What is DRAKVUF?

DRAKVUF is a virtualization-based agentless black-box binary analysis system that enables in-depth execution tracing of arbitrary binaries (including operating systems). It operates by leveraging hardware virtualization extensions to perform out-of-guest monitoring, making it completely transparent to the guest system being analyzed.

Key features include:
- **Agentless monitoring**: No software needs to be installed inside the monitored virtual machine
- **Transparency**: Uses hardware virtualization to remain hidden from the analyzed code
- **Extensibility**: Plugin-based architecture for customized analysis and monitoring
- **OS support**: Works with Windows and Linux guest virtual machines
- **Rich analysis capabilities**: Monitors system calls, API calls, file operations, network activity, and more

Sources: [src/main.cpp:105-130](). [configure.ac:105-110]()

## System Architecture

DRAKVUF consists of several interconnected components working together to provide a comprehensive analysis platform.

```mermaid
flowchart TD
    subgraph "Host System"
        drakvuf["DRAKVUF Analysis Engine"]
        libdrakvuf["libdrakvuf (Core Library)"]
        plugins["Plugin System"]
        libvmi["LibVMI (Memory Introspection)"]
        xen["Xen Hypervisor"]
    end
    
    subgraph "Guest VM"
        os["Guest OS (Windows/Linux)"]
        processes["Processes"]
        kernel["Kernel"]
        memory["System Memory"]
    end
    
    drakvuf --> libdrakvuf
    drakvuf --> plugins
    libdrakvuf --> libvmi
    libdrakvuf --> xen
    libvmi --> xen
    xen --> os
    os --> processes
    os --> kernel
    os --> memory
    
    plugins --> libdrakvuf
```

At a high level, DRAKVUF uses the Xen hypervisor and the LibVMI library to introspect into a running virtual machine. The system consists of these major components:

1. **DRAKVUF Core (drakvuf_c)**: The main program orchestrating the analysis
2. **libdrakvuf**: Core library providing VMI and OS-specific operations
3. **Plugin System**: Extensible architecture for various analysis modules
4. **LibVMI**: Library for virtual machine memory introspection
5. **Xen Interface**: Communications with the Xen hypervisor

Sources: [src/main.cpp:414-467](). [src/libdrakvuf/drakvuf.c:169-280]()

## Core Components

### libdrakvuf

The central library providing VMI and OS abstraction capabilities. It handles low-level operations for accessing and interpreting memory within the guest VM.

Key responsibilities:
- Initialize and manage VMI connections
- Set up and manage traps for events
- Handle OS-specific memory layouts and structures
- Process events from the guest VM

Sources: [src/libdrakvuf/drakvuf.c:186-267](). [src/libdrakvuf/private.h:169-305]()

### Trap System

DRAKVUF uses a comprehensive trap system to monitor various events within the guest VM. These traps are the foundation of the analysis capabilities.

```mermaid
flowchart TD
    subgraph "Trap Types"
        bp["Breakpoint Traps"]
        mem["Memory Access Traps"]
        reg["Register Traps"]
        cr3["CR3/Context Traps"]
        cpuid["CPUID Traps"]
        debug["Debug Exception Traps"]
    end
    
    subgraph "Event Handling"
        event["Event Processing"]
        callback["Callback Execution"]
        analysis["Analysis Logic"]
    end
    
    subgraph "Memory Management"
        altp2m["ALTP2M Views"]
        shadow["Shadow Page Copies"]
        remapped["Remapped GFNs"]
    end
    
    trap["Trap Registration"] --> bp & mem & reg & cr3 & cpuid & debug
    bp & mem & reg & cr3 & cpuid & debug --> event
    event --> callback
    callback --> analysis
    mem --> altp2m
    altp2m --> shadow
    shadow --> remapped
```

Types of traps:
- **Breakpoint traps**: Intercept execution at specific addresses
- **Memory access traps**: Monitor read/write/execute access to memory
- **Register traps**: Monitor changes to CPU registers
- **CR3 traps**: Track context (process) switches
- **Debug and CPUID traps**: Monitor specific CPU events

Sources: [src/libdrakvuf/vmi.c:334-534](). [src/libdrakvuf/vmi.h:127-150]()

### Plugin System

DRAKVUF employs a modular plugin architecture to extend its functionality. Each plugin focuses on a specific aspect of analysis.

```mermaid
flowchart TD
    subgraph "Plugin Framework"
        base["Plugin Base Class"]
        registry["Plugin Registry"]
        options["Plugin Options"]
        output["Output Formatting"]
    end
    
    subgraph "Core Plugins"
        syscalls["syscalls"]
        filetracer["filetracer/filedelete"]
        procmon["procmon"]
        memdump["memdump"]
        socketmon["socketmon"]
        apimon["apimon"]
    end
    
    subgraph "Specialized Plugins"
        objmon["objmon"]
        exmon["exmon"]
        poolmon["poolmon"]
        regmon["regmon"]
        others["... and more"]
    end
    
    base --> syscalls & filetracer & procmon & memdump & socketmon & apimon
    base --> objmon & exmon & poolmon & regmon & others
    registry --> base
    options --> syscalls & filetracer & procmon & memdump
    plugins["Plugin System"] --> registry
    plugins --> output
```

Key plugins include:
- **syscalls**: Monitors system calls in the guest OS
- **filetracer/filedelete**: Tracks file operations and extracts deleted files
- **procmon**: Monitors process creation and termination
- **socketmon**: Monitors network activity
- **apimon**: Tracks API calls in user-mode applications
- **memdump**: Extracts memory based on various triggers

Sources: [src/plugins/plugins.h:216-263](). [src/plugins/plugins.cpp:152-463](). [src/plugins/Makefile.am:105-423]()

## Operating System Support

DRAKVUF supports both Windows and Linux guest operating systems through an OS abstraction layer. This layer provides a consistent interface for working with different OS kernels and structures.

```mermaid
flowchart TD
    subgraph "OS Abstraction Layer"
        osi["OS Interface"]
        profiles["OS Profiles (JSON)"]
        offsets["Structure Offsets"]
    end
    
    subgraph "Windows Support"
        win_kernel["Windows Kernel Structures"]
        win_processes["Process Management"]
        win_modules["Module Information"]
    end
    
    subgraph "Linux Support"
        linux_kernel["Linux Kernel Structures"]
        linux_processes["Process Management"]
        linux_modules["Module Information"]
    end
    
    osi --> win_kernel
    osi --> linux_kernel
    profiles --> offsets
    offsets --> win_kernel
    offsets --> linux_kernel
    win_kernel --> win_processes
    win_kernel --> win_modules
    linux_kernel --> linux_processes
    linux_kernel --> linux_modules
```

The OS abstraction allows DRAKVUF to:
- Access process information regardless of OS
- Find and interpret kernel structures
- Handle OS-specific memory layout and organization
- Work with different versions of Windows and Linux

Sources: [src/libdrakvuf/drakvuf.c:269-322](). [src/libdrakvuf/private.h:181-184]()

## Execution Flow

The typical execution flow of DRAKVUF involves initialization, trap setup, event processing, and eventual cleanup.

```mermaid
sequenceDiagram
    participant User as User
    participant Main as main() Entry Point
    participant Drakvuf as drakvuf_c
    participant LibDrakvuf as libdrakvuf
    participant VMI as LibVMI
    participant Plugins as Plugin System
    participant Xen as Xen Hypervisor
    participant VM as Guest VM
    
    User->>Main: Command Line Arguments
    Main->>Drakvuf: Initialize drakvuf_c
    Drakvuf->>LibDrakvuf: drakvuf_init()
    LibDrakvuf->>Xen: Initialize Xen interface
    LibDrakvuf->>VMI: Initialize VMI
    LibDrakvuf->>LibDrakvuf: Initialize OS handlers
    LibDrakvuf-->>Drakvuf: Return drakvuf_t
    
    Main->>Drakvuf: Start plugins
    Drakvuf->>Plugins: Initialize selected plugins
    Plugins->>LibDrakvuf: Register traps
    
    loop Analysis Duration
        VM->>Xen: VM Events
        Xen->>VMI: Forward Events
        VMI->>LibDrakvuf: Process Events
        LibDrakvuf->>Plugins: Execute Callbacks
        Plugins-->>User: Output Analysis Results
    end
    
    User->>Main: Terminate (Ctrl+C or timeout)
    Main->>Drakvuf: Cleanup
    Drakvuf->>Plugins: Stop plugins
    Drakvuf->>LibDrakvuf: Close
    LibDrakvuf->>Xen: Resume VM (optional)
```

The operation begins with the user specifying a guest domain and options, followed by initialization of the core components, plugin activation, event monitoring, and finally cleanup when the analysis is complete.

Sources: [src/main.cpp:414-513](). [src/libdrakvuf/drakvuf.c:123-184]()

## Memory Introspection Mechanisms

DRAKVUF uses several advanced memory introspection mechanisms to monitor and analyze guest VM behavior:

1. **ALTP2M (Alternate P2M Tables)**: Allows for efficient memory access monitoring
2. **Shadow Copies**: Creates copies of memory pages for safe access and modification
3. **Breakpoints**: Inserts breakpoints at specific memory locations
4. **Page Fault Injection**: Creates controlled page faults to trigger events

These mechanisms enable DRAKVUF to monitor memory access and execution in a way that remains transparent to the guest VM, making it difficult for malware to detect that it's being analyzed.

Sources: [src/libdrakvuf/vmi.c:271-280](). [src/libdrakvuf/vmi.c:391-405]()

## Command Line Interface

DRAKVUF is primarily a command-line tool with a rich set of options for configuring the analysis environment and enabling specific plugins.

Key options include:
- VM selection and configuration
- Plugin selection and configuration
- Output format selection
- Analysis duration and timeouts
- Process injection capabilities

Example of basic usage:
```
drakvuf -r windows.json -d win10vm -a syscalls -a filetracer -t 60 -o json
```

This would analyze the VM named "win10vm" using Windows profile "windows.json", enabling the syscalls and filetracer plugins, running for 60 seconds, and outputting results in JSON format.

Sources: [src/main.cpp:181-413](). [src/main.cpp:414-467]()

## Conclusion

DRAKVUF provides a powerful framework for dynamic analysis of virtualized systems. Its architecture enables transparent monitoring of guest VM behavior, making it an effective tool for malware analysis, intrusion detection, and security research.

The combination of VMI capabilities, extensible plugin architecture, and OS abstraction layer makes DRAKVUF a versatile platform that can be adapted for various security analysis tasks.

For more detailed information about specific components and capabilities, please refer to the other sections of this wiki.

---

