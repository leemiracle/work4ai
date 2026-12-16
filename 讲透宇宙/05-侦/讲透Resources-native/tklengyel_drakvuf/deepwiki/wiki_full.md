# Page: Overview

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

# Page: Architecture

# Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [configure.ac](configure.ac)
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
- [src/main.cpp](src/main.cpp)
- [src/plugins/Makefile.am](src/plugins/Makefile.am)
- [src/plugins/plugin_utils_check.cpp](src/plugins/plugin_utils_check.cpp)
- [src/plugins/plugins.cpp](src/plugins/plugins.cpp)
- [src/plugins/plugins.h](src/plugins/plugins.h)
- [src/xen_helper/Makefile.am](src/xen_helper/Makefile.am)
- [src/xen_helper/private.h](src/xen_helper/private.h)
- [src/xen_helper/xen_helper.c](src/xen_helper/xen_helper.c)
- [src/xen_helper/xen_helper.h](src/xen_helper/xen_helper.h)

</details>



This page provides a detailed explanation of DRAKVUF's core architecture, including its main components, their interactions, and the internal mechanisms that enable stealthy dynamic malware analysis through virtual machine introspection (VMI). For information about individual plugins, see [Plugin System](#4), and for details on injection capabilities, see [Injection System](#3).

## Overview

DRAKVUF is a binary analysis system that operates on virtual machines without requiring in-guest agents. It leverages hardware virtualization extensions through the Xen hypervisor to gain access to the VM's physical memory and CPU state. This approach allows for stealthy malware analysis as there are no detectable components inside the guest VM.

```mermaid
graph TD
    subgraph "Key Components"
        User["User/Command Line"] --> Main["main.cpp<br/>Program Entry Point"]
        Main --> Drakvuf["drakvuf_c<br/>Core Orchestration"]
        Drakvuf --> LibDrakvuf["libdrakvuf<br/>VMI and OS Operations"]
        Drakvuf --> Plugins["Plugin System<br/>Analysis Modules"]
        LibDrakvuf --> VMI["LibVMI<br/>Memory Introspection"]
        LibDrakvuf --> XenHelper["xen_helper<br/>Hypervisor Interface"]
        LibDrakvuf --> Injection["libinjector<br/>Process Injection"]
        LibDrakvuf --> UserHooks["libusermode<br/>User-Mode Hooking"]
        VMI --> Xen["Xen Hypervisor"]
        XenHelper --> Xen
        Xen --> GuestVM["Guest VM"]
    end
```

Sources: 
- [src/main.cpp:105-142](src/main.cpp:105-142)
- [src/libdrakvuf/drakvuf.c:105-267](src/libdrakvuf/drakvuf.c:105-267)
- [src/libdrakvuf/private.h:105-135](src/libdrakvuf/private.h:105-135)

## Core Components

### libdrakvuf

The central library (`libdrakvuf`) provides the core functionality for VM introspection, trap management, and OS-specific operations. It creates an abstraction layer that exposes a consistent API regardless of the guest OS (Windows or Linux).

```mermaid
graph TD
    subgraph "libdrakvuf Internals"
        drakvuf["drakvuf_t Structure"] --> vmi["VMI Interface"]
        drakvuf --> xen["Xen Interface"]
        drakvuf --> traps["Trap Management"]
        drakvuf --> os["OS Abstraction Layer"]
        drakvuf --> eventmgmt["Event Management"]
        
        traps --> memtraps["Memory Traps"]
        traps --> bptraps["Breakpoint Traps"]
        traps --> regtraps["Register Traps"]
        
        os --> winimpl["Windows Implementation"]
        os --> linuximpl["Linux Implementation"]
    end
```

Sources:
- [src/libdrakvuf/libdrakvuf.h:155-632](src/libdrakvuf/libdrakvuf.h:155-632)
- [src/libdrakvuf/private.h:105-300](src/libdrakvuf/private.h:105-300)
- [src/libdrakvuf/os.c:1-100](src/libdrakvuf/os.c:1-100)

### Virtual Machine Introspection (VMI)

DRAKVUF uses LibVMI to introspect into virtual machine memory. The VMI component enables:

1. Reading and writing guest physical memory
2. Translating between virtual and physical addresses
3. Setting memory access traps
4. Monitoring CPU registers and events

```mermaid
flowchart TD
    subgraph "VMI Architecture"
        VMI["LibVMI"] --> MemAccess["Memory Access API"]
        VMI --> Events["Event Handling"]
        VMI --> ALTP2M["ALTP2M Views"]
        VMI --> PageTables["Page Table Navigation"]
        
        MemAccess --> PhysMem["Physical Memory Access"]
        MemAccess --> VirtMem["Virtual Memory Access"]
        
        Events --> MemEvents["Memory Events"]
        Events --> RegEvents["Register Events"]
        Events --> InterruptEvents["Interrupt Events"]
        
        ALTP2M --> View0["View 0 (Original)"]
        ALTP2M --> ViewN["View N (Shadow Pages)"]
    end
```

Sources:
- [src/libdrakvuf/vmi.c:105-370](src/libdrakvuf/vmi.c:105-370)
- [src/libdrakvuf/vmi.h:1-100](src/libdrakvuf/vmi.h:1-100)

### Trap System

The trap system is central to DRAKVUF's operation, allowing it to monitor and respond to various events in the guest VM:

```mermaid
graph LR
    subgraph "Trap System"
        TrapTypes["Trap Types"] --> BP["Breakpoint"]
        TrapTypes --> MA["Memory Access"]
        TrapTypes --> REG["Register"]
        TrapTypes --> DBG["Debug"]
        TrapTypes --> CPUID["CPUID"]
        TrapTypes --> IO["I/O"]
        
        BP --> BPHandler["Breakpoint Handler"]
        MA --> MAHandler["Memory Access Handler"]
        REG --> REGHandler["Register Handler"]
        
        BP -.-> INT3["INT3 Instruction"]
        MA -.-> EPT["Extended Page Tables"]
        REG -.-> MSR["Model Specific Registers"]
    end
```

Sources:
- [src/libdrakvuf/libdrakvuf.h:162-310](src/libdrakvuf/libdrakvuf.h:162-310)
- [src/libdrakvuf/vmi.c:160-380](src/libdrakvuf/vmi.c:160-380)

## ALTP2M-based Monitoring

DRAKVUF uses Xen's ALTP2M (Alternate P2M) feature to create shadow copies of pages and monitor memory accesses. This approach allows for stealthy monitoring without modifying the guest's memory.

```mermaid
graph TB
    subgraph "ALTP2M Mechanism"
        GuestMem["Guest Physical Memory"] 
        View0["View 0 (Original GFN)"]
        ViewX["View X (Default View)"]
        ViewRX["View RX (Exception View)"]
        ShadowPages["Shadow Pages"]
        
        GuestMem --> |"mapped in"| View0
        View0 --> |"copied to"| ShadowPages
        ShadowPages --> |"remapped in"| ViewX
        
        Event["Memory Access"] --> |"triggers switch to"| View0
        Handler["Event Handler"] --> |"switches back to"| ViewX
    end
```

Sources:
- [src/libdrakvuf/vmi.c:270-404](src/libdrakvuf/vmi.c:270-404)
- [src/libdrakvuf/private.h:200-250](src/libdrakvuf/private.h:200-250)

## OS Abstraction Layer

DRAKVUF provides abstractions for OS-specific operations, supporting both Windows and Linux guests:

```mermaid
graph TD
    subgraph "OS Abstraction"
        OSInterface["OS Interface"] --> Win["Windows Implementation"]
        OSInterface --> Linux["Linux Implementation"]
        
        Win --> WinProc["Windows Process Operations"]
        Win --> WinMod["Windows Module Operations"]
        Win --> WinSym["Windows Symbol Resolution"]
        
        Linux --> LinuxProc["Linux Process Operations"]
        Linux --> LinuxMod["Linux Module Operations"]
        Linux --> LinuxSym["Linux Symbol Resolution"]
        
        WinProc --> EPROCESS["EPROCESS Handling"]
        WinMod --> PEB["PEB/LDR Handling"]
        LinuxProc --> TaskStruct["task_struct Handling"]
    end
```

Sources:
- [src/libdrakvuf/os.h:1-100](src/libdrakvuf/os.h:1-100)
- [src/libdrakvuf/win.c:1-200](src/libdrakvuf/win.c:1-200)
- [src/libdrakvuf/win-processes.c:105-250](src/libdrakvuf/win-processes.c:105-250)

## Plugin Architecture

DRAKVUF features a plugin-based architecture that allows for modular and extensible functionality:

```mermaid
graph TD
    subgraph "Plugin System"
        PluginBase["plugin_t Base Class"] --> Plugins["drakvuf_plugins Class"]
        Plugins --> PluginInit["Plugin Initialization"]
        Plugins --> PluginStop["Plugin Shutdown"]
        
        PluginBase --> |"inherits"| Syscalls["syscalls Plugin"]
        PluginBase --> |"inherits"| FileTracer["filetracer Plugin"]
        PluginBase --> |"inherits"| ProcMon["procmon Plugin"]
        PluginBase --> |"inherits"| MemDump["memdump Plugin"]
        
        Syscalls --> SyscallTraps["Syscall Traps"]
        FileTracer --> FileOps["File Operation Traps"]
        ProcMon --> ProcOps["Process Operation Traps"]
        MemDump --> MemOps["Memory Operation Traps"]
    end
```

Sources:
- [src/plugins/plugins.h:105-400](src/plugins/plugins.h:105-400)
- [src/plugins/plugins.cpp:105-300](src/plugins/plugins.cpp:105-300)
- [src/plugins/Makefile.am:105-200](src/plugins/Makefile.am:105-200)

## Execution Flow

The following sequence diagram illustrates DRAKVUF's execution flow from initialization to event handling:

```mermaid
sequenceDiagram
    participant User as User
    participant Main as main()
    participant Drakvuf as drakvuf_c
    participant LibDrakvuf as libdrakvuf
    participant VMI as LibVMI
    participant Xen as Xen
    participant Plugins as Plugins
    
    User->>Main: Command Line Arguments
    Main->>Drakvuf: Initialize drakvuf_c
    Drakvuf->>LibDrakvuf: drakvuf_init()
    LibDrakvuf->>Xen: Initialize Xen interface
    LibDrakvuf->>VMI: Initialize VMI
    LibDrakvuf->>LibDrakvuf: Initialize OS handlers
    LibDrakvuf-->>Drakvuf: Return drakvuf_t
    
    Main->>Drakvuf: Initialize plugins
    Drakvuf->>Plugins: Create and configure plugins
    Plugins->>LibDrakvuf: Register traps
    
    Main->>Drakvuf: drakvuf_loop()
    Drakvuf->>LibDrakvuf: drakvuf_loop()
    
    loop Event Processing
        Xen->>VMI: VM event
        VMI->>LibDrakvuf: Event callback
        LibDrakvuf->>Plugins: Plugin callback
        Plugins-->>LibDrakvuf: Event response
    end
    
    Main->>Drakvuf: Cleanup
    Drakvuf->>Plugins: Stop plugins
    Drakvuf->>LibDrakvuf: drakvuf_close()
```

Sources:
- [src/main.cpp:414-467](src/main.cpp:414-467)
- [src/libdrakvuf/drakvuf.c:186-267](src/libdrakvuf/drakvuf.c:186-267)
- [src/libdrakvuf/vmi.c:632-798](src/libdrakvuf/vmi.c:632-798)

## Trap Registration and Event Handling

This diagram illustrates how traps are registered and how events are processed within DRAKVUF:

```mermaid
graph TD
    subgraph "Trap Registration and Event Handling"
        PluginInit["Plugin Initialization"] --> RegisterTrap["Register Trap"]
        RegisterTrap --> BuildTrap["Build Trap Structure"]
        BuildTrap --> SetCallback["Set Callback Function"]
        SetCallback --> AddTrap["drakvuf_add_trap()"]
        
        Event["Guest VM Event"] --> EventCallback["VMI Event Callback"]
        EventCallback --> LookupTrap["Lookup Registered Trap"]
        LookupTrap --> ExecuteCallback["Execute Plugin Callback"]
        ExecuteCallback --> ReturnResponse["Return Event Response"]
    end
```

Sources:
- [src/libdrakvuf/drakvuf.c:334-436](src/libdrakvuf/drakvuf.c:334-436)
- [src/libdrakvuf/vmi.c:633-788](src/libdrakvuf/vmi.c:633-788)

## Trap Types and Implementation

DRAKVUF supports various trap types to intercept different activities in the guest VM:

| Trap Type | Description | Implementation Mechanism | Use Cases |
|-----------|-------------|--------------------------|-----------|
| Breakpoint | Code execution trap | INT3 instruction (0xCC) | Function entry/exit points, API hooking |
| Memory Access | Memory read/write trap | EPT violations | Memory monitoring, heap tracking |
| Register | Register access trap | MSR read/write interception | System configuration changes |
| CR3 | Process context switch | CR3 register monitoring | Process-based filtering |
| Debug | Debug exception | Hardware debug registers | Step-by-step execution |
| CPUID | CPU identification | CPUID instruction interception | Anti-VM detection |
| I/O | I/O operations | I/O port access interception | Device interaction monitoring |

Sources:
- [src/libdrakvuf/libdrakvuf.h:162-193](src/libdrakvuf/libdrakvuf.h:162-193)
- [src/libdrakvuf/vmi.c:633-788](src/libdrakvuf/vmi.c:633-788)

## Memory Introspection Techniques

DRAKVUF uses several techniques for memory introspection:

```mermaid
graph TD
    subgraph "Memory Introspection Techniques"
        VMI["LibVMI"] --> PhysMem["Physical Memory Access"]
        VMI --> VirtMem["Virtual Memory Access"]
        VMI --> PageTableWalk["Page Table Walking"]
        
        PhysMem --> DirectMap["Direct Memory Mapping"]
        VirtMem --> AddrTranslation["Address Translation"]
        PageTableWalk --> DTB["Directory Table Base (CR3)"]
        
        VMI --> EPT["Extended Page Tables"]
        EPT --> MemTraps["Memory Access Traps"]
        EPT --> ShadowPages["Shadow Pages"]
    end
```

Sources:
- [src/libdrakvuf/vmi.c:105-350](src/libdrakvuf/vmi.c:105-350)
- [src/libdrakvuf/private.h:200-250](src/libdrakvuf/private.h:200-250)

## Process and Thread Management

DRAKVUF provides capabilities for monitoring and manipulating processes and threads in the guest VM:

```mermaid
graph TD
    subgraph "Process and Thread Management"
        ProcMon["Process Monitoring"] --> ProcCreate["Process Creation Detection"]
        ProcMon --> ProcTerm["Process Termination Detection"]
        ProcMon --> ThreadCreate["Thread Creation Detection"]
        
        ProcInfo["Process Information"] --> ProcName["Process Name Retrieval"]
        ProcInfo --> ProcPID["Process ID Retrieval"]
        ProcInfo --> ProcBase["Process Base Address"]
        
        ThreadInfo["Thread Information"] --> ThreadID["Thread ID Retrieval"]
        ThreadInfo --> ThreadContext["Thread Context Retrieval"]
        ThreadInfo --> ThreadStack["Thread Stack Analysis"]
    end
```

Sources:
- [src/libdrakvuf/win-processes.c:105-500](src/libdrakvuf/win-processes.c:105-500)
- [src/libdrakvuf/libdrakvuf.h:470-587](src/libdrakvuf/libdrakvuf.h:470-587)

## Symbol Resolution

DRAKVUF uses JSON profiles to resolve symbols in Windows and Linux kernels:

```mermaid
graph TD
    subgraph "Symbol Resolution"
        JSONProfile["JSON Profile"] --> KernelSymbols["Kernel Symbols"]
        JSONProfile --> StructOffsets["Structure Offsets"]
        JSONProfile --> DataTypes["Data Type Definitions"]
        
        KernelSymbols --> FuncAddr["Function Addresses"]
        StructOffsets --> MemLayout["Memory Layout"]
        
        SymbolResolution["Symbol Resolution API"] --> GetSymbol["Symbol Address Lookup"]
        SymbolResolution --> GetOffset["Structure Offset Lookup"]
    end
```

Sources:
- [src/libdrakvuf/libdrakvuf.h:340-419](src/libdrakvuf/libdrakvuf.h:340-419)
- [src/libdrakvuf/drakvuf.c:350-400](src/libdrakvuf/drakvuf.c:350-400)

## Integration with Xen Hypervisor

DRAKVUF relies on Xen hypervisor features for its operation:

```mermaid
graph TD
    subgraph "Xen Integration"
        XenHelper["Xen Helper"] --> DomCtl["Domain Control"]
        XenHelper --> MemAccess["Memory Access"]
        XenHelper --> ALTP2M["ALTP2M Support"]
        
        DomCtl --> DomInfo["Domain Information"]
        DomCtl --> DomPause["Domain Pause/Resume"]
        
        MemAccess --> MapMem["Memory Mapping"]
        MemAccess --> ForcePageFault["Forced Page Faults"]
        
        ALTP2M --> ViewSwitch["View Switching"]
        ALTP2M --> PageRemapping["Page Remapping"]
    end
```

Sources:
- [src/xen_helper/xen_helper.c:1-200](src/xen_helper/xen_helper.c:1-200)
- [src/xen_helper/xen_helper.h:1-100](src/xen_helper/xen_helper.h:1-100)

## Configuration and Initialization

DRAKVUF initialization involves several steps for setting up the analysis environment:

```mermaid
graph TD
    subgraph "Initialization Process"
        ParseArgs["Parse Arguments"] --> Init["drakvuf_init()"]
        Init --> XenInit["Initialize Xen Interface"]
        Init --> VMIInit["Initialize VMI"]
        Init --> OSInit["Initialize OS Handlers"]
        
        OSInit --> LoadProfile["Load JSON Profile"]
        OSInit --> DetectOS["Detect Guest OS"]
        
        Init --> TrapInit["Initialize Trap System"]
        Init --> PluginInit["Initialize Plugins"]
    end
```

Sources:
- [src/main.cpp:414-467](src/main.cpp:414-467)
- [src/libdrakvuf/drakvuf.c:186-267](src/libdrakvuf/drakvuf.c:186-267)

## Summary

DRAKVUF's architecture is designed to provide stealthy, comprehensive analysis of guest VM behavior through memory introspection. Its key architectural features include:

1. **VMI-based Analysis**: Operates from outside the guest VM with no in-guest components
2. **Trap System**: Intercepts events using various trap mechanisms
3. **ALTP2M**: Uses alternate page tables for stealthy monitoring
4. **OS Abstraction**: Supports multiple guest operating systems
5. **Plugin Architecture**: Provides extensible analysis capabilities

This design allows DRAKVUF to analyze malware behavior without being detected by anti-VM or anti-debugging techniques that look for in-guest analysis tools.

Sources:
- [src/libdrakvuf/private.h:105-300](src/libdrakvuf/private.h:105-300)
- [src/libdrakvuf/libdrakvuf.h:105-632](src/libdrakvuf/libdrakvuf.h:105-632)
- [configure.ac:105-150](configure.ac:105-150)

---

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.github/workflows/container-compile.yml](.github/workflows/container-compile.yml)
- [.github/workflows/coverity.yml](.github/workflows/coverity.yml)
- [.github/workflows/deb.yml](.github/workflows/deb.yml)
- [configure.ac](configure.ac)
- [package/Dockerfile-final](package/Dockerfile-final)
- [package/Dockerfile-xen](package/Dockerfile-xen)
- [package/build.sh](package/build.sh)
- [package/configure-xen.sh](package/configure-xen.sh)
- [package/depends.sh](package/depends.sh)
- [package/mkdeb](package/mkdeb)
- [package/postinst](package/postinst)
- [scripts/complexity.sh](scripts/complexity.sh)
- [scripts/install.sh](scripts/install.sh)
- [src/libusermode/meson.build](src/libusermode/meson.build)
- [src/main.cpp](src/main.cpp)
- [src/plugins/Makefile.am](src/plugins/Makefile.am)
- [src/plugins/plugins.cpp](src/plugins/plugins.cpp)
- [src/plugins/plugins.h](src/plugins/plugins.h)

</details>



This guide provides a step-by-step introduction to setting up and running DRAKVUF for dynamic malware analysis. It covers system requirements, installation, basic configuration, and simple usage examples. For detailed information about DRAKVUF's architecture, see [Architecture](#1.1), and for complete build instructions, see [Building and Installation](#1.3).

## System Requirements

Before getting started with DRAKVUF, ensure your system meets the following requirements:

- **CPU**: Intel processor with support for Extended Page Tables (EPT)
- **Operating System**: Linux (Debian, Ubuntu recommended)
- **Memory**: At least 8GB RAM (16GB+ recommended)
- **Storage**: At least 20GB of free disk space
- **Virtualization**: Hardware virtualization (VT-x) must be enabled in BIOS/UEFI

### Checking EPT Support

You can verify if your processor supports EPT by examining CPU flags:

```bash
grep -wo 'ept' /proc/cpuinfo
```

If the command returns "ept", your processor supports Extended Page Tables.

Sources: [package/postinst:46-66]()

## Installation Methods

There are two primary methods for installing DRAKVUF:

### Method 1: Using Pre-built Packages (Recommended)

This is the simplest approach for new users:

```bash
# Clone the repository (to get the installation script)
git clone https://github.com/tklengyel/drakvuf
cd drakvuf

# Install with latest stable binaries
./scripts/install.sh
```

The installation script will automatically:
1. Download appropriate Xen and DRAKVUF packages for your distribution
2. Install all dependencies
3. Set up the Xen hypervisor
4. Install DRAKVUF and its components

After installation, you'll need to reboot your system and select Xen in the GRUB menu.

Sources: [scripts/install.sh:3-137]()

### Method 2: Building from Source

If you need custom configurations or the latest development version, follow the [Building and Installation](#1.3) instructions.

## Installation Components

When installing DRAKVUF, the following major components are set up:

```mermaid
flowchart TD
    A["Xen Hypervisor"] --> B["LibVMI"]
    B --> C["DRAKVUF Core"]
    C --> D["DRAKVUF Plugins"]
    C --> E["Injection Engines"]
    F["OS Profiles (.json)"] --> C
```

1. **Xen Hypervisor**: The virtualization platform DRAKVUF runs on
2. **LibVMI**: Library for virtual machine introspection
3. **DRAKVUF Core**: The main framework for memory analysis
4. **Plugins**: Analysis modules for specific behaviors
5. **OS Profiles**: JSON files containing OS structure information

Sources: [package/mkdeb:30-118](), [package/Dockerfile-final:1-29]()

## Basic Usage

### Guest VM Setup

Before running DRAKVUF, you need to:

1. Create a Windows or Linux VM (Windows 7-11 or Linux are supported)
2. Install the guest OS
3. Generate a JSON profile of the guest OS (using dwarf2json)

For the profile generation, DRAKVUF includes the `dwarf2json` tool:

```bash
# For Windows guests (requires the appropriate PDB files)
dwarf2json windows --pe /path/to/ntoskrnl.exe --pdb /path/to/ntoskrnl.pdb > windows.json

# For Linux guests
dwarf2json linux --elf /path/to/vmlinux > linux.json
```

Sources: [package/mkdeb:103-105]()

### Running DRAKVUF

The basic syntax for running DRAKVUF is:

```bash
drakvuf -r /path/to/os.json -d <domain_name_or_id> [options]
```

Where:
- `-r /path/to/os.json`: The JSON profile for the OS kernel
- `-d <domain>`: The domain name or ID to analyze

Sources: [src/main.cpp:182-413]()

## Command Line Interface

DRAKVUF's command line interface offers many options for customizing analysis. Here are the most frequently used:

```mermaid
flowchart TD
    StartNode["drakvuf command"] --> ReqInput["Required inputs:
    -r path/to/json
    -d domain-id-or-name"]
    
    ReqInput --> AnalysisModes["Analysis Modes:
    -a activate-plugin
    -x disable-plugin
    -o output-format"]
    
    ReqInput --> InjectionOpts["Injection Options:
    -i injection-pid
    -e injection-cmd
    -m injection-method"]
    
    AnalysisModes --> Timeouts["Execution Control:
    -t timeout
    -p pause-after-exit
    -j injection-timeout"]
    
    InjectionOpts --> PluginOpts["Plugin Options:
    -D dump-folder
    -S syscall-hooks-list"]
```

### Essential Options

| Option | Description | Example |
|--------|-------------|---------|
| `-r, --json-kernel <path>` | OS kernel JSON profile | `-r windows10.json` |
| `-d <domain>` | Domain ID or name | `-d win10-vm` |
| `-a <plugin>` | Activate specific plugin | `-a syscalls` |
| `-x <plugin>` | Disable specific plugin | `-x filedelete` |
| `-o <format>` | Output format (default, csv, kv, json) | `-o json` |
| `-t <seconds>` | Analysis timeout | `-t 60` |
| `-l` | Use libvmi.conf | `-l` |

Sources: [src/main.cpp:182-413]()

### Injection Options

DRAKVUF can inject executables into the guest VM:

| Option | Description | Example |
|--------|-------------|---------|
| `-i <pid>` | Process ID to hijack for injection | `-i 1234` |
| `-e <cmd>` | Executable to inject | `-e "calc.exe"` |
| `-m <method>` | Injection method | `-m createproc` |
| `-c <dir>` | Working directory for injected process | `-c "C:\\Windows"` |
| `-j <seconds>` | Injection timeout | `-j 30` |

Available injection methods:
- Windows: `createproc`, `shellexec`, `shellcode`, `doppelganging`
- Linux: `execproc`, `linuxshellcode`

Sources: [src/main.cpp:192-199]()

## Plugin System

DRAKVUF uses a plugin-based architecture for different analysis capabilities. Plugins can be enabled or disabled as needed:

```mermaid
flowchart LR
    DRAKVUF["DRAKVUF Core"] --> Syscalls["syscalls"]
    DRAKVUF --> FileTracer["filetracer"]
    DRAKVUF --> ProcMon["procmon"]
    DRAKVUF --> MemDump["memdump"]
    DRAKVUF --> ApiMon["apimon"]
    DRAKVUF --> OtherPlugins["...other plugins"]
```

Common plugins:
- `syscalls`: Monitor system calls
- `filetracer`: Track file operations
- `procmon`: Monitor process creation/termination
- `regmon`: Track registry operations
- `socketmon`: Monitor network activity
- `apimon`: Track API calls

Sources: [src/plugins/plugins.h:216-311](), [src/plugins/plugins.cpp:153-408]()

## Basic Examples

### Example 1: Basic Analysis with Syscall Monitoring

```bash
drakvuf -r windows10.json -d win10-vm -a syscalls -t 60
```

This runs DRAKVUF on a Windows 10 VM for 60 seconds, enabling only the syscalls plugin.

### Example 2: Multiple Plugins with JSON Output

```bash
drakvuf -r windows10.json -d win10-vm -a syscalls -a filetracer -a procmon -o json -t 120
```

This enables syscalls, filetracer, and procmon plugins, with JSON output format.

### Example 3: Process Injection

```bash
drakvuf -r windows10.json -d win10-vm -a apimon -a filetracer -e "malware.exe" -i 4 -m createproc -t 300
```

This injects "malware.exe" into process with PID 4 using the createproc method, and monitors API calls and file operations.

### Example 4: Extracting Deleted Files

```bash
drakvuf -r windows10.json -d win10-vm -a fileextractor -D /tmp/extracted -t 180
```

This monitors and extracts files written to disk, including deleted files.

Sources: [src/main.cpp:415-1093]()

## Troubleshooting

### Common Issues

1. **Missing or Incorrect JSON Profile**
   - Error: "Failed to find kernel base"
   - Solution: Ensure you're using the correct JSON profile that matches your guest OS

2. **EPT Not Supported**
   - Error: "Your processor doesn't seem to support Extended Page Tables"
   - Solution: Run on hardware with EPT support or check BIOS settings

3. **Xen Not Running**
   - Error: "Failed to connect to Xen"
   - Solution: Ensure Xen is running (`xl list` should work) and you're booted into the Xen hypervisor

4. **Permission Issues**
   - Error: "Permission denied" when running DRAKVUF
   - Solution: Run DRAKVUF as root or with proper permissions

5. **Guest VM Not Found**
   - Error: "Domain not found"
   - Solution: Ensure the VM is running and the domain name/ID is correct

Sources: [package/postinst:25-66](), [src/main.cpp:415-1093]()

## Next Steps

Once you're comfortable with basic DRAKVUF usage, you can explore:

1. [Core Components](#2) for understanding the internal structure
2. [Plugin System](#4) for detailed plugin documentation
3. [Development](#5) for creating custom plugins

For a complete list of command-line options and detailed plugin configurations, refer to the DRAKVUF GitHub repository documentation.

---

# Page: Building and Installation

# Building and Installation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.github/workflows/container-compile.yml](.github/workflows/container-compile.yml)
- [.github/workflows/coverity.yml](.github/workflows/coverity.yml)
- [.github/workflows/deb.yml](.github/workflows/deb.yml)
- [meson.build](meson.build)
- [meson_options.txt](meson_options.txt)
- [package/Dockerfile-final](package/Dockerfile-final)
- [package/Dockerfile-xen](package/Dockerfile-xen)
- [package/build.sh](package/build.sh)
- [package/configure-xen.sh](package/configure-xen.sh)
- [package/depends.sh](package/depends.sh)
- [package/mkdeb](package/mkdeb)
- [package/postinst](package/postinst)
- [scripts/complexity.sh](scripts/complexity.sh)
- [scripts/install.sh](scripts/install.sh)
- [src/libusermode/meson.build](src/libusermode/meson.build)
- [src/plugins/meson.build](src/plugins/meson.build)

</details>



This document provides comprehensive instructions for building and installing the DRAKVUF dynamic malware analysis system from source code. For information about using DRAKVUF after installation, see the [Getting Started](#1.2) page.

## System Requirements

Before building DRAKVUF, ensure your system meets the following requirements:

- x86_64 architecture
- Intel CPU with Extended Page Table (EPT) support
- Linux-based operating system (Ubuntu or Debian recommended)
- At least 4GB of RAM
- At least 20GB of free disk space

### Hardware Virtualization Requirements

DRAKVUF relies on hardware-assisted virtualization features. You can check if your CPU supports the required features:

```bash
grep -E "(vmx|svm|ept)" /proc/cpuinfo
```

The presence of `ept` in the output confirms your CPU supports Intel's Extended Page Tables, which is required for DRAKVUF.

Sources: [package/postinst:47-66]()

## Build Methods

DRAKVUF can be built using several methods:

1. **Meson Build System** - Primary method for developers
2. **Package Building** - For creating Debian/Ubuntu packages
3. **Docker-based Builds** - For isolated and reproducible builds

The following diagram illustrates the build process workflow:

```mermaid
flowchart TB
    subgraph "Prerequisites"
        A["Install Dependencies"]
        B["Clone Repository"]
        C["Set Up Build Environment"]
    end
    
    subgraph "Build Dependencies"
        D["Build Xen Hypervisor"]
        E["Build LibVMI"]
    end
    
    subgraph "Build DRAKVUF"
        F["Configure with Meson"]
        G["Build Core & Plugins"]
        H["Run Tests"]
    end
    
    subgraph "Installation"
        I["Install Components"]
        J["Configure System"]
        K["Reboot to Xen"]
    end
    
    A --> B
    B --> C
    C --> D
    D --> E
    E --> F
    F --> G
    G --> H
    H --> I
    I --> J
    J --> K
```

Sources: [.github/workflows/ci.yml:15-95](), [.github/workflows/container-compile.yml:22-87]()

## Dependencies

DRAKVUF requires several dependencies to build properly:

### Core Dependencies

```
build-essential flex bison libjson-c-dev liblzo2-dev
libglib2.0-dev meson ninja-build clang llvm lld
```

### Xen Dependencies

```
git bcc bin86 gawk bridge-utils iproute2 libcurl4-openssl-dev
bzip2 libpci-dev linux-libc-dev zlib1g-dev libncurses5-dev
patch libvncserver-dev libssl-dev iasl libbz2-dev e2fslibs-dev
uuid-dev ocaml libx11-dev xz-utils gettext libyajl-dev
libpixman-1-dev libaio-dev libfdt-dev cabextract libfuse-dev
liblzma-dev kpartx python3-dev python3-pip golang libsystemd-dev
```

Sources: [.github/workflows/ci.yml:25-30](), [package/depends.sh:23-25](), [.github/workflows/ci.yml:47-55]()

## Building from Source

### 1. Installing Dependencies

First, install the required dependencies:

```bash
sudo apt-get update
sudo apt-get install -y build-essential flex bison libjson-c-dev \
  liblzo2-dev libglib2.0-dev meson ninja-build clang llvm lld \
  git autoconf-archive make cmake wget curl
```

Sources: [.github/workflows/ci.yml:25-30](), [.github/workflows/container-compile.yml:24-32]()

### 2. Cloning the Repository

Clone the DRAKVUF repository including submodules:

```bash
git clone https://github.com/tklengyel/drakvuf
cd drakvuf
git submodule update --init
```

Sources: [.github/workflows/ci.yml:24](), [.github/workflows/deb.yml:23-25]()

### 3. Building Xen Hypervisor

DRAKVUF requires a custom build of the Xen Hypervisor:

```bash
cd drakvuf
git submodule update --init xen
cd xen
./configure --enable-githttp --disable-pvshim --disable-stubdom --disable-docs
make -j$(nproc) debball
sudo apt-get install -f ./dist/xen-*.deb
sudo ldconfig
cd ..
```

Sources: [.github/workflows/ci.yml:45-62](), [package/configure-xen.sh:18-22]()

### 4. Building LibVMI

LibVMI is the Virtual Machine Introspection library that DRAKVUF depends on:

```bash
cd drakvuf
git submodule update --init libvmi
cd libvmi
autoreconf -vif
./configure --disable-kvm --disable-file --disable-bareflank --disable-examples
make -j$(nproc)
sudo make install
sudo ldconfig
cd ..
```

Sources: [.github/workflows/ci.yml:76-92](), [.github/workflows/container-compile.yml:74-83]()

### 5. Building DRAKVUF

Now that dependencies are installed, build DRAKVUF using Meson:

```bash
cd drakvuf
meson setup build --native-file llvm.ini
ninja -C build
```

Sources: [.github/workflows/ci.yml:156-158](), [.github/workflows/container-compile.yml:85-87]()

The following diagram shows the components built during compilation:

```mermaid
graph TD
    subgraph "DRAKVUF Build Components"
        A["drakvuf - Main Executable"]
        B["injector - Process Injection Tool"]
        C["proc_stat - Process Statistics Tool"]
        D["repl - Debug REPL Interface<br/>(Optional)"]
    end
    
    subgraph "Libraries"
        E["libdrakvuf - Core VMI Library"]
        F["libinjector - Process Injection Library"]
        G["libusermode - User-Mode Hooking Library"]
        H["libhook - Windows Hook Library"]
        I["librepl - REPL Support Library<br/>(Optional)"]
        J["drakvuf_plugins - Plugin Collection"]
    end
    
    E --> A
    E --> B
    E --> C
    E --> D
    F --> A
    F --> B
    G --> J
    H --> J
    I --> D
    J --> A
```

Sources: [meson.build:155-206]()

### 6. Installing DRAKVUF

To install the built components:

```bash
sudo ninja -C build install
```

By default, DRAKVUF components will be installed to `/usr/local/bin` unless configured differently with the `--prefix` option.

## Plugin Configuration

DRAKVUF supports many plugins that can be enabled or disabled during build time. The default configuration enables most plugins, but you can customize which plugins to build:

```bash
meson setup build --native-file llvm.ini -Dplugin-syscalls=true -Dplugin-filetracer=true
```

To see a summary of which plugins are enabled in your build:

```bash
meson configure build
```

The following table shows some commonly used plugins:

| Plugin | Description | Default |
|--------|-------------|---------|
| syscalls | System call monitoring | Enabled |
| filetracer | File operation tracing | Enabled |
| procmon | Process monitoring | Enabled |
| memdump | Memory dumping | Enabled |
| socketmon | Network socket monitoring | Enabled |
| apimon | Windows API monitoring | Enabled |

Sources: [meson_options.txt:11-58](), [src/plugins/meson.build:321-368]()

## Building Packages

DRAKVUF provides scripts to build Debian/Ubuntu packages:

```bash
./package/build.sh "ubuntu:22.04"
```

This will create packages in the `package/out` directory.

Sources: [package/build.sh:1-45](), [.github/workflows/deb.yml:46-51]()

## Docker-based Building

You can use Docker to build DRAKVUF in a controlled environment:

```mermaid
flowchart LR
    subgraph "Docker Build Process"
        A["Base Image<br/>(Ubuntu/Debian)"]
        B["Dependencies Image"]
        C["Xen Build Image"]
        D["DRAKVUF Build Image"]
        E["Final Package"]
    end
    
    A --> B
    B --> C
    C --> D
    D --> E
```

The process involves:
1. Building Xen in a Docker container
2. Building LibVMI in the same container
3. Building DRAKVUF and creating packages

Sources: [package/Dockerfile-xen:1-27](), [package/Dockerfile-final:1-28]()

## Installation from Packages

DRAKVUF provides pre-built packages for supported distributions. To install:

```bash
# For stable release
./scripts/install.sh STABLE

# For latest build
./scripts/install.sh LATEST

# From custom directory with packages
./scripts/install.sh /path/to/packages
```

The installer will:
1. Install Xen packages
2. Install DRAKVUF bundle package
3. Set up Python environment for Volatility 3
4. Configure the system for Xen

Sources: [scripts/install.sh:92-136]()

## Post-Installation

After installation, you need to:

1. **Reboot the system** and select Xen in the GRUB boot menu
2. **Verify Xen is running**: `xl info`
3. **Verify DRAKVUF works**: `drakvuf --version`

### System Setup for DRAKVUF

The DRAKVUF package installation automatically:
- Adds xenfs mount point to /etc/fstab
- Enables required Xen services
- Updates GRUB configuration

Sources: [package/postinst:1-68]()

## Troubleshooting

### Common Issues

1. **Missing EPT Support**: 
   - Error: "Your processor doesn't seem to support Extended Page Tables (Intel EPT)"
   - Solution: DRAKVUF requires a CPU with EPT support. Check your CPU compatibility.

2. **Xen Boot Issues**:
   - Check if Xen appears in GRUB menu. If not, run `sudo update-grub`.
   - Verify Xen configuration in `/etc/default/grub.d/xen.cfg`.

3. **Build Errors**:
   - Ensure all dependencies are installed
   - Try clearing build directory: `rm -rf build` and rebuilding
   - Check compiler version (clang is preferred)

Sources: [package/postinst:46-66]()

## Advanced Configuration

For advanced build configurations, you can use additional Meson options:

```bash
# Debug build with Address Sanitizer
meson setup build --native-file llvm.ini -Dbuildtype=debug -Db_sanitize=address,undefined

# Release build with hardening
meson setup build --native-file llvm.ini -Dhardening=true

# Build with REPL support
meson setup build --native-file llvm.ini -Drepl=true
```

Sources: [meson.build:62-117](), [.github/workflows/ci.yml:108-114]()

---

# Page: Core Components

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

# Page: Main Program Flow

# Main Program Flow

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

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



This document describes the execution flow of DRAKVUF from program initialization to termination. It covers the command-line argument parsing, core initialization, main event loop, trap system, plugin management, and cleanup procedures. For information about the overall architecture, see [Architecture](#1.1).

## Initialization Sequence

DRAKVUF's execution begins in `main.cpp` where command-line arguments are parsed and core components are initialized:

```mermaid
sequenceDiagram
    participant User as "User"
    participant Main as "main()"
    participant Drakvuf as "drakvuf_c"
    participant LibDrakvuf as "libdrakvuf"
    participant VMI as "LibVMI"
    participant Xen as "Xen Hypervisor"
    
    User->>Main: "Command Line Arguments"
    Main->>Main: "Parse arguments"
    Main->>Main: "Set up signal handlers"
    Main->>Drakvuf: "Create drakvuf_c instance"
    Drakvuf->>LibDrakvuf: "drakvuf_init()"
    
    LibDrakvuf->>Xen: "xen_init_interface()"
    LibDrakvuf->>LibDrakvuf: "Register event callbacks"
    LibDrakvuf->>Xen: "xen_get_dom_info()"
    LibDrakvuf->>Xen: "xen_pause(domain)"
    
    LibDrakvuf->>VMI: "init_vmi()"
    LibDrakvuf->>LibDrakvuf: "drakvuf_init_os()"
    
    LibDrakvuf-->>Drakvuf: "Return initialized drakvuf"
    
    Main->>Main: "Configure context interception (optional)"
    Main->>Main: "Perform injection (optional)"
    
    Main->>Drakvuf: "Start plugins"
    Main->>Drakvuf: "Begin execution loop"
```

The initialization process follows these key steps:

1. **Command-line processing**: The `main()` function ([src/main.cpp:415-463]()) parses all options including domain information, profiles, plugin selections, and execution parameters.

2. **Signal handler setup**: Signal handlers are registered to handle interrupts, timeouts, and termination signals ([src/main.cpp:125-141]()).

3. **DRAKVUF core initialization**: The `drakvuf_init()` function ([src/libdrakvuf/drakvuf.c:186-267]()) initializes the core DRAKVUF structure that holds state information.

4. **Xen interface setup**: The hypervisor interface is initialized via `xen_init_interface()` ([src/libdrakvuf/drakvuf.c:229-233]()).

5. **Domain operations**: The domain information is retrieved and the domain is paused ([src/libdrakvuf/drakvuf.c:236-242]()).

6. **VMI initialization**: The LibVMI library is initialized through `init_vmi()` ([src/libdrakvuf/vmi.c:122-146]()).

7. **OS detection**: The guest OS type is determined and appropriate OS-specific handlers are set up ([src/libdrakvuf/drakvuf.c:247-253]()).

8. **Optional operations**: Context-based interception is configured if enabled, and process injection is performed if requested.

9. **Plugin initialization**: Plugins are started based on the configuration ([src/main.cpp:143-179]()).

Sources: [src/main.cpp](), [src/libdrakvuf/drakvuf.c](), [src/libdrakvuf/vmi.c]()

## Core Data Structures

The central data structure in DRAKVUF is the `drakvuf` struct, which holds all state information:

```mermaid
classDiagram
    class drakvuf {
        +char* dom_name
        +domid_t domID
        +os_t os
        +xen_interface_t* xen
        +os_interface_t osi
        +uint16_t altp2m_idx, altp2m_idr, altp2m_idrx
        +vmi_instance_t vmi
        +vmi_event_t* events
        +GHashTable* breakpoint_lookup_pa
        +GHashTable* breakpoint_lookup_gfn
        +GHashTable* memaccess_lookup_gfn
        +GSList* cr3, debug, cpuid, etc.
        +int interrupted
        +page_mode_t pm
        +addr_t kernbase
    }
    
    class trap {
        +trap_type_t type
        +drakvuf_trap_cb_t cb
        +void* data
    }
    
    class wrapper {
        +trap_type_t type
        +drakvuf_t drakvuf
        +GSList* traps
        +union~memaccess/breakpoint~
    }
    
    drakvuf "1" --> "*" trap : "manages"
    trap "1" --> "1" wrapper : "wrapped by"
```

The core structure contains:

1. **Domain information**: Domain name, ID, and OS type.
2. **Hypervisor interface**: Xen interface pointer and ALTP2M view IDs.
3. **VMI instance**: LibVMI instance and event structures.
4. **Trap lookup tables**: Hash tables for different trap types.
5. **Event lists**: Lists of registered traps by type.
6. **State information**: Execution state, memory mode, and kernel base.

Sources: [src/libdrakvuf/private.h:169-280]()

## Main Execution Loop

Once initialization is complete, DRAKVUF enters its main execution loop:

```mermaid
flowchart TD
    Start["main() loop"] --> SetTimeout["Set timeout (if configured)"]
    SetTimeout --> Poll["drakvuf_loop()"]
    Poll --> EventWait["Poll for events"]
    EventWait --> |"Event received"| Dispatch["Dispatch to handler"]
    EventWait --> |"Timeout or no events"| Check["Check for interruption"]
    
    Dispatch --> |"Breakpoint event"| Int3["int3_cb()"]
    Dispatch --> |"Memory access"| MemAccess["pre_mem_cb()/post_mem_cb()"]
    Dispatch --> |"CR3 change"| CR3["cr3_cb()"]
    Dispatch --> |"Debug exception"| Debug["debug_cb()"]
    
    Int3 --> ProcessTrap["Process trap callbacks"]
    MemAccess --> ProcessTrap
    CR3 --> ProcessTrap
    Debug --> ProcessTrap
    
    ProcessTrap --> PluginCallback["Execute plugin callbacks"]
    PluginCallback --> ProcessFree["Process trap removal requests"]
    ProcessFree --> Check
    
    Check --> |"Interrupted"| Cleanup["Cleanup and exit"]
    Check --> |"Not interrupted"| EventWait
```

The main loop functions as follows:

1. **Event polling**: DRAKVUF waits for events from the guest VM using a poll-based mechanism.

2. **Event handling**: When an event occurs, the appropriate callback is invoked based on the event type:
   - Breakpoints: `int3_cb()` ([src/libdrakvuf/vmi.c:633-798]())
   - Memory access: `pre_mem_cb()` and `post_mem_cb()` ([src/libdrakvuf/vmi.c:371-621]())
   - CR3 changes: `cr3_cb()` ([src/libdrakvuf/vmi.c:800-891]())
   - Debug exceptions: `debug_cb()` ([src/libdrakvuf/vmi.c:935-969]())

3. **Trap processing**: The event handlers identify relevant traps and invoke their callbacks.

4. **Plugin invocation**: The trap callbacks are typically implemented by plugins that perform analysis tasks.

5. **Cleanup processing**: After callbacks complete, any pending trap removal requests are processed.

6. **Interruption checking**: The loop checks if DRAKVUF has been interrupted (by timeout, user signal, or error).

Sources: [src/main.cpp](), [src/libdrakvuf/vmi.c]()

## Trap System

The trap system is the core mechanism through which DRAKVUF intercepts and responds to events in the guest VM:

```mermaid
flowchart TD
    subgraph "Trap Registration"
        Register["drakvuf_add_trap()"] --> TypeCheck["Check trap type"]
        TypeCheck --> |"Breakpoint"| BP["inject_trap_breakpoint()"]
        TypeCheck --> |"Memory access"| Mem["inject_trap_mem()"]
        TypeCheck --> |"Register"| Reg["inject_trap_reg()"]
        BP --> Lookup["Determine trap address"]
        Mem --> AddMemTrap["Add memory access trap"]
        Reg --> AddRegTrap["Add register trap"]
        Lookup --> |"Symbol"| Symbol["Resolve symbol"]
        Lookup --> |"RVA"| RVA["Add kernel base"]
        Lookup --> |"VA"| VA["Use direct VA"]
        Symbol --> PA["Convert to PA"]
        RVA --> PA
        VA --> PA
        PA --> AddBPTrap["Add breakpoint trap"]
    end
    
    subgraph "Trap Execution"
        Event["VM event"] --> Handler["Event handler"]
        Handler --> FindTrap["Find matching trap(s)"]
        FindTrap --> |"Found"| Callback["Execute trap callback"]
        FindTrap --> |"Not found"| Ignore["Ignore event"]
        Callback --> Response["Process response"]
    end
```

Key components of the trap system:

1. **Trap types**: DRAKVUF supports several trap types:
   - **Breakpoints**: Intercept execution at specific addresses
   - **Memory access**: Monitor reads/writes to memory regions
   - **Register**: Monitor register changes (CR3, CR4, etc.)
   - **Debug**: Intercept debug exceptions

2. **Trap registration**: Traps are registered using `drakvuf_add_trap()` ([src/libdrakvuf/drakvuf.c:534-576]()), which dispatches to type-specific functions.

3. **Trap lookup**: When events occur, DRAKVUF uses hash tables to quickly find relevant traps:
   - `breakpoint_lookup_pa`: Maps physical addresses to breakpoint structures
   - `breakpoint_lookup_gfn`: Maps guest frame numbers to lists of trapped addresses
   - `memaccess_lookup_gfn`: Maps guest frame numbers to memory access trap structures

4. **Trap callbacks**: When a trap is triggered, its callback function is invoked with context information.

5. **Trap cleanup**: Traps can be removed with `drakvuf_remove_trap()`, which is processed safely outside of callback execution.

Sources: [src/libdrakvuf/drakvuf.c:534-576](), [src/libdrakvuf/vmi.c:334-459]()

## Plugin System

DRAKVUF uses a plugin-based architecture to organize analysis functionality:

```mermaid
classDiagram
    class drakvuf_plugins {
        +drakvuf_t drakvuf
        +output_format_t output
        +os_t os
        +plugins[__DRAKVUF_PLUGIN_LIST_MAX]
        +start(plugin_id, options)
        +stop(plugin_id)
    }
    
    class plugin {
        <<interface>>
        +plugin(drakvuf_t, output_format_t)
        +~plugin()
        +start()
        +stop()
    }
    
    class syscalls {
        +syscalls(drakvuf_t, syscalls_config*, output_format_t)
        +start()
        +stop()
    }
    
    class filetracer {
        +filetracer(drakvuf_t, filetracer_config*, output_format_t)
        +start()
        +stop()
    }
    
    class procmon {
        +procmon(drakvuf_t, procmon_config*, output_format_t)
        +start()
        +stop()
    }
    
    drakvuf_plugins "1" --> "*" plugin : manages
    plugin <|-- syscalls : implements
    plugin <|-- filetracer : implements
    plugin <|-- procmon : implements
```

The plugin system operates as follows:

1. **Plugin management**: The `drakvuf_plugins` class manages the lifecycle of all plugins ([src/plugins/plugins.cpp:153-158]()).

2. **Plugin initialization**: Plugins are started with the `start()` method, which creates and initializes the appropriate plugin instance based on the plugin ID ([src/plugins/plugins.cpp:158-603]()).

3. **Trap registration**: During initialization, each plugin registers traps to intercept events of interest.

4. **Event processing**: When events occur that match a plugin's registered traps, the plugin's callback function processes the event.

5. **Plugin cleanup**: When DRAKVUF terminates, each plugin's `stop()` method is called to clean up resources.

Sources: [src/plugins/plugins.cpp](), [src/plugins/plugins.h:216-311]()

## Cleanup and Termination

When DRAKVUF terminates, it performs cleanup to release resources:

```mermaid
flowchart TD
    Start["Termination signal/timeout"] --> StopPlugins["Stop plugins"]
    StopPlugins --> CloseDrakvuf["drakvuf_close()"]
    CloseDrakvuf --> CloseVMI["close_vmi()"]
    CloseVMI --> FreeResources["Free resource lists"]
    FreeResources --> ResumeVM["Resume VM (if not paused)"]
    ResumeVM --> FreeXen["Free Xen interface"]
    FreeXen --> FreeMemory["Free memory"]
    FreeMemory --> End["Exit"]
```

The cleanup process includes:

1. **Plugin cleanup**: Each active plugin's `stop()` method is called.

2. **DRAKVUF cleanup**: The `drakvuf_close()` function ([src/libdrakvuf/drakvuf.c:123-184]()) is called to clean up the DRAKVUF instance.

3. **VMI cleanup**: The VMI resources are released through `close_vmi()` ([src/libdrakvuf/vmi.c]()).

4. **Resource cleanup**: Various resource lists and hash tables are freed.

5. **VM state**: The VM is resumed if the `pause` parameter is false.

6. **Memory cleanup**: All allocated memory is freed.

Sources: [src/libdrakvuf/drakvuf.c:123-184](), [src/main.cpp:125-136]()

## Summary

The DRAKVUF program flow follows a clear lifecycle:

1. **Initialization**: Parse arguments, initialize core components and VMI, and start plugins.
2. **Event Loop**: Poll for events, dispatch to handlers, and invoke plugin callbacks.
3. **Trap System**: Register and execute traps for various event types.
4. **Plugin Management**: Start, use, and stop plugins as needed.
5. **Cleanup**: Release resources and terminate cleanly.

This architecture provides a flexible framework for dynamic malware analysis through virtual machine introspection, allowing easy extension through the plugin system.

Sources: [src/main.cpp](), [src/libdrakvuf/drakvuf.c](), [src/libdrakvuf/vmi.c](), [src/plugins/plugins.cpp]()

---

# Page: Virtual Machine Introspection

# Virtual Machine Introspection

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitmodules](.gitmodules)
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

</details>



Virtual Machine Introspection (VMI) is a fundamental technology in DRAKVUF that enables monitoring and analysis of guest virtual machines from the hypervisor level. This page explains how DRAKVUF implements VMI to gain visibility into guest operating systems without installing agents or modifying the guest environment.

For details about the specific trap mechanisms used with VMI, see [Trap System](#2.3). For information about how OS-specific operations are abstracted, see [OS Abstraction Layer](#2.4).

## Core Principles of VMI

Virtual Machine Introspection operates on the principle of examining guest VM memory and execution from the hypervisor's privileged position. DRAKVUF uses LibVMI as its VMI engine, which enables:

1. Reading memory from guest VM physical or virtual addresses
2. Setting event callbacks on specific memory access, breakpoints, or register changes
3. Monitoring process creation, thread execution, and system calls
4. Inspecting kernel and user-mode data structures

The key advantage of VMI is that it runs completely outside the guest, making it resistant to evasion techniques that target in-guest security tools.

Sources: [src/libdrakvuf/vmi.c]()), [src/libdrakvuf/libdrakvuf.h]())

## VMI Architecture in DRAKVUF

```mermaid
graph TD
    subgraph "Hypervisor Layer"
        XEN["Xen Hypervisor"]
        ALTP2M["ALTP2M Views"]
        SLAT["SLAT - Second Level Address Translation"]
    end
    
    subgraph "DRAKVUF Core"
        LIBDRAKVUF["libdrakvuf"]
        LIBVMI["LibVMI"]
        EVENTS["Event System"]
        TRAP["Trap System"]
    end
    
    subgraph "VM Memory Access"
        PHYS["Physical Memory Access"]
        VIRT["Virtual Memory Access"]
        CACHE["VMI Cache"]
        DTB["Page Tables (DTB)"]
    end
    
    subgraph "OS Specifics"
        WINVMI["Windows VMI Interface"]
        LINVMI["Linux VMI Interface"]
        PROFILES["Rekall/Volatility Profiles"]
    end
    
    XEN --> SLAT
    XEN --> ALTP2M
    LIBVMI --> XEN
    LIBDRAKVUF --> LIBVMI
    LIBVMI --> PHYS
    LIBVMI --> VIRT
    VIRT --> DTB
    LIBVMI --> CACHE
    EVENTS --> TRAP
    LIBDRAKVUF --> EVENTS
    LIBDRAKVUF --> TRAP
    PROFILES --> WINVMI
    PROFILES --> LINVMI
    WINVMI --> LIBDRAKVUF
    LINVMI --> LIBDRAKVUF
```

The VMI architecture in DRAKVUF consists of multiple layers that work together to provide introspection capabilities. At the lowest level, the Xen hypervisor provides mechanisms like Second Level Address Translation (SLAT) and alternate p2m (ALTP2M) views that enable memory introspection. DRAKVUF uses LibVMI to interact with these hypervisor features, abstracting the complexities of memory access.

Sources: [src/libdrakvuf/drakvuf.c:233-245]()), [src/libdrakvuf/vmi.c:117-126]()), [src/libdrakvuf/vmi.h]()), [src/libdrakvuf/private.h:170-180]())

## Memory Access Mechanisms

DRAKVUF provides several methods for accessing guest VM memory:

| Access Type | Description | Use Cases |
|-------------|-------------|-----------|
| Physical Address | Direct access to guest physical memory | Raw memory inspection, bypassing address translation |
| Virtual Address | Resolves guest virtual addresses using page tables | Process memory, data structures |
| Kernel Symbol | Resolves addresses from kernel symbols | Finding kernel structures |
| Process-specific | Memory access in process context | User-mode data inspection |

Memory access in DRAKVUF is handled through functions that abstract the underlying LibVMI calls:

```mermaid
flowchart TD
    A["drakvuf_read_addr()"] --> B["vmi_read_addr()"]
    C["drakvuf_read_unicode()"] --> D["drakvuf_read_unicode_common()"]
    E["drakvuf_read_unicode_va()"] --> F["vmi_read_unicode_str_va()"]
    G["Access Context\n(VMI_TM_PROCESS_DTB)"] --> H["Page Table Translation"]
    H --> I["Physical Memory Access"]
```

Page table lookups are performed automatically by LibVMI when using virtual addresses, with the appropriate directory table base (DTB) value for process context.

Sources: [src/libdrakvuf/libdrakvuf.h:461-464]()), [src/libdrakvuf/vmi.c:622-631]())

## Event-Based Introspection

DRAKVUF's VMI system uses an event-based approach to monitor guest activity. Events are registered with the VMI subsystem and callbacks are triggered when specific conditions occur:

| Event Type | Trigger Mechanism | Usage |
|------------|-------------------|-------|
| Memory Access | EPT violation | Monitor memory reads/writes/executes |
| Breakpoint | INT3 instruction | Function/syscall hooking |
| Register | MSR/CR3/CR4 change | Process context switches, paging changes |
| Debug | Hardware debug exception | Hardware breakpoints |
| CPUID | CPUID instruction | Intercept CPU identification |

```mermaid
sequenceDiagram
    participant VM as Guest VM
    participant Xen as Xen Hypervisor
    participant LIBVMI as LibVMI
    participant CB as DRAKVUF Callback
    
    VM->>Xen: Memory Access/INT3/CR3 change
    Xen->>LIBVMI: Event Notification
    LIBVMI->>CB: vmi_event_callback
    CB->>LIBVMI: Process Event (Trap Handler)
    LIBVMI->>Xen: Response (Continue/Singlestep)
    Xen->>VM: Resume Execution
```

When an event triggers, DRAKVUF receives a callback and populates a `drakvuf_trap_info_t` structure with information about the current execution context, including process data, register state, and memory access details.

Sources: [src/libdrakvuf/vmi.c:633-798]()), [src/libdrakvuf/libdrakvuf.h:223-241]())

## Memory View Management with ALTP2M

DRAKVUF uses Xen's alternate p2m (ALTP2M) technology to create different views of memory for introspection. This allows for efficient memory monitoring without modifying guest memory.

```mermaid
graph TD
    subgraph "ALTP2M Views"
        VIEW0["View 0 (Normal)"]
        VIEW1["View 1 (Shadow)"]
        VIEWRX["View RX (Read/Execute)"]
    end
    
    subgraph "Memory Pages"
        ORIG["Original Page"]
        SHADOW["Shadow Copy"]
        EMPTY["Empty Page"]
    end
    
    VIEW0 --> ORIG
    VIEW1 --> SHADOW
    VIEWRX --> ORIG
    
    subgraph "Event Triggering"
        ACCESS["Memory Access Event"]
        EXEC["Execution Event"]
    end
    
    VIEW1 -.Triggers.-> ACCESS
    VIEWRX -.Triggers.-> EXEC
```

DRAKVUF maintains multiple views of memory:
- Normal view with unmodified memory
- Shadow view with copy of pages for breakpoints
- RX view for optimized execution monitoring

When a trap is set, DRAKVUF modifies the appropriate view to trigger events on specific conditions, without affecting the guest's original memory.

Sources: [src/libdrakvuf/private.h:183-186]()), [src/libdrakvuf/vmi.c:169-280]())

## Trap System Integration

The VMI subsystem directly supports DRAKVUF's trap system by translating high-level trap concepts into low-level VMI events:

| Trap Type | VMI Mechanism | Implementation |
|-----------|---------------|----------------|
| BREAKPOINT | INT3 instruction | Inserts 0xCC byte at target address in shadow view |
| MEMACCESS | EPT flags | Sets memory access permissions in EPT |
| REGISTER | MSR/CR3/CR4 | Registers event for register access |
| DEBUG | Debug registers | Configures hardware debug events |

```mermaid
flowchart TD
    A["drakvuf_add_trap()"] --> B{"Trap Type?"}
    B -->|"BREAKPOINT"| C["inject_trap_breakpoint()"]
    B -->|"MEMACCESS"| D["inject_trap_mem()"]
    B -->|"REGISTER"| E["inject_trap_reg()"]
    
    C --> F["Resolve Address"]
    F --> G["inject_trap_pa()"]
    G --> H["Insert 0xCC byte"]
    
    D --> I["Set EPT Permissions"]
    E --> J["Register VMI Event"]
    
    H --> K["Set VMI Event Callback"]
    I --> K
    J --> K
```

When a trap is triggered, the VMI event callback handles the event and passes it to the appropriate trap callback registered by DRAKVUF plugins.

Sources: [src/libdrakvuf/vmi.c:127-137]()), [src/libdrakvuf/drakvuf.c:535-571]())

## Process Context Awareness

VMI operations in DRAKVUF are often performed in the context of a specific process, which requires understanding the current execution context and process state.

```mermaid
flowchart TD
    A["Trap Event"] --> B["fill_common_event_trap_info()"]
    B --> C["drakvuf_get_current_process()"]
    B --> D["drakvuf_get_current_attached_process()"]
    C --> E["Process Base Address"]
    D --> F["Attached Process Base"]
    E --> G["drakvuf_get_process_data_priv()"]
    F --> G
    G --> H["Process Name"]
    G --> I["Process PID"]
    G --> J["Thread ID"]
    G --> K["Process Data"]
```

DRAKVUF retrieves process information by traversing kernel data structures in the guest VM, using offsets defined in OS-specific profiles to locate the relevant data.

Sources: [src/libdrakvuf/vmi.c:407-443]()), [src/libdrakvuf/win-processes.c:280-308]())

## VMI Caching Mechanisms

DRAKVUF implements caching to optimize VMI performance:

1. Virtual-to-physical address translations
2. Process IDs and names
3. Symbol resolutions
4. RVA (Relative Virtual Address) translations

These caches are periodically flushed to ensure data consistency when the guest VM state changes:

```c
static inline void flush_vmi(drakvuf_t drakvuf)
{
    drakvuf->flush_counter++;

    if ( !(drakvuf->flush_counter % VMI_FLUSH_RATE) )
    {
        vmi_v2pcache_flush(drakvuf->vmi, ~0ull);
        vmi_pidcache_flush(drakvuf->vmi);
        vmi_rvacache_flush(drakvuf->vmi);
        vmi_symcache_flush(drakvuf->vmi);
        drakvuf->flush_counter = 0;
    }
}
```

The default flush rate is set to 100 operations in the VMI_FLUSH_RATE constant.

Sources: [src/libdrakvuf/vmi.c:129-141]()), [src/libdrakvuf/private.h:144]())

## Operating System Support

VMI operations require understanding the guest OS's internal structures. DRAKVUF handles this through:

1. OS-specific initialization
2. Rekall/Volatility profiles that define structure offsets
3. OS abstraction interfaces

```mermaid
graph TD
    subgraph "OS Detection & Initialization"
        INIT["drakvuf_init_os()"]
        DETECT["vmi_init_os()"]
        WINDOWS["set_os_windows()"]
        LINUX["set_os_linux()"]
    end
    
    subgraph "OS Profiles"
        REKALL["Rekall JSON Profile"]
        VOLATILITY["Volatility Profile"]
        OFFSETS["Structure Offsets"]
        SYMBOLS["Symbol Locations"]
    end
    
    subgraph "OS Interface"
        OSINT["os_interface"]
        WINFUNC["Windows Functions"]
        LINFUNC["Linux Functions"]
    end
    
    INIT --> DETECT
    DETECT --> WINDOWS
    DETECT --> LINUX
    REKALL --> OFFSETS
    VOLATILITY --> OFFSETS
    OFFSETS --> WINDOWS
    OFFSETS --> LINUX
    WINDOWS --> WINFUNC
    LINUX --> LINFUNC
    WINFUNC --> OSINT
    LINFUNC --> OSINT
```

The OS abstraction allows DRAKVUF to provide a unified API for VMI operations regardless of the guest OS type.

Sources: [src/libdrakvuf/drakvuf.c:269-314]()), [src/libdrakvuf/os.h:110-285]())

## Implementation Challenges and Solutions

VMI implementation faces several technical challenges:

1. **Semantic Gap**: Bridging the gap between raw memory and high-level OS constructs
   - Solution: OS profiles with structure definitions

2. **Performance Overhead**: Minimizing performance impact
   - Solution: Caching, selective monitoring, optimized trap placement

3. **Memory View Consistency**: Ensuring consistent memory views
   - Solution: Shadow copies, remapped pages, selective flushing

4. **Process Context Switching**: Tracking current execution context
   - Solution: CR3 register monitoring, thread tracking

5. **Event Handling Race Conditions**: Avoiding race conditions in event handling
   - Solution: Queued event processing, deferred trap removal

Sources: [src/libdrakvuf/vmi.c:182-280]()), [src/libdrakvuf/private.h:195-206]())

## VMI Initialization and Cleanup

DRAKVUF initializes the VMI subsystem during startup and properly cleans it up during shutdown:

```mermaid
sequenceDiagram
    participant MAIN as main()
    participant DRAKVUF as drakvuf_init()
    participant VMI as init_vmi()
    participant LIBVMI as LibVMI
    participant XEN as Xen
    
    MAIN->>DRAKVUF: Initialize DRAKVUF
    DRAKVUF->>VMI: init_vmi()
    VMI->>LIBVMI: vmi_init()
    LIBVMI->>XEN: Setup Xen Interface
    VMI->>LIBVMI: Setup Events
    VMI->>LIBVMI: Setup ALTP2M
    VMI-->>DRAKVUF: Return Status
    
    MAIN->>DRAKVUF: drakvuf_close()
    DRAKVUF->>VMI: close_vmi()
    VMI->>LIBVMI: vmi_destroy()
    LIBVMI->>XEN: Clean Up Resources
```

During initialization, DRAKVUF sets up LibVMI with the appropriate configuration, establishes event callbacks, and prepares the ALTP2M views needed for introspection.

Sources: [src/libdrakvuf/drakvuf.c:185-246]()), [src/libdrakvuf/vmi.h:122-123]())

## Conclusion

Virtual Machine Introspection is the foundation of DRAKVUF's monitoring capabilities. By leveraging LibVMI and Xen's features, DRAKVUF can observe and analyze guest VM behavior without being detected. The VMI subsystem handles the complex tasks of memory access translation, event interception, and operating system abstraction, providing higher-level components with a clean API for security analysis.

---

# Page: Trap System

# Trap System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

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

</details>



The trap system in DRAKVUF forms the core interception mechanism that enables dynamic analysis of guest virtual machines. It provides a framework for intercepting various events in the guest OS, including memory accesses, CPU register operations, breakpoints, and system calls, allowing for sophisticated monitoring and analysis without modifying the guest environment.

## Purpose and Architecture

The trap system allows DRAKVUF to transparently monitor guest OS activities by installing various types of "traps" that get triggered when specific events occur. These traps serve as the foundation for all plugins that need to intercept and analyze guest system behaviors.

```mermaid
flowchart TD
    subgraph "Trap System Architecture"
        AddTrap["drakvuf_add_trap()"]
        RemoveTrap["drakvuf_remove_trap()"]
        TrapRegistry["Trap Registry\n(Hash Tables)"]
        EventHandlers["Event Handlers"]
        Callbacks["User Callbacks"]
        
        AddTrap --> TrapRegistry
        RemoveTrap --> TrapRegistry
        TrapRegistry -- "event triggers" --> EventHandlers
        EventHandlers -- "invoke" --> Callbacks
    end
```

Sources: [src/libdrakvuf/drakvuf.c:585-591]()), [src/libdrakvuf/drakvuf.c:617-622](), [src/libdrakvuf/libdrakvuf.h:183-192]()

## Trap Types

DRAKVUF supports several types of traps, each designed to intercept different kinds of system events:

```mermaid
classDiagram
    class drakvuf_trap {
        trap_type_t type
        callback_function cb
        bool cb_force
        void* data
        union properties
        uint64_t ttl
    }
    
    class BREAKPOINT {
        lookup_type_t lookup_type
        pid/proc/dtb
        module
        addr_type_t addr_type
        rva/addr/symbol
    }
    
    class MEMACCESS {
        addr_t gfn
        vmi_mem_access_t access
        memaccess_type_t type
    }
    
    class REGISTER {
        register_t type
        uint32_t msr
    }
    
    class Other_Types {
        DEBUG
        CPUID
        IO
        CATCHALL_BREAKPOINT
    }
    
    drakvuf_trap <|-- BREAKPOINT
    drakvuf_trap <|-- MEMACCESS
    drakvuf_trap <|-- REGISTER
    drakvuf_trap <|-- Other_Types
```

Sources: [src/libdrakvuf/libdrakvuf.h:183-310](), [src/libdrakvuf/drakvuf.c:534-575]()

1. **Breakpoint Traps (INT3)**: 
   - Injects INT3 instructions at specific memory locations
   - Can target specific processes, kernel code, or modules
   - The most commonly used trap type for function hooking

2. **Memory Access Traps**:
   - Monitors memory pages for read/write/execute access
   - Can be configured for PRE or POST interception
   - Used for monitoring memory operations without modifying code

3. **Register Traps**:
   - Monitors CPU register access (CR3, CR4, MSR)
   - CR3 traps are particularly important for process context tracking
   - MSR traps can be targeted at specific MSR indices

4. **Other Trap Types**:
   - DEBUG: Monitors hardware debug events
   - CPUID: Intercepts CPUID instructions
   - IO: Monitors I/O port operations
   - CATCHALL_BREAKPOINT: Special trap type that catches all breakpoints

Sources: [src/libdrakvuf/libdrakvuf.h:182-192](), [src/libdrakvuf/drakvuf.c:334-533]()

## Trap Registration Process

To intercept system events, plugins must register traps with specific configurations:

```mermaid
sequenceDiagram
    participant Plugin as Plugin
    participant DRAKVUF as DRAKVUF Core
    participant VMI as LibVMI
    participant VM as Guest VM
    
    Plugin->>DRAKVUF: Create trap object
    Plugin->>DRAKVUF: Configure trap properties
    Plugin->>DRAKVUF: Set callback function
    Plugin->>DRAKVUF: drakvuf_add_trap()
    DRAKVUF->>DRAKVUF: Pause VM
    
    alt Breakpoint Trap
        DRAKVUF->>DRAKVUF: inject_trap_breakpoint()
        DRAKVUF->>VMI: Virtual to physical address translation
        DRAKVUF->>VMI: Inject INT3 instruction
    else Memory Access Trap
        DRAKVUF->>DRAKVUF: inject_trap_mem()
        DRAKVUF->>VMI: Set memory access permissions
    else Register Trap
        DRAKVUF->>DRAKVUF: inject_trap_reg()
        DRAKVUF->>VMI: Register event handler
    end
    
    DRAKVUF->>DRAKVUF: Store trap in registry
    DRAKVUF->>DRAKVUF: Resume VM
    DRAKVUF-->>Plugin: Return success/failure
```

Sources: [src/libdrakvuf/drakvuf.c:534-591](), [src/libdrakvuf/vmi.c:377-460]()

The trap registration process includes the following steps:

1. Create a `drakvuf_trap_t` structure and set its type and properties
2. Define a callback function to be called when the trap is triggered
3. Call `drakvuf_add_trap()` to register the trap
4. DRAKVUF pauses the VM, injects the trap using the appropriate method, and then resumes the VM
5. The trap is stored in internal data structures for later lookup when events occur

Different trap types have specific registration methods:

- **Breakpoint traps** require address resolution based on lookup type (kernel, PID, process name, etc.)
- **Memory access traps** require a guest frame number (GFN) and access type (read/write/execute)
- **Register traps** simply register for specific register events (CR3, CR4, MSR)

Sources: [src/libdrakvuf/drakvuf.c:335-457]()

## Internal Trap Storage

DRAKVUF maintains several data structures to efficiently store and look up traps:

```mermaid
flowchart TD
    subgraph "Trap Internal Data Structures"
        direction LR
        subgraph "Type-Based Lists"
            CR3["CR3 List"]
            CR4["CR4 List"]
            Debug["Debug List"]
            CPUID["CPUID List"]
            IO["IO List"]
            MSR["MSR List"]
            CatchAll["Catchall Breakpoint List"]
        end
        
        subgraph "Hash Tables"
            BP_PA["breakpoint_lookup_pa\n(PA → breakpoint)"]
            BP_GFN["breakpoint_lookup_gfn\n(GFN → trap locations)"]
            BP_TRAP["breakpoint_lookup_trap\n(trap → breakpoint)"]
            MEM_GFN["memaccess_lookup_gfn\n(GFN → memaccess)"]
            MEM_TRAP["memaccess_lookup_trap\n(trap → memaccess)"]
        end
        
        Trap["New Trap"] --> |"Register"| TypeList["Type-Based List"]
        Trap --> |"Register"| HashTable["Hash Table"]
    end
```

Sources: [src/libdrakvuf/private.h:236-248](), [src/libdrakvuf/drakvuf.c:534-591]()

The internal data structures include:

1. **Type-based GSLists**: `cr3`, `cr4`, `debug`, `cpuid`, `io`, `msr`, `catchall_breakpoint`
   - Allow quick iteration through all traps of a specific type
   - Used by event handlers to find relevant traps when an event occurs

2. **Lookup Hash Tables**:
   - `breakpoint_lookup_pa`: Maps physical addresses to breakpoint structures
   - `breakpoint_lookup_gfn`: Maps guest frame numbers to lists of trap locations
   - `breakpoint_lookup_trap`: Maps trap pointers to breakpoint structures
   - `memaccess_lookup_gfn`: Maps guest frame numbers to memory access structures
   - `memaccess_lookup_trap`: Maps trap pointers to memory access structures

3. **Wrapper Structures**:
   - `struct breakpoint`: Contains physical address and guard traps
   - `struct memaccess`: Contains GFN and access information
   - `struct wrapper`: Generic container for trap-related information

These data structures enable efficient lookup of traps when events occur, allowing DRAKVUF to quickly find and call the appropriate callbacks.

Sources: [src/libdrakvuf/private.h:236-248](), [src/libdrakvuf/private.h:282-305]()

## Trap Event Handling

When an event occurs in the guest VM that matches a registered trap, the following process takes place:

```mermaid
sequenceDiagram
    participant VM as Guest VM
    participant VMI as LibVMI
    participant Handler as Event Handler
    participant DRAKVUF as DRAKVUF Core
    participant Plugin as Plugin Callback
    
    VM->>VMI: Event occurs (INT3, memory access, etc.)
    VMI->>Handler: Call appropriate event handler
    
    alt Breakpoint Event
        VMI->>Handler: int3_cb()
        Handler->>DRAKVUF: Look up trap by physical address
    else Memory Access Event
        VMI->>Handler: pre_mem_cb()/post_mem_cb()
        Handler->>DRAKVUF: Look up trap by GFN
    else Register Event
        VMI->>Handler: cr3_cb()/cr4_cb()/etc.
        Handler->>DRAKVUF: Find matching traps
    end
    
    DRAKVUF->>DRAKVUF: Create trap_info structure
    DRAKVUF->>DRAKVUF: Fill process information
    
    loop For each matching trap
        DRAKVUF->>Plugin: Call trap callback
        Plugin-->>DRAKVUF: Return response (continue/skip/modify)
    end
    
    DRAKVUF->>DRAKVUF: Process trap removals (if any)
    DRAKVUF->>VM: Continue execution (possibly with modifications)
```

Sources: [src/libdrakvuf/vmi.c:633-788](), [src/libdrakvuf/vmi.c:446-621](), [src/libdrakvuf/vmi.c:800-891]()

The event handling process involves:

1. The VM event is caught by LibVMI and dispatched to the appropriate event handler
2. The event handler looks up registered traps for the event using the internal data structures
3. For each matching trap, a `drakvuf_trap_info_t` structure is created with event information
4. The trap's callback function is called with the trap information
5. The callback can analyze the event, modify registers, skip instructions, etc.
6. After all callbacks are processed, any requested trap removals are handled
7. VM execution continues based on the event response

Special handling is required for certain trap types:

- **Breakpoint traps**: Require single-stepping over the original instruction
- **Memory access traps**: Can be PRE (before access) or POST (after access)
- **CR3 traps**: Used for process context switching detection

Sources: [src/libdrakvuf/vmi.c:165-179](), [src/libdrakvuf/vmi.c:633-788](), [src/libdrakvuf/vmi.c:446-621]()

## Advanced Trap Features

The trap system includes several advanced features for more sophisticated monitoring:

1. **TTL-based Trap Lifecycle Management**:
   - Traps can have a Time-To-Live (TTL) value
   - The TTL decreases with each event, and the trap is removed when it reaches zero
   - Used to prevent "API hammering" and limit resource usage

2. **Alternate p2m Views**:
   - DRAKVUF uses alternate p2m (altp2m) views for trap implementation
   - Allows for efficient switching between original memory and "trapped" memory
   - Enables transparent monitoring without modifying the guest's primary memory view

3. **Process Context Filtering**:
   - Traps can be process-aware, only triggering for specific processes
   - Enables targeted monitoring of specific applications
   - Implemented through CR3 register monitoring

4. **Memory Remapping**:
   - For breakpoints, DRAKVUF creates shadow copies of memory pages
   - Allows for maintaining both the original page and a modified page with INT3
   - Provides transparent breakpoint handling

Sources: [src/libdrakvuf/libdrakvuf.h:243-309](), [src/libdrakvuf/vmi.c:165-369]()

## Trap System in the DRAKVUF Architecture

The trap system sits at the heart of DRAKVUF, connecting higher-level plugins with the low-level VMI functionality:

```mermaid
flowchart TD
    subgraph "DRAKVUF Architecture"
        User[User/Command Line] --> Plugins[Plugin System]
        Plugins --> TrapSystem["Trap System"]
        TrapSystem --> LibVMI[LibVMI]
        LibVMI --> Hypervisor[Xen Hypervisor]
        Hypervisor --> GuestVM[Guest VM]
        
        subgraph "Trap System Components"
            TrapReg["Trap\nRegistration"]
            TrapStorage["Trap\nStorage"]
            EventHandling["Event\nHandling"]
            CallbackExec["Callback\nExecution"]
        end
        
        TrapSystem --- TrapReg
        TrapSystem --- TrapStorage
        TrapSystem --- EventHandling
        TrapSystem --- CallbackExec
    end
```

Sources: [src/libdrakvuf/drakvuf.c:534-591](), [src/libdrakvuf/vmi.c]()

The trap system provides the critical link between high-level analysis needs and low-level VM introspection capabilities, allowing plugins to focus on analysis logic while the trap system handles the complexities of event interception.

## Summary

The DRAKVUF trap system is a sophisticated event interception framework that enables transparent monitoring of guest VM execution. By supporting various trap types and providing efficient event handling mechanisms, it forms the foundation for DRAKVUF's dynamic analysis capabilities.

Key aspects of the trap system include:

1. Multiple trap types for different interception needs (breakpoints, memory access, registers)
2. Efficient trap registration and lookup mechanisms
3. Comprehensive event handling with rich contextual information
4. Advanced features like TTL-based lifecycle management and process context filtering

This system enables developers to build sophisticated analysis plugins on top of a robust and efficient interception framework, making DRAKVUF a powerful tool for dynamic malware analysis and system monitoring.

---

# Page: OS Abstraction Layer

# OS Abstraction Layer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/libdrakvuf/libdrakvuf.h](src/libdrakvuf/libdrakvuf.h)
- [src/libdrakvuf/linux-exports.c](src/libdrakvuf/linux-exports.c)
- [src/libdrakvuf/linux-offsets-map.h](src/libdrakvuf/linux-offsets-map.h)
- [src/libdrakvuf/linux-offsets.h](src/libdrakvuf/linux-offsets.h)
- [src/libdrakvuf/linux-processes.c](src/libdrakvuf/linux-processes.c)
- [src/libdrakvuf/linux.c](src/libdrakvuf/linux.c)
- [src/libdrakvuf/linux.h](src/libdrakvuf/linux.h)
- [src/libdrakvuf/os.c](src/libdrakvuf/os.c)
- [src/libdrakvuf/os.h](src/libdrakvuf/os.h)
- [src/libdrakvuf/win-offsets-map.h](src/libdrakvuf/win-offsets-map.h)
- [src/libdrakvuf/win-offsets.h](src/libdrakvuf/win-offsets.h)
- [src/libdrakvuf/win-processes.c](src/libdrakvuf/win-processes.c)
- [src/libdrakvuf/win.c](src/libdrakvuf/win.c)
- [src/libdrakvuf/win.h](src/libdrakvuf/win.h)
- [src/plugins/procmon/linux.cpp](src/plugins/procmon/linux.cpp)
- [src/plugins/procmon/linux.h](src/plugins/procmon/linux.h)
- [src/plugins/procmon/private.h](src/plugins/procmon/private.h)

</details>



The OS Abstraction Layer in DRAKVUF provides a unified interface for interacting with different guest operating systems (primarily Windows and Linux). This layer abstracts away operating system-specific details, allowing the core components and plugins to work seamlessly with multiple guest OS types without code duplication or conditional logic.

## Architecture Overview

The OS Abstraction Layer sits between DRAKVUF's core components and the operating system-specific implementations. It provides a consistent API for operations such as process enumeration, memory access, and symbol resolution, regardless of the underlying guest OS.

```mermaid
flowchart TD
    subgraph "DRAKVUF Core"
        Main["main.cpp"]
        DrakCore["drakvuf_c Core"]
        Plugins["Plugin System"]
    end
    
    subgraph "OS Abstraction Layer"
        OSInterface["os_interface_t Structure<br>Unified API for OS Operations"]
        OSInit["OS Initialization"]
    end
    
    subgraph "OS-Specific Implementations"
        Win["Windows Implementation<br>(win.c, win-processes.c)"]
        Linux["Linux Implementation<br>(linux.c, linux-processes.c)"]
    end
    
    subgraph "Memory Introspection"
        LibVMI["LibVMI"]
        Xen["Xen Hypervisor"]
    end
    
    Main --> DrakCore
    DrakCore --> Plugins
    DrakCore --> OSInterface
    OSInit --> Win
    OSInit --> Linux
    OSInterface --> Win
    OSInterface --> Linux
    Win --> LibVMI
    Linux --> LibVMI
    LibVMI --> Xen
```

Sources: [src/libdrakvuf/os.h](), [src/libdrakvuf/os.c](), [src/libdrakvuf/win.c](), [src/libdrakvuf/linux.c]()

## Interface Structure

The OS Abstraction Layer is built around the `os_interface_t` structure, which contains function pointers for all supported OS operations. This structure is initialized during DRAKVUF startup with the appropriate implementation based on the detected guest OS.

```mermaid
classDiagram
    class os_interface_t {
        +get_current_process()
        +get_current_thread()
        +get_process_name()
        +get_process_pid()
        +get_module_list()
        +get_module_base_addr()
        +enumerate_processes()
        +kernel_symbol_to_va()
        +is_process()
        +is_thread()
        +get_current_thread_id()
        +get_thread_previous_mode()
        +get_module_list_wow()
        +find_process()
        +get_process_dtb()
        +get_process_data()
        +enumerate_drivers()
        +...many more methods()
    }
    
    class win_implementation {
        +win_get_current_process()
        +win_get_current_thread()
        +win_get_process_name()
        +...Windows-specific implementations()
    }
    
    class linux_implementation {
        +linux_get_current_process()
        +linux_get_current_thread()
        +linux_get_process_name()
        +...Linux-specific implementations()
    }
    
    os_interface_t --> win_implementation : Windows guest
    os_interface_t --> linux_implementation : Linux guest
```

Sources: [src/libdrakvuf/os.h:110-328]()

The `os_interface_t` structure contains over 90 function pointers that cover operations such as:

- Process management (getting/enumerating processes, retrieving process information)
- Thread management (current thread, thread IDs, thread state)
- Memory management (address translation, memory access)
- Module enumeration (listing loaded modules/drivers)
- Symbol resolution (finding function addresses)
- File operations (file handles, paths)
- Object management (handles, object types)

## Initialization

During startup, DRAKVUF identifies the guest OS type and initializes the OS Abstraction Layer accordingly by calling either `set_os_windows()` or `set_os_linux()`, which populate the `os_interface_t` structure with the appropriate OS-specific functions.

```c
// Simplified initialization process
bool drakvuf_init_os(drakvuf_t drakvuf)
{
    os_t os = vmi_get_ostype(drakvuf->vmi);
    
    switch (os) {
        case VMI_OS_WINDOWS:
            return set_os_windows(drakvuf);
        case VMI_OS_LINUX:
            return set_os_linux(drakvuf);
        default:
            return false;
    }
}
```

Additionally, OS-specific offsets are loaded from the Rekall/Volatility profile JSON file using functions like `fill_kernel_offsets()` and `fill_kernel_bitfields()`.

Sources: [src/libdrakvuf/os.c:116-144]()

## OS-Specific Implementation: Windows

The Windows implementation relies on knowledge of Windows kernel structures to navigate memory and extract information about processes, threads, and modules.

### Key Data Structures

The Windows implementation uses offsets to access fields within key kernel structures:

- **EPROCESS**: Process objects (`_EPROCESS`)
- **KTHREAD**: Thread objects (`_KTHREAD`)
- **PEB**: Process Environment Block
- **LDR_DATA_TABLE_ENTRY**: Module information
- **MMVAD**: Virtual Address Descriptors for memory regions

These offsets are defined in `win-offsets.h` and populated from the Rekall profile.

### Example: Process Enumeration in Windows

In Windows, process enumeration involves walking the doubly-linked list of `_EPROCESS` structures starting from the `PsInitialSystemProcess` kernel symbol.

```mermaid
flowchart LR
    PsInit["PsInitialSystemProcess"] --> EP1["EPROCESS #1"]
    EP1 --> EP2["EPROCESS #2"]
    EP2 --> EP3["EPROCESS #3"]
    EP3 --> EPn["EPROCESS #n"]
    EPn --> PsInit
    
    subgraph "EPROCESS Structure"
        Tasks["ActiveProcessLinks"]
        PID["UniqueProcessId"]
        Name["ImageFileName"]
        DTB["DirectoryTableBase"]
        Modules["PEB->Ldr->InLoadOrderModuleList"]
    end
```

Sources: [src/libdrakvuf/win-processes.c:832-979](), [src/libdrakvuf/win-offsets.h:112-290]()

## OS-Specific Implementation: Linux

The Linux implementation similarly relies on knowledge of Linux kernel structures to access process, thread, and module information.

### Key Data Structures

The Linux implementation uses these key kernel structures:

- **task_struct**: Process/thread information
- **mm_struct**: Memory management information
- **vm_area_struct**: Virtual memory areas
- **file**: File objects
- **dentry**: Directory entries

These offsets are defined in `linux-offsets.h` and populated from the Rekall profile.

### Example: Process Enumeration in Linux

In Linux, process enumeration involves either walking the task list or parsing the process IDs from the `/proc` directory.

```mermaid
flowchart LR
    Init["init_task"] --> Task1["task_struct #1"]
    Task1 --> Task2["task_struct #2"]
    Task2 --> Task3["task_struct #3"]
    Task3 --> Taskn["task_struct #n"]
    Taskn --> Init
    
    subgraph "task_struct"
        Tasks["tasks"]
        PID["pid"]
        TGID["tgid"]
        Comm["comm (name)"]
        MM["mm (memory)"]
        FS["fs (files)"]
    end
```

Sources: [src/libdrakvuf/linux-processes.c](), [src/libdrakvuf/linux-offsets.h]()

## Usage Pattern

The OS Abstraction Layer is used consistently throughout DRAKVUF. The typical usage pattern involves:

1. Getting a reference to the DRAKVUF instance
2. Calling the generic functions from `libdrakvuf.h`
3. The internal implementation delegates to the OS-specific functions

This pattern allows plugins and core components to work with either OS without modification.

### Example Code Pattern

```c
// Get process name (works for both Windows and Linux)
char* process_name = drakvuf_get_process_name(drakvuf, process_base, false);

// Internally, this calls either:
// - win_get_process_name() for Windows guests
// - linux_get_process_name() for Linux guests
```

## OS Abstraction in Action

The following table illustrates some common operations and how they are implemented in both Windows and Linux:

| Operation | Windows Implementation | Linux Implementation |
|-----------|------------------------|----------------------|
| Get current process | Reads current thread from KPCR/PRCB and follows KTHREAD.Process | Reads current task from per-CPU variable or stack |
| Get process name | Reads EPROCESS.ImageFileName | Reads task_struct.comm |
| Get process PID | Reads EPROCESS.UniqueProcessId | Reads task_struct.pid |
| Enumerate modules | Walks PEB.Ldr.InLoadOrderModuleList | Parses /proc/[pid]/maps or walks task_struct.mm.mmap |
| Get symbol address | Uses PDB information, follows exports | Uses kallsyms information |
| Get thread info | Reads KTHREAD structure | Reads task_struct (threads are just processes in Linux) |

Sources: [src/libdrakvuf/os.c:156-747]()

## Cross-OS Plugin Development

When developing plugins for DRAKVUF, developers can use the OS Abstraction Layer to create plugins that work with both Windows and Linux guests. However, some operations may be OS-specific and require conditional logic.

```mermaid
flowchart TD
    Plugin["Plugin Code"] --> OSAbstraction["OS Abstraction Layer API"]
    OSAbstraction --> CommonOps["Common Operations<br>(get_process, get_pid, etc.)"]
    OSAbstraction --> SpecificOps["OS-Specific Operations"]
    
    CommonOps --> WinImpl["Windows Implementation"]
    CommonOps --> LinuxImpl["Linux Implementation"]
    
    SpecificOps --> WinOnly["Windows-Only Features<br>(Registry, Services, etc.)"]
    SpecificOps --> LinuxOnly["Linux-Only Features<br>(proc filesystem, syscalls, etc.)"]
```

For example, the `procmon` plugin uses different callbacks and extraction methods depending on the OS, but the high-level goal (monitoring process creation/termination) is the same.

Sources: [src/plugins/procmon/linux.cpp](), [src/plugins/procmon/private.h]()

## Conclusion

The OS Abstraction Layer is a critical component of DRAKVUF that enables cross-OS compatibility. By providing a unified interface for OS operations, it allows the core components and plugins to work with different guest operating systems using the same code. This design makes DRAKVUF highly extensible and capable of supporting diverse environments.

For more information about how this layer interacts with the Virtual Machine Introspection system, see [Virtual Machine Introspection](#2.2). For details on how the trap system leverages the OS Abstraction Layer to place breakpoints, see [Trap System](#2.3).

---

# Page: Xen Interaction

# Xen Interaction

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [.gitmodules](.gitmodules)
- [src/Makefile.am](src/Makefile.am)
- [src/exitcodes.h](src/exitcodes.h)
- [src/libdrakvuf/Makefile.am](src/libdrakvuf/Makefile.am)
- [src/plugins/plugin_utils_check.cpp](src/plugins/plugin_utils_check.cpp)
- [src/xen_helper/Makefile.am](src/xen_helper/Makefile.am)
- [src/xen_helper/private.h](src/xen_helper/private.h)
- [src/xen_helper/xen_helper.c](src/xen_helper/xen_helper.c)
- [src/xen_helper/xen_helper.h](src/xen_helper/xen_helper.h)

</details>



## Purpose and Scope

This document details how DRAKVUF interacts with the Xen hypervisor to manage virtual machines and perform virtual machine introspection (VMI). The Xen helper module provides an abstraction layer that simplifies communication with the Xen hypervisor, enabling DRAKVUF to control VM execution, access VM memory, and monitor system events.

For information about the overall DRAKVUF architecture, see [Architecture](#1.1). For details on the Virtual Machine Introspection mechanics, see [Virtual Machine Introspection](#2.2).

## Xen Interface Overview

DRAKVUF relies on the Xen hypervisor as its foundation for virtualization and introspection capabilities. The Xen helper module (`xen_helper`) provides a clean API for DRAKVUF to interact with Xen without directly handling the complexities of the hypervisor interfaces.

```mermaid
flowchart TD
    subgraph "DRAKVUF System"
        drakvuf["drakvuf_c\nCore Orchestration"]
        libdrakvuf["libdrakvuf\nVM Introspection Layer"]
        xen_helper["xen_helper\nXen Abstraction Layer"]
    end
    
    subgraph "Xen Libraries"
        xenctrl["libxenctrl\nVM Control Operations"]
        xenlight["libxenlight\nHigher-level VM Management"]
        xentoollog["libxentoollog\nLogging Infrastructure"]
        xenfmem["libxenforeignmemory\nGuest Memory Access"]
    end
    
    subgraph "Hypervisor"
        xen["Xen Hypervisor"]
    end
    
    subgraph "Virtual Machines"
        vm["Guest VM"]
    end
    
    drakvuf --> libdrakvuf
    libdrakvuf --> xen_helper
    xen_helper --> xenctrl
    xen_helper --> xenlight
    xen_helper --> xentoollog
    xen_helper --> xenfmem
    xenctrl & xenlight & xentoollog & xenfmem --> xen
    xen --> vm
```

Sources: [src/xen_helper/xen_helper.c:119-195](), [src/xen_helper/private.h:110-116](), [src/Makefile.am:164-165](), [src/libdrakvuf/Makefile.am:155]()

## Xen Interface Structure

The Xen helper module dynamically loads Xen libraries at runtime and wraps their functionality in a unified API. The central structure `xen_interface_t` maintains all necessary handles and connections to the Xen hypervisor.

```mermaid
classDiagram
    class xen_interface_t {
        xc_interface* xc
        libxl_ctx* xl_ctx
        xentoollog_logger* xl_logger
        xc_evtchn* evtchn
        int evtchn_fd
        xenforeignmemory_handle* fmem
        struct xenlibwrapper xlw
    }
    
    class xenlibwrapper {
        void* xc_handle
        void* xtl_handle
        void* xl_handle
        void* xfm_handle
        function_pointers[]
    }
    
    xen_interface_t --> xenlibwrapper : contains
```

Sources: [src/xen_helper/private.h:280-292](), [src/xen_helper/private.h:144-278]()

### Key Components

| Component | Description |
|-----------|-------------|
| `xc` | Main interface for Xen Control operations (libxenctrl) |
| `xl_ctx` | Xen Light context for higher-level management operations |
| `xl_logger` | Logger interface for Xen operations |
| `evtchn` | Event channel interface for VM events |
| `fmem` | Foreign memory interface for accessing VM memory |
| `xlw` | Wrapper structure containing dynamically loaded function pointers |

Sources: [src/xen_helper/private.h:280-292]()

## Interface Initialization and Cleanup

DRAKVUF initializes the Xen interface by dynamically loading the required libraries and establishing connections to the Xen hypervisor.

```mermaid
sequenceDiagram
    participant DRAKVUF as "DRAKVUF Core"
    participant Helper as "xen_helper"
    participant Libs as "Xen Libraries"
    participant Xen as "Xen Hypervisor"
    
    DRAKVUF->>Helper: xen_init_interface()
    Helper->>Libs: dlopen("libxenctrl.so")
    Helper->>Libs: Load control functions
    Helper->>Libs: dlopen("libxentoollog.so")
    Helper->>Libs: dlopen("libxenlight.so")
    Helper->>Libs: dlopen("libxenforeignmemory.so")
    Helper->>Xen: Open interfaces
    Helper-->>DRAKVUF: Return xen_interface_t
    
    Note over DRAKVUF,Helper: When finished
    
    DRAKVUF->>Helper: xen_free_interface()
    Helper->>Xen: Close interfaces
    Helper->>Libs: Unload libraries
```

Sources: [src/xen_helper/xen_helper.c:119-204](), [src/xen_helper/xen_helper.c:206-231]()

### Initialization Process

The initialization function performs these steps:
1. Allocates memory for the interface structure
2. Loads the `libxenctrl.so` library and resolves its functions
3. Opens the Xen control interface
4. Loads the `libxentoollog.so` library and creates a logger
5. Loads the `libxenlight.so` library and initializes its context
6. Sets up an event channel for VM events
7. Optionally loads the `libxenforeignmemory.so` library for memory access

Sources: [src/xen_helper/xen_helper.c:119-195]()

### Cleanup Process

The cleanup function reverses the initialization by:
1. Freeing the libxl context
2. Destroying the logger
3. Closing the Xen control interface and event channel
4. Closing the foreign memory interface if it exists
5. Unloading all dynamically loaded libraries
6. Freeing the interface structure

Sources: [src/xen_helper/xen_helper.c:206-231]()

## Domain Management Functions

The Xen helper provides functions to manage VM domains, including obtaining information, pausing, and resuming execution.

### Domain Information

The `xen_get_dom_info` function retrieves domain information given either a domain name or ID:

```mermaid
flowchart TD
    start["xen_get_dom_info()"]
    parse["Parse input as domain ID"]
    name_to_id["Convert name to domain ID\nusing libxl_name_to_domid()"]
    id_to_name["Get domain name from ID\nusing libxl_domid_to_name()"]
    info["Get domain info using\nxc_domain_getinfolist()"]
    return["Return domain ID and name"]
    
    start --> parse
    parse -->|Success| info --> id_to_name --> return
    parse -->|Failure| name_to_id --> return
```

Sources: [src/xen_helper/xen_helper.c:243-286]()

### Execution Control

DRAKVUF can pause and resume VM execution using the following functions:

- `xen_pause`: Increments Xen's pause count for the specified domain
- `xen_resume`: Decrements the pause count, resuming when it reaches zero
- `xen_force_resume`: Forces a domain to resume by repeatedly calling unpause until it's no longer paused

These functions are crucial for creating consistent memory snapshots during analysis.

Sources: [src/xen_helper/xen_helper.c:304-331]()

## VCPU Context Manipulation

DRAKVUF can read and modify the state of virtual CPUs (VCPUs) through the Xen hypervisor:

- `xen_get_vcpu_ctx`: Retrieves the current VCPU context (registers, flags, etc.)
- `xen_set_vcpu_ctx`: Updates the VCPU context

This allows DRAKVUF to inspect and modify the execution state of the guest VM.

Sources: [src/xen_helper/xen_helper.c:390-398]()

## Memory Management

The Xen helper provides functions for memory management operations:

- `xen_get_maxmemkb`: Gets the maximum memory allocation for a domain
- `xen_set_maxmemkb`: Sets the maximum memory allocation for a domain
- `xen_decrease_reservation`: Removes a page from a domain's memory allocation
- `xen_populate_physmap`: Adds a page to a domain's memory allocation

These functions enable DRAKVUF to manage memory resources for VM operations.

Sources: [src/xen_helper/xen_helper.c:288-301](), [src/xen_helper/xen_helper.c:400-408]()

## Extended Page Tables and altp2m

DRAKVUF heavily relies on Xen's alternate p2m (altp2m) feature for its stealthy introspection capabilities. The `xen_set_altp2m_params` function configures a domain to use the external mode of altp2m:

```mermaid
flowchart TD
    start["xen_set_altp2m_params()"]
    get_param["Get current altp2m parameter"]
    check{"Is altp2m set to\nXEN_ALTP2M_external?"}
    set_param["Set altp2m parameter to\nXEN_ALTP2M_external"]
    return_success["Return success"]
    return_failure["Return failure"]
    
    start --> get_param
    get_param -->|Success| check
    get_param -->|Failure| return_failure
    check -->|Yes| return_success
    check -->|No| set_param
    set_param -->|Success| return_success
    set_param -->|Failure| return_failure
```

Sources: [src/xen_helper/xen_helper.c:347-369]()

## Intel Processor Trace Support

The Xen helper includes functions for Intel Processor Trace (IPT), which provides execution tracing capabilities:

- `xen_enable_ipt`: Enables IPT for a specific VCPU
- `xen_disable_ipt`: Disables IPT for a VCPU
- `xen_get_ipt_offset`: Gets the current offset in the trace buffer
- `xen_set_ipt_option`/`xen_get_ipt_option`: Configure IPT options

This functionality is conditionally compiled based on the `ENABLE_IPT` flag.

Sources: [src/xen_helper/xen_helper.c:411-553]()

## QEMU Monitor Commands

The Xen helper provides a function to send commands to QEMU's monitor interface, which allows for additional control of VMs:

```c
int xen_send_qemu_monitor_command(xen_interface_t* xen, domid_t domID, const char* command_line, char** output)
```

This enables DRAKVUF to interact with QEMU features not directly exposed through Xen.

Sources: [src/xen_helper/xen_helper.c:334-345]()

## Integration with DRAKVUF

The Xen helper module is integrated into DRAKVUF's architecture as follows:

```mermaid
flowchart LR
    subgraph "Core Components"
        drakvuf["drakvuf (executable)"]
        libdrakvuf["libdrakvuf.la"]
        xen_helper["libxenhelper.la"]
    end
    
    subgraph "Plugin System"
        plugins["libdrakvufplugins.la"]
    end
    
    subgraph "Auxiliary Components"
        injector["libinjector.la"]
        usermode["libusermode.la"]
        hook["libhook.la"]
    end
    
    drakvuf --> libdrakvuf
    drakvuf --> xen_helper
    drakvuf --> plugins
    drakvuf --> injector
    drakvuf --> usermode
    drakvuf --> hook
    
    libdrakvuf --> xen_helper
```

The `xen_helper` library is a dependency of `libdrakvuf` and is directly linked to the main DRAKVUF executable, showing its central role in the architecture.

Sources: [src/Makefile.am:164-165](), [src/libdrakvuf/Makefile.am:155]()

## Xen Version Detection

DRAKVUF can detect the running Xen hypervisor version using the `xen_version` function, which reads the minor version number from `/sys/hypervisor/version/minor`. This allows DRAKVUF to adapt its behavior based on the Xen version.

Sources: [src/xen_helper/xen_helper.c:371-388]()

## Summary

The Xen helper module provides DRAKVUF with a clean, abstracted interface to the Xen hypervisor, enabling:

1. VM control (pause, resume, VCPU manipulation)
2. Memory introspection via altp2m
3. Execution tracing via Intel PT
4. Memory management operations
5. Dynamic loading of Xen libraries

This abstraction layer allows the rest of DRAKVUF to interact with VMs without dealing with the complexities of the Xen API directly, providing a foundation for the advanced VMI capabilities of the system.

---

# Page: Injection System

# Injection System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/drakvuf.cpp](src/drakvuf.cpp)
- [src/drakvuf.h](src/drakvuf.h)
- [src/libinjector/injector.c](src/libinjector/injector.c)
- [src/libinjector/injector_stack.c](src/libinjector/injector_stack.c)
- [src/libinjector/libinjector.h](src/libinjector/libinjector.h)
- [src/libusermode/running.cpp](src/libusermode/running.cpp)
- [src/libusermode/uh-private.hpp](src/libusermode/uh-private.hpp)
- [src/libusermode/userhook.cpp](src/libusermode/userhook.cpp)
- [src/libusermode/userhook.hpp](src/libusermode/userhook.hpp)
- [src/libusermode/userhook_inject.cpp](src/libusermode/userhook_inject.cpp)
- [src/libusermode/userhook_pf.cpp](src/libusermode/userhook_pf.cpp)

</details>



The DRAKVUF Injection System enables researchers to inject and execute code within guest virtual machines for dynamic analysis. This system provides mechanisms for launching applications, injecting code, and hooking user-mode functions to monitor and intercept application behavior. For information on hooking at the user-mode level specifically, see [User-Mode Hooking](#3.2).

## Overview

The Injection System consists of two primary components:

1. **Process Injection Library (libinjector)**: Handles code injection and process creation within guest VMs
2. **User-Mode Hooking (libusermode)**: Manages the interception of function calls in userspace applications

Both components enable powerful analysis capabilities through virtualization-based introspection, allowing DRAKVUF to manipulate and monitor guest applications with minimal footprint.

Sources:
- [src/libinjector/libinjector.h:119-213]()
- [src/libusermode/userhook.hpp:105-244]()

## System Architecture

```mermaid
flowchart TD
    subgraph "DRAKVUF Core"
        DrakvufCore["drakvuf_c"] --> LibVMI["LibVMI\nVM Memory Introspection"]
        DrakvufCore --> LibDrakvuf["libdrakvuf\nOS Operations"]
    end
    
    subgraph "Injection System"
        InjectionLib["libinjector\nProcess Injection"] --> InjMethods["Injection Methods\n- CreateProc\n- ShellExec\n- ShellCode\n- WriteFile\n- Others"]
        UserHooking["libusermode\nUserMode Hooks"] --> HookManager["Hook Management\n- DLL Detection\n- Function Interception"]
    end
    
    subgraph "Guest VM"
        TargetProc["Target Process"]
        DLLs["DLLs"]
        Functions["Functions"]
    end
    
    DrakvufCore --> InjectionLib
    DrakvufCore --> UserHooking
    InjectionLib --> TargetProc
    UserHooking --> DLLs
    DLLs --> Functions
    UserHooking -.-> Functions

    Plugins["DRAKVUF Plugins"] --> InjectionLib
    Plugins --> UserHooking
```

The Injection System serves as a bridge between DRAKVUF's analysis capabilities and the guest VM's processes. It leverages VMI (Virtual Machine Introspection) primitives to manipulate memory and execution context within the guest.

Sources:
- [src/drakvuf.h:125-182]()
- [src/drakvuf.cpp:105-455]()
- [src/libinjector/injector.c:105-214]()

## Injection Methods

The Injection System supports various methods to introduce code into a guest VM:

| Method | Description | Operating Systems |
|--------|-------------|-------------------|
| CreateProc | Creates a new process using OS APIs | Windows |
| ShellExec | Executes using ShellExecute API | Windows |
| ShellCode | Injects and executes raw shellcode | Windows |
| ReadFile | Reads file contents from the guest | Windows |
| WriteFile | Writes file contents to the guest | Windows |
| ExecProc | Executes a process | Linux |
| TerminateProc | Terminates a running process | Windows |
| ExitThread | Terminates a specific thread | Windows |

The appropriate method is selected based on the analysis requirements and guest OS.

```mermaid
flowchart LR
    start["inject_cmd()"] --> detect["Detect OS Type"]
    detect --> winOS{"Windows?"}
    winOS -->|Yes| winInject["injector_start_app_on_win()"]
    winOS -->|No| linuxCheck{"Linux?"}
    linuxCheck -->|Yes| linuxInject["injector_start_app_on_linux()"]
    linuxCheck -->|No| unsupported["Unsupported OS"]
    
    winInject --> method{"Injection Method"}
    method -->|"CREATEPROC"| createProc["Create Process"]
    method -->|"SHELLEXEC"| shellExec["Shell Execute"]
    method -->|"SHELLCODE"| shellCode["Inject Shellcode"]
    method -->|"WRITE_FILE"| writeFile["Write File"]
    
    linuxInject --> linuxMethod{"Injection Method"}
    linuxMethod -->|"EXECPROC"| execProc["Execute Process"]
    
    createProc --> complete["Return Status"]
    shellExec --> complete
    shellCode --> complete
    writeFile --> complete
    execProc --> complete
    unsupported --> complete
```

Sources:
- [src/libinjector/libinjector.h:133-156]()
- [src/libinjector/injector.c:110-213]()
- [src/drakvuf.cpp:369-408]()

## Process Injection Workflow

The process injection workflow in DRAKVUF follows these steps:

1. **Request Initialization**: A component (typically a plugin) requests injection by calling `inject_cmd()`
2. **Method Selection**: The appropriate injection method is selected based on the parameters provided
3. **Parameter Preparation**: Arguments and data for the injected code are prepared
4. **Stack Setup**: A stack frame is created for the injected code
5. **Execution**: The code is injected and executed within the guest VM
6. **Monitoring**: The system monitors for completion or failure
7. **Cleanup**: Resources are freed once the injection completes

During injection, DRAKVUF carefully manages the guest VM's state to ensure stability and proper execution.

Sources:
- [src/drakvuf.cpp:369-408]()
- [src/libinjector/injector_stack.c:116-742]()

## Stack Manipulation

A critical aspect of the injection process is stack manipulation to set up function calls within the guest VM. DRAKVUF handles both 32-bit and 64-bit application stacks, respecting the calling conventions for each architecture:

```mermaid
flowchart TD
    setup["setup_stack()"] --> detect{"Detect Architecture"}
    detect -->|32-bit| setup32["setup_stack_32()"]
    detect -->|64-bit| setup64["setup_stack_64()"]
    
    setup32 --> placeArgs32["Place arguments on stack\n(right-to-left)"]
    placeArgs32 --> saveRet32["Save return address"]
    saveRet32 --> growStack32["Adjust stack pointer"]
    
    setup64 --> firstFour["First 4 args in registers\n(rcx, rdx, r8, r9)"]
    firstFour --> restOnStack["5+ args on stack"]
    restOnStack --> homingSpace["Allocate homing space"]
    homingSpace --> saveRet64["Save return address"]
    saveRet64 --> growStack64["Adjust stack pointer"]
```

The stack manipulation code carefully handles different types of arguments, including:
- Integers
- Strings
- Structures
- Arrays

Each type requires specific handling to ensure proper placement on the stack or in registers.

Sources:
- [src/libinjector/injector_stack.c:116-742]()
- [src/libinjector/libinjector.h:186-235]()

## User-Mode Hooking

The User-Mode Hooking component allows DRAKVUF to intercept function calls within userspace applications. The system works by:

1. Observing when DLLs are loaded into a process through system calls like `NtMapViewOfSection` or `NtProtectVirtualMemory`
2. Identifying target DLLs and functions to hook
3. Installing breakpoints at the function entry points
4. Intercepting calls to these functions and executing custom callbacks

### DLL Monitoring and Hook Installation

```mermaid
sequenceDiagram
    participant VM as Guest VM
    participant System as System Call Trap
    participant DLLHook as DLL Hook Logic
    participant VMI as VMI Layer
    
    VM->>System: NtMapViewOfSection or NtProtectVirtualMemory
    System->>DLLHook: Notify DLL mapping
    DLLHook->>VMI: Get MMVAD info for DLL
    VMI-->>DLLHook: Return MMVAD info
    DLLHook->>DLLHook: Check if DLL is of interest
    
    alt DLL is interesting
        DLLHook->>VMI: Resolve export table
        VMI-->>DLLHook: Return export info
        DLLHook->>VMI: Translate function symbols
        VMI-->>DLLHook: Return function addresses
        DLLHook->>VMI: Install breakpoints
        DLLHook->>DLLHook: Mark DLL as hooked
    end
```

The user-mode hooking system employs two different approaches to ensure the target functions are accessible:

1. **Page-Fault-Based Method**: Triggers page faults to force loading of memory pages containing the target functions
2. **Injection-Based Method**: Uses memory copying functions to ensure the target code is loaded and accessible

Sources:
- [src/libusermode/userhook.cpp:105-992]()
- [src/libusermode/userhook_inject.cpp:105-262]()
- [src/libusermode/userhook_pf.cpp:105-217]()

### Hook Activation Flow

When a hooked function is called in the guest VM, the following sequence occurs:

1. The breakpoint at the function entry triggers a VM exit
2. DRAKVUF captures the event and identifies the corresponding hook
3. The registered callback is executed with context information
4. The callback can inspect and potentially modify function arguments
5. Execution is resumed, potentially with modified behavior

This mechanism provides visibility into application behavior and enables sophisticated analysis techniques.

Sources:
- [src/libusermode/uh-private.hpp:105-315]()
- [src/libusermode/userhook.cpp:150-467]()

## Injection System API

The Injection System exposes several key APIs for other components to leverage:

### Process Injection API

```c
// Main function to start an application in the guest VM
injector_status_t injector_start_app(
    drakvuf_t drakvuf,              // DRAKVUF instance
    vmi_pid_t pid,                  // Target process ID
    uint32_t tid,                   // Target thread ID (optional)
    const char* app,                // Command/application to run
    const char* cwd,                // Working directory
    injection_method_t method,      // Injection method
    output_format_t format,         // Output format
    const char* binary_path,        // Path for binary (if needed)
    const char* target_process,     // Target process name
    bool break_loop_on_detection,   // Break on detection flag
    injector_t* injector_to_be_freed, // Injector to be freed
    bool global_search,             // Global search flag
    bool wait_for_exit,             // Wait for exit flag
    int args_count,                 // Argument count
    const char* args[],             // Arguments array
    vmi_pid_t* injected_pid         // Resulting injected PID
);

// Terminate a process in the guest VM
void injector_terminate(
    drakvuf_t drakvuf,
    vmi_pid_t injection_pid,
    uint32_t injection_tid,
    vmi_pid_t pid
);
```

### User-Mode Hooking API

```c
// Register a usermode callback for hooking
void drakvuf_register_usermode_callback(
    drakvuf_t drakvuf,
    usermode_cb_registration* reg
);

// Request a hook on a function in a DLL
bool drakvuf_request_usermode_hook(
    drakvuf_t drakvuf,
    const dll_view_t* dll,
    const plugin_target_config_entry_t* target,
    callback_t callback,
    void* extra
);

// Hook a function in a running process
void drakvuf_request_userhook_on_running_process(
    drakvuf_t drakvuf,
    addr_t target_process,
    const std::string& dll_name,
    const std::string& func_name,
    callback_t cb,
    void* extra
);
```

Sources:
- [src/libinjector/libinjector.h:250-279]()
- [src/libusermode/userhook.hpp:240-270]()
- [src/drakvuf.cpp:369-408]()

## High-Level Integration

The Injection System is integrated with the main DRAKVUF component through the `drakvuf_c` class, which provides high-level methods:

```mermaid
classDiagram
    class drakvuf_c {
        +inject_cmd()
        +write_file()
        +exit_thread()
        +terminate()
        +loop()
        +pause()
        +resume()
    }
    
    class libinjector {
        +injector_start_app()
        +injector_terminate()
        +injector_exitthread()
    }
    
    class userhook {
        +request_usermode_hook()
        +register_plugin()
        +is_supported()
    }
    
    drakvuf_c --> libinjector: uses
    drakvuf_c --> userhook: uses
```

The main `drakvuf_c` class handles timeouts, error conditions, and the integration of the Injection System with the rest of DRAKVUF.

Sources:
- [src/drakvuf.h:125-182]()
- [src/drakvuf.cpp:369-455]()

## Usage Considerations

When using the Injection System, consider the following:

1. **OS Compatibility**: Different injection methods have different OS compatibility. Always check if your target method is supported on the guest OS.

2. **Architecture Support**: The user-mode hooking system has some limitations based on guest architecture, particularly for 32-bit systems.

3. **Stability Impact**: Injecting code and hooking functions can impact guest stability. Use appropriate error handling and timeouts.

4. **Execution Context**: Be aware of the execution context in which injected code runs, particularly regarding privileges and access rights.

5. **Timing**: DLL hooks may not be active immediately after the DLL is loaded. There's a process to ensure the target functions are properly accessible before hooks can be placed.

Sources:
- [src/libusermode/userhook.cpp:848-868]()
- [src/libinjector/injector.c:128-166]()

## Conclusion

The DRAKVUF Injection System provides powerful capabilities for dynamic analysis through process injection and user-mode function hooking. By leveraging virtual machine introspection techniques, it enables researchers to:

1. Launch applications within the guest VM
2. Inject custom code into running processes
3. Monitor and intercept function calls in userspace applications
4. Manipulate execution and data for analysis purposes

This functionality forms a core part of DRAKVUF's analysis capabilities, enabling sophisticated dynamic analysis of guest systems with minimal footprint and high stealth.

---

# Page: Process Injection

# Process Injection

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/drakvuf.cpp](src/drakvuf.cpp)
- [src/drakvuf.h](src/drakvuf.h)
- [src/libinjector/injector.c](src/libinjector/injector.c)
- [src/libinjector/injector_stack.c](src/libinjector/injector_stack.c)
- [src/libinjector/libinjector.h](src/libinjector/libinjector.h)
- [src/libinjector/private.h](src/libinjector/private.h)

</details>



Process Injection in DRAKVUF enables dynamic code injection into guest virtual machines for malware analysis and monitoring. This system allows DRAKVUF to start new processes, inject shellcode, read and write files, and terminate processes within the guest VM - all from the hypervisor level without being detected by the guest.

For information about user-mode hooking, which works in conjunction with process injection, see [User-Mode Hooking](#3.2).

## Overview

The Process Injection system is implemented in the `libinjector` library, which provides a cross-platform interface for injecting code and processes into both Windows and Linux guest operating systems. This capability is central to DRAKVUF's dynamic analysis functionality, allowing it to execute test binaries and monitor their behavior using the various monitoring plugins.

```mermaid
flowchart TD
    subgraph "DRAKVUF Core"
        DrakvufC["drakvuf_c class"]
        CoreFunctions["Core Injection Functions"]
    end
    
    subgraph "libinjector"
        InjectorAPI["Public API"]
        WinImpl["Windows Implementation"]
        LinuxImpl["Linux Implementation"]
        StackManip["Stack Manipulation"]
        ArgHandling["Argument Handling"]
    end
    
    subgraph "Guest VM"
        WinGuest["Windows Guest"]
        LinuxGuest["Linux Guest"]
        InjectProc["Injected Process"]
    end
    
    DrakvufC -->|"inject_cmd()"| CoreFunctions
    CoreFunctions -->|"injector_start_app()"| InjectorAPI
    
    InjectorAPI --> WinImpl
    InjectorAPI --> LinuxImpl
    
    WinImpl -->|"Uses"| StackManip
    LinuxImpl -->|"Uses"| StackManip
    WinImpl -->|"Uses"| ArgHandling
    LinuxImpl -->|"Uses"| ArgHandling
    
    WinImpl -->|"Injects into"| WinGuest
    LinuxImpl -->|"Injects into"| LinuxGuest
    
    WinGuest --- InjectProc
    LinuxGuest --- InjectProc
```

Sources: [src/libinjector/injector.c:110-166](), [src/drakvuf.cpp:369-408]()

## Injection Methods

DRAKVUF supports multiple injection methods to accommodate different scenarios and requirements:

| Method | Description | OS Support |
|--------|-------------|------------|
| `CREATEPROC` | Create a new process | Windows |
| `TERMINATEPROC` | Terminate an existing process | Windows |
| `EXITTHREAD` | Exit a specific thread | Windows |
| `SHELLEXEC` | Execute command using ShellExecute | Windows |
| `SHELLCODE` | Inject and execute arbitrary shellcode | Windows |
| `READ_FILE` | Read file contents from guest filesystem | Windows |
| `WRITE_FILE` | Write file contents to guest filesystem | Windows |
| `EXECPROC` | Execute a new process | Linux |

Sources: [src/libinjector/libinjector.h:141-156](), [src/libinjector/injector.c:189-213]()

## Core Architecture

The Process Injection system is structured with a clear separation between the public API, OS-specific implementations, and the supporting mechanisms for stack and memory manipulation.

```mermaid
classDiagram
    class "injector_t" {
        <<opaque structure>>
    }
    
    class "injection_method_t" {
        <<enum>>
        INJECT_METHOD_CREATEPROC
        INJECT_METHOD_TERMINATEPROC
        INJECT_METHOD_EXITTHREAD
        INJECT_METHOD_SHELLEXEC
        INJECT_METHOD_SHELLCODE
        INJECT_METHOD_READ_FILE
        INJECT_METHOD_WRITE_FILE
        INJECT_METHOD_EXECPROC
    }
    
    class "injector_status_t" {
        <<enum>>
        INJECTOR_FAILED
        INJECTOR_FAILED_WITH_ERROR_CODE
        INJECTOR_SUCCEEDED
        INJECTOR_TIMEOUTED
    }
    
    class "argument" {
        uint32_t type
        uint32_t size
        uint64_t data_on_stack
        const void* data
    }
    
    class "Public API" {
        injector_start_app()
        injector_terminate()
        injector_exitthread()
        setup_stack()
        inject_function_call()
    }
    
    class "drakvuf_c" {
        inject_cmd()
        write_file()
        terminate()
        exit_thread()
    }
    
    "Public API" --> "injector_t"
    "Public API" --> "injection_method_t"
    "Public API" --> "injector_status_t"
    "Public API" --> "argument"
    "drakvuf_c" --> "Public API"
```

Sources: [src/libinjector/libinjector.h:119-156](), [src/drakvuf.h:158-178]()

## Process Injection Workflow

The following diagram shows the typical workflow for injecting and executing a process in a guest VM:

```mermaid
sequenceDiagram
    participant User as "User"
    participant DrakvufC as "drakvuf_c"
    participant Injector as "libinjector"
    participant VMI as "LibVMI"
    participant Guest as "Guest VM"
    
    User->>DrakvufC: inject_cmd(pid, cmd, method)
    DrakvufC->>DrakvufC: startup_timer()
    DrakvufC->>Injector: injector_start_app()
    
    alt Windows Guest
        Injector->>Injector: injector_start_app_on_win()
    else Linux Guest
        Injector->>Injector: injector_start_app_on_linux()
    end
    
    Injector->>VMI: Allocate memory in guest
    Injector->>VMI: Write command/arguments
    Injector->>VMI: Setup stack frame
    Injector->>VMI: Set trap at return address
    Injector->>VMI: Hijack thread execution
    
    VMI->>Guest: Execute injected code
    
    Guest-->>VMI: Trap on completion
    VMI-->>Injector: Notify completion
    Injector-->>DrakvufC: Return status
    DrakvufC-->>User: Return result
```

Sources: [src/drakvuf.cpp:369-408](), [src/libinjector/injector.c:110-166]()

## Stack and Argument Management

One of the most critical aspects of process injection is properly setting up the stack and managing arguments for the injected code. DRAKVUF provides sophisticated mechanisms to handle different types of arguments and properly arrange them according to the target architecture's calling conventions.

### Argument Types

The system supports multiple argument types:

```mermaid
flowchart TD
    subgraph "argument_type_t"
        ARGUMENT_STRING["ARGUMENT_STRING\nFor string data"]
        ARGUMENT_STRUCT["ARGUMENT_STRUCT\nFor structure data"]
        ARGUMENT_INT["ARGUMENT_INT\nFor integer values"]
        ARGUMENT_ARRAY["ARGUMENT_ARRAY\nFor arrays of arguments"]
    end
    
    subgraph "Helper Functions"
        init_argument["init_argument()"]
        init_string_argument["init_string_argument()"]
        init_int_argument["init_int_argument()"]
        init_array_argument["init_array_argument()"]
        init_struct_argument["init_struct_argument()"]
    end
    
    init_argument -->|"Initializes"| ARGUMENT_STRING
    init_argument -->|"Initializes"| ARGUMENT_STRUCT
    init_argument -->|"Initializes"| ARGUMENT_INT
    init_argument -->|"Initializes"| ARGUMENT_ARRAY
    
    init_string_argument -->|"Uses"| init_argument
    init_int_argument -->|"Uses"| init_argument
    init_array_argument -->|"Uses"| init_argument
```

Sources: [src/libinjector/libinjector.h:158-215](), [src/libinjector/injector_stack.c:116-145]()

### Stack Setup

DRAKVUF handles stack setup differently based on the target architecture and operating system:

```mermaid
flowchart TD
    subgraph "setup_stack()"
        setup_stack["setup_stack()"]
        setup_stack_marked["setup_stack_marked()"]
        setup_stack_locked["setup_stack_locked()"]
        setup_stack_marked_locked["setup_stack_marked_locked()"]
    end
    
    subgraph "OS/Architecture Specific"
        setup_stack_32["setup_stack_32()\nFor 32-bit Windows"]
        setup_stack_64["setup_stack_64()\nFor 64-bit Windows"]
        setup_linux_syscall["setup_linux_syscall()\nFor Linux"]
    end
    
    subgraph "Memory Operations"
        place_string_on_stack_32["place_string_on_stack_32()"]
        place_string_on_stack_64["place_string_on_stack_64()"]
        place_struct_on_stack_32["place_struct_on_stack_32()"]
        place_struct_on_stack_64["place_struct_on_stack_64()"]
        place_array_on_addr_32["place_array_on_addr_32()"]
        place_array_on_addr_64["place_array_on_addr_64()"]
    end
    
    setup_stack --> setup_stack_marked
    setup_stack_marked --> setup_stack_marked_locked
    setup_stack_locked --> setup_stack_marked_locked
    
    setup_stack_marked_locked --> setup_stack_32
    setup_stack_marked_locked --> setup_stack_64
    setup_stack_marked_locked --> setup_linux_syscall
    
    setup_stack_32 --> place_string_on_stack_32
    setup_stack_32 --> place_struct_on_stack_32
    setup_stack_64 --> place_string_on_stack_64
    setup_stack_64 --> place_struct_on_stack_64
```

Sources: [src/libinjector/injector_stack.c:449-766]()

## Function Injection

The `inject_function_call` function provides the capability to inject and execute arbitrary functions within a guest VM:

```mermaid
flowchart LR
    subgraph "Function Injection"
        inject_function_call["inject_function_call()"]
    end
    
    subgraph "Supporting Functions"
        setup_stack["setup_stack_marked()"]
        lookup_injection["drakvuf_lookup_injection()"]
        insert_injection["drakvuf_insert_injection()"]
        set_registers["drakvuf_vmi_response_set_gpr_registers()"]
    end
    
    inject_function_call -->|"1. Check for existing injection"| lookup_injection
    inject_function_call -->|"2. Setup stack with arguments"| setup_stack
    inject_function_call -->|"3. Set instruction pointer"| set_registers
    inject_function_call -->|"4. Register injection"| insert_injection
```

Sources: [src/libinjector/injector_stack.c:768-801]()

## Using Process Injection

The main entry point for using process injection is through the `drakvuf_c` class, which provides several methods:

| Method | Description |
|--------|-------------|
| `inject_cmd()` | Injects and executes a command in the guest VM |
| `write_file()` | Writes a file to the guest filesystem |
| `exit_thread()` | Forces a thread to exit in the guest VM |
| `terminate()` | Terminates a process in the guest VM |

Example flow for injecting a command:

1. Call `drakvuf_c::inject_cmd()` with appropriate parameters
2. The function sets up a timeout and calls `injector_start_app()`
3. Based on the guest OS type, either `injector_start_app_on_win()` or `injector_start_app_on_linux()` is called
4. The appropriate method is used to inject the command
5. Control returns to DRAKVUF which waits for completion or timeout

Sources: [src/drakvuf.cpp:369-408](), [src/drakvuf.h:158-178]()

## OS-Specific Considerations

### Windows Injection

Windows injection supports multiple methods and has more complex handling for process creation, thread management, and Windows-specific APIs. The implementation handles specifics of the Windows calling convention and memory layout.

### Linux Injection

Linux injection primarily uses the `EXECPROC` method, which is tailored to Linux's process execution model. It handles Linux's syscall interface and argument passing conventions.

Sources: [src/libinjector/injector.c:110-166](), [src/libinjector/private.h:134-168]()

## Error Handling

The injection system includes robust error handling through status codes and error reporting:

| Status | Description |
|--------|-------------|
| `INJECTOR_SUCCEEDED` | Injection completed successfully |
| `INJECTOR_FAILED` | Injection failed for unspecified reasons |
| `INJECTOR_FAILED_WITH_ERROR_CODE` | Injection failed with a specific error code |
| `INJECTOR_TIMEOUTED` | Injection timed out |

Sources: [src/libinjector/libinjector.h:133-140](), [src/libinjector/private.h:116-125]()

## Integration with DRAKVUF Core

The Process Injection system is tightly integrated with the core DRAKVUF functionality and is essential for many of its dynamic analysis capabilities. It's used by the main `drakvuf_c` class to inject processes and commands into the guest VM, which can then be monitored by the various plugins.

```mermaid
flowchart TD
    subgraph "DRAKVUF Main"
        DrakvufC["drakvuf_c"]
    end
    
    subgraph "Process Injection"
        InjectorLib["libinjector"]
        InjectorAPI["injector_start_app()"]
        InjectorMethods["injection_method_t"]
    end
    
    subgraph "Plugin System"
        PluginSystem["Plugin Framework"]
        Plugins["Analysis Plugins"]
    end
    
    DrakvufC -->|"inject_cmd()"| InjectorLib
    DrakvufC -->|"write_file()"| InjectorLib
    DrakvufC -->|"terminate()"| InjectorLib
    DrakvufC -->|"exit_thread()"| InjectorLib
    
    InjectorLib -->|"Creates"| InjectorAPI
    InjectorAPI -->|"Uses"| InjectorMethods
    
    DrakvufC -->|"Manages"| PluginSystem
    PluginSystem -->|"Uses"| Plugins
    
    InjectorLib -->|"Creates process for analysis"| Plugins
```

Sources: [src/drakvuf.cpp:369-408](), [src/drakvuf.h:158-178]()

---

# Page: User-Mode Hooking

# User-Mode Hooking

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/libusermode/running.cpp](src/libusermode/running.cpp)
- [src/libusermode/uh-private.hpp](src/libusermode/uh-private.hpp)
- [src/libusermode/userhook.cpp](src/libusermode/userhook.cpp)
- [src/libusermode/userhook.hpp](src/libusermode/userhook.hpp)
- [src/libusermode/userhook_inject.cpp](src/libusermode/userhook_inject.cpp)
- [src/libusermode/userhook_pf.cpp](src/libusermode/userhook_pf.cpp)

</details>



## Introduction

DRAKVUF's user-mode hooking system provides a mechanism to monitor and intercept function calls within processes running on guest virtual machines. This feature enables analysis of application behavior by capturing API usage at runtime, which is particularly valuable for malware analysis. Unlike kernel-mode hooking, user-mode hooking operates within the context of specific processes, allowing for targeted analysis of application behavior.

The user-mode hooking system works by detecting when a process loads a DLL, examining the DLL to determine if it contains functions of interest, and then establishing hooks on those functions. When hooked functions are called, callbacks are triggered, allowing plugins to analyze the function calls.

Sources: [src/libusermode/userhook.cpp:105-116]()

## Architecture

### High-Level Design

User-mode hooking in DRAKVUF integrates with the broader virtual machine introspection system, providing a layer for monitoring user-space activity. The system leverages several mechanisms to detect and hook functions in user-mode processes.

**User-Mode Hooking Architecture**
```mermaid
graph TD
    subgraph "Detection Mechanisms"
        NtMap["NtMapViewOfSection Trap"]
        NtProtect["NtProtectVirtualMemory Trap"]
        MmClean["MmCleanProcessAddressSpace Trap<br/>(Cleanup)"]
        MiCOW["MiCopyOnWrite Trap<br/>(Handle Page Duplication)"]
    end

    subgraph "Core Components"
        DLL["DLL Detection & Analysis"]
        Memory["Memory Accessibility<br/>Resolution"]
        Export["Export Table Analysis"]
        Trap["Trap Placement"]
    end

    subgraph "Hook Methods"
        PF["Page Fault Triggering"]
        Injection["Memory Injection<br/>(MmCopyVirtualMemory)"]
    end

    subgraph "Plugins"
        Registry["Plugin Registration"]
        Callbacks["Trap Callbacks"]
    end

    NtMap -->|"Detects new DLLs"| DLL
    NtProtect -->|"Detects new DLLs"| DLL
    DLL -->|"Analyze DLL"| Export
    Export -->|"Functions to hook"| Memory
    Memory -->|"Method 1"| PF
    Memory -->|"Method 2"| Injection
    Memory -->|"Ensure memory<br/>accessibility"| Trap
    MiCOW -->|"Re-establish hooks<br/>after CoW"| Trap
    MmClean -->|"Remove hooks on<br/>process exit"| Trap
    Registry -->|"Register interest<br/>in DLLs/functions"| DLL
    Trap -->|"Function called"| Callbacks
    Callbacks -->|"Process event"| Plugins
```

The system employs two methods for ensuring memory accessibility:

1. **Page Fault Triggering**: Attempts to access memory, causing the OS to load it if not present
2. **Injection Method**: Injects code to call `MmCopyVirtualMemory` to force loading memory pages

Sources: 
- [src/libusermode/userhook.cpp:138-148]() 
- [src/libusermode/userhook.cpp:873-902]()
- [src/libusermode/userhook_pf.cpp:154-217]()
- [src/libusermode/userhook_inject.cpp:168-262]()

### Core Components

```mermaid
classDiagram
    class userhook {
        +offsets[__OFFSET_MAX]
        +plugins : vector~usermode_cb_registration~
        +loaded_dlls : map~pid, vector~dll_t~~
        +proc_ntdll : map~pid, module_context_t~
        +bool injection_mode
        +register_plugin()
        +request_usermode_hook()
        +is_supported()
    }
    
    class dll_t {
        +dll_view_t v
        +vector~hook_target_entry_t~ targets
        +addr_t pf_current_addr
        +addr_t pf_max_addr
        +bool in_progress
    }
    
    class hook_target_entry_t {
        +vmi_pid_t pid
        +target_hook_type type
        +string target_name
        +addr_t target_addr
        +addr_t offset
        +target_hook_state state
        +drakvuf_trap_t* trap
        +callback_t callback
    }
    
    class dll_view_t {
        +addr_t dtb
        +uint32_t tid
        +addr_t real_dll_base
        +mmvad_info_t mmvad
        +bool is_hooked
    }
    
    userhook "1" *-- "many" dll_t : manages
    dll_t "1" *-- "many" hook_target_entry_t : contains
    dll_t *-- dll_view_t : includes
```

- **userhook class**: Central controller for the user-mode hooking system
- **dll_t struct**: Represents a loaded DLL in a process with associated hooks
- **hook_target_entry_t**: Represents a specific function to be hooked
- **dll_view_t**: Public view of DLL information exposed to plugins

Sources:
- [src/libusermode/userhook.hpp:178-197]()
- [src/libusermode/uh-private.hpp:178-210]()
- [src/libusermode/uh-private.hpp:238-293]()

## Hooking Process Flow

The user-mode hooking process involves several stages, from detecting DLL loading to establishing and maintaining hooks.

**Hooking Process**
```mermaid
sequenceDiagram
    participant Process as "Guest Process"
    participant KernelAPI as "Windows Kernel API"
    participant Traps as "DRAKVUF Traps"
    participant UHOOK as "User-Mode Hooking"
    participant VMI as "LibVMI"
    participant Plugin as "Plugin"
    
    Process->>KernelAPI: Load DLL (NtMapViewOfSection)
    KernelAPI->>Traps: Trap triggered
    Traps->>UHOOK: map_view_of_section_hook_cb()
    
    UHOOK->>UHOOK: try_hook_ntdll()
    UHOOK->>VMI: Examine MMVAD entry
    
    opt DLL is of interest
        UHOOK->>UHOOK: create_dll_meta()
        UHOOK->>Plugin: Notify about DLL (pre_cb)
        Plugin->>UHOOK: Request hooks for functions
        
        UHOOK->>UHOOK: perform_hooking()
        
        loop For each memory page
            UHOOK->>VMI: Check memory accessibility
            alt Memory not accessible
                alt Injection Mode
                    UHOOK->>Process: Inject MmCopyVirtualMemory
                else Page Fault Mode
                    UHOOK->>VMI: Request page fault
                    VMI->>Process: Force memory loading
                end
            end
        end
        
        UHOOK->>VMI: resolve_dll_targets()
        UHOOK->>UHOOK: trap_loaded_dll_targets()
        
        loop For each target function
            UHOOK->>VMI: Check function memory
            alt Memory accessible
                UHOOK->>VMI: make_trap()
                note over UHOOK: Hook established
            else Memory not accessible
                UHOOK->>VMI: Request page fault
                VMI->>Process: Force memory loading
                UHOOK->>VMI: make_trap() on retry
            end
        end
        
        UHOOK->>Plugin: Notify hooks established (post_cb)
    end
    
    Process->>KernelAPI: Call hooked function
    KernelAPI->>Traps: Trap triggered
    Traps->>Plugin: Execute callback
```

### DLL Detection and Analysis

The system detects DLL loading through two primary methods:

1. Trapping `NtMapViewOfSection` - Called when mapping a new DLL into memory
2. Trapping `NtProtectVirtualMemory` - Called when changing memory protection, often during DLL loading

When a DLL load is detected, DRAKVUF:
1. Examines the Memory Manager Virtual Address Descriptor (MMVAD) to get DLL information
2. Creates a metadata structure for DLLs of interest (determined by plugins)
3. Analyzes the DLL's export table to find functions to hook

Sources:
- [src/libusermode/userhook.cpp:541-608]() 
- [src/libusermode/userhook.cpp:637-678]()
- [src/libusermode/userhook.cpp:219-302]()

### Memory Accessibility and Function Resolution

Before hooks can be placed, DRAKVUF ensures the DLL's export table and target functions are accessible in memory:

1. Checks if memory pages are loaded
2. If not, uses either page fault triggering or memory injection to load them
3. Resolves function addresses using the export table
4. Places breakpoint traps at the physical addresses of target functions

```
// Two methods for ensuring memory is accessible:

// Method 1: Page fault triggering
if (vmi_request_page_fault(vmi, info->vcpu, dll_meta->pf_current_addr, 0) == VMI_SUCCESS)
{
    // Page fault requested successfully
}

// Method 2: Injection (MmCopyVirtualMemory)
if (inject_copy_memory(plugin, drakvuf, info, info->trap->cb, dll_meta->set_stack_marker(), dll_meta->pf_current_addr, &stack_pointer))
{
    // Memory copy injection requested successfully
}
```

Sources:
- [src/libusermode/userhook_pf.cpp:154-217]()
- [src/libusermode/userhook_inject.cpp:168-262]()
- [src/libusermode/userhook.cpp:349-377]()

### Copy-on-Write Handling

Windows uses Copy-on-Write (CoW) for memory optimization, which can affect established hooks. DRAKVUF handles this by:

1. Monitoring `MiCopyOnWrite` calls
2. Identifying hooks affected by CoW operations
3. Re-establishing hooks on new memory pages after CoW completes

Sources:
- [src/libusermode/userhook.cpp:715-830]()

## API and Integration

### Core API Functions

DRAKVUF provides several API functions for plugins to interact with the user-mode hooking system:

| Function | Description |
|----------|-------------|
| `drakvuf_are_userhooks_supported()` | Checks if user-mode hooking is supported on the current system |
| `drakvuf_register_usermode_callback()` | Registers a plugin to receive notifications about DLLs |
| `drakvuf_request_usermode_hook()` | Requests a hook on a specific function in a DLL |
| `drakvuf_load_dll_hook_config()` | Loads hook configuration from a file |
| `drakvuf_request_userhook_on_running_process()` | Sets a hook on a function in an already running process |
| `drakvuf_stop_userhooks()` | Stops the user-mode hooking subsystem |

Sources:
- [src/libusermode/userhook.hpp:240-271]()
- [src/libusermode/userhook.cpp:978-992]()

### Plugin Integration

Plugins can register with the user-mode hooking system to:

1. Receive notifications when DLLs of interest are loaded
2. Request hooks on specific functions
3. Process callbacks when hooked functions are called

The registration process uses the following structures:

```
struct usermode_cb_registration {
    dll_pre_hook_cb pre_cb;     // Called when DLL is first detected
    dll_post_hook_cb post_cb;   // Called after hooks are established
    void* extra;                // Plugin-specific data
};

// Example hook request
plugin_target_config_entry_t config_entry{
    "dll_name.dll",             // DLL containing the function
    "FunctionToHook",           // Function name to hook
    HOOK_BY_NAME,               // Hook by name (or HOOK_BY_OFFSET)
    callback_function,          // Function to call when hooked function is executed
    argument_printers           // Optional argument formatters
};
```

Sources:
- [src/libusermode/userhook.hpp:198-207]()
- [src/libusermode/userhook.cpp:833-841]()

## Limitations and Compatibility

The user-mode hooking system has certain compatibility restrictions:

1. Not supported on all Windows versions (particularly older versions)
2. In non-injection mode, only supported on 64-bit systems
3. Requires proper handling of page faults and memory accessibility issues

```
// Check for compatibility
if (vmi_get_windows_build_info(vmi, &build) &&
    VMI_OS_WINDOWS_10 == build.version &&
    15063 >= build.buildnumber)
{
    // Unsupported Windows version
}

// Check architecture
if (!g_injection_mode_enabled && pm != VMI_PM_IA32E)
{
    // Unsupported architecture/bitness
}
```

Sources:
- [src/libusermode/userhook.cpp:848-870]()

## Integration with Other DRAKVUF Components

The user-mode hooking system integrates with several other DRAKVUF components:

1. **Plugin System**: Provides the infrastructure for plugins to register and use user-mode hooks
2. **Virtual Machine Introspection (VMI)**: Used for memory access and manipulation
3. **Trap System**: Leverages the trap mechanism to establish hooks and receive callbacks
4. **OS Abstraction Layer**: Relies on OS-specific information to understand process and memory structures

This integration allows for powerful malware analysis by providing visibility into both kernel and user-mode operations.

Sources:
- [src/libusermode/userhook.cpp:833-846]()
- [src/libusermode/userhook.cpp:873-902]()

---

# Page: Plugin System

# Plugin System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [configure.ac](configure.ac)
- [meson.build](meson.build)
- [meson_options.txt](meson_options.txt)
- [src/main.cpp](src/main.cpp)
- [src/plugins/Makefile.am](src/plugins/Makefile.am)
- [src/plugins/meson.build](src/plugins/meson.build)
- [src/plugins/plugins.cpp](src/plugins/plugins.cpp)
- [src/plugins/plugins.h](src/plugins/plugins.h)
- [src/plugins/syscalls/check.cpp](src/plugins/syscalls/check.cpp)
- [src/plugins/syscalls/linux.cpp](src/plugins/syscalls/linux.cpp)
- [src/plugins/syscalls/linux.h](src/plugins/syscalls/linux.h)
- [src/plugins/syscalls/private.h](src/plugins/syscalls/private.h)
- [src/plugins/syscalls/private_2.h](src/plugins/syscalls/private_2.h)
- [src/plugins/syscalls/syscalls.cpp](src/plugins/syscalls/syscalls.cpp)
- [src/plugins/syscalls/syscalls.h](src/plugins/syscalls/syscalls.h)
- [src/plugins/syscalls/win.cpp](src/plugins/syscalls/win.cpp)
- [src/plugins/syscalls/win.h](src/plugins/syscalls/win.h)

</details>



The DRAKVUF Plugin System provides an extensible framework that allows the core DRAKVUF engine to be enhanced with specialized monitoring and analysis capabilities. Plugins are modular components that can register hooks for specific system events and perform custom analysis when those events are triggered. The plugin architecture makes it easy to add new analysis capabilities without modifying the core DRAKVUF code.

For information about creating custom plugins, see [Creating Custom Plugins](#5.3).

## Plugin Architecture Overview

The plugin system is built around a simple but powerful architecture that facilitates adding new capabilities to DRAKVUF through plugin modules.

```mermaid
graph TD
    subgraph "Core Components"
        DrakvufCore["drakvuf_c<br/>Core Orchestration"]
        PluginManager["drakvuf_plugins<br/>Plugin Manager"]
        PluginBase["plugin<br/>Base Class"]
        PluginEnum["drakvuf_plugin_t<br/>Plugin Enumeration"]
        PluginsOpt["plugins_options<br/>Configuration"]
    end
    
    subgraph "Plugin Implementations"
        Syscalls["syscalls"]
        FileTracer["filetracer"]
        ProcMon["procmon"]
        MemDump["memdump"]
        SocketMon["socketmon"]
        ApiMon["apimon"]
        OtherPlugins["Other Plugins..."]
    end
    
    DrakvufCore --> PluginManager
    PluginManager --> PluginBase
    PluginManager --> PluginEnum
    PluginManager --> PluginsOpt
    
    PluginBase --> Syscalls & FileTracer & ProcMon & MemDump & SocketMon & ApiMon & OtherPlugins
```

Sources: [src/plugins/plugins.h:361-391](src/plugins/plugins.h:361-391), [src/plugins/plugins.h:216-263](src/plugins/plugins.h:216-263), [src/plugins/plugins.cpp:153-156](src/plugins/plugins.cpp:153-156)

### Core Components

1. **Plugin Base Class**: All plugins inherit from the abstract `plugin` base class, which defines the common interface and lifecycle methods.
   
2. **Plugin Manager**: The `drakvuf_plugins` class manages the lifecycle of all plugins, handling initialization, start, and stop operations.

3. **Plugin Enumeration**: The `drakvuf_plugin_t` enum provides a comprehensive list of all available plugins in the system.

4. **Configuration System**: The `plugins_options` struct allows for configuring each plugin through command-line arguments.

Sources: [src/plugins/plugins.h:361-391](src/plugins/plugins.h:361-391), [src/plugins/plugins.h:393-405](src/plugins/plugins.h:393-405), [src/plugins/plugins.h:138-214](src/plugins/plugins.h:138-214)

## Plugin Lifecycle

The following sequence diagram illustrates the lifecycle of plugins in DRAKVUF:

```mermaid
sequenceDiagram
    participant User as "User/Command Line"
    participant Main as "main.cpp"
    participant DrakvufPlugins as "drakvuf_plugins"
    participant Plugin as "Plugin Instance"
    participant LibDrakvuf as "libdrakvuf"
    
    User->>Main: Command Line Args
    Main->>DrakvufPlugins: Create(drakvuf, output, os)
    
    loop For each enabled plugin
        Main->>DrakvufPlugins: start(plugin_id, options)
        DrakvufPlugins->>Plugin: Create & Initialize
        Plugin->>LibDrakvuf: Register Traps/Hooks
    end
    
    Note over Main,LibDrakvuf: Event Loop/Analysis Phase
    
    LibDrakvuf-->>Plugin: Event Callbacks
    Plugin-->>DrakvufPlugins: Process & Output Results
    
    Note over Main,LibDrakvuf: Cleanup Phase
    
    Main->>DrakvufPlugins: Cleanup/Shutdown
    loop For each active plugin
        DrakvufPlugins->>Plugin: stop()
        Plugin->>Plugin: stop_impl()
        Plugin->>LibDrakvuf: Unregister Hooks
    end
```

Sources: [src/main.cpp:414-487](src/main.cpp:414-487), [src/plugins/plugins.cpp:158-172](src/plugins/plugins.cpp:158-172), [src/plugins/plugins.h:366-373](src/plugins/plugins.h:366-373)

## Plugin Registration and Configuration

Plugins are registered and configured in the `main.cpp` file through command-line arguments. The configuration options are passed to the plugin system via the `plugins_options` struct.

### Command-Line Arguments

DRAKVUF parses command-line arguments to determine which plugins to enable and their configurations. For example:

- `-a <plugin>`: Activate a specific plugin
- `-x <plugin>`: Disable a specific plugin
- `-o <format>`: Set the output format for all plugins
- Plugin-specific options (e.g., `--procdump-dir <directory>`)

Sources: [src/main.cpp:181-412](src/main.cpp:181-412), [src/main.cpp:637-940](src/main.cpp:637-940)

### Plugin Configuration Structure

The `plugins_options` struct contains various configuration parameters for all plugins:

```
struct plugins_options {
    const char* dump_folder;            // For file extraction plugins
    const char* syscalls_filter_file;   // For syscalls plugin
    bool disable_sysret;                // For syscalls plugin
    const char* tcpip_profile;          // For socketmon plugin
    // Many more plugin-specific options...
}
```

Sources: [src/plugins/plugins.h:138-214](src/plugins/plugins.h:138-214)

## Plugin Implementation Model

The following diagram illustrates how a plugin integrates with the DRAKVUF core system:

```mermaid
flowchart TD
    subgraph "Plugin Implementation"
        PluginClass["Plugin Class<br/>(e.g., syscalls, filetracer)"]
        TrapCallback["Trap Callbacks<br/>Event Handlers"]
        OutputFormat["Formatted Output<br/>Processing Logic"]
    end
    
    subgraph "DRAKVUF Core"
        LibDrakvuf["libdrakvuf"]
        VMI["LibVMI"]
        TrapSystem["Trap System"]
    end
    
    subgraph "Guest VM"
        GuestOS["Guest Operating System"]
        KernelMem["Kernel Memory"]
        UserMem["User Memory"]
        SysCalls["System Calls"]
    end
    
    PluginClass --> TrapCallback
    PluginClass --> OutputFormat
    PluginClass --> LibDrakvuf
    LibDrakvuf --> TrapSystem
    LibDrakvuf --> VMI
    TrapSystem --> VMI
    VMI --> KernelMem
    VMI --> UserMem
    TrapCallback --> SysCalls
    SysCalls --> GuestOS
    GuestOS --> KernelMem
    GuestOS --> UserMem
```

Sources: [src/plugins/syscalls/syscalls.cpp:248-266](src/plugins/syscalls/syscalls.cpp:248-266), [src/plugins/syscalls/win.cpp:143-169](src/plugins/syscalls/win.cpp:143-169)

## Available Plugins

DRAKVUF comes with a wide range of built-in plugins for various analysis tasks. Each plugin focuses on a specific aspect of system monitoring. The availability of plugins depends on build configuration.

| Plugin ID | Name | Purpose | OS Support |
|-----------|------|---------|------------|
| `PLUGIN_SYSCALLS` | syscalls | Monitors system calls | Windows, Linux |
| `PLUGIN_FILETRACER` | filetracer | Tracks file operations | Windows, Linux |
| `PLUGIN_PROCMON` | procmon | Monitors process creation and termination | Windows, Linux |
| `PLUGIN_MEMDUMP` | memdump | Dumps memory regions on specific events | Windows |
| `PLUGIN_SOCKETMON` | socketmon | Monitors network socket activity | Windows |
| `PLUGIN_APIMON` | apimon | Monitors Windows API calls | Windows |
| `PLUGIN_REGMON` | regmon | Monitors registry operations | Windows |
| `PLUGIN_POOLMON` | poolmon | Monitors kernel pool allocations | Windows |
| `PLUGIN_EXMON` | exmon | Monitors Windows exceptions | Windows |
| `PLUGIN_OBJMON` | objmon | Monitors object creation | Windows |

Sources: [src/plugins/plugins.h:216-263](src/plugins/plugins.h:216-263), [src/plugins/plugins.h:313-358](src/plugins/plugins.h:313-358), [src/plugins/Makefile.am:109-425](src/plugins/Makefile.am:109-425)

## Plugin Enablement and Build System

Plugins can be enabled or disabled at build time through configuration options, as well as at runtime through command-line arguments.

### Build-Time Configuration

The build system uses configuration options to determine which plugins to compile:

```
option('plugin-syscalls', type : 'boolean', value : true)
option('plugin-poolmon', type : 'boolean', value : true)
option('plugin-filetracer', type : 'boolean', value : true)
# ...
```

Sources: [meson_options.txt:11-58](meson_options.txt:11-58), [configure.ac:153-602](configure.ac:153-602), [src/plugins/meson.build:11-196](src/plugins/meson.build:11-196)

### Runtime Enablement

At runtime, plugins can be enabled or disabled through command-line arguments:

```cpp
// Enable a specific plugin
static inline bool enable_plugin(char* _optarg, bool* plugin_list, bool* disabled_all)
{
    if (!*disabled_all)
    {
        disable_all_plugins(plugin_list);
        *disabled_all = true;
    }
    for (int i = 0; i < __DRAKVUF_PLUGIN_LIST_MAX; i++)
    {
        if (!strcmp(_optarg, drakvuf_plugin_names[i]))
        {
            plugin_list[i] = true;
            return true;
        }
    }
    return false;
}
```

Sources: [src/main.cpp:143-179](src/main.cpp:143-179), [src/main.cpp:723-730](src/main.cpp:723-730)

## Plugin System Implementation

The plugin system is implemented primarily in `src/plugins/plugins.cpp` and `src/plugins/plugins.h`. The key components are:

### Plugin Base Class

The `plugin` base class defines the interface that all plugins must implement:

```cpp
class plugin
{
public:
    virtual ~plugin() = default;
    bool stop();
    bool is_stopping() const;
    bool is_stopped() const;
protected:
    virtual bool stop_impl() = 0;
private:
    bool m_is_stopping = false;
    bool m_is_stopped = false;
};
```

The key method that derived plugins must implement is `stop_impl()`, which handles the clean shutdown of the plugin.

Sources: [src/plugins/plugins.h:361-391](src/plugins/plugins.h:361-391)

### Plugin Manager

The `drakvuf_plugins` class manages the lifecycle of all plugins:

```cpp
class drakvuf_plugins
{
private:
    drakvuf_t drakvuf;
    output_format_t output;
    os_t os;
    std::array<std::unique_ptr<plugin>, __DRAKVUF_PLUGIN_LIST_MAX> plugins;
public:
    drakvuf_plugins(drakvuf_t drakvuf, output_format_t output, os_t os);
    int start(drakvuf_plugin_t plugin, const plugins_options* config);
    int stop(drakvuf_plugin_t plugin);
};
```

This class provides methods to start and stop individual plugins, and it maintains the array of plugin instances.

Sources: [src/plugins/plugins.h:393-405](src/plugins/plugins.h:393-405), [src/plugins/plugins.cpp:153-156](src/plugins/plugins.cpp:153-156), [src/plugins/plugins.cpp:158-172](src/plugins/plugins.cpp:158-172)

### Example: Syscalls Plugin

The syscalls plugin is a good example of a typical DRAKVUF plugin. It monitors system calls made by processes in the guest VM:

```cpp
class syscalls : public pluginex
{
private:
    std::unique_ptr<syscalls_base> _win_syscalls;
    std::unique_ptr<syscalls_base> _linux_syscalls;

public:
    syscalls(drakvuf_t drakvuf, const syscalls_config* config, output_format_t output);
};
```

The syscalls plugin demonstrates how OS-specific implementations can be encapsulated within a plugin through the use of a common base class.

Sources: [src/plugins/syscalls/syscalls.cpp:260-266](src/plugins/syscalls/syscalls.cpp:260-266), [src/plugins/syscalls/syscalls.h:191-227](src/plugins/syscalls/syscalls.h:191-227)

## Conclusion

The DRAKVUF Plugin System provides a flexible and extensible framework for implementing various analysis capabilities. The architecture allows for easy addition of new plugins and configuration of existing ones. The system supports a wide range of plugins for monitoring different aspects of guest VM behavior, making DRAKVUF a powerful tool for dynamic malware analysis.

---

# Page: Plugin Architecture

# Plugin Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [configure.ac](configure.ac)
- [meson.build](meson.build)
- [meson_options.txt](meson_options.txt)
- [src/main.cpp](src/main.cpp)
- [src/plugins/Makefile.am](src/plugins/Makefile.am)
- [src/plugins/meson.build](src/plugins/meson.build)
- [src/plugins/plugins.cpp](src/plugins/plugins.cpp)
- [src/plugins/plugins.h](src/plugins/plugins.h)
- [src/plugins/procmon/procmon.cpp](src/plugins/procmon/procmon.cpp)
- [src/plugins/procmon/procmon.h](src/plugins/procmon/procmon.h)

</details>



## Purpose and Overview

This document describes the plugin architecture of DRAKVUF, which provides a modular and extensible framework for analyzing guest virtual machines. Plugins are individual analysis modules that can be enabled or disabled independently to monitor specific behaviors in a VM without modifying the core system. For information about specific plugins and their capabilities, see [Plugin System](#4).

The plugin architecture offers a standardized way to:
- Implement new monitoring capabilities
- Register event callbacks with the DRAKVUF core
- Process and report monitoring results
- Manage plugin lifecycle

## Core Plugin Architecture Components

The plugin system consists of several key components that work together to provide an extensible framework:

```mermaid
classDiagram
    class "plugin" {
        +virtual ~plugin()
        +bool stop()
        +bool is_stopping()
        +bool is_stopped()
        #virtual bool stop_impl() = 0
        -bool m_is_stopping
        -bool m_is_stopped
    }
    
    class "drakvuf_plugins" {
        -drakvuf_t drakvuf
        -output_format_t output
        -os_t os
        -std::array<std::unique_ptr<plugin>, __DRAKVUF_PLUGIN_LIST_MAX> plugins
        +drakvuf_plugins(drakvuf_t, output_format_t, os_t)
        +int start(drakvuf_plugin_t, const plugins_options*)
        +int stop(drakvuf_plugin_t)
    }
    
    class "plugins_options" {
        +const char* dump_folder
        +bool dump_modified_files
        +uint32_t fileextractor_timeout
        ... other plugin options ...
    }
    
    class "SpecificPlugin" {
        +SpecificPlugin(drakvuf_t, config, output_format_t)
        +~SpecificPlugin()
        #bool stop_impl()
        -... implementation details ...
    }
    
    plugin <|-- "SpecificPlugin" : inherits
    drakvuf_plugins o-- "plugin" : manages
    drakvuf_plugins ..> "plugins_options" : uses
```

Sources: [src/plugins/plugins.h:361-391](), [src/plugins/plugins.h:393-406](), [src/plugins/plugins.h:137-214]()

### Base Plugin Class

The `plugin` abstract base class provides the common interface for all DRAKVUF plugins, with lifecycle management methods like `stop()`, `is_stopping()`, and `is_stopped()`. Each plugin implementation must override the `stop_impl()` method to handle cleanup operations.

### Plugin Management Class

The `drakvuf_plugins` class manages the collection of plugins, handling:
- Plugin initialization and startup
- Plugin termination
- Plugin interaction with the core DRAKVUF system

### Plugin Configuration

Plugin configurations are passed using the `plugins_options` structure, which contains settings for all potential plugins. Each plugin extracts its relevant configuration parameters during initialization.

## Plugin Enumeration and Registration

DRAKVUF uses an enumeration system to identify and manage plugins:

```mermaid
graph TD
    subgraph "Plugin Enumeration System"
        PluginEnum["enum drakvuf_plugin_t"]
        PluginNames["drakvuf_plugin_names[]"]
        PluginOsSupport["drakvuf_plugin_os_support[][]"]
        PluginArray["plugins[] array"]
    end
    
    subgraph "Plugin Registration Process"
        PluginConfig["plugins_options"]
        PluginStart["drakvuf_plugins::start()"]
        PluginInit["Plugin constructor"]
        PluginHooks["Register hooks/traps"]
    end
    
    PluginEnum --> PluginNames
    PluginEnum --> PluginOsSupport
    PluginEnum --> PluginArray
    
    PluginConfig --> PluginStart
    PluginStart --> PluginInit
    PluginInit --> PluginHooks
```

Sources: [src/plugins/plugins.h:216-263](), [src/plugins/plugins.h:265-311](), [src/plugins/plugins.h:313-358](), [src/plugins/plugins.cpp:152-157](), [src/plugins/plugins.cpp:158-170]()

### Plugin Enumeration

Plugins are defined using the `drakvuf_plugin_t` enumeration in `plugins.h`, which assigns a unique identifier to each plugin. Each plugin has:
- An enum value (e.g., `PLUGIN_SYSCALLS`, `PLUGIN_PROCMON`)
- A name in the `drakvuf_plugin_names` array
- OS support information in the `drakvuf_plugin_os_support` array

### Plugin Registration

The `drakvuf_plugins::start()` method handles plugin registration:
1. Validates that the plugin is supported on the current OS
2. Creates a new instance of the plugin using its specific configuration
3. Stores the plugin instance in the plugins array

## Plugin Lifecycle

The lifecycle of a DRAKVUF plugin follows a consistent pattern:

```mermaid
sequenceDiagram
    participant Main as "main()"
    participant Drakvuf as "drakvuf_c"
    participant PluginMgr as "drakvuf_plugins"
    participant Plugin as "Specific Plugin"
    participant LibDrakvuf as "libdrakvuf"
    
    Main->>Drakvuf: Create and initialize
    Drakvuf->>PluginMgr: Create plugin manager
    
    Main->>PluginMgr: start(plugin_id, options)
    PluginMgr->>Plugin: Create new plugin instance
    Plugin->>LibDrakvuf: Register event callbacks/traps
    
    loop Event Processing
        LibDrakvuf->>Plugin: Invoke callback on event
        Plugin->>PluginMgr: Process and output results
    end
    
    Main->>PluginMgr: stop(plugin_id)
    PluginMgr->>Plugin: stop()
    Plugin->>Plugin: stop_impl()
    Plugin->>LibDrakvuf: Unregister callbacks/traps
    Plugin-->>PluginMgr: Cleanup complete
```

Sources: [src/plugins/plugins.cpp:158-408](), [src/plugins/plugins.h:361-391](), [src/main.cpp:415-499]()

### Initialization

Plugins are initialized when the DRAKVUF main program calls `drakvuf_plugins::start()` with a plugin ID and configuration options. The plugin manager creates the appropriate plugin instance, which then registers its event callbacks with libdrakvuf.

### Execution

During execution, the DRAKVUF core invokes plugin callbacks when relevant events occur in the monitored VM. Plugins process these events and produce output according to their specific monitoring purpose.

### Termination

Plugins are terminated when:
1. The main program requests plugin termination via `drakvuf_plugins::stop()`
2. The `stop()` method on the plugin is called
3. The plugin implements the `stop_impl()` method to handle cleanup tasks

## Plugin Implementation Structure

Creating a new DRAKVUF plugin follows a standard pattern:

```mermaid
classDiagram
    class "plugin" {
        +virtual ~plugin()
        +bool stop()
        +bool is_stopping()
        +bool is_stopped()
        #virtual bool stop_impl() = 0
    }
    
    class "pluginex" {
        +pluginex(drakvuf_t, output_format_t)
        #drakvuf_t drakvuf
        #output_format_t format
        #... common plugin utilities ...
    }
    
    class "CustomPlugin" {
        +CustomPlugin(drakvuf_t, const config*, output_format_t)
        +~CustomPlugin()
        #bool stop_impl()
        -... private members ...
        -... trap callback functions ...
    }
    
    plugin <|-- "pluginex" : inherits
    pluginex <|-- "CustomPlugin" : inherits
```

Sources: [src/plugins/procmon/procmon.h:114-122](), [src/plugins/procmon/procmon.cpp:109-116](), [src/plugins/plugins.h:361-391]()

### Plugin Classes

1. **Base plugin class**: Provides the common interface for all plugins
2. **pluginex class**: Extends the base plugin with commonly used functionality
3. **Specific plugin classes**: Implement the actual monitoring functionality

### OS-Specific Implementation

DRAKVUF supports both Windows and Linux guests. Plugins often implement OS-specific behavior by:

1. Checking the guest OS type
2. Creating the appropriate OS-specific implementation
3. Delegating calls to the OS-specific handler

For example, the process monitor plugin (`procmon`) has separate implementations for Windows (`win_procmon`) and Linux (`linux_procmon`).

## Plugin Registration and Hook Mechanisms

Plugins interact with the guest VM primarily through hooks and traps:

```mermaid
graph TD
    subgraph "Hook Registration Process"
        Plugin["Plugin Instance"] 
        RegisterHook["Register hook/trap"]
        Callback["Define callback function"]
        TrapType["Select trap type"]
    end
    
    subgraph "Trap Types"
        Breakpoint["Memory breakpoint"]
        Syscall["System call hook"]
        RegAccess["Register access"]
        MemAccess["Memory access"]
    end
    
    Plugin --> RegisterHook
    RegisterHook --> TrapType
    RegisterHook --> Callback
    
    TrapType --> Breakpoint
    TrapType --> Syscall
    TrapType --> RegAccess
    TrapType --> MemAccess
```

Sources: [src/plugins/plugins.cpp:158-408]()

### Hook Registration

Plugins register hooks by:
1. Identifying the relevant addresses or events to monitor
2. Creating callback functions to handle these events
3. Registering the callbacks with the DRAKVUF core using functions like `drakvuf_register_trap()`

### Hook Types

DRAKVUF supports several types of hooks:
- Memory breakpoints (for function entry/exit)
- System call hooks
- Register access hooks
- Memory access hooks
- CR3 (context) switches

## Plugin Configuration

Plugins can be configured at both build time and runtime:

### Build-Time Configuration

Plugins can be enabled or disabled at build time through either:
- `configure` options in the Autotools build system:

```bash
./configure --enable-plugin-<name> or --disable-plugin-<name>
```

- `meson` build options:

```bash
meson configure -Dplugin-<name>=true|false
```

Sources: [configure.ac:153-602](), [meson_options.txt:11-58](), [meson.build:11-363]()

### Runtime Configuration

At runtime, plugins are configured through the `plugins_options` structure, which is passed to the plugin during initialization. The main program parses command-line arguments to populate this structure.

## Common Plugin Implementation Pattern

Most plugins in DRAKVUF follow a similar implementation pattern:

1. **Header file** (`plugin_name.h`):
   - Define plugin-specific configuration structure
   - Declare the plugin class inheriting from `plugin` or `pluginex`
   - Declare plugin-specific constants and types

2. **Implementation file** (`plugin_name.cpp`):
   - Implement the constructor, which registers hooks/traps
   - Implement callback functions for the registered hooks
   - Implement the `stop_impl()` method for cleanup

3. **OS-specific files** (if needed):
   - Implement OS-specific behavior in separate classes/files
   - Create appropriate factory methods or conditionals for OS selection

Sources: [src/plugins/procmon/procmon.h:114-122](), [src/plugins/procmon/procmon.cpp:109-116]()

## Summary

The DRAKVUF Plugin Architecture provides a flexible and extensible framework for implementing various VM monitoring capabilities. The architecture follows object-oriented design principles, with a base plugin class, plugin management, and standardized lifecycle and event handling. New plugins can be easily added by following the established patterns, without modifying the core DRAKVUF codebase.

The plugin system is designed to support both Windows and Linux guest operating systems, with appropriate abstractions to handle OS-specific behaviors. Plugins can be configured at both build time and runtime, allowing for flexible deployment and usage scenarios.

---

# Page: System Call Monitoring

# System Call Monitoring

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/plugins/syscalls/check.cpp](src/plugins/syscalls/check.cpp)
- [src/plugins/syscalls/linux.cpp](src/plugins/syscalls/linux.cpp)
- [src/plugins/syscalls/linux.h](src/plugins/syscalls/linux.h)
- [src/plugins/syscalls/private.h](src/plugins/syscalls/private.h)
- [src/plugins/syscalls/private_2.h](src/plugins/syscalls/private_2.h)
- [src/plugins/syscalls/syscalls.cpp](src/plugins/syscalls/syscalls.cpp)
- [src/plugins/syscalls/syscalls.h](src/plugins/syscalls/syscalls.h)
- [src/plugins/syscalls/win.cpp](src/plugins/syscalls/win.cpp)
- [src/plugins/syscalls/win.h](src/plugins/syscalls/win.h)

</details>



System Call Monitoring is a core capability of DRAKVUF that allows for the interception, analysis, and logging of system calls made by processes in guest virtual machines. This functionality is implemented in the syscalls plugin, which supports monitoring system calls in both Windows and Linux environments. For information about more specific monitoring of file operations, see [File Operations Monitoring](#4.3).

## Overview

The syscalls plugin monitors system calls by placing breakpoints at system call entry points in the guest operating system. When a system call is executed, the plugin captures information about the call, including the system call number, arguments, calling process, and return values. This information provides valuable insights into the behavior of processes running in the guest VM and is especially useful for malware analysis.

```mermaid
flowchart TD
    subgraph "Syscalls Plugin Architecture"
        syscalls["syscalls class\nEntry point"]
        base["syscalls_base\nCommon functionality"]
        win["win_syscalls\nWindows implementation"]
        linux["linux_syscalls\nLinux implementation"]
        
        syscalls --> win
        syscalls --> linux
        win --> base
        linux --> base
    end
    
    subgraph "Core Functionality"
        hook["Syscall Table Hooking"]
        extract["Argument Extraction"]
        parse["Argument Parsing"]
        filter["Syscall Filtering"]
        ret["Return Value Tracking"]
    end
    
    win --> hook
    linux --> hook
    hook --> extract
    extract --> parse
    parse --> filter
    filter --> ret
```

Sources: [src/plugins/syscalls/syscalls.h:114-124](), [src/plugins/syscalls/private_2.h:124-150](), [src/plugins/syscalls/syscalls.cpp:260-267]()

## Plugin Architecture

The syscalls plugin is structured to handle the differences between Windows and Linux operating systems while sharing common functionality. The architecture consists of:

1. **syscalls class** - The main plugin entry point that instantiates the appropriate OS-specific implementation
2. **syscalls_base class** - Provides common functionality for both Windows and Linux implementations
3. **win_syscalls class** - Windows-specific implementation for monitoring NT and Win32k syscalls
4. **linux_syscalls class** - Linux-specific implementation for monitoring syscalls in Linux guests

The plugin determines the guest OS type during initialization and creates either the Windows or Linux implementation accordingly.

```mermaid
classDiagram
    class syscalls {
        -win_syscalls _win_syscalls
        -linux_syscalls _linux_syscalls
        +syscalls(drakvuf, config, output)
    }
    
    class syscalls_base {
        +os_t os
        +addr_t kernel_base
        +addr_t register_size
        +bool is32bit
        +bool disable_sysret
        +std::unordered_set<std::string> filter
        +print_sysret()
        +parse_argument()
        +transform_value()
        +read_syscalls_filter()
    }
    
    class win_syscalls {
        +std::array<std::array<addr_t, 2>, 2> sst
        +trap_syscall_table_entries()
        +print_syscall()
        +setup_win32k_syscalls()
    }
    
    class linux_syscalls {
        +std::array<size_t, __PT_REGS_MAX> regs
        +std::unordered_map<uint64_t> hooks
        +trap_syscall_table_entries()
        +print_syscall()
        +build_arguments_buffer()
    }
    
    syscalls --> "0..1" win_syscalls : creates
    syscalls --> "0..1" linux_syscalls : creates
    win_syscalls --|> syscalls_base : inherits
    linux_syscalls --|> syscalls_base : inherits
```

Sources: [src/plugins/syscalls/syscalls.h:114-124](), [src/plugins/syscalls/private_2.h:124-150](), [src/plugins/syscalls/syscalls.cpp:260-267]()

## System Call Interception

The syscall monitoring process begins by hooking into the system call table of the guest OS and setting breakpoints at system call entry points. When a system call is invoked, the corresponding breakpoint triggers a trap that is handled by the plugin.

```mermaid
sequenceDiagram
    participant VM as Guest VM
    participant Syscall as Syscall Table
    participant Plugin as Syscalls Plugin
    participant Trap as Trap System
    participant Output as Output Formatter

    Plugin->>Syscall: Hook system call table entries
    VM->>Syscall: Invoke system call
    Syscall->>Trap: Trigger breakpoint
    Trap->>Plugin: Handle trap event
    Plugin->>VM: Extract arguments
    Plugin->>Plugin: Parse arguments
    Plugin->>Output: Format and output syscall info
    
    opt If return tracking enabled
        Plugin->>Syscall: Register return hook
        Syscall->>Plugin: Trap on return
        Plugin->>Output: Format and output return value
    end
```

Sources: [src/plugins/syscalls/win.cpp:417-539](), [src/plugins/syscalls/linux.cpp:346-382]()

### Windows Syscall Interception

In Windows systems, the plugin hooks into the System Service Descriptor Table (SSDT) to intercept both NT and Win32k system calls. The plugin:

1. Reads the kernel's System Service Descriptor Table (KeServiceDescriptorTableShadow)
2. Creates breakpoints at the addresses of system call handlers
3. Identifies syscalls by their names using symbol information or debugging information
4. Determines the privilege mode (user or kernel) when the syscall is executed
5. Traces the source module that originated the syscall

```mermaid
flowchart TD
    subgraph "Windows Syscall Interception"
        readSST["Read KeServiceDescriptorTableShadow"]
        parseTable["Parse SSDT entries"]
        setBreakpoints["Set breakpoints at syscall handlers"]
        syscallEvent["System call invoked"]
        trapEvent["Trap event triggered"]
        extractArgs["Extract arguments from registers/stack"]
        checkPrevMode["Check previous privilege mode"]
        resolveModule["Resolve source module"]
        outputInfo["Output syscall information"]
        setRetHook["Set return hook (optional)"]
        retEvent["Return from syscall"]
        outputRet["Output return value"]
    end
    
    readSST --> parseTable
    parseTable --> setBreakpoints
    syscallEvent --> trapEvent
    trapEvent --> extractArgs
    extractArgs --> checkPrevMode
    checkPrevMode --> resolveModule
    resolveModule --> outputInfo
    outputInfo --> setRetHook
    setRetHook --> retEvent
    retEvent --> outputRet
```

Windows syscall monitoring also distinguishes between NT calls and Win32k calls, which are handled differently:

1. **NT syscalls** - Processed directly from the main SSDT
2. **Win32k syscalls** - Require a separate profile and are only accessible when GUI subsystems are active (usually after Explorer.exe starts)

Sources: [src/plugins/syscalls/win.cpp:417-539](), [src/plugins/syscalls/win.cpp:616-673]()

### Linux Syscall Interception

Linux syscall monitoring hooks into the Linux syscall table by setting breakpoints on syscall handler functions. The plugin:

1. Retrieves offsets for the pt_regs structure used to pass arguments
2. Gets syscall definitions for both x32 and x64 syscalls
3. Sets breakpoints on syscall handler functions (e.g., __x64_sys_open, __ia32_sys_open)
4. Extracts arguments from registers or the pt_regs structure based on the calling convention
5. Parses and transforms arguments based on their types

```mermaid
flowchart TD
    subgraph "Linux Syscall Interception"
        getRegsOffsets["Get pt_regs structure offsets"]
        iterateSyscalls["Iterate syscall table"]
        setBreakpoints["Set breakpoints on syscall handlers"]
        syscallEvent["System call invoked"]
        trapEvent["Trap event triggered"]
        getPtRegs["Get pt_regs address or args"]
        extractArgs["Extract arguments"]
        outputInfo["Output syscall information"]
        setRetHook["Set return hook (optional)"]
        retEvent["Return from syscall"]
        outputRet["Output return value"]
    end
    
    getRegsOffsets --> iterateSyscalls
    iterateSyscalls --> setBreakpoints
    syscallEvent --> trapEvent
    trapEvent --> getPtRegs
    getPtRegs --> extractArgs
    extractArgs --> outputInfo
    outputInfo --> setRetHook
    setRetHook --> retEvent
    retEvent --> outputRet
```

Linux syscall handling differs based on the architecture and kernel version:

1. **Older kernels** - Arguments passed via struct pt_regs in rdi
2. **Newer kernels** - Syscall number in rdi and struct pt_regs in rsi
3. **x64 syscalls** - Use different register order (rdi, rsi, rdx, r10, r8, r9)
4. **x32 syscalls** - Different register order (ebx, ecx, edx, esi, edi, ebp)

Sources: [src/plugins/syscalls/linux.cpp:123-142](), [src/plugins/syscalls/linux.cpp:144-249](), [src/plugins/syscalls/linux.cpp:346-382]()

## Argument Processing

The syscall plugin implements sophisticated argument processing to extract, parse, and format syscall arguments:

1. **Argument Extraction** - Gets raw argument values from registers or stack
2. **Type-based Transformation** - Applies transformations based on the argument type
3. **Special Handling** - Handles strings, structures, and pointers differently
4. **Output Formatting** - Formats arguments according to their types

The plugin defines a comprehensive type system for syscall arguments, which includes information about the argument's:

- Size (8-bit, 16-bit, 32-bit, 64-bit, or native)
- Direction (in, out, inout)
- Type (basic types, pointers, structures)

```mermaid
flowchart TD
    subgraph "Argument Processing"
        extract["Extract raw argument values"]
        mask["Apply size mask"]
        transform["Transform special types"]
        parse["Parse strings and structures"]
        format["Format for output"]
    end
    
    extract --> mask
    mask --> transform
    transform --> parse
    parse --> format
```

Special handling is implemented for different argument types:

| Argument Type | Handling |
|---------------|----------|
| Basic types (int, long, etc.) | Extracted directly, masked to appropriate size |
| Pointers | Followed and target memory read if needed |
| Strings | Read as C strings or Unicode strings |
| Structures | Special parsing based on type |
| File handles | Resolved to file names when possible |
| Object attributes | Extracted file paths or object names |

Sources: [src/plugins/syscalls/syscalls.cpp:131-174](), [src/plugins/syscalls/syscalls.cpp:177-218](), [src/plugins/syscalls/win.cpp:172-226](), [src/plugins/syscalls/win.cpp:675-701]()

## Syscall Return Value Tracking

The syscall plugin can optionally track the return values of system calls by setting breakpoints at the return addresses:

1. When a syscall is intercepted, the plugin finds the return address
2. A breakpoint is set at the return address
3. When execution reaches the return address, the plugin captures the return value
4. The return value and status are formatted and output

```mermaid
flowchart TD
    subgraph "Return Value Tracking"
        syscallEntry["System call entry"]
        getRetAddr["Get return address"]
        setRetBP["Set breakpoint at return address"]
        syscallComplete["System call completes"]
        trapRet["Return trap triggered"]
        getRetVal["Get return value (RAX)"]
        parseStatus["Parse status code (Windows)"]
        outputRet["Output return information"]
        cleanupTrap["Clean up return trap"]
    end
    
    syscallEntry --> getRetAddr
    getRetAddr --> setRetBP
    syscallComplete --> trapRet
    trapRet --> getRetVal
    getRetVal --> parseStatus
    parseStatus --> outputRet
    outputRet --> cleanupTrap
```

For Windows systems, return values are often NTSTATUS codes, which the plugin translates into human-readable form using the `ntstatus_to_string` function.

Return value tracking can be disabled via the configuration option `disable_sysret` to reduce overhead, particularly for performance-sensitive scenarios.

Sources: [src/plugins/syscalls/win.cpp:143-170](), [src/plugins/syscalls/syscalls.cpp:119-129](), [src/plugins/syscalls/linux.cpp:284-296]()

## Syscall Filtering

The syscall plugin supports filtering to monitor only specific syscalls of interest. Filtering helps reduce overhead and focus on relevant system behavior:

1. A filter file can be specified that contains a list of syscall names
2. Only the syscalls listed in the filter file will be monitored
3. All other syscalls will be ignored

The filter file is a simple text file with one syscall name per line.

```
# Example filter file content
NtCreateFile
NtOpenFile
NtReadFile
NtWriteFile
NtClose
```

Filtering is particularly useful for:
- Focusing on specific behaviors (e.g., file operations, registry access)
- Reducing performance impact in high-volume scenarios
- Filtering out noisy syscalls that may not be relevant to analysis

Sources: [src/plugins/syscalls/syscalls.cpp:227-245](), [src/plugins/syscalls/win.cpp:502-506](), [src/plugins/syscalls/linux.cpp:362-363]()

## Windows-Specific Features

The Windows syscall monitoring implementation includes several advanced features:

### Module Resolution

The plugin attempts to determine which module initiated the syscall:

1. For kernel-mode calls, it identifies the driver making the call
2. For user-mode calls, it identifies the DLL containing the call site
3. For system DLLs (ntdll.dll, etc.), it also tries to identify the parent module that called the DLL

This provides valuable context about which component is using the syscall, helping to distinguish between legitimate system activity and potentially malicious behavior.

```mermaid
flowchart TD
    subgraph "Windows Module Resolution"
        checkMode["Check previous mode"]
        kernelMode["Kernel Mode"]
        userMode["User Mode"]
        getRetAddr["Get return address"]
        findModule["Find module containing address"]
        checkSystemDLL["Check if system DLL"]
        getParentModule["Get parent module"]
        addToOutput["Add to output"]
    end
    
    checkMode --> kernelMode
    checkMode --> userMode
    kernelMode --> getRetAddr
    userMode --> getRetAddr
    getRetAddr --> findModule
    findModule --> checkSystemDLL
    checkSystemDLL -- "Yes" --> getParentModule
    checkSystemDLL -- "No" --> addToOutput
    getParentModule --> addToOutput
```

Sources: [src/plugins/syscalls/win.cpp:228-279](), [src/plugins/syscalls/win.cpp:314-370]()

### Win32k Syscalls

Win32k syscalls are handled separately from NT syscalls:

1. The plugin checks for the win32k profile specified in the configuration
2. Win32k syscalls are not available immediately on system boot
3. The plugin can be configured to wait for Explorer.exe to load or for Win32k.sys to be loaded
4. When available, Win32k syscalls are hooked similarly to NT syscalls

This dual-table approach ensures comprehensive coverage of both kernel and GUI-related syscalls.

Sources: [src/plugins/syscalls/win.cpp:616-673](), [src/plugins/syscalls/win.cpp:703-728]()

## Linux-Specific Features

The Linux syscall monitoring implementation handles the complexities of different syscall mechanisms:

### Dual Architecture Support

Linux supports both 32-bit and 64-bit syscalls, even on 64-bit systems:

1. **x64 syscalls** - Native 64-bit syscalls using 64-bit calling convention
2. **x32 syscalls** - Compatibility syscalls using 32-bit calling convention

The plugin handles both by setting breakpoints on both implementations (e.g., `__x64_sys_open` and `__ia32_sys_open`).

### Kernel Version Handling

Linux kernel versions have different mechanisms for passing syscall arguments:

1. **Older kernels** - Use `do_syscall_64(struct pt_regs *regs)` where arguments are in the pt_regs structure
2. **Newer kernels** - Use `do_syscall_64(unsigned long nr, struct pt_regs *regs)` with the syscall number passed separately

The plugin detects the kernel version and adjusts its argument extraction accordingly.

Sources: [src/plugins/syscalls/linux.cpp:123-142](), [src/plugins/syscalls/linux.cpp:195-228]()

## Configuration Options

The syscalls plugin supports several configuration options:

| Option | Description |
|--------|-------------|
| `syscalls_filter_file` | Path to a file containing syscall names to monitor (all others are ignored) |
| `win32k_profile` | Path to the JSON profile for Win32k.sys (Windows only) |
| `disable_sysret` | Disable tracking of syscall return values for better performance |

These options can be specified when initializing the plugin to tailor its behavior to specific analysis needs.

Sources: [src/plugins/syscalls/private_2.h:116-121](), [src/plugins/syscalls/syscalls.cpp:248-257]()

## Integration with Other Plugins

The syscalls plugin provides foundational monitoring capabilities that other plugins build upon:

1. **filetracer** - Uses syscall information to track file operations
2. **procmon** - Uses syscall information to track process creation and termination
3. **socketmon** - Uses syscall information to track network connections

While the syscalls plugin captures all system call activity, these specialized plugins provide deeper analysis of specific categories of system behavior.

## Performance Considerations

Monitoring system calls can have performance implications:

1. **High frequency** - System calls occur frequently during normal operation
2. **Filtering** - Using a filter file to monitor only specific syscalls can significantly improve performance
3. **Return tracking** - Disabling return value tracking with `disable_sysret` reduces overhead
4. **Frequently used syscalls** - Some syscalls like `NtQuerySystemInformation` or `nanosleep` are called very frequently and may cause significant slowdown if monitored

For optimal performance, it's recommended to:
- Use filtering to focus on relevant syscalls
- Disable return tracking if return values aren't needed
- Exclude high-frequency syscalls that aren't relevant to the analysis

Sources: [src/plugins/syscalls/syscalls.cpp:254](), [src/plugins/syscalls/win.cpp:383-384](), [src/plugins/syscalls/linux.cpp:312-313]()

## Output Format

The syscall plugin outputs information in the configured format (JSON, CSV, etc.) with the following fields:

### Syscall Entry
- Module: NT or Win32k (Windows) or x32/x64 (Linux)
- vCPU: The virtual CPU where the syscall was executed
- CR3: The CR3 register value (process identifier)
- Syscall: The syscall number
- NArgs: Number of arguments
- Arguments: Name-value pairs for each argument
- PreviousMode: User or Kernel (Windows only)
- FromModule: Module that initiated the syscall (Windows only)
- FromParentModule: Parent module that called the system DLL (Windows only)

### Syscall Return
- Module: NT or Win32k (Windows) or x32/x64 (Linux)
- vCPU: The virtual CPU where the syscall was executed
- CR3: The CR3 register value (process identifier)
- Syscall: The syscall number
- Ret: The return value
- Info: Additional information about the return status (Windows NTSTATUS string)

Sources: [src/plugins/syscalls/syscalls.cpp:119-129](), [src/plugins/syscalls/win.cpp:783-834](), [src/plugins/syscalls/linux.cpp:251-281]()

---

# Page: File Operations Monitoring

# File Operations Monitoring

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/plugins/exmon/exmon.cpp](src/plugins/exmon/exmon.cpp)
- [src/plugins/filedelete/filedelete.cpp](src/plugins/filedelete/filedelete.cpp)
- [src/plugins/filetracer/filetracer.cpp](src/plugins/filetracer/filetracer.cpp)
- [src/plugins/filetracer/linux.cpp](src/plugins/filetracer/linux.cpp)
- [src/plugins/filetracer/linux.h](src/plugins/filetracer/linux.h)
- [src/plugins/filetracer/private.h](src/plugins/filetracer/private.h)
- [src/plugins/filetracer/win.cpp](src/plugins/filetracer/win.cpp)
- [src/plugins/filetracer/win.h](src/plugins/filetracer/win.h)
- [src/plugins/filetracer/win_acl.cpp](src/plugins/filetracer/win_acl.cpp)
- [src/plugins/objmon/objmon.cpp](src/plugins/objmon/objmon.cpp)
- [src/plugins/poolmon/poolmon.cpp](src/plugins/poolmon/poolmon.cpp)
- [src/plugins/ssdtmon/ssdtmon.cpp](src/plugins/ssdtmon/ssdtmon.cpp)

</details>



This page documents the file operations monitoring capabilities in DRAKVUF, including the `filetracer` and `filedelete` plugins. These plugins track file system activities within the guest VM and provide the ability to extract files before deletion. For information about general process monitoring, see [Process Monitoring](#4.4).

## Overview and Architecture

DRAKVUF provides comprehensive file operations monitoring through two specialized plugins:

1. **filetracer** - Monitors general file operations (open, read, write, etc.)
2. **filedelete** - Focuses on file deletion events with capability to extract file content

These plugins work by intercepting system calls related to file operations using DRAKVUF's trap system, which is made possible through virtual machine introspection (VMI). 

```mermaid
flowchart TD
    subgraph "DRAKVUF Core"
        drakvuf["DRAKVUF Engine"]
        libdrakvuf["libdrakvuf"]
        vmi["LibVMI"]
    end

    subgraph "File Monitoring Plugins"
        filetracer["filetracer Plugin"]
        filedelete["filedelete Plugin"]
        
        win_filetracer["Windows Implementation"]
        linux_filetracer["Linux Implementation"]
        
        filetracer --> win_filetracer
        filetracer --> linux_filetracer
    end

    subgraph "Monitored Operations"
        direction LR
        create["File Creation"]
        open["File Opening"]
        read["File Reading"]
        write["File Writing"]
        delete["File Deletion"]
        attr["Attribute Changes"]
        rename["File Rename"]
    end

    drakvuf --> libdrakvuf
    libdrakvuf --> vmi
    
    filetracer --> drakvuf
    filedelete --> drakvuf
    
    win_filetracer -.-> create & open & read & write & attr & rename
    linux_filetracer -.-> create & open & read & write & attr & rename
    filedelete -.-> delete & write
```

Sources:
- [src/plugins/filetracer/filetracer.cpp:112-118]()
- [src/plugins/filedelete/filedelete.cpp:105-124]()

## File Tracer Plugin

The filetracer plugin provides visibility into file system operations performed by processes in the guest VM. It has separate implementations for Windows and Linux guest systems.

### Windows File Tracing

The Windows implementation hooks the following system calls:

```mermaid
flowchart TD
    subgraph "Windows File Operations"
        direction LR
        NtCreateFile["NtCreateFile"]
        NtOpenFile["NtOpenFile"]
        NtReadFile["NtReadFile"]
        NtWriteFile["NtWriteFile"]
        NtSetInformationFile["NtSetInformationFile"]
        NtQueryInformationFile["NtQueryInformationFile"]
        NtQueryAttributesFile["NtQueryAttributesFile"]
    end

    subgraph "win_filetracer Plugin"
        create_hook["create_file_hook"]
        open_hook["open_file_hook"]
        read_hook["read_file_hook"]
        write_hook["write_file_hook"]
        set_info_hook["set_information_file_hook"]
        query_info_hook["query_information_file_hook"]
        query_attr_hook["query_attributes_file_hook"]
    end

    NtCreateFile --> create_hook
    NtOpenFile --> open_hook
    NtReadFile --> read_hook
    NtWriteFile --> write_hook
    NtSetInformationFile --> set_info_hook
    NtQueryInformationFile --> query_info_hook
    NtQueryAttributesFile --> query_attr_hook
```

For each file operation, the plugin extracts detailed information, including:

- File path
- File handle
- Access permissions
- Share mode
- Creation disposition
- File attributes
- Security descriptors (owner, group, DACL, SACL)
- File timestamps (creation, access, modification)

Sources:
- [src/plugins/filetracer/win.h:127-136]()
- [src/plugins/filetracer/win.cpp:146-217]()

### Linux File Tracing

The Linux implementation hooks various VFS (Virtual File System) functions and syscalls:

```mermaid
flowchart TD
    subgraph "Linux File Operations"
        direction LR
        do_filp_open["do_filp_open"]
        vfs_read["vfs_read"]
        vfs_write["vfs_write"]
        filp_close["filp_close"]
        vfs_llseek["vfs_llseek"]
        vfs_mknod["vfs_mknod"]
        vfs_rename["vfs_rename"]
    end

    subgraph "linux_filetracer Plugin"
        open_hook["open_file_hook"]
        read_hook["read_file_hook"]
        write_hook["write_file_hook"]
        close_hook["close_file_hook"]
        llseek_hook["llseek_file_hook"]
        mknod_hook["mknod_file_hook"]
        rename_hook["rename_file_hook"]
    end

    do_filp_open --> open_hook
    vfs_read --> read_hook
    vfs_write --> write_hook
    filp_close --> close_hook
    vfs_llseek --> llseek_hook
    vfs_mknod --> mknod_hook
    vfs_rename --> rename_hook
```

For Linux file operations, the plugin captures:

- File path
- File permissions
- File flags (O_RDONLY, O_WRONLY, etc.)
- File mode (regular file, directory, etc.)
- User and group IDs
- Operation-specific data (offset for seek, count for read/write)

Sources:
- [src/plugins/filetracer/linux.h:116-146]()
- [src/plugins/filetracer/linux.cpp:138-222]()

## File Delete Plugin

The filedelete plugin specializes in monitoring file deletion operations and extracting file content before deletion. It works primarily with Windows guests.

### File Deletion Detection

The plugin monitors file deletion through two main mechanisms:

1. Intercepting the `NtSetInformationFile` syscall with `FileDispositionInformation` - indicates a file is being marked for deletion
2. Monitoring `WriteFile` operations - can extract file content during write operations

```mermaid
flowchart TD
    subgraph "Deletion Detection"
        NtSetInformationFile["NtSetInformationFile\n(FileDispositionInformation)"]
        WriteFile["WriteFile Operations"]
    end

    subgraph "filedelete Plugin"
        trap_system["Trap System"]
        extract_logic["File Extraction Logic"]
        metadata_save["Metadata Saving"]
        
        file_store["Extracted File Storage"]
    end

    NtSetInformationFile --> trap_system
    WriteFile --> trap_system
    
    trap_system --> extract_logic
    extract_logic --> file_store
    extract_logic --> metadata_save
```

Sources:
- [src/plugins/filedelete/filedelete.cpp:437-452]()

### File Content Extraction Process

When a file is detected for deletion, the plugin extracts its content through a sophisticated process:

1. Obtain file handle from the trapped operation
2. Access the file object structure in memory
3. Extract file content directly from memory
4. Save file content to disk along with metadata

The extraction process involves several Windows-specific memory structures:

```mermaid
flowchart TD
    subgraph "Windows File Objects"
        file_object["_FILE_OBJECT"]
        section_obj_ptr["SECTION_OBJECT_POINTERS"]
        control_area["CONTROL_AREA"]
        segment["SEGMENT"]
        subsection["SUBSECTION"]
    end

    subgraph "Memory Extraction"
        locate_file["Locate File Object"]
        extract_datasection["Extract from DataSectionObject"]
        extract_imagesection["Extract from ImageSectionObject"]
        save_contents["Save File Contents"]
    end

    file_object --> |"SectionObjectPointer"| section_obj_ptr
    section_obj_ptr --> |"DataSectionObject"| control_area
    section_obj_ptr --> |"ImageSectionObject"| control_area
    control_area --> |"Segment"| segment
    segment --> |"NextSubsection"| subsection
    
    locate_file --> file_object
    file_object --> extract_datasection
    file_object --> extract_imagesection
    extract_datasection --> save_contents
    extract_imagesection --> save_contents
```

The extraction logic follows these steps:

1. For each subsection of the file in memory:
   - Read the page table entries (PTEs)
   - For each valid PTE, read the physical page content
   - Place content at the correct file offset
   - Continue until the complete file is reconstructed

Sources:
- [src/plugins/filedelete/filedelete.cpp:364-473]()
- [src/plugins/filedelete/filedelete.cpp:222-266]()

### File Metadata Collection

For each extracted file, the plugin collects comprehensive metadata:

| Metadata | Description |
|----------|-------------|
| FileName | Path to the original file |
| FileSize | Size of the extracted file in bytes |
| FileFlags | Various file flags and attributes |
| SequenceNumber | Unique identifier for the extraction |
| ControlArea | Memory address of the control area |
| PID | Process ID that deleted the file |
| PPID | Parent process ID |
| ProcessName | Name of the process that deleted the file |
| ReadStatus | Success status of the extraction |

This metadata is saved alongside the extracted file in JSON format.

Sources:
- [src/plugins/filedelete/filedelete.cpp:308-361]()

## OS Abstraction

The file monitoring system is designed with OS abstraction in mind, supporting both Windows and Linux guests:

```mermaid
classDiagram
    class filetracer {
        -pluginex
        -win_filetracer* wf
        -linux_filetracer* lf
        +filetracer(drakvuf, config, output)
    }

    class win_filetracer {
        -offsets[]
        -hooks[]
        -ret_hooks[]
        +objattr_read()
        +print_file_obj_info()
        +print_file_read_info()
        +print_delete_file_info()
    }

    class linux_filetracer {
        -offsets[]
        -hooks[]
        -ret_hooks[]
        +get_file_info()
        +get_path_info()
        +get_dentry_info()
        +print_info()
    }

    filetracer --> win_filetracer : Windows guest
    filetracer --> linux_filetracer : Linux guest
```

The main `filetracer` class determines the guest OS type and instantiates the appropriate implementation:

```
auto os = drakvuf_get_os_type(drakvuf);
if (os == VMI_OS_WINDOWS)
    this->wf = std::make_unique<win_filetracer>(drakvuf, config, output);
else
    this->lf = std::make_unique<linux_filetracer>(drakvuf, output);
```

Sources:
- [src/plugins/filetracer/filetracer.cpp:112-118]()

## File Structures and Flags

The filetracer plugins maintain comprehensive mappings of file flags and attributes to provide meaningful output.

### Windows File Flags

The Windows implementation tracks numerous file flags and attributes, including:

| Flag Category | Examples |
|---------------|----------|
| File Attributes | FILE_ATTRIBUTE_READONLY, FILE_ATTRIBUTE_HIDDEN, FILE_ATTRIBUTE_SYSTEM |
| Share Mode | FILE_SHARE_READ, FILE_SHARE_WRITE, FILE_SHARE_DELETE |
| Create Disposition | FILE_SUPERSEDE, FILE_CREATE, FILE_OPEN, FILE_OPEN_IF |
| Create Options | FILE_DIRECTORY_FILE, FILE_NON_DIRECTORY_FILE, FILE_DELETE_ON_CLOSE |
| Access Rights | DELETE, READ_CONTROL, WRITE_DAC, GENERIC_READ, GENERIC_WRITE |
| Security Controls | SE_DACL_PRESENT, SE_OWNER_DEFAULTED, SE_SELF_RELATIVE |

Sources:
- [src/plugins/filetracer/private.h:287-441]()
- [src/plugins/filetracer/private.h:494-645]()

### Linux File Flags

The Linux implementation tracks Linux-specific file flags and modes:

| Flag Category | Examples |
|---------------|----------|
| File Flags | O_RDONLY, O_WRONLY, O_RDWR, O_CREAT, O_APPEND |
| File Modes | S_IFREG (regular file), S_IFDIR (directory), S_IFLNK (symbolic link) |
| LSEEK Whence | LSEEK_SET, LSEEK_CUR, LSEEK_END |

Sources:
- [src/plugins/filetracer/private.h:690-794]()

## Integration with Other Plugins

The file operations monitoring plugins integrate with other DRAKVUF components:

1. **Syscall Monitoring**: Both plugins build on top of the syscall interception framework
2. **Process Monitoring**: File operations are attributed to specific processes
3. **Memory Analysis**: File content extraction leverages memory introspection capabilities

This integration provides context-rich monitoring of file operations within the guest VM.

Sources:
- [src/plugins/filetracer/win.cpp:146-217]()
- [src/plugins/filedelete/filedelete.cpp:121-124]()

## Usage Scenarios

The file operations monitoring capabilities serve several important use cases:

1. **Malware Analysis**: Detecting file system manipulation commonly used by malware
2. **Data Exfiltration Detection**: Monitoring sensitive file access and modifications
3. **Ransomware Detection**: Observing patterns of file reads followed by writes/deletions
4. **Forensic Investigation**: Recovering deleted files for analysis
5. **System Behavior Monitoring**: Understanding how applications interact with the file system

By providing detailed visibility into file operations and the ability to extract deleted files, these plugins form a critical component of DRAKVUF's dynamic analysis capabilities.

Sources:
- [src/plugins/filedelete/filedelete.cpp:308-361]()
- [src/plugins/filetracer/win.cpp:405-417]()

---

# Page: Process Monitoring

# Process Monitoring

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/libdrakvuf/linux-exports.c](src/libdrakvuf/linux-exports.c)
- [src/libdrakvuf/linux-offsets-map.h](src/libdrakvuf/linux-offsets-map.h)
- [src/libdrakvuf/linux-offsets.h](src/libdrakvuf/linux-offsets.h)
- [src/libdrakvuf/linux-processes.c](src/libdrakvuf/linux-processes.c)
- [src/libdrakvuf/linux.c](src/libdrakvuf/linux.c)
- [src/libdrakvuf/linux.h](src/libdrakvuf/linux.h)
- [src/plugins/procmon/linux.cpp](src/plugins/procmon/linux.cpp)
- [src/plugins/procmon/linux.h](src/plugins/procmon/linux.h)
- [src/plugins/procmon/private.h](src/plugins/procmon/private.h)
- [src/plugins/procmon/procmon.cpp](src/plugins/procmon/procmon.cpp)
- [src/plugins/procmon/procmon.h](src/plugins/procmon/procmon.h)

</details>



The Process Monitoring plugin (procmon) in DRAKVUF monitors process lifecycle events in guest virtual machines, providing visibility into process creation, termination, and inter-process communication. This plugin works across both Windows and Linux guest operating systems, adapting to the specific mechanisms each OS uses to manage processes.

## Overview and Architecture

The Process Monitoring plugin is designed to track all process-related activities within the monitored VM by intercepting key kernel functions. It provides detailed information about each event, including process names, command lines, environment variables, user credentials, and other relevant metadata.

```mermaid
flowchart TD
    subgraph "procmon Plugin Architecture"
        procmon["procmon class"]
        wp["win_procmon class"]
        lp["linux_procmon class"]
        hooks["Syscall Hooks"]
        retHooks["Return Hooks"]
        
        procmon --> wp
        procmon --> lp
        wp --> hooks
        lp --> hooks
        wp --> retHooks
        lp --> retHooks
    end

    subgraph "Monitored Events"
        proc_create["Process Creation"]
        proc_term["Process Termination"]
        proc_signal["Signal Handling"]
        proc_clone["Process Cloning"]
        
        hooks --> proc_create
        hooks --> proc_term
        hooks --> proc_signal
        hooks --> proc_clone
    end

    subgraph "Data Collection"
        cmd_line["Command Line"]
        env_vars["Environment Variables"]
        creds["User Credentials"]
        paths["File Paths"]
        
        proc_create --> cmd_line
        proc_create --> env_vars
        proc_create --> creds
        proc_create --> paths
    end
```

Sources: [src/plugins/procmon/procmon.cpp:105-116](), [src/plugins/procmon/procmon.h:114-122]()

The procmon plugin uses a dual-architecture approach:

1. **Main Plugin Class**: The top-level `procmon` class initializes either a Windows or Linux implementation based on the guest OS type.

2. **OS-Specific Implementations**: `win_procmon` and `linux_procmon` contain the OS-specific logic for hooking into process-related events.

3. **Hook System**: Each implementation registers hooks on key kernel functions to intercept process lifecycle events.

4. **Return Hooks**: For functions where the results after execution are needed, return hooks are set up to capture this information.

## Monitored Process Events

### Process Creation

The plugin monitors process creation by hooking into the execution path in the kernel where new processes are initialized:

- **Linux**: Hooks into `begin_new_exec` (part of the `execve` implementation)
- **Windows**: Hooks into process creation functions

During process creation, the plugin captures:

- Command line arguments
- Image path name (executable path)
- Environment variables (configurable via filter)
- User credentials (UID, EUID, SUID)
- Parent process information

```mermaid
sequenceDiagram
    participant Guest as "Guest Process"
    participant Kernel as "Guest Kernel"
    participant Procmon as "procmon Plugin"
    participant Output as "Output Format Handler"
    
    Guest->>Kernel: execve() system call
    Kernel->>Procmon: begin_new_exec() hook triggered
    Procmon->>Kernel: Set return hook
    Kernel-->>Guest: Continue execution
    Kernel->>Procmon: Return hook triggered
    Procmon->>Kernel: Read process information
    Procmon->>Kernel: Extract command line
    Procmon->>Kernel: Extract environment variables
    Procmon->>Kernel: Get user credentials
    Procmon->>Output: Format and output process creation event
```

Sources: [src/plugins/procmon/linux.cpp:641-663](), [src/plugins/procmon/linux.cpp:547-625]()

### Process Termination

The plugin captures process exit events by hooking into the kernel's process termination path:

- **Linux**: Hooks the `do_exit` function
- **Windows**: Hooks process termination functions

When a process terminates, the plugin records:
- Process/thread name
- Exit status code
- Human-readable exit status

Sources: [src/plugins/procmon/linux.cpp:311-337](), [src/plugins/procmon/private.h:183-216](), [src/plugins/procmon/private.h:218-286]()

### Process Signals

On Linux systems, the plugin monitors signal sending between processes by hooking into the signal delivery functions:

- Hooks the `do_send_sig_info` function
- Records signal type, sender, and recipient information
- Provides human-readable signal names (SIGKILL, SIGTERM, etc.)

Sources: [src/plugins/procmon/linux.cpp:339-365](), [src/plugins/procmon/linux.cpp:366-432](), [src/plugins/procmon/private.h:288-395]()

### Process Cloning

In Linux, the plugin tracks process cloning operations:

- Hooks the `kernel_clone` function
- Captures clone flags and settings
- Records parent-child process relationships

Sources: [src/plugins/procmon/linux.cpp:435-457](), [src/plugins/procmon/linux.cpp:459-504](), [src/plugins/procmon/private.h:397-439]()

## Process Information Extraction

The procmon plugin utilizes DRAKVUF's virtual machine introspection capabilities to extract detailed information about processes from the guest OS memory.

### Process Data Structures

```mermaid
classDiagram
    class "task_struct" {
        +flags
        +comm (process name)
        +cred
        +pid
        +tgid (thread group ID)
        +real_parent
        +parent
        +tasks (linked list)
        +fs
        +mm (memory info)
        +active_mm
    }
    
    class "linux_binprm" {
        +p (stack pointer)
        +argc
        +envc
        +filename
        +interp
        +fdpath
        +execfd
    }
    
    class "mm_struct" {
        +mmap
        +pgd
        +arg_start
        +env_start
        +env_end
        +exe_file
    }
    
    class "cred" {
        +uid
        +suid
        +euid
    }
    
    "task_struct" --> "cred" : real_cred
    "task_struct" --> "mm_struct" : mm
    "task_struct" --> "task_struct" : parent/real_parent
```

Sources: [src/libdrakvuf/linux.h:105-166](), [src/libdrakvuf/linux-offsets.h:112-176](), [src/plugins/procmon/private.h:114-143]()

### Extracting Process Information

The plugin extracts process information using DRAKVUF's OS abstraction layer, which provides functions to:

1. Get current process address (`linux_get_current_process`)
2. Extract process name (`linux_get_process_name`)
3. Get process PID, TID, PGID (`linux_get_process_pid`, `linux_get_process_tid`, `linux_get_process_pgid`)
4. Obtain parent process information (`linux_get_process_ppid`)
5. Extract command line and environment variables

For Linux, command lines and environment variables are extracted by:
1. Accessing the process's memory mappings
2. Reading the stack memory at the time of process creation
3. Parsing the arguments and environment variables

Sources: [src/libdrakvuf/linux-processes.c:162-217](), [src/libdrakvuf/linux-processes.c:365-453](), [src/plugins/procmon/linux.cpp:220-267]()

## Configuration

### Environment Variable Filtering

The plugin allows filtering which environment variables to collect using a configuration file:

```
# procmon_filter_file example
LD_PRELOAD
PWD
OLDPWD
HOME
USER
PATH
```

By default, the plugin collects only `LD_PRELOAD`, `PWD`, and `OLDPWD` if no filter file is specified.

Sources: [src/plugins/procmon/linux.cpp:284-295](), [src/plugins/procmon/linux.cpp:298-308]()

## Implementation Details

### Trapping Mechanism

The Process Monitoring plugin uses DRAKVUF's trap system to intercept key kernel functions:

1. **Syscall Hooks**: Created for functions like `begin_new_exec`, `do_exit`, `do_send_sig_info`, and `kernel_clone`
2. **Return Hooks**: Used to capture data after a function completes execution

The trapping is implemented through the plugin system's hook functionality, which leverages DRAKVUF's virtual machine introspection capabilities to place breakpoints at specific memory addresses without modifying the guest.

Sources: [src/plugins/procmon/linux.cpp:665-704]()

### Data Collection Pipeline

Process information is collected in three main stages:

1. **Initial Hook**: When a process-related function is called, an initial hook captures the function arguments and sets a return hook.

2. **Memory Reading**: Using VMI, the plugin reads memory structures like:
   - Process descriptors (`task_struct`)
   - Memory map information (`mm_struct`)
   - Executable information (`linux_binprm`)
   - User credentials (`cred`)

3. **Return Hook Processing**: When the function returns, additional information is collected and formatted for output.

This approach allows capturing both the inputs to process-related functions (like requested executable path) and their outputs (like assigned process IDs).

Sources: [src/plugins/procmon/linux.cpp:157-168](), [src/plugins/procmon/linux.cpp:180-198](), [src/plugins/procmon/linux.cpp:547-625]()

## Cross-OS Support

The Process Monitoring plugin is designed to work across different operating systems:

```mermaid
flowchart LR
    subgraph "User Interface"
        cli["Command Line"]
    end

    subgraph "Plugin System"
        procmon["procmon Plugin"]
        win["Windows Implementation"]
        linux["Linux Implementation"]
    end

    subgraph "OS Abstraction"
        win_api["Windows Process API"]
        linux_api["Linux Process API"]
    end

    cli --> procmon
    procmon --> win
    procmon --> linux
    win --> win_api
    linux --> linux_api
```

This architecture provides:

1. **Unified Interface**: A consistent way to monitor process events regardless of the guest OS
2. **OS-Specific Implementations**: Tailored approaches that account for the different ways processes are managed in each OS
3. **Abstracted Output**: Normalized output format that makes analysis easier across different guest systems

Sources: [src/plugins/procmon/procmon.cpp:105-116]()

## Usage Recommendations

The Process Monitoring plugin is particularly useful for:

1. **Malware Analysis**: Monitoring process creation to detect spawning of unexpected processes
2. **Forensic Investigation**: Reconstructing process execution history
3. **Security Monitoring**: Detecting privilege escalation via credential changes
4. **Behavioral Analysis**: Understanding application behavior by monitoring its process interactions

When using this plugin, consider:
- Enabling environment variable collection for potentially sensitive information
- Using it in conjunction with other plugins like filetracer to get a comprehensive view of system activity
- Setting up proper filtering to reduce noise in high-process-volume environments

---

# Page: Memory Dumping

# Memory Dumping

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/plugins/memdump/memdump.cpp](src/plugins/memdump/memdump.cpp)
- [src/plugins/memdump/memdump.h](src/plugins/memdump/memdump.h)
- [src/plugins/memdump/private.h](src/plugins/memdump/private.h)
- [src/plugins/memdump/userhook.cpp](src/plugins/memdump/userhook.cpp)

</details>



The DRAKVUF Memory Dumping plugin (memdump) is responsible for extracting memory regions from guest virtual machines based on specific events and heuristics. This plugin is designed to capture suspicious memory allocations, potential malware payloads, shellcode, injected code and other memory artifacts of interest during runtime analysis.

## Overview

The memdump plugin monitors various Windows memory management operations and process behaviors to identify potentially malicious activity. When suspicious memory regions are detected, the plugin extracts and stores these regions to disk for further analysis.

```mermaid
flowchart TD
    subgraph "Memory Dumping Plugin"
        direction LR
        Init["memdump::memdump()"] --> Register["Register Syscall Hooks"]
        Register --> MonitorEvents["Monitor Memory Events"]
        MonitorEvents --> DumpMemory["dump_memory_region()"]
        DumpMemory --> SaveMetadata["save_file_metadata()"]
    end
    
    subgraph "Memory Events"
        FreeVM["NtFreeVirtualMemory"] --> MonitorEvents
        ProtectVM["NtProtectVirtualMemory"] --> MonitorEvents
        WriteVM["NtWriteVirtualMemory"] --> MonitorEvents
        TerminateProc["NtTerminateProcess"] --> MonitorEvents
        CreateThread["NtCreateThreadEx"] --> MonitorEvents
        SetThread["NtSetInformationThread"] --> MonitorEvents
        DotNetLoad[".NET Assembly Load"] --> MonitorEvents
    end
    
    subgraph "Heuristics"
        StackAnalysis["Stack Analysis"] --> MonitorEvents
        ExecutableMemory["Executable Memory Detection"] --> MonitorEvents
        RWXMemory["RWX Memory Detection"] --> MonitorEvents
        MZHeader["MZ Header Detection"] --> MonitorEvents
    end
    
    MonitorEvents --> |"Suspicious Memory Detected"| DumpMemory
```

Sources: [src/plugins/memdump/memdump.cpp:965-1041](), [src/plugins/memdump/memdump.h:115-129]()

## Triggering Mechanisms

The memdump plugin uses several mechanisms to detect suspicious memory that should be captured:

### System Call Hooks

The plugin hooks into key Windows system calls related to memory management:

| System Call | Hook Function | Purpose |
|-------------|--------------|---------|
| NtFreeVirtualMemory | free_virtual_memory_hook_cb | Captures memory regions before they're freed, especially if they contain potential binaries or RWX memory |
| NtProtectVirtualMemory | protect_virtual_memory_hook_cb | Detects changes in memory protection, which might indicate code being prepared for execution |
| NtWriteVirtualMemory | write_virtual_memory_hook_cb | Monitors memory writes to other processes, which could be injection attempts |
| NtTerminateProcess | terminate_process_hook_cb | Dumps suspicious memory found on the stack when a process terminates |
| NtCreateThreadEx | create_remote_thread_hook_cb | Detects remote thread creation, a common technique for code injection |
| NtSetInformationThread | set_information_thread_hook_cb | Detects process hollowing techniques, especially in 32-bit processes |

Sources: [src/plugins/memdump/memdump.cpp:523-928](), [src/plugins/memdump/memdump.cpp:1007-1028]()

### Heuristic Detections

The plugin uses several heuristics to identify suspicious memory:

1. **Stack Analysis** - Inspects the stack for pointers to executable memory regions
2. **Executable Memory Detection** - Identifies memory pages with execute permissions
3. **RWX Memory Detection** - Identifies memory with read, write, and execute permissions, often used by shellcode
4. **MZ Header Detection** - Looks for the MZ magic bytes that indicate PE/COFF binaries
5. **.NET Assembly Detection** - Monitors .NET assembly loading operations

Sources: [src/plugins/memdump/memdump.cpp:343-480](), [src/plugins/memdump/memdump.cpp:930-963]()

### User Mode Hooking

The plugin also implements user mode hooking to monitor specific functions:

```mermaid
flowchart TD
    subgraph "User Mode Hooking"
        direction LR
        UMInit["userhook_init()"] --> LoadConfig["Load DLL Hook Config"]
        LoadConfig --> RegisterCallback["Register User Mode Callback"]
        RegisterCallback --> OnDllDiscovered["on_dll_discovered()"]
        OnDllDiscovered --> OnDllHooked["on_dll_hooked()"]
    end
    
    subgraph ".NET Specific Hooks"
        DotNetInit["setup_dotnet_hooks()"] --> LoadProfile["Load .NET Profile"]
        LoadProfile --> AddHook["Add Hook for AssemblyNative::LoadImage"]
        AddHook --> DotNetCallback["dotnet_assembly_native_load_image_cb()"]
    end
    
    UMInit --> DotNetInit
    DotNetCallback --> DumpMemory["dump_memory_region()"]
```

Sources: [src/plugins/memdump/userhook.cpp:131-233](), [src/plugins/memdump/memdump.cpp:930-963]()

## Memory Extraction Process

When suspicious memory is identified, the following process occurs:

1. **Memory Mapping**: The plugin maps the guest VM's memory to the host using `vmi_mmap_guest`
2. **Page Alignment**: The memory addresses are aligned to page boundaries
3. **Memory Reading**: The memory is read page by page, with unreadable pages padded with zeros
4. **Checksum Generation**: A SHA-256 checksum of the memory content is calculated
5. **File Storage**: The memory dump is stored to disk with a filename based on its base address and checksum
6. **Metadata Creation**: A separate JSON metadata file is created with details about the dump

```mermaid
sequenceDiagram
    participant Plugin as "memdump Plugin"
    participant VMI as "LibVMI"
    participant Guest as "Guest Memory"
    participant Disk as "Disk Storage"
    
    Plugin->>Plugin: Suspicious memory detected
    Plugin->>VMI: Request memory mapping (vmi_mmap_guest)
    VMI->>Guest: Map memory pages
    Guest-->>VMI: Return memory mapping
    VMI-->>Plugin: Memory mapping ready
    
    Plugin->>Plugin: Align addresses to page boundaries
    Plugin->>Disk: Create temporary file
    
    loop For each page
        Plugin->>VMI: Read page content
        VMI->>Guest: Get page data
        Guest-->>VMI: Return page data
        VMI-->>Plugin: Return page data
        Plugin->>Plugin: Calculate SHA-256 checksum
        Plugin->>Disk: Write page to temporary file
    end
    
    Plugin->>Plugin: Generate filename from base address and checksum
    Plugin->>Disk: Rename temporary file to final name
    Plugin->>Plugin: Create metadata JSON
    Plugin->>Disk: Write metadata file
```

Sources: [src/plugins/memdump/memdump.cpp:168-341]()

## Output Format

### Memory Dump Files

Memory dumps are stored in files with names derived from:
- Base address of the memory region
- Partial SHA-256 hash of the content

For example: `7ffb3a000000_a1b2c3d4e5f6g7h8.dmp`

This naming scheme serves two purposes:
1. When disassembling, it's important to know the base address, which can be obtained from the filename
2. De-duplication - repeated dumps of the same memory will have the same filename unless the content changes

Sources: [src/plugins/memdump/memdump.cpp:275-298]()

### Metadata Files

For each memory dump, a metadata JSON file is also created containing:

| Field | Description |
|-------|-------------|
| Method | The hook or heuristic that triggered the dump |
| DumpReason | Specific reason for the dump (e.g., "Stack heuristic", "Possible shellcode detected") |
| DumpAddress | Base address of the dumped memory |
| DumpSize | Size of the dumped memory in bytes |
| PID | Process ID that triggered the dump |
| PPID | Parent Process ID |
| ProcessName | Name of the process |
| DataFileName | Name of the associated memory dump file |
| SequenceNumber | Sequential counter for the dump operation |

Additional fields may be present for specific dump types, such as target process information for cross-process memory operations.

Sources: [src/plugins/memdump/memdump.cpp:116-158]()

## Detection Capabilities

The following table summarizes the types of suspicious memory that the plugin can detect:

| Type | Detection Method | Description |
|------|------------------|-------------|
| Shellcode | RWX Memory Detection | Identifies memory regions with read, write, and execute permissions |
| Binary Files | MZ Header Detection | Identifies memory with "MZ" magic bytes at the beginning |
| Process Hollowing | Set Thread Context Monitoring | Detects when a thread's context is modified to point to injected code |
| Remote Thread Injection | Create Remote Thread Monitoring | Identifies when a process creates a thread in another process |
| .NET Assemblies | .NET Assembly Load Hooks | Captures .NET assemblies being loaded from memory |
| Stack-based Execution | Stack Analysis | Identifies executable memory referenced from the stack |

Sources: [src/plugins/memdump/memdump.cpp:584-598](), [src/plugins/memdump/memdump.cpp:738-747](), [src/plugins/memdump/memdump.cpp:814-847](), [src/plugins/memdump/memdump.cpp:850-928](), [src/plugins/memdump/memdump.cpp:930-963]()

## Configuration Options

The memdump plugin can be configured with the following options:

```mermaid
classDiagram
    class "memdump_config" {
        +const char* memdump_dir
        +const char* dll_hooks_list
        +const char* clr_profile
        +const char* mscorwks_profile
        +const bool print_no_addr
        +const bool memdump_disable_free_vm
        +const bool memdump_disable_protect_vm
        +const bool memdump_disable_write_vm
        +const bool memdump_disable_terminate_proc
        +const bool memdump_disable_create_thread
        +const bool memdump_disable_set_thread
        +const bool memdump_disable_shellcode_detect
    }
```

| Option | Description |
|--------|-------------|
| --memdump-dir | Directory where memory dumps will be stored |
| --memdump-dll-hooks | JSON file listing DLLs and functions to hook for usermode monitoring |
| --clr-profile | JSON profile for .NET CLR (Common Language Runtime) |
| --mscorwks-profile | JSON profile for .NET Framework 2.0-3.5 runtime |
| --memdump-disable-free-vm | Disable monitoring of NtFreeVirtualMemory |
| --memdump-disable-protect-vm | Disable monitoring of NtProtectVirtualMemory |
| --memdump-disable-write-vm | Disable monitoring of NtWriteVirtualMemory |
| --memdump-disable-terminate-proc | Disable monitoring of NtTerminateProcess |
| --memdump-disable-create-thread | Disable monitoring of NtCreateThreadEx |
| --memdump-disable-set-thread | Disable monitoring of NtSetInformationThread |
| --memdump-disable-shellcode-detect | Disable shellcode detection heuristics |

Sources: [src/plugins/memdump/memdump.h:115-129](), [src/plugins/memdump/memdump.cpp:1007-1028]()

## Integration with DRAKVUF

The memdump plugin integrates with the core DRAKVUF system in the following ways:

```mermaid
flowchart TD
    subgraph "DRAKVUF Core"
        VMI["LibVMI API"]
        TrapSystem["Trap System"]
        OSAbstraction["OS Abstraction Layer"]
        UserHooks["User Mode Hooking"]
    end
    
    subgraph "memdump Plugin"
        MemdumpInit["memdump::memdump()"]
        DumpFunction["dump_memory_region()"]
        Heuristics["Heuristic Detection"]
        HookCallbacks["System Call Callbacks"]
    end
    
    MemdumpInit --> TrapSystem
    MemdumpInit --> UserHooks
    HookCallbacks --> VMI
    HookCallbacks --> OSAbstraction
    DumpFunction --> VMI
    Heuristics --> OSAbstraction
```

The plugin leverages:
- LibVMI for memory introspection and access
- DRAKVUF's trap system for hooking system calls and functions
- OS abstraction layer for handling Windows kernel structures
- User mode hooking system for monitoring user space functions

Sources: [src/plugins/memdump/memdump.cpp:965-1041](), [src/plugins/memdump/userhook.cpp:160-196]()

## Limitations and Performance Considerations

- Memory dumps can consume significant disk space during analysis
- Some hooks may produce false positives in legitimate software
- Memory regions marked as non-readable will be replaced with zeros in dumps
- Partial page dumps are aligned to page boundaries, which may include more data than needed
- Configuration options allow for disabling specific detection mechanisms to reduce overhead or false positives

Sources: [src/plugins/memdump/memdump.cpp:214-273](), [src/plugins/memdump/memdump.h:122-128]()

---

# Page: Socket Monitoring

# Socket Monitoring

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/plugins/socketmon/private.h](src/plugins/socketmon/private.h)
- [src/plugins/socketmon/socketmon.cpp](src/plugins/socketmon/socketmon.cpp)
- [src/plugins/socketmon/socketmon.h](src/plugins/socketmon/socketmon.h)

</details>



The Socket Monitoring (socketmon) plugin is a core component of DRAKVUF that monitors network activity within the guest virtual machine. This plugin captures TCP connections, UDP communications, and DNS queries, providing valuable insights into network communication patterns of processes running in the monitored environment. Through virtual machine introspection (VMI), socketmon is able to monitor network activity without installing any agents in the guest VM.

## Overview and Architecture

The socketmon plugin monitors network activities by hooking into both kernel (in tcpip.sys) and user-mode (in dnsapi.dll) functions. It supports a variety of Windows operating systems, with specific adjustments for different Windows versions and architectures (x86/x64).

```mermaid
flowchart TB
    subgraph "Socketmon Plugin"
        direction TB
        plugin["socketmon Plugin Class"]
        hooks["Hook Registration"]
        callbacks["Event Callbacks"]
        output["Output Formatting"]
    end

    subgraph "Kernel Hooks"
        tcp["TCP Connection Monitoring<br>(TcpCreateAndConnect)"]
        udp["UDP Message Monitoring<br>(UdpSendMessages)"]
    end

    subgraph "User-Mode Hooks"
        dns["DNS Query Monitoring<br>(DnsQuery_A/W/Ex)"]
    end

    subgraph "Guest OS"
        tcpip["tcpip.sys"]
        dnsapi["dnsapi.dll"]
        processes["User Processes"]
    end

    plugin --> hooks
    hooks --> tcp
    hooks --> udp
    hooks --> dns
    
    tcp --> tcpip
    udp --> tcpip
    dns --> dnsapi
    dnsapi --> processes
    tcpip --> processes
    
    tcp --> callbacks
    udp --> callbacks
    dns --> callbacks
    
    callbacks --> output
```

Sources: [src/plugins/socketmon/socketmon.cpp:1005-1006](), [src/plugins/socketmon/socketmon.h:126-151]()

### Main Components

The socketmon plugin consists of several interconnected components:

1. **Initialization and Hook Setup** - Registers hooks on kernel and user-mode functions
2. **TCP Monitoring** - Monitors TCP connection establishment through the tcpip.sys driver
3. **UDP Monitoring** - Tracks UDP message sending activities
4. **DNS Query Monitoring** - Captures DNS queries made by applications

### Windows Version Support

The plugin supports multiple Windows versions with version-specific memory offsets to correctly access network structure fields:

| Windows Version | x86 Support | x64 Support | TCP Function Hooked |
|-----------------|-------------|-------------|---------------------|
| Windows 7 SP1   | Yes         | Yes         | TcpCreateAndConnectTcbComplete |
| Windows 8.1     | No          | Yes         | TcpCreateAndConnectTcbComplete |
| Windows 10 (<1803) | No       | Yes         | TcpCreateAndConnectTcbComplete |
| Windows 10 (>=1803) | No      | Yes         | TcpCreateAndConnectTcbRateLimitComplete |
| Server 2016/2019 | No         | Yes         | TcpCreateAndConnectTcbComplete/TcpCreateAndConnectTcbRateLimitComplete |
| Windows 10 (21H2+) | No       | Yes         | TcpCreateAndConnectTcbRateLimitComplete |

Sources: [src/plugins/socketmon/socketmon.cpp:972-998](), [src/plugins/socketmon/private.h:319-367]()

## TCP Connection Monitoring

The plugin captures TCP connection information by hooking into TCP connection establishment functions in the Windows kernel. It extracts details such as:

- Source and destination IP addresses
- Source and destination ports
- Owner process information
- Connection state

```mermaid
sequenceDiagram
    participant App as "Application"
    participant TCP as "TCP/IP Stack"
    participant Hook as "Socketmon TCP Hook"
    participant DRAKVUF as "DRAKVUF Core"
    
    App->>TCP: Create TCP Connection
    TCP->>Hook: Call TcpCreateAndConnect
    Hook->>Hook: Extract Connection Info
    Hook->>DRAKVUF: Report TCP Connection
    DRAKVUF->>DRAKVUF: Format & Output
    Hook->>TCP: Continue Execution
    TCP->>App: Connection Result
```

Sources: [src/plugins/socketmon/socketmon.cpp:392-467](), [src/plugins/socketmon/socketmon.cpp:516-531]()

### TCP Structure Monitoring

The plugin accesses TCP connection information by parsing internal Windows structures:

1. For older Windows versions, it uses a callback-based approach with structure-specific parsing
2. For newer Windows versions, it directly accesses specific fields at known offsets

These structures contain information like:
- Address family (IPv4/IPv6)
- Local/remote ports
- IP addresses
- Owner process

The plugin supports different internal structures based on Windows version and architecture:
- `tcp_endpoint_x86` for 32-bit systems
- `tcp_endpoint_win81_x64` for Windows 8.1 x64
- `tcp_endpoint_win10_x64` for Windows 10 x64

Sources: [src/plugins/socketmon/private.h:150-193](), [src/plugins/socketmon/socketmon.cpp:468-513]()

## UDP Communication Monitoring

UDP monitoring is implemented by hooking the `UdpSendMessages` function. When UDP traffic is detected, the plugin extracts:

- Source and destination IP addresses
- Source and destination ports
- Owner process information
- Protocol details (UDPv4/UDPv6)

```mermaid
flowchart TD
    udp_hook["UdpSendMessages Hook"]
    extract["Extract UDP Info"]
    proc_info["Get Process Data"]
    ip_info["Extract IP Info"]
    port_info["Extract Port Info"]
    output["Format & Output"]
    
    udp_hook --> extract
    extract --> proc_info
    extract --> ip_info
    extract --> port_info
    proc_info --> output
    ip_info --> output
    port_info --> output
```

Sources: [src/plugins/socketmon/socketmon.cpp:616-669]()

### UDP Structure Parsing

The UDP structure parsing is version-specific and architecture-dependent:

1. The function obtains UDP information structure from the first parameter
2. It extracts remote IP and port information from either the message structure or the endpoint structure
3. It determines local port information from the UDP endpoint
4. It identifies the owner process to associate with the communication

The plugin handles both IPv4 and IPv6 communications, including converting IPv6-mapped IPv4 addresses back to IPv4 format for consistency.

Sources: [src/plugins/socketmon/socketmon.cpp:554-614](), [src/plugins/socketmon/private.h:238-272]()

## DNS Query Monitoring

DNS monitoring is implemented through user-mode hooks on functions in the dnsapi.dll library. The plugin monitors several DNS-related functions:

- `DnsQuery_A` (ASCII domain names)
- `DnsQuery_W` (Unicode domain names) 
- `DnsQuery_UTF8` (UTF-8 domain names)
- `DnsQueryEx`, `DnsQueryExA`, `DnsQueryExW` (Extended query functions)

```mermaid
flowchart LR
    subgraph "User Process"
        app["Application"]
        dnsapi["dnsapi.dll"]
    end
    
    subgraph "DRAKVUF"
        hook["DNS Function Hooks"]
        extract["Extract Domain Name"]
        output["Format & Output"]
    end
    
    app --> dnsapi
    dnsapi --> hook
    hook --> extract
    extract --> output
```

Sources: [src/plugins/socketmon/socketmon.cpp:673-838](), [src/plugins/socketmon/socketmon.cpp:942-955]()

### DNS Hook Implementation

The DNS hook mechanism works as follows:

1. During plugin initialization, it registers user-mode hooks for various DNS functions
2. When a hooked function is called, the plugin extracts the domain name parameter
3. For ASCII functions, it reads the domain name directly
4. For Unicode functions, it converts the Unicode string to ASCII
5. For extended query functions, it extracts the domain name from complex structures

The implementation handles the different parameter layouts for 32-bit and 64-bit applications, as well as differences between Windows versions.

Sources: [src/plugins/socketmon/socketmon.cpp:893-904](), [src/plugins/socketmon/private.h:293-306]()

## Integration with DRAKVUF

The socketmon plugin integrates with DRAKVUF by:

1. Registering with the DRAKVUF plugin system
2. Configuring kernel-level traps for TCP/IP functions
3. Setting up user-mode hooks for DNS functions
4. Processing trap/hook callbacks and presenting formatted output

```mermaid
flowchart TB
    init["Plugin Initialization"]
    tcpip_hooks["Register tcpip.sys Hooks"]
    dns_hooks["Register dnsapi.dll Hooks"]
    event_loop["DRAKVUF Event Loop"]
    tcp_event["TCP Event Handler"]
    udp_event["UDP Event Handler"]
    dns_event["DNS Event Handler"]
    output["Format & Output Results"]
    
    init --> tcpip_hooks
    init --> dns_hooks
    tcpip_hooks --> event_loop
    dns_hooks --> event_loop
    event_loop --> tcp_event
    event_loop --> udp_event
    event_loop --> dns_event
    tcp_event --> output
    udp_event --> output
    dns_event --> output
```

Sources: [src/plugins/socketmon/socketmon.cpp:911-1006](), [src/plugins/socketmon/socketmon.h:117-156]()

### Configuration and Requirements

To use the socketmon plugin, you need:

1. A JSON profile for tcpip.sys that contains the necessary symbol information
2. DRAKVUF built with user-mode hooking support (for DNS monitoring)

The plugin configuration structure accepts a `tcpip_profile` parameter specifying the path to the JSON profile file.

Sources: [src/plugins/socketmon/socketmon.h:112-115](), [src/plugins/socketmon/socketmon.cpp:928-932]()

## Output Format

The socketmon plugin provides detailed output for each network event detected:

### TCP Connection Events

TCP connection events include:
- Owner process name, PID, PPID and user ID
- Protocol (TCPv4/TCPv6)
- Local IP and port
- Remote IP and port

### UDP Communication Events

UDP events include:
- Owner process name, PID, PPID and user ID
- Protocol (UDPv4/UDPv6)
- Local IP and port
- Remote IP and port

### DNS Query Events

DNS query events include:
- Process information
- The queried domain name

Sources: [src/plugins/socketmon/socketmon.cpp:362-390](), [src/plugins/socketmon/socketmon.cpp:673-678]()

## Conclusion

The socketmon plugin provides comprehensive network activity monitoring for DRAKVUF. It operates transparently through virtual machine introspection, requiring no guest-side agents. The plugin supports multiple Windows versions and architectures, adapting to the internal structure changes between different OS versions.

By monitoring TCP connections, UDP communications, and DNS queries, socketmon provides valuable insights into the network behavior of processes running in the monitored virtual machine, making it an essential plugin for malware analysis and threat detection.

---

# Page: API Monitoring

# API Monitoring

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/libusermode/running.cpp](src/libusermode/running.cpp)
- [src/libusermode/uh-private.hpp](src/libusermode/uh-private.hpp)
- [src/libusermode/userhook.cpp](src/libusermode/userhook.cpp)
- [src/libusermode/userhook.hpp](src/libusermode/userhook.hpp)
- [src/libusermode/userhook_inject.cpp](src/libusermode/userhook_inject.cpp)
- [src/libusermode/userhook_pf.cpp](src/libusermode/userhook_pf.cpp)
- [src/plugins/apimon/apimon.cpp](src/plugins/apimon/apimon.cpp)
- [src/plugins/apimon/apimon.h](src/plugins/apimon/apimon.h)
- [src/plugins/rpcmon/private.h](src/plugins/rpcmon/private.h)
- [src/plugins/rpcmon/rpcmon.cpp](src/plugins/rpcmon/rpcmon.cpp)
- [src/plugins/rpcmon/rpcmon.h](src/plugins/rpcmon/rpcmon.h)

</details>



API Monitoring in DRAKVUF enables the observation and logging of user-mode API function calls made by processes in the guest virtual machine. This functionality is critical for comprehensive malware analysis as it reveals the behavior of malicious software by capturing the Windows API functions it invokes. This page explains the implementation and usage of the API monitoring subsystem in DRAKVUF, including both general API monitoring (apimon) and RPC monitoring (rpcmon).

For information about monitoring system calls, see [System Call Monitoring](#4.2).

## Overview

The API monitoring system consists of two main components:

1. The user-mode hooking library (`libusermode`) - Provides the infrastructure for hooking functions in user-mode DLLs
2. API monitoring plugins (`apimon` and `rpcmon`) - Use the hooking infrastructure to monitor specific API calls

The system works by detecting when applications load DLLs, analyzing the DLLs' export tables, and setting up hooks on target functions. When hooked functions are called, DRAKVUF intercepts the calls, captures details such as function arguments and return values, and logs this information.

```mermaid
graph TD
    subgraph "DRAKVUF Core"
        direction LR
        LibDrakvuf["libdrakvuf"]
        LibUsermode["libusermode"]
        VMI["LibVMI"]
    end

    subgraph "API Monitoring Plugins"
        direction LR
        Apimon["apimon plugin"]
        Rpcmon["rpcmon plugin"]
    end

    subgraph "Guest OS"
        direction LR
        DLLs["Loaded DLLs"]
        Process["User Process"]
        APICalls["API Function Calls"]
    end

    Process -- "loads" --> DLLs
    Process -- "makes" --> APICalls
    DLLs -- "contain" --> APICalls
    
    Apimon -- "uses" --> LibUsermode
    Rpcmon -- "uses" --> LibUsermode
    LibUsermode -- "hooks" --> APICalls
    LibUsermode -- "uses" --> LibDrakvuf
    LibDrakvuf -- "uses" --> VMI
    VMI -- "introspects" --> Process
```

Sources: [src/libusermode/userhook.cpp:105-116](), [src/plugins/apimon/apimon.cpp:314-339](), [src/plugins/rpcmon/rpcmon.cpp:467-475]()

## User-mode Hooking Mechanism

The API monitoring system relies on DRAKVUF's user-mode hooking mechanism, which enables placing hooks on functions within DLLs loaded in processes. This mechanism observes when DLLs are loaded and resolves the virtual addresses of target functions.

### DLL Loading Detection

DRAKVUF detects DLL loading by hooking key Windows system calls:

- `NtMapViewOfSection` - Used by 64-bit processes to map DLLs into memory
- `NtProtectVirtualMemory` - Often called during DLL loading to set memory protection

When these functions are called, DRAKVUF examines the parameters to determine if a DLL is being loaded and identifies the DLL using its file name.

```mermaid
sequenceDiagram
    participant Process as "User Process"
    participant NtMap as "NtMapViewOfSection"
    participant NtProtect as "NtProtectVirtualMemory"
    participant LibUsermode as "libusermode"
    participant Plugins as "API Monitoring Plugins"
    
    Process->>NtMap: Call to map DLL into memory
    NtMap->>LibUsermode: Interception via hook
    LibUsermode->>LibUsermode: Extract DLL information
    LibUsermode->>Plugins: Notify of DLL discovery
    Plugins->>LibUsermode: Request hooks on target functions
    LibUsermode->>LibUsermode: Resolve function addresses
    LibUsermode->>LibUsermode: Setup breakpoints
    NtMap-->>Process: Return to process execution
    
    Note over Process,Plugins: Alternatively via NtProtectVirtualMemory
    Process->>NtProtect: Call to change memory protection
    NtProtect->>LibUsermode: Interception via hook
    LibUsermode->>LibUsermode: Extract DLL information
    LibUsermode->>Plugins: Notify of DLL discovery
    Plugins->>LibUsermode: Request hooks on target functions
    LibUsermode->>LibUsermode: Resolve function addresses
    LibUsermode->>LibUsermode: Setup breakpoints
    NtProtect-->>Process: Return to process execution
```

Sources: [src/libusermode/userhook.cpp:541-607](), [src/libusermode/userhook.cpp:610-677]()

### Function Hooking Process

Once a DLL is detected, the hooking process follows these steps:

1. Extract DLL metadata and verify if it's one we want to monitor
2. Ensure the DLL's export table is readable (triggering page faults if needed)
3. Resolve target function addresses either by name or offset
4. Create breakpoint traps at the resolved physical addresses
5. Register callback functions to be executed when the hooks are triggered

```mermaid
graph TD
    subgraph "DLL Discovery Phase"
        DetectDLL["Detect DLL Loading"] --> CheckMeta["Check DLL Metadata"]
        CheckMeta --> IsInteresting{"Is DLL of interest?"}
        IsInteresting -- "Yes" --> LoadExports["Ensure Export Table is Loaded"]
        IsInteresting -- "No" --> Skip["Skip DLL"]
    end
    
    subgraph "Hook Setup Phase"
        LoadExports --> ResolveAddrs["Resolve Function Addresses"]
        ResolveAddrs --> SetupTraps["Create Breakpoint Traps"]
        SetupTraps --> RegisterCB["Register Callbacks"]
    end
    
    subgraph "Execution Phase"
        RegisterCB --> WaitCall["Wait for API Call"]
        WaitCall --> TriggerHook["Hook Triggered"]
        TriggerHook --> ExecuteCB["Execute Callback"]
        ExecuteCB --> SetReturnHook{"Need Return Value?"}
        SetReturnHook -- "Yes" --> PlaceRetHook["Place Return Hook"]
        SetReturnHook -- "No" --> Continue["Continue Execution"]
        PlaceRetHook --> ContinueToRet["Continue to Return"]
        ContinueToRet --> CaptureRet["Capture Return Value"]
    end
```

Sources: [src/libusermode/userhook.cpp:219-261](), [src/libusermode/userhook.cpp:304-341](), [src/libusermode/userhook.cpp:379-409]()

### Page Fault Handling

In some cases, the memory pages containing DLL functions may not be loaded yet. The hooking system handles this by:

1. Detecting when a target page is not in memory
2. Triggering a page fault to load the page into memory
3. Retrying the hook setup once the page is available

DRAKVUF supports two methods for page fault handling:

- Direct page fault injection using VMI
- Code injection using `MmCopyVirtualMemory` (when injection mode is enabled)

Sources: [src/libusermode/userhook_pf.cpp:153-217](), [src/libusermode/userhook_inject.cpp:168-262]()

## API Monitoring Plugin (apimon)

The `apimon` plugin leverages the user-mode hooking infrastructure to monitor general API calls made by processes in the guest VM.

### Key Features

- Monitors API calls from specified DLLs based on a configuration file
- Captures function arguments and return values
- Logs API calls with their parameters and additional contextual information
- Resolves module information to identify where API calls originate

### Plugin Initialization

The plugin is initialized with:

1. A path to a DLL hooks configuration file
2. Output format options for logging

The configuration file defines which DLLs and functions to monitor.

```mermaid
flowchart TD
    subgraph "Plugin Initialization"
        Init["Initialize apimon plugin"] --> LoadConfig["Load DLL hooks configuration"]
        LoadConfig --> RegisterCB["Register DLL discovery callback"]
    end

    subgraph "Hook Configuration"
        HookConfig["Hook configuration file"] --> DLLList["List of DLLs to monitor"]
        DLLList --> Functions["Functions to hook in each DLL"]
        Functions --> Parameters["Parameter definitions"]
    end

    subgraph "Runtime Monitoring"
        Discovered["DLL discovered in process"] --> OnDiscovered["on_dll_discovered callback"]
        OnDiscovered --> RequestHooks["Request hooks on target functions"]
        RequestHooks --> HookSetup["Hooks established"]
        HookSetup --> Wait["Wait for API calls"]
    end

    HookConfig --> LoadConfig
```

Sources: [src/plugins/apimon/apimon.cpp:391-427]()

### Processing API Calls

When a hooked API function is called, the plugin:

1. Captures function arguments
2. Places a return hook if needed to capture the return value
3. Formats and logs the API call information
4. For some specific APIs (like cryptographic functions), extracts additional details

```mermaid
sequenceDiagram
    participant Process as "User Process"
    participant Hook as "API Hook"
    participant Apimon as "apimon plugin"
    participant ReturnHook as "Return Hook"
    participant Output as "Output Log"
    
    Process->>Hook: Call hooked API function
    Hook->>Apimon: Trigger callback
    Apimon->>Apimon: Extract function arguments
    
    alt No return value needed
        Apimon->>Output: Log API call details
    else Return value needed
        Apimon->>ReturnHook: Place return hook
        Hook-->>Process: Continue execution
        Process->>ReturnHook: Return from API call
        ReturnHook->>Apimon: Trigger return callback
        Apimon->>Output: Log API call with return value
    end
```

Sources: [src/plugins/apimon/apimon.cpp:212-266](), [src/plugins/apimon/apimon.cpp:149-195]()

## RPC Monitoring Plugin (rpcmon)

The `rpcmon` plugin is specifically designed to monitor Remote Procedure Call (RPC) activities in Windows systems. It focuses on RPC-related functions and provides detailed information about RPC interfaces and procedures.

### RPC Functions Monitored

The plugin hooks into key RPC functions:

- `NdrClientCall`, `NdrClientCall2`, `NdrClientCall3`, `NdrClientCall4` - Client-side RPC calls
- `NdrAsyncClientCall`, `NdrAsyncClientCall2` - Asynchronous client-side RPC calls
- `I_RpcSend`, `I_RpcReceive`, `I_RpcSendReceive` - Low-level RPC communication functions

```mermaid
graph TD
    subgraph "RPC Client Functions"
        NdrClient["NdrClientCall/2/3/4"]
        NdrAsync["NdrAsyncClientCall/2"]
    end
    
    subgraph "RPC Transport Functions"
        IRpc["I_RpcSend/Receive/SendReceive"]
    end
    
    subgraph "RPC Data Analysis"
        ExtractProcNum["Extract Procedure Number"]
        ExtractIface["Extract Interface GUIDs"]
        AnalyzeParams["Analyze RPC Parameters"]
    end
    
    subgraph "Output"
        LogRPC["Log RPC Call Details"]
    end
    
    NdrClient --> ExtractProcNum
    NdrClient --> ExtractIface
    NdrAsync --> ExtractProcNum
    NdrAsync --> ExtractIface
    IRpc --> ExtractIface
    
    ExtractProcNum --> AnalyzeParams
    ExtractIface --> AnalyzeParams
    AnalyzeParams --> LogRPC
```

Sources: [src/plugins/rpcmon/rpcmon.cpp:524-532](), [src/plugins/rpcmon/rpcmon.cpp:196-353]()

### RPC Data Extraction

The plugin extracts detailed information about RPC calls:

- **Interface IDs** - GUIDs that identify RPC interfaces
- **Procedure Numbers** - Identifying which procedure within an interface is being called
- **Transfer Syntax** - Information about data representation

This information is particularly valuable for understanding communication between components in a Windows system.

Sources: [src/plugins/rpcmon/rpcmon.cpp:352-402](), [src/plugins/rpcmon/private.h:109-133]()

## Usage and Configuration

### Hook Configuration File

API monitoring requires a configuration file that specifies which DLLs and functions to hook. The file uses a JSON format to define:

- Target DLLs to monitor
- Functions within each DLL to hook
- Arguments to capture and how to interpret them

Example configuration structure:

```
{
    "dll1.dll": {
        "functions": [
            {
                "name": "Function1",
                "actions": {
                    "log": true
                },
                "arguments": []
            },
            {
                "name": "Function2",
                "actions": {
                    "log": true
                },
                "arguments": [
                    {"type": "int"},
                    {"type": "unicode_string"}
                ]
            }
        ]
    },
    "dll2.dll": {
        ...
    }
}
```

Sources: [src/plugins/apimon/apimon.cpp:400-406](), [src/libusermode/userhook.cpp:994-1000]()

### System Requirements

API monitoring is not supported on all Windows versions and architectures:

- Windows 10 build 15063 or higher is required
- For page fault-based hooking (non-injection mode), only 64-bit Windows is supported
- Injection-based hooking supports both 32-bit and 64-bit Windows

Sources: [src/libusermode/userhook.cpp:848-871]()

## Limitations and Considerations

1. **Memory Pages Must Be Present**: The hooking mechanism relies on the ability to set breakpoints on physical memory pages. If a target function is in a page that never gets loaded, the hook won't be triggered.

2. **Copy-on-Write Handling**: When Windows creates a copy of a page due to Copy-on-Write, DRAKVUF must detect this and update the breakpoints to the new physical page.

3. **Process Termination**: Hooks need to be cleaned up when processes terminate to avoid resource leaks and false positives.

4. **Performance Impact**: Extensive API hooking can impact the performance of the guest VM, especially when many hooks are active.

Sources: [src/libusermode/userhook.cpp:766-831](), [src/libusermode/userhook.cpp:683-713]()

## Implementation Details

### DLL Target Entry

Each target function hook is represented by a `hook_target_entry_t` structure that includes:

- Function name or offset
- Current hook state (FIRST_TRY, PAGEFAULT_RETRY, OK, or FAILED)
- Callback function for hook execution
- Argument printers for interpreting parameters
- Process ID and additional metadata

This structure is used to manage the lifecycle of each hook from registration to execution.

Sources: [src/libusermode/userhook.hpp:130-177]()

### Hook Registration Flow

```mermaid
sequenceDiagram
    participant Plugin as "API Monitoring Plugin"
    participant Userhook as "userhook library"
    participant DllView as "dll_view_t"
    participant Target as "hook_target_entry_t"
    
    Plugin->>Userhook: register_usermode_callback()
    Note over Plugin,Userhook: Register for DLL discovery notifications
    
    Userhook->>Plugin: on_dll_discovered callback
    Plugin->>Userhook: request_usermode_hook()
    Userhook->>DllView: Add target to DLL hooks list
    
    Userhook->>Userhook: resolve_dll_targets()
    Userhook->>Userhook: trap_loaded_dll_targets()
    
    loop For each target
        Userhook->>Target: Resolve function address
        Userhook->>Target: Create trap
        Userhook->>Target: Update state to HOOK_OK
    end
    
    Userhook->>Plugin: on_dll_hooked callback
```

Sources: [src/libusermode/userhook.cpp:833-843](), [src/plugins/apimon/apimon.cpp:311-331](), [src/plugins/apimon/apimon.cpp:334-338]()

## Related Plugins and Components

### Key Related Components:

1. **syscalls**: Monitors system calls at the kernel level
2. **procmon**: Monitors process creation and termination
3. **filetracer**: Tracks file operations
4. **socketmon**: Monitors network activity
5. **libusermode**: Core library for user-mode hooking used by apimon and rpcmon

For more information about syscall monitoring, see [System Call Monitoring](#4.2).

Sources: [src/libusermode/userhook.cpp:107-115]()

---

# Page: Development

# Development

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.github/workflows/container-compile.yml](.github/workflows/container-compile.yml)
- [.github/workflows/coverity.yml](.github/workflows/coverity.yml)
- [.github/workflows/deb.yml](.github/workflows/deb.yml)
- [Makefile.am](Makefile.am)
- [meson.build](meson.build)
- [meson_options.txt](meson_options.txt)
- [scripts/complexity.sh](scripts/complexity.sh)
- [src/librepl/Makefile.am](src/librepl/Makefile.am)
- [src/librepl/librepl.h](src/librepl/librepl.h)
- [src/librepl/repl.cpp](src/librepl/repl.cpp)
- [src/plugins/meson.build](src/plugins/meson.build)

</details>



This page provides comprehensive resources and guidelines for developers who want to contribute to or extend DRAKVUF's functionality. It covers development environment setup, build configurations, CI/CD pipeline, code quality tools, interactive debugging, and plugin creation.

## Development Environment Setup

DRAKVUF's development environment relies on several key tools and dependencies. The project uses both meson/ninja and autotools build systems, with meson being the recommended modern approach.

### Required Dependencies

To start developing for DRAKVUF, you'll need the following dependencies:

```
build-essential clang llvm lld
flex bison
libjson-c-dev liblzo2-dev libglib2.0-dev
meson ninja-build
```

For REPL debugging support, additional dependencies are required:

```
python3-dev python3-ipython ctypesgen
```

### Setting Up the Environment

1. Clone the repository:
   ```bash
   git clone https://github.com/tklengyel/drakvuf.git
   cd drakvuf
   git submodule update --init
   ```

2. Install build dependencies (example on Debian/Ubuntu):
   ```bash
   sudo apt-get install build-essential clang llvm lld flex bison \
       libjson-c-dev liblzo2-dev libglib2.0-dev meson ninja-build
   ```

3. Build Xen and LibVMI from submodules (or install from packages)

Sources: [.github/workflows/ci.yml:24-92](), [.github/workflows/container-compile.yml:23-82]()

## Build System Configuration

DRAKVUF supports two build systems: meson (recommended) and autotools. The meson build system offers more flexibility and better integration with modern development tools.

### Meson Build System

The meson build system provides numerous configuration options for customizing DRAKVUF builds.

#### Basic Build Commands

```bash
# Configure with defaults
meson setup build --native-file llvm.ini

# Build
ninja -C build

# Install
sudo ninja -C build install
```

#### Common Build Options

```bash
# Debug build with sanitizers
meson setup build --native-file llvm.ini -Dbuildtype=debug -Db_sanitize=address,undefined

# Enable REPL for interactive debugging
meson setup build --native-file llvm.ini -Drepl=true

# Thread safety build
meson setup build --native-file llvm.ini -Dthreadsafety=true

# Disable specific plugins
meson setup build --native-file llvm.ini -Dplugin-syscalls=false
```

#### Key Configuration Options

| Option | Description | Default |
|--------|-------------|---------|
| `buildtype` | Build type (debug, release, etc.) | release |
| `hardening` | Enable security hardening options | true |
| `repl` | Enable Python REPL interface | false |
| `threadsafety` | Enable thread safety | false |
| `plugin-*` | Enable/disable specific plugins | varies |
| `coverage` | Enable code coverage instrumentation | false |

Sources: [meson.build:1-219](), [meson_options.txt:1-59]()

### Plugin Configuration

DRAKVUF's plugin system is highly configurable at build time. Plugins can be selectively enabled or disabled:

```bash
# Disable specific plugins
meson setup build -Dplugin-syscalls=false -Dplugin-filetracer=false

# Minimal build with only core plugins
meson setup build -Dplugin-syscalls=true -Dplugin-procmon=true -Dplugin-filetracer=true
```

Here's a diagram of the plugin configuration system:

```mermaid
flowchart TD
    subgraph "Build Configuration"
        config["Meson Configuration"]
        options["Plugin Options"]
        build["Build Process"]
    end
    
    subgraph "Plugin System"
        plugin_base["Plugin Base Class"]
        plugin_registry["Plugin Registry"]
        enabled_plugins["Enabled Plugins"]
    end
    
    config -->|"Defines options"| options
    options -->|"Sets ENABLE_PLUGIN_X macros"| build
    build -->|"Compiles enabled plugins"| enabled_plugins
    plugin_base -->|"Inherited by"| enabled_plugins
    enabled_plugins -->|"Registered in"| plugin_registry
```

Sources: [src/plugins/meson.build:1-418](), [meson_options.txt:11-58]()

## CI/CD Pipeline

DRAKVUF employs a comprehensive CI/CD pipeline using GitHub Actions to ensure code quality and compatibility across different environments.

### CI Workflow

The CI pipeline performs these key operations:

1. Building and testing on multiple Ubuntu versions
2. Various compilation modes (debug, release, sanitizers) 
3. Code quality analysis
4. Package generation
5. Docker image creation

```mermaid
flowchart TD
    PR["Pull Request / Push"] --> Init["Initialize Environment"]
    Init --> Matrix["Matrix Builds"]
    Init --> CodeQuality["Code Quality Checks"]
    Init --> PackageBuild["Package Building"]
    
    subgraph "Matrix Builds"
        Compile["Compile with various flags"]
        TarBuild["Build from tarball"]
        Compile --> Test["Run tests"]
    end
    
    subgraph "Code Quality Checks"
        CodeQL["CodeQL Analysis"]
        ScanBuild["Clang Scan-build"]
        Complexity["Cognitive Complexity"]
    end
    
    subgraph "Package Building"
        DebPkg["Build .deb packages"]
        InstallTest["Test package installation"]
        Registry["Push to Docker registry"]
    end
    
    Matrix --> MergeCheck["Merge Decision"]
    CodeQuality --> MergeCheck
    PackageBuild --> Release["Release Artifacts"]
```

Sources: [.github/workflows/ci.yml:1-418](), [.github/workflows/deb.yml:1-156](), [.github/workflows/container-compile.yml:1-88]()

### Key CI Jobs

| Job | Purpose |
|-----|---------|
| `compile` | Builds DRAKVUF with different compiler flags and configurations |
| `tarbuild` | Tests building from the distributed tarball |
| `codeql-analyze` | Runs CodeQL security scanning |
| `scan-build` | Performs static analysis with Clang's scan-build |
| `cognitive-complexity` | Analyzes and limits code complexity |
| `deb` | Builds Debian/Ubuntu packages for multiple distributions |
| `install` | Verifies package installation |
| `registry` | Publishes Docker images to Docker Hub |

Sources: [.github/workflows/ci.yml:98-291](), [.github/workflows/deb.yml:13-156]()

## Code Quality Tools

DRAKVUF maintains code quality through various automated tools and processes.

### Cognitive Complexity Analysis

The project enforces cognitive complexity limits to keep functions readable and maintainable. The script `scripts/complexity.sh` identifies complex functions and prevents PRs from increasing overall complexity.

```bash
# Run complexity analysis
./scripts/complexity.sh
```

The tool reports functions with a complexity score over 25 and measures the total complexity across the project.

Sources: [scripts/complexity.sh:1-31](), [.github/workflows/ci.yml:339-417]()

### Static Analysis

DRAKVUF employs multiple static analysis tools:

1. **Clang Static Analyzer** (scan-build): For general static analysis
2. **CodeQL**: For security vulnerability detection
3. **Coverity Scan**: For comprehensive static analysis (on main branch)

```mermaid
flowchart LR
    subgraph "Static Analysis"
        scan["Clang Scan-build"]
        codeql["GitHub CodeQL"]
        coverity["Coverity Scan"]
    end
    
    code["Source Code"] --> scan
    code --> codeql
    code --> coverity
    
    scan -->|"Reports issues"| pr["Pull Request"]
    codeql -->|"Security alerts"| pr
    coverity -->|"Defect reports"| devs["Developers"]
```

Sources: [.github/workflows/ci.yml:292-338](), [.github/workflows/ci.yml:231-291](), [.github/workflows/coverity.yml:1-111]()

## Interactive Debugging with REPL

DRAKVUF provides a powerful interactive debugging interface through REPL (Read-Eval-Print Loop), which allows developers to interact with DRAKVUF internals at runtime using Python.

### Enabling REPL

To use REPL:

1. Build DRAKVUF with REPL support:
   ```bash
   meson setup build --native-file llvm.ini -Drepl=true
   ninja -C build
   ```

2. Install required Python dependencies:
   ```bash
   python3 -m venv venv
   source venv/bin/activate
   pip install ctypesgen ipython
   ```

### Using REPL for Debugging

The REPL interface provides direct access to DRAKVUF's internal structures and functions through Python bindings, allowing for interactive exploration and modification of the system's state.

```mermaid
sequenceDiagram
    participant User
    participant REPL as "REPL Interface"
    participant PyDrakvuf as "Python Bindings"
    participant DRAKVUF as "DRAKVUF Core"
    
    User->>REPL: Start repl executable
    REPL->>PyDrakvuf: Initialize Python environment
    PyDrakvuf->>DRAKVUF: Interface with drakvuf_t handle
    DRAKVUF->>PyDrakvuf: Expose internal structures
    PyDrakvuf->>REPL: Provide IPython shell
    REPL->>User: Interactive prompt
    
    User->>REPL: Execute Python commands
    REPL->>PyDrakvuf: Call DRAKVUF API
    PyDrakvuf->>DRAKVUF: Perform operations
    DRAKVUF->>PyDrakvuf: Return results
    PyDrakvuf->>REPL: Format output
    REPL->>User: Display results
```

### Key REPL Features

In the REPL environment, you can:

- Access trap information via `trap_info` variable
- Manipulate DRAKVUF internals using Python
- Inspect memory and registers of guest VMs
- Test and develop new analysis techniques interactively
- Set the return value with `retval` to control event responses

Sources: [src/librepl/repl.cpp:1-214](), [src/librepl/librepl.h:1-121](), [src/librepl/Makefile.am:149-156]()

## Creating Custom Plugins

DRAKVUF's plugin architecture allows developers to extend its functionality by creating custom plugins.

### Plugin Architecture Overview

Plugins in DRAKVUF are C++ classes that inherit from the plugin base class and register callback functions for specific events.

```mermaid
classDiagram
    class plugin {
        +plugin(drakvuf_t drakvuf, output_format_t output)
        +~plugin()
        +start()
        +stop()
    }
    
    class custom_plugin {
        -drakvuf_t drakvuf
        -event_response_t event_callback(drakvuf_t, drakvuf_trap_info_t*)
        -register_traps()
        +custom_plugin(drakvuf_t drakvuf, const plugin_config_t*)
        +~custom_plugin()
    }
    
    plugin <|-- custom_plugin
```

### Plugin Development Process

1. **Create plugin files**: Create your plugin source files in the `src/plugins/` directory
2. **Implement the plugin class**: Inherit from the `plugin` base class
3. **Register event callbacks**: Use `drakvuf_register_trap()` for the events you want to monitor
4. **Add plugin to build system**: Update `src/plugins/meson.build` and `meson_options.txt`
5. **Enable the plugin**: Build with `-Dplugin-yourplugin=true`

### Plugin Integration

To integrate your plugin into the DRAKVUF build system:

1. Add your plugin option to `meson_options.txt`:
   ```
   option('plugin-yourplugin', type : 'boolean', value : true)
   ```

2. Add your plugin source files to `src/plugins/meson.build`:
   ```
   if get_option('plugin-yourplugin')
       plugin_sources += 'yourplugin/yourplugin.cpp'
       config_h.set('ENABLE_PLUGIN_YOURPLUGIN', 1)
   endif
   ```

3. Update the `drakvuf_plugins` class in `src/plugins/plugins.cpp` to register your plugin

Sources: [src/plugins/meson.build:1-418](), [meson_options.txt:11-58]()

## Packaging and Distribution

DRAKVUF supports building Debian/Ubuntu packages for easy distribution and installation.

### Building Packages

DRAKVUF's CI pipeline automatically builds packages for multiple distributions:

- Debian Bookworm
- Ubuntu Jammy (22.04)
- Ubuntu Noble (24.04)

You can manually build packages using:

```bash
# Build packages for your current distribution
./package/build.sh
```

### Docker Images

Official DRAKVUF Docker images are published to Docker Hub as `tklengyel/drakvuf:latest`. These images contain pre-built DRAKVUF with all dependencies.

```bash
# Pull the latest Docker image
docker pull tklengyel/drakvuf:latest

# Run DRAKVUF in a container
docker run -it --privileged tklengyel/drakvuf:latest
```

Sources: [.github/workflows/deb.yml:13-156]()

---

# Page: CI/CD Pipeline

# CI/CD Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.github/workflows/container-compile.yml](.github/workflows/container-compile.yml)
- [.github/workflows/coverity.yml](.github/workflows/coverity.yml)
- [.github/workflows/deb.yml](.github/workflows/deb.yml)
- [Makefile.am](Makefile.am)
- [scripts/complexity.sh](scripts/complexity.sh)
- [src/librepl/Makefile.am](src/librepl/Makefile.am)
- [src/librepl/librepl.h](src/librepl/librepl.h)
- [src/librepl/repl.cpp](src/librepl/repl.cpp)

</details>



This document describes the continuous integration and continuous delivery pipeline implemented for the DRAKVUF project. The pipeline automates building, testing, and deploying DRAKVUF across multiple platforms and configurations to ensure code quality and reliability.

For information about interactive debugging with REPL, see [Interactive Debugging with REPL](#5.2).

## Overview

DRAKVUF implements a comprehensive CI/CD pipeline using GitHub Actions to automate its development workflow. The pipeline handles code quality checks, cross-platform testing, package building, and deployment of releases. It runs on pull requests to validate changes and on merges to the main branch to produce deployable artifacts.

```mermaid
flowchart TD
    PR["Pull Request"]-->CI["CI Pipeline"]
    Push["Push to main"]-->CI
    Push-->PackageBuild["Package Build"]
    
    CI-->Init["Initialize Environment"]
    Init-->Compile["Compile Test Matrix"]
    Init-->Tarbuild["Tarball Build"]
    Init-->CodeQL["CodeQL Analysis"]
    Init-->ScanBuild["Clang Scan-Build"]
    Init-->Complexity["Cognitive Complexity"]
    
    PackageBuild-->Debian["Debian Package"]
    PackageBuild-->ContainerReg["Container Registry"]
    
    Debian-->InstallTest["Installation Test"]
    Debian-->Release["GitHub Release"]
    
    classDef workflow stroke-width:2px;
    classDef job stroke-dasharray: 5 5;
    
    class CI,PackageBuild workflow;
    class Init,Compile,Tarbuild,CodeQL,ScanBuild,Complexity,Debian,ContainerReg,InstallTest,Release job;
```

Sources: [.github/workflows/ci.yml](), [.github/workflows/deb.yml](), [.github/workflows/container-compile.yml](), [.github/workflows/coverity.yml]()

## Workflow Architecture

DRAKVUF's CI/CD pipeline consists of multiple workflows that handle different aspects of the build and delivery process:

```mermaid
flowchart LR
    subgraph "CI Workflows"
        CI["ci.yml\nMain CI Pipeline"]
        CC["container-compile.yml\nContainer Testing"]
        COV["coverity.yml\nCoverity Scan"]
        DEB["deb.yml\nPackage Building"]
    end
    
    subgraph "Key Components"
        Init["Initialize Environment"]
        Cache["Caching System"]
        Matrix["Test Matrix"]
        Analysis["Code Analysis"]
        Build["Build System"]
        Deploy["Deployment"]
    end
    
    CI-->Init
    CI-->Cache
    CI-->Matrix
    CI-->Analysis
    CI-->Build
    
    CC-->Init
    CC-->Cache
    CC-->Build
    
    COV-->Init
    COV-->Cache
    COV-->Analysis
    
    DEB-->Init
    DEB-->Cache
    DEB-->Build
    DEB-->Deploy
```

Sources: [.github/workflows/ci.yml](), [.github/workflows/deb.yml](), [.github/workflows/container-compile.yml](), [.github/workflows/coverity.yml]()

## Main CI Workflow

The main CI workflow (`ci.yml`) is the primary testing pipeline that runs a comprehensive set of checks and tests. It executes on both pull requests and pushes to the main branch.

### Initialization

The initialization job sets up the environment, installs dependencies, and prepares the build environment with the required components:

1. Checks out the repository
2. Installs dependencies
3. Builds and caches Xen
4. Builds and caches LibVMI

The initialization step creates cached artifacts that are reused by subsequent jobs to avoid redundant work.

Sources: [.github/workflows/ci.yml:15-96]()

### Compilation Matrix

The compilation job tests building DRAKVUF with different combinations of:

1. Operating system versions (Ubuntu 22.04, Ubuntu 24.04)
2. Build configurations:
   - Default build
   - Debug build (no LTO)
   - Debug build with specific plugins disabled
   - Debug build with sanitizers (address, undefined)
   - Debug build with REPL support
   - Debug build with thread safety enabled

This matrix approach ensures that DRAKVUF builds correctly across multiple platforms and configurations, helping to identify platform-specific issues early.

Sources: [.github/workflows/ci.yml:98-162]()

### Tarball Build

The tarball build job tests creating and building from a distribution tarball. This verifies that the project's autoconf/automake configuration works correctly for source distributions.

Sources: [.github/workflows/ci.yml:164-230]()

### Code Analysis

The CI pipeline includes several static analysis tools to ensure code quality:

#### CodeQL Analysis

CodeQL performs deep static analysis to identify security vulnerabilities and code quality issues.

Sources: [.github/workflows/ci.yml:231-290]()

#### Scan-Build

Clang's scan-build tool detects potential bugs and memory management issues through static analysis.

Sources: [.github/workflows/ci.yml:292-338]()

#### Cognitive Complexity

The cognitive complexity check measures the complexity of functions to ensure maintainability:

1. Calculates complexity scores for functions
2. Compares complexity scores against a baseline from the main branch
3. Fails the build if complexity increases significantly

This enforces code simplicity and prevents the introduction of overly complex functions.

Sources: [.github/workflows/ci.yml:339-417](), [scripts/complexity.sh]()

## Package Building

The `deb.yml` workflow handles building Debian packages for different distributions and deploying them for release.

```mermaid
flowchart TD
    Push["Push/PR Event"]-->PackageBuild["Package Build Job"]
    
    PackageBuild-->|"Matrix"| DebianBuild["Debian:Bookworm Build"]
    PackageBuild-->|"Matrix"| UbuntuJammy["Ubuntu:Jammy Build"]
    PackageBuild-->|"Matrix"| UbuntuNoble["Ubuntu:Noble Build"]
    
    DebianBuild & UbuntuJammy & UbuntuNoble --> Artifacts["Build Artifacts"]
    
    Artifacts-->|"On PR"| InstallTest["Installation Test"]
    Artifacts-->|"On main"| Release["GitHub Release\ntklengyel/drakvuf-builds"]
    Artifacts-->|"On main"| DockerHub["Docker Hub Image"]
    
    subgraph "Package Build Process"
        GetVersion["Generate Version Info"]
        CacheXen["Cache Xen Dependencies"]
        BuildPkg["Build Package"]
        UploadArtifact["Upload Artifacts"]
    end
    
    PackageBuild-->GetVersion-->CacheXen-->BuildPkg-->UploadArtifact
```

Sources: [.github/workflows/deb.yml]()

### Build Process

The package build process:

1. Determines the DRAKVUF and Xen versions
2. Caches intermediate build artifacts to speed up builds
3. Builds packages for each distribution in the matrix
4. Uploads packages as artifacts

Sources: [.github/workflows/deb.yml:13-61]()

### Release Automation

When changes are pushed to the main branch, the workflow:

1. Collects all built packages
2. Creates a new release in the `tklengyel/drakvuf-builds` repository
3. Uploads all packages to the GitHub release

Sources: [.github/workflows/deb.yml:63-94]()

### Installation Testing

After building packages, the workflow verifies that they can be installed correctly:

1. Runs a container with each target distribution
2. Attempts to install the built packages
3. Reports success or failure

Sources: [.github/workflows/deb.yml:96-121]()

### Container Registry

For easier deployment, the workflow also:

1. Builds a Docker container with DRAKVUF installed
2. Pushes the container to Docker Hub as `tklengyel/drakvuf:latest`

Sources: [.github/workflows/deb.yml:123-156]()

## Container Compilation

The `container-compile.yml` workflow performs compilation tests directly within containers to ensure compatibility with different Linux distributions:

1. Debian Bookworm
2. Ubuntu Jammy
3. Ubuntu Noble

This approach helps identify distribution-specific issues that might not be evident with the standard CI environment.

Sources: [.github/workflows/container-compile.yml]()

## Coverity Scan

The `coverity.yml` workflow runs Coverity static code analysis, which provides deep insights into potential bugs, security vulnerabilities, and code quality issues:

1. Runs on pushes to the main branch
2. Builds Xen and LibVMI dependencies
3. Compiles DRAKVUF with Coverity Scan tools
4. Submits results to the Coverity Scan dashboard

Sources: [.github/workflows/coverity.yml]()

## Caching Strategy

Caching is a key component of the CI/CD pipeline, significantly reducing build times by preserving intermediate build artifacts:

```mermaid
flowchart TD
    Job["CI/CD Job"]-->|"Check"| CacheExists{"Cache\nExists?"}
    
    CacheExists-->|"Yes"| RestoreCache["Restore Cache"]-->BuildStep["Build Step"]
    CacheExists-->|"No"| BuildDeps["Build Dependencies"]-->SaveCache["Save Cache"]-->BuildStep
    
    subgraph "Cache Keys"
        XenCache["Xen: Matrix OS + Xen commit hash"]
        LibVMICache["LibVMI: Matrix OS + LibVMI commit hash"]
        CoverityCache["Coverity: Tool hash"]
    end
```

### Key Cache Components

1. **Xen Cache**: Caches the built Xen hypervisor (`xen/dist` directory) using a key based on the matrix OS and Xen submodule commit hash
2. **LibVMI Cache**: Caches the built LibVMI library using a key based on the matrix OS and LibVMI submodule commit hash
3. **Coverity Cache**: Caches the Coverity Scan tool to avoid downloading it for each run

Sources: [.github/workflows/ci.yml:38-73](), [.github/workflows/container-compile.yml:44-49](), [.github/workflows/coverity.yml:24-32](), [.github/workflows/deb.yml:40-45]()

## Testing Matrix

The CI pipeline employs a matrix strategy to test DRAKVUF across multiple dimensions:

| Dimension | Variations |
|-----------|------------|
| Operating Systems | Ubuntu 22.04, Ubuntu 24.04 |
| Build Types | Default, Debug, Debug with sanitizers |
| Features | Default, No syscalls plugin, REPL enabled, Thread safety |
| Distributions (packages) | Debian Bookworm, Ubuntu Jammy, Ubuntu Noble |
| Compilation | Meson, Autotools (tarball) |

This comprehensive testing approach helps ensure that DRAKVUF works correctly across different environments and configurations.

Sources: [.github/workflows/ci.yml:104-114](), [.github/workflows/deb.yml:18-21](), [.github/workflows/container-compile.yml:14-17]()

## Code Quality Checks

The CI pipeline incorporates several code quality checks to maintain a high standard of code:

### Cognitive Complexity Analysis

The `complexity.sh` script analyzes the codebase for functions with high cognitive complexity:

1. Sets up a build directory for analysis
2. Runs clang-tidy with the `readability-function-cognitive-complexity` check
3. Collects functions exceeding a threshold complexity (25)
4. Compares with the main branch to prevent complexity regression

Functions with high cognitive complexity are harder to understand and maintain, so this check helps prevent the codebase from becoming overly complex.

Sources: [.github/workflows/ci.yml:339-417](), [scripts/complexity.sh]()

### CodeQL Analysis

CodeQL performs comprehensive static analysis focused on security vulnerabilities and code quality:

1. Initializes the CodeQL tools with C++ language support
2. Builds the project with CodeQL monitoring
3. Analyzes the code for issues using security and quality queries
4. Reports found issues through GitHub Security alerts

Sources: [.github/workflows/ci.yml:231-290]()

### Clang Scan-Build

The scan-build tool performs additional static analysis:

1. Sets up a debug build with Clang
2. Runs analyze-build to find potential bugs
3. Fails the build if it finds issues

This check helps identify memory management bugs, uninitialized variables, and other potential issues early in the development process.

Sources: [.github/workflows/ci.yml:292-338]()

## REPL Support Testing

The CI pipeline includes specific tests for the REPL (Read-Eval-Print Loop) feature, which provides interactive debugging capabilities:

1. Compiles with the REPL feature enabled (`-Drepl=true`)
2. Ensures Python dependencies are properly integrated
3. Verifies the build works correctly with REPL support

This testing ensures that the interactive debugging functionality works as expected across supported platforms.

Sources: [.github/workflows/ci.yml:113](), [src/librepl/Makefile.am](), [src/librepl/repl.cpp](), [src/librepl/librepl.h]()

## Conclusion

DRAKVUF's CI/CD pipeline provides a robust framework for ensuring code quality, compatibility across platforms, and reliable delivery of releases. The comprehensive testing matrix and various code quality checks help maintain a high standard of code while the automated release process streamlines deployment.

For more information about developing custom plugins for DRAKVUF, see [Creating Custom Plugins](#5.3).

---

# Page: Interactive Debugging with REPL

# Interactive Debugging with REPL

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Makefile.am](Makefile.am)
- [src/librepl/Makefile.am](src/librepl/Makefile.am)
- [src/librepl/librepl.h](src/librepl/librepl.h)
- [src/librepl/repl.cpp](src/librepl/repl.cpp)

</details>



## Purpose and Overview

The DRAKVUF REPL (Read-Eval-Print Loop) interface provides an interactive debugging environment that allows developers and analysts to interact with DRAKVUF at runtime. This feature embeds an IPython shell directly into DRAKVUF's execution flow, enabling dynamic inspection and manipulation of memory, traps, and internal structures during analysis. This is particularly useful for debugging plugins, exploring guest memory, and developing custom analysis techniques without needing to restart DRAKVUF.

## REPL Architecture

The REPL interface is implemented as a separate library (`librepl`) that integrates Python's interactive capabilities with DRAKVUF's core functionality.

```mermaid
flowchart TD
    subgraph "REPL System"
        direction TB
        REPL["repl_start()"] --> PythonInit["Python Initialization"]
        PythonInit --> ImportModules["Import Required Modules"]
        ImportModules --> SetupVariables["Setup Environment Variables"]
        SetupVariables --> IPythonShell["Launch IPython Shell"]
        IPythonShell --> ReturnResponse["Return Event Response"]
    end

    subgraph "DRAKVUF Core"
        direction TB
        DrakvufCore["drakvuf_t Instance"] --> LibDrakvuf["libdrakvuf API"]
        TrapInfo["drakvuf_trap_info_t"] --> EventHandling["Event Handling"]
    end

    DrakvufCore --> REPL
    TrapInfo --> REPL
    REPL -.-> LibDrakvuf
    REPL -.-> EventHandling
```

Sources: [src/librepl/repl.cpp:178-213](), [src/librepl/librepl.h:113-117]()

## Component Integration

The REPL system creates a bridge between DRAKVUF's native C/C++ code and Python using ctypes bindings, enabling interactive analysis.

```mermaid
flowchart LR
    subgraph "C/C++ Layer"
        drakvuf["drakvuf_t"]
        trapInfo["trap_info"]
        eventResponse["event_response_t"]
    end

    subgraph "REPL Bridge"
        direction TB
        librepl["librepl"]
        ctypesgen["ctypesgen"]
    end

    subgraph "Python Layer"
        direction TB
        libdrakvufPy["libdrakvuf.py"]
        ipython["IPython Shell"]
        pythonAPI["Python API Access"]
    end

    drakvuf --> librepl
    trapInfo --> librepl
    librepl --> eventResponse
    
    ctypesgen --> libdrakvufPy
    librepl --> libdrakvufPy
    libdrakvufPy --> ipython
    ipython --> pythonAPI
    pythonAPI -.-> drakvuf
```

Sources: [src/librepl/repl.cpp:146-176](), [src/librepl/Makefile.am:154-155]()

## REPL Execution Flow

The following diagram illustrates the execution flow when the REPL is invoked:

```mermaid
sequenceDiagram
    participant DRAKVUF as "DRAKVUF Core"
    participant REPL as "repl_start()"
    participant Python as "Python Environment"
    participant IPython as "IPython Shell"
    participant User as "User"
    
    DRAKVUF->>REPL: Call with drakvuf_t and trap_info
    REPL->>Python: Py_Initialize()
    REPL->>Python: Import modules (libdrakvuf, IPython)
    REPL->>Python: Set up environment variables
    REPL->>IPython: Start embedded shell
    IPython->>User: Interactive prompt
    User->>IPython: Run commands, inspect/modify state
    User->>IPython: exit()
    IPython-->>REPL: Return control
    REPL->>REPL: get_ret_val()
    REPL-->>DRAKVUF: Return event_response_t
```

Sources: [src/librepl/repl.cpp:178-213](), [src/librepl/repl.cpp:137-144]()

## Using the REPL Interface

When the REPL is activated, it provides an IPython shell with access to DRAKVUF internals. The following key variables are available in the interactive session:

| Variable | Type | Description |
|----------|------|-------------|
| `drakvuf` | `drakvuf_t` | Pointer to the DRAKVUF instance |
| `trap_info` | `drakvuf_trap_info_t*` | Current trap information structure |
| `retval` | `event_response_t` | Return value that determines DRAKVUF's response to the current event |

### Starting the REPL

The REPL interface is initialized by calling the `repl_start()` function:

```c
event_response_t repl_start(drakvuf_t drakvuf, drakvuf_trap_info_t* info);
```

This function is typically called as part of a trap callback to enable interactive debugging when a specific event occurs.

Sources: [src/librepl/librepl.h:117]()

### Available Operations

Within the REPL, you can:

1. Inspect the current trap information
2. Explore DRAKVUF's internal state
3. Read and write guest memory
4. Modify trap behavior by changing the `retval` variable
5. Execute arbitrary Python code to analyze data

### Example Workflow

1. Set up a trap that triggers the REPL when a specific event occurs
2. When triggered, the REPL presents an IPython shell
3. Inspect the trap information and DRAKVUF state
4. Perform custom analysis using Python
5. Optionally modify the return value to change how DRAKVUF handles the event
6. Exit the REPL to continue normal execution

## Technical Implementation Details

### Python Bindings Generation

The REPL uses ctypesgen to automatically generate Python bindings for the DRAKVUF API:

```bash
$(CTYPESGEN) $(top_srcdir)/src/libdrakvuf/libdrakvuf.h -I $(AM_CPPFLAGS) -o libdrakvuf.py -l repl -L $(abs_top_srcdir)/src
```

This creates a Python module that allows direct interaction with DRAKVUF's C structures and functions.

Sources: [src/librepl/Makefile.am:154-155]()

### REPL Initialization

The REPL initialization process:

1. Initializes the Python interpreter (`Py_Initialize()`)
2. Locates and imports the `libdrakvuf` Python module
3. Imports necessary modules (`ctypes`, `IPython`, `libdrakvuf`)
4. Sets up the DRAKVUF pointer in the Python environment
5. Creates Python representations of key DRAKVUF structures

Sources: [src/librepl/repl.cpp:146-176]()

### Return Value Handling

The REPL allows modification of the event response by changing the `retval` variable in the Python environment:

```python
retval = VMI_EVENT_RESPONSE_NONE  # Default value, can be changed
```

The final value of `retval` is retrieved by the `get_ret_val()` function and returned to DRAKVUF.

Sources: [src/librepl/repl.cpp:137-144](), [src/librepl/repl.cpp:196]()

## Extending the REPL

The REPL can be extended with custom Python scripts to automate common debugging tasks. These scripts can be loaded and executed within the REPL session to provide additional functionality.

For information on creating custom plugins that can leverage the REPL for debugging, see [Creating Custom Plugins](#5.3).

## Requirements

To use the REPL interface, the following dependencies must be installed:

- Python 3 development libraries
- IPython
- Python ctypes

These dependencies are handled by the build system when compiling DRAKVUF with REPL support.

Sources: [src/librepl/Makefile.am:110-124]()

---

# Page: Creating Custom Plugins

# Creating Custom Plugins

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [configure.ac](configure.ac)
- [meson.build](meson.build)
- [meson_options.txt](meson_options.txt)
- [src/main.cpp](src/main.cpp)
- [src/plugins/Makefile.am](src/plugins/Makefile.am)
- [src/plugins/meson.build](src/plugins/meson.build)
- [src/plugins/plugins.cpp](src/plugins/plugins.cpp)
- [src/plugins/plugins.h](src/plugins/plugins.h)
- [src/plugins/syscalls/check.cpp](src/plugins/syscalls/check.cpp)
- [src/plugins/syscalls/linux.cpp](src/plugins/syscalls/linux.cpp)
- [src/plugins/syscalls/linux.h](src/plugins/syscalls/linux.h)
- [src/plugins/syscalls/private.h](src/plugins/syscalls/private.h)
- [src/plugins/syscalls/private_2.h](src/plugins/syscalls/private_2.h)
- [src/plugins/syscalls/syscalls.cpp](src/plugins/syscalls/syscalls.cpp)
- [src/plugins/syscalls/syscalls.h](src/plugins/syscalls/syscalls.h)
- [src/plugins/syscalls/win.cpp](src/plugins/syscalls/win.cpp)
- [src/plugins/syscalls/win.h](src/plugins/syscalls/win.h)

</details>



This document provides a comprehensive guide for developers who want to extend DRAKVUF's functionality by creating custom plugins. DRAKVUF's plugin-based architecture enables you to add specialized monitoring and analysis capabilities while leveraging the core virtual machine introspection (VMI) framework.

## Plugin Architecture Overview

DRAKVUF plugins are C++ classes that inherit from a common base class and implement specific monitoring functionality. The plugin architecture provides a standardized way to register for system events, process these events, and output the results.

```mermaid
classDiagram
    class plugin {
        <<base class>>
        +bool stop()
        +bool is_stopping()
        +bool is_stopped()
        #virtual bool stop_impl() = 0
        -bool m_is_stopping
        -bool m_is_stopped
    }
    
    class drakvuf_plugins {
        -drakvuf_t drakvuf
        -output_format_t output
        -os_t os
        -plugins[__DRAKVUF_PLUGIN_LIST_MAX]
        +int start(plugin_id, config)
        +int stop(plugin_id)
    }
    
    class custom_plugin {
        +custom_plugin(drakvuf_t, config*, output_format_t)
        #bool stop_impl() override
        -event_callback_functions
        -registered_traps
    }
    
    plugin <|-- custom_plugin
    drakvuf_plugins o-- "0..*" plugin
```

Sources: [src/plugins/plugins.h:361-390](), [src/plugins/plugins.cpp:153-156]()

## Plugin Initialization Process

When DRAKVUF loads plugins, it follows a specific initialization sequence:

```mermaid
sequenceDiagram
    participant Main as main()
    participant DRAKV as drakvuf_c
    participant PluginMgr as drakvuf_plugins
    participant Plugin as Your Custom Plugin
    
    Main->>PluginMgr: Initialize plugin manager
    Main->>PluginMgr: start(PLUGIN_YOURPLUGIN, &options)
    PluginMgr->>Plugin: Create new custom_plugin instance
    Plugin->>Plugin: Register hooks/traps
    Plugin-->>PluginMgr: Return success/failure
    PluginMgr-->>Main: Plugin started
```

Sources: [src/plugins/plugins.cpp:158-173](), [src/main.cpp:415-3266]()

## Creating a New Plugin

To implement a custom plugin, follow these steps:

### 1. Create the Plugin Directory and Files

Create a new directory under `src/plugins/` with your plugin name and add the necessary files:

```
src/plugins/yourplugin/
├── yourplugin.h
├── yourplugin.cpp
└── private.h (optional)
```

### 2. Define Your Plugin Class

In your header file (`yourplugin.h`), define your plugin class that inherits from the `plugin` base class:

```cpp
// Basic plugin structure
class yourplugin : public plugin
{
public:
    yourplugin(drakvuf_t drakvuf, const void* config, output_format_t output);
    ~yourplugin();

protected:
    bool stop_impl() override;

private:
    // Your plugin-specific members
    drakvuf_trap_t* trap;
    event_response_t trap_callback(drakvuf_t drakvuf, drakvuf_trap_info_t* info);
};
```

Sources: [src/plugins/syscalls/syscalls.h:178-200](), [src/plugins/plugins.h:361-391]()

### 3. Create Configuration Structure (Optional)

Create a configuration structure to accept plugin-specific options:

```cpp
// Configuration for your plugin
struct yourplugin_config
{
    const char* some_option;
    bool some_flag;
    // Add other configuration parameters
};
```

Sources: [src/plugins/syscalls/private_2.h:116-121]()

## Registering Event Hooks and Traps

DRAKVUF uses a trap system to monitor and intercept events. Your plugin can register various types of traps:

### Types of Traps

1. **Breakpoint Traps**: Monitor execution at specific virtual addresses
2. **Memory Access Traps**: Triggered when specific memory regions are accessed
3. **Register Traps**: Monitor changes to specific registers
4. **System Call Hooks**: Intercept system calls

```mermaid
flowchart TD
    subgraph "Plugin Hook Registration"
        A["Initialize Plugin"] --> B["Create trap structures"]
        B --> C["Set up callbacks"]
        C --> D["Register traps with drakvuf_add_trap()"]
    end
    
    subgraph "Event Processing"
        E["Event occurs in VM"] --> F["Hypervisor intercepts event"]
        F --> G["DRAKVUF dispatches to registered trap"]
        G --> H["Plugin callback executes"]
        H --> I["Plugin processes event data"]
        I --> J["Plugin outputs results"]
    end
    
    D -->|"Trap Registered"| G
```

Sources: [src/plugins/syscalls/win.cpp:143-169](), [src/plugins/syscalls/syscalls.cpp:118-129]()

### Example Trap Registration

Here's a simplified example of registering a breakpoint trap:

```cpp
// In your plugin's constructor
yourplugin::yourplugin(drakvuf_t drakvuf, const yourplugin_config* config, output_format_t output)
    : plugin(drakvuf)
{
    // Create a trap
    drakvuf_trap_t* trap = new drakvuf_trap_t;
    trap->type = BREAKPOINT;
    trap->breakpoint.lookup_type = SYMBOL;
    trap->breakpoint.symbol = "NtCreateFile";
    trap->data = this;
    trap->cb = trap_callback;

    // Register the trap
    if (!drakvuf_add_trap(drakvuf, trap))
    {
        delete trap;
        throw -1;
    }
    
    // Store trap for cleanup
    this->traps.push_back(trap);
}
```

Sources: [src/plugins/syscalls/win.cpp:307-600]()

### Implementing Trap Callbacks

Trap callbacks are functions that process events when traps are triggered:

```cpp
// Callback function
event_response_t yourplugin::trap_callback(drakvuf_t drakvuf, drakvuf_trap_info_t* info)
{
    // Get plugin instance from trap data
    auto plugin = static_cast<yourplugin*>(info->trap->data);
    
    // Process the event
    // ...
    
    // Output information using the plugin's output format
    fmt::print(plugin->m_output_format, "your_event", drakvuf, info,
        keyval("ProcessName", fmt::Qstr(info->proc_data.name)),
        keyval("ProcessID", fmt::Nval(info->proc_data.pid)),
        keyval("Argument1", fmt::Xval(info->regs->rcx))
    );
    
    return VMI_EVENT_RESPONSE_NONE;
}
```

Sources: [src/plugins/syscalls/win.cpp:143-169](), [src/plugins/syscalls/syscalls.cpp:119-128]()

## Integrating with the Build System

To integrate your plugin with the DRAKVUF build system, you need to update several files:

### 1. Update `configure.ac` (for autotools)

Add your plugin to the configuration options:

```
AC_ARG_ENABLE([plugin-yourplugin],
  [AS_HELP_STRING([--disable-plugin-yourplugin],
    [Enable your plugin @<:@yes@:>@])],
  [plugin_yourplugin="$enableval"],
  [plugin_yourplugin="yes"])
AM_CONDITIONAL([PLUGIN_YOURPLUGIN], [test x$plugin_yourplugin = xyes])
if test x$plugin_yourplugin = xyes; then
  AC_DEFINE_UNQUOTED(ENABLE_PLUGIN_YOURPLUGIN, 1, "")
fi
```

Sources: [configure.ac:153-161]()

### 2. Update `src/plugins/Makefile.am`

Add your plugin source files:

```
if PLUGIN_YOURPLUGIN
sources += yourplugin/yourplugin.cpp
sources += yourplugin/yourplugin.h
endif
```

Sources: [src/plugins/Makefile.am:109-118]()

### 3. Update `meson.build` (for Meson)

Add your plugin to the Meson build:

```
if get_option('plugin-yourplugin')
    plugin_sources += 'yourplugin/yourplugin.cpp'
    
    config_h.set('ENABLE_PLUGIN_YOURPLUGIN', 1)
endif
```

Sources: [src/plugins/meson.build:11-28]()

### 4. Update `meson_options.txt`

Add your plugin configuration option:

```
option('plugin-yourplugin', type : 'boolean', value : true)
```

Sources: [meson_options.txt:11-58]()

### 5. Update Plugin Enumeration

Add your plugin to the enumeration in `src/plugins/plugins.h`:

```cpp
typedef enum drakvuf_plugin
{
    // ... existing plugins ...
    PLUGIN_YOURPLUGIN,
    __DRAKVUF_PLUGIN_LIST_MAX
} drakvuf_plugin_t;

static const char* drakvuf_plugin_names[] =
{
    // ... existing plugin names ...
    [PLUGIN_YOURPLUGIN] = "yourplugin",
};

static const bool drakvuf_plugin_os_support[__DRAKVUF_PLUGIN_LIST_MAX][VMI_OS_WINDOWS+1] =
{
    // ... existing plugin OS support ...
    [PLUGIN_YOURPLUGIN] = { [VMI_OS_WINDOWS] = 1, [VMI_OS_LINUX] = 1 },
};
```

Sources: [src/plugins/plugins.h:216-358]()

### 6. Update Plugin Instantiation

Update `src/plugins/plugins.cpp` to instantiate your plugin:

```cpp
case PLUGIN_YOURPLUGIN:
{
    yourplugin_config config =
    {
        .some_option = options->some_option,
        .some_flag = options->some_flag,
    };
    this->plugins[plugin_id] = std::make_unique<yourplugin>(this->drakvuf, &config, this->output);
    break;
}
```

Sources: [src/plugins/plugins.cpp:176-188]()

## Example: Creating a Simplified Syscall Tracer

Let's walk through a simplified example of creating a basic syscall tracer plugin:

```cpp
// In syscalltracer.h
class syscalltracer : public plugin
{
public:
    syscalltracer(drakvuf_t drakvuf, const syscalltracer_config* config, output_format_t output);
    ~syscalltracer();

protected:
    bool stop_impl() override;

private:
    drakvuf_t drakvuf;
    output_format_t output;
    std::vector<drakvuf_trap_t*> traps;
    
    // Callback function
    static event_response_t syscall_cb(drakvuf_t drakvuf, drakvuf_trap_info_t* info);
};

// In syscalltracer.cpp
syscalltracer::syscalltracer(drakvuf_t drakvuf, const syscalltracer_config* config, output_format_t output)
    : plugin(drakvuf), drakvuf(drakvuf), output(output)
{
    // Register syscall entry points
    // (Simplified - real implementation would be more complex)
    addr_t syscall_addr = 0;
    if (drakvuf_get_function_address(drakvuf, "ntoskrnl.exe", "KiSystemCall64", &syscall_addr))
    {
        auto trap = new drakvuf_trap_t;
        trap->type = BREAKPOINT;
        trap->breakpoint.lookup_type = ADDR;
        trap->breakpoint.addr_type = ADDR_VA;
        trap->breakpoint.addr = syscall_addr;
        trap->data = this;
        trap->cb = syscall_cb;
        
        if (!drakvuf_add_trap(drakvuf, trap))
        {
            delete trap;
            throw -1;
        }
        traps.push_back(trap);
    }
}

event_response_t syscalltracer::syscall_cb(drakvuf_t drakvuf, drakvuf_trap_info_t* info)
{
    auto plugin = static_cast<syscalltracer*>(info->trap->data);
    
    // Get syscall number from register (simplified)
    uint32_t syscall_number = info->regs->rax & 0xFFF;
    
    // Print syscall information
    fmt::print(plugin->output, "syscall", drakvuf, info,
        keyval("SyscallNumber", fmt::Nval(syscall_number)),
        keyval("ProcessName", fmt::Qstr(info->proc_data.name)),
        keyval("ProcessID", fmt::Nval(info->proc_data.pid))
    );
    
    return VMI_EVENT_RESPONSE_NONE;
}

bool syscalltracer::stop_impl()
{
    // Free all traps
    for (auto& trap : traps)
    {
        drakvuf_remove_trap(drakvuf, trap, NULL);
        delete trap;
    }
    traps.clear();
    return true;
}
```

## Best Practices for Plugin Development

1. **Error Handling**: Check return values of all DRAKVUF API calls
2. **Resource Management**: Always free resources in `stop_impl()`
3. **Performance**: Minimize the work done in trap callbacks
4. **OS Compatibility**: Check OS support before using OS-specific features
5. **Configuration Options**: Make your plugin configurable
6. **Documentation**: Document your plugin's functionality and options

## Plugin Lifecycle Management

```mermaid
stateDiagram-v2
    [*] --> Created: Constructor Called
    Created --> Running: Traps Registered
    Running --> Stopping: stop() Called
    Stopping --> Stopped: All Resources Freed
    Stopped --> [*]: Plugin Destroyed
    
    note right of Created
        - Initialize plugin state
        - Parse configuration options
    end note
    
    note right of Running
        - Process trap events
        - Output data
    end note
    
    note right of Stopping
        - stop_impl() called
        - Begin resource cleanup
    end note
    
    note right of Stopped
        - All traps removed
        - All memory freed
    end note
```

Sources: [src/plugins/plugins.h:366-383]()

## Advanced Plugin Techniques

### Working with Process Context

```cpp
// Get current process information
vmi_pid_t pid = info->proc_data.pid;
const char* process_name = info->proc_data.name;
addr_t cr3 = info->regs->cr3;

// Get a specific process
addr_t process_base = 0;
if (drakvuf_find_process(drakvuf, pid, NULL, &process_base))
{
    // Work with process...
}
```

### Reading Memory from the Guest

```cpp
// Read a null-terminated string from guest memory
char* str = drakvuf_read_ascii_str(drakvuf, info, addr);
if (str)
{
    // Use string...
    g_free(str);
}

// Read raw memory
uint8_t buffer[size];
vmi_instance_t vmi = drakvuf_lock_and_get_vmi(drakvuf);
ACCESS_CONTEXT(ctx);
ctx.translate_mechanism = VMI_TM_PROCESS_DTB;
ctx.dtb = info->regs->cr3;
ctx.addr = addr;
vmi_read(vmi, &ctx, size, buffer, NULL);
drakvuf_release_vmi(drakvuf);
```

Sources: [src/plugins/syscalls/syscalls.cpp:131-151](), [src/plugins/syscalls/win.cpp:172-226]()

## Conclusion

Creating custom plugins for DRAKVUF allows you to extend its capabilities for specialized malware analysis and system monitoring tasks. By following the architecture and patterns established in the existing plugins, you can develop powerful new tools that leverage DRAKVUF's VMI capabilities.

Remember to carefully manage resources, handle errors, and follow the plugin lifecycle to ensure your plugin works correctly and doesn't leak resources. With the techniques described in this guide, you can create sophisticated plugins that integrate seamlessly with the DRAKVUF ecosystem.