<!-- source: DeepWiki mcp.deepwiki.com · repo hasherezade/pe-bear · page 1 Overview · fetched 2026-11-16 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pe-bear/REbear.h](pe-bear/REbear.h)
- [pe-bear/base/MainSettings.cpp](pe-bear/base/MainSettings.cpp)
- [pe-bear/base/MainSettings.h](pe-bear/base/MainSettings.h)
- [pe-bear/base/PeHandler.cpp](pe-bear/base/PeHandler.cpp)
- [pe-bear/base/PeHandler.h](pe-bear/base/PeHandler.h)
- [pe-bear/gui/windows/MainWindow.cpp](pe-bear/gui/windows/MainWindow.cpp)
- [pe-bear/gui/windows/MainWindow.h](pe-bear/gui/windows/MainWindow.h)
- [pe-bear/gui/windows/UserConfigWindow.cpp](pe-bear/gui/windows/UserConfigWindow.cpp)
- [pe-bear/gui/windows/UserConfigWindow.h](pe-bear/gui/windows/UserConfigWindow.h)
- [pe-bear/main.cpp](pe-bear/main.cpp)

</details>



PE-bear is a tool for analyzing and modifying Portable Executable (PE) files, which are the standard executable format for Windows applications and DLLs. It provides a comprehensive graphical interface for examining PE file structures, disassembling code, detecting signatures, and manipulating file contents.

## Purpose and Scope

PE-bear helps researchers, security analysts, and developers inspect and understand the internals of PE files. It enables detailed examination of:

- PE headers and sections
- Import and export tables
- Resources and relocations
- Code through disassembly
- File modifications and patching
- Signature detection and string extraction

For details about specific features like the disassembly system, see [Disassembly System](#3.1), or for signature detection capabilities, see [Signature Detection](#3.2).

Sources: [pe-bear/REbear.h:1-36](), [pe-bear/main.cpp:21-68]()

## System Architecture

PE-bear follows a layered architecture with clear separation of concerns:

```mermaid
graph TD
    User(["User"]) --> GUI["GUI Layer"]
    GUI --> Core["Core Processing Layer"]
    Core --> Data["Data Access Layer"]
    
    subgraph "GUI Layer"
        MainWindow["MainWindow"]
        PEViewsManager["PEViewsManager"]
        DisasmView["DisasmView"]
        SectionsDiagram["SectionsDiagram"]
    end
    
    subgraph "Core Processing Layer"
        PeHandler["PeHandler"]
        PeDisasm["PeDisasm"]
        SigFinder["Signature Finder"]
        StringsCollection["StringsCollection"]
    end
    
    subgraph "Data Access Layer"
        PEFile["PEFile/bearparser"]
        FileBuffer["FileBuffer"]
        Capstone["Capstone"]
    end
    
    MainWindow --> PeHandler
    PEViewsManager --> PeHandler
    DisasmView --> PeDisasm
    SectionsDiagram --> PeHandler
    
    PeHandler --> PEFile
    PeHandler --> FileBuffer
    PeDisasm --> Capstone
    PeDisasm --> PEFile
```

1. **GUI Layer**: User interface components for visualization and interaction
2. **Core Processing Layer**: Analysis and manipulation logic
3. **Data Access Layer**: PE file parsing and raw data access

Sources: [pe-bear/gui/windows/MainWindow.cpp:1-70](), [pe-bear/gui/windows/MainWindow.h:1-40]()

## Key Components

### PeHandler

The central controller class that manages PE file operations:

```mermaid
flowchart TD
    PeHandler["PeHandler"] --> PEFile["PEFile"]
    PeHandler --> Wrappers["PE Structure Wrappers"]
    PeHandler --> Threads["Background Threads"]
    
    Wrappers --> DosHdr["DosHdrWrapper"]
    Wrappers --> FileHdr["FileHdrWrapper"]
    Wrappers --> OptHdr["OptHdrWrapper"] 
    Wrappers --> SecHdr["Section Headers"]
    Wrappers --> DirWrappers["Directory Wrappers"]
    
    Threads --> StringThread["String Extraction"]
    Threads --> HashThread["Hash Calculation"]
    Threads --> SigThread["Signature Detection"]
```

The `PeHandler` class:
- Serves as the central interface between GUI and PE data
- Provides access to all PE file structures through wrappers
- Manages file modifications and tracks modification history
- Coordinates background analysis tasks
- Controls offset navigation and display state

Sources: [pe-bear/base/PeHandler.h:49-375](), [pe-bear/base/PeHandler.cpp:18-65]()

### Core Data Flow

PE-bear processes PE files through a structured data flow:

```mermaid
flowchart TD
    PE["PE File"] --> PEFile["PEFile Parser"]
    PEFile --> PeHandler["PeHandler"]
    PeHandler --> A{"Analysis Type"}
    
    A -->|"Structure"| HeaderParsing["Header Parsing"]
    A -->|"Disassembly"| Disassembler["Disassembler"]
    A -->|"Signatures"| SigFinder["Signature Finder"]
    A -->|"Strings"| StringExtractor["String Extractor"]
    A -->|"Hashes"| HashCalculator["Hash Calculator"]
    
    HeaderParsing --> TreeModels["Tree Models"]
    Disassembler --> DisasmModel["Disasm Model"]
    SigFinder --> PackersModel["Packers Model"]
    StringExtractor --> StringsCollection["Strings Collection"]
    HashCalculator --> Checksums["Checksums"]
    
    TreeModels --> GUI["GUI Views"]
    DisasmModel --> GUI
    PackersModel --> GUI
    StringsCollection --> GUI
    Checksums --> GUI
```

Sources: [pe-bear/base/PeHandler.cpp:96-141](), [pe-bear/base/PeHandler.cpp:173-185]()

### Threading Architecture

PE-bear uses a thread management system for resource-intensive operations:

```mermaid
graph TD
    subgraph "Thread Management System"
        CTM["CollectorThreadManager"] --> CT["CollectorThread"]
        CT -->|"Specialized"| SCT["StringThreadManager"]
        CT -->|"Specialized"| HCT["HashCalcThreadManager"]
        CT -->|"Specialized"| SFT["SignFinderThread"]
    end
    
    PeHandler --> CTM
    SCT --> StringsCollection
    HCT --> Checksums["Hash Results"]
    SFT --> Signatures["Found Signatures"]
    
    PeHandler -.-|"signals"| GUI
    StringsCollection -.-|"updates"| GUI
    Checksums -.-|"updates"| GUI
    Signatures -.-|"updates"| GUI
```

This threading architecture ensures the UI remains responsive while performing CPU-intensive tasks like string extraction, hash calculation, and signature detection.

Sources: [pe-bear/base/PeHandler.cpp:112-140](), [pe-bear/base/PeHandler.cpp:1143-1151]()

### Model-View Architecture

PE-bear implements a strict Model-View pattern for clean separation of data and presentation:

```mermaid
graph TD
    subgraph "Data Models"
        PTM["PeTableModel"] --> FHM["FileHdrTreeModel"]
        PTM --> OHM["OptionalHdrTreeModel"]
        PTM --> SHM["SecHdrsTreeModel"]
        PTM --> IM["ImportsTreeModel"]
        PTM --> EM["ExportsTreeModel"]
        PTM --> RM["ResourcesTreeModel"]
        
        DM["DisasmModel"] --> PeDis["PeDisasm"]
    end
    
    subgraph "GUI Views"
        PTV["PeTreeView"] --> FHV["FileHdrView"]
        PTV --> OHV["OptionalHdrView"]
        PTV --> SHV["SectionHdrsView"]
        PTV --> IV["ImportsView"]
        PTV --> EV["ExportsView"]
        PTV --> RV["ResourcesView"]
        
        DV["DisasmTreeView"]
    end
    
    PeHandler --> "Data Models"
    "Data Models" --> "GUI Views"
    "GUI Views" --> User(["User"])
    
    PeDis --> Capstone
```

This separation allows the application to maintain consistent data representations while enabling multiple views to display the same data in different formats.

Sources: [pe-bear/gui/windows/MainWindow.cpp:233-260](), [pe-bear/base/PeHandler.h:258-281]()

## Application Features

PE-bear provides a comprehensive set of features for PE file analysis:

| Feature | Description | Relevant Components |
|---------|-------------|---------------------|
| PE Structure Viewing | Display and navigation of PE headers and sections | PeHandler, PEFile |
| Disassembly | Code disassembly using Capstone Engine | PeDisasm, DisasmView |
| Signature Detection | Identification of packers and other signatures | SigFinder, SignFinderThread |
| String Extraction | Extraction and display of strings from the binary | StringsCollection, StringThreadManager |
| Hash Calculation | Computation of file hashes (MD5, SHA1, SHA256) | HashCalcThreadManager |
| Import Management | Viewing and editing of import tables | ImportDirWrapper, ImportsTreeModel |
| Export Viewing | Analysis of exported functions | ExportDirWrapper, ExportsTreeModel |
| Resource Browsing | Navigation of embedded resources | ResourceDirWrapper, ResourcesTreeModel |
| Section Manipulation | Adding, editing, and dumping sections | SectionHdrWrapper, SectionMenu |
| Hex Editing | Raw binary editing capabilities | HexView |
| File Comparison | Comparison between multiple PE files | DiffWindow |

Sources: [pe-bear/gui/windows/MainWindow.cpp:262-301](), [pe-bear/base/PeHandler.cpp:183-205]()

## Application Startup Flow

When PE-bear starts, it follows this initialization sequence:

```mermaid
sequenceDiagram
    participant User as "User"
    participant Main as "main()"
    participant Settings as "MainSettings"
    participant MainWin as "MainWindow"
    participant PeHMgr as "PeHandlersManager"
    
    Main->>Settings: readPersistent()
    Main->>MainWin: create(settings)
    MainWin->>MainWin: setupWidgets()
    MainWin->>MainWin: setupLayout()
    MainWin->>MainWin: createActions()
    MainWin->>MainWin: createMenus()
    MainWin->>MainWin: connectSignals()
    Main->>MainWin: show()
    User->>MainWin: opens file
    MainWin->>PeHMgr: loadPE(fileName)
    PeHMgr->>MainWin: onExeHandlerAdded(PeHandler*)
```

Sources: [pe-bear/main.cpp:21-68](), [pe-bear/gui/windows/MainWindow.cpp:42-87]()

## Configuration System

PE-bear maintains user settings through a persistent storage system:

| Setting Type | Description | Storage Location |
|--------------|-------------|------------------|
| GUI Settings | Font preferences, styles, visual options | QSettings (application registry/config) |
| Analysis Settings | Auto-reload, auto-save tags | QSettings (application registry/config) |
| User Data Directory | Location for user files and signatures | Custom directory path |
| Language Settings | Interface language selection | Language files in application directory |

Sources: [pe-bear/base/MainSettings.h:98-423](), [pe-bear/base/MainSettings.cpp:100-130](), [pe-bear/gui/windows/UserConfigWindow.cpp:22-81]()

For more detailed information about specific components and features, refer to the corresponding pages in this documentation.

---

