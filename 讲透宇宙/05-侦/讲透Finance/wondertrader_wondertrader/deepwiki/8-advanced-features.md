<!-- source: DeepWiki mcp.deepwiki.com · repo wondertrader/wondertrader · page 8 Advanced Features · fetched 2026-11-12 -->

# Advanced Features

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/Share/CodeHelper.hpp](src/Share/CodeHelper.hpp)
- [src/Share/IniHelper.hpp](src/Share/IniHelper.hpp)
- [src/Share/StrUtil.hpp](src/Share/StrUtil.hpp)
- [src/Share/charconv.hpp](src/Share/charconv.hpp)
- [src/TestUnits/test_codehelper.cpp](src/TestUnits/test_codehelper.cpp)
- [src/WTSTools/CsvHelper.cpp](src/WTSTools/CsvHelper.cpp)
- [src/WTSTools/CsvHelper.h](src/WTSTools/CsvHelper.h)
- [src/WtShareHelper/ShareBlocks.cpp](src/WtShareHelper/ShareBlocks.cpp)
- [src/WtShareHelper/ShareBlocks.h](src/WtShareHelper/ShareBlocks.h)
- [src/WtShareHelper/WtShareHelper.cpp](src/WtShareHelper/WtShareHelper.cpp)
- [src/WtShareHelper/WtShareHelper.h](src/WtShareHelper/WtShareHelper.h)
- [src/WtUftCore/ShareManager.cpp](src/WtUftCore/ShareManager.cpp)
- [src/WtUftCore/ShareManager.h](src/WtUftCore/ShareManager.h)

</details>



This page describes the sophisticated features that extend WonderTrader's core functionality, focusing on components that enable high-performance and specialized operations in trading applications. For information about basic system architecture, see [System Architecture](#1.1), and for details about strategy development, see [Strategy Development](#3).

## Shared Memory System

The Shared Memory System is a critical infrastructure component that enables fast, efficient inter-process communication (IPC) between different components of WonderTrader. This feature is particularly important for the Ultra-Fast Trading engine where minimizing latency is essential.

### Architecture and Data Structure

```mermaid
classDiagram
    class ShareBlocks {
        -ShmBlockMap _shm_blocks
        -CmdBlockMap _cmd_blocks
        +init_master(name, path)
        +init_slave(name, path)
        +update_slave(name, bForce)
        +allocate_string(domain, section, key, initVal)
        +allocate_int32(domain, section, key, initVal)
        +set_string(domain, section, key, val)
        +get_string(domain, section, key, defVal)
    }

    class ShmBlock {
        +char _flag[8]
        +char _name[32]
        +SecInfo _sections[MAX_SEC_CNT]
        +uint64_t _updatetime
        +uint32_t _count
    }

    class SecInfo {
        +char _name[32]
        +KeyInfo _keys[MAX_KEY_CNT]
        +uint16_t _count
        +uint16_t _state
        +uint32_t _offset
        +uint64_t _updatetime
        +char _data[1024]
    }

    class KeyInfo {
        +char _key[32]
        +ValueType _type
        +uint32_t _offset
        +uint64_t _updatetime
    }

    ShareBlocks "1" -- "many" ShmBlock: contains
    ShmBlock "1" -- "many" SecInfo: contains
    SecInfo "1" -- "many" KeyInfo: contains
```

The shared memory system is organized hierarchically:
- `ShareBlocks` is the top-level manager class that handles memory allocation and access
- Each `ShmBlock` represents a named domain of shared memory
- Domains contain multiple `SecInfo` sections
- Sections contain multiple `KeyInfo` key-value pairs
- The actual data is stored in the `_data` buffer of each section

Sources: [src/WtShareHelper/ShareBlocks.h:102-192](), [src/WtShareHelper/ShareBlocks.cpp:8-79]()

### Master-Slave Model

The shared memory system implements a master-slave architecture:

```mermaid
graph TB
    subgraph "Master Process"
        MP["Master Process"]
        MS["init_master()"]
        MA["Memory Allocation"]
        MW["Write Access"]
    end
    
    subgraph "Shared Memory"
        MB["Memory Block"]
        SD["Sections & Data"]
    end
    
    subgraph "Slave Process"
        SP["Slave Process"]
        SS["init_slave()"]
        SU["update_slave()"]
        SR["Read Access"]
    end
    
    MP --> MS
    MS --> MB
    MA --> SD
    MB --- SD
    SD --- SP
    SP --> SS
    SP --> SU
    SR --> SD
    MW --> SD
```

1. **Master Process**:
   - Calls `init_master()` to create and initialize the shared memory
   - Has full read-write access to the memory block
   - Can create new sections and keys
   - Manages data that needs to be shared

2. **Slave Process**:
   - Calls `init_slave()` to connect to existing shared memory
   - Periodically calls `update_slave()` to get updates
   - Typically has read-only access to the shared data

Sources: [src/WtShareHelper/ShareBlocks.cpp:8-121](), [src/WtShareHelper/WtShareHelper.cpp:6-25]()

### Command Channel

Beyond key-value data sharing, the system includes a command channel for inter-process command transmission:

```mermaid
sequenceDiagram
    participant Commander as "Commander Process"
    participant Memory as "Shared Memory"
    participant Worker as "Worker Process"
    
    Commander->>Memory: init_cmder("channel", true)
    Worker->>Memory: init_cmder("channel", false)
    
    Commander->>Memory: add_cmd("channel", "START_TRADING")
    Memory-->>Worker: get_cmd("channel", lastIdx) returns "START_TRADING"
    
    Commander->>Memory: add_cmd("channel", "STOP_TRADING")
    Memory-->>Worker: get_cmd("channel", lastIdx) returns "STOP_TRADING"
```

The command channel provides a lightweight mechanism for processes to send commands to each other without requiring complex networking or additional IPC mechanisms.

Sources: [src/WtShareHelper/ShareBlocks.h:86-97](), [src/WtShareHelper/ShareBlocks.cpp:624-739](), [src/WtShareHelper/WtShareHelper.cpp:150-163]()

## Code Helper System

The Code Helper provides standardization and information extraction functions for trading instrument codes across different exchanges and markets, ensuring consistent handling of various code formats.

### Code Standardization

```mermaid
graph LR
    subgraph "Raw Exchange Codes"
        RFC1["Future: IF2112"]
        RFC2["Option: IO2301-P-4000"]
        RFC3["Stock: 600000"]
    end
    
    subgraph "CodeHelper"
        CH["CodeHelper.standardize()"]
    end
    
    subgraph "Standardized WonderTrader Codes"
        SC1["CFFEX.IF.2112"]
        SC2["CFFEX.IO2301.P.4000"]
        SC3["SSE.STK.600000"]
    end
    
    RFC1 --> CH
    RFC2 --> CH
    RFC3 --> CH
    
    CH --> SC1
    CH --> SC2
    CH --> SC3
```

The Code Helper converts exchange-specific instrument codes into a standardized WonderTrader format, providing consistency across different markets and exchange systems.

### Code Information Extraction

The `CodeInfo` structure stores extracted information from standardized codes:

```mermaid
classDiagram
    class CodeInfo {
        +char _code[MAX_INSTRUMENT_LENGTH]
        +char _exchg[MAX_INSTRUMENT_LENGTH]
        +char _product[MAX_INSTRUMENT_LENGTH]
        +char _ruletag[MAX_INSTRUMENT_LENGTH]
        +char _fullpid[MAX_INSTRUMENT_LENGTH]
        +uint8_t _exright
        +isExright()
        +isForwardAdj()
        +isBackwardAdj()
        +stdCommID()
    }
    
    class CodeHelper {
        +extractStdCode(stdCode, hotMgr)
        +rawMonthCodeToStdCode(code, exchg)
        +rawFlatCodeToStdCode(code, exchg, pid)
        +rawFutOptCodeToStdCode(code, exchg)
        +isStdChnFutOptCode(code)
        +isMonthlyCode(code)
        +stdCodeToStdCommID2(stdCode)
    }
    
    CodeHelper -- CodeInfo: creates
```

The extracted information includes:
- Exchange code (`_exchg`)
- Product code (`_product`)
- Instrument code (`_code`)
- Adjustment flags for stocks (`_exright`)

Sources: [src/Share/CodeHelper.hpp:33-95](), [src/Share/CodeHelper.hpp:586-657]()

### Supported Code Types

The Code Helper supports various trading code formats:

| Code Type | Example | Description |
|-----------|---------|-------------|
| Futures | `CFFEX.IF.2112` | Regular futures contract |
| Hot Contracts | `DCE.m.HOT` | Most active futures contract |
| Secondary Contracts | `DCE.m.2ND` | Second most active contract |
| Options | `CFFEX.IO2007.C.4000` | Call option with strike price 4000 |
| Stocks | `SSE.STK.600000` | Regular stock |
| Forward Adjusted | `SSE.STK.600000-` | Price adjusted for dividends (forward) |
| Backward Adjusted | `SSE.STK.600000+` | Price adjusted for dividends (backward) |

Sources: [src/Share/CodeHelper.hpp:126-222](), [src/TestUnits/test_codehelper.cpp:4-29]()

## Ultra-Fast Trading Integration

The Ultra-Fast Trading (UFT) engine leverages the shared memory system to achieve low-latency communication between its components. The `ShareManager` class bridges the UFT engine and the shared memory system.

```mermaid
graph TD
    subgraph "UFT Engine Components"
        UE["WtUftEngine"]
        SM["ShareManager"]
        SC["Strategy Context"]
    end
    
    subgraph "Shared Memory System"
        SB["ShareBlocks"]
        ED["Exchange Domain"]
        SD["Sync Domain"]
    end
    
    UE --> SM
    SM --> SB
    SB --> ED
    SB --> SD
    SC --> SM
```

### Parameter Synchronization

The UFT engine relies on shared memory for real-time parameter synchronization, crucial for high-frequency trading strategies where parameters may need updating without system restarts.

```mermaid
sequenceDiagram
    participant Config as "Configuration Tool"
    participant Memory as "Shared Memory"
    participant UFT as "UFT Engine"
    participant Strategy as "Trading Strategy"
    
    Config->>Memory: set_value("section", "key", value)
    Config->>Memory: commit_section("section")
    
    loop Watch loop
        UFT->>Memory: Check for updates
        Memory-->>UFT: Section update detected
        UFT->>Strategy: notify_params_update("section")
    end
    
    Strategy->>Memory: get_value("section", "key")
    Memory-->>Strategy: Returns updated value
    
    Strategy->>Strategy: Apply new parameters
```

The `ShareManager` continuously monitors the shared memory for parameter updates using a background thread. When changes are detected, it notifies the UFT engine, which then informs the affected strategy components.

Sources: [src/WtUftCore/ShareManager.h:36-136](), [src/WtUftCore/ShareManager.cpp:53-86]()

## Utility Components

WonderTrader includes several utility components that enhance its functionality:

### CSV Processing

The `CsvReader` class provides functionality for reading and parsing CSV files:

```mermaid
graph TD
    subgraph "CSV Reader Operations"
        L["load_from_file()"]
        N["next_row()"]
        G["get_int32/uint32/double/string()"]
    end
    
    subgraph "CSV File Structure"
        H["Headers"]
        R["Rows"]
        C["Cells"]
    end
    
    L --> H
    N --> R
    G --> C
    H --- R
    R --- C
```

Key features:
- Reading CSV files with custom field delimiters
- Automatic header field parsing and mapping
- Accessing data by column index or field name
- Type conversion functions for various data types

Sources: [src/WTSTools/CsvHelper.h:10-70](), [src/WTSTools/CsvHelper.cpp:8-178]()

### String Utilities and Character Encoding

The `StrUtil` class provides comprehensive string manipulation functions, while the character encoding utilities enable working with different text encodings:

| Component | Key Functions | Purpose |
|-----------|--------------|---------|
| StrUtil | trim(), split(), toLowerCase(), startsWith(), endsWith() | String manipulation for parsing and formatting |
| UTF8toChar | Convert UTF-8 to local encoding | Properly display international characters |
| ChartoUTF8 | Convert local encoding to UTF-8 | Ensure proper encoding for storage and transmission |
| URLEncode/Decode | URL-safe encoding of strings | Network communication and parameter passing |

These utilities ensure that WonderTrader can properly handle text data across different systems and locales.

Sources: [src/Share/StrUtil.hpp:23-557](), [src/Share/charconv.hpp:10-296]()

## Summary

WonderTrader's advanced features provide essential capabilities for building sophisticated, high-performance trading systems:

1. **Shared Memory System** enables efficient inter-process communication with minimal latency
2. **Code Helper** provides standardization and information extraction for various trading instrument codes
3. **UFT Integration** leverages shared memory for ultra-low-latency parameter synchronization
4. **Utility Components** offer additional functionality for data processing, string manipulation, and character encoding

These components form the foundation for implementing complex trading strategies with WonderTrader, particularly beneficial for high-frequency and algorithmic trading applications.

---

