<!-- source: DeepWiki mcp.deepwiki.com · repo horsicq/Detect-It-Easy · page 3 File Format Analysis · fetched 2026-11-16 -->

# File Format Analysis

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [db/Binary/_init](db/Binary/_init)
- [db/ELF/_ELF.0.sg](db/ELF/_ELF.0.sg)
- [db/LE/_LE.0.sg](db/LE/_LE.0.sg)
- [db/LX/_LX.0.sg](db/LX/_LX.0.sg)
- [db/MACH/_MACH.0.sg](db/MACH/_MACH.0.sg)
- [db/MSDOS/_MSDOS.0.sg](db/MSDOS/_MSDOS.0.sg)
- [db/NE/_NE.0.sg](db/NE/_NE.0.sg)
- [db/NPM/_NPM.0.sg](db/NPM/_NPM.0.sg)
- [db/NPM/_init](db/NPM/_init)
- [db/PE/_PE.0.sg](db/PE/_PE.0.sg)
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



File format analysis in Detect It Easy provides specialized capabilities for analyzing different types of executable files, archives, and binary formats. This system implements format-specific analyzer classes that inherit from a common binary analysis framework, enabling deep inspection of file structures, metadata extraction, and security-oriented analysis.

For information about the underlying detection engine that orchestrates these analyzers, see [Detection Engine](#2.1). For details about the binary reading utilities that power these analyzers, see [Binary Reading System](#2.2). For comprehensive API documentation of each analyzer class, see [Analysis Objects and APIs](#2.3).

## Format Analyzer Architecture

The file format analysis system is built around a hierarchical class structure where specialized analyzers (`PE`, `ELF`, `MACH`, `MSDOS`) inherit from the core `Binary` class [help/PE.md:5-9](), [help/ELF.md:5-6](). This allows detection rules to use both generic binary methods and format-specific logic.

```mermaid
graph TB
    subgraph "Core_Analysis_Framework"
        Binary["Binary_Class"]
        MSDOS["MSDOS_Class"]
    end
    
    subgraph "Executable_Format_Analyzers"
        PE["PE_Class"]
        ELF["ELF_Class"]
        MACH["MACH_Class"]
        NE["NE_Class"]
        LX["LX_Class"]
        LE["LE_Class"]
    end
    
    Binary --> PE
    Binary --> ELF  
    Binary --> MACH
    Binary --> MSDOS
    MSDOS --> NE
    MSDOS --> LX
    MSDOS --> LE
    
    subgraph "JS_Interface_Mapping"
        J_PE["var_File_PE"]
        J_ELF["var_File_ELF"]
        J_DOS["var_File_MSDOS"]
    end
```
**Format Analyzer Inheritance and JS Interface Mapping**

In the DiE-JS framework, each format initializes its global scope by extending core binary functionalities with format-specific methods [help/PE.md:7-8](), [help/ELF.md:6]().

Sources: [help/PE.md:5-9](), [help/ELF.md:5-6]()

## Windows Portable Executable Analysis
**For details, see [PE File Analysis](#3.1)**

The `PE` class provides comprehensive analysis of Windows executables (`.exe`, `.dll`, `.sys`) [help/PE.md:1-3](). Detection rules leverage this object to identify operating system versions, specific sections like `.rossym` [db/PE/_PE.0.sg:13-16](), section properties [help/PE.md:86-98](), import tables [help/PE.md:144-155](), and linker/compiler information.

Sources: [help/PE.md:1-3](), [db/PE/_PE.0.sg:13-16]()

## Unix/Linux ELF and macOS Mach-O Analysis
**For details, see [ELF and MACH Analysis](#3.3)**

The `ELF` and `MACH` analyzers handle Unix, Linux, and macOS executable formats [help/ELF.md:1-3](), [help/MACH.md:1-3](). They allow detection scripts to query section headers [help/ELF.md:16-24](), program headers [help/ELF.md:76-81](), symbol tables, and library dependencies [help/ELF.md:189-197]().

Sources: [help/ELF.md:1-3](), [help/MACH.md:1-3]()

## Binary and Archive Analysis
**For details, see [Binary and Archive Analysis](#3.2)**

The framework includes generic analysis for files that do not follow a standard executable structure via the `Binary` class [help/Binary.md:1-3](), as well as container formats and archives. These analyzers focus on raw byte comparison [help/Binary.md:27-31](), signature searching [help/Binary.md:111-114](), and extension-based detection.

```mermaid
graph LR
    subgraph "Format_Specific_Detection"
        D_PE["PE_detect"]
        D_ELF["ELF_detect"]
        D_MACH["MACH_detect"]
        D_DOS["MSDOS_detect"]
    end

    subgraph "Logic_Implementation"
        PE_S["db_PE__PE_0_sg"]
        ELF_S["db_ELF__ELF_0_sg"]
        MACH_S["db_MACH__MACH_0_sg"]
        DOS_S["db_MSDOS__MSDOS_0_sg"]
    end

    D_PE --> PE_S
    D_ELF --> ELF_S
    D_MACH --> MACH_S
    D_DOS --> DOS_S
```
**Mapping Detection Logic to Script Files**

Each format analyzer executes primary detection scripts to identify base operating system characteristics and signatures [db/PE/_PE.0.sg:4-22](), [db/ELF/_ELF.0.sg:4-20](), [db/MSDOS/_MSDOS.0.sg:4-19]().

Sources: [help/Binary.md:1-3](), [db/PE/_PE.0.sg:4-22](), [db/ELF/_ELF.0.sg:4-20](), [db/MSDOS/_MSDOS.0.sg:4-19]()

## Legacy and Retro Platform Formats
**For details, see [Legacy and Retro Platform Formats](#3.4)**

DiE maintains specialized support for legacy formats including MS-DOS (MZ), New Executable (NE), and Linear Executable (LX/LE) [help/MSDOS.md:1-3](). The `MSDOS` object provides methods to analyze DOS stubs [help/MSDOS.md:61-78]() and Rich signatures [help/MSDOS.md:97-104]().

Sources: [help/MSDOS.md:1-3]()

---

