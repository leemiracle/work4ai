<!-- source: DeepWiki mcp.deepwiki.com · repo NtQuery/Scylla · page 10 Configuration and Persistence · fetched 2026-11-16 -->

# Configuration and Persistence

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Scylla/ConfigurationHolder.cpp](Scylla/ConfigurationHolder.cpp)
- [Scylla/TreeImportExport.cpp](Scylla/TreeImportExport.cpp)
- [Scylla/TreeImportExport.h](Scylla/TreeImportExport.h)

</details>



This document covers Scylla's configuration management and data persistence capabilities. The configuration system manages application settings and user preferences, while the persistence system handles saving and loading import tree data for analysis sessions.

For information about specific configuration options available in the user interface, see [Configuration and Options](#4.3). For details about the import tree data structures that are persisted, see [Import Handling and Tree Management](#6.2).

## Overview

Scylla implements two primary persistence mechanisms:

1. **Configuration Management** - Application settings stored in INI format
2. **XML Serialization** - Import tree data export/import functionality

The configuration system uses Windows INI files to store user preferences and analysis settings, while the XML serialization system allows users to save and restore complete import analysis sessions including module information, import addresses, and validation states.

## Configuration System Architecture

The configuration system is built around the `ConfigurationHolder` class, which manages application settings using Windows INI file APIs.

```mermaid
graph TB
    subgraph "Configuration Management"
        CH["ConfigurationHolder"]
        CF["Configuration Objects"]
        INI["INI File Storage"]
    end
    
    subgraph "Configuration Types"
        BOOL["Boolean Settings"]
        STR["String Settings"] 
        DEC["Decimal Settings"]
        HEX["Hexadecimal Settings"]
    end
    
    subgraph "Storage Operations"
        LOAD["loadConfiguration()"]
        SAVE["saveConfiguration()"]
        READ["readXxxFromConfigFile()"]
        WRITE["saveXxxToConfigFile()"]
    end
    
    CH --> CF
    CF --> BOOL
    CF --> STR
    CF --> DEC
    CF --> HEX
    
    CH --> LOAD
    CH --> SAVE
    LOAD --> READ
    SAVE --> WRITE
    
    READ --> INI
    WRITE --> INI
    
    INI --> DISK["config.ini"]
```

Sources: [Scylla/ConfigurationHolder.cpp:10-30](), [Scylla/ConfigurationHolder.cpp:32-48](), [Scylla/ConfigurationHolder.cpp:50-69]()

### Configuration Data Types

The `Configuration` class supports four data types with specialized serialization methods:

| Type | Description | Storage Method |
|------|-------------|----------------|
| `Boolean` | True/false flags | INI integer values (0/1) |
| `String` | Text configuration | INI string values |
| `Decimal` | Numeric base-10 | INI string representation |
| `Hexadecimal` | Numeric base-16 | INI string with hex formatting |

Sources: [Scylla/ConfigurationHolder.cpp:159-174](), [Scylla/ConfigurationHolder.cpp:176-191]()

### Configuration Options

The system manages various application settings through enumerated configuration options:

```mermaid
graph LR
    subgraph "Core Settings"
        USE_PE["USE_PE_HEADER_FROM_DISK"]
        DEBUG["DEBUG_PRIVILEGE"]
        BACKUP["CREATE_BACKUP"]
        CHECKSUM["UPDATE_HEADER_CHECKSUM"]
    end
    
    subgraph "IAT Processing"
        IAT_NAME["IAT_SECTION_NAME"]
        IAT_FIX["IAT_FIX_AND_OEP_FIX"]
        ADVANCED["USE_ADVANCED_IAT_SEARCH"]
        NEW_IAT["CREATE_NEW_IAT_IN_SECTION"]
    end
    
    subgraph "Import Handling"
        SCAN_DIRECT["SCAN_DIRECT_IMPORTS"]
        FIX_NORMAL["FIX_DIRECT_IMPORTS_NORMAL"]
        FIX_UNIVERSAL["FIX_DIRECT_IMPORTS_UNIVERSAL"]
        APIS_DISK["APIS_ALWAYS_FROM_DISK"]
    end
    
    subgraph "Process Operations"
        SUSPEND["SUSPEND_PROCESS_FOR_DUMPING"]
        AUTO_UNLOAD["DLL_INJECTION_AUTO_UNLOAD"]
        ORIGINAL_THUNK["OriginalFirstThunk_SUPPORT"]
    end
```

Sources: [Scylla/ConfigurationHolder.cpp:12-28]()

## XML Serialization System

The `TreeImportExport` class provides XML-based persistence for import tree data, allowing users to save and restore analysis sessions.

```mermaid
graph TB
    subgraph "XML Export Process"
        EXP_START["exportTreeList()"]
        XML_DOC["TiXmlDocument Creation"]
        TARGET_INFO["setTargetInformation()"]
        MODULE_LIST["addModuleListToRootElement()"]
        SAVE_XML["saveXmlToFile()"]
    end
    
    subgraph "XML Import Process"
        IMP_START["importTreeList()"]
        READ_XML["readXmlFile()"]
        PARSE_TARGET["Parse Target Element"]
        PARSE_MODULES["parseAllElementModules()"]
        PARSE_IMPORTS["parseAllElementImports()"]
    end
    
    subgraph "Data Structures"
        MODULE_MAP["std::map<DWORD_PTR, ImportModuleThunk>"]
        IMPORT_THUNK["ImportThunk"]
        PROCESS_INFO["Process Information"]
    end
    
    EXP_START --> XML_DOC
    XML_DOC --> TARGET_INFO
    TARGET_INFO --> MODULE_LIST
    MODULE_LIST --> SAVE_XML
    
    IMP_START --> READ_XML
    READ_XML --> PARSE_TARGET
    PARSE_TARGET --> PARSE_MODULES
    PARSE_MODULES --> PARSE_IMPORTS
    
    MODULE_LIST --> MODULE_MAP
    PARSE_MODULES --> MODULE_MAP
    PARSE_IMPORTS --> IMPORT_THUNK
    TARGET_INFO --> PROCESS_INFO
```

Sources: [Scylla/TreeImportExport.cpp:11-27](), [Scylla/TreeImportExport.cpp:29-56]()

### XML Schema Structure

The XML format follows a hierarchical structure representing the complete import analysis state:

```mermaid
graph TB
    subgraph "XML Document Structure"
        ROOT["<target>"]
        MODULE["<module>"]
        IMPORT_VALID["<import_valid>"]
        IMPORT_INVALID["<import_invalid>"]
    end
    
    subgraph "Target Attributes"
        FILENAME["filename"]
        OEP_VA["oep_va"]
        IAT_VA["iat_va"] 
        IAT_SIZE["iat_size"]
    end
    
    subgraph "Module Attributes"
        MOD_NAME["filename"]
        FIRST_THUNK["first_thunk_rva"]
    end
    
    subgraph "Import Attributes"
        API_NAME["name"]
        ORDINAL["ordinal"]
        HINT["hint"]
        SUSPECT["suspect"]
        IAT_RVA["iat_rva"]
        ADDR_VA["address_va"]
    end
    
    ROOT --> FILENAME
    ROOT --> OEP_VA
    ROOT --> IAT_VA
    ROOT --> IAT_SIZE
    ROOT --> MODULE
    
    MODULE --> MOD_NAME
    MODULE --> FIRST_THUNK
    MODULE --> IMPORT_VALID
    MODULE --> IMPORT_INVALID
    
    IMPORT_VALID --> API_NAME
    IMPORT_VALID --> ORDINAL
    IMPORT_VALID --> HINT
    IMPORT_VALID --> SUSPECT
    IMPORT_VALID --> IAT_RVA
    IMPORT_VALID --> ADDR_VA
    
    IMPORT_INVALID --> IAT_RVA
    IMPORT_INVALID --> ADDR_VA
```

Sources: [Scylla/TreeImportExport.cpp:58-71](), [Scylla/TreeImportExport.cpp:125-136](), [Scylla/TreeImportExport.cpp:138-172]()

### Data Type Conversion

The XML serialization system includes specialized conversion functions for different data types:

| Function | Purpose | Format |
|----------|---------|--------|
| `ConvertDwordPtrToString()` | Address serialization | Hexadecimal with full precision |
| `ConvertWordToString()` | Ordinal/hint values | 4-digit hex format |
| `ConvertBoolToString()` | Boolean flags | "1" or "0" |
| `ConvertStringToDwordPtr()` | Address deserialization | Platform-specific parsing |
| `ConvertStringToWord()` | Word value parsing | Hex string to WORD |
| `ConvertStringToBool()` | Boolean parsing | String "1" to boolean true |

Sources: [Scylla/TreeImportExport.cpp:174-235]()

## File Storage Locations

Both persistence systems store data relative to the Scylla executable location:

```mermaid
graph LR
    subgraph "File System Layout"
        EXE_DIR["Scylla.exe Directory"]
        CONFIG_FILE["config.ini"]
        XML_FILES["*.xml files"]
    end
    
    subgraph "Path Resolution"
        GET_MODULE["GetModuleFileName()"]
        PATH_REMOVE["PathRemoveFileSpec()"]
        PATH_APPEND["PathAppend()"]
    end
    
    GET_MODULE --> PATH_REMOVE
    PATH_REMOVE --> PATH_APPEND
    PATH_APPEND --> EXE_DIR
    
    EXE_DIR --> CONFIG_FILE
    EXE_DIR --> XML_FILES
```

Sources: [Scylla/ConfigurationHolder.cpp:193-209](), [Scylla/TreeImportExport.cpp:6-9]()

The configuration file uses the section name `SCYLLA_CONFIG` for organizing settings within the INI file structure, while XML files are user-specified and can be saved to any accessible location.

Sources: [Scylla/ConfigurationHolder.cpp:6](), [Scylla/TreeImportExport.cpp:87-100]()

---

