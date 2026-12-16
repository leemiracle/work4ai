<!-- source: DeepWiki mcp.deepwiki.com · repo volatilityfoundation/volatility3 · page 4 Linux Analysis Capabilities · fetched 2026-11-16 -->

# Linux Analysis Capabilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [volatility3/cli/text_filter.py](volatility3/cli/text_filter.py)
- [volatility3/framework/automagic/__init__.py](volatility3/framework/automagic/__init__.py)
- [volatility3/framework/automagic/linux.py](volatility3/framework/automagic/linux.py)
- [volatility3/framework/automagic/mac.py](volatility3/framework/automagic/mac.py)
- [volatility3/framework/automagic/module.py](volatility3/framework/automagic/module.py)
- [volatility3/framework/automagic/symbol_finder.py](volatility3/framework/automagic/symbol_finder.py)
- [volatility3/framework/constants/linux/__init__.py](volatility3/framework/constants/linux/__init__.py)
- [volatility3/framework/interfaces/automagic.py](volatility3/framework/interfaces/automagic.py)
- [volatility3/framework/layers/intel.py](volatility3/framework/layers/intel.py)
- [volatility3/framework/plugins/linux/bash.py](volatility3/framework/plugins/linux/bash.py)
- [volatility3/framework/plugins/linux/check_creds.py](volatility3/framework/plugins/linux/check_creds.py)
- [volatility3/framework/plugins/linux/elfs.py](volatility3/framework/plugins/linux/elfs.py)
- [volatility3/framework/plugins/linux/kmsg.py](volatility3/framework/plugins/linux/kmsg.py)
- [volatility3/framework/plugins/linux/lsof.py](volatility3/framework/plugins/linux/lsof.py)
- [volatility3/framework/plugins/linux/malfind.py](volatility3/framework/plugins/linux/malfind.py)
- [volatility3/framework/plugins/linux/proc.py](volatility3/framework/plugins/linux/proc.py)
- [volatility3/framework/plugins/linux/pslist.py](volatility3/framework/plugins/linux/pslist.py)
- [volatility3/framework/plugins/linux/pstree.py](volatility3/framework/plugins/linux/pstree.py)
- [volatility3/framework/plugins/linux/sockstat.py](volatility3/framework/plugins/linux/sockstat.py)
- [volatility3/framework/symbols/intermed.py](volatility3/framework/symbols/intermed.py)
- [volatility3/framework/symbols/linux/__init__.py](volatility3/framework/symbols/linux/__init__.py)
- [volatility3/framework/symbols/linux/extensions/__init__.py](volatility3/framework/symbols/linux/extensions/__init__.py)
- [volatility3/framework/symbols/metadata.py](volatility3/framework/symbols/metadata.py)

</details>



This document describes the Linux-specific memory analysis capabilities provided by the Volatility 3 framework. It covers the analysis of Linux memory dumps, including processes, network connections, file systems, and kernel modules. This page focuses on the Linux-specific implementation details and available plugins, providing technical details about how the framework accesses and interprets Linux kernel structures.

For general information about the framework's core architecture, see [Core Architecture](#2). For Windows-specific capabilities, see [Windows Analysis Capabilities](#3).

## Overview of Linux Analysis Architecture

Volatility 3's Linux analysis components are designed to analyze Linux memory dumps by implementing kernel data structure parsers, symbol resolvers, and specialized plugins. The Linux analysis capability is built on several key components:

```mermaid
graph TD
    subgraph "Linux Analysis Foundation"
        LinuxLayer["Linux Memory Layers"] --> LinuxSymbols["Linux Symbol Tables"]
        LinuxSymbols --> LinuxObjects["Linux Object Extensions"]
        LinuxObjects --> LinuxPlugins["Linux Plugins"]
    end
    
    subgraph "Linux Object Extensions"
        LinuxTaskStruct["task_struct"]
        LinuxModule["module"]
        LinuxFileStruct["file_struct"]
        LinuxSocket["socket/sock"]
        LinuxVMA["vm_area_struct"]
    end
    
    subgraph "Linux Analysis Plugins"
        ProcessPlugins["Process Analysis<br>(pslist, pstree)"]
        NetworkPlugins["Network Analysis<br>(sockstat)"]
        FilePlugins["File Analysis<br>(lsof, proc)"]
        KernelPlugins["Kernel Analysis<br>(kmsg, modules)"]
        SecurityPlugins["Security Analysis<br>(check_creds, malfind)"]
    end
    
    LinuxLayer --> AutomagicStackers["Linux Automagic Stackers"]
    LinuxObjects --> LinuxTaskStruct
    LinuxObjects --> LinuxModule
    LinuxObjects --> LinuxFileStruct
    LinuxObjects --> LinuxSocket
    LinuxObjects --> LinuxVMA
    
    LinuxObjects --> LinuxPlugins
    LinuxPlugins --> ProcessPlugins
    LinuxPlugins --> NetworkPlugins
    LinuxPlugins --> FilePlugins
    LinuxPlugins --> KernelPlugins
    LinuxPlugins --> SecurityPlugins
```

Sources:
- [volatility3/framework/symbols/linux/extensions/__init__.py:1-432]()
- [volatility3/framework/symbols/linux/__init__.py:1-563]()
- [volatility3/framework/automagic/linux.py:1-431]()

## Linux Memory Layers and Symbol Resolution

Linux memory analysis begins with the creation of appropriate memory layers that can interpret the physical memory image according to Linux-specific paging mechanisms. The `LinuxIntelStacker` automagic component identifies Linux kernels in memory images and establishes the appropriate translation layers.

### Memory Layer Stacking

```mermaid
flowchart TD
    subgraph "Memory Layer Stacking"
        PhysicalImage["Raw Physical Memory Image"] --> LinuxIntelStacker["LinuxIntelStacker"]
        LinuxIntelStacker --> BannerDetection["Kernel Banner Detection"]
        BannerDetection --> SymbolTableLookup["Symbol Table Lookup"]
        SymbolTableLookup --> KASLRDetection["KASLR Offset Detection"]
        KASLRDetection --> DTBExtraction["Page Directory Extraction"]
        DTBExtraction --> LinuxIntelLayer["Linux Intel Translation Layer"]
    end
```

The stacking process:
1. The `LinuxIntelStacker` scans for Linux kernel banners in the raw image
2. When a banner is found, the appropriate symbol table is loaded
3. Kernel Address Space Layout Randomization (KASLR) offsets are calculated
4. The page directory base (DTB) is extracted from kernel symbols
5. A properly configured Intel translation layer is created

Sources:
- [volatility3/framework/automagic/linux.py:17-209]()
- [volatility3/framework/layers/intel.py:22-414]()

### Symbol Resolution

Linux symbol tables use the Intermediate Symbol Format (ISF) and are loaded by the `LinuxKernelIntermedSymbols` class. This class:
1. Registers Linux-specific type extensions for kernel structures
2. Provides Linux-specific symbol table access
3. Supports KASLR-adjusted symbol lookups

Sources:
- [volatility3/framework/symbols/linux/__init__.py:31-97]()
- [volatility3/framework/symbols/intermed.py:67-434]()
- [volatility3/framework/automagic/symbol_finder.py:17-64]()

## Linux Object Extensions

Linux object extensions enhance the raw memory data with methods to extract meaningful information. These extensions are critical for interpreting Linux kernel data structures.

### Task Structure Extensions

The `task_struct` extension provides methods for traversing process lists, accessing memory maps, and extracting process information:

```mermaid
classDiagram
    class task_struct {
        +is_valid() bool
        +add_process_layer() str
        +get_process_memory_sections() Generator
        +is_kernel_thread bool
        +is_thread_group_leader bool
        +is_user_thread bool
        +get_threads() list
        +is_being_ptraced bool
        +is_ptracing bool
        +get_ptrace_tracer_tid() int
        +get_ptrace_tracee_tids() list
        +get_create_time() datetime
        +get_parent_pid() int
    }
```

Sources:
- [volatility3/framework/symbols/linux/extensions/__init__.py:433-845]()

### Kernel Module Extensions

The `module` extension provides functionality to analyze Linux kernel modules and extract symbols:

```mermaid
classDiagram
    class module {
        +is_valid() bool
        +get_init_size() int
        +get_core_size() int
        +get_module_base() int
        +get_name() str
        +get_sections() list
        +get_symbols() list
        +get_symbol(name) int
    }
```

Sources:
- [volatility3/framework/symbols/linux/extensions/__init__.py:38-386]()

### File and Filesystem Extensions

Linux file system analysis is enabled through extensions to `file`, `dentry`, and `fs_struct` objects:

```mermaid
classDiagram
    class file_struct {
        +get_dentry() dentry
        +get_vfsmnt() vfsmount
    }
    
    class fs_struct {
        +get_root_dentry() dentry
        +get_root_mnt() vfsmount
    }
    
    class dentry {
        +path string
        +name string
        +d_name qstr
        +d_parent dentry
    }
```

Sources:
- [volatility3/framework/symbols/linux/extensions/__init__.py:846-862]()
- [volatility3/framework/symbols/linux/__init__.py:108-206]()

## Linux Analysis Plugins

The Linux analysis capabilities are implemented through various plugins that leverage the object extensions and memory layer access to extract and present information from memory dumps.

### Process Analysis

Process analysis plugins provide information about running processes, threads, and their relationships.

| Plugin | Description |
|--------|-------------|
| PsList | Lists running processes including their PIDs, command names, and credentials |
| PsTree | Displays process relationships in a tree format |
| Maps   | Shows memory mappings for processes |
| Malfind | Identifies suspicious memory regions that might indicate malicious code |
| Check_creds | Checks for shared credential structures between processes |

The central class for process analysis is `PsList`, which provides methods to list tasks and extract relevant information:

```mermaid
flowchart LR
    PsList["PsList Plugin"] --> ListTasks["list_tasks()"]
    ListTasks --> init_task[/"init_task symbol"/]
    init_task --> TasksListTraversal["Tasks List Traversal"]
    TasksListTraversal --> TaskValidation["Task Validation"]
    TaskValidation --> TaskFields["Extract Task Fields"]
    
    PsTree["PsTree Plugin"] --> PsList
    PsTree --> BuildHierarchy["Build Process Hierarchy"]
    
    Maps["Maps Plugin"] --> PsList
    Maps --> GetVMAs["Get Process VMAs"]
    
    Malfind["Malfind Plugin"] --> PsList
    Malfind --> ScanSuspiciousVMAs["Scan Suspicious VMAs"]
```

Sources:
- [volatility3/framework/plugins/linux/pslist.py:33-325]()
- [volatility3/framework/plugins/linux/pstree.py:15-168]()
- [volatility3/framework/plugins/linux/proc.py:20-241]()
- [volatility3/framework/plugins/linux/malfind.py:17-114]()
- [volatility3/framework/plugins/linux/check_creds.py:11-77]()

### Network Analysis

Network analysis plugins examine socket structures to reveal information about network connections.

```mermaid
flowchart LR
    Sockstat["Sockstat Plugin"] --> SockHandlers["SockHandlers Class"]
    SockHandlers --> list_sockets["List Socket FDs"]
    list_sockets --> process_sock["Process Socket"]
    process_sock --> socket_family_handlers["Socket Family Handlers"]
    
    socket_family_handlers --> unix_sock["AF_UNIX Handler"]
    socket_family_handlers --> inet_sock["AF_INET Handler"]
    socket_family_handlers --> netlink_sock["AF_NETLINK Handler"]
    socket_family_handlers --> vsock_sock["AF_VSOCK Handler"]
    socket_family_handlers --> packet_sock["AF_PACKET Handler"]
    socket_family_handlers --> xdp_sock["AF_XDP Handler"]
    socket_family_handlers --> bluetooth_sock["AF_BLUETOOTH Handler"]
```

The `Sockstat` plugin provides a comprehensive view of network connections by:
1. Examining file descriptors in each process
2. Identifying socket file descriptors
3. Parsing socket structures based on their family
4. Extracting socket information (addresses, ports, states)

Sources:
- [volatility3/framework/plugins/linux/sockstat.py:22-691]()

### File System Analysis

File system analysis plugins examine file-related structures to reveal information about open files and mapped files.

```mermaid
flowchart LR
    Lsof["Lsof Plugin"] --> ListFDs["list_fds()"]
    ListFDs --> TraverseProcesses["Traverse Processes"]
    TraverseProcesses --> files_descriptors_for_process["files_descriptors_for_process()"]
    files_descriptors_for_process --> path_for_file["path_for_file()"]
    
    Elfs["Elfs Plugin"] --> ListProcesses["List Processes"]
    ListProcesses --> get_vma_iter["get_vma_iter()"]
    get_vma_iter --> FindELFs["Find ELF Headers"]
    FindELFs --> elf_dump["elf_dump()"]
```

The `Lsof` plugin:
1. Lists all open file descriptors for each process
2. Resolves file paths using `path_for_file`
3. Extracts file metadata from inodes when available

The `Elfs` plugin:
1. Identifies memory-mapped ELF files
2. Provides information about these files
3. Can extract the ELF files from memory

Sources:
- [volatility3/framework/plugins/linux/lsof.py:21-225]()
- [volatility3/framework/plugins/linux/elfs.py:24-220]()
- [volatility3/framework/plugins/linux/proc.py:20-241]()

### Kernel Analysis

Kernel analysis plugins examine kernel-specific structures, such as the kernel message buffer.

```mermaid
flowchart TD
    Kmsg["Kmsg Plugin"] --> KmsgImplementations["Multiple Kmsg Implementations"]
    KmsgImplementations --> ABCKmsg["ABCKmsg Base Class"]
    ABCKmsg --> Kmsg_pre_3_5["Pre 3.5 Implementation"]
    ABCKmsg --> Kmsg_3_5_to_3_11["3.5-3.11 Implementation"]
    ABCKmsg --> Kmsg_3_11_to_5_1["3.11-5.1 Implementation"]
    ABCKmsg --> Kmsg_5_1_plus["5.1+ Implementation"]
    
    ABCKmsg --> run_all["run_all()"]
    run_all --> symtab_checks["symtab_checks()"]
    symtab_checks --> KernelVersionDetection["Kernel Version Detection"]
    KernelVersionDetection --> ParseKmsgFormat["Parse Message Format"]
```

The `Kmsg` plugin:
1. Identifies the kernel version to determine the appropriate message buffer format
2. Extracts and decodes kernel messages
3. Provides timestamps, message levels, and message content

Sources:
- [volatility3/framework/plugins/linux/kmsg.py:21-1118]()

## Linux Utility Functions

The `LinuxUtilities` class provides various helper functions used across Linux analysis plugins:

```mermaid
classDiagram
    class LinuxUtilities {
        +_get_path_file() str
        +get_path_mnt() str
        +do_get_path() str
        +path_for_file() str
        +files_descriptors_for_process() Iterator
        +walk_internal_list() Generator
        +container_of() ObjectInterface
        +get_module_from_volobj_type() ModuleInterface
    }
```

Key utility functions include:
1. `path_for_file`: Resolves file paths from file objects
2. `files_descriptors_for_process`: Enumerates file descriptors for a process
3. `walk_internal_list`: Generic list traversal for Linux kernel linked lists
4. `container_of`: Implements the Linux kernel's container_of macro

Sources:
- [volatility3/framework/symbols/linux/__init__.py:99-578]()

## Linux Constants

The framework defines Linux-specific constants to interpret kernel structures, including:

| Constant Type | Description |
|---------------|-------------|
| SOCK_FAMILY | Address family identifiers (AF_UNIX, AF_INET, etc.) |
| TCP_STATES | TCP socket states (ESTABLISHED, LISTEN, etc.) |
| SOCK_TYPES | Socket types (STREAM, DGRAM, etc.) |
| CAPABILITIES | Linux capability flags |
| PF_KTHREAD | Process flag for kernel threads |

These constants support accurate interpretation of kernel data structures.

Sources:
- [volatility3/framework/constants/linux/__init__.py:11-513]()

## Conclusion

The Linux Analysis Capabilities in Volatility 3 provide a comprehensive set of tools for analyzing Linux memory dumps. These capabilities leverage Linux kernel structure definitions, memory access mechanisms, and specialized plugins to extract and interpret data from memory.

The modular design allows for:
1. Support for different kernel versions through version-specific symbol tables
2. Handling of kernel address space layout randomization (KASLR)
3. Extensible plugin architecture for adding new analysis capabilities
4. Object-oriented representation of kernel structures with enhanced functionality

For process-specific analysis details, see [Process and Task Analysis](#4.1). For filesystem-specific analysis, see [Filesystem and Mount Analysis](#4.2). For kernel module analysis details, see [Kernel Module Analysis](#4.3).

---

