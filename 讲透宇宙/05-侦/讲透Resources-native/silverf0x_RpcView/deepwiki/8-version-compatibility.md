<!-- source: DeepWiki mcp.deepwiki.com · repo silverf0x/RpcView · page 8 Version Compatibility · fetched 2026-11-16 -->

# Version Compatibility

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [RpcCore/CMakeLists.txt](RpcCore/CMakeLists.txt)
- [RpcCore/RpcCore2_32bits/RpcInternals.h](RpcCore/RpcCore2_32bits/RpcInternals.h)
- [RpcCore/RpcCore2_64bits/RpcInternals.h](RpcCore/RpcCore2_64bits/RpcInternals.h)
- [RpcCore/RpcCore4_32bits/RpcInternals.h](RpcCore/RpcCore4_32bits/RpcInternals.h)
- [RpcCore/RpcCore4_64bits/RpcInternals.h](RpcCore/RpcCore4_64bits/RpcInternals.h)
- [RpcCore/RpcCoreResource.rc](RpcCore/RpcCoreResource.rc)
- [RpcDecompiler/RpcDecompilerResource.rc](RpcDecompiler/RpcDecompilerResource.rc)
- [RpcView/RpcViewResource.rc](RpcView/RpcViewResource.rc)
- [RpcView/RpcViewVersion.h.in](RpcView/RpcViewVersion.h.in)

</details>



## Purpose and Scope

This document details how RpcView achieves compatibility across different Windows versions and architectures. It explains the mechanisms used to detect, adapt to, and support various Windows runtime environments, ensuring proper interpretation of RPC structures regardless of the underlying system.

## Supported Windows Versions and Architecture Matrix

RpcView is designed to work with multiple Windows versions and both 32-bit and 64-bit architectures. The table below summarizes the supported combinations:

| Windows Version | 32-bit (x86) | 64-bit (x64) | WOW64 (32-bit on 64-bit) |
|-----------------|--------------|--------------|--------------------------|
| Windows 7 SP1   | ✓            | ✓            | ✓                        |
| Windows 10      | ✓            | ✓            | ✓                        |
| Windows 11      | ✓            | ✓            | ✓                        |

Sources: [RpcCore/RpcCore2_32bits/RpcInternals.h:28-40](), [RpcCore/RpcCore2_64bits/RpcInternals.h:27-33](), [RpcCore/RpcCore4_32bits/RpcInternals.h:76-89](), [RpcCore/RpcCore4_64bits/RpcInternals.h:76-81]()

## Version Detection Architecture

RpcView employs a sophisticated version detection system to identify the specific Windows runtime it's analyzing and load the appropriate core module.

```mermaid
flowchart TB
    A["RpcView Application"] --> B["RpcCoreManager"]
    
    B -- "Windows Version\nDetection" --> C{"Runtime\nVersion Check"}
    
    C -- "Windows 7 SP1" --> D{"Architecture\nCheck"}
    C -- "Windows 10/11" --> E{"Architecture\nCheck"}
    
    D -- "32-bit" --> F["RpcCore2_32bits"]
    D -- "64-bit" --> G["RpcCore2_64bits"]
    
    E -- "32-bit" --> H["RpcCore4_32bits"]
    E -- "64-bit" --> I["RpcCore4_64bits"]
    
    F --> J["Load Appropriate\nStructure Definitions"]
    G --> J
    H --> J
    I --> J
    
    J --> K["Access RPC\nStructures in Memory"]
```

Sources: [RpcCore/RpcCore2_32bits/RpcInternals.h:8-28](), [RpcCore/RpcCore2_64bits/RpcInternals.h:7-27](), [RpcCore/RpcCore4_32bits/RpcInternals.h:7-77](), [RpcCore/RpcCore4_64bits/RpcInternals.h:7-77]()

## Runtime Version Detection Mechanism

At the core of RpcView's compatibility system is the `RPC_CORE_RUNTIME_VERSION` array, which defines the specific build numbers for each supported Windows version. These version numbers allow RpcView to precisely identify the exact runtime it's analyzing.

```mermaid
classDiagram
    class "RPC_CORE_RUNTIME_VERSION Array" {
        +RPC Version Map
        +Maps Windows builds to internal IDs
    }
    
    class "Windows 7 Versions" {
        +0x600011DB04001LL (6.1.7600.16385)
        +0x600011DB1446ALL (6.1.7601.17514)
        +0x600011DB1471DLL (6.1.7601.18205)
        +More specific builds...
    }
    
    class "Windows 10/11 Versions" {
        +0x6000324D70000LL (6.3.9431.0000)
        +0x6000325804000LL (6.3.9600.16384)
        +0xA000028004000LL (10.0.10240.16384)
        +0xA000055F00001LL (10.0.22000.1)
        +More specific builds...
    }
    
    "RPC_CORE_RUNTIME_VERSION Array" --> "Windows 7 Versions"
    "RPC_CORE_RUNTIME_VERSION Array" --> "Windows 10/11 Versions"
```

For Windows 10/11, RpcView has extensive version mappings that identify specific builds, from early Windows 10 releases like 10.0.10240.16384 to Windows 11 (10.0.22000.1) and beyond. Each version number represents a specific build where the internal RPC structures might have changed.

Sources: [RpcCore/RpcCore2_32bits/RpcInternals.h:8-28](), [RpcCore/RpcCore4_32bits/RpcInternals.h:7-77]()

## Architecture Support

RpcView includes specific handling for different architecture scenarios:

### Native Architecture Support

Each RpcCore module is designed for a specific architecture:
- RpcCore2_32bits: Native 32-bit for Windows 7
- RpcCore2_64bits: Native 64-bit for Windows 7
- RpcCore4_32bits: Native 32-bit for Windows 10/11
- RpcCore4_64bits: Native 64-bit for Windows 10/11

### WOW64 Support

WOW64 (Windows 32-bit on Windows 64-bit) requires special handling due to pointer size and memory layout differences. RpcView includes specific adaptations for WOW64 environments:

```mermaid
flowchart LR
    subgraph "64-bit Windows"
        A["64-bit Process"] --> B["64-bit RpcCore\n(Standard Pointers)"]
        C["32-bit Process\n(WOW64)"] --> D["32-bit WOW64 RpcCore\n(Special __ptr32 Pointers)"]
    end
    
    subgraph "32-bit Windows"
        E["32-bit Process"] --> F["32-bit RpcCore\n(Standard Pointers)"]
    end
```

The key difference in WOW64 handling is in the pointer definitions:

```
// For WOW64 environments:
#define PTR_T *__ptr32  // Special pointer type for WOW64
#define ULONG_PTR_T ULONG  // 32-bit size on 64-bit system

// For native environments:
#define ULONG_PTR_T ULONG_PTR
#define PTR_T *
```

Sources: [RpcCore/RpcCore2_32bits/RpcInternals.h:31-40](), [RpcCore/RpcCore4_32bits/RpcInternals.h:80-89](), [RpcCore/RpcCore4_64bits/RpcInternals.h:79-83]()

## RPC Structure Adaptation

One of the most critical aspects of version compatibility is adapting to the different memory layouts of RPC structures across Windows versions and architectures.

### Structure Layout Differences

The core RPC structures (`RPC_SERVER_T`, `RPC_INTERFACE_T`, and `RPC_ADDRESS_T`) have different field offsets and sizes depending on the Windows version and architecture. For example:

```mermaid
classDiagram
    class "RPC_SERVER_T (Windows 7 64-bit)" {
        +MUTEX_T Mutex
        +ULONG __bIslistening
        +BOOL bIsListening
        +ULONG MinimumCallThreads
        +Fields specific to Win7 x64...
    }
    
    class "RPC_SERVER_T (Windows 10/11 64-bit)" {
        +MUTEX_T Mutex
        +ULONG __bIslistening
        +ULONG bIsListening
        +ULONG MinimumCallThreads
        +Additional fields for Win10/11...
    }
    
    class "RPC_SERVER_T (Windows 10/11 32-bit)" {
        +MUTEX_T MUTEX
        +BOOL _bIslistening
        +BOOL bIsListening
        +ULONG MinimumCallThreads
        +WOW64-specific layout...
    }
```

The exact structure definitions vary significantly between versions to account for changes in the Windows RPC runtime. These precise definitions allow RpcView to correctly interpret the memory layout of RPC structures regardless of the Windows version.

Sources: [RpcCore/RpcCore2_64bits/RpcInternals.h:42-74](), [RpcCore/RpcCore4_64bits/RpcInternals.h:87-122](), [RpcCore/RpcCore4_32bits/RpcInternals.h:94-124]()

## Module Selection and Loading

RpcView uses a dynamic module selection process at runtime to load the appropriate RpcCore module based on the detected Windows version and architecture:

```mermaid
sequenceDiagram
    participant RV as "RpcView"
    participant RM as "RpcCoreManager"
    participant WinAPI as "Windows API"
    participant RC as "RpcCore Module"
    
    RV->>RM: Initialize
    RM->>WinAPI: GetVersionEx()
    WinAPI-->>RM: Windows Version Info
    
    RM->>WinAPI: IsWow64Process()
    WinAPI-->>RM: Architecture Info
    
    RM->>RM: Select appropriate module
    RM->>WinAPI: LoadLibrary(RpcCore_X_YYbits.dll)
    WinAPI-->>RM: Module Handle
    
    RM->>RC: Initialize RpcCore
    RC->>RC: Set up internal structures
    RC->>RC: Load runtime version map
    RC-->>RM: Initialization result
    
    RM-->>RV: RpcCore ready
```

The build system (CMake) compiles the appropriate modules based on the target architecture:

```cmake
if(${CMAKE_GENERATOR} MATCHES "Win64" OR ${CMAKE_GENERATOR_PLATFORM} MATCHES "x64")
    AddRpcCore(${Dir})
else(${CMAKE_GENERATOR} MATCHES "Win64" OR ${CMAKE_GENERATOR_PLATFORM} MATCHES "x64")
    if(${Dir} MATCHES "32bits")
        AddRpcCore(${Dir})
    endif(${Dir} MATCHES "32bits")
endif(${CMAKE_GENERATOR} MATCHES "Win64" OR ${CMAKE_GENERATOR_PLATFORM} MATCHES "x64")
```

Sources: [RpcCore/CMakeLists.txt:26-32]()

## Adding Support for New Windows Versions

To support new Windows versions, the following steps are required:

1. Add new version identifiers to the `RPC_CORE_RUNTIME_VERSION` array
2. Update the structure definitions if the memory layout has changed
3. Test with the new Windows version to ensure compatibility

The version numbers in the `RPC_CORE_RUNTIME_VERSION` array use a specific format that encodes the Windows version and build number:

- For Windows 7: `0x600011DBxxxxxx`
- For Windows 10/11: `0xA0000xxxxxxxx`

Where the last six digits represent the build number.

Sources: [RpcCore/RpcCore4_64bits/RpcInternals.h:7-77](), [RpcCore/RpcCore2_64bits/RpcInternals.h:7-27]()

## Version Information in Build System

The RpcView application and its modules include version information embedded in the resources:

```
FILEVERSION    _RPCVIEW_VERSION_MAJOR_,_RPCVIEW_VERSION_MINOR_,_RPCVIEW_VERSION_RELEASE_,_RPCVIEW_VERSION_BUILD_
PRODUCTVERSION _RPCVIEW_VERSION_MAJOR_,_RPCVIEW_VERSION_MINOR_,_RPCVIEW_VERSION_RELEASE_,_RPCVIEW_VERSION_BUILD_
```

These version numbers are defined in `RpcViewVersion.h.in` and are configured through CMake:

```
#define _RPCVIEW_VERSION_MAJOR_     @RPCVIEW_VERSION_MAJOR@
#define _RPCVIEW_VERSION_MINOR_     @RPCVIEW_VERSION_MINOR@
#define _RPCVIEW_VERSION_RELEASE_   @RPCVIEW_VERSION_RELEASE@
#define _RPCVIEW_VERSION_BUILD_     @RPCVIEW_VERSION_BUILD@
```

Sources: [RpcView/RpcViewVersion.h.in:4-8](), [RpcView/RpcViewResource.rc:25-27](), [RpcCore/RpcCoreResource.rc:24-26](), [RpcDecompiler/RpcDecompilerResource.rc:24-26]()

## Conclusion

RpcView's version compatibility system is a key feature that allows it to accurately interpret RPC structures across different Windows versions and architectures. By maintaining specific modules for each supported combination and precisely mapping Windows build numbers to internal structure layouts, RpcView can provide accurate analysis of RPC interfaces regardless of the underlying system.