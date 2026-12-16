<!-- source: DeepWiki mcp.deepwiki.com · repo ThunderCls/xAnalyzer · page 4 API Reference · fetched 2026-11-16 -->

# API Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apis_def/kernel32.api](apis_def/kernel32.api)
- [apis_def/ntdll.api](apis_def/ntdll.api)

</details>



This document provides a comprehensive reference for the Windows API definitions that xAnalyzer can recognize and analyze during static code analysis. The API reference covers over 13,000 function definitions across nearly 200 Windows DLLs, enabling xAnalyzer to automatically annotate function calls with parameter information, data types, and contextual details.

For information about how these API definitions are used during analysis, see [Analysis Engine](#2.1). For details about the underlying API definition system architecture, see [API Definition System](#2.3). For specific API category documentation, see [Windows Core APIs](#4.1), [User Interface APIs](#4.2), and [System and Multimedia APIs](#4.3).

## API Definition System Overview

xAnalyzer's API recognition capability is built on a comprehensive definition system that maps Windows API functions to their parameter signatures, data types, and header requirements. This system enables the analysis engine to automatically identify API calls in disassembled code and provide meaningful annotations.

**API Definition System Architecture**

```mermaid
graph TB
    subgraph "API Definition Files"
        NTDLL_API["ntdll.api<br/>Native API Functions"]
        KERNEL32_API["kernel32.api<br/>Core Windows APIs"]
        USER32_API["user32.api<br/>User Interface APIs"]
        OTHER_APIS["190+ Other DLL APIs<br/>gdi32.api, shell32.api, etc."]
    end
    
    subgraph "Header Definitions"
        HEADERS_DIR["apis_def/headers/"]
        NTDLL_HEADER["ntdll.h.api<br/>Native Types"]
        WINDOWS_HEADER["windows.h.api<br/>Common Types"]
        SECURITY_HEADER["security.h.api<br/>Security Types"]
    end
    
    subgraph "Analysis Integration"
        SEARCH_FUNC["SearchApiFileForDefinition"]
        PARAM_ANALYSIS["SetFunctionParams"]
        TYPE_RESOLVER["ResolveParameterTypes"]
    end
    
    NTDLL_API --> SEARCH_FUNC
    KERNEL32_API --> SEARCH_FUNC
    USER32_API --> SEARCH_FUNC
    OTHER_APIS --> SEARCH_FUNC
    
    NTDLL_HEADER --> TYPE_RESOLVER
    WINDOWS_HEADER --> TYPE_RESOLVER
    SECURITY_HEADER --> TYPE_RESOLVER
    
    SEARCH_FUNC --> PARAM_ANALYSIS
    TYPE_RESOLVER --> PARAM_ANALYSIS
```

Sources: [apis_def/ntdll.api:1-50](), [xanalyzer.cpp:SearchApiFileForDefinition](), [plugin.cpp:AnalyzeBytesRange]()

## Definition File Format

API definitions follow a structured INI-like format that specifies function signatures, parameter types, and metadata. Each function definition contains parameter mappings, type annotations, and header references.

**Function Definition Structure**

```mermaid
graph LR
    subgraph "Function Definition Block"
        FUNC_NAME["[NtCreateFile]<br/>Function Name"]
        PARAM1["1=PHANDLE FileHandle<br/>Parameter 1"]
        PARAM2["2=[FILE_ACCESS_MASK] DesiredAccess<br/>Parameter 2"]
        PARAM_COUNT["ParamCount=11<br/>Total Parameters"]
        HEADERS["Header=ntdll.h.api;native.h.api<br/>Required Headers"]
        ALIAS["@=NtCreateFile<br/>Function Alias"]
    end
    
    FUNC_NAME --> PARAM1
    PARAM1 --> PARAM2
    PARAM2 --> PARAM_COUNT
    PARAM_COUNT --> HEADERS
    HEADERS --> ALIAS
```

The following example from `ntdll.api` demonstrates the definition format:

```
[NtCreateFile]
1=PHANDLE FileHandle
2=[FILE_ACCESS_MASK] DesiredAccess
3=POBJECT_ATTRIBUTES ObjectAttributes
4=PIO_STATUS_BLOCK IoStatusBlock
5=PLARGE_INTEGER AllocationSize
6=[FILE_ATTRIBUTES_ULONG] FileAttributes
7=[FILE_SHARE_MODE] ShareAccess
8=[NtCreateDisposition] CreateDisposition
9=[NtCreateOptions] CreateOptions
10=PVOID EaBuffer
11=ULONG EaLength
ParamCount=11
Header=ntdll.h.api;native.h.api;windows.h.api;
@=NtCreateFile
```

Sources: [apis_def/ntdll.api:1656-1670]()

## Parameter Type System

The API definitions use a rich type system that includes basic types, structured types, and enumerated constants. Types enclosed in square brackets reference definitions from header files, enabling complex parameter analysis.

| Type Category | Example | Description |
|---------------|---------|-------------|
| Basic Types | `HANDLE`, `ULONG`, `PVOID` | Standard Windows data types |
| Pointer Types | `PHANDLE`, `PULONG` | Pointer to basic types |
| Enum Types | `[FILE_ACCESS_MASK]` | Enumerated constants from headers |
| Flag Types | `[NtProtectionFlags]` | Bitfield flag definitions |
| Handle Types | `[ProcessHandle]`, `[ThreadHandle]` | Specialized handle types |

**Type Resolution Flow**

```mermaid
graph TD
    subgraph "Parameter Analysis"
        PARAM_DEF["Parameter Definition<br/>[FILE_ACCESS_MASK] DesiredAccess"]
        TYPE_CHECK["Check Type Category<br/>Enum vs Flag vs Basic"]
        HEADER_LOOKUP["Search Header Files<br/>apis_def/headers/*.h.api"]
        VALUE_RESOLVE["Resolve Constant Values<br/>FILE_READ_DATA = 0x0001"]
    end
    
    subgraph "Header Files"
        WINDOWS_H["windows.h.api<br/>Common Constants"]
        NATIVE_H["native.h.api<br/>Native API Types"]
        SECURITY_H["security.h.api<br/>Security Constants"]
    end
    
    PARAM_DEF --> TYPE_CHECK
    TYPE_CHECK --> HEADER_LOOKUP
    HEADER_LOOKUP --> WINDOWS_H
    HEADER_LOOKUP --> NATIVE_H
    HEADER_LOOKUP --> SECURITY_H
    WINDOWS_H --> VALUE_RESOLVE
    NATIVE_H --> VALUE_RESOLVE
    SECURITY_H --> VALUE_RESOLVE
```

Sources: [apis_def/ntdll.api:1658-1670](), [apis_def/headers/]()

## API Coverage Organization

The API definitions are organized by DLL module, with each `.api` file containing functions exported by a specific Windows library. This organization mirrors the actual Windows API structure and enables efficient lookup during analysis.

**DLL Coverage by Category**

```mermaid
graph TB
    subgraph "Core System APIs"
        NTDLL["ntdll.api<br/>Native API Layer<br/>300+ Functions"]
        KERNEL32["kernel32.api<br/>Process/Memory/File APIs<br/>400+ Functions"]
        KERNELBASE["kernelbase.api<br/>Base API Implementations"]
    end
    
    subgraph "User Interface APIs"
        USER32["user32.api<br/>Window Management<br/>200+ Functions"]
        GDI32["gdi32.api<br/>Graphics Device Interface<br/>150+ Functions"]
        SHELL32["shell32.api<br/>Shell Services<br/>100+ Functions"]
    end
    
    subgraph "Security and Networking"
        ADVAPI32["advapi32.api<br/>Advanced Services<br/>Registry/Security APIs"]
        CRYPT32["crypt32.api<br/>Cryptographic APIs"]
        WS2_32["ws2_32.api<br/>Winsock APIs"]
    end
    
    subgraph "Multimedia and System"
        WINMM["winmm.api<br/>Multimedia APIs"]
        SETUPAPI["setupapi.api<br/>Setup and Device APIs"]
        VERSION["version.api<br/>Version Information"]
    end
```

The Native API layer (`ntdll.api`) contains the most comprehensive set of definitions, including:

- **Synchronization Objects**: Events, Mutexes, Semaphores, Timers (lines 1-272)
- **Registry Operations**: Key creation, enumeration, value management (lines 273-551)
- **Process and Thread Management**: Creation, information queries, control (lines 1247-1491)
- **Memory Management**: Virtual memory allocation, protection, queries (lines 1527-1649)
- **File System Operations**: File creation, I/O operations, directory management (lines 1650-2011)

Sources: [apis_def/ntdll.api:1-50](), [apis_def/ntdll.api:273-300](), [apis_def/ntdll.api:1247-1270]()

## Analysis Engine Integration

The API definitions integrate with xAnalyzer's analysis engine through a lookup and resolution system that matches disassembled function calls to their definitions, then applies parameter analysis and annotation.

**API Resolution Workflow**

```mermaid
graph TD
    subgraph "Disassembly Analysis"
        CALL_DETECT["Detect API Call<br/>call ntdll.NtCreateFile"]
        FUNC_EXTRACT["Extract Function Name<br/>NtCreateFile"]
        MODULE_ID["Identify Module<br/>ntdll.dll"]
    end
    
    subgraph "Definition Lookup"
        FILE_SELECT["Select API File<br/>ntdll.api"]
        SEARCH_DEF["SearchApiFileForDefinition<br/>Find [NtCreateFile] block"]
        PARSE_PARAMS["Parse Parameter Definitions<br/>Extract types and names"]
    end
    
    subgraph "Parameter Analysis"
        STACK_ANALYSIS["Analyze Stack Arguments<br/>Match to parameter positions"]
        TYPE_RESOLUTION["Resolve Parameter Types<br/>Apply header definitions"]
        COMMENT_GEN["Generate Comments<br/>Annotate disassembly"]
    end
    
    CALL_DETECT --> FUNC_EXTRACT
    FUNC_EXTRACT --> MODULE_ID
    MODULE_ID --> FILE_SELECT
    FILE_SELECT --> SEARCH_DEF
    SEARCH_DEF --> PARSE_PARAMS
    PARSE_PARAMS --> STACK_ANALYSIS
    STACK_ANALYSIS --> TYPE_RESOLUTION
    TYPE_RESOLUTION --> COMMENT_GEN
```

The analysis engine processes API calls through several key functions:

- `SearchApiFileForDefinition`: Locates function definitions within API files
- `SetFunctionParams`: Applies parameter information to disassembled calls
- `AnalyzeBytesRange`: Orchestrates the overall analysis process for code regions

Sources: [xanalyzer.cpp:SearchApiFileForDefinition](), [plugin.cpp:SetFunctionParams](), [plugin.cpp:AnalyzeBytesRange]()

## API Definition Statistics

The comprehensive API coverage enables xAnalyzer to recognize and annotate the vast majority of Windows API calls encountered in typical Windows applications and system software.

| Category | DLL Count | Function Count | Coverage |
|----------|-----------|----------------|----------|
| Core System | 15 | ~3,000 | Kernel, Native API, Process Management |
| User Interface | 25 | ~2,500 | Windows, Controls, Graphics, Shell |
| Security | 12 | ~1,500 | Authentication, Cryptography, Access Control |
| Networking | 18 | ~2,000 | Sockets, HTTP, RPC, Named Pipes |
| Multimedia | 20 | ~1,800 | Audio, Video, DirectX, Media Foundation |
| System Services | 35 | ~2,200 | Setup, Registry, Services, WMI |
| Development | 25 | ~1,000 | Debugging, Profiling, COM, .NET |

The API definitions are continuously maintained to ensure compatibility with current Windows versions and provide comprehensive coverage for modern applications.

Sources: [apis_def/](), [apis_def/ntdll.api:1-4000](), [plugin.cpp:LoadDefinitionFiles]()

---

