<!-- source: DeepWiki mcp.deepwiki.com · repo horsicq/Detect-It-Easy · page 2 Core Framework · fetched 2026-11-16 -->

# Core Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [db/Binary/__MiniJavaScriptHeuristic_By_DosX.7.sg](db/Binary/__MiniJavaScriptHeuristic_By_DosX.7.sg)
- [db/Binary/_init](db/Binary/_init)
- [db/Binary/audio.1.sg](db/Binary/audio.1.sg)
- [db/Binary/formats.1.sg](db/Binary/formats.1.sg)
- [db/Binary/graphics.1.sg](db/Binary/graphics.1.sg)
- [db/NPM/_NPM.0.sg](db/NPM/_NPM.0.sg)
- [db/NPM/_init](db/NPM/_init)
- [db/PE/__GenericHeuristicAnalysis_By_DosX.7.sg](db/PE/__GenericHeuristicAnalysis_By_DosX.7.sg)
- [db/PE/_init](db/PE/_init)
- [db/PE/library_GoldSrc.3.sg](db/PE/library_GoldSrc.3.sg)
- [db/PE/tool_ImpRec.6.sg](db/PE/tool_ImpRec.6.sg)
- [db/_db_caching](db/_db_caching)
- [db/_debug](db/_debug)
- [db/_init](db/_init)
- [db/_runtime_helpers](db/_runtime_helpers)
- [db/bytecodeparsers](db/bytecodeparsers)
- [db/cab](db/cab)
- [db/chunkparsers](db/chunkparsers)
- [db/language](db/language)
- [db/read](db/read)
- [db/soundchips](db/soundchips)
- [db/zip-file](db/zip-file)
- [help/Archive.md](help/Archive.md)
- [help/Binary.md](help/Binary.md)
- [help/COM.md](help/COM.md)
- [help/ELF.md](help/ELF.md)
- [help/Global.md](help/Global.md)
- [help/LE.md](help/LE.md)
- [help/MACH.md](help/MACH.md)
- [help/MSDOS.md](help/MSDOS.md)
- [help/NE.md](help/NE.md)
- [help/PE.md](help/PE.md)
- [help/Signatures.md](help/Signatures.md)
- [help/Util.md](help/Util.md)

</details>



The Core Framework provides the fundamental architecture and runtime infrastructure that powers DiE's detection capabilities. It consists of the initialization system, binary reading utilities, character set handling, and the foundational APIs that support all file format analysis and detection rule execution.

For information about the specific detection engines that build upon this framework, see [Detection Engine](#2.1). For details about the binary analysis objects and APIs, see [Analysis Objects and APIs](#2.3). For details on the underlying binary reading utilities, see [Binary Reading System](#2.2).

## Architecture Overview

The Core Framework establishes the runtime environment for DiE's detection system through a layered architecture of utilities, extensions, and foundational objects.

**Core Framework Architecture**
```mermaid
graph TB
    subgraph "Framework Initialization [db/_init]"
        _init["includeScript('_init')"]
        meta["meta()"]
        result["result()"]
        bDetected["bDetected variable"]
    end
    
    subgraph "Binary Reading System [db/read]"
        readUtils["read utilities"]
        BitReader["BitReader Object"]
        decEncoding["decEncoding()"]
        charStat["charStat()"]
    end
    
    subgraph "String Extensions [db/read]"
        appendS["String.prototype.appendS()"]
        addIfNone["String.prototype.addIfNone()"]
        padStart["String.prototype.padStart()"]
    end
    
    subgraph "Utility Functions [help/Util.md]"
        Hex["Hex()"]
        Bin["Bin()"]
        isWithin["isWithin()"]
        outArray["outArray()"]
    end
    
    subgraph "Format-Specific Objects"
        PE_obj["PE Class"]
        ELF_obj["ELF Class"]
        MACH_obj["MACH Class"]
    end
    
    subgraph "Detection Support"
        language["language.js"]
        debug["_debug.js"]
    end
    
    _init --> meta
    meta --> result
    result --> bDetected
    
    readUtils --> BitReader
    readUtils --> decEncoding
    readUtils --> charStat
    
    language --> _init
    debug --> _init
```
Sources: [db/_init:1-15](), [db/read:1-18](), [db/language:1-7](), [db/_debug:1-4]()

## Framework Initialization System

The framework initialization system manages detection state and provides the core API for detection rule execution through the `meta()` and `result()` functions.

**Detection State Management**
```mermaid
graph LR
    subgraph "Global State Variables [db/_init]"
        bDetected["bDetected"]
        sType["sType"]  
        sName["sName"]
        sVersion["sVersion"]
        sOptions["sOptions"]
        sLang["sLang"]
        sLangVersion["sLangVersion"]
    end
    
    subgraph "Core Result Functions"
        meta["meta(sType, sName, ...)"]
        result["result()"]
        _setResult["_setResult()"]
        _setLang["_setLang()"]
    end
    
    meta --> bDetected
    meta --> sType
    meta --> sName
    
    result --> bDetected
    result --> _setResult
    result --> _setLang
    
    _setResult --> sType
    _setResult --> sName
    _setResult --> sVersion
```

The `meta()` function initializes detection parameters [db/_init:38-57](), while `result()` processes and commits the detection state to the engine [db/_init:75-107](). The framework also enforces duplicate-result thresholds to prevent log clutter [db/_init:18-26]().

For deep architectural details on bootstrapping, signature matching, caching (`_db_caching`), and result registration, see [Detection Engine](#2.1).

Sources: [db/_init:8-26](), [db/_init:38-57](), [db/_init:75-107]()

## Binary Reading System

The binary reading system provides comprehensive utilities for parsing binary data, handling legacy character encodings, and performing low-level file operations. For details, see [Binary Reading System](#2.2).

| Constant | Value | Purpose |
|----------|-------|---------|
| `_BE` | `true` | Big-Endian byte order [db/read:11]() |
| `_LE` | `false` | Little-Endian byte order [db/read:11]() |
| `CS_ALL` | `true` | charStat requires all characters [db/read:15]() |
| `TOEOF` | `-1` | Search until End of File [db/read:17]() |

The framework includes a vast collection of legacy code pages including `CP437`, `CP866`, `CP1251`, `KOI8R`, and specialized sets like `CPSpeccy` or `CPATASCII` [db/read:21-102](). Chunk parsers, byte code parsers, and `BitReader` utilities build directly upon these foundational tables [db/Binary/audio.1.sg:10-12]().

Sources: [db/read:11-102](), [db/read:114-120](), [db/Binary/audio.1.sg:10-12]()

## Analysis Objects and APIs

DiE exposes file analysis capabilities through high-level JavaScript objects that wrap internal C++ logic. For details, see [Analysis Objects and APIs](#2.3).

**Analysis Object Hierarchy**
```mermaid
graph TB
    subgraph "Base Analysis"
        Binary["Binary Class"]
    end
    
    subgraph "Format Specialized"
        PE["PE Class"]
        ELF["ELF Class"]
        MACH["MACH Class"]
        MSDOS["MSDOS Class"]
    end
    
    Binary -- "Inherited by" --> PE
    Binary -- "Inherited by" --> ELF
    Binary -- "Inherited by" --> MACH
    MSDOS -- "Inherited by" --> PE
```

- **Binary Class**: The base class for all file analysis, providing `compare()`, `findSignature()`, and basic `readByte()` methods [help/Binary.md:1-15]().
- **PE Class**: Extends Binary with Windows-specific logic like `isNET()`, `getSectionName()`, and resource parsing [help/PE.md:5-18]().
- **ELF/MACH Classes**: Provide Unix and macOS specific header and segment analysis [help/ELF.md:1-20](), [help/MACH.md:1-20]().

Sources: [help/Binary.md:1-15](), [help/PE.md:5-18](), [help/ELF.md:1-20](), [help/MACH.md:1-20]()

## Language Detection Integration

The framework includes a language detection system that manages programming language identification with conflict resolution.

| Function | Purpose |
|----------|---------|
| `_isLangPresent(sLang)` | Check if a language has already been detected [db/language:9]() |
| `_setLang(sLang, sVersion)` | Records the programming language used to create the file [db/_init:88-94]() |
| `_isLangDetected()` | Returns the count of unique languages identified [db/language:13]() |

Sources: [db/language:9-49](), [db/_init:88-94]()

## Integration Points

The Core Framework provides integration points for higher-level detection systems through standardized interfaces.

**Detection Rule Integration**
```mermaid
graph TB
    subgraph "Detection Rule (.sg file)"
        detect_func["function detect()"]
        meta_call["meta('type', 'name')"]
        X_compare["X.compare('magic')"]
        res_call["return result()"]
    end
    
    subgraph "Core Framework"
        meta_impl["meta() implementation"]
        X_proxy["X (Alias for PE/Binary)"]
        result_impl["result() implementation"]
    end
    
    detect_func --> meta_call
    meta_call --> meta_impl
    detect_func --> X_compare
    X_compare --> X_proxy
    detect_func --> res_call
    res_call --> result_impl
```
Sources: [db/Binary/audio.1.sg:9-29](), [db/Binary/graphics.1.sg:4-30](), [db/_init:38-107]()

---

