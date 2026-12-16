<!-- source: DeepWiki mcp.deepwiki.com · repo hasherezade/pe-bear · page 3 PE File Analysis · fetched 2026-11-16 -->

# PE File Analysis

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pe-bear/base/PeHandler.cpp](pe-bear/base/PeHandler.cpp)
- [pe-bear/base/PeHandler.h](pe-bear/base/PeHandler.h)
- [pe-bear/gui/DetailsTab.cpp](pe-bear/gui/DetailsTab.cpp)
- [pe-bear/gui/GeneralPanel.cpp](pe-bear/gui/GeneralPanel.cpp)

</details>



This document describes how PE-Bear analyzes Portable Executable (PE) files, including the parsing, structure analysis, and metadata extraction processes. For information about the disassembly system specifically, see [Disassembly System](#3.1).

## Overview of PE File Analysis

PE-Bear provides comprehensive analysis of PE files by parsing their structure, extracting metadata, identifying signatures, calculating hashes, and providing a visual representation of the file contents. The analysis process is primarily managed by the `PeHandler` class, which serves as the central controller coordinating between the UI and the underlying PE file data.

```mermaid
flowchart TD
    subgraph "PE File Analysis Process"
        direction TB
        PE["PE File"] --> |"Load"| Parser["PE Parser"]
        Parser --> |"Create"| PeHandler["PeHandler"]
        PeHandler --> |"Initialize"| StructWrappers["PE Structure Wrappers"]
        PeHandler --> |"Launch"| BackgroundTasks["Background Analysis Tasks"]
        
        BackgroundTasks --> |"Calculate"| Hashes["File Hashes"]
        BackgroundTasks --> |"Extract"| Strings["Strings"]
        BackgroundTasks --> |"Detect"| Signatures["Signatures/Packers"]
        
        PeHandler --> |"Provides data to"| UI["User Interface"]
        
        StructWrappers --> |"Access"| Headers["PE Headers"]
        StructWrappers --> |"Access"| Sections["Sections"]
        StructWrappers --> |"Access"| Directories["Data Directories"]
    end
```

Sources: [base/PeHandler.cpp:18-61](), [base/PeHandler.h:49-375]()

## Core Analysis Components

The PE file analysis is performed through a system of wrapper classes that provide structured access to different parts of the PE file. The `PeHandler` class initializes and manages these wrappers.

### PE Structure Wrappers

PE-Bear uses a set of wrapper classes to provide structured access to different parts of the PE file:

```mermaid
classDiagram
    class PeHandler {
        +PEFile* m_PE
        +FileBuffer* m_fileBuffer
        +DosHdrWrapper dosHdrWrapper
        +RichHdrWrapper richHdrWrapper
        +FileHdrWrapper fileHdrWrapper
        +OptHdrWrapper optHdrWrapper
        +DataDirWrapper dataDirWrapper
        +ImportDirWrapper importDirWrapper
        +ExportDirWrapper exportDirWrapper
        +ResourceDirWrapper resourcesDirWrapper
        +hasDirectory(pe::dir_entry dirNum)
        +findPackerSign(offset_t startAddr, Executable::addr_type)
        +getCurrentHash(SupportedHashes::hash_type)
    }
    
    PeHandler -- DosHdrWrapper
    PeHandler -- RichHdrWrapper
    PeHandler -- FileHdrWrapper
    PeHandler -- OptHdrWrapper
    PeHandler -- DataDirWrapper
    
    PeHandler -- ImportDirWrapper
    PeHandler -- ExportDirWrapper
    PeHandler -- TlsDirWrapper
    PeHandler -- RelocDirWrapper
    PeHandler -- SecurityDirWrapper
    PeHandler -- ResourceDirWrapper
    PeHandler -- ClrDirWrapper
    
    class PEFile {
        +wrap()
        +wrapDataDirs()
        +getContent()
        +rvaToRaw(offset_t rva)
    }
    
    PeHandler --> PEFile : uses
```

Sources: [base/PeHandler.h:258-281](), [base/PeHandler.cpp:18-46]()

### Data Directory Management

PE-Bear associates wrapper classes with specific data directories in the PE file. This is done in the `associateWrappers` method:

```mermaid
flowchart TD
    subgraph "Data Directory Association"
        PeHandler["PeHandler"] --> |"associates"| DataDirWrappers["dataDirWrappers array"]
        
        DataDirWrappers -->|"DIR_EXPORT"| ExportDirWrapper["exportDirWrapper"]
        DataDirWrappers -->|"DIR_IMPORT"| ImportDirWrapper["importDirWrapper"]
        DataDirWrappers -->|"DIR_TLS"| TlsDirWrapper["tlsDirWrapper"]
        DataDirWrappers -->|"DIR_BASERELOC"| RelocDirWrapper["relocDirWrapper"]
        DataDirWrappers -->|"DIR_SECURITY"| SecurityDirWrapper["securityDirWrapper"]
        DataDirWrappers -->|"DIR_RESOURCE"| ResourcesDirWrapper["resourcesDirWrapper"]
        DataDirWrappers -->|"DIR_COM_DESCRIPTOR"| ClrDirWrapper["clrDirWrapper"]
        DataDirWrappers -->|"other directories"| OtherWrappers["Other Wrappers"]
    end
```

Sources: [base/PeHandler.cpp:63-84]()

## Background Analysis Tasks

PE-Bear performs several background analysis tasks when a PE file is loaded:

1. **Hash Calculation**: Various hashes (MD5, SHA1, SHA256, etc.) are calculated for the file
2. **String Extraction**: Strings are extracted from the file
3. **Signature Detection**: Signatures for packers and other tools are detected

These tasks are managed by thread managers which run the calculations without blocking the UI:

```mermaid
flowchart TD
    subgraph "Background Analysis Tasks"
        PeHandler["PeHandler"] --> |"creates"| HashCalcThreads["Hash Calculation Threads"]
        PeHandler --> |"creates"| StringThreadMgr["String Extraction Thread"]
        PeHandler --> |"sets"| SignFinder["Signature Finder"]
        
        StringThreadMgr --> |"extracts"| Strings["StringsCollection"]
        HashCalcThreads --> |"calculate"| Hashes["File Hashes"]
        SignFinder --> |"detects"| Packers["Packer Signatures"]
        
        Strings --> |"notifies"| PeHandler
        Hashes --> |"notify"| PeHandler
        Packers --> |"notify"| PeHandler
        
        PeHandler --> |"signals"| UI["User Interface"]
    end
```

Sources: [base/PeHandler.cpp:56-60](), [base/PeHandler.cpp:124-147](), [base/PeHandler.cpp:1144-1151]()

## PE File Structure Analysis

PE-Bear analyzes the PE file structure by parsing the file and creating wrapper objects for each part of the structure. The parsing is done by the bearparser library, which is a dependency of PE-Bear.

### Headers Analysis

PE-Bear provides detailed analysis of all PE headers:

1. **DOS Header**: Contains the DOS MZ signature and a pointer to the PE header
2. **Rich Header**: Optional header added by Microsoft tools, contains build information
3. **File Header**: Contains basic information about the file
4. **Optional Header**: Contains more detailed information, including the data directory

These headers are displayed in the UI using tree models that are populated from the corresponding wrapper objects:

```mermaid
flowchart TD
    subgraph "Headers Analysis"
        PeHandler["PeHandler"] --> |"provides"| DosHdrWrapper["dosHdrWrapper"]
        PeHandler --> |"provides"| RichHdrWrapper["richHdrWrapper"]
        PeHandler --> |"provides"| FileHdrWrapper["fileHdrWrapper"]
        PeHandler --> |"provides"| OptHdrWrapper["optHdrWrapper"]
        
        DosHdrWrapper --> |"used by"| DosHdrModel["DosHdrTableModel"]
        RichHdrWrapper --> |"used by"| RichHdrModel["RichHdrTreeModel"]
        FileHdrWrapper --> |"used by"| FileHdrModel["FileHdrTreeModel"]
        OptHdrWrapper --> |"used by"| OptHdrModel["OptionalHdrTreeModel"]
        
        DosHdrModel --> |"displayed in"| DosHdrTree["dosHdrTree"]
        RichHdrModel --> |"displayed in"| RichHdrTree["richHdrTree"]
        FileHdrModel --> |"displayed in"| FileHdrTree["fileHdrTree"]
        OptHdrModel --> |"displayed in"| OptHdrTree["optionalHdrTree"]
    end
```

Sources: [gui/DetailsTab.cpp:9-88](), [gui/DetailsTab.cpp:104-121]()

### Section Analysis

PE-Bear analyzes section headers and provides both a tabular and graphical representation of sections:

```mermaid
flowchart TD
    subgraph "Section Analysis"
        PeHandler["PeHandler"] --> |"provides"| SectionHdrs["Section Headers"]
        
        SectionHdrs --> |"used by"| SecHdrsModel["SecHdrsTreeModel"]
        SectionHdrs --> |"used by"| SecDiagramModel["SecDiagramModel"]
        
        SecHdrsModel --> |"displayed in"| SecHdrTreeView["secHdrTreeView"]
        SecDiagramModel --> |"displayed in"| SecRawDiagram["secRawDiagram"]
        SecDiagramModel --> |"displayed in"| SecVirtualDiagram["secVirtualDiagram"]
    end
```

Sources: [gui/DetailsTab.cpp:69-72](), [gui/DetailsTab.cpp:129-148]()

## Directory Analysis

PE-Bear analyzes all data directories in the PE file, including imports, exports, resources, relocations, etc. Each directory is managed by a specialized wrapper and displayed in a dedicated tab in the UI:

```mermaid
flowchart TD
    subgraph "Directory Analysis"
        PeHandler["PeHandler"] --> |"provides"| DataDirWrappers["Data Directory Wrappers"]
        
        DataDirWrappers --> |"DIR_IMPORT"| ImportDirWrapper["importDirWrapper"]
        DataDirWrappers --> |"DIR_EXPORT"| ExportDirWrapper["exportDirWrapper"]
        DataDirWrappers --> |"DIR_RESOURCE"| ResourceDirWrapper["resourcesDirWrapper"]
        DataDirWrappers --> |"Other Directories"| OtherDirWrappers["Other Dir Wrappers"]
        
        ImportDirWrapper --> |"used by"| ImportsModel["ImportsTreeModel"]
        ExportDirWrapper --> |"used by"| ExportsModel["ExportsTreeModel"]
        ResourceDirWrapper --> |"used by"| ResourcesModel["ResourcesTreeModel"]
        
        ImportsModel --> |"displayed in"| ImportSplitter["DIR_IMPORT Splitter"]
        ExportsModel --> |"displayed in"| ExportSplitter["DIR_EXPORT Splitter"]
        ResourcesModel --> |"displayed in"| ResourceSplitter["DIR_RESOURCE Splitter"]
    end
```

Sources: [gui/DetailsTab.cpp:149-196](), [base/PeHandler.cpp:86-94]()

## Signature Detection

PE-Bear includes signature detection functionality to identify packers, protectors, and other tools used on PE files. This is implemented in the `findPackerSign` method:

```mermaid
flowchart TD
    subgraph "Signature Detection"
        PeHandler["PeHandler"] --> |"sets"| SignFinder["signFinder Node"]
        PeHandler --> |"calls"| FindPackerSign["findPackerSign()"]
        
        FindPackerSign --> |"uses"| SignFinder
        SignFinder --> |"analyzes"| Content["PE File Content"]
        
        FindPackerSign --> |"populates"| PackerAtOffset["packerAtOffset vector"]
        PackerAtOffset --> |"contains"| FoundPacker["FoundPacker structures"]
        
        FoundPacker --> |"has"| Offset["offset"]
        FoundPacker --> |"has"| Size["size"]
        FoundPacker --> |"has"| PackerName["packerName"]
        FoundPacker --> |"has"| PackerBytes["packerBytes"]
        
        FindPackerSign --> |"emits"| FoundSignatures["foundSignatures signal"]
        FoundSignatures --> |"updates"| PackersModel["PackersTableModel"]
        PackersModel --> |"displayed in"| PackersTree["packersTree"]
    end
```

Sources: [base/PeHandler.cpp:154-183](), [base/PeHandler.h:23-47](), [gui/GeneralPanel.cpp:195-226]()

The signature detection process uses pattern matching to identify known signatures in the PE file. When a signature is found, it's added to the `packerAtOffset` vector and displayed in the UI.

## String Extraction

PE-Bear extracts strings from the PE file to help with analysis. This is done by the `StringThreadManager` which runs in the background:

```mermaid
flowchart TD
    subgraph "String Extraction"
        PeHandler["PeHandler"] --> |"creates"| StringThreadMgr["stringThreadMgr"]
        StringThreadMgr --> |"runs"| RunStringsExtraction["runStringsExtraction()"]
        
        RunStringsExtraction --> |"extracts"| Strings["Strings from PE file"]
        Strings --> |"collected in"| StringsCollection["StringsCollection"]
        
        StringsCollection --> |"passed to"| OnStringsReady["onStringsReady()"]
        OnStringsReady --> |"populates"| StringsMap["stringsMap"]
        
        StringsMap --> |"displayed in"| StringsBrowseWindow["stringsBrowseWindow"]
    end
```

Sources: [base/PeHandler.cpp:124-141](), [gui/DetailsTab.cpp:77-80](), [gui/DetailsTab.cpp:200]()

## Hash Calculation

PE-Bear calculates several hashes for the PE file to help with identification and verification:

```mermaid
flowchart TD
    subgraph "Hash Calculation"
        PeHandler["PeHandler"] --> |"runs"| RunHashesCalculation["runHashesCalculation()"]
        
        RunHashesCalculation --> |"creates"| HashCalcMgrs["hashCalcMgrs array"]
        HashCalcMgrs --> |"calculate"| Hashes["Different hash types"]
        
        Hashes --> |"includes"| MD5["MD5"]
        Hashes --> |"includes"| SHA1["SHA1"]
        Hashes --> |"includes"| SHA256["SHA256"]
        Hashes --> |"includes"| Checksum["Checksum"]
        Hashes --> |"includes"| RichHdrHash["Rich Header Hash"]
        Hashes --> |"includes"| ImpHash["Import Hash"]
        
        Hashes --> |"passed to"| OnHashReady["onHashReady()"]
        OnHashReady --> |"updates"| HashArray["hash array"]
        OnHashReady --> |"emits"| HashChanged["hashChanged signal"]
        
        HashChanged --> |"updates"| GeneralInfoModel["GeneralInfoModel"]
        GeneralInfoModel --> |"displayed in"| GeneralInfo["generalInfo view"]
    end
```

Sources: [base/PeHandler.cpp:1144-1151](), [base/PeHandler.cpp:96-110](), [gui/GeneralPanel.cpp:101-120]()

## PE File Modification Detection

PE-Bear includes functionality to detect when the PE file has been modified, which is used to trigger reanalysis:

```mermaid
flowchart TD
    subgraph "Modification Detection"
        PeHandler["PeHandler"] --> |"calls"| SetBlockModified["setBlockModified()"]
        
        SetBlockModified --> |"calls"| UpdatePeOnModified["updatePeOnModified()"]
        UpdatePeOnModified --> |"checks"| IsBaseHdrModif["isBaseHdrModif()"]
        UpdatePeOnModified --> |"checks"| IsSectionsHeadersModified["isSectionsHeadersModified()"]
        
        IsBaseHdrModif --> |"determines"| BaseHdrModified["baseHdrModified flag"]
        IsSectionsHeadersModified --> |"determines"| SecHdrModified["isSecHdrModified flag"]
        
        UpdatePeOnModified --> |"calls"| RewrapDataDirs["_rewrapDataDirs()"]
        
        SecHdrModified --> |"emits"| SecHeadersModified["secHeadersModified signal"]
        SetBlockModified --> |"emits"| Modified["modified signal"]
        
        Modified --> |"triggers"| ReanalysisProcesses["Reanalysis Processes"]
        Modified --> |"updates"| UI["User Interface"]
    end
```

Sources: [base/PeHandler.cpp:1054-1139](), [base/PeHandler.cpp:1096-1124]()

## Summary

The PE file analysis system in PE-Bear provides comprehensive analysis of PE files through:

1. A structured system of wrapper classes for accessing PE file components
2. Background analysis tasks for heavy computations like hash calculation and string extraction
3. Signature detection for identifying packers and other tools
4. User interface components that display the analysis results in a hierarchical and visual manner

This system allows for both static analysis of PE file structures and interactive modification of file contents, making PE-Bear a powerful tool for PE file analysis and manipulation.

Sources: [base/PeHandler.cpp](), [base/PeHandler.h](), [gui/DetailsTab.cpp](), [gui/GeneralPanel.cpp]()

---

