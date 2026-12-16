<!-- source: DeepWiki mcp.deepwiki.com · repo DynamoRIO/drmemory · page 4 Extensions and Framework · fetched 2026-11-16 -->

# Extensions and Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/CMakeLists.txt](docs/CMakeLists.txt)
- [docs/CMake_doxyfile.cmake](docs/CMake_doxyfile.cmake)
- [docs/Doxyfile.in](docs/Doxyfile.in)
- [drsymcache/CMakeLists.txt](drsymcache/CMakeLists.txt)
- [drsyscall/CMakeLists.txt](drsyscall/CMakeLists.txt)
- [drsyscall/drsyscall.dox](drsyscall/drsyscall.dox)
- [framework/drmf.dox](framework/drmf.dox)
- [framework/public.h](framework/public.h)
- [make/rccheck.cmake](make/rccheck.cmake)
- [make/resources.rc](make/resources.rc)
- [tools/verinfo.c](tools/verinfo.c)
- [umbra/CMakeLists.txt](umbra/CMakeLists.txt)
- [umbra/umbra.dox](umbra/umbra.dox)

</details>



This document covers the Dr. Memory Framework (DRMF), a modular extension system that provides reusable components for memory debugging and analysis tools. The framework is built on top of DynamoRIO and consists of several specialized extensions that can be used independently or together to create sophisticated analysis tools.

For information about the standalone tools that use these extensions, see [Standalone Tools](#5). For details about the build system that orchestrates framework compilation, see [Build System](#6).

## Framework Architecture

The Dr. Memory Framework follows a layered architecture where DynamoRIO provides the foundation, DRMF provides reusable extensions, and various tools compose these extensions to create specialized functionality.

### Extension System Overview

```mermaid
graph TD
    DR["DynamoRIO Platform"] --> DRMF["Dr. Memory Framework"]
    
    subgraph "DRMF Extensions"
        DRSYSCALL["drsyscall<br/>System Call Monitoring"]
        UMBRA["umbra<br/>Shadow Memory Framework"]
        DRSYMCACHE["drsymcache<br/>Symbol Caching"]
        DRFUZZ["drfuzz<br/>Fuzz Testing"]
    end
    
    subgraph "Framework Infrastructure"
        PUBLIC_H["framework/public.h<br/>Common API & Types"]
        DRMF_UTILS["framework/drmf_utils.c<br/>Utility Functions"]
        VERSION["framework/version.c<br/>Version Management"]
    end
    
    subgraph "Client Tools"
        DRMEMORY["Dr. Memory"]
        DRHEAPSTAT["Dr. Heapstat"]
        DRLTRACE["drltrace"]
        DRSTRACE["drstrace"]
    end
    
    DRMF --> DRSYSCALL
    DRMF --> UMBRA
    DRMF --> DRSYMCACHE
    DRMF --> DRFUZZ
    
    PUBLIC_H --> DRSYSCALL
    PUBLIC_H --> UMBRA
    PUBLIC_H --> DRSYMCACHE
    PUBLIC_H --> DRFUZZ
    
    DRMF_UTILS --> DRSYSCALL
    DRMF_UTILS --> UMBRA
    DRMF_UTILS --> DRSYMCACHE
    
    VERSION --> DRSYSCALL
    VERSION --> UMBRA
    VERSION --> DRSYMCACHE
    VERSION --> DRFUZZ
    
    DRSYSCALL --> DRMEMORY
    UMBRA --> DRMEMORY
    DRSYMCACHE --> DRMEMORY
    
    DRSYSCALL --> DRLTRACE
    DRSYSCALL --> DRSTRACE
```

**Framework Extension Architecture**

Sources: [framework/public.h:22-88](), [framework/drmf.dox:36-102]()

### Common Framework Components

The framework provides a shared foundation through several key components:

**Version Management**: The framework uses a sophisticated versioning scheme defined in [framework/public.h:46-58]() with `DRMF_VERSION_COMPAT` and `DRMF_VERSION_CUR` macros to ensure API compatibility across versions.

**Status Codes**: A comprehensive set of status codes is defined in [framework/public.h:60-79]() through the `drmf_status_t` enum, providing standardized error handling across all extensions.

**Utility Infrastructure**: Extensions share common utility functions through `drmf_utils.c` and can optionally suppress notifications for exported versions.

Sources: [framework/public.h:22-88](), [drsyscall/CMakeLists.txt:39](), [umbra/CMakeLists.txt:82]()

## Core Extensions

### drsyscall Extension

The `drsyscall` extension provides comprehensive system call monitoring capabilities beyond the basic DynamoRIO API.

```mermaid
graph TD
    subgraph "drsyscall Implementation"
        DRSYSCALL_C["drsyscall.c<br/>Core Implementation"]
        
        subgraph "Platform-Specific Components"
            LINUX["drsyscall_linux.c<br/>table_linux.c<br/>table_linux_ioctl.c"]
            WINDOWS["drsyscall_windows.c<br/>table_windows_*.c<br/>drsyscall_wingdi.c"]
            MACOS["drsyscall_macos.c<br/>table_macos_bsd.c"]
        end
        
        subgraph "Library Variants"
            SHARED["drmf_drsyscall<br/>Exported Shared Library"]
            STATIC["drmf_drsyscall_static<br/>Exported Static Library"]
            INTERNAL["drmf_drsyscall_int<br/>Internal Static Library"]
        end
    end
    
    DRSYSCALL_C --> LINUX
    DRSYSCALL_C --> WINDOWS
    DRSYSCALL_C --> MACOS
    
    DRSYSCALL_C --> SHARED
    DRSYSCALL_C --> STATIC
    DRSYSCALL_C --> INTERNAL
```

**drsyscall Extension Components**

The extension provides several key features:
- **System Call Tables**: Platform-specific tables mapping system call numbers to names and parameter types
- **Parameter Analysis**: Detailed analysis of system call arguments and return values  
- **Memory Region Iteration**: Ability to iterate over memory regions read/written by system calls
- **Cross-Platform Abstraction**: Unified API across Linux, Windows, and macOS

Key functions include `drsys_init()`, `drsys_exit()`, and `drsys_cur_syscall_result()` for managing the extension lifecycle and querying system call information.

Sources: [drsyscall/CMakeLists.txt:21-159](), [drsyscall/drsyscall.dox:36-137]()

### umbra Extension  

The `umbra` extension provides a shadow memory framework for efficiently tracking metadata associated with application memory.

```mermaid
graph TD
    subgraph "umbra Implementation"
        UMBRA_C["umbra.c<br/>Core Shadow Memory Logic"]
        
        subgraph "Architecture-Specific"
            UMBRA_64["umbra_64.c<br/>64-bit Implementation"]
            UMBRA_32["umbra_32.c<br/>32-bit Implementation"]
        end
        
        subgraph "API Components"
            MAPPING["umbra_create_mapping()<br/>umbra_destroy_mapping()"]
            SHADOW_MEM["umbra_create_shadow_memory()<br/>umbra_delete_shadow_memory()"]
            ACCESS["Shadow Memory Access APIs"]
        end
    end
    
    UMBRA_C --> UMBRA_64
    UMBRA_C --> UMBRA_32
    
    UMBRA_C --> MAPPING
    UMBRA_C --> SHADOW_MEM
    UMBRA_C --> ACCESS
```

**umbra Shadow Memory Extension**

The extension provides:
- **Mapping Schemes**: Configurable schemes for mapping application addresses to shadow addresses
- **Lazy Allocation**: Page fault-based lazy shadow memory allocation for memory efficiency
- **Direct Access**: Advanced APIs for direct shadow memory access when performance is critical
- **Memory Region Iteration**: APIs to iterate over application and shadow memory regions

Key functions include `umbra_init()`, `umbra_exit()`, `umbra_create_mapping()`, and `umbra_create_shadow_memory()`.

Sources: [umbra/CMakeLists.txt:21-122](), [umbra/umbra.dox:36-106]()

### drsymcache Extension

The `drsymcache` extension provides persistent caching of symbol lookup data to improve performance of repeated symbol operations.

The extension is built with dependencies on `drmgr` and `drsyms` as configured in [drsymcache/CMakeLists.txt:49-64]() through the `configure_drsymcache_target` macro. It provides both shared and static library variants following the same pattern as other extensions.

Sources: [drsymcache/CMakeLists.txt:21-108]()

### drfuzz Extension

The `drfuzz` extension provides a fuzzing framework for automated testing, though specific implementation details are not visible in the provided files. It follows the same build patterns as other extensions and is referenced in the documentation system.

Sources: [make/resources.rc:103-110](), [docs/CMakeLists.txt:64-65]()

## Extension Build System

### Build Configuration Pattern

All DRMF extensions follow a consistent build pattern implemented through CMake macros:

```mermaid
graph TD
    subgraph "Build Configuration"
        CONFIGURE["configure_*_target()<br/>Common Build Settings"]
        EXPORT["export_*_target()<br/>Export Configuration"]
        
        subgraph "Library Variants"
            SHARED_LIB["Shared Library<br/>For External Use"]
            STATIC_LIB["Static Library<br/>For External Use"]
            INTERNAL_LIB["Internal Static Library<br/>For Dr. Memory Use"]
        end
        
        subgraph "Platform Settings"
            PIC_FLAGS["-fPIC on Unix<br/>Position Independent Code"]
            WIN_FLAGS["Windows-specific Flags<br/>/Gs65536 for x64"]
            RESOURCES["Windows Resource Files<br/>Version Information"]
        end
    end
    
    CONFIGURE --> SHARED_LIB
    CONFIGURE --> STATIC_LIB
    CONFIGURE --> INTERNAL_LIB
    
    CONFIGURE --> PIC_FLAGS
    CONFIGURE --> WIN_FLAGS
    
    RESOURCES --> SHARED_LIB
```

**Extension Build Configuration Pattern**

Each extension implements three build macros:
- **configure_*_target()**: Sets common compilation flags, PIC settings, and dependencies
- **export_*_target()**: Configures export settings and installs targets
- **Library variants**: Three versions - shared (exported), static (exported), and internal static

The pattern is exemplified in [drsyscall/CMakeLists.txt:86-102](), [umbra/CMakeLists.txt:53-78](), and [drsymcache/CMakeLists.txt:49-77]().

Sources: [drsyscall/CMakeLists.txt:86-128](), [umbra/CMakeLists.txt:53-90](), [drsymcache/CMakeLists.txt:49-87]()

### Resource Management

Windows builds include comprehensive version information through a shared resource file [make/resources.rc:1-209]() that defines version details for all DRMF components:

| Component | RC_IS_* Define | Description |
|-----------|----------------|-------------|
| drsyscall | `RC_IS_DRSYSCALL` | System call monitor |
| umbra | `RC_IS_UMBRA` | Shadow memory translator |
| drsymcache | `RC_IS_DRSYMCACHE` | Symbol caching library |
| drfuzz | `RC_IS_DRFUZZ` | Fuzz testing library |

The resource system provides file descriptions, version numbers, and company information for all framework components, ensuring consistent metadata across the entire framework.

Sources: [make/resources.rc:99-114](), [make/rccheck.cmake:25-54]()

## Documentation System

### Doxygen Integration

The framework uses a sophisticated documentation system that processes `.dox` files for each extension:

```mermaid
graph TD
    subgraph "Documentation Sources"
        DOX_FILES["*.dox Files<br/>Extension Documentation"]
        HEADERS["Header Files<br/>API Documentation"]
        OPTIONS["Options Documentation<br/>Generated from C code"]
    end
    
    subgraph "Processing Pipeline"
        CMAKE_DOXYFILE["CMake_doxyfile.cmake<br/>Configuration Generation"]
        CMAKE_RUNDOXYGEN["CMake_rundoxygen.cmake<br/>Documentation Generation"]
        DOXYFILE_IN["Doxyfile.in<br/>Template Configuration"]
    end
    
    subgraph "Output Formats"
        HTML_DOCS["HTML Documentation<br/>For Local Viewing"]
        EMBED_DOCS["Embedded Documentation<br/>For Web Integration"]
        RTF_DOCS["RTF Documentation<br/>Alternative Format"]
    end
    
    DOX_FILES --> CMAKE_DOXYFILE
    HEADERS --> CMAKE_DOXYFILE
    OPTIONS --> CMAKE_DOXYFILE
    
    CMAKE_DOXYFILE --> DOXYFILE_IN
    DOXYFILE_IN --> CMAKE_RUNDOXYGEN
    
    CMAKE_RUNDOXYGEN --> HTML_DOCS
    CMAKE_RUNDOXYGEN --> EMBED_DOCS
    CMAKE_RUNDOXYGEN --> RTF_DOCS
```

**Documentation Generation Pipeline**

The documentation system processes extension-specific `.dox` files as configured in [docs/CMakeLists.txt:111]():
- `drmf.dox`: Framework overview
- `drsyscall.dox`: System call monitoring extension  
- `umbra.dox`: Shadow memory extension
- `drsymcache.dox`: Symbol caching extension
- `drfuzz.dox`: Fuzzing framework extension

Each extension's documentation is integrated into the main Dr. Memory documentation through the `INPUT` configuration in [docs/Doxyfile.in:107-108]().

Sources: [docs/CMakeLists.txt:109-111](), [docs/Doxyfile.in:107-108](), [docs/CMake_doxyfile.cmake:210-226]()

## Usage and Integration

### CMake Integration

To use DRMF extensions in a client application, developers use the standard DynamoRIO extension mechanism:

```cmake
find_package(DrMemoryFramework)
use_DynamoRIO_extension(clientname drsyscall)
use_DynamoRIO_extension(clientname umbra)
```

The framework automatically configures include paths, library dependencies, and proper linking through the `find_package(DrMemoryFramework)` command.

### Extension Lifecycle

Each extension follows a consistent initialization pattern:
1. **Initialization**: Call extension-specific `*_init()` function (e.g., `drsys_init()`, `umbra_init()`)
2. **Registration**: Register for relevant DynamoRIO events through `drmgr`
3. **Usage**: Use extension APIs during event callbacks
4. **Cleanup**: Call extension-specific `*_exit()` function at process termination

The extensions integrate with DynamoRIO's `drmgr` extension to ensure proper event ordering and resource management.

Sources: [framework/drmf.dox:56-101](), [drsyscall/drsyscall.dox:48-102](), [umbra/umbra.dox:45-105]()

---

