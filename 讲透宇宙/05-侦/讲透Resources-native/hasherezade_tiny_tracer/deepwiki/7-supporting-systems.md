<!-- source: DeepWiki mcp.deepwiki.com · repo hasherezade/tiny_tracer · page 7 Supporting Systems · fetched 2026-11-16 -->

# Supporting Systems

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Crc.h](Crc.h)
- [DisasmCache.h](DisasmCache.h)
- [SysUtil.cpp](SysUtil.cpp)
- [Util.cpp](Util.cpp)
- [Util.h](Util.h)

</details>



This document covers the utility functions and performance optimization features that support TinyTracer's core instrumentation and analysis capabilities. These systems provide essential services for string manipulation, memory safety, data conversion, and performance optimization across all TinyTracer components.

For detailed information about utility functions, see [Utility Functions](#7.1). For performance optimization through instruction caching, see [Disassembly Cache](#7.2).

## Overview

TinyTracer's supporting systems consist of two primary components that provide foundational services to the main instrumentation engine:

1.  **Utility Functions** - A comprehensive set of string manipulation, memory safety, and data conversion utilities.
2.  **Disassembly Cache** - A performance optimization system that caches instruction disassembly results using CRC64 checksums.

## System Architecture

### Supporting Systems Integration

```mermaid
graph TB
    subgraph "Core TinyTracer Components"
        MAIN["TinyTracer.cpp<br/>Main Orchestrator"]
        ANTIDEBUG["AntiDebug System"]
        ANTIVM["AntiVm System"] 
        TRACE["TraceLog System"]
        SETTINGS["Settings System"]
        FUNCWATCH["FuncWatch System"]
    end
    
    subgraph "Supporting Systems"
        UTIL["util namespace<br/>Utility Functions"]
        CACHE["DisasmCache<br/>Instruction Cache"]
        CRC["crc64()<br/>Checksum Engine"]
        SYS["SysUtil<br/>Platform Abstractions"]
    end
    
    subgraph "Core Functions"
        HEXDUMP["hexdump()"]
        STRUTILS["String Utilities<br/>iequals(), trim(), etc."]
        MEMUTILS["Memory Safety<br/>getAsciiLen(), etc."]
        CONVERT["loadInt()"]
        PATHUTILS["makePath(), getDllName()"]
    end
    
    MAIN --> UTIL
    ANTIDEBUG --> UTIL
    ANTIVM --> UTIL
    TRACE --> UTIL
    SETTINGS --> UTIL
    FUNCWATCH --> UTIL
    
    MAIN --> CACHE
    TRACE --> CACHE
    
    UTIL --> HEXDUMP
    UTIL --> STRUTILS
    UTIL --> MEMUTILS
    UTIL --> CONVERT
    UTIL --> PATHUTILS
    
    CACHE --> CRC
    UTIL --> SYS
```

**Sources:** [Util.h:28-83](), [Util.cpp:1-157](), [DisasmCache.h:11-54](), [Crc.h:1-42](), [SysUtil.cpp:43-104]()

### Data Flow and Dependencies

```mermaid
flowchart LR
    subgraph "Input Data"
        BINDATA["Binary Data<br/>Memory Buffers"]
        STRINGS["String Data<br/>Paths, Names, etc."]
        INSTRUCTIONS["Instruction Data<br/>Disassembly Strings"]
    end
    
    subgraph "Utility Processing"
        SAFETY["Memory Safety<br/>PIN_CheckReadAccess()"]
        PARSING["String Parsing<br/>splitList(), trim()"]
        CONVERSION["Data Conversion<br/>loadInt(), stripQuotes()"]
        FORMATTING["Data Formatting<br/>hexdump(), getDllName()"]
        PLATFORM["SysUtil<br/>getReadableMemSize()"]
    end
    
    subgraph "Cache Processing"
        CHECKSUMS["CRC64 Calculation<br/>calcChecks()"]
        LOOKUP["Cache Lookup<br/>get()"]
        STORAGE["Cache Storage<br/>put()"]
    end
    
    subgraph "Output"
        SAFEDATA["Validated Data"]
        FORMATTED["Formatted Output"]
        CACHED["Cached Results"]
    end
    
    BINDATA --> SAFETY
    STRINGS --> PARSING
    STRINGS --> CONVERSION
    BINDATA --> FORMATTING
    BINDATA --> PLATFORM
    
    INSTRUCTIONS --> CHECKSUMS
    CHECKSUMS --> LOOKUP
    CHECKSUMS --> STORAGE
    
    SAFETY --> SAFEDATA
    PARSING --> SAFEDATA
    CONVERSION --> SAFEDATA
    FORMATTING --> FORMATTED
    PLATFORM --> SAFEDATA
    
    LOOKUP --> CACHED
    STORAGE --> CACHED
```

**Sources:** [Util.cpp:9-24](), [Util.cpp:26-52](), [DisasmCache.h:13-17](), [DisasmCache.h:28-50](), [SysUtil.cpp:43-104]()

## Utility Functions Categories

The utility functions in the `util` namespace are organized into several functional categories to support the tool's operations:

| Category | Functions | Purpose |
|----------|-----------|---------|
| **String Comparison** | `iequals()`, `isStrEqualI()` | Case-insensitive string comparison [Util.cpp:68-77](), [Util.cpp:116-127]() |
| **String Manipulation** | `trim()`, `stripQuotes()`, `splitList()`, `wstr_to_str()` | Text processing and parsing [Util.cpp:79-114](), [Util.h:71-78]() |
| **Memory Safety** | `getAsciiLen()`, `getAsciiLenW()`, `getReadableMemSize()` | Safe memory access and validation [Util.cpp:44-52](), [SysUtil.cpp:43-104]() |
| **Data Conversion** | `loadInt()` | Template-based integer parsing from strings [Util.h:42-64]() |
| **Path Processing** | `getDllName()`, `getDirectory()`, `makePath()` | Filesystem path manipulation [Util.cpp:54-66](), [Util.cpp:129-156]() |
| **Binary Formatting** | `hexdump()` | Convert memory buffers to readable hex strings [Util.cpp:9-24]() |

**Sources:** [Util.h:28-83](), [Util.cpp:1-157](), [SysUtil.cpp:43-104]()

## Disassembly Cache Architecture

### Cache Implementation Details

The `DisasmCache` structure provides a high-performance mechanism to avoid redundant disassembly of frequently executed instructions. It maps 64-bit checksums of disassembly strings to pre-allocated character buffers.

```mermaid
graph TB
    subgraph "Cache Operations"
        INPUT["Disassembly String<br/>Input"]
        CALC["calcChecks()<br/>CRC64 Calculation"]
        CHECK["get()<br/>Cache Lookup"]
        STORE["put()<br/>Cache Storage"]
    end
    
    subgraph "Storage Layer"
        MAP["std::map<uint64_t, char*><br/>disasmLines"]
        KEYS["CRC64 Keys<br/>uint64_t checksums"]
        VALUES["String Buffers<br/>malloc'd char arrays"]
    end
    
    subgraph "CRC64 Engine"
        TABLE["crc64_tab[256]<br/>Lookup Table"]
        FUNC["crc64()<br/>Hash Function"]
    end
    
    INPUT --> CALC
    CALC --> CHECK
    CHECK --> MAP
    CHECK -->|miss| STORE
    STORE --> MAP
    
    CALC --> FUNC
    FUNC --> TABLE
    
    MAP --> KEYS
    MAP --> VALUES
```

**Sources:** [DisasmCache.h:11-54](), [Crc.h:44-183]()

### Performance Characteristics

The disassembly cache provides significant performance benefits by:

1.  **Hash-based Lookup** - Uses CRC64 checksums for efficient cache access via `std::map<uint64_t, char*>` [DisasmCache.h:53]().
2.  **Manual Memory Management** - Allocates string buffers using `malloc` in `put()` [DisasmCache.h:45]() and ensures cleanup in the destructor [DisasmCache.h:21-26]().
3.  **Collision Resistance** - Employs the "Jones" CRC64 variant with a 256-entry lookup table for high-speed, low-collision hashing [Crc.h:3-13](), [Crc.h:44-183]().

The cache stores instruction disassembly strings using their CRC64 checksums as keys, implemented in the `calcChecks()` method [DisasmCache.h:13-17]().

## Memory Safety and Platform Abstraction

TinyTracer integrates closely with Intel PIN's memory validation system and provides platform-specific abstractions for memory querying.

*   **Memory Validation**: Functions like `hexdump` and `getStrLen` utilize `PIN_CheckReadAccess` to verify memory readability before access [Util.cpp:13-15](), [Util.cpp:33-35]().
*   **Platform Abstraction**: `getReadableMemSize` provides a cross-platform way to determine the size of a readable memory region, using `VirtualQuery` on Windows [SysUtil.cpp:51-73]() and parsing `/proc/self/maps` on Linux [SysUtil.cpp:75-102]().
*   **Constants**: Defines essential constants like `PAGE_SIZE` (0x1000) and `PATH_SEPARATOR` based on the target OS [Util.h:17-25]().

**Sources:** [Util.h:11-25](), [Util.cpp:9-52](), [SysUtil.cpp:43-104]()

---

