<!-- source: DeepWiki mcp.deepwiki.com · repo volatilityfoundation/volatility3 · page 3 Windows Analysis Capabilities · fetched 2026-11-16 -->

# Windows Analysis Capabilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [development/banner_server.py](development/banner_server.py)
- [development/compare-vol.py](development/compare-vol.py)
- [development/debian-kernels.txt](development/debian-kernels.txt)
- [development/mac-kdk/parse_pbzx2.py](development/mac-kdk/parse_pbzx2.py)
- [development/pdbparse-to-json.py](development/pdbparse-to-json.py)
- [development/schema_validate.py](development/schema_validate.py)
- [development/stock-linux-json.py](development/stock-linux-json.py)
- [test/plugins/windows/test_scheduled_tasks.py](test/plugins/windows/test_scheduled_tasks.py)
- [volatility3/cli/volargparse.py](volatility3/cli/volargparse.py)
- [volatility3/framework/automagic/windows.py](volatility3/framework/automagic/windows.py)
- [volatility3/framework/constants/_version.py](volatility3/framework/constants/_version.py)
- [volatility3/framework/interfaces/symbols.py](volatility3/framework/interfaces/symbols.py)
- [volatility3/framework/objects/utility.py](volatility3/framework/objects/utility.py)
- [volatility3/framework/plugins/linux/graphics/fbdev.py](volatility3/framework/plugins/linux/graphics/fbdev.py)
- [volatility3/framework/plugins/windows/bigpools.py](volatility3/framework/plugins/windows/bigpools.py)
- [volatility3/framework/plugins/windows/dlllist.py](volatility3/framework/plugins/windows/dlllist.py)
- [volatility3/framework/plugins/windows/handles.py](volatility3/framework/plugins/windows/handles.py)
- [volatility3/framework/plugins/windows/kpcrs.py](volatility3/framework/plugins/windows/kpcrs.py)
- [volatility3/framework/plugins/windows/modscan.py](volatility3/framework/plugins/windows/modscan.py)
- [volatility3/framework/plugins/windows/modules.py](volatility3/framework/plugins/windows/modules.py)
- [volatility3/framework/plugins/windows/pedump.py](volatility3/framework/plugins/windows/pedump.py)
- [volatility3/framework/plugins/windows/processghosting.py](volatility3/framework/plugins/windows/processghosting.py)
- [volatility3/framework/plugins/windows/pslist.py](volatility3/framework/plugins/windows/pslist.py)
- [volatility3/framework/plugins/windows/psscan.py](volatility3/framework/plugins/windows/psscan.py)
- [volatility3/framework/plugins/windows/registry/hivelist.py](volatility3/framework/plugins/windows/registry/hivelist.py)
- [volatility3/framework/plugins/windows/timers.py](volatility3/framework/plugins/windows/timers.py)
- [volatility3/framework/plugins/windows/unloadedmodules.py](volatility3/framework/plugins/windows/unloadedmodules.py)
- [volatility3/framework/symbols/mac/extensions/__init__.py](volatility3/framework/symbols/mac/extensions/__init__.py)
- [volatility3/framework/symbols/windows/__init__.py](volatility3/framework/symbols/windows/__init__.py)
- [volatility3/framework/symbols/windows/extensions/__init__.py](volatility3/framework/symbols/windows/extensions/__init__.py)

</details>



## Purpose and Scope

This document describes the Windows-specific analysis capabilities in the Volatility3 memory forensics framework. It covers the core components that enable Windows memory analysis, including Windows object extensions, memory access mechanisms, and analysis plugins. The capabilities outlined here form the foundation for extracting and analyzing Windows artifacts from memory dumps, such as processes, threads, loaded modules, registry data, and more.

For information about core framework architecture, see [Core Architecture](#2). For Linux-specific analysis capabilities, see [Linux Analysis Capabilities](#4).

## Overview of Windows Analysis

Volatility3's Windows analysis capabilities consist of three main components:

1. **Windows Object Extensions**: Specialized classes that extend the base object system to provide Windows-specific functionality for data structures like processes, threads, and memory regions.

2. **Windows Memory Layering**: Mechanisms for identifying and accessing Windows memory structures through appropriate translation layers.

3. **Windows Analysis Plugins**: A collection of plugins that use the framework components to extract and analyze specific artifacts from Windows memory dumps.

```mermaid
flowchart TD
    subgraph "Memory Acquisition/Image"
        MemoryDump["Memory Dump"]
    end

    subgraph "Core Framework"
        TransLayer["Translation Layers"] --> ObjectSystem["Object System"]
        SymbolSpace["Symbol Tables/Space"] --> ObjectSystem
    end
    
    subgraph "Windows Components"
        WinExt["Windows Extensions<br>EPROCESS, ETHREAD, etc."]
        WinAutomagic["Windows Automagic<br>DTB Detection"]
        WinPlugins["Windows Analysis Plugins"]
    end
    
    subgraph "Analysis Results"
        ProcessInfo["Process Information"]
        ThreadInfo["Thread Information"]
        MemoryRegions["Memory Regions"]
        LoadedModules["Loaded Modules"]
        RegistryData["Registry Data"]
        FileObjects["File Objects"]
        NetworkInfo["Network Information"]
    end
    
    MemoryDump --> TransLayer
    WinAutomagic --> TransLayer
    SymbolSpace --> WinExt
    
    ObjectSystem --> WinExt
    WinExt --> WinPlugins
    
    WinPlugins --> ProcessInfo
    WinPlugins --> ThreadInfo
    WinPlugins --> MemoryRegions
    WinPlugins --> LoadedModules
    WinPlugins --> RegistryData
    WinPlugins --> FileObjects
    WinPlugins --> NetworkInfo
```

Sources:
- [volatility3/framework/automagic/windows.py:193-353]()
- [volatility3/framework/symbols/windows/__init__.py:11-66]()
- [volatility3/framework/symbols/windows/extensions/__init__.py:33-1024]()

## Windows Object Extensions

Volatility3 enhances the base object system with Windows-specific extensions that provide methods for accessing and interpreting Windows data structures. These extensions make it possible to navigate complex Windows memory structures and extract meaningful information.

### Process and Thread Objects

The `EPROCESS` and `ETHREAD` classes extend the basic object interface to provide Windows-specific process and thread functionality. These extensions add methods for:

- Retrieving process creation and exit times
- Accessing process memory through process-specific address spaces
- Enumerating loaded modules (DLLs)
- Accessing process handles
- Navigating thread structures
- Determining process and thread states

```mermaid
classDiagram
    class GenericIntelProcess {
        +_add_process_layer()
    }
    
    class EPROCESS {
        +UniqueProcessId
        +InheritedFromUniqueProcessId
        +ImageFileName
        +ActiveThreads
        +Peb
        +ObjectTable
        +VadRoot
        +is_valid()
        +add_process_layer()
        +get_peb()
        +get_peb32()
        +load_order_modules()
        +init_order_modules()
        +mem_order_modules()
        +get_handle_count()
        +get_session_id()
        +get_create_time()
        +get_exit_time()
        +get_is_wow64()
        +get_vad_root()
    }
    
    class ETHREAD {
        +Cid
        +CreateTime
        +ExitTime
        +is_valid()
        +get_create_time()
        +get_exit_time()
        +owning_process()
        +get_cross_thread_flags()
    }
    
    GenericIntelProcess <|-- EPROCESS
    EPROCESS "1" *-- "n" ETHREAD
```

Sources:
- [volatility3/framework/symbols/windows/extensions/__init__.py:538-676]()
- [volatility3/framework/symbols/windows/extensions/__init__.py:676-1024]()
- [volatility3/framework/symbols/windows/__init__.py:16-17]()

### Memory Management Objects

The `MMVAD` (Memory Virtual Address Descriptor) classes are key extensions for analyzing memory regions in Windows processes. These objects represent virtual memory regions and include methods for:

- Determining memory permissions
- Accessing mapped files
- Navigating the VAD tree structure
- Analyzing memory commitments

```mermaid
classDiagram
    class MMVAD_SHORT {
        +get_tag()
        +traverse()
        +get_right_child()
        +get_left_child()
        +get_parent()
        +get_start()
        +get_end()
        +get_size()
        +get_commit_charge()
        +get_private_memory()
        +get_protection()
        +get_file_name()
    }
    
    class MMVAD {
        +get_file_name()
    }
    
    MMVAD_SHORT <|-- MMVAD
```

Sources:
- [volatility3/framework/symbols/windows/extensions/__init__.py:41-347]()
- [volatility3/framework/symbols/windows/extensions/__init__.py:349-376]()
- [volatility3/framework/symbols/windows/__init__.py:32-34]()

### File and Device Objects

Windows extensions also include classes for handling file and device objects:

- `FILE_OBJECT`: Provides access to file information including paths and access permissions
- `DEVICE_OBJECT`: Allows analysis of device drivers and their relationships
- `DRIVER_OBJECT`: Provides access to driver information and related devices

```mermaid
classDiagram
    class ExecutiveObject {
        +get_object_header()
    }
    
    class FILE_OBJECT {
        +FileName
        +DeviceObject
        +is_valid()
        +file_name_with_device()
        +access_string()
    }
    
    class DEVICE_OBJECT {
        +get_device_name()
        +get_attached_devices()
    }
    
    class DRIVER_OBJECT {
        +get_driver_name()
        +get_devices()
        +is_valid()
    }
    
    ExecutiveObject <|-- FILE_OBJECT
    ExecutiveObject <|-- DEVICE_OBJECT
    ExecutiveObject <|-- DRIVER_OBJECT
    DRIVER_OBJECT "1" *-- "n" DEVICE_OBJECT
    DEVICE_OBJECT "1" *-- "n" FILE_OBJECT
```

Sources:
- [volatility3/framework/symbols/windows/extensions/__init__.py:407-470]()
- [volatility3/framework/symbols/windows/extensions/__init__.py:488-522]()
- [volatility3/framework/symbols/windows/__init__.py:25-27]()

## Windows Memory Layering

Windows memory analysis requires proper translation of virtual addresses to physical addresses. Volatility3 uses several mechanisms to identify and configure appropriate translation layers for Windows memory.

### Directory Table Base (DTB) Detection

The DTB is a crucial structure that maps virtual memory to physical memory in Windows. Volatility3 uses several methods to locate the DTB:

1. Scanning for self-referential page directory entries
2. Checking specific memory ranges where the DTB is typically found
3. Using heuristics based on Windows version

```mermaid
flowchart TD
    PhysicalLayer["Physical Layer<br>(memory image)"]
    
    subgraph "DTB Detection Methods"
        SelfRef64["64-bit Self-referential<br>pointer detection"]
        SelfRefPAE["PAE Self-referential<br>pointer detection"]
        SelfRef32["32-bit Self-referential<br>pointer detection"]
        RangeCheck["Known Range<br>Checks (0x150000-0x150000)"]
    end
    
    subgraph "Layer Construction"
        IntelLayer["Intel Layer<br>Translation"]
        WindowsLayer["Windows Intel Layer<br>(with proper DTB)"]
    end
    
    PhysicalLayer --> SelfRef64
    PhysicalLayer --> SelfRefPAE
    PhysicalLayer --> SelfRef32
    PhysicalLayer --> RangeCheck
    
    SelfRef64 -->|"found DTB"| WindowsLayer
    SelfRefPAE --> |"found DTB"| WindowsLayer
    SelfRef32 --> |"found DTB"| WindowsLayer
    RangeCheck --> |"found DTB"| WindowsLayer
    
    WindowsLayer --> |"enables"| ProcessAddressSpaces["Process Address Spaces"]
```

Sources:
- [volatility3/framework/automagic/windows.py:40-166]()
- [volatility3/framework/automagic/windows.py:193-353]()

### Process Address Spaces

After establishing the kernel memory layer, Volatility3 can create process-specific address spaces using each process's directory table base. This allows for analysis of process-specific memory.

The `add_process_layer` method in the `EPROCESS` class is responsible for:
1. Extracting the process-specific DTB
2. Creating a new translation layer for the process
3. Making this layer available for memory access

This enables plugins to:
- Access process-specific memory regions
- Analyze process-specific data structures like PEB and TEB
- Extract loaded modules and their content

Sources:
- [volatility3/framework/symbols/windows/extensions/__init__.py:743-771]()
- [volatility3/framework/plugins/windows/pslist.py:122-137]()

## Core Windows Analysis Plugins

Volatility3 includes numerous plugins for Windows memory analysis. These plugins leverage the Windows object extensions and memory layers to extract and analyze specific artifacts.

### Process Analysis

Process analysis plugins provide information about running and terminated processes in the system, including process relationships, execution times, and associated modules.

| Plugin | Description | Key Information Provided |
|--------|-------------|--------------------------|
| `pslist` | Lists processes from the active process list | PID, PPID, Name, Start/Exit times, threads, handles |
| `psscan` | Scans for process structures in memory | Same as pslist, but can also find hidden/terminated processes |
| `handles` | Lists handle tables for processes | Handle type, access permissions, object name |
| `dlllist` | Lists loaded modules in each process | Module base addresses, paths, sizes |
| `cmdline` | Shows command line arguments for processes | Full command line for each process |

```mermaid
flowchart TD
    PsActiveProcessHead["PsActiveProcessHead<br>(Kernel Symbol)"] --> 
    EPROCESS["_EPROCESS (Active Processes)<br>LinkedList"] -->
    |"traverse"| ProcessList["Process Information<br>PID, Name, etc."]
    
    PoolScanner["Pool Scanner"] --> |"scan for process signatures"| ProcessPool["Pool Objects<br>with Process Signatures"] -->
    |"validate"| ScanProcessList["Process Information<br>from Pool Scan"]
    
    EPROCESS --> |"ObjectTable"| HandleTable["Handle Tables"] -->
    |"traverse"| HandleList["Handle Information<br>Type, Access, Name"]
    
    EPROCESS --> |"add_process_layer"| ProcessLayer["Process Address Space"] -->
    ProcessPEB["Process Environment Block (PEB)"] -->
    |"Ldr.InLoadOrderModuleList"| ModuleList["Loaded Modules (DLLs)<br>Base, Path, Size"]
```

Sources:
- [volatility3/framework/plugins/windows/pslist.py:156-275]()
- [volatility3/framework/plugins/windows/psscan.py:149-231]()
- [volatility3/framework/plugins/windows/handles.py:57-286]()
- [volatility3/framework/plugins/windows/dlllist.py:88-192]()

### Memory Region Analysis

Memory region analysis plugins focus on analyzing the virtual address space of processes, including allocated memory regions, their permissions, and mapped files.

| Plugin | Description | Key Information Provided |
|--------|-------------|--------------------------|
| `vadinfo` | Lists Virtual Address Descriptors | Address ranges, permissions, mapped files |
| `vadyarascan` | Scans VAD regions with YARA rules | Matches of YARA rules in memory regions |
| `vaddump` | Dumps the content of VAD regions | Raw memory content of regions |
| `memmap` | Shows the memory map of a process | Mapped regions and their properties |

The VAD (Virtual Address Descriptor) tree is a key structure in Windows memory management that tracks memory allocations. Plugins traverse this tree to analyze memory regions.

```mermaid
flowchart TD
    EPROCESS["_EPROCESS"] --> |"VadRoot"| VadRoot["VAD Root Node"]
    
    VadRoot --> |"traverse"| VadTree["VAD Tree<br>(_MMVAD_SHORT/_MMVAD)"]
    
    VadTree --> VadInfo["VAD Information<br>Start, End, Protection"]
    VadTree --> |"has file"| MappedFile["Mapped File Information<br>Path, Offset"]
    
    VadInfo --> VadPlugins["VAD Analysis Plugins<br>vadinfo, vaddump, etc."]
    MappedFile --> VadPlugins
```

Sources:
- [volatility3/framework/symbols/windows/extensions/__init__.py:41-347]()
- [volatility3/framework/symbols/windows/extensions/__init__.py:349-376]()

### Module Analysis

Module analysis plugins examine loaded kernel modules and drivers, providing information about their presence, characteristics, and relationships.

| Plugin | Description | Key Information Provided |
|--------|-------------|--------------------------|
| `modules` | Lists loaded kernel modules | Base address, size, name, path |
| `modscan` | Scans for module structures | Same as modules, but can find unlinked modules |
| `driverirp` | Shows driver IRP handlers | IRP function pointers for drivers |
| `driverscan` | Scans for driver objects | Driver information from pool scanning |

```mermaid
flowchart TD
    PsLoadedModuleList["PsLoadedModuleList<br>(Kernel Symbol)"] --> 
    ModuleList["Module List<br>(_LDR_DATA_TABLE_ENTRY)"] -->
    |"traverse"| KernelModules["Kernel Module Information<br>Base, Size, Name, Path"]
    
    PoolScanner["Pool Scanner"] --> |"scan for module signatures 'MmLd'"| ModulePool["Pool Objects<br>with Module Signatures"] -->
    |"validate"| ScanModuleList["Module Information<br>from Pool Scan"]
    
    DRIVER_OBJECT["_DRIVER_OBJECT"] --> DriverFunctions["Driver Function Pointers<br>IRP Handlers, etc."]
    
    DRIVER_OBJECT --> |"DeviceObject"| DEVICE_OBJECT["_DEVICE_OBJECT"] -->
    |"traverse"| DeviceChain["Device Chain"]
```

Sources:
- [volatility3/framework/plugins/windows/modules.py:132-345]()
- [volatility3/framework/plugins/windows/modscan.py:62-87]()
- [volatility3/framework/symbols/windows/extensions/__init__.py:439-466]()

### Registry Analysis

Registry analysis plugins provide access to registry hives and their content, which contain crucial system and user configuration information.

| Plugin | Description | Key Information Provided |
|--------|-------------|--------------------------|
| `hivelist` | Lists registry hives | Hive addresses and file paths |
| `printkey` | Displays registry key values | Key values and data |
| `hivedump` | Dumps registry hives | Raw hive content |
| `userassist` | Shows UserAssist information | Program execution counts and times |

The registry is a hierarchical database in Windows that stores configuration settings. Volatility3 provides plugins to navigate and extract data from registry hives in memory.

```mermaid
flowchart TD
    CmHiveList["CmHiveList<br>(Kernel Symbol)"] --> 
    HiveList["Hive List<br>(_CMHIVE)"] -->
    |"traverse"| RegistryHives["Registry Hive Information<br>Address, Path"]
    
    RegistryHives --> |"create layer"| HiveLayer["Registry Layer"]
    
    HiveLayer --> RootNode["Root Node<br>(_CM_KEY_NODE)"]
    
    RootNode --> |"traverse"| KeyNodes["Key Nodes<br>(_CM_KEY_NODE)"]
    
    KeyNodes --> |"Values"| KeyValues["Key Values<br>(_CM_KEY_VALUE)"]
```

Sources:
- [volatility3/framework/plugins/windows/registry/hivelist.py:40-361]()
- [volatility3/framework/symbols/windows/extensions/registry.py]()

### Network Analysis

Network analysis plugins extract information about network connections, sockets, and related artifacts.

| Plugin | Description | Key Information Provided |
|--------|-------------|--------------------------|
| `netscan` | Scans for network objects | Connection information (IP, ports, state) |
| `netstat` | Shows network connections | Similar to netscan but uses different techniques |
| `sockets` | Lists socket objects | Socket information |

These plugins help identify network connections, which can be valuable for detecting command and control channels, data exfiltration, and other network-related activity.

## Advanced Analysis Capabilities

Beyond the basic analysis capabilities, Volatility3 provides more specialized plugins for in-depth Windows memory analysis.

### Malware Detection and Analysis

Several plugins are designed to help identify potential malware and suspicious activity:

| Plugin | Description | Key Information Provided |
|--------|-------------|--------------------------|
| `malfind` | Finds injected code and shellcode | Hidden executable regions |
| `ldrmodules` | Finds unlinked DLLs | DLLs that may be hidden from the process |
| `svcscan` | Scans for service information | Service configuration, potentially identifying malicious services |
| `callbacks` | Lists kernel callbacks | Potential persistence mechanisms |
| `ssdt` | Displays SSDT hooks | Potential system call hijacking |
| `timers` | Lists kernel timers | Potential persistence via timers |
| `processghosting` | Detects process ghosting techniques | Signs of process ghosting attacks |

Sources:
- [volatility3/framework/plugins/windows/timers.py:24-214]()
- [volatility3/framework/plugins/windows/processghosting.py:18-220]()

### Session and User Analysis

Plugins that focus on user sessions and activities:

| Plugin | Description | Key Information Provided |
|--------|-------------|--------------------------|
| `sessions` | Lists session information | User sessions and associated processes |
| `getsids` | Shows security identifiers | User SIDs for processes |
| `hashdump` | Extracts password hashes | NTLM password hashes from registry |
| `clipboard` | Shows clipboard content | Data copied to the clipboard |

### Hardware and System Information

Plugins that provide information about the system configuration:

| Plugin | Description | Key Information Provided |
|--------|-------------|--------------------------|
| `info` | Shows basic system information | OS version, CPU info, etc. |
| `kdbgscan` | Scans for KDBG data structure | Kernel debugger data |
| `devicetree` | Shows device tree | Hierarchical view of devices |
| `poolscanner` | Generic pool tag scanner | Memory pool allocations |
| `bigpools` | Lists big page pools | Large memory allocations |

Sources:
- [volatility3/framework/plugins/windows/bigpools.py:20-232]()

## Conclusion

Volatility3's Windows analysis capabilities provide a comprehensive toolkit for memory forensics on Windows systems. The framework's modular design, with specialized Windows extensions and plugins, enables detailed analysis of processes, memory regions, loaded modules, registry data, and other artifacts. These capabilities support a wide range of forensic tasks, from basic system profiling to advanced malware detection and analysis.

---

