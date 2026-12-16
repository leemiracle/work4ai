<!-- source: DeepWiki mcp.deepwiki.com · repo mandiant/flare-ida · page 9 Utility Libraries · fetched 2026-11-16 -->

# Utility Libraries

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [python/flare/jayutils.py](python/flare/jayutils.py)

</details>



This section documents the common utility libraries that provide shared functionality across the FLARE IDA Pro toolkit. These libraries contain reusable components for IDA Pro integration, logging enhancements, memory management, and external framework integration that are used by multiple analysis tools throughout the repository.

The primary utility library is `jayutils`, which provides core IDA Pro utilities, enhanced logging capabilities, and Vivisect framework integration. For detailed documentation of the jayutils library specifically, see [JayUtils - Core Utilities](#9.1).

## Utility Library Architecture

The utility libraries serve as a foundation layer supporting all other FLARE toolkit components:

### System Integration Overview

```mermaid
graph TB
    subgraph "FLARE Analysis Tools"
        SHELLCODE["shellcode_hash_search"]
        STRINGS["stackstrings_plugin"]
        TYPING["apply_callee_type"]
        EMULATION["ironstrings"]
        PATTERNS["idb2pat"]
    end
    
    subgraph "Utility Libraries"
        JAYUTILS["jayutils.py"]
        SEGHELPER["seghelper"]
        MYKUTILS["mykutils"]
    end
    
    subgraph "External Frameworks"
        IDA_API["IDA Pro APIs"]
        VIVISECT["Vivisect Framework"]
        LOGGING["Python Logging"]
    end
    
    SHELLCODE --> JAYUTILS
    STRINGS --> JAYUTILS
    TYPING --> JAYUTILS
    EMULATION --> JAYUTILS
    PATTERNS --> JAYUTILS
    
    JAYUTILS --> IDA_API
    JAYUTILS --> VIVISECT
    JAYUTILS --> LOGGING
    
    SEGHELPER --> IDA_API
    MYKUTILS --> IDA_API
```

Sources: [python/flare/jayutils.py:1-429]()

### Core Utility Categories

The utility libraries provide functionality across several key categories:

```mermaid
graph LR
    subgraph "jayutils Core Functions"
        IDA_COMPAT["IDA Version Compatibility"]
        MEMORY["Memory & Pointer Utils"]
        STRINGS["String Utilities"]
        NAMING["Symbol Naming"]
        LOGGING_ENH["Enhanced Logging"]
        STORAGE["Persistent Storage"]
        VIV_INTEGRATION["Vivisect Integration"]
        GRAPH_UTILS["Graph Traversal"]
    end
    
    subgraph "IDA API Abstraction"
        IDA_COMPAT --> API_V6["IDA 6.x APIs"]
        IDA_COMPAT --> API_V7["IDA 7.x APIs"]
        API_V6 --> UNIFIED_INTERFACE["Unified Interface"]
        API_V7 --> UNIFIED_INTERFACE
    end
    
    subgraph "Framework Integration"
        VIV_INTEGRATION --> WORKSPACE_CACHE["Workspace Caching"]
        VIV_INTEGRATION --> AUTO_ANALYSIS["Automatic Analysis"]
        STORAGE --> NETNODE_API["IDA Netnode Storage"]
    end
```

Sources: [python/flare/jayutils.py:39-41](), [python/flare/jayutils.py:54-174](), [python/flare/jayutils.py:183-272](), [python/flare/jayutils.py:276-366]()

## IDA Version Compatibility Layer

The utility libraries provide seamless compatibility across different IDA Pro versions by detecting the IDA version and routing API calls appropriately:

| Function Category | IDA 6.x Function | IDA 7.x Function | Wrapper Function |
|-------------------|------------------|------------------|------------------|
| Memory Access | `idc.Byte()` | `idc.get_db_byte()` | `getString()` |
| Segment Info | `idc.SegEnd()` | `idc.get_segm_end()` | `isValidPointer()` |
| Symbol Naming | `idc.MakeNameEx()` | `idc.set_name()` | `makeNameHard()` |
| File Paths | `idc.GetInputFilePath()` | `idc.get_input_file_path()` | `getInputFilepath()` |
| Segment Attributes | `idc.GetSegmentAttr()` | `idc.get_segm_attr()` | `getx86CodeSize()` |

Sources: [python/flare/jayutils.py:39-41](), [python/flare/jayutils.py:54-174]()

## Enhanced Logging Infrastructure

The utility libraries extend Python's standard logging with specialized capabilities for reverse engineering workflows:

### Logging Enhancement Features

```mermaid
graph TB
    subgraph "Standard Python Logging"
        LOGGER["logging.Logger"]
        HANDLERS["StreamHandler"]
        FORMATTERS["Formatter"]
    end
    
    subgraph "jayutils Logging Extensions"
        HEX_LOGGING["Hex Dump Logging"]
        LEVEL_METHODS["debugHex, infoHex, warningHex, errorHex"]
        FORMAT_UTILS["_formatLine, _getPrintChar"]
    end
    
    subgraph "Usage Patterns"
        DEBUG_HEX["logger.debugHex(bytes, msg)"]
        INFO_HEX["logger.infoHex(bytes, msg)"]
        WARN_HEX["logger.warningHex(bytes, msg)"]
        ERROR_HEX["logger.errorHex(bytes, msg)"]
    end
    
    LOGGER --> HEX_LOGGING
    HEX_LOGGING --> LEVEL_METHODS
    LEVEL_METHODS --> FORMAT_UTILS
    
    LEVEL_METHODS --> DEBUG_HEX
    LEVEL_METHODS --> INFO_HEX
    LEVEL_METHODS --> WARN_HEX
    LEVEL_METHODS --> ERROR_HEX
```

Sources: [python/flare/jayutils.py:183-272]()

## Vivisect Framework Integration

The utilities provide seamless integration with the Vivisect binary analysis framework, including workspace management and caching:

### Workspace Management Flow

```mermaid
flowchart TD
    START["loadWorkspace(filename)"] --> CHECK_CACHE["Check sys.modules cache"]
    CHECK_CACHE --> CACHE_HIT{"Cache Hit?"}
    CACHE_HIT -->|Yes| RETURN_CACHED["Return cached workspace"]
    CACHE_HIT -->|No| CHECK_NETNODE["Query IDB netnode for .viv path"]
    CHECK_NETNODE --> VIV_EXISTS{"VIV file exists?"}
    VIV_EXISTS -->|Yes| LOAD_VIV["vw.loadWorkspace(vivName)"]
    VIV_EXISTS -->|No| CHECK_DEFAULT["Check filename + '.viv'"]
    CHECK_DEFAULT --> DEFAULT_EXISTS{"Default VIV exists?"}
    DEFAULT_EXISTS -->|Yes| LOAD_VIV
    DEFAULT_EXISTS -->|No| LOAD_FROM_FILE["vw.loadFromFile(filename)"]
    LOAD_FROM_FILE --> ANALYZE{"fast=False?"}
    ANALYZE -->|No| DO_ANALYSIS["vw.analyze()"]
    ANALYZE -->|Yes| SAVE_WS["vw.saveWorkspace()"]
    DO_ANALYSIS --> SAVE_WS
    LOAD_VIV --> CACHE_RESULT["Cache in sys.modules"]
    SAVE_WS --> STORE_NETNODE["Store .viv path in netnode"]
    STORE_NETNODE --> CACHE_RESULT
    CACHE_RESULT --> RETURN_WS["Return workspace"]
```

Sources: [python/flare/jayutils.py:310-357]()

## Common Utility Functions

The libraries provide frequently-used helper functions that abstract common IDA Pro operations:

### String and Memory Operations

| Function | Purpose | IDA 6.x Implementation | IDA 7.x Implementation |
|----------|---------|----------------------|----------------------|
| `isValidPointer(va)` | Validate memory address | Uses `idc.SegEnd()` | Uses `idc.get_segm_end()` |
| `getString(ea, maxLen)` | Extract null-terminated string | Uses `idc.Byte()` | Uses `idc.get_db_byte()` |
| `makeNameHard(ea, name)` | Robust symbol naming | Uses `idc.MakeNameEx()` | Uses `idc.set_name()` |
| `isWideString(inStr)` | Detect wide character strings | Pattern matching | Pattern matching |
| `extractBasicWideString(inStr)` | Extract wide string content | Slice every 2nd byte | Slice every 2nd byte |

Sources: [python/flare/jayutils.py:47-128]()

### Architecture Detection

The `getx86CodeSize()` function determines the bitness of x86 code segments:

```mermaid
graph TD
    GET_SIZE["getx86CodeSize(ea=None)"] --> EA_PROVIDED{"EA provided?"}
    EA_PROVIDED -->|No| FIND_CODE["Find first code segment"]
    EA_PROVIDED -->|Yes| GET_BITNESS["Get segment bitness"]
    FIND_CODE --> CODE_FOUND{"Code segment found?"}
    CODE_FOUND -->|No| RAISE_ERROR["Raise RuntimeError"]
    CODE_FOUND -->|Yes| GET_BITNESS
    GET_BITNESS --> CHECK_BITNESS{"Bitness value?"}
    CHECK_BITNESS -->|0| RETURN_16["Return 16"]
    CHECK_BITNESS -->|1| RETURN_32["Return 32"]
    CHECK_BITNESS -->|2| RETURN_64["Return 64"]
    CHECK_BITNESS -->|Other| RAISE_BAD["Raise RuntimeError"]
```

Sources: [python/flare/jayutils.py:131-174]()

## Persistent Storage Management

The utilities provide netnode-based persistent storage within IDA databases:

### Netnode Storage Interface

```mermaid
graph LR
    subgraph "Netnode Operations"
        NETNODE_NAME["'$ jayutils'"]
        QUERY["queryIdbNetnode(key)"]
        SET["setIdbNetnode(key, value)"]
    end
    
    subgraph "Storage Use Cases"
        VIV_PATH["VIV_WORKSPACE_NAME"]
        CONFIG_DATA["Configuration Data"]
        CACHE_INFO["Cache Information"]
    end
    
    subgraph "IDA Database"
        NETNODE_API["idaapi.netnode"]
        HASHVAL["n.hashval(key)"]
        HASHSET["n.hashset(key, value)"]
    end
    
    QUERY --> NETNODE_API
    SET --> NETNODE_API
    NETNODE_API --> HASHVAL
    NETNODE_API --> HASHSET
    
    VIV_PATH --> QUERY
    VIV_PATH --> SET
    CONFIG_DATA --> QUERY
    CONFIG_DATA --> SET
    CACHE_INFO --> QUERY
    CACHE_INFO --> SET
```

Sources: [python/flare/jayutils.py:276-366]()

---

