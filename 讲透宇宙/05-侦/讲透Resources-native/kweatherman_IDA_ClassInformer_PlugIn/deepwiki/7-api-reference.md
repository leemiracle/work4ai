<!-- source: DeepWiki mcp.deepwiki.com · repo kweatherman/IDA_ClassInformer_PlugIn · page 7 API Reference · fetched 2026-11-16 -->

# API Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Main.h](Main.h)
- [RTTI.h](RTTI.h)
- [undname.h](undname.h)

</details>



This page provides a technical reference for the key functions, data structures, and interfaces in the IDA ClassInformer Plugin. It covers the public APIs that enable RTTI analysis, virtual function table processing, and IDA Pro integration.

For implementation details about specific data structures, see [Core Data Structures](#7.1). For helper functions and common operations, see [Utility Functions](#7.2). For architectural overview of how these APIs work together, see [Core Architecture](#3).

## API Overview

The plugin exposes APIs across four main functional areas: IDA integration utilities, RTTI structure analysis, name demangling, and segment management. These APIs are designed to work with Microsoft Visual C++ compiled binaries containing RTTI information.

```mermaid
graph TB
    subgraph "IDA Integration Layer"
        setName["setName()"]
        setComment["setComment()"]
        addTableEntry["addTableEntry()"]
        fixDword["fixDword()"]
        fixEa["fixEa()"]
        fixFunction["fixFunction()"]
    end
    
    subgraph "RTTI Analysis Layer"
        COL_isValid["_RTTICompleteObjectLocator::isValid()"]
        COL_tryStruct["_RTTICompleteObjectLocator::tryStruct()"]
        TypeInfo_getName["type_info::getName()"]
        BCD_isValid["_RTTIBaseClassDescriptor::isValid()"]
        CHD_isValid["_RTTIClassHierarchyDescriptor::isValid()"]
        processVftable["processVftable()"]
    end
    
    subgraph "Name Demangling Layer"
        unDName["__unDName()"]
        getPlainTypeName["getPlainTypeName()"]
        UNDNAME_FLAGS["UNDNAME_* Constants"]
    end
    
    subgraph "Memory Management Layer"
        getVerifyEa["getVerifyEa()"]
        getVerify32["getVerify32<T>()"]
        FindCachedSegment["FindCachedSegment()"]
        SEGMENT_struct["SEGMENT struct"]
    end
    
    subgraph "Validation Layer"
        hasName["hasName()"]
        hasComment["hasComment()"]
        hasAnteriorComment["hasAnteriorComment()"]
    end
    
    COL_isValid --> BCD_isValid
    COL_isValid --> CHD_isValid
    processVftable --> COL_isValid
    processVftable --> addTableEntry
    TypeInfo_getName --> unDName
    getPlainTypeName --> unDName
    
    setName --> getVerifyEa
    setComment --> getVerifyEa
    COL_tryStruct --> setName
    COL_tryStruct --> setComment
    
    FindCachedSegment --> SEGMENT_struct
```

Sources: [Main.h:1-51](), [RTTI.h:1-126](), [undname.h:1-39]()

## Core Data Structures API

The RTTI analysis engine provides several key data structure classes that represent Microsoft Visual C++ RTTI metadata. Each structure includes validation and processing methods.

### Complete Object Locator API

The `_RTTICompleteObjectLocator` struct is the entry point for RTTI analysis, containing references to type information and class hierarchy data.

| Method | Purpose | Parameters |
|--------|---------|------------|
| `isValid(ea_t col)` | Validates COL structure at address | `col`: Address of potential COL |
| `tryStruct(ea_t col)` | Attempts to place COL structure in IDA | `col`: Address of COL |

### Type Information API

The `type_info` struct provides access to C++ type metadata and name demangling.

| Method | Purpose | Parameters |
|--------|---------|------------|
| `isValid(ea_t typeInfo)` | Validates type_info structure | `typeInfo`: Address of type_info |
| `isTypeName(ea_t name)` | Validates type name string | `name`: Address of type name |
| `getName(ea_t typeInfo, LPSTR buffer, int bufferSize)` | Extracts demangled type name | `typeInfo`: Address, `buffer`: Output buffer |
| `tryStruct(ea_t typeInfo)` | Places type_info structure in IDA | `typeInfo`: Address of type_info |

```mermaid
graph LR
    subgraph "RTTI_Structure_Hierarchy"
        COL["_RTTICompleteObjectLocator"]
        TypeInfo["type_info"]
        CHD["_RTTIClassHierarchyDescriptor"]
        BCD["_RTTIBaseClassDescriptor"]
        PMD["PMD"]
    end
    
    subgraph "Validation_Methods"
        COL_isValid["COL::isValid(ea_t)"]
        TypeInfo_isValid["type_info::isValid(ea_t)"]
        CHD_isValid["CHD::isValid(ea_t, INT64)"]
        BCD_isValid["BCD::isValid(ea_t, INT64)"]
    end
    
    subgraph "Processing_Methods"
        COL_tryStruct["COL::tryStruct(ea_t)"]
        TypeInfo_tryStruct["type_info::tryStruct(ea_t)"]
        CHD_tryStruct["CHD::tryStruct(ea_t, INT64)"]
        BCD_tryStruct["BCD::tryStruct(ea_t, LPSTR, INT64)"]
    end
    
    COL --> COL_isValid
    COL --> COL_tryStruct
    TypeInfo --> TypeInfo_isValid
    TypeInfo --> TypeInfo_tryStruct
    CHD --> CHD_isValid
    CHD --> CHD_tryStruct
    BCD --> BCD_isValid
    BCD --> BCD_tryStruct
    
    COL_isValid --> TypeInfo_isValid
    COL_isValid --> CHD_isValid
    CHD_isValid --> BCD_isValid
    BCD_tryStruct --> PMD
```

Sources: [RTTI.h:10-16](), [RTTI.h:54-64](), [RTTI.h:72-81](), [RTTI.h:95-105]()

## IDA Integration API

The plugin provides a comprehensive set of functions for integrating with IDA Pro's database and user interface.

### Memory Access and Validation

| Function | Purpose | Return Type |
|----------|---------|-------------|
| `getVerifyEa(ea_t ea, ea_t &rValue)` | Safely reads EA with validation | `BOOL` |
| `getVerify32<T>(ea_t eaPtr, T& rValue)` | Template for 32-bit value reading | `BOOL` |
| `hasName(ea_t ea)` | Checks if address has meaningful name | `BOOL` |
| `hasComment(ea_t ea)` | Checks if address has comment | `BOOL` |
| `hasAnteriorComment(ea_t ea)` | Checks for anterior comment | `BOOL` |

### IDA Database Modification

| Function | Purpose | Parameters |
|----------|---------|------------|
| `setName(ea_t ea, LPCSTR name)` | Sets name at address | `ea`: Address, `name`: Name string |
| `setComment(ea_t ea, LPCSTR comment, BOOL rptble)` | Sets comment | `ea`: Address, `comment`: Text, `rptble`: Repeatable flag |
| `setAnteriorComment(ea_t ea, const char *format, ...)` | Sets formatted anterior comment | `ea`: Address, `format`: Printf-style format |
| `fixDword(ea_t ea)` | Converts to DWORD data type | `ea`: Address to convert |
| `fixEa(ea_t ea)` | Converts to EA data type | `ea`: Address to convert |
| `fixFunction(ea_t eaFunc)` | Converts to function | `eaFunc`: Function start address |

### Results Management

| Function | Purpose | Parameters |
|----------|---------|------------|
| `addTableEntry(UINT32 flags, ea_t vft, int methodCount, LPCSTR format, ...)` | Adds entry to results table | `flags`: Entry flags, `vft`: VFTable address, `methodCount`: Number of methods, `format`: Description format |

Sources: [Main.h:6-18](), [Main.h:21-24](), [Main.h:27-37]()

## Name Demangling API

The plugin integrates with the Microsoft Visual C++ name demangling system to convert mangled C++ symbols to readable names.

### Primary Demangling Function

```mermaid
graph TB
    subgraph "Name_Demangling_Pipeline"
        MangledName["Mangled C++ Symbol"]
        unDName["__unDName()"]
        Flags["UNDNAME_* Flags"]
        Buffer["Output Buffer"]
        DemangledName["Demangled Name"]
    end
    
    subgraph "Flag_Constants"
        COMPLETE["UNDNAME_COMPLETE"]
        NAME_ONLY["UNDNAME_NAME_ONLY"] 
        NO_KEYWORDS["UNDNAME_NO_MS_KEYWORDS"]
        NO_RETURNS["UNDNAME_NO_FUNCTION_RETURNS"]
    end
    
    subgraph "Memory_Management"
        Allocator["_Alloc Function Pointer"]
        Free["_Free Function Pointer"]
        mallocWrap["mallocWrap()"]
    end
    
    MangledName --> unDName
    Flags --> unDName
    Buffer --> unDName
    Allocator --> unDName
    Free --> unDName
    unDName --> DemangledName
    
    COMPLETE --> Flags
    NAME_ONLY --> Flags
    NO_KEYWORDS --> Flags
    NO_RETURNS --> Flags
    
    mallocWrap --> Allocator
```

### Demangling Constants

| Constant | Value | Purpose |
|----------|-------|---------|
| `UNDNAME_COMPLETE` | 0x00000 | Enable full undecoration |
| `UNDNAME_NO_LEADING_UNDERSCORES` | 0x00001 | Remove leading underscores |
| `UNDNAME_NO_MS_KEYWORDS` | 0x00002 | Disable MS extended keywords |
| `UNDNAME_NO_FUNCTION_RETURNS` | 0x00004 | Disable return type expansion |
| `UNDNAME_NAME_ONLY` | 0x01000 | Return only the name portion |
| `UNDNAME_NO_ECSU` | 0x08000 | Suppress enum/class/struct/union |

### High-Level Demangling Wrapper

| Function | Purpose | Return Type |
|----------|---------|-------------|
| `getPlainTypeName(LPCSTR mangled, LPSTR outStr)` | Extracts plain type name from mangled symbol | `BOOL` |

Sources: [undname.h:7-29](), [undname.h:38-39](), [Main.h:9]()

## Segment Management API

The plugin maintains a cached view of executable segments for efficient processing.

### Segment Structure

The `SEGMENT` struct represents cached segment information:

```cpp
struct SEGMENT {
    ea_t start, end;        // Start and end VA of the segment
    UINT32 type;           // SEG_CODE, SEG_DATA, or both
    char name[8 + 1];      // PE header format name (8 chars max)
};
```

### Segment Type Constants

| Constant | Value | Purpose |
|----------|-------|---------|
| `_CODE_SEG` | (1 << 0) | Code segment identifier |
| `_DATA_SEG` | (1 << 1) | Data segment identifier |

### Segment Access Functions

| Function | Purpose | Return Type |
|----------|---------|-------------|
| `FindCachedSegment(ea_t addr)` | Finds segment containing address | `const SEGMENT*` |

Sources: [Main.h:39-48]()

## Processing Control API

The plugin provides high-level processing functions that coordinate RTTI analysis across multiple systems.

### RTTI Processing Functions

| Function | Purpose | Parameters |
|----------|---------|------------|
| `gatherKnownRttiData()` | Collects existing RTTI structures | None |
| `processVftable(ea_t eaTable, ea_t col, BOOL known)` | Processes single VFTable | `eaTable`: VFTable address, `col`: COL address, `known`: Previously processed flag |
| `addDefinitionsToIda()` | Adds structure definitions to IDA | None |
| `freeWorkingData()` | Releases temporary processing data | None |

### Configuration Variables

| Variable | Type | Purpose |
|----------|------|---------|
| `g_optionPlaceStructs` | `BOOL` | Controls whether structures are placed in IDA database |

Sources: [RTTI.h:120-124](), [Main.h:50]()

---

