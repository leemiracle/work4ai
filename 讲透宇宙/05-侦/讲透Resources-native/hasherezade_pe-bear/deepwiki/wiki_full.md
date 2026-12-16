# Page: Overview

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

# Page: Key Features

# Key Features

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pe-bear/base/threads/SignFinderThread.cpp](pe-bear/base/threads/SignFinderThread.cpp)
- [pe-bear/base/threads/SignFinderThread.h](pe-bear/base/threads/SignFinderThread.h)
- [pe-bear/gui/DarkStyle.h](pe-bear/gui/DarkStyle.h)
- [pe-bear/gui/DetailsTab.cpp](pe-bear/gui/DetailsTab.cpp)
- [pe-bear/gui/GeneralPanel.cpp](pe-bear/gui/GeneralPanel.cpp)
- [pe-bear/gui/windows/MainWindow.cpp](pe-bear/gui/windows/MainWindow.cpp)
- [pe-bear/gui/windows/MainWindow.h](pe-bear/gui/windows/MainWindow.h)
- [pe-bear/gui/windows/PatternSearchWindow.cpp](pe-bear/gui/windows/PatternSearchWindow.cpp)
- [pe-bear/gui/windows/PatternSearchWindow.h](pe-bear/gui/windows/PatternSearchWindow.h)

</details>



This document outlines the key features of PE-bear, a comprehensive tool for analyzing and modifying Portable Executable (PE) files. PE-bear provides analysts, security researchers, and developers with powerful capabilities for examining PE file structures in detail.

## File Analysis Capabilities

PE-bear offers robust file analysis features that enable users to thoroughly examine PE files:

```mermaid
flowchart TD
    subgraph "PE-bear Analysis Features"
        FileLoading["File Loading"] --> HeaderAnalysis["Header Analysis"]
        FileLoading --> SectionAnalysis["Section Analysis"]
        FileLoading --> DirectoryAnalysis["Directory Analysis"]
        FileLoading --> SignatureScanning["Signature Scanning"]
        FileLoading --> ChecksumCalculation["Checksum Calculation"]
        FileLoading --> StringExtraction["String Extraction"]
        
        HeaderAnalysis --> DOSHeader["DOS Header"]
        HeaderAnalysis --> RichHeader["Rich Header"]
        HeaderAnalysis --> FileHeader["File Header"]
        HeaderAnalysis --> OptionalHeader["Optional Header"]
        
        SectionAnalysis --> SectionHeaders["Section Headers"]
        SectionAnalysis --> SectionContent["Section Content"]
        SectionAnalysis --> SectionMapping["Section Mapping"]
        
        DirectoryAnalysis --> ImportDir["Import Directory"]
        DirectoryAnalysis --> ExportDir["Export Directory"]
        DirectoryAnalysis --> ResourceDir["Resource Directory"]
        DirectoryAnalysis --> RelocationDir["Relocation Directory"]
        DirectoryAnalysis --> DebugDir["Debug Directory"]
        DirectoryAnalysis --> TLSDir["TLS Directory"]
        DirectoryAnalysis --> SecurityDir["Security Directory"]
        DirectoryAnalysis --> LoadConfigDir["Load Config Directory"]
        DirectoryAnalysis --> CLRDir[".NET Header"]
    end
```

Sources: [pe-bear/gui/DetailsTab.cpp:9-47](), [pe-bear/gui/DetailsTab.cpp:198-207]()

### Rich Header Analysis

PE-bear supports analysis of the Rich Header, a hidden Microsoft-specific header that contains build information:

- Display of Rich Header signature and checksum
- Detailed view of compid entries and their meaning
- Rich Header hash calculation for file identification

Sources: [pe-bear/gui/DetailsTab.cpp:14](), [pe-bear/gui/DetailsTab.cpp:109-110](), [pe-bear/gui/GeneralPanel.cpp:107-113]()

### Section Analysis

The tool provides comprehensive visualization and analysis of PE file sections:

- Tab-based view of all section headers with detailed attributes
- Interactive section diagrams showing both raw and virtual layouts
- Support for section manipulation (adding, modifying attributes)

```mermaid
flowchart TD
    subgraph "Section Visualization System"
        SHT["Section Headers Table"] --> SHM["SecHdrsModel"]
        SHM --> SectionView["Section Header View"]
        
        SHM --> SDM["SecDiagramModel"]
        SDM --> RawDiagram["Raw Layout Diagram"]
        SDM --> VirtualDiagram["Virtual Layout Diagram"]
        
        SectionView --> ModifySection["Modify Section"]
        SectionView --> AddSection["Add Section"]
        SectionView --> NavigateToOffset["Navigate to Offset"]
    end
```

Sources: [pe-bear/gui/DetailsTab.cpp:18](), [pe-bear/gui/DetailsTab.cpp:70-73](), [pe-bear/gui/DetailsTab.cpp:126-147]()

### Import and Export Analysis

PE-bear offers detailed views of import and export tables:

- Hierarchical view of imported libraries and functions
- Export directory analysis with function RVAs and names
- Support for adding or modifying imports
- Import hash (imphash) calculation for malware analysis

Sources: [pe-bear/gui/DetailsTab.cpp:21-24](), [pe-bear/gui/DetailsTab.cpp:150-156](), [pe-bear/gui/GeneralPanel.cpp:114-120]()

## Disassembly System

PE-bear includes a powerful disassembly system powered by the Capstone Engine:

- Disassembly of code sections with syntax highlighting
- Navigation through disassembled code
- Export of disassembly to text files

Sources: [pe-bear/gui/DetailsTab.cpp:19](), [pe-bear/gui/DetailsTab.cpp:102](), [pe-bear/gui/windows/MainWindow.cpp:672-713]()

## Pattern Search Capabilities

The tool provides advanced capabilities for searching byte patterns within PE files:

```mermaid
flowchart TD
    subgraph "Pattern Search System"
        PSW["PatternSearchWindow"] --> InputPattern["User Inputs Pattern"]
        InputPattern --> SignThread["SignFinderThread"]
        SignThread --> ProcessFile["Process File Content"]
        ProcessFile --> FoundMatches["Found Matches?"]
        FoundMatches -->|"Yes"| HighlightMatch["Highlight Match"]
        FoundMatches -->|"No"| NotifyUser["Notify User"]
        HighlightMatch --> SearchNext["Search Next?"]
        SearchNext -->|"Yes"| SignThread
        SearchNext -->|"No"| End["End Search"]
    end
```

Key features of the pattern search system:

- Support for hexadecimal patterns with wildcards
- Real-time progress tracking during search
- Direct navigation to found patterns in the file
- Integration with signature detection system

Sources: [pe-bear/gui/windows/PatternSearchWindow.cpp:3-124](), [pe-bear/base/threads/SignFinderThread.h:28-82]()

## File Modification Capabilities

PE-bear allows for comprehensive modification of PE files:

### Section Management

- Adding new sections with custom attributes
- Modifying existing section attributes
- Copying virtual section layout to raw layout

Sources: [pe-bear/gui/DetailsTab.cpp:230-233](), [pe-bear/gui/DetailsTab.cpp:236-248]()

### Import Manipulation

- Adding new import libraries
- Adding functions to existing libraries
- Auto-adding multiple imports via a wizard

```mermaid
flowchart TD
    subgraph "Import Modification System"
        ImportTab["Imports Tab"] --> AddLib["Add Library"]
        ImportTab --> AddFunc["Add Function"]
        ImportTab --> ImportWizard["Import Wizard"]
        
        AddLib --> UpdateImportTable["Update Import Table"]
        AddFunc --> UpdateImportTable
        ImportWizard --> AutoAddImports["Auto Add Imports"]
        AutoAddImports --> UpdateImportTable
        
        UpdateImportTable --> RefreshView["Refresh View"]
    end
```

Sources: [pe-bear/gui/DetailsTab.cpp:306-351](), [pe-bear/gui/DetailsTab.cpp:432-442]()

### File Resizing

- Resize PE file size with automatic checks for safe boundaries
- Adjust image size to fit sections
- Unit-based resizing (file alignment units)

Sources: [pe-bear/gui/DetailsTab.cpp:252-297](), [pe-bear/gui/GeneralPanel.cpp:125-189]()

## File Comparison Tool

PE-bear includes a file comparison feature for analyzing differences between PE files:

- Side-by-side comparison of PE files
- Highlighting of differences
- Structural comparison of PE components

Sources: [pe-bear/gui/windows/MainWindow.cpp:344-345](), [pe-bear/gui/windows/MainWindow.h:74-78]()

## Hash and Checksum Features

The tool calculates various hashes and checksums for verification and analysis:

- MD5, SHA1, SHA256 file hashes
- PE checksum validation and recalculation
- Import hash (imphash) for malware family identification
- Rich header hash

These cryptographic identifiers help with:
- Malware identification and classification
- File integrity verification
- Identifying compiler information

Sources: [pe-bear/gui/GeneralPanel.cpp:101-119]()

## String Extraction and Analysis

PE-bear extracts and analyzes strings contained within PE files:

- Automatic string extraction from all sections
- String searching and filtering
- Export of strings to text files

Sources: [pe-bear/gui/windows/MainWindow.cpp:716-744](), [pe-bear/gui/DetailsTab.cpp:200]()

## Signature Detection

PE-bear includes signature detection for identifying packers and other known patterns:

- Built-in signature database
- Support for loading custom signatures
- Automatic signature scanning of loaded files

Sources: [pe-bear/gui/windows/MainWindow.cpp:79-86](), [pe-bear/gui/GeneralPanel.cpp:212-245]()

## Anomaly Detection

The tool automatically detects unusual or potentially malicious PE structures:

- Warnings about atypical PE file structures
- Detection of truncated files
- Identification of suspicious section characteristics

Sources: [pe-bear/gui/windows/MainWindow.cpp:1053-1067](), [pe-bear/gui/GeneralPanel.cpp:87-92]()

## User Interface Features

PE-bear provides a flexible and customizable user interface:

### Tab-Based Interface

- Organized view of PE components through tabs
- Dynamic tab creation based on present PE structures
- Context-sensitive information display

### Theme and Font Customization

- Multiple UI style options including dark mode
- Customizable fonts for different views (hex, disassembly, general)
- Zoom in/out functionality for improved readability

```mermaid
flowchart TD
    subgraph "UI Customization System"
        GS["GuiSettings"] --> FontSettings["Font Settings"]
        GS --> StyleSettings["Style Settings"]
        GS --> ViewSettings["View Settings"]
        
        FontSettings --> HexFont["Hex View Font"]
        FontSettings --> DisasmFont["Disassembly Font"]
        FontSettings --> GlobalFont["Global Font"]
        FontSettings --> ZoomControl["Zoom Control"]
        
        StyleSettings --> DarkStyle["Dark Style"]
        StyleSettings --> LightStyle["Light Style"]
        StyleSettings --> CustomStyles["Custom Styles"]
        
        ViewSettings --> HexViewSettings["Hex View Settings"]
        ViewSettings --> DisasmViewSettings["Disasm View Settings"]
    end
```

Sources: [pe-bear/gui/windows/MainWindow.cpp:856-894](), [pe-bear/gui/windows/MainWindow.cpp:397-410](), [pe-bear/gui/DarkStyle.h:10-361]()

### Persistent Settings

- Saving and restoring of window state and geometry
- User preferences for file handling
- Auto-save functionality for comments and tags

Sources: [pe-bear/gui/windows/MainWindow.cpp:209-231](), [pe-bear/gui/windows/MainWindow.cpp:953-970]()

## Session Management

PE-bear offers features for managing multiple PE files in a single session:

- Multi-file loading with duplicate detection
- Batch processing capabilities for multiple files
- File change monitoring with auto-reload options

The tool can also extract and export data from all loaded files simultaneously:
- Dump sections from all loaded PEs
- Export disassembly from all loaded PEs
- Export strings from all loaded PEs

Sources: [pe-bear/gui/windows/MainWindow.cpp:506-527](), [pe-bear/gui/windows/MainWindow.cpp:640-744]()

## Integration Features

PE-bear can be integrated with the Windows operating system:

- Windows Explorer context menu integration
- Command-line file loading
- File drag-and-drop support

Sources: [pe-bear/gui/windows/MainWindow.cpp:556-588](), [pe-bear/gui/windows/MainWindow.cpp:529-554]()

---

# Page: Architecture

# Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pe-bear/CMakeLists.txt](pe-bear/CMakeLists.txt)
- [pe-bear/REbear.h](pe-bear/REbear.h)
- [pe-bear/base/PeHandler.cpp](pe-bear/base/PeHandler.cpp)
- [pe-bear/base/PeHandler.h](pe-bear/base/PeHandler.h)
- [pe-bear/gui/GeneralPanel.h](pe-bear/gui/GeneralPanel.h)
- [pe-bear/gui/windows/MainWindow.cpp](pe-bear/gui/windows/MainWindow.cpp)
- [pe-bear/gui/windows/MainWindow.h](pe-bear/gui/windows/MainWindow.h)

</details>



This page provides a detailed overview of PE-bear's architecture, explaining the layered design approach and key components that enable PE file analysis. For information about specific components like the disassembly system or signature detection, see the corresponding sections in [PE File Analysis](#3).

## High-Level Architecture Overview

PE-bear implements a layered architecture that separates concerns between user interface, processing logic, and data access. This separation provides modularity and maintainability while allowing the application to handle complex PE file analysis tasks.

```mermaid
graph TD
    User(["User"]) --> GUI["GUI Layer"]
    GUI --> Core["Core Processing Layer"]
    Core --> Data["Data Access Layer"]
    
    subgraph "GUI Layer"
        MainWindow["MainWindow"]
        DetailsTab["DetailsTab"]
        PEViewsManager["PEViewsManager"]
        DisasmView["DisasmView"]
        SectionsDiagram["SectionsDiagram"]
        StringsBrowseWindow["StringsBrowseWindow"]
        DiffWindow["DiffWindow"]
        PatternSearchWindow["PatternSearchWindow"]
    end
    
    subgraph "Core Processing Layer"
        PeHandler["PeHandler"]
        PeDisasm["PeDisasm"]
        SigFinder["Signature Finder"]
        StringsCollection["StringsCollection"]
        CollectorThreads["CollectorThreads"]
    end
    
    subgraph "Data Access Layer"
        PEFile["PEFile/bearparser"]
        FileBuffer["FileBuffer"]
        Capstone["Capstone"]
    end
    
    MainWindow --> PeHandler
    DetailsTab --> PeHandler
    PEViewsManager --> PeHandler
    DisasmView --> PeDisasm
    SectionsDiagram --> PeHandler
    PatternSearchWindow --> SigFinder
    StringsBrowseWindow --> StringsCollection
    
    PeHandler --> PEFile
    PeHandler --> FileBuffer
    PeDisasm --> Capstone
    PeDisasm --> PEFile
    CollectorThreads --> PEFile
    SigFinder --> FileBuffer
    StringsCollection --> FileBuffer
```

Sources:
- [pe-bear/base/PeHandler.h:49-375]()
- [pe-bear/gui/windows/MainWindow.h:33-233]()
- [pe-bear/REbear.h:1-36]()

## Key Component Relationships

The architecture revolves around a central controller component (`PeHandler`) that coordinates between the user interface and the underlying PE file data. This design follows the Model-View-Controller pattern, with additional layers of abstraction.

```mermaid
classDiagram
    class PeHandler {
        +PEFile* m_PE
        +FileBuffer* m_fileBuffer
        +resize()
        +setByte()
        +addSection()
        +findPackerSign()
        +setDisplayed()
        +runHashesCalculation()
        +runStringsExtraction()
    }
    
    class PEFile {
        +getContent()
        +resize()
        +getSectionsCount()
        +getEntryPoint()
        +wrapDataDirs()
    }
    
    class MainWindow {
        +PeHandler* m_PeHndl
        +loadPE()
        +openPE()
        +closePE()
        +reload()
    }
    
    class CollectorThreadManager {
        +recreateThread()
        +deleteThread()
    }
    
    PeHandler --> PEFile : manages
    PeHandler --> FileBuffer : accesses
    PeHandler --> CollectorThreadManager : controls
    MainWindow --> PeHandler : uses
```

Sources:
- [pe-bear/base/PeHandler.h:153-250]()
- [pe-bear/base/PeHandler.cpp:18-63]()
- [pe-bear/gui/windows/MainWindow.cpp:42-87]()

## Core Controller Component

The `PeHandler` class serves as the central controller in the PE-bear architecture. It manages a PE file and provides an interface for UI components to interact with the PE file data.

```mermaid
graph TD
    subgraph "PeHandler"
        direction LR
        PeCtrl["Controller"]
        PEWrappers["PE Structure Wrappers"]
        ModHandler["ModificationHandler"]
        ThreadMgr["Thread Managers"]
    end
    
    PeCtrl --> PEFile["PEFile"]
    PeCtrl --> PEWrappers
    PeCtrl --> ModHandler
    PeCtrl --> ThreadMgr
    
    PEWrappers --> DosHdr["DosHdrWrapper"]
    PEWrappers --> FileHdr["FileHdrWrapper"]
    PEWrappers --> OptHdr["OptHdrWrapper"]
    PEWrappers --> SecHdrs["SectionHdrWrapper"]
    PEWrappers --> ImpDir["ImportDirWrapper"]
    PEWrappers --> ExpDir["ExportDirWrapper"]
    PEWrappers --> ResDir["ResourceDirWrapper"]
    
    ThreadMgr --> StrThrd["StringThreadManager"]
    ThreadMgr --> HashThrd["HashCalcThreadManager"]
    
    GUI["GUI Components"] ---> PeCtrl
    PeCtrl ---> GUI
```

Key responsibilities of `PeHandler` include:

1. **PE Structure Management**: Maintains wrappers for all PE structures (headers, sections, directories)
2. **Content Manipulation**: Provides methods to modify PE file content
3. **Background Processing**: Manages threads for hash calculation and string extraction
4. **Navigation**: Controls display and navigation within the PE file
5. **Signature Detection**: Finds packers and other signatures in the PE

Sources:
- [pe-bear/base/PeHandler.h:49-375]()
- [pe-bear/base/PeHandler.cpp:18-63]()
- [pe-bear/base/PeHandler.cpp:153-295]()

## Threading Model

PE-bear implements a robust threading model to perform resource-intensive operations without blocking the user interface. This is particularly important for operations like hash calculation, string extraction, and signature searching, which could otherwise cause the UI to freeze.

```mermaid
graph TD
    subgraph "Thread Management System"
        CTM["CollectorThreadManager"] --> CT["CollectorThread"]
        CT -->|"Specialized"| SCT["StringThreadManager"]
        CT -->|"Specialized"| HCT["HashCalcThreadManager"]
        CT -->|"Specialized"| SFT["SignFinderThread"]
    end
    
    PeHandler --> CTM
    SCT --> StringsCollection["StringsCollection"]
    HCT --> HashResults["Hash Results"]
    SFT --> Signatures["Found Signatures"]
    
    PeHandler -.->|"signals"| GUI["GUI"]
    StringsCollection -.->|"updates"| GUI
    HashResults -.->|"updates"| GUI
    Signatures -.->|"updates"| GUI
```

The thread management system includes:

- **CollectorThreadManager**: Base class managing thread lifecycle
- **StringThreadManager**: Extracts strings from the PE file
- **HashCalcThreadManager**: Calculates file hashes (MD5, SHA1, SHA256)
- **SignFinderThread**: Searches for known signatures

Communication between threads and the UI occurs through Qt's signal/slot mechanism, ensuring thread safety and proper UI updates.

Sources:
- [pe-bear/base/PeHandler.cpp:112-163]()
- [pe-bear/base/PeHandler.cpp:1142-1151]()
- [pe-bear/base/threads/CollectorThread.h]()

## Data Flow Architecture

The following diagram illustrates how data flows through PE-bear, from loading a PE file to displaying analysis results in the UI:

```mermaid
flowchart TD
    PE["PE File"] --> FileBuffer["FileBuffer"]
    FileBuffer --> PEFile["PEFile Parser"]
    PEFile --> PeHandler["PeHandler"]
    PeHandler --> Analysis{"Analysis Type"}
    
    Analysis -->|"Structure"| HeaderParsing["Header Parsing"]
    Analysis -->|"Disassembly"| Disassembler["Disassembler"]
    Analysis -->|"Signatures"| SigFinder["Signature Finder"]
    Analysis -->|"Strings"| StringExtractor["String Extractor"]
    Analysis -->|"Hashes"| HashCalculator["Hash Calculator"]
    
    HeaderParsing --> TreeModels["Tree Models"]
    Disassembler --> DisasmModel["Disassm Model"]
    SigFinder --> PackersModel["Packers Model"]
    StringExtractor --> StringsMap["Strings Collection"]
    HashCalculator --> Checksums["Checksums"]
    
    TreeModels --> Views["GUI Views"]
    DisasmModel --> Views
    PackersModel --> Views
    StringsMap --> Views
    Checksums --> Views
```

This data flow architecture enables:

1. **Separation of concerns**: Each analysis type has dedicated components
2. **Parallel processing**: Multiple analyses can run simultaneously
3. **Responsive UI**: Processing-intensive tasks run in background threads
4. **Model-View separation**: Data models are separate from their visual representations

Sources:
- [pe-bear/base/PeHandler.cpp:124-141]()
- [pe-bear/base/PeHandler.cpp:1142-1151]()
- [pe-bear/gui/windows/MainWindow.cpp:89-123]()

## Model-View Architecture

PE-bear implements the Model-View pattern extensively to separate data handling from presentation. Each aspect of a PE file has corresponding model and view components:

```mermaid
graph TD
    subgraph "Models"
        PTM["PeTableModel"] --> FHM["FileHdrTreeModel"]
        PTM --> OHM["OptionalHdrTreeModel"]
        PTM --> SHM["SecHdrsTreeModel"]
        PTM --> IM["ImportsTreeModel"]
        PTM --> EM["ExportsTreeModel"]
        PTM --> RM["ResourcesTreeModel"]
        PTM --> ITM["InfoTableModel"]
        PTM --> PM["PackersTableModel"]
        
        DM["DisasmModel"] --> PeDis["PeDisasm"]
    end
    
    subgraph "Views"
        PTV["PeTreeView"] --> FHV["FileHdrView"]
        PTV --> OHV["OptionalHdrView"]
        PTV --> SHV["SectionHdrsView"]
        PTV --> IV["ImportsView"]
        PTV --> EV["ExportsView"]
        PTV --> RV["ResourcesView"]
        PTV --> GV["GeneralView"]
        PTV --> PV["PackersView"]
        
        DV["DisasmTreeView"]
    end
    
    PeHandler --> Models
    Models --> Views
    Views --> User(["User"])
    
    PeDis --> CDisasm["CDisasm"]
    CDisasm --> Capstone
```

This model-view separation provides several advantages:

1. **Modularity**: Models can be updated independently of views
2. **Reusability**: Same model can be used by different views
3. **Maintainability**: Changes to data representation don't affect UI
4. **Testability**: Models can be tested independently of UI

Sources:
- [pe-bear/gui/pe_models]()
- [pe-bear/gui_base/PeTableModel.h]()
- [pe-bear/gui/GeneralPanel.h:12-35]()

## Build System and Dependencies

PE-bear has a flexible build system that supports multiple Qt versions and platforms. The application relies on several external libraries and components:

```mermaid
graph LR
    subgraph "PE-bear Application"
        Main["PE-bear Main"]
    end
    
    subgraph "Core Libraries"
        bearparser["bearparser"]
        sig_finder["sig_finder"]
        disasm["disasm lib"]
        capstone["capstone"]
    end
    
    subgraph "UI Framework"
        Qt["Qt Framework"]
        Qt --> Qt4["Qt4"]
        Qt --> Qt5["Qt5"]
        Qt --> Qt6["Qt6"]
    end
    
    subgraph "Build System"
        CMake["CMake"]
        AppVeyor["AppVeyor CI/CD"]
    end
    
    Main --> bearparser
    Main --> sig_finder
    Main --> disasm
    Main --> Qt
    disasm --> capstone
    disasm --> bearparser
    AppVeyor --> CMake
```

Key dependencies include:

| Dependency | Purpose | Integration |
|------------|---------|-------------|
| bearparser | PE file parsing | Core PE file analysis |
| sig_finder | Signature detection | Finding packers and malware signatures |
| disasm/capstone | Disassembly engine | Code analysis and display |
| Qt (4/5/6) | GUI framework | User interface and cross-platform support |
| CMake | Build system | Handles cross-platform compilation |

The build system is designed to accommodate multiple Qt versions (4, 5, and 6) and supports Windows, macOS, and Linux platforms.

Sources:
- [pe-bear/CMakeLists.txt:1-359]()
- [pe-bear/REbear.h:1-36]()

---

# Page: Core Components

# Core Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CMakeLists.txt](CMakeLists.txt)
- [disasm/CMakeLists.txt](disasm/CMakeLists.txt)
- [pe-bear/REbear.h](pe-bear/REbear.h)
- [pe-bear/base/PeHandler.cpp](pe-bear/base/PeHandler.cpp)
- [pe-bear/base/PeHandler.h](pe-bear/base/PeHandler.h)

</details>



PE-bear's core components comprise the essential building blocks that handle Portable Executable (PE) file parsing, analysis, and manipulation. This page focuses on the foundational classes that form PE-bear's backend architecture, particularly the central controller and its relationship with the PE file representation. For information about the GUI components, see [User Interface](#4).

## Core Architecture Overview

The core of PE-bear follows a layered architecture with a central controller that mediates between the user interface and the underlying PE file data.

```mermaid
graph TD
    subgraph "Core Control"
        PH["PeHandler"]
    end
    
    subgraph "PE Structure Access"
        PEF["PEFile"]
        FB["FileBuffer"]
        PEF -->|"reads from"| FB
    end
    
    subgraph "PE Structure Wrappers"
        HW["Header Wrappers"]
        DW["Directory Wrappers"]
    end
    
    PH -->|"controls"| PEF
    PH -->|"references"| HW
    PH -->|"references"| DW
    PH -->|"manages"| MOD["ModificationHandler"]
    PH -->|"uses"| THREAD["Collector Threads"]
    
    UI["GUI Layer"] -->|"uses"| PH
    THREAD -->|"background processing"| PEF
```

Sources: [pe-bear/base/PeHandler.h:49-375](), [pe-bear/base/PeHandler.cpp:18-33]()

## PeHandler - The Central Controller

The `PeHandler` class serves as the central controller in PE-bear's architecture, managing all interactions with PE files and coordinating between the UI and the underlying data.

### Key Responsibilities

- Providing access to the PE file structure through wrappers
- Managing modifications to the PE file
- Coordinating background operations like hashing and string extraction
- Handling user interactions (selection, hovering, navigation)
- Enabling operations like section addition, imports manipulation, etc.

```mermaid
classDiagram
    class PeHandler {
        -PEFile* m_PE
        -FileBuffer* m_fileBuffer
        -ModificationHandler modifHndl
        -DosHdrWrapper& dosHdrWrapper
        -FileHdrWrapper& fileHdrWrapper
        -OptHdrWrapper& optHdrWrapper
        -DataDirWrapper& dataDirWrapper
        -ResourcesAlbum& resourcesAlbum
        -ExportDirWrapper& exportDirWrapper
        -ImportDirWrapper& importDirWrapper
        +setPeFile(PEFile*)
        +resize(bufsize_t)
        +setDisplayed(bool, offset_t, bufsize_t)
        +addSection(QString, bufsize_t, bufsize_t)
        +moveDataDirEntry(pe::dir_entry, offset_t)
        +findPackerSign(offset_t, Executable::addr_type)
    }
```

Sources: [pe-bear/base/PeHandler.h:49-57](), [pe-bear/base/PeHandler.h:257-281](), [pe-bear/base/PeHandler.cpp:18-61]()

## PE File Representation

PE-bear uses the `bearparser` library for PE file parsing and representation. The core classes are:

- **PEFile**: Main class representing a parsed PE file, providing access to all its structures
- **FileBuffer**: Manages the raw file data and provides methods for reading and writing

The `PeHandler` class maintains references to both these objects as its primary data sources.

```mermaid
graph LR
    PH["PeHandler"] -->|"owns"| PEF["PEFile"]
    PH -->|"owns"| FB["FileBuffer"]
    PEF -->|"uses"| FB
    FB -->|"reads/writes"| DISK["PE File on Disk"]
```

Sources: [pe-bear/base/PeHandler.h:360-361](), [pe-bear/base/PeHandler.cpp:18-20]()

## Structure Wrappers

PE-bear uses a comprehensive set of wrapper classes to provide structured access to various parts of a PE file. These wrappers encapsulate the raw PE structures and provide methods for accessing and modifying them.

### Header Wrappers

| Wrapper | Description | PE Structure |
|---------|-------------|-------------|
| DosHdrWrapper | DOS header | IMAGE_DOS_HEADER |
| RichHdrWrapper | Rich header | Custom undocumented Microsoft structure |
| FileHdrWrapper | File header | IMAGE_FILE_HEADER |
| OptHdrWrapper | Optional header | IMAGE_OPTIONAL_HEADER32/64 |
| DataDirWrapper | Data directory array | IMAGE_DATA_DIRECTORY[] |

### Directory Wrappers

| Wrapper | Description | PE Structure |
|---------|-------------|-------------|
| ExportDirWrapper | Export directory | IMAGE_EXPORT_DIRECTORY |
| ImportDirWrapper | Import directory | IMAGE_IMPORT_DESCRIPTOR[] |
| ResourceDirWrapper | Resource directory | IMAGE_RESOURCE_DIRECTORY |
| RelocDirWrapper | Base relocation directory | IMAGE_BASE_RELOCATION[] |
| TlsDirWrapper | TLS directory | IMAGE_TLS_DIRECTORY32/64 |
| SecurityDirWrapper | Security directory | WIN_CERTIFICATE |
| DebugDirWrapper | Debug directory | IMAGE_DEBUG_DIRECTORY |
| And others for remaining PE directories | | |

These wrappers are referenced by the `PeHandler` class and initialized from the `PEFile` object:

```mermaid
classDiagram
    class PeHandler {
        -PEFile* m_PE
        -DosHdrWrapper& dosHdrWrapper
        -FileHdrWrapper& fileHdrWrapper
        -OptHdrWrapper& optHdrWrapper
        -DataDirWrapper& dataDirWrapper
        -ExportDirWrapper& exportDirWrapper
        -ImportDirWrapper& importDirWrapper
        -TlsDirWrapper& tlsDirWrapper
        -RelocDirWrapper& relocDirWrapper
        -SecurityDirWrapper& securityDirWrapper
        -ResourceDirWrapper& resourcesDirWrapper
    }
    
    PeHandler --> "1" DosHdrWrapper
    PeHandler --> "1" FileHdrWrapper
    PeHandler --> "1" OptHdrWrapper
    PeHandler --> "1" DataDirWrapper
    PeHandler --> "1" ExportDirWrapper
    PeHandler --> "1" ImportDirWrapper
    PeHandler --> "1" ResourceDirWrapper
```

Sources: [pe-bear/base/PeHandler.h:257-281](), [pe-bear/base/PeHandler.cpp:63-84]()

## Modification System

PE-bear allows modification of PE files through a system that tracks changes and enables undo operations:

- **ModificationHandler**: Tracks modifications and enables undo operations
- **Backup/restore mechanisms**: Allow reverting changes

The modification system works in conjunction with the wrapper objects to ensure that changes to the PE file maintain its structural integrity.

```mermaid
sequenceDiagram
    participant UI as "GUI"
    participant PH as "PeHandler"
    participant MOD as "ModificationHandler"
    participant PEF as "PEFile"
    
    UI->>PH: Request modification
    PH->>MOD: backupModification(offset, size)
    MOD->>PEF: Create backup of region
    PH->>PEF: Perform modification
    PH->>PH: updatePeOnModified()
    PH->>UI: emit modified()
    
    Note over UI,PEF: Later if undo needed
    
    UI->>PH: Request undo
    PH->>MOD: undoLastOperation()
    MOD->>PEF: Restore from backup
    PH->>UI: emit modified()
```

Sources: [pe-bear/base/PeHandler.h:211-217](), [pe-bear/base/PeHandler.cpp:1034-1047](), [pe-bear/base/PeHandler.cpp:1153-1169]()

## Background Processing

PE-bear performs resource-intensive operations in background threads to maintain UI responsiveness:

- **CollectorThreadManager**: Base class for thread management
- **StringThreadManager**: Manages string extraction
- **HashCalcThreadManager**: Manages hash calculation

```mermaid
graph TD
    PH["PeHandler"] -->|"creates"| CTM["CollectorThreadManager"]
    CTM -->|"specialized as"| STM["StringThreadManager"]
    CTM -->|"specialized as"| HTM["HashCalcThreadManager"]
    
    STM -->|"processes"| PEF["PEFile"]
    HTM -->|"processes"| PEF
    
    STM -->|"results"| SC["StringsCollection"]
    HTM -->|"results"| HASH["Hash Values"]
    
    PH -->|"receives"| SC
    PH -->|"receives"| HASH
```

Sources: [pe-bear/base/PeHandler.h:367-372](), [pe-bear/base/PeHandler.cpp:124-130](), [pe-bear/base/PeHandler.cpp:1142-1151]()

## Core Integration

The core components of PE-bear are integrated through a dependency structure that ensures proper initialization and access. The `PeHandler` class serves as the integration point, connecting all the components.

```mermaid
graph TD
    subgraph "Application"
        MAIN["Main Application"]
    end
    
    subgraph "Core Layer"
        PH["PeHandler"]
        PD["PeDisasm"]
    end
    
    subgraph "Libraries"
        BP["bearparser"]
        SF["sig_finder"]
        DI["disasm"]
        CS["capstone"]
    end
    
    MAIN -->|"creates"| PH
    MAIN -->|"creates"| PD
    PH -->|"uses"| BP
    PD -->|"uses"| DI
    PD -->|"uses"| BP
    DI -->|"uses"| CS
    PH -->|"uses"| SF
```

Sources: [CMakeLists.txt:1-95](), [disasm/CMakeLists.txt:1-79]()

## Summary

The core components of PE-bear provide a well-structured foundation for PE file analysis and manipulation. The `PeHandler` class serves as the central controller, coordinating between the UI and the underlying PE file representation through the `PEFile` and various wrapper classes. This architecture ensures proper separation of concerns and enables complex operations like modification tracking, background processing, and comprehensive PE structure access.

---

# Page: Threading Model

# Threading Model

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pe-bear/base/CollectorThread.cpp](pe-bear/base/CollectorThread.cpp)
- [pe-bear/base/CollectorThread.h](pe-bear/base/CollectorThread.h)
- [pe-bear/base/PeHandler.cpp](pe-bear/base/PeHandler.cpp)
- [pe-bear/base/PeHandler.h](pe-bear/base/PeHandler.h)
- [pe-bear/base/Releasable.h](pe-bear/base/Releasable.h)

</details>



PE-bear implements a robust threading model to handle resource-intensive operations without freezing the user interface. This page documents the thread architecture, types of background processing threads, their lifecycle management, and how they communicate with the main application.

## 1. Core Thread Architecture

PE-bear uses a two-tier threading architecture consisting of thread workers and thread managers. This design pattern allows for asynchronous processing of potentially time-consuming operations such as hash calculation, string extraction, and signature finding while maintaining UI responsiveness.

```mermaid
classDiagram
    class QThread {
        +start()
        +stop()
        +wait()
        +isFinished()
    }
    
    class CollectorThread {
        -PEFile* m_PE
        -QMutex myMutex
        -bool stopRequested
        +isByteArrInit()
        +stop()
    }
    
    class CollectorThreadManager {
        -CollectorThread* myThread
        -bool isQueued
        -QMutex myMutex
        +recreateThread()
        +stopThread()
        +deleteThread()
        #setupThread()
        #runThread()
    }
    
    class CalcThread {
        -hash_type hashType
        -offset_t checksumOff
        +run()
        +makeImpHash()
        +makeRichHdrHash()
    }
    
    class StringExtThread {
        -StringsCollection* mapToFill
        -size_t minStrLen
        +run()
        +extractStrings()
    }
    
    class SignFinderThread {
        -offset_t startOffset
        +QList~FoundPacker~ packerAtOffset
        +run()
        +findInBuffer()
        +findPackerSign()
    }
    
    QThread <|-- CollectorThread
    CollectorThread <|-- CalcThread
    CollectorThread <|-- StringExtThread
    CollectorThread <|-- SignFinderThread
    CollectorThreadManager o-- CollectorThread
```

Sources: [pe-bear/base/CollectorThread.h:1-110](), [pe-bear/base/CollectorThread.h:111-226]()

### 1.1 Base Thread Classes

PE-bear implements a hierarchy of thread classes:

- `CollectorThread`: The base class for all worker threads, extending Qt's `QThread`. It contains common functionality such as:
  - A reference to the PE file being analyzed
  - Thread control mechanisms (stop flag)
  - A mutex for thread synchronization

- `CollectorThreadManager`: Manages the lifecycle of collector threads:
  - Creates and destroys thread instances
  - Handles thread queueing when a new thread is requested while another is running
  - Handles thread connections and signals

Sources: [pe-bear/base/CollectorThread.h:9-29](), [pe-bear/base/CollectorThread.h:32-110]()

## 2. Thread Types and Purpose

PE-bear implements three main types of collector threads, each designed for a specific processing task:

| Thread Type | Purpose | Results |
|-------------|---------|---------|
| `CalcThread` | Calculates various hashes of PE files | MD5, SHA1, SHA256, checksum, RichHeader hash, and import hash |
| `StringExtThread` | Extracts ASCII and wide character strings from PE files | Collection of strings with their offsets |
| `SignFinderThread` | Searches for known signatures (packers, etc.) in PE files | Collection of identified signatures |

### 2.1 Hash Calculation Threads

Hash calculation is managed through multiple `CalcThread` instances, each computing a different type of hash:

```mermaid
sequenceDiagram
    participant PeHandler
    participant HashCalcThreadManager
    participant CalcThread
    participant PEFile
    
    PeHandler->>PeHandler: "runHashesCalculation()"
    loop For each hash type
        PeHandler->>HashCalcThreadManager: "recreateThread()"
        HashCalcThreadManager->>HashCalcThreadManager: "setupThread()"
        HashCalcThreadManager->>CalcThread: "create"
        HashCalcThreadManager->>CalcThread: "start()"
        CalcThread->>CalcThread: "run()"
        CalcThread->>PEFile: "getContent()"
        CalcThread->>CalcThread: "calculate hash"
        CalcThread-->>PeHandler: "gotHash(hash, type)"
        PeHandler->>PeHandler: "onHashReady(hash, type)"
        PeHandler-->>UI: "hashChanged()"
    end
```

The `PeHandler` class manages an array of `HashCalcThreadManager` instances, one for each supported hash type. When hash calculation is triggered (either automatically in the constructor or when a file modification occurs), it recreates and runs each thread.

Sources: [pe-bear/base/PeHandler.cpp:1144-1151](), [pe-bear/base/CollectorThread.h:113-144](), [pe-bear/base/CollectorThread.cpp:81-124]()

### 2.2 String Extraction Thread

String extraction is managed through a single `StringThreadManager` that creates and manages a `StringExtThread`:

```mermaid
sequenceDiagram
    participant PeHandler
    participant StringThreadManager
    participant StringExtThread
    participant StringsCollection
    
    PeHandler->>PeHandler: "runStringsExtraction()"
    PeHandler->>StringThreadManager: "recreateThread()"
    StringThreadManager->>StringExtThread: "create"
    StringThreadManager->>StringExtThread: "start()"
    StringExtThread->>StringExtThread: "run()"
    StringExtThread->>StringExtThread: "extractStrings()"
    StringExtThread-->>UI: "loadingStrings(progress)"
    StringExtThread->>StringsCollection: "insert(offset, string, isWide)"
    StringExtThread-->>PeHandler: "gotStrings(collection)"
    PeHandler->>PeHandler: "onStringsReady(collection)"
    PeHandler->>StringsCollection: "fill(collection)"
    PeHandler-->>UI: "stringsUpdated()"
```

The string extraction thread periodically reports progress through signals, allowing the UI to display a progress indicator to the user. The final result is a `StringsCollection` object containing all extracted strings.

Sources: [pe-bear/base/PeHandler.cpp:124-141](), [pe-bear/base/CollectorThread.h:147-174](), [pe-bear/base/CollectorThread.cpp:127-182]()

### 2.3 Signature Finding Thread

For signature (packer) detection, PE-bear uses the `SignFinderThread`:

```mermaid
sequenceDiagram
    participant PeHandler
    participant SignFinderThread
    participant SignFinder
    
    PeHandler->>PeHandler: "findPackerSign()"
    PeHandler->>PeHandler: "setPackerSignFinder()"
    PeHandler->>SignFinderThread: "create"
    PeHandler->>SignFinderThread: "start()"
    SignFinderThread->>SignFinderThread: "run()"
    SignFinderThread->>SignFinderThread: "findInBuffer()"
    SignFinderThread->>SignFinder: "getMatching()"
    SignFinderThread->>SignFinderThread: "addFoundPackers()"
    SignFinderThread-->>PeHandler: "gotMatches(this)"
    PeHandler-->>UI: "foundSignatures(count)"
```

The signature finding thread searches through the PE file for byte patterns that match known packers or other signatures. Found matches are stored in a list and reported back to the `PeHandler`.

Sources: [pe-bear/base/PeHandler.cpp:143-183](), [pe-bear/base/CollectorThread.h:192-225](), [pe-bear/base/CollectorThread.cpp:185-253]()

## 3. Thread Lifecycle Management

PE-bear implements careful thread lifecycle management to ensure resources are properly allocated and released.

```mermaid
stateDiagram-v2
    [*] --> "Not Running"
    "Not Running" --> "Running": "recreateThread()"
    "Running" --> "Stopping": "stopThread()"
    "Stopping" --> "Finished": "isFinished() == true"
    "Finished" --> "Not Running": "resetOnFinished()"
    "Not Running" --> [*]: "deleteThread()"
    
    state "Running" {
        [*] --> "Processing": "run()"
        "Processing" --> "Completing": "stopRequested == false"
        "Processing" --> "Aborting": "stopRequested == true"
        "Completing" --> [*]: "emit results"
        "Aborting" --> [*]: "no results emitted"
    }
```

Key points in thread lifecycle management:

1. Thread Creation: Threads are created through the `recreateThread()` method of their respective managers.
2. Thread Execution: Threads execute their `run()` method in a separate thread context.
3. Thread Monitoring: The `stopRequested` flag allows for graceful cancellation of thread execution.
4. Thread Cleanup: The `resetOnFinished()` slot is connected to the thread's `finished()` signal to perform cleanup.
5. Resource Management: Proper memory management ensures resources are released, particularly for `StringsCollection` which uses reference counting through the `Releasable` class.

Sources: [pe-bear/base/CollectorThread.h:32-110](), [pe-bear/base/PeHandler.cpp:112-122](), [pe-bear/base/Releasable.h:1-19]()

## 4. Thread Synchronization

PE-bear uses several synchronization mechanisms to ensure thread safety:

### 4.1 Mutex Usage

Each thread and thread manager has its own mutex for protecting critical sections:

1. `CollectorThread::myMutex`: Protects the thread's internal state
2. `CollectorThreadManager::myMutex`: Protects thread management operations
3. `PeHandler::m_UpdateMutex`: Protects PE file update operations
4. `PeHandler::m_hashMutex[]`: Array of mutexes for thread-safe access to hash results

Thread-specific mutexes are locked at the beginning of the `run()` method to ensure thread safety throughout execution.

```mermaid
flowchart TB
    subgraph "Thread Safety"
        direction LR
        subgraph "Hash Calculation"
            CalcThread("CalcThread")
            HashMutex("m_hashMutex[type]")
            HashResults("hash[type]")
            
            CalcThread -->|"locks"| HashMutex
            HashMutex -->|"protects"| HashResults
        end
        
        subgraph "PE Updates"
            UpdateMutex("m_UpdateMutex")
            PEFile("PEFile")
            
            UpdateMethod("updatePeOnModified()")
            UpdateMethod -->|"locks"| UpdateMutex
            UpdateMutex -->|"protects"| PEFile
        end
        
        subgraph "Thread Execution"
            ThreadMutex("myMutex")
            ThreadState("Thread State")
            
            RunMethod("run()")
            RunMethod -->|"locks"| ThreadMutex
            ThreadMutex -->|"protects"| ThreadState
        end
    end
```

Sources: [pe-bear/base/PeHandler.cpp:96-110](), [pe-bear/base/CollectorThread.cpp:81-86](), [pe-bear/base/CollectorThread.cpp:167-169]()

### 4.2 Reference Counting

The `Releasable` base class provides reference counting for objects shared between threads:

```mermaid
sequenceDiagram
    participant StringExtThread
    participant StringsCollection
    participant PeHandler
    
    StringExtThread->>StringsCollection: "create()"
    StringExtThread->>StringExtThread: "extractStrings()"
    StringExtThread->>StringsCollection: "insert(offset, string, isWide)"
    StringExtThread-->>PeHandler: "gotStrings(collection)"
    PeHandler->>StringsCollection: "incRefCntr()"
    PeHandler->>PeHandler: "fill(collection)"
    PeHandler->>StringsCollection: "release()"
```

The `StringsCollection` object is created by the `StringExtThread` and passed to the `PeHandler`. To ensure it's not deleted prematurely, reference counting is used:

1. The reference counter is incremented before passing to `PeHandler`
2. The `PeHandler` copies the data and then releases the reference
3. When the reference count reaches zero, the object is deleted

Sources: [pe-bear/base/PeHandler.cpp:132-141](), [pe-bear/base/Releasable.h:1-19]()

## 5. Integration with Main Application

PE-bear integrates the threading model with the main application through Qt's signal-slot mechanism.

### 5.1 Thread-to-GUI Communication

Threads communicate their progress and results to the GUI through signals:

1. `CalcThread::gotHash(QString hash, int type)`: Reports a calculated hash value
2. `StringExtThread::loadingStrings(int progress)`: Reports string extraction progress
3. `StringExtThread::gotStrings(StringsCollection* mapToFill)`: Reports extracted strings
4. `SignFinderThread::gotMatches(SignFinderThread* matched)`: Reports found signatures

These signals are connected to slots in the `PeHandler` class, which then emits its own signals to update the GUI.

### 5.2 Thread Initiation

Threads are initiated in response to various application events:

1. In the `PeHandler` constructor, initial hash calculation and string extraction are started
2. When a file is modified, hash calculation and string extraction are triggered again
3. Signature finding is initiated when explicitly requested

```mermaid
flowchart TB
    subgraph "PeHandler Thread Initialization"
        Constructor["PeHandler() Constructor"] -->|"initial processing"| InitialHashes["runHashesCalculation()"]
        Constructor -->|"initial processing"| InitialStrings["runStringsExtraction()"]
        
        ModifiedSignal["modified() Signal"] -->|"triggers reprocessing"| ReprocessHashes["runHashesCalculation()"]
        ModifiedSignal -->|"triggers reprocessing"| ReprocessStrings["runStringsExtraction()"]
        
        PackerRequest["setPackerSignFinder()"] -->|"explicit request"| SignatureFinding["findPackerSign()"]
    end
    
    subgraph "Thread Managers"
        InitialHashes --> HashManager["hashCalcMgrs[type]->recreateThread()"]
        ReprocessHashes --> HashManager
        
        InitialStrings --> StringManager["stringThreadMgr->recreateThread()"]
        ReprocessStrings --> StringManager
        
        SignatureFinding --> SignFinder["signFinder->getMatching()"]
    end
```

Sources: [pe-bear/base/PeHandler.cpp:18-61](), [pe-bear/base/PeHandler.cpp:124-130](), [pe-bear/base/PeHandler.cpp:1144-1151]()

## 6. Thread Cleanup and Resource Management

PE-bear ensures proper cleanup of thread resources in several ways:

1. The `PeHandler::deleteThreads()` method which is called in the destructor
2. Thread managers' lifecycle management through `deleteThread()`
3. Reference counting for shared objects via the `Releasable` class

This multi-layered approach prevents memory leaks and ensures graceful shutdown of background processing.

Sources: [pe-bear/base/PeHandler.cpp:112-122](), [pe-bear/base/CollectorThread.h:41-64](), [pe-bear/base/Releasable.h:7-16]()

---

# Page: PE File Analysis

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

# Page: Disassembly System

# Disassembly System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [disasm/Disasm.cpp](disasm/Disasm.cpp)
- [disasm/Disasm.h](disasm/Disasm.h)
- [disasm/PeDisasm.cpp](disasm/PeDisasm.cpp)
- [disasm/PeDisasm.h](disasm/PeDisasm.h)
- [disasm/cdis/CDisasm.cpp](disasm/cdis/CDisasm.cpp)
- [disasm/cdis/CDisasm.h](disasm/cdis/CDisasm.h)
- [pe-bear/DisasmView.cpp](pe-bear/DisasmView.cpp)
- [pe-bear/DisasmView.h](pe-bear/DisasmView.h)

</details>



The Disassembly System in PE-bear provides functionality for transforming binary executable code into human-readable assembly instructions. It serves as the core component enabling users to analyze the behavior and structure of code within Portable Executable (PE) files. This system supports multiple architectures including Intel x86/x64 and ARM, with various bit modes (16, 32, and 64-bit).

For information about Signature Detection mechanisms, see [Signature Detection](#3.2). For String Extraction functionality, see [String Extraction](#3.3).

## Architecture Overview

The Disassembly System follows a layered architecture with clear separation between core disassembly logic, PE-specific handling, and UI presentation.

```mermaid
classDiagram
    class "Disasm" {
        <<abstract>>
        +init()
        +fillTable()
        +clearTable()
        +getChunkSize()
        +getMnemType()
    }
    
    class "CDisasm" {
        -handle: csh
        -m_insn: cs_insn*
        -m_table: vector~cs_insn~
        -m_details: vector~cs_detail~
        +init_capstone()
        +disasmNext()
    }
    
    class "PeDisasm" {
        -m_PE: PEFile*
        -offsetTable: vector~offset_t~
        +init()
        +fillTable()
        +getRvaAt()
        +getTargetRVA()
    }
    
    class "DisasmModel" {
        -myDisasm: PeDisasm
        -startOff: uint32_t
        +data()
        +headerData()
        +getTargetRVA()
    }
    
    class "DisasmTreeView" {
        -myModel: DisasmModel*
        -vScrollbar: DisasmScrollBar
        +setModel()
        +markBranching()
        +followBranching()
    }
    
    Disasm <|-- CDisasm
    CDisasm <|-- PeDisasm
    DisasmModel o-- PeDisasm
    DisasmTreeView o-- DisasmModel
```

Sources: [disasm/Disasm.h](), [disasm/cdis/CDisasm.h](), [disasm/PeDisasm.h](), [pe-bear/DisasmView.h]()

## Disassembly Engine

PE-bear's disassembly functionality is built on top of the Capstone disassembly engine, which provides a powerful and flexible framework for disassembling machine code for various architectures.

### Disassembly Process Flow

```mermaid
flowchart TD
    A["Binary Code"] --> B["CDisasm"]
    B --> C["Init Capstone Engine"]
    C --> D["Disassemble Instructions"]
    D --> E["Process Instruction Details"]
    E --> F["Build Instruction Table"]
    F --> G["PeDisasm"]
    G --> H["Convert Addresses"]
    H --> I["Process PE-Specific Features"]
    I --> J["Disassembly Model"]
    J --> K["Disassembly View"]
```

Sources: [disasm/cdis/CDisasm.cpp:61-80](), [disasm/cdis/CDisasm.cpp:100-125](), [disasm/PeDisasm.cpp:15-47]()

### Core Classes and Responsibilities

1. **Disasm** (Abstract Base Class)
   - Defines the interface for disassembly operations
   - Provides utility functions for address calculations and instruction type detection
   - Maintains basic state for disassembly process

2. **CDisasm** (Capstone Implementation)
   - Implements the Disasm interface using Capstone engine
   - Handles architecture-specific disassembly (Intel, ARM)
   - Extracts detailed information about instructions (operands, memory references, etc.)

3. **PeDisasm** (PE-Specific Disassembly)
   - Extends CDisasm for PE file specifics
   - Handles conversion between raw offsets, RVAs, and VAs
   - Provides PE-specific features like string extraction and target resolution

4. **DisasmModel** (Data Model)
   - Acts as a bridge between disassembly logic and UI presentation
   - Formats disassembly data for display
   - Handles user interactions (selection, follows, etc.)

5. **DisasmTreeView** (UI Component)
   - Displays disassembled code in a table view
   - Handles user input and navigation
   - Provides visual indicators for branches, calls, etc.

Sources: [disasm/Disasm.h](), [disasm/cdis/CDisasm.h](), [disasm/PeDisasm.h](), [pe-bear/DisasmView.h]()

## Capstone Integration

The disassembly system uses Capstone as its core disassembly engine, providing support for multiple architectures.

### Initialization and Configuration

```cpp
bool CDisasm::init_capstone(Executable::exe_arch arch, Executable::exe_bits bitMode)
{
    cs_err err;
    if (arch == Executable::ARCH_INTEL) {
        err = cs_open(CS_ARCH_X86, toCSmode(bitMode), &handle);
    } else if (arch == Executable::ARCH_ARM && bitMode == Executable::BITS_64) {
        err = cs_open(CS_ARCH_ARM64, CS_MODE_LITTLE_ENDIAN, &handle);
    } else if (arch == Executable::ARCH_ARM && bitMode == Executable::BITS_32) {
        err = cs_open(CS_ARCH_ARM, CS_MODE_LITTLE_ENDIAN, &handle);
    } else {
        return false;
    }
    
    if (err) return false;
    
    cs_option(handle, CS_OPT_DETAIL, CS_OPT_ON);
    cs_option(handle, CS_OPT_SKIPDATA, CS_OPT_ON);
    m_insn = cs_malloc(handle);
    return m_insn != NULL;
}
```

Sources: [disasm/cdis/CDisasm.cpp:29-59]()

### Disassembly Process

The disassembly process occurs in several steps:

1. **Initialize the engine** with the appropriate architecture and bit mode
2. **Disassemble instructions** one by one using `cs_disasm_iter()`
3. **Extract detailed information** about each instruction (operands, memory references, etc.)
4. **Build an instruction table** containing all disassembled instructions and their details

```cpp
bool CDisasm::fillTable()
{
    QMutexLocker locker(&m_disasmMutex);

    if (!is_init) {
        return false;
    }
    this->clearTable();
    size_t processedSize = 0;
    while (processedSize < this->m_disasmSize) {
        if (!disasmNext()) {
            break; //could not disasemble more
        }
        if (!m_insn) continue;
        processedSize += m_insn->size;

        const cs_insn next_insn = *m_insn;
        const cs_detail *detail = m_insn->detail;
        m_table.push_back(next_insn);
        m_details.push_back(*detail);
    }
    if (m_table.size() == 0) {
        return false;
    }
    return true;
}
```

Sources: [disasm/cdis/CDisasm.cpp:100-125]()

## Architecture and Bit Mode Support

The disassembly system supports multiple architectures and bit modes:

| Architecture | Bit Modes              | Notes                          |
|--------------|------------------------|--------------------------------|
| Intel x86    | 16-bit, 32-bit, 64-bit | Fully supported                |
| ARM          | 32-bit, 64-bit         | Support depends on compilation |

The architecture and bit mode can be:
- Automatically detected from the PE file
- Manually specified by the user

```cpp
void DisasmModel::resetDisasmMode(uint8_t bitMode, Executable::exe_arch arch)
{
    if (!m_PE) return;
    if (bitMode != 16 && bitMode != 32 && bitMode != 64) {
        this->isBitModeAuto = true;
        this->bitMode = m_PE->getBitMode();
    } else {
        this->isBitModeAuto = false;
        this->bitMode = bitMode;
    }
    if (arch == Executable::ARCH_UNKNOWN) {
        this->archAuto = true;
        this->arch = m_PE->getArch();
    } else {
        this->archAuto = false;
        this->arch = arch;
    }
    rebuildDisamTab();
}
```

Sources: [pe-bear/DisasmView.cpp:730-747]()

## Instruction Analysis

The system provides extensive analysis of disassembled instructions:

### Instruction Type Detection

Instructions are categorized into types such as:
- Jumps (conditional and unconditional)
- Calls
- Returns
- Push/Pop
- Mov
- NOP and others

```cpp
minidis::mnem_type CDisasm::fetchMnemType_Intel(const cs_insn &insn) const
{
    using namespace minidis;

    const unsigned int cMnem = insn.id;
    if (cMnem == x86_insn::X86_INS_INVALID) {
        return MT_INVALID;
    }
    if (cMnem == x86_insn::X86_INS_JMP || cMnem == x86_insn::X86_INS_LJMP) {
        return MT_JUMP;
    }
    if (cMnem >= x86_insn::X86_INS_JAE && cMnem <= x86_insn::X86_INS_JS) {
        return MT_COND_JUMP;
    }
    // ...and many more type detections
}
```

Sources: [disasm/cdis/CDisasm.cpp:330-391]() for Intel and [disasm/cdis/CDisasm.cpp:393-431]() for ARM64

### Operand Analysis

The system analyzes instruction operands to extract valuable information:

1. **Target Address Resolution**:
   - For jumps and calls, resolves the target address
   - Handles both direct and indirect addressing

2. **Memory Reference Analysis**:
   - Analyzes memory references in instructions
   - Resolves relative addressing (e.g., RIP-relative in x86-64)

3. **Immediate Value Extraction**:
   - Extracts immediate values from instructions
   - Used for various analyses (e.g., constant detection)

```cpp
offset_t CDisasm::getArgVA_Intel(int index, int argNum, bool &isOk, const cs_insn &insn, const cs_detail &detail) const
{
    size_t cnt = static_cast<size_t>(detail.x86.op_count);
    if (argNum >= cnt) return INVALID_ADDR;
    
    offset_t va = INVALID_ADDR;
    const x86_op_type op_type = detail.x86.operands[argNum].type;

    if (op_type == X86_OP_MEM) {
        int64_t lval = detail.x86.operands[argNum].mem.disp;
        const x86_reg reg = static_cast<x86_reg>(detail.x86.operands[argNum].mem.base);
        const bool isEIPrelative = (reg == X86_REG_IP || reg == X86_REG_EIP || reg == X86_REG_RIP);
        if (isEIPrelative) {
            const offset_t currVA = getVaAt(index);
            const size_t instrLen = getChunkSize(index);
            va = Disasm::getJmpDestAddr(currVA, instrLen, lval);
            isOk = true;
        }
        // ...more cases
    }
    // ...more operand types
    return va;
}
```

Sources: [disasm/cdis/CDisasm.cpp:146-174]() for Intel and [disasm/cdis/CDisasm.cpp:287-303]() for ARM64

## PE-Specific Features

The disassembly system provides several PE-specific features:

### Address Conversion

Handles various address types used in PE files:
- Raw offsets (position in the file)
- Relative Virtual Addresses (RVA, relative to image base)
- Virtual Addresses (VA, absolute address in memory)

```cpp
offset_t PeDisasm::getTargetRVA(int index, bool &isOk) const
{
    offset_t targetAddr = getTargetVA(index, isOk);
    if (!isOk || !m_PE) {
        return INVALID_ADDR;
    }
    // only if the target address belongs to the current executable, convert it to RVA:
    if (!m_PE->isValidVA(targetAddr)) {
        return INVALID_ADDR;
    }
    return m_PE->VaToRva(targetAddr);
}
```

Sources: [disasm/PeDisasm.cpp:144-165]()

### Import and Function Resolution

Resolves targets of call instructions to:
- Imported functions
- Delay-loaded imports
- Internal functions

```cpp
// Example from DisasmModel::data showing import detection
QString funcName = myPeHndl->importDirWrapper.thunkToFuncName(tRva, false);
if (funcName.length() == 0 ) {
    // is Delay Import Call ?
    isDelay = true;
    funcName = myPeHndl->delayImpDirWrapper.thunkToFuncName(tRva, false);
}
```

Sources: [pe-bear/DisasmView.cpp:1109-1114]()

### String Detection

Automatically detects and displays strings referenced by instructions:

```cpp
QString PeDisasm::getStringAt(offset_t rva) const
{
    if (!m_PE) return "";

    offset_t raw_target = INVALID_ADDR;
    bool isValid = true;
    try {
        raw_target = m_PE->rvaToRaw(rva);
    } catch (CustomException e) {
        isValid = false;
    }
    if (!isValid) return "";

    QString str = m_PE->getStringValue(raw_target, 150);
    if (str.size() == 1) {
        str = m_PE->getWAsciiStringValue(raw_target, 150);
        if (str.trimmed().length() > 1) {
            return "L\'" + str + "\'";
        }
    }
    if (str.trimmed().length() == 0) return "";
    return "\'" + str + "\'";
}
```

Sources: [disasm/PeDisasm.cpp:185-207]()

## User Interface Components

The disassembly UI provides a rich interface for examining disassembled code:

### Disassembly View Structure

```mermaid
flowchart TD
    subgraph "DisasmTreeView"
        A1["Vertical Header\n(Addresses)"]
        A2["Disassembly Columns"]
        A3["DisasmScrollBar"]
    end
    
    subgraph "Disassembly Columns"
        B1["TAG_COL\n(Comments)"]
        B2["HEX_COL\n(Raw Bytes)"]
        B3["ICON_COL\n(Branch Icons)"]
        B4["PTR_COL\n(Tracing Icons)"]
        B5["DISASM_COL\n(Instructions)"]
        B6["HINT_COL\n(Additional Info)"]
    end
    
    A2 --- B1
    A2 --- B2
    A2 --- B3
    A2 --- B4
    A2 --- B5
    A2 --- B6
```

Sources: [pe-bear/DisasmView.h:60-67](), [pe-bear/DisasmView.cpp:146-193]()

### Navigation and Interaction

The disassembly view provides multiple ways to navigate and interact with the code:

1. **Following Branches**:
   - Click on branching instructions to follow their targets
   - Visual indicators show branch destinations

2. **Context Menu Actions**:
   - Copy selected instructions
   - Paste to selected area
   - Follow addresses (RVA, various arguments)
   - Set comments
   - Set Entry Point

3. **Keyboard Navigation**:
   - PageUp/PageDown for scrolling
   - Keyboard shortcuts for common actions

```cpp
void DisasmTreeView::initMenu()
{
    QMenu *menu = &defaultMenu;;

    QAction *copySelAction = new QAction(tr("Copy"), menu);
    copySelAction->setShortcut(Qt::CTRL + Qt::Key_C);
    menu->addAction(copySelAction);
    
    // Follow menu with RVA and arg options
    QMenu *followMenu = new QMenu(tr("Follow"), menu);
    menu->addMenu(followMenu);
    
    OffsetDependentAction* followRvaAction = new OffsetDependentAction(Executable::RVA, tr("Selection RVA:") + "\t", followMenu);
    followMenu->addAction(followRvaAction);
    
    for (int argNum = 0; argNum < Disasm::MAX_ARG_NUM; argNum++) {
        ArgDependentAction* followArgsAction = new ArgDependentAction(argNum, Executable::RVA, "Arg " + QString::number(argNum) + " RVA:\t", followMenu);
        followMenu->addAction(followArgsAction);
    }
    
    // Set comment (tag) and EP actions
    OffsetDependentAction* setCommentAction = new OffsetDependentAction(Executable::RVA, "Tag", menu);
    menu->addAction(setCommentAction);
    
    OffsetDependentAction* setEpAction = new OffsetDependentAction(Executable::RVA, tr("Set EP ="), menu);
    menu->addAction(setEpAction);
}
```

Sources: [pe-bear/DisasmView.cpp:290-346]()

### Visual Highlighting

The disassembly view provides visual highlighting to make code analysis easier:

1. **Color Coding**:
   - Different colors for different instruction types
   - Highlighting of branches, calls, imports
   - Special highlighting for entry point

2. **Icons and Indicators**:
   - Branch arrows showing target direction (up/down)
   - Icons for comments/tags
   - Tracing indicators to show code flow

3. **Visual Tracing**:
   - When selecting a branching instruction, visually highlights the path between source and destination

Sources: [pe-bear/DisasmView.cpp:1066-1088]() for tracing indicators

## Advanced Analysis Features

The disassembly system includes several advanced analysis features:

### Pattern Recognition

Detects common code patterns like:
- Push + Ret sequences (which are equivalent to a call)
- Call + Ret sequences (which are equivalent to a NOP)

```cpp
bool CDisasm::isPushRet(int index, /*out*/ int* ret_index) const
{
    if (this->m_arch != Executable::ARCH_INTEL) {
        return false;
    }
    if (index >= this->_chunksCount()) {
        return false;
    }

    const cs_insn m_insn = m_table.at(index);
    const cs_detail detail = m_details.at(index);

    const minidis::mnem_type mnem = fetchMnemType(m_insn, detail);
    
    if (mnem == minidis::MT_PUSH) {
        int y2 = index + 1;
        if (y2 >= m_table.size()) {
            return false;
        }
        const cs_insn m_insn2 = m_table.at(y2);
        const minidis::mnem_type mnem2 = fetchMnemType(m_insn2, detail);
        if (mnem2 == minidis::MT_RET) {
            if (ret_index != NULL) {
                (*ret_index) = y2;
            }
            return true;
        }
    }
    return false;
}
```

Sources: [disasm/cdis/CDisasm.cpp:433-462]()

### ARM-Specific Analysis

Special handling for ARM architecture:

1. **Register Tracking**:
   - Tracks register values through code sequences
   - Resolves target addresses in multi-instruction sequences

2. **Special Instruction Patterns**:
   - Handles ADRP + ADD patterns common in ARM64
   - Resolves memory accesses via registers

```cpp
int64_t CDisasm::backtraceReg_Arm64(int startIndx, arm64_reg reg, bool& isOk) const
{
    using namespace minidis;
    isOk = false;
    
    const int maxWindow = 10;
    int64_t va = INVALID_ADDR;
    bool _isOk = false;
    int found = startIndx;
    for (int index = (startIndx - 1); index >= 0 && index >= (startIndx - maxWindow); index--) {
        // Look backwards for instructions setting the register value
        // ...
        if (insn.id == arm64_insn::ARM64_INS_ADRP
            && detail.arm64.operands[1].type == ARM64_OP_IMM)
        {
            va = detail.arm64.operands[1].imm; // the register is set to the immediate value
            _isOk = true;
            found = index;
            break;
        }
        // ...
    }
    // ...then look forward for modifications to the register value
    for (int index = found + 1; index < startIndx; index++) {
        // ...
        if (insn.id == arm64_insn::ARM64_INS_ADD
            && cnt == 3
            && detail.arm64.operands[1].type == ARM64_OP_REG
            && detail.arm64.operands[1].mem.base == reg
            && detail.arm64.operands[2].type == ARM64_OP_IMM)
        {
            //Example: ADD X9, X9, #0X288
            va += detail.arm64.operands[2].imm;
            _isOk = true;
        }
    }
    
    if (!_isOk) return INVALID_ADDR;
    isOk = true;
    return va;
}
```

Sources: [disasm/cdis/CDisasm.cpp:176-285]()

## Integration with Other PE-bear Systems

The Disassembly System integrates with other components of PE-bear:

1. **PE Parser Integration**:
   - Uses the PE file structure for address mapping
   - Resolves imports, exports, and other PE-specific features

2. **Comment System**:
   - Associates user comments with specific addresses
   - Displays comments alongside disassembly

3. **Hex View Integration**:
   - Allows editing the binary content from disassembly view
   - Synchronizes changes between views

4. **Signature System**:
   - Identifies known code patterns and packer signatures

Sources: [pe-bear/DisasmView.cpp:998-1001]() for hex editing, [pe-bear/DisasmView.cpp:195-204]() for comments system

---

# Page: Signature Detection

# Signature Detection

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pe-bear/base/threads/SignFinderThread.cpp](pe-bear/base/threads/SignFinderThread.cpp)
- [pe-bear/base/threads/SignFinderThread.h](pe-bear/base/threads/SignFinderThread.h)
- [pe-bear/gui/DarkStyle.h](pe-bear/gui/DarkStyle.h)
- [pe-bear/gui/PackersTableModel.cpp](pe-bear/gui/PackersTableModel.cpp)
- [pe-bear/gui/windows/PatternSearchWindow.cpp](pe-bear/gui/windows/PatternSearchWindow.cpp)
- [pe-bear/gui/windows/PatternSearchWindow.h](pe-bear/gui/windows/PatternSearchWindow.h)
- [pe-bear/gui/windows/SignaturesBrowseWindow.cpp](pe-bear/gui/windows/SignaturesBrowseWindow.cpp)
- [pe-bear/gui/windows/SignaturesBrowseWindow.h](pe-bear/gui/windows/SignaturesBrowseWindow.h)

</details>



## Purpose and Overview

The Signature Detection system in PE-bear enables users to identify known byte patterns (signatures) within PE files. This functionality is critical for detecting packers, malware signatures, or specific code patterns in executable files. Unlike the general pattern search feature (see [Pattern Search](#4.3)), the Signature Detection system is specifically designed for identifying and cataloging known patterns with semantic meaning, such as packer signatures.

Sources: [pe-bear/gui/windows/PatternSearchWindow.h:1-67](), [pe-bear/base/threads/SignFinderThread.h:1-145]()

## System Architecture

The Signature Detection system consists of several interconnected components that work together to identify byte patterns within PE files.

```mermaid
graph TD
    subgraph "User Interface Layer"
        PSW["PatternSearchWindow"]
        PTM["PackersTableModel"]
        SBW["SignaturesBrowseWindow"]
    end
    
    subgraph "Thread Management Layer"
        SFTM["SignFinderThreadManager"]
        SFT["SignFinderThread"]
    end
    
    subgraph "Data Layer"
        MC["MatchesCollection"]
        MS["MatchedSign"]
        SIG["Signature"]
        NODE["sig_finder::Node"]
    end
    
    subgraph "PE Processing Layer"
        PEH["PeHandler"]
        PE["PEFile"]
    end
    
    PSW --> SFTM
    SFTM --> SFT
    SFT --> MC
    SFT --> NODE
    MC --> MS
    NODE --> SIG
    SFT --> PE
    PSW --> PEH
    PTM --> PEH
    SBW --> SIG
    PEH --> PE
```

This architecture separates the UI components from the processing logic and uses a threading model to ensure the application remains responsive during signature searches.

Sources: [pe-bear/gui/windows/PatternSearchWindow.h:16-67](), [pe-bear/base/threads/SignFinderThread.h:18-141]()

## Signature Processing Workflow

The signature detection process follows a specific workflow from user input to result display:

```mermaid
sequenceDiagram
    participant User
    participant PSW as "PatternSearchWindow"
    participant SFTM as "SignFinderThreadManager"
    participant SFT as "SignFinderThread"
    participant PEFile as "PEFile"
    
    User->>PSW: Enter signature pattern
    PSW->>SFTM: loadSignature(label, text)
    Note right of SFTM: Parses hex pattern with wildcards
    SFTM->>SFTM: m_patternFinder.addPattern()
    PSW->>SFTM: recreateThread()
    SFTM->>SFT: Create new thread
    activate SFT
    SFT->>SFT: emit searchStarted(true)
    SFT->>PEFile: Access file content
    SFT->>SFT: findInBuffer()
    SFT->>SFT: findPackerSign()
    Note right of SFT: Searches for pattern in PE content
    SFT->>SFT: addFoundPackers()
    SFT->>SFTM: emit gotMatches()
    deactivate SFT
    SFTM->>PSW: matchesFound()
    PSW->>User: Show match at offset
    PSW->>User: Ask "Search next?"
    User->>PSW: Yes/No response
    alt User selects "Yes"
        PSW->>SFTM: setStartOffset(offset + 1)
        PSW->>SFTM: recreateThread()
    else User selects "No"
        PSW->>SFTM: stopThread()
    end
```

Sources: [pe-bear/gui/windows/PatternSearchWindow.cpp:48-124](), [pe-bear/base/threads/SignFinderThread.cpp:3-82]()

## Pattern Format Specification

The Signature Detection system supports a specific format for defining byte patterns:

### Signature Format
- Patterns are specified in hexadecimal format (e.g., "55 8B EC 8B 45 0C")
- Question marks (`??`) can be used as wildcards to match any byte (e.g., "55 8B ?? 8B 45 0C")
- Spaces between bytes are optional
- The pattern is case-insensitive (both "5D" and "5d" are valid)

The input field in the Pattern Search Window validates the input using a regular expression to ensure it follows the correct format:

```
([0-9A-Fa-f\?]{0,2} {0,1})*
```

This regex allows for up to two hexadecimal characters or question marks, optionally followed by a space, repeated any number of times.

Sources: [pe-bear/gui/windows/PatternSearchWindow.cpp:17-19](), [pe-bear/base/threads/SignFinderThread.h:101-111]()

## Key Components

### Pattern Search Window

The `PatternSearchWindow` class provides the user interface for defining and initiating signature searches:

- **Signature Input Field**: Allows users to enter hexadecimal patterns with wildcard support
- **Starting Offset**: Specifies where in the file to begin the search
- **Progress Bar**: Shows the search progress
- **Search Button**: Initiates the search process

When a user clicks the Search button, the window:
1. Validates the input pattern
2. Creates a `SignFinderThreadManager` if it doesn't exist
3. Loads the signature into the thread manager
4. Connects signal/slot handlers for receiving results
5. Starts the thread to perform the search

Sources: [pe-bear/gui/windows/PatternSearchWindow.h:12-67](), [pe-bear/gui/windows/PatternSearchWindow.cpp:3-41](), [pe-bear/gui/windows/PatternSearchWindow.cpp:48-83]()

### Thread Management

The signature detection system uses a threading model to prevent the UI from freezing during search operations:

#### SignFinderThreadManager

The `SignFinderThreadManager` class (derived from `CollectorThreadManager`) handles:
- Creating and managing search threads
- Loading and parsing signature patterns
- Communicating results back to the UI

```cpp
bool loadSignature(const QString &label, const QString &text)
{
    m_patternFinder.clear();
    Signature *sign = Signature::loadFromByteStr("Searched", text.toStdString());
    if (!sign) {
        return false;
    }
    bool isOk = m_patternFinder.addPattern(*sign);
    delete sign;
    return isOk;
}
```

#### SignFinderThread

The `SignFinderThread` class performs the actual search in a background thread:
- Accesses the PE file content
- Searches for the signature pattern
- Reports progress to the UI
- Collects and returns matches

Sources: [pe-bear/base/threads/SignFinderThread.h:28-62](), [pe-bear/base/threads/SignFinderThread.h:64-141](), [pe-bear/base/threads/SignFinderThread.cpp:3-82]()

### Results Handling

The system reports matches back to the UI through a signal/slot mechanism:

1. When the `SignFinderThread` finds matches, it emits a `gotMatches` signal with a `MatchesCollection` object
2. The `PatternSearchWindow` receives this signal and displays the results to the user
3. The user can navigate through multiple matches by choosing to search for the next occurrence

If a match is found, the system:
- Highlights the matched bytes in the PE file view
- Shows the offset where the match was found
- Gives the option to continue searching for more matches

Sources: [pe-bear/gui/windows/PatternSearchWindow.cpp:95-124](), [pe-bear/base/threads/SignFinderThread.h:18-26]()

## Integration with PE-bear

The Signature Detection system integrates with the rest of PE-bear in several ways:

### PeHandler Integration

The `PatternSearchWindow` has a reference to the `PeHandler` instance, which allows it to:
- Access the PE file being analyzed
- Set the display offset when a match is found
- Highlight matched bytes in the binary view

```cpp
m_peHndl->setDisplayed(false, offset, signLen);
m_peHndl->setHilighted(offset, signLen);
```

### Packers Display

Found signatures that match known packer patterns are displayed in a dedicated table (`PackersTableModel`). This table shows:
- The offset where the signature was found
- The name of the identified packer/signature
- The actual signature content
- The PE section containing the match

Sources: [pe-bear/gui/PackersTableModel.cpp:3-99](), [pe-bear/gui/windows/PatternSearchWindow.cpp:113-115]()

### Signature Browser

PE-bear includes a `SignaturesBrowseWindow` that allows users to browse all available signatures. This window displays:
- Signature names
- Signature sizes
- Signature content previews

This functionality enables users to view and select from the available signatures for searching in PE files.

Sources: [pe-bear/gui/windows/SignaturesBrowseWindow.h:12-119](), [pe-bear/gui/windows/SignaturesBrowseWindow.cpp:9-132]()

## Performance Considerations

The signature detection system includes several performance optimizations:

1. **Background Threading**: All signature searches run in a separate thread to avoid blocking the UI
2. **Progress Reporting**: The search thread provides progress updates to keep the user informed
3. **Incremental Searching**: Allows searching for multiple occurrences of a pattern incrementally
4. **Pattern Validation**: Validates patterns before searching to avoid invalid searches

The system also needs to handle potentially large PE files, so it includes mechanisms to:
- Report progress during long searches
- Allow canceling a search operation
- Handle memory efficiently when searching large files

Sources: [pe-bear/base/threads/SignFinderThread.cpp:3-45](), [pe-bear/gui/windows/PatternSearchWindow.cpp:85-93]()

---

# Page: String Extraction

# String Extraction

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pe-bear/base/CollectorThread.cpp](pe-bear/base/CollectorThread.cpp)
- [pe-bear/base/CollectorThread.h](pe-bear/base/CollectorThread.h)
- [pe-bear/base/Releasable.h](pe-bear/base/Releasable.h)
- [pe-bear/base/StringsCollection.h](pe-bear/base/StringsCollection.h)
- [pe-bear/gui/windows/StringsBrowseWindow.cpp](pe-bear/gui/windows/StringsBrowseWindow.cpp)
- [pe-bear/gui/windows/StringsBrowseWindow.h](pe-bear/gui/windows/StringsBrowseWindow.h)

</details>



## Purpose

This document describes the string extraction system in PE-bear, which is responsible for identifying, extracting, and displaying both ANSI and wide-character (Unicode) strings from PE files. String extraction is a crucial feature for malware analysis, reverse engineering, and general PE file inspection as it helps identify embedded text, error messages, URLs, and other valuable information contained in executables.

For information about signature detection in PE files, see [Signature Detection](#3.2). For information about resource analysis, see [Resource Analysis](#3.5).

## Overview

The string extraction system in PE-bear scans the entire content of a PE file to identify valid strings. It operates using a background thread to prevent UI freezing during analysis of large files, stores the extracted strings in a thread-safe collection, and presents them through a dedicated user interface that supports filtering, pagination, and export functionality.

```mermaid
flowchart TD
    subgraph "String Extraction System"
        direction LR
        PEFile["PEFile"] --> StringExtThread["StringExtThread"]
        StringExtThread --> StringsCollection["StringsCollection"]
        StringsCollection --> StringsBrowseWindow["StringsBrowseWindow"]
    end
    
    User["User"] --> StringsBrowseWindow
    StringsBrowseWindow --> User
```

Sources: [pe-bear/base/CollectorThread.h:148-174](), [pe-bear/base/StringsCollection.h:16-143](), [pe-bear/gui/windows/StringsBrowseWindow.h:116-239]()

## Architecture

The string extraction system consists of three main components:

1. **StringExtThread** - A worker thread that extracts strings from the PE file
2. **StringsCollection** - A thread-safe container for storing extracted strings
3. **StringsBrowseWindow** - The UI component for displaying and interacting with strings

```mermaid
classDiagram
    class CollectorThread {
        +PEFile* m_PE
        +QMutex myMutex
        +bool stopRequested
        +isByteArrInit()
        +stop()
    }
    
    class StringExtThread {
        +size_t minStrLen
        +StringsCollection* mapToFill
        +run()
        +extractStrings()
    }
    
    class StringsCollection {
        +QMap~offset_t, QString~ stringsMap
        +QSet~offset_t~ wideStrings
        +QMutex myMutex
        +insert()
        +getString()
        +isWide()
        +getOffsets()
        +saveToFile()
    }
    
    class StringsTableModel {
        +QList~offset_t~ stringsOffsets
        +StringsCollection* stringsMap
        +int pageNum
        +int limitPerPage
        +data()
        +rowCount()
        +columnCount()
    }
    
    class StringsBrowseWindow {
        +FollowableOffsetedView stringsTable
        +StringsTableModel* stringsModel
        +QSortFilterProxyModel* stringsProxyModel
        +updateStringsView()
        +onFilterChanged()
        +onSave()
    }
    
    CollectorThread <|-- StringExtThread
    StringExtThread --> StringsCollection : fills
    StringsCollection <-- StringsTableModel : displays
    StringsTableModel <-- StringsBrowseWindow : contains
```

Sources: [pe-bear/base/CollectorThread.h:9-174](), [pe-bear/base/StringsCollection.h:16-143](), [pe-bear/gui/windows/StringsBrowseWindow.h:14-239]()

## String Extraction Process

The extraction process is performed by the `StringExtThread` class, which scans the entire PE file content byte by byte to identify strings. The extraction algorithm works as follows:

```mermaid
flowchart TD
    Start["Start Extraction"] --> Scan["Scan PE File Content"]
    Scan --> Check["Is Character Printable?"]
    Check -->|"No"| NextByte["Move to Next Byte"]
    Check -->|"Yes"| ExtractANSI["Extract ANSI String"]
    ExtractANSI -->|"Length < Min"| NextByte
    ExtractANSI -->|"Length = 1"| ExtractWide["Try Extract Wide String"]
    ExtractWide -->|"Length < Min"| NextByte
    ExtractWide -->|"Length >= Min"| AddString["Add to StringsCollection"]
    ExtractANSI -->|"Length >= Min"| AddString
    AddString --> NextByte
    NextByte --> EndOfFile{"End of File?"}
    EndOfFile -->|"No"| Check
    EndOfFile -->|"Yes"| End["End Extraction"]
```

The extraction process is handled by the `extractStrings` method in `StringExtThread`:

1. It iterates through each byte in the PE file
2. It checks if the current byte is a printable character
3. It attempts to extract an ANSI string from the current position
4. If only a single character is found, it tries to extract a wide (Unicode) string
5. Strings meeting the minimum length criteria are added to the StringsCollection
6. The process reports progress via signals to update the UI

Key parameters that affect extraction:
- `minStrLen`: Minimum string length (default is 2)
- `acceptNonTerminated`: Whether to accept strings without null terminators

Sources: [pe-bear/base/CollectorThread.cpp:128-164]()

## StringsCollection Class

The `StringsCollection` class serves as a thread-safe container for storing extracted strings. It uses mutex locks to ensure thread safety when multiple threads access the collection.

### Key Features:

- **Thread Safety**: All public methods use mutex locks to ensure safe concurrent access
- **String Storage**: Stores strings with their offsets in a `QMap<offset_t, QString>`
- **Type Tracking**: Tracks wide strings separately in a `QSet<offset_t>`
- **File Export**: Can save extracted strings to a text file

### Data Structure:

| Field | Type | Purpose |
|-------|------|---------|
| `stringsMap` | `QMap<offset_t, QString>` | Maps offsets to extracted strings |
| `wideStrings` | `QSet<offset_t>` | Tracks which strings are wide (Unicode) |
| `myMutex` | `QMutex` | Ensures thread safety for collection access |

Sources: [pe-bear/base/StringsCollection.h:16-143]()

## User Interface

The string extraction results are presented through the `StringsBrowseWindow` class, which provides a comprehensive UI for viewing, filtering, and interacting with extracted strings.

```mermaid
flowchart TD
    subgraph "StringsBrowseWindow"
        direction TB
        Controls["Controls Panel"] --> FilterBar["Filter & Search"]
        Controls --> Pagination["Pagination Controls"]
        Controls --> SaveButton["Save Button"]
        FilterBar --> Table["Strings Table"]
        Pagination --> Table
    end
    
    PE["PeHandler"] -->|"stringsUpdated()"| StringsBrowseWindow
    StringsBrowseWindow -->|"offsetClicked()"| PE
```

### Key UI Components:

1. **StringsTableModel**: Provides data for the strings table, supporting pagination
2. **FollowableOffsetedView**: Displays strings with their offsets, allowing navigation to the corresponding PE file location
3. **Filtering Controls**: Supports regex and case-sensitive string searching
4. **Pagination**: Shows a limited number of strings per page for better performance
5. **Export Functionality**: Allows saving extracted strings to a text file

### Important UI Parameters:

| Parameter | Default | Range | Description |
|-----------|---------|-------|-------------|
| Min Strings Per Page | 100 | 100-100,000 | Minimum strings to display per page |
| Max Strings Per Page | 100,000 | 100-100,000 | Maximum strings to display per page |
| Default Strings Per Page | 10,000 | 100-100,000 | Default number of strings per page |

Sources: [pe-bear/gui/windows/StringsBrowseWindow.h:116-239](), [pe-bear/gui/windows/StringsBrowseWindow.cpp:3-195]()

## String Extraction in Action

The following sequence diagram illustrates how string extraction is initiated and processed:

```mermaid
sequenceDiagram
    participant User
    participant PeHandler
    participant StringExtThread
    participant StringsCollection
    participant StringsBrowseWindow
    
    User->>PeHandler: Load PE File
    PeHandler->>StringExtThread: Create & Start Thread
    StringExtThread->>StringExtThread: extractStrings()
    StringExtThread-->>PeHandler: loadingStrings(progress)
    PeHandler-->>StringsBrowseWindow: stringsLoadingProgress(progress)
    StringsBrowseWindow-->>User: Show Progress
    StringExtThread->>StringsCollection: insert(offset, string, isWide)
    StringExtThread-->>PeHandler: gotStrings(StringsCollection*)
    PeHandler->>PeHandler: stringsMap.fill(StringsCollection)
    PeHandler-->>StringsBrowseWindow: stringsUpdated()
    StringsBrowseWindow->>StringsBrowseWindow: updateStringsView()
    StringsBrowseWindow-->>User: Display Strings
```

Sources: [pe-bear/base/CollectorThread.cpp:166-182](), [pe-bear/gui/windows/StringsBrowseWindow.cpp:188-196]()

## Working with Extracted Strings

The UI provides several ways to work with the extracted strings:

1. **Filtering**: Users can filter strings using plain text or regular expressions
2. **Navigation**: Clicking on a string offset navigates to that location in the PE file
3. **Exporting**: Strings can be saved to a text file with their offsets
4. **Pagination**: Large sets of strings are divided into pages for better performance

When a user clicks on a string in the table, the system:
1. Determines the string's offset and size
2. Highlights the corresponding bytes in the PE file view
3. Navigates to that location in the main PE-bear interface

Sources: [pe-bear/gui/windows/StringsBrowseWindow.cpp:135-143](), [pe-bear/gui/windows/StringsBrowseWindow.cpp:145-156]()

---

# Page: Import Management

# Import Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [build_codelite.sh](build_codelite.sh)
- [pe-bear/base/ImportsAutoadderSettings.h](pe-bear/base/ImportsAutoadderSettings.h)
- [pe-bear/gui/DetailsTab.cpp](pe-bear/gui/DetailsTab.cpp)
- [pe-bear/gui/windows/ImportsAddWindow.cpp](pe-bear/gui/windows/ImportsAddWindow.cpp)
- [pe-bear/gui/windows/ImportsAddWindow.h](pe-bear/gui/windows/ImportsAddWindow.h)

</details>



## Purpose and Scope

The Import Management system in PE-bear provides capabilities for viewing, analyzing, and modifying the import tables in Portable Executable (PE) files. Import tables are essential components of PE files that define the external functions from DLLs (Dynamic-Link Libraries) that an executable requires at runtime.

This page documents how PE-bear allows users to:
- View and navigate through import libraries and their functions
- Add new import libraries
- Add new import functions to existing libraries
- Automatically add multiple imports using a wizard

For information about export table analysis, see [Exports](#3.3). For information about delayed imports, see section "Delayed Imports" below.

## Import Management Architecture

```mermaid
graph TD
    subgraph "GUI Layer"
        DT["DetailsTab"]
        IS["Import Splitter"]
        IAW["ImportsAddWindow"]
    end
    
    subgraph "Model Layer"
        ITM["ImportsTreeModel"]
        IFM["ImportedFuncModel"]
        DIM["DelayImpTreeModel"]
        DLFM["DelayImpFuncModel"]
        BIM["BoundImpTreeModel"]
    end
    
    subgraph "Core Layer"
        PH["PeHandler"]
    end
    
    subgraph "Data Layer"
        PE["PE File"]
        IT["Import Table"]
        DIT["Delay Import Table"]
        BIT["Bound Import Table"]
    end
    
    DT -->|"creates"| IS
    DT -->|"opens"| IAW
    IS -->|"uses"| ITM
    IS -->|"uses"| IFM
    ITM -->|"reads/writes"| PH
    IFM -->|"reads/writes"| PH
    IAW -->|"modifies"| PH
    PH -->|"modifies"| PE
    PE -->|"contains"| IT
    PE -->|"contains"| DIT
    PE -->|"contains"| BIT
```

Sources: [pe-bear/gui/DetailsTab.cpp:20-38](), [pe-bear/gui/DetailsTab.cpp:150-181]()

## Key Components

The Import Management system consists of several key components that work together:

| Component | Description | Source |
|-----------|-------------|--------|
| `ImportsTreeModel` | Model for displaying imported DLLs | [pe-bear/gui/DetailsTab.cpp:21]() |
| `ImportedFuncModel` | Model for displaying functions imported from a DLL | [pe-bear/gui/DetailsTab.cpp:22]() |
| `DelayImpTreeModel` | Model for displaying delayed imports | [pe-bear/gui/DetailsTab.cpp:37]() |
| `DelayImpFuncModel` | Model for displaying delayed import functions | [pe-bear/gui/DetailsTab.cpp:38]() |
| `BoundImpTreeModel` | Model for displaying bound imports | [pe-bear/gui/DetailsTab.cpp:36]() |
| `ImportsAutoadderSettings` | Manages settings for automatically adding imports | [pe-bear/base/ImportsAutoadderSettings.h:6-71]() |
| `ImportsAddWindow` | Dialog for adding multiple imports at once | [pe-bear/gui/windows/ImportsAddWindow.h:127-172]() |

Sources: [pe-bear/gui/DetailsTab.cpp:21-38](), [pe-bear/base/ImportsAutoadderSettings.h:6-71](), [pe-bear/gui/windows/ImportsAddWindow.h:127-172]()

## Import Directory View

PE-bear displays imports in a hierarchical view with a splitter interface, where the upper section shows the list of imported DLLs, and the lower section shows the functions imported from the selected DLL.

```mermaid
graph TD
    subgraph "Import Directory View"
        UT["Upper Tree: DLL List"]
        LT["Lower Tree: Functions"]
        TB["Toolbar"]
    end
    
    subgraph "Actions"
        AL["Add Library"]
        AF["Add Function"]
        AW["Add via Wizard"]
    end
    
    TB -->|"contains"| AL
    TB -->|"contains"| AF
    TB -->|"contains"| AW
    UT -->|"selection affects"| LT
    AL -->|"adds to"| UT
    AF -->|"adds to"| LT
    AW -->|"adds to both"| UT
    AW -->|"adds to both"| LT
```

Sources: [pe-bear/gui/DetailsTab.cpp:150-152](), [pe-bear/gui/DetailsTab.cpp:425-443]()

## Import Modification

PE-bear provides three main methods for modifying imports in a PE file:

### Adding Import Libraries

The "Add a library" button adds a new DLL to the import table. When clicked, it calls the `onAddImportLib()` method in `DetailsTab`, which tries to add space for a new import library entry.

Sources: [pe-bear/gui/DetailsTab.cpp:299-305](), [pe-bear/gui/DetailsTab.cpp:431-432]()

### Adding Import Functions

The "Add a function to the library" button adds a new function to a selected DLL. It calls the `onAddImportFunc()` method, which checks if a library is selected and then attempts to add a new function entry.

Sources: [pe-bear/gui/DetailsTab.cpp:307-321](), [pe-bear/gui/DetailsTab.cpp:434-435]()

### Import Wizard

The "Add imports via wizard" button opens the `ImportsAddWindow` dialog, allowing users to add multiple DLL-function pairs at once.

```mermaid
sequenceDiagram
    User->>DetailsTab: Click "Add imports via wizard"
    DetailsTab->>ImportsAddWindow: Create and show dialog
    ImportsAddWindow->>ImportsAutoadderSettings: Initialize settings
    User->>ImportsAddWindow: Enter DLL and function names
    User->>ImportsAddWindow: Click "Add" button
    ImportsAddWindow->>ImportsAutoadderSettings: Add to dllFunctions map
    ImportsAddWindow->>ImpAdderSettingsTableModel: Update table view
    User->>ImportsAddWindow: Configure additional options
    User->>ImportsAddWindow: Click "Save" button
    ImportsAddWindow->>ImportsAutoadderSettings: Apply settings
    ImportsAddWindow->>DetailsTab: Return accepted result
    DetailsTab->>PeHandler: Call autoAddImports()
    PeHandler->>PE File: Modify import tables
```

Sources: [pe-bear/gui/DetailsTab.cpp:323-352](), [pe-bear/gui/DetailsTab.cpp:437-438](), [pe-bear/gui/windows/ImportsAddWindow.cpp:3-149]()

## ImportsAddWindow Dialog

The `ImportsAddWindow` dialog provides a user interface for adding multiple imports at once. It consists of:

1. Text fields for entering a DLL name and function name
2. Add/Remove buttons for updating the imports list
3. A table view showing the current list of imports to be added
4. Options for:
   - Creating a new section for the imports
   - Separating Original First Thunk from First Thunk
5. Save/Cancel buttons for completing or canceling the operation

The dialog uses the `ImportsAutoadderSettings` class to track the DLL-function pairs and configuration options.

Sources: [pe-bear/gui/windows/ImportsAddWindow.cpp:3-149](), [pe-bear/gui/windows/ImportsAddWindow.h:127-172]()

## ImportsAutoadderSettings Class

The `ImportsAutoadderSettings` class manages the configuration for adding imports:

```mermaid
classDiagram
    class ImportsAutoadderSettings {
        +bool addNewSec
        +bool separateOFT
        +QMap<QString, QStringList> dllFunctions
        +bool addImport(QString dll, QString func)
        +bool removeImport(QString dll, QString func)
        +size_t calcDllNamesSpace()
        +size_t calcFuncNamesSpace()
        +size_t calcThunksCount()
    }
```

The `dllFunctions` map stores DLL names as keys and lists of function names as values. The class provides methods for:

- Adding and removing imports
- Calculating space requirements for DLL names, function names, and import thunks
- Configuring whether to use a new section and whether to separate Original First Thunk

Sources: [pe-bear/base/ImportsAutoadderSettings.h:6-71]()

## Delayed Imports

PE-bear also supports viewing and managing delayed imports, which are imports that are not loaded until they are actually called by the application. These are managed through:

- `DelayImpTreeModel`: Model for displaying delayed import DLLs
- `DelayImpFuncModel`: Model for displaying delayed import functions
- A dedicated splitter in the UI for viewing and manipulating delayed imports

Sources: [pe-bear/gui/DetailsTab.cpp:37-38](), [pe-bear/gui/DetailsTab.cpp:179-180]()

## Bound Imports

Bound imports are another special type of import supported by PE-bear. These are imports that have been pre-linked to specific versions of DLLs. The `BoundImpTreeModel` is used to display these imports in the UI.

Sources: [pe-bear/gui/DetailsTab.cpp:36](), [pe-bear/gui/DetailsTab.cpp:175-176]()

## Implementation Flow for Adding Imports

When a user adds imports through the wizard, the following sequence occurs:

```mermaid
graph TD
    A["User clicks 'Add imports via wizard'"]
    B["onAutoAddImports() is called"]
    C["ImportsAddWindow dialog created"]
    D["User adds DLL-function pairs"]
    E["User clicks 'Save'"]
    F["Dialog returns Accepted"]
    G["autoAddImports() called on PeHandler"]
    H["PeHandler processes imports"]
    I["Import table updated in PE file"]
    
    A --> B
    B --> C
    C --> D
    D --> E
    E --> F
    F --> G
    G --> H
    H --> I
```

Sources: [pe-bear/gui/DetailsTab.cpp:323-352](), [pe-bear/gui/windows/ImportsAddWindow.cpp:120-125]()

## Error Handling

The Import Management system includes error handling for common issues:

- Failed to add library: "No space to add a new entry!"
- Failed to add function: "No space to add a function entry!"
- Failed auto-adding imports: "Auto adding imports failed!"
- No library selected: "No library selected!"

Sources: [pe-bear/gui/DetailsTab.cpp:302](), [pe-bear/gui/DetailsTab.cpp:318](), [pe-bear/gui/DetailsTab.cpp:346](), [pe-bear/gui/DetailsTab.cpp:313]()

## Toolbar Integration

The Import Management functionality is integrated into the PE-bear UI through toolbar buttons that are created and configured in the `setupImportsToolbar()` method. This method sets up the UI elements and their signal connections to the appropriate slots.

Sources: [pe-bear/gui/DetailsTab.cpp:425-443](), [pe-bear/gui/DetailsTab.cpp:373-376](), [pe-bear/gui/DetailsTab.cpp:382-383]()

---

# Page: Resource Analysis

# Resource Analysis

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pe-bear/gui/DetailsTab.cpp](pe-bear/gui/DetailsTab.cpp)
- [pe-bear/gui/DetailsTab.h](pe-bear/gui/DetailsTab.h)
- [pe-bear/gui/ResourceDirSplitter.cpp](pe-bear/gui/ResourceDirSplitter.cpp)
- [pe-bear/gui/ResourceDirSplitter.h](pe-bear/gui/ResourceDirSplitter.h)

</details>



This page documents the Resource Analysis system in PE-bear, which is responsible for displaying, visualizing, and extracting resources stored in PE files. Resources in PE files include icons, cursors, bitmaps, string tables, version information, and other application data that are organized in a hierarchical structure.

## Overview

The Resource Analysis system provides functionality to:
- Display the hierarchical structure of resources in PE files
- Visualize different resource types (images, text, etc.)
- Extract resources to the filesystem
- Navigate through resource entries

## Resource Directory Architecture

PE file resources are organized in a three-level hierarchical structure:

```mermaid
graph TD
    subgraph "Resource Directory Structure"
        RD["ResourceDirectory"] --> L1["Level 1: Type"]
        L1 --> L2["Level 2: Name/ID"]
        L2 --> L3["Level 3: Language"]
        L3 --> RDE["Resource Data Entry"]
        RDE --> RD1["Resource Data"]
    end
```

PE-bear implements this structure through specialized components that manage both the display and interaction with resources:

```mermaid
graph TD
    subgraph "Resource Analysis Components"
        RDS["ResourcesDirSplitter"] --> RTM["ResourcesTreeModel"]
        RDS --> RLM["ResourceLeafModel"]
        RDS --> UTV["UpperTreeView"]
        RDS --> EL["ElementsList"]
        RDS --> LT["LeafTab"]
        LT --> TW["Table View"]
        LT --> CP["Content Preview"]
        
        RTM --> RA["ResourcesAlbum"]
        RLM --> RA
        
        CP --> CT["ContentText"]
        CP --> CPM["ContentPixmap"]
        CP --> PI["PixmapInfo"]
    end
    
    PH["PeHandler"] --> RDS
    RA --> RDW["ResourcesDirWrapper"]
    RDW --> PE["PE File"]
```

Sources: [pe-bear/gui/ResourceDirSplitter.h:10-62](), [pe-bear/gui/ResourceDirSplitter.cpp:50-64]()

## Resource Display Components

The Resource Analysis system uses a split view approach to display resources:

1. **Upper Tree View**: Shows the resource directory structure (types and names)
2. **Elements List**: Dropdown to select specific resource entries
3. **Leaf Tab**: Contains two sub-tabs:
   - **Table View**: Shows detailed properties of the selected resource
   - **Content Preview**: Displays a preview of the resource content

The entire component is integrated into the PE-bear main interface as a tab in the Details view.

| Component | Purpose | Implementation |
|-----------|---------|----------------|
| ResourcesDirSplitter | Main container for resource analysis UI | ResourceDirSplitter.cpp |
| ResourcesTreeModel | Model for the resource directory structure | pe_models.h |
| ResourceLeafModel | Model for individual resource entries | pe_models.h |
| Content Preview | Renders resource content based on type | ResourceDirSplitter.cpp |

Sources: [pe-bear/gui/DetailsTab.cpp:191-193](), [pe-bear/gui/ResourceDirSplitter.cpp:349-389]()

## Resource Type Handling

The system detects and handles different resource types with specialized display methods:

```mermaid
flowchart TD
    RT["Resource Type"] --> |"Detect"| DT["Determine Type"]
    
    DT --> |"BITMAP/ICON/CURSOR"| IMG["Image Resource"]
    DT --> |"RCDATA/HTML/MANIFEST"| RC["Raw Content"]
    DT --> |"STRING"| STR["String Resource"]
    DT --> |"VERSION"| VER["Version Info"]
    
    IMG --> |"Display"| DP["Pixmap Display"]
    RC --> |"Try"| TB["Try Bitmap"]
    RC --> |"Fallback"| TD["Text Display"]
    STR --> |"Format"| SL["String List"]
    VER --> |"Format"| VV["Version View"]
    
    TB --> |"Success"| DP
    TB --> |"Failure"| TD
    
    SL --> TD
    VV --> TD
```

The resource content display follows this process:
1. Identify the resource type
2. Select appropriate display method
3. Render content in the UI

Sources: [pe-bear/gui/ResourceDirSplitter.cpp:269-347]()

## Supported Resource Types

PE-bear supports visualization of the following resource types:

| Resource Type | Display Method | Implementation Function |
|---------------|----------------|-------------------------|
| Bitmaps | Image display | displayBitmap() |
| Icons | Custom image processing | displayIcon() |
| Cursors | Custom image processing | displayIcon() |
| String tables | Formatted text | displayResStrings() |
| Raw data | Text or image | displayText() or displayBitmap() |
| HTML/Manifest | Text | displayText() |
| Version info | Structured display | displayResVersion() |

Sources: [pe-bear/gui/ResourceDirSplitter.cpp:97-256]()

## Image Resource Processing

PE-bear implements specialized handling for icon and cursor resources, which have unique binary formats:

```mermaid
flowchart TD
    IR["Icon/Cursor Resource"] --> |"Parse"| IH["Extract Icon Header"]
    IH --> |"Bitmap Offset"| BO["Get Bitmap Data"]
    
    BO --> |"32-bit Color"| C32["32-bit Processing"]
    BO --> |"Other Color Formats"| CO["Standard Processing"]
    
    C32 --> |"Create"| QI["QImage"]
    CO --> |"Create"| BH["BMP Header"]
    
    QI --> |"Mirror"| PM["Pixmap Creation"]
    BH --> |"Load"| PM
    
    PM --> |"Display"| DP["Display in UI"]
```

Icons and cursors require special processing due to their format:
- Icons have bitmap data with headers
- Image dimensions and color depth are extracted from headers
- Different color formats require different processing paths

Sources: [pe-bear/gui/ResourceDirSplitter.cpp:151-256]()

## Resource Extraction

PE-bear allows saving resources to the filesystem:

```mermaid
flowchart TD
    SE["Save Entries"] --> |"Select"| OD["Choose Output Directory"]
    OD --> |"Iterate"| RD["Process Resource Directories"]
    RD --> |"For Each"| RL["Process Resource Leaves"]
    
    RL --> |"Get"| RO["Resource Offset"]
    RO --> |"Get"| RS["Resource Size"]
    RO --> |"Convert"| RR["RVA to Raw"]
    
    RR --> |"Create"| FN["Generate Filename"]
    FN --> |"Dump"| DF["Dump Fragment"]
    
    DF --> |"Success"| IC["Increment Counter"]
    DF --> |"Failure"| IF["Increment Failed"]
```

The resource extraction process:
1. User selects output directory
2. System iterates through all resource directories
3. For each resource leaf entry:
   - Convert RVA to raw file offset
   - Generate a filename based on resource type and address
   - Dump the resource data to file

Sources: [pe-bear/gui/ResourceDirSplitter.cpp:414-479]()

## Integration with Main Interface

The Resource Analysis system is integrated into PE-bear's main interface through the Details tab:

```mermaid
flowchart TD
    DT["DetailsTab"] --> |"Create Models"| RM["resourcesModel"]
    DT --> |"Create Models"| RLM["resourcesLeafModel"]
    
    DT --> |"Initialize"| RDS["ResourcesDirSplitter"]
    RDS --> |"Set Title"| RT["Set 'Resources' Title"]
    
    DT --> |"Tab Management"| MT["Manage Tabs"]
    MT --> |"Check Directory"| CD["Check Resource Directory"]
    CD --> |"Add Tab"| AT["Add Resources Tab"]
    
    AT --> |"Signal Connection"| SC["Connect Signals"]
    SC --> |"Global Font"| GF["Global Font Changed"]
```

The Resources tab is dynamically added or removed based on whether the PE file contains a valid resource directory.

Sources: [pe-bear/gui/DetailsTab.cpp:43-44](), [pe-bear/gui/DetailsTab.cpp:191-192](), [pe-bear/gui/DetailsTab.cpp:475-534]()

## User Interaction Flow

When analyzing resources, the user interaction flow is:

1. Select the Resources tab in the Details view
2. Navigate resource types in the upper tree view
3. Select a specific resource from the elements list dropdown
4. View resource properties in the Table tab
5. View resource content in the Content tab
6. Optionally save resources using the "Save entries" toolbar button

## Related Systems

- For information about section visualization, see [Section Visualization](#3.6)
- For details about the PE file import structure, see [Import Management](#3.4)
- For information about PE file comparison, see [PE File Comparison](#3.7)

---

# Page: Section Visualization

# Section Visualization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pe-bear/PEDockedWidget.cpp](pe-bear/PEDockedWidget.cpp)
- [pe-bear/SectionsDiagram.cpp](pe-bear/SectionsDiagram.cpp)
- [pe-bear/SectionsDiagram.h](pe-bear/SectionsDiagram.h)
- [pe-bear/gui/DetailsTab.cpp](pe-bear/gui/DetailsTab.cpp)

</details>



This page documents the Section Visualization system in PE-bear, which provides a graphical representation of the PE file's sections. It allows users to visualize both raw and virtual section layouts, navigate through sections, and interact with the visualization to jump to specific offsets in the binary.

For information about PE Section Headers analysis, see [Section Headers View](#3.4).

## Overview

The Section Visualization feature creates a diagram that represents the layout of all sections in a PE file. It displays sections in their relative sizes, highlights the selected area, and provides visual indicators for important landmarks like the Entry Point and the end of Section Headers.

```mermaid
graph TD
    subgraph "Section Visualization Components"
        SDM["SecDiagramModel"] --> SD["SectionsDiagram"]
        SDS["SectionsDiagramSettings"] --> SD
        SD --> SSD["SelectableSecDiagram"]
    end

    subgraph "Integration Points"
        DT["DetailsTab"] --> SDM
        DT --> SD
        PDW["PEDockedWidget"] --> SSD
    end

    subgraph "Data Sources"
        PEH["PeHandler"] --> SDM
        PE["PEFile"] --> SDM
    end

    SDM -- "Section data" --> SD
    SSD -- "Selection events" --> PEH
    PEH -- "Offset changes" --> SDM
```

Sources: [pe-bear/SectionsDiagram.h:9-47](), [pe-bear/SectionsDiagram.h:112-160](), [pe-bear/DetailsTab.cpp:69-75](), [pe-bear/PEDockedWidget.cpp:23-24]()

## Diagram Components

The Section Visualization system consists of three primary components:

1. **SecDiagramModel**: Data model providing section information
2. **SectionsDiagram**: Visual representation of sections
3. **SelectableSecDiagram**: Enhanced diagram with selection capabilities

### SecDiagramModel

The `SecDiagramModel` class serves as the data provider for the section visualization. It retrieves section information from the PE file and makes it available to the diagram view.

Key responsibilities:
- Calculate unit size (alignment) for raw and virtual views
- Determine number of units per section
- Track selected area within the PE file
- Provide section names, offsets, and unit positions

```mermaid
classDiagram
    class SecDiagramModel {
        -offset_t selectedStart
        -offset_t selectedEnd
        +getUnitSize(bool isRaw)
        +getUnitsNum(bool isRaw)
        +unitsOfSection(int index, bool isRaw, bool showMapped)
        +percentFilledInSection(int index, bool isRaw, bool showMapped)
        +unitOfSectionBegin(int index, bool isRaw)
        +unitOfEntryPoint(bool isRaw)
        +unitOfHeadersEnd(bool isRaw)
        +nameOfSection(int index)
        +getSectionAtUnit(int unitNum, bool isRaw)
        +selectFromAddress(offset_t offset)
    }
```

Sources: [pe-bear/SectionsDiagram.h:9-47](), [pe-bear/SectionsDiagram.cpp:49-240]()

### SectionsDiagramSettings

The `SectionsDiagramSettings` class manages the display options for the section diagram.

Key settings include:
- View mode (raw or virtual addresses)
- Grid visibility
- Entry Point visualization
- Section Headers end visualization
- Display of section offsets and names
- Colors for different sections

```mermaid
classDiagram
    class SectionsDiagramSettings {
        +bool isRaw
        +bool showMapped
        +bool isGridEnabled
        +bool isDrawEPEnabled
        +bool isDrawSecHdrsEnabled
        +bool isDrawOffsets
        +bool isDrawSecNames
        +bool isDrawSelected
        +QColor bgColor
        +QColor selectionColor
        +std::vector~QColor~ colors
        +setEnableGrid(bool enable)
        +setDrawEP(bool enable)
        +setDrawSecHdrs(bool enable)
        +setDrawOffsets(bool enable)
        +setDrawSecNames(bool enable)
        +setShowMapped(bool enable)
    }
```

Sources: [pe-bear/SectionsDiagram.h:50-109]()

### SectionsDiagram

The `SectionsDiagram` class implements the visual representation of PE sections. It creates a graphical diagram showing sections to scale with their relative sizes and positions.

Key features:
- Renders sections as colored blocks proportional to their size
- Displays optional grid lines at alignment boundaries
- Shows the Entry Point and Section Headers end with special indicators
- Provides tooltips with offset information when hovering over sections
- Context menu with display options

```mermaid
flowchart TD
    subgraph "SectionsDiagram Rendering Process"
        A["Initialize diagram"] --> B["Calculate layout dimensions"]
        B --> C["Draw section boundaries"]
        C --> D["Fill section blocks with colors"]
        D --> E["Draw Entry Point indicator (optional)"]
        E --> F["Draw Section Headers end (optional)"]
        F --> G["Draw grid lines (optional)"]
        G --> H["Draw selection highlight (optional)"]
    end
```

Sources: [pe-bear/SectionsDiagram.h:112-160](), [pe-bear/SectionsDiagram.cpp:243-582]()

### SelectableSecDiagram

The `SelectableSecDiagram` class extends `SectionsDiagram` with selection capabilities, allowing users to click on a section to navigate to that offset in the PE file.

Key enhancements:
- Handles mouse events for section selection
- Provides visual feedback for the currently selected area
- Communicates selection back to the PE handler

Sources: [pe-bear/SectionsDiagram.h:162-174](), [pe-bear/SectionsDiagram.cpp:584-656]()

## Integration into PE-bear

The Section Visualization is integrated into the PE-bear interface in two main locations:

1. **In the Section Headers tab**: As a split view showing both raw and virtual layouts
2. **In the side panel**: As a navigable diagram for quick jumping between sections

### Section Headers Tab Integration

In the Section Headers tab, two diagrams are created:
- Raw diagram showing physical file layout
- Virtual diagram showing in-memory layout after loading

```mermaid
sequenceDiagram
    participant DT as "DetailsTab"
    participant SDM as "SecDiagramModel"
    participant SRD as "Raw SectionsDiagram"
    participant SVD as "Virtual SectionsDiagram"
    participant SS as "Section Splitter"
    
    DT->>SDM: creates
    DT->>SRD: creates(model, isRaw=true)
    DT->>SVD: creates(model, isRaw=false)
    DT->>SS: addWidget(secHdrTreeView)
    DT->>SS: addWidget(secDiagramSplitter)
    SS->>SRD: addWidget(dockedRDiagram)
    SS->>SVD: addWidget(dockedVDiagram)
```

Sources: [pe-bear/DetailsTab.cpp:69-147]()

### Docked Widget Integration

In the main PE-bear interface, a `SelectableSecDiagram` is added to the side panel for quick navigation:

```mermaid
flowchart TD
    subgraph "PEDockedWidget"
        MS["mainSplitter"] --> CS["cntntSplitter"]
        MS --> SD["diagram (SelectableSecDiagram)"]
        CS --> CP["contentPrev"]
        CS --> TB["tabWidget (DetailsTab)"]
    end

    subgraph "Event Flow"
        PEH["PeHandler"] -- "pageOffsetModified signal" --> SDM["diagramModel"]
        SDM -- "modelUpdated signal" --> SD
        SD -- "click event" --> SDM
        SDM -- "selectFromAddress" --> PEH
    end
```

Sources: [pe-bear/PEDockedWidget.cpp:23-35](), [pe-bear/PEDockedWidget.cpp:191-199]()

## User Interaction

The Section Visualization supports several forms of user interaction:

### Navigation

- Clicking on a section in the diagram navigates to that offset in the PE file
- Hovering over a section shows a tooltip with the offset and section name
- The selected area is highlighted in the diagram

### Visualization Options

The context menu provides several visualization options:

| Option | Description |
|--------|-------------|
| Show mapped raw | Displays raw sections as they would be mapped in memory |
| Grid (Alignment Units) | Shows grid lines at alignment boundaries |
| Entry Point | Toggles display of Entry Point indicator |
| Sections Headers end | Toggles display of Section Headers end indicator |
| Sections Offsets | Toggles display of section offset values |
| Sections Names | Toggles display of section names |

Sources: [pe-bear/SectionsDiagram.cpp:243-290](), [pe-bear/SectionsDiagram.cpp:393-402]()

## Technical Implementation Details

### Drawing Algorithm

The section diagram uses a proportional rendering algorithm that scales the section blocks based on their relative sizes and the available display area.

Key steps in the drawing process:
1. Calculate the drawing area based on settings and available space
2. Determine total units (alignment blocks) for the entire PE file
3. Calculate vertical positions for each section based on their relative offset
4. Draw section boundaries as horizontal lines
5. Fill each section with an appropriate color, scaled by the section's percentage of filled space
6. Optionally draw the Entry Point and Section Headers end indicators
7. Optionally draw a grid representing alignment units
8. Highlight the selected area

Sources: [pe-bear/SectionsDiagram.cpp:416-508]()

### Selection Mechanism

When users click on the diagram in `SelectableSecDiagram`, the following happens:

1. The click position is converted to a unit number using `unitAtPosY`
2. The unit number is converted to a file offset
3. `selectFromAddress` is called on the model
4. The model signals the PE handler to navigate to that offset
5. The PE handler emits `pageOffsetModified`
6. The diagram updates to highlight the new selection

```mermaid
sequenceDiagram
    participant User
    participant SSD as "SelectableSecDiagram"
    participant SDM as "SecDiagramModel"
    participant PEH as "PeHandler"
    
    User->>SSD: mousePressEvent()
    SSD->>SSD: unitAtPosY(y)
    SSD->>SDM: selectFromAddress(offset)
    SDM->>PEH: setPageOffset(offset)
    PEH-->>SDM: pageOffsetModified(offset, size)
    SDM-->>SSD: modelUpdated()
    SSD->>SSD: refreshPixmap()
```

Sources: [pe-bear/SectionsDiagram.cpp:630-645](), [pe-bear/SectionsDiagram.cpp:84-97]()

## Customization Options

The Section Visualization can be customized in several ways:

### Display Settings

The `SectionsDiagramSettings` class provides various options for customizing the display:
- Toggle between raw and virtual views
- Show or hide the grid, Entry Point, Section Headers end
- Display or hide section offsets and names

### Visual Appearance

The appearance of the diagram can be customized:
- Background color
- Selection highlight color
- Section colors
- Contour color

Sources: [pe-bear/SectionsDiagram.h:50-109](), [pe-bear/SectionsDiagram.cpp:305-342]()

## Performance Considerations

The Section Visualization is designed to handle PE files with many sections efficiently:

- Selective rendering for performance (only visible sections are drawn in detail)
- Efficient calculation of section positions and sizes
- Lazy update mechanism that only refreshes when needed
- Signal-based update notifications to avoid unnecessary redraws

Sources: [pe-bear/SectionsDiagram.cpp:404-419]()

---

# Page: PE File Comparison

# PE File Comparison

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pe-bear/QtCompat.h](pe-bear/QtCompat.h)
- [pe-bear/base/PeHandlersManager.cpp](pe-bear/base/PeHandlersManager.cpp)
- [pe-bear/gui/pe_models/LdConfigTreeModel.cpp](pe-bear/gui/pe_models/LdConfigTreeModel.cpp)
- [pe-bear/gui/windows/DiffWindow.cpp](pe-bear/gui/windows/DiffWindow.cpp)
- [pe-bear/gui/windows/MainWindow.cpp](pe-bear/gui/windows/MainWindow.cpp)
- [pe-bear/gui/windows/MainWindow.h](pe-bear/gui/windows/MainWindow.h)

</details>



PE-bear provides a powerful file comparison feature that allows users to visually analyze differences between two Portable Executable (PE) files. This comparison tool is particularly useful for malware analysis, patch analysis, and understanding modifications made to executables.

## Overview

The PE file comparison system enables side-by-side analysis of two PE files with synchronized navigation and difference highlighting. The system allows comparison at both the structure level (via PE structure trees) and the binary level (via synchronized hex views).

```mermaid
flowchart TD
    User["User"] --> OpenDiff["Open Diff Window"]
    OpenDiff --> SelectFiles["Select PE Files to Compare"]
    SelectFiles --> CompareStructure["Compare PE Structures"]
    SelectFiles --> CompareContent["Compare Binary Content"]
    CompareStructure --> IdentifyDifferences["Identify Structural Differences"]
    CompareContent --> HighlightDifferences["Highlight Binary Differences"]
    HighlightDifferences --> NavigateDiffs["Navigate Through Differences"]
```

Sources: [pe-bear/gui/windows/MainWindow.h:73-78](), [pe-bear/gui/windows/MainWindow.cpp:344-345]()

## Architecture

The PE file comparison system consists of several interacting components designed to provide a comprehensive comparison experience.

```mermaid
classDiagram
    class DiffWindow {
        -fileCombo[2]
        -treeView[2]
        -fileView[2]
        -PeHandlersManager peManger
        +refresh()
        +file1Selected()
        +file2Selected()
    }
    
    class HexDumpModel {
        -BYTE* content
        -bool isHexView
        -bool relativeOffset
        +setContent()
        +onGoToNextDiff()
        +getDiffStart()
    }
    
    class PeHandlersManager {
        -map~PEFile*,PeHandler*~ PeHandlers
        -map~QString,PeHandler*~ nameToHandlerMap
        +getByName()
        +getPeHandler()
    }
    
    class PEFileTreeModel {
        +addHandler()
    }
    
    DiffWindow --> HexDumpModel : uses
    DiffWindow --> PeHandlersManager : references
    DiffWindow --> PEFileTreeModel : creates
    PeHandlersManager --> "many" PeHandler : manages
```

Sources: [pe-bear/gui/windows/DiffWindow.cpp:8-104](), [pe-bear/base/PeHandlersManager.cpp:11-170]()

## Comparison Interface

The comparison window divides the screen into two synchronized panels, each containing:

1. A file selection dropdown
2. A PE structure tree view
3. A hex view of the file content
4. Tools for navigating and analyzing differences

```mermaid
flowchart TB
    subgraph "DiffWindow"
        subgraph "Left Panel"
            FileComboL["File Selection"]
            TreeViewL["PE Structure Tree"]
            HexViewL["Hex View"]
            NumEditL["Numeric Editor"]
        end
        
        subgraph "Right Panel"
            FileComboR["File Selection"]
            TreeViewR["PE Structure Tree"]
            HexViewR["Hex View"]
            NumEditR["Numeric Editor"]
        end
        
        ToolbarL["Address Format/Next Diff"]
        ToolbarR["Address Format/Next Diff"]
        
        StatusBar["Status Bar (Shows First Difference)"]
    end
    
    FileComboL --> TreeViewL
    TreeViewL --> HexViewL
    HexViewL --> NumEditL
    
    FileComboR --> TreeViewR
    TreeViewR --> HexViewR
    HexViewR --> NumEditR
    
    ToolbarL --- HexViewL
    ToolbarR --- HexViewR
    
    HexViewL <--> HexViewR : "synchronized scrolling"
```

Sources: [pe-bear/gui/windows/DiffWindow.cpp:21-48](), [pe-bear/gui/windows/DiffWindow.cpp:102-116]()

## Key Features

### File Selection

The comparison window allows selecting any two PE files that are currently loaded in PE-bear. The file selection dropdown at the top of each panel displays all loaded PE files.

```cpp
File selection: QComboBox widgets populated with names of all loaded PE files
```

Sources: [pe-bear/gui/windows/DiffWindow.cpp:313-339]()

### Synchronized Navigation

When navigating through PE structures or scrolling through file content, both panels remain synchronized, allowing easy comparison of corresponding sections.

```cpp
// Scroll synchronization
void DiffWindow::onSliderMoved(int val)
{
    fileScrollBar[LEFT].setSliderPosition(val);
    fileScrollBar[RIGHT].setSliderPosition(val);
}
```

Sources: [pe-bear/gui/windows/DiffWindow.cpp:132-136]()

### Difference Detection

The system automatically detects and highlights differences between the two files. The status bar displays the offset of the first difference found.

```cpp
// Difference detection
uint32_t diff = HexDiffModel::getDiffStart(contentPtr[LEFT], contentSize[LEFT], contentPtr[RIGHT], contentSize[RIGHT]);
if (diff == (-1)) {
    if (contentSize[LEFT] != contentSize[RIGHT]) {
        if (contentSize[LEFT] > contentSize[RIGHT])
            this->statusBar.showMessage(tr("LEFT == RIGHT, till: 0x") + QString::number(contentSize[RIGHT], 16).toUpper() + tr("; LEFT longer."));
        else
            this->statusBar.showMessage(tr("LEFT == RIGHT, till: 0x") + QString::number(contentSize[LEFT], 16).toUpper() + tr("; RIGHT longer."));
    } else
        this->statusBar.showMessage(tr("LEFT == RIGHT"));
} else
    this->statusBar.showMessage(tr("First difference at: 0x") + QString::number(diff, 16).toUpper());
```

Sources: [pe-bear/gui/windows/DiffWindow.cpp:476-486]()

### Navigation Between Differences

The "Next Diff" button allows quickly jumping to the next difference between the files, making it easier to identify all changes.

```cpp
// Next difference action
this->nextDiff = new QAction("Next Diff", this);
connect(this->nextDiff, SIGNAL(triggered()), &hexDumpModelL, SLOT(onGoToNextDiff()) );
connect(this->nextDiff, SIGNAL(triggered()), &hexDumpModelR, SLOT(onGoToNextDiff()) );
```

Sources: [pe-bear/gui/windows/DiffWindow.cpp:272-274]()

### Display Modes

The comparison view supports multiple display modes:
- Hex view: Traditional hexadecimal representation
- Raw addressing: Shows absolute file offsets
- Relative addressing: Shows offsets relative to the current position

```cpp
// Display mode switching
void DiffWindow::onAddrFormatSelected(int val)
{
    if (val == 0) {
        hexDumpModelL.setRelativeOffset(false);
        hexDumpModelR.setRelativeOffset(false);
    } else {
        hexDumpModelL.setRelativeOffset(true);
        hexDumpModelR.setRelativeOffset(true);
    }
    // Synchronize format selection in both panels
    for (int i = 0; i < CNTR; i++) {
        if (addrFmtBox[i].currentIndex() != val) {
            addrFmtBox[i].setCurrentIndex(val);
        }
    }
}
```

Sources: [pe-bear/gui/windows/DiffWindow.cpp:248-262]()

## PE Structure Comparison Workflow

The comparison system uses tree models to represent PE file structures. When a user selects a specific element in one of the trees, the corresponding content is loaded into the hex views for comparison.

```mermaid
sequenceDiagram
    participant User
    participant DiffWindow
    participant PeHandlersManager
    participant PEFileTreeModel
    participant HexDumpModel
    
    User->>DiffWindow: Open comparison window
    DiffWindow->>PeHandlersManager: Get list of loaded PE files
    PeHandlersManager-->>DiffWindow: Return file names
    DiffWindow->>DiffWindow: Populate file selection comboboxes
    
    User->>DiffWindow: Select first PE file
    DiffWindow->>PeHandlersManager: Get PeHandler for selected file
    PeHandlersManager-->>DiffWindow: Return PeHandler
    DiffWindow->>PEFileTreeModel: Create tree model for first file
    PEFileTreeModel-->>DiffWindow: Return tree model
    DiffWindow->>DiffWindow: Display PE structure tree
    
    User->>DiffWindow: Select second PE file
    DiffWindow->>PeHandlersManager: Get PeHandler for selected file
    PeHandlersManager-->>DiffWindow: Return PeHandler
    DiffWindow->>PEFileTreeModel: Create tree model for second file
    PEFileTreeModel-->>DiffWindow: Return tree model
    DiffWindow->>DiffWindow: Display PE structure tree
    
    User->>DiffWindow: Select structure element in first tree
    DiffWindow->>HexDumpModel: Update content for first view
    User->>DiffWindow: Select structure element in second tree
    DiffWindow->>HexDumpModel: Update content for second view
    DiffWindow->>DiffWindow: Detect and display differences
```

Sources: [pe-bear/gui/windows/DiffWindow.cpp:385-486]()

## Data Flow in Comparison System

The comparison system depends on several components to handle data and visualize differences.

```mermaid
flowchart TD
    subgraph "MainWindow"
        MWMenu["Menu System"]
        DiffAction["openDiffWindowAction"]
    end
    
    subgraph "PeHandlersManager"
        Handlers["PE File Handlers"]
        FileMap["Filename to Handler Map"]
    end
    
    subgraph "DiffWindow"
        FileSelectors["File Selection Comboboxes"]
        TreeViews["PE Structure Trees"]
        HexViews["Hex View Displays"]
        DiffNav["Difference Navigation"]
    end
    
    subgraph "HexDumpModel"
        ContentStorage["Content Storage"]
        DiffHighlighter["Difference Highlighter"]
        AddrFormatter["Address Formatter"]
    end
    
    MWMenu --> DiffAction
    DiffAction --> DiffWindow
    
    Handlers --> FileSelectors
    FileMap --> FileSelectors
    
    FileSelectors --> TreeViews
    TreeViews --> HexViews
    HexViews --> DiffNav
    
    HexViews --> ContentStorage
    ContentStorage --> DiffHighlighter
    DiffHighlighter --> HexViews
    AddrFormatter --> HexViews
```

Sources: [pe-bear/gui/windows/MainWindow.cpp:344-345](), [pe-bear/gui/windows/DiffWindow.cpp:8-486]()

## Accessing the Comparison Tool

The PE file comparison tool can be accessed from the main window via the "Compare" menu item in the main menu.

```cpp
// Setup of comparison window action in main menu
openDiffWindowAction = new QAction(tr("Compare"), this);
connect(this->openDiffWindowAction, SIGNAL(triggered()), this, SLOT(openDiffWindow()) );
```

Sources: [pe-bear/gui/windows/MainWindow.cpp:343-345](), [pe-bear/gui/windows/MainWindow.h:73-78]()

## Use Cases

The PE file comparison functionality is particularly useful for:

1. **Malware Analysis**: Comparing original and infected versions of files to identify modifications
2. **Patch Analysis**: Examining software before and after patches to understand changes
3. **Reverse Engineering**: Identifying differences between versions of executables
4. **File Integrity Verification**: Confirming whether files have been tampered with

## Limitations

- The comparison is primarily visual and does not generate textual reports of differences
- Only files loaded in PE-bear can be compared (files must be valid PE files)
- Very large files may experience performance limitations during comparison

## Related Pages

For information about PE file structure analysis, see [PE File Analysis](#3).
For details on disassembly capabilities, see [Disassembly System](#3.1).

---

# Page: User Interface

# User Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pe-bear/gui/DetailsTab.cpp](pe-bear/gui/DetailsTab.cpp)
- [pe-bear/gui/windows/MainWindow.cpp](pe-bear/gui/windows/MainWindow.cpp)
- [pe-bear/gui/windows/MainWindow.h](pe-bear/gui/windows/MainWindow.h)

</details>



This page describes the PE-bear user interface components, their organization, and how they work together to provide a comprehensive environment for PE file analysis. This document covers the main application window, its layout components, and the various specialized views and windows that make up the complete interface.

For information about specific analysis features like disassembly or signature detection, see [PE File Analysis](#3).

## Main Window Layout

PE-bear uses a split-pane interface with a file navigation tree on the left side and detailed analysis views on the right. This design allows users to maintain context while diving into specific PE file components.

```mermaid
graph TB
    subgraph "MainWindow"
        MWin["MainWindow"]
        MSplitter["mainSplitter"]
        SBar["StatusBar"]
        MBar["MenuBar"]
        
        subgraph "Left Panel"
            SecTree["sectionsTree\n(PEStructureView)"]
        end
        
        subgraph "Right Panel"
            RPanels["rightPanel\n(PEViewsManager)"]
            DetailTabs["PEDockedWidget\n(per loaded file)"]
        end
        
        MWin --- MBar
        MWin --- MSplitter
        MWin --- SBar
        
        MSplitter --- SecTree
        MSplitter --- RPanels
        RPanels --- DetailTabs
    end
```

The main window is implemented as a standard `QMainWindow` with:
- Menu bar with File, Settings, View, and other dropdown menus
- Main content area split into left and right panels
- Status bar showing messages and a URL for updates

The window layout is initialized in `setupLayout()` and `setupWidgets()` methods, which configure the splitters and create the tree model.

Sources: [pe-bear/gui/windows/MainWindow.cpp:233-260](), [pe-bear/gui/windows/MainWindow.cpp:244-259]()

## Menu Bar Structure

PE-bear's menu bar provides access to all major application features:

```mermaid
graph LR
    MenuBar["Menu Bar"]
    
    FileMenu["File Menu"]
    SettingsMenu["Settings Menu"]
    ViewMenu["View Menu"]
    SignaturesMenu["Signatures Menu"]
    
    MenuBar --- FileMenu
    MenuBar --- SettingsMenu
    MenuBar --- ViewMenu
    SettingsMenu --- SignaturesMenu
    
    FileMenu --- FM1["New Instance"]
    FileMenu --- FM2["Load PEs"]
    FileMenu --- FM3["Unload All"]
    FileMenu --- FM4["From all loaded..."]
    
    SettingsMenu --- SM1["Add to Explorer"]
    SettingsMenu --- SM2["Configure..."]
    
    ViewMenu --- VM1["Zoom"]
    ViewMenu --- VM2["Font"]
    ViewMenu --- VM3["Style"]
    
    SignaturesMenu --- SigM1["List"]
    SignaturesMenu --- SigM2["Load"]
```

The menu structure is created in the `createMenus()` method, which adds the various menu actions and connects them to handler methods.

Sources: [pe-bear/gui/windows/MainWindow.cpp:374-441]()

## PE File Tree View

The left panel displays a hierarchical tree view of all loaded PE files. This is implemented using the `PEFileTreeModel` and `PEStructureView` classes. The tree allows users to:

- Navigate between multiple loaded PE files
- Select specific PE components for analysis
- Access context menu options for the selected item

When a user selects an item in the tree, the `onHandlerSelected()` slot is triggered, updating the right panel to display the appropriate content.

Sources: [pe-bear/gui/windows/MainWindow.cpp:463-495](), [pe-bear/gui/windows/MainWindow.cpp:244-259]()

## Detail Tabs Panel

The right panel contains detailed views of the selected PE file component organized into tabs. Each tab specializes in displaying a different aspect of the PE file.

```mermaid
graph TB
    subgraph "DetailsTab Hierarchy"
        MainTab["DetailsTab\n(QTabWidget)"]
        
        GeneralTab["General Tab"]
        DisasmTab["Disasm Tab"]
        StringsTab["Strings Tab"]
        DOSHdrTab["DOS Hdr Tab"]
        RichHdrTab["Rich Hdr Tab"]
        FileHdrTab["File Hdr Tab"]
        OptHdrTab["Optional Hdr Tab"]
        SecHdrTab["Section Hdrs Tab"]
        
        DataDirTabs["Data Directory Tabs\n(Dynamic)"]
        DDImports["Imports"]
        DDExports["Exports"]
        DDTLS["TLS"]
        DDResources["Resources"]
        DDReloc["BaseReloc"]
        DDDebug["Debug"]
        DDNET["NET Hdr"]
        
        MainTab --- GeneralTab
        MainTab --- DisasmTab
        MainTab --- StringsTab
        MainTab --- DOSHdrTab
        MainTab --- RichHdrTab
        MainTab --- FileHdrTab
        MainTab --- OptHdrTab
        MainTab --- SecHdrTab
        
        MainTab --- DataDirTabs
        DataDirTabs --- DDImports
        DataDirTabs --- DDExports
        DataDirTabs --- DDTLS
        DataDirTabs --- DDResources
        DataDirTabs --- DDReloc
        DataDirTabs --- DDDebug
        DataDirTabs --- DDNET
    end
```

The tabs are dynamically managed based on the PE file structure. For example:
- The Rich Header tab is only shown if a Rich Header is detected in the PE file
- Data Directory tabs are shown or hidden based on the directories present in the PE file

Each tab has one or more specialized models and views that handle the display and editing of specific PE structures.

Sources: [pe-bear/gui/DetailsTab.cpp:9-46](), [pe-bear/gui/DetailsTab.cpp:77-229](), [pe-bear/gui/DetailsTab.cpp:484-581]()

## Context Menus

PE-bear provides context-sensitive menus throughout the interface for quick access to relevant actions:

1. **Sections Tree Menu**: Accessed by right-clicking in the tree view, provides options like:
   - Add a new section
   - Dump all sections
   - Save the executable
   - Find signature
   - Reload/Unload

2. **Section-specific Menu**: When a section is selected, provides section-specific editing options

These context menus are created in `createTreeActions()` and connected to handler methods that process the selected actions.

Sources: [pe-bear/gui/windows/MainWindow.cpp:263-301]()

## Toolbars

Various specialized toolbars appear throughout the interface to provide quick access to common operations:

1. **Sections Toolbar**: Provides actions for section management like:
   - Add a section
   - Copy virtual offsets/sizes as raw
   - Resize to fit sections

2. **Imports Toolbar**: Provides actions for import manipulation:
   - Add a library
   - Add a function to the library
   - Add imports via wizard

These toolbars are created and configured in the `setupSectionsToolbar()` and `setupImportsToolbar()` methods.

Sources: [pe-bear/gui/DetailsTab.cpp:403-443]()

## Special Purpose Windows

PE-bear includes several specialized windows for specific tasks:

```mermaid
graph LR
    MainWin["MainWindow"]
    
    DiffWin["DiffWindow\n(Compare PE files)"]
    SignWin["SignaturesBrowseWindow\n(View/Edit signatures)"]
    PatternWin["PatternSearchWindow\n(Find patterns)"]
    SecAddWin["SectionAddWindow\n(Add PE sections)"]
    UserConfigWin["UserConfigWindow\n(Settings)"]
    
    MainWin --- DiffWin
    MainWin --- SignWin
    MainWin --- PatternWin
    MainWin --- SecAddWin
    MainWin --- UserConfigWin
```

These windows are initialized in the MainWindow constructor and shown in response to menu or toolbar actions:

1. **DiffWindow**: Allows comparison between PE files
2. **SignaturesBrowseWindow**: Shows and manages PE signatures for detection
3. **PatternSearchWindow**: Searches for byte patterns in PE files
4. **SectionAddWindow**: Interface for adding new sections to PE files
5. **UserConfigWindow**: Manages application settings

Sources: [pe-bear/gui/windows/MainWindow.cpp:41-87](), [pe-bear/gui/windows/MainWindow.cpp:1198-1205]()

## File Visualization Components

PE-bear provides visual representations of PE file structures to help understand their layout:

1. **SectionsDiagram**: Shows graphical representation of PE sections in both raw and virtual layouts
   - Raw diagram shows the on-disk layout of sections
   - Virtual diagram shows how sections would be mapped in memory

These visualizations are configured in the DetailsTab constructor and displayed in the Section Headers tab.

Sources: [pe-bear/gui/DetailsTab.cpp:69-75](), [pe-bear/gui/DetailsTab.cpp:139-147]()

## Customization Options

PE-bear offers several options for customizing the user interface:

1. **Font Settings**:
   - Global font affects the entire application
   - HexView font for hex editors
   - DisasmView font for disassembly views
   - Font zooming is available through keyboard shortcuts or menu

2. **Style Settings**:
   - Multiple UI styles available through the View menu
   - Styles affect colors, borders, and other visual elements

3. **Configuration Dialog**:
   - Accessed via Settings → Configure...
   - Provides options for user data directory, automatic behavior, etc.

These customization options are managed by the `GuiSettings` class and can be accessed through the View menu or dedicated keyboard shortcuts.

Sources: [pe-bear/gui/windows/MainWindow.cpp:855-909](), [pe-bear/gui/windows/MainWindow.cpp:374-410]()

## File Operation Flow

The typical file operation workflow in PE-bear is:

```mermaid
sequenceDiagram
    participant User
    participant MainWindow
    participant PeHandlersManager
    participant FileView
    participant PeHandler
    participant SectionsTree
    
    User->>MainWindow: Drop file/Select Open
    MainWindow->>FileView: Create view from file
    MainWindow->>PeHandlersManager: openExe(filename)
    PeHandlersManager->>PeHandler: Create handler
    PeHandlersManager->>MainWindow: exeHandlerAdded signal
    MainWindow->>SectionsTree: Add to tree model
    MainWindow->>PeHandler: Load tags/signatures
    MainWindow->>SectionsTree: selectHandler
    SectionsTree->>MainWindow: handlerSelected signal
    MainWindow->>User: Show PE details
```

The file loading process involves several steps:
1. Receiving the file name from user action
2. Checking if the file exists and is a valid PE
3. Creating a new PeHandler to manage the file
4. Adding the handler to the tree view
5. Loading any associated tags or signatures
6. Selecting the new handler to display its contents

Sources: [pe-bear/gui/windows/MainWindow.cpp:506-1068]()

## Auto-Reload Functionality

PE-bear monitors loaded files for changes and provides options for handling modifications:

- Periodically checks if loaded files have been modified or deleted
- Can be configured to automatically reload, ask for confirmation, or ignore changes
- Offers different behavior for file modification versus file deletion

This functionality is implemented through the `checkFileChanges()` method and timer-based monitoring.

Sources: [pe-bear/gui/windows/MainWindow.cpp:125-207](), [pe-bear/gui/windows/MainWindow.cpp:443-461]()

---

# Page: Main Window

# Main Window

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pe-bear/REbear.h](pe-bear/REbear.h)
- [pe-bear/gui/windows/MainWindow.cpp](pe-bear/gui/windows/MainWindow.cpp)
- [pe-bear/gui/windows/MainWindow.h](pe-bear/gui/windows/MainWindow.h)

</details>



The Main Window is the primary interface component of PE-bear, providing the central workspace for analyzing Portable Executable (PE) files. It manages file loading, coordinates all analysis views, and serves as the container for the application's various components.

For information about specific analysis views, see [Details View](#4.2).

## Layout and Components

The Main Window is implemented as a QMainWindow with a split view layout containing a tree structure on the left side and detail panels on the right side.

```mermaid
graph TD
    subgraph "Main Window Structure"
        MW["MainWindow Class"]
        MB["Menu Bar"]
        MS["Main Splitter"]
        SB["Status Bar"]
        
        MW --> MB
        MW --> MS
        MW --> SB
        
        MS --> ST["Sections Tree\n(PEStructureView)"]
        MS --> RP["Right Panel\n(PEViewsManager)"]
        
        ST --> PFTM["PEFileTreeModel"]
        RP --> PDW["PEDockedWidgets"]
    end
```

Sources: [gui/windows/MainWindow.cpp:233-245](), [gui/windows/MainWindow.cpp:244-260]()

The main components are:

| Component | Class | Purpose |
|-----------|-------|---------|
| Menu Bar | QMenuBar | Provides access to file operations, settings, and views |
| Sections Tree | PEStructureView | Displays loaded PE files and their structures |
| Right Panel | PEViewsManager | Shows detailed views of selected PE components |
| Status Bar | QStatusBar | Displays status messages and update link |

The Main Window initialization happens in the constructor, which sets up the UI components, connects signals and slots, and loads any saved settings:

```mermaid
sequenceDiagram
    participant MW as "MainWindow"
    participant ST as "sectionsTree"
    participant RP as "rightPanel"
    participant GS as "guiSettings"
    
    MW->>MW: "setupWidgets()"
    MW->>MW: "setupLayout()"
    MW->>MW: "createActions()"
    MW->>MW: "createMenus()"
    MW->>MW: "connectSignals()"
    MW->>GS: "readPersistent()"
    MW->>MW: "selectCurrentStyle()"
    MW->>MW: "startTimer()"
```

Sources: [gui/windows/MainWindow.cpp:42-87]()

## Menu Structure

The Main Window provides several menus for accessing PE-bear functionality:

### File Menu
- New Instance - Opens a new PE-bear window
- Load PEs - Opens file selection dialog
- Unload All - Closes all loaded PE files
- From all loaded... - Contains batch operations for all loaded files

### Settings Menu
- Add to Explorer - Adds PE-bear to context menu in Windows Explorer
- Configure... - Opens configuration dialog
- Signatures - Manages signature patterns for detection

### View Menu
- Zoom - Controls zoom level of the interface
- Font - Configures fonts for different views
- Style - Selects application visual style

Sources: [gui/windows/MainWindow.cpp:374-441]()

## PE File Management

The Main Window manages PE files through the PeHandlersManager (`m_PEHandlers`), which maintains a collection of PeHandler objects for each loaded file.

```mermaid
sequenceDiagram
    participant User
    participant MW as "MainWindow"
    participant PHM as "m_PEHandlers"
    participant ST as "sectionsTree"
    participant RP as "rightPanel"
    
    User->>MW: "Drop file or select Open"
    MW->>MW: "recognizeFileType()"
    MW->>PHM: "openExe()"
    PHM-->>MW: "exeHandlerAdded signal"
    MW->>MW: "onExeHandlerAdded()"
    MW->>MW: "loadTagsForPe()"
    MW->>ST: "selectHandler()"
    ST-->>MW: "handlerSelected signal"
    MW->>MW: "onHandlerSelected()"
    MW->>RP: "getPeDockWidget()"
    MW->>RP: "show widget"
```

Sources: [gui/windows/MainWindow.cpp:506-527](), [gui/windows/MainWindow.cpp:1022-1068]()

When a PE file is loaded:
1. The file type is recognized using `recognizeFileType()`
2. The file is loaded through the PE Handlers Manager (`m_PEHandlers`)
3. The file is added to the sections tree
4. A docked widget is created in the right panel
5. User tags (comments) are loaded if available

## File Monitoring and Reloading

The Main Window includes a timer that periodically checks if loaded files have been modified externally:

```mermaid
graph TD
    Timer["m_Timer (QTimer)"] -->|"timeout()"| Timeout["onTimeout()"]
    Timeout --> CheckChanges["checkFileChanges()"]
    CheckChanges -->|"File changed"| ReloadDialog["Show reload dialog"]
    ReloadDialog -->|"User confirms"| ReloadFile["reloadFile()"]
    ReloadFile --> ClosePE["closePE()"]
    ReloadFile --> OpenPE["openPE()"]
```

Sources: [gui/windows/MainWindow.cpp:443-461](), [gui/windows/MainWindow.cpp:125-207]()

The file monitoring happens every 1000ms (defined by `CHANGE_CHECK_INTERVAL`). When a file change is detected:
1. A dialog asks the user if they want to reload the file
2. If confirmed, the file is closed and reopened
3. The user can choose to remember their decision

## Persistent Settings

The Main Window saves and restores its state and geometry using Qt's settings system:

```mermaid
graph TD
    CEvent["closeEvent()"] --> WritePersistent["writePersistent()"]
    WritePersistent --> QSettings["QSettings.setValue()"]
    
    SEvent["showEvent()"] --> ReadPersistent["readPersistent()"]
    ReadPersistent --> QSettings2["QSettings.value()"]
```

Sources: [gui/windows/MainWindow.cpp:209-231](), [gui/windows/MainWindow.cpp:776-795]()

The saved settings include:
- Window position and size
- Window state (docked widgets arrangement)
- Application configuration settings
- User-defined tags and comments

## User Interface Customization

The Main Window provides several ways to customize the interface:

1. **Font settings** - Separate fonts for hex view, disassembly view, and global interface
2. **Zoom controls** - Keyboard shortcuts for zooming in and out (Ctrl+Wheel, Ctrl++, Ctrl+-)
3. **Visual styles** - Different visual themes for the application

Sources: [gui/windows/MainWindow.cpp:856-909]()

## Integration with External Components

The Main Window integrates with several other windows and components:

| Component | Purpose | Connection |
|-----------|---------|------------|
| DiffWindow | Compares PE files | Connected to PeHandlers |
| SectionAddWindow | Adds new PE sections | Triggered by addSection action |
| SignaturesBrowseWindow | Manages signatures | Connected to signatures list |
| PatternSearchWindow | Searches for byte patterns | Created when needed |
| UserConfigWindow | Configures application | Stores settings |

Sources: [gui/windows/MainWindow.cpp:89-123](), [gui/windows/MainWindow.h:183-233]()

## External File Support

PE-bear supports loading various executable file formats:

- Applications (*.exe)
- Libraries (*.dll)
- Drivers (*.sys)
- Screensavers (*.scr)

Files can be loaded via:
1. Drag and drop onto the main window
2. File > Open menu
3. Command line parameters

Sources: [gui/windows/MainWindow.cpp:529-554](), [gui/windows/MainWindow.cpp:918-931]()

## Version Information

The Main Window displays the application version in its title bar and provides an about dialog with detailed version information. The current version is defined in REbear.h:

```
TITLE "PE-bear"
V_MAJOR 0
V_MINOR 7
V_PATCH 0
V_PATCH_SUB 4
```

Sources: [REbear.h:5-10](), [gui/windows/MainWindow.cpp:797-854]()

## Error Handling

When loading PE files, the Main Window handles various error conditions:

1. File does not exist
2. Invalid or unsupported file type
3. File is too large and must be truncated
4. File is atypical (contains unusual or suspicious structures)

For each error, appropriate warning messages are shown to the user.

Sources: [gui/windows/MainWindow.cpp:986-1069]()

---

# Page: Details View

# Details View

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pe-bear/gui/DetailsTab.cpp](pe-bear/gui/DetailsTab.cpp)
- [pe-bear/gui/GeneralPanel.cpp](pe-bear/gui/GeneralPanel.cpp)

</details>



The Details View is a core component of PE-bear that provides a comprehensive tabbed interface for analyzing Portable Executable (PE) file structure. It allows users to inspect and modify various sections of a PE file through specialized tabs, each displaying different aspects of the file structure with appropriate visualization and editing capabilities.

## Overview

The Details View is implemented as a tabbed widget that serves as the main interface for examining PE file components. It dynamically adjusts its tabs based on the content of the loaded PE file, showing only relevant sections.

```mermaid
graph TD
    subgraph "Details View Component Hierarchy"
        DT["DetailsTab"]
        
        DT --> BasicTabs["Basic Tabs"]
        DT --> DirTabs["Directory Tabs"]
        DT --> UtilityTabs["Utility Tabs"]

        subgraph "Basic Tabs"
            DH["DOS Header"]
            RH["Rich Header"]
            FH["File Header"]
            OH["Optional Header"]
            SH["Section Headers"]
        end

        subgraph "Directory Tabs"
            ID["Imports"]
            ED["Exports"]
            RD["Resources"]
            RLD["Relocations"]
            DD["Debug"]
            SD["Security"]
            TD["TLS"]
            CD["CLR/.NET"]
            BD["Bound Imports"]
            LD["Load Config"]
            XD["Exception"]
            DID["Delay Imports"]
        end

        subgraph "Utility Tabs"
            GV["General"]
            DV["Disasm"]
            SV["Strings"]
        end
    end
```

Sources: [pe-bear/gui/DetailsTab.cpp:77-222]()

## Core Components

The Details View consists of several key components that work together to display PE file information:

### DetailsTab

The `DetailsTab` class is the main container that hosts all views and models. It inherits from `QTabWidget` and `PeViewItem`, providing a tabbed interface customized for PE file analysis.

### Models and Views

Each tab in the Details View follows the Model-View pattern:

1. **Models** - Classes that read and format PE file data
2. **Views** - UI components that display the data from models

```mermaid
flowchart TD
    PEH["PeHandler"] --> DT["DetailsTab"]
    
    DT --> Models["Models"]
    DT --> Views["Views"]
    
    subgraph "Models"
        DM["DosHdrTableModel"]
        RM["RichHdrTreeModel"]
        FM["FileHdrTreeModel"]
        OM["OptionalHdrTreeModel"]
        SM["SecHdrsTreeModel"]
        SDM["SecDiagramModel"]
        DIM["DisasmModel"]
        IM["ImportsTreeModel"]
        IFM["ImportedFuncModel"]
        EM["ExportsTreeModel"]
        EFM["ExportedFuncTreeModel"]
        RSM["ResourcesTreeModel"]
        RLM["RelocsTreeModel"]
        PM["PackersTableModel"]
    end
    
    subgraph "Views"
        DHV["DosHdrTree"]
        RHV["RichHdrTree"]
        FHV["FileHdrTree"]
        OHV["OptionalHdrTree"]
        SHV["SecHdrTreeView"]
        SDV["SectionsDiagram"]
        DIV["DisasmView"]
        IV["ImportsView"]
        EV["ExportsView"]
        RSV["ResourcesView"]
        RLV["RelocsView"]
        GV["GeneralPanel"]
    end
    
    Models --> Views
```

Sources: [pe-bear/gui/DetailsTab.cpp:9-47](), [pe-bear/gui/DetailsTab.cpp:68-75](), [pe-bear/gui/DetailsTab.cpp:102-147]()

## Tab Types

The Details View contains several categories of tabs:

### 1. Basic Structure Tabs

Always present, showing fundamental PE file structure:

- **DOS Header** - MS-DOS header information
- **Rich Header** (optional) - Microsoft-specific build information
- **File Header** - COFF File Header information
- **Optional Header** - Optional PE header information
- **Section Headers** - PE section table with raw and virtual diagrams

### 2. Data Directory Tabs

Dynamically displayed based on the PE file content:

- **Imports** - Import directory information
- **Exports** - Export directory information
- **Resources** - Resource directory structure
- **Relocations** - Base relocation information
- **TLS** - Thread Local Storage information
- **Debug** - Debug directory information
- **Security** - Security certificate information
- **Load Config** - Load configuration directory
- **Bound Imports** - Bound import directory
- **Delay Imports** - Delay load import tables
- **Exception** - Exception handling information
- **.NET Header** - CLR runtime header information

### 3. Utility Tabs

Provide additional analysis capabilities:

- **General** - File metadata and signature detection
- **Disasm** - Disassembly view
- **Strings** - String extraction results

Sources: [pe-bear/gui/DetailsTab.cpp:198-206](), [pe-bear/gui/DetailsTab.cpp:150-196]()

## Dynamic Tab Management

The Details View dynamically adjusts its tabs based on the PE file content:

```mermaid
flowchart TD
    Load["Load PE File"] --> CheckDirs["Check Data Directories"]
    
    CheckDirs --> HasRichHdr{"Has Rich Header?"}
    HasRichHdr -- "Yes" --> AddRichTab["Add Rich Header Tab"]
    HasRichHdr -- "No" --> RemoveRichTab["Remove Rich Header Tab"]
    
    CheckDirs --> ForEachDir["For Each Directory"]
    
    ForEachDir --> DirExists{"Directory Exists?"}
    DirExists -- "Yes" --> TabExists{"Tab Exists?"}
    DirExists -- "No" --> TabExists2{"Tab Exists?"}
    
    TabExists -- "No" --> AddTab["Add Directory Tab"]
    TabExists -- "Yes" --> NoAction["No Action"]
    
    TabExists2 -- "Yes" --> RemoveTab["Remove Directory Tab"]
    TabExists2 -- "No" --> NoAction2["No Action"]
    
    AddTab --> ShiftTabs["Shift Tab Indices"]
    RemoveTab --> ShiftTabs2["Shift Tab Indices"]
```

Sources: [pe-bear/gui/DetailsTab.cpp:475-565]()

## General Panel

The General Panel provides overview information about the PE file, displayed in a separate tab:

- **File Information** - Basic metadata like path, size, and whether the file is truncated
- **Hashes** - Various cryptographic hashes (MD5, SHA1, SHA256)
- **Checksums** - PE checksum and other header values
- **Signatures** - Information about detected packers or other signatures

The panel supports resizing the PE file by modifying the file size or alignment unit values.

Sources: [pe-bear/gui/GeneralPanel.cpp:192-245](), [pe-bear/gui/GeneralPanel.cpp:22-190]()

## Directory Views

Each data directory is displayed in a specialized view with appropriate visualization:

### Sections View

The Sections view combines a tree view of section headers with interactive diagrams showing raw and virtual section layouts.

### Imports & Exports

Import and Export views show hierarchical tree views with functions and libraries, supporting in-place editing and adding new entries.

### Resources

The Resources view displays a hierarchical tree with detailed information about each resource entry.

Sources: [pe-bear/gui/DetailsTab.cpp:123-147](), [pe-bear/gui/DetailsTab.cpp:150-196]()

## Actions and Toolbars

The Details View provides specialized toolbars for common operations:

### Sections Toolbar

- **Add a section** - Creates a new PE section
- **Copy virtual to raw** - Adjusts raw section layout to match virtual layout
- **Resize to fit sections** - Changes file/image size to match section boundaries

### Imports Toolbar

- **Add a library** - Adds a new import library
- **Add a function** - Adds a function to an existing import library
- **Add imports via wizard** - Opens a wizard for adding multiple imports

Sources: [pe-bear/gui/DetailsTab.cpp:403-443](), [pe-bear/gui/DetailsTab.cpp:230-352]()

## Data Flow

```mermaid
flowchart LR
    PE["PE File"] --> PEFile["PEFile Parser"]
    PEFile --> PeHandler["PeHandler"]
    PeHandler --> Models["Tree Models"]
    Models --> Views["Tree Views"]
    Views --> User["User Interface"]
    
    User -- "Edit" --> Models
    Models -- "Modify" --> PeHandler
    PeHandler -- "Update" --> PEFile
    PEFile -- "Write" --> PE
```

The Details View follows a classic Model-View pattern where:
1. The PE file is parsed by the bearparser library
2. The `PeHandler` manages access to the parsed data
3. Specialized models format and present data for each PE component
4. Tree views display the models with appropriate visualization
5. User edits flow back through the same path to modify the PE file

Sources: [pe-bear/gui/DetailsTab.cpp:9-47](), [pe-bear/gui/DetailsTab.cpp:77-222]()

## Integration with Other PE-bear Components

The Details View is a central component that interacts with several other PE-bear systems:

- **Hex View** - Synchronized with Details View selections
- **Pattern Search** - Results can be viewed in the Details View
- **Strings Extraction** - Results appear in the Strings tab
- **File Comparison** - Can compare elements shown in the Details View

For more information about the main application window that hosts the Details View, see [Main Window](#4.1).

---

# Page: Pattern Search

# Pattern Search

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pe-bear/base/threads/SignFinderThread.cpp](pe-bear/base/threads/SignFinderThread.cpp)
- [pe-bear/base/threads/SignFinderThread.h](pe-bear/base/threads/SignFinderThread.h)
- [pe-bear/gui/DarkStyle.h](pe-bear/gui/DarkStyle.h)
- [pe-bear/gui/windows/MainWindow.cpp](pe-bear/gui/windows/MainWindow.cpp)
- [pe-bear/gui/windows/MainWindow.h](pe-bear/gui/windows/MainWindow.h)
- [pe-bear/gui/windows/PatternSearchWindow.cpp](pe-bear/gui/windows/PatternSearchWindow.cpp)
- [pe-bear/gui/windows/PatternSearchWindow.h](pe-bear/gui/windows/PatternSearchWindow.h)

</details>



The Pattern Search feature in PE-bear allows users to search for specific byte patterns (also known as signatures) within PE files. This functionality is useful for identifying known code sequences, locating specific data structures, or finding potential malware signatures.

## Purpose

Pattern Search provides a way to find specific byte sequences within a PE file, supporting wildcards for flexible matching. The feature operates in a background thread to maintain UI responsiveness during potentially lengthy searches of large files.

## User Interface

The Pattern Search window is a modal dialog that allows users to:

1. Enter a hexadecimal pattern to search for (with optional wildcards)
2. Specify a starting offset for the search
3. Monitor search progress
4. View and navigate through search results

![Pattern Search Window](screenshot.png)

```mermaid
classDiagram
    class PatternSearchWindow {
        +exec()
        -fetchSignature()
        -onSearchClicked()
        -matchesFound()
        -onProgressUpdated()
        -onSearchStarted()
        -patternEdit: QLineEdit
        -startOffsetBox: HexSpinBox
        -progressBar: QProgressBar
        -searchButton: QPushButton
    }
    
    class QDialog {
    }
    
    PatternSearchWindow --|> QDialog
```

Sources: [pe-bear/gui/windows/PatternSearchWindow.h:12-67](), [pe-bear/gui/windows/PatternSearchWindow.cpp:3-125]()

## Workflow

The search process follows these steps:

```mermaid
flowchart TD
    A["User opens Pattern Search window"] --> B["User enters hex pattern and starting offset"]
    B --> C["User clicks Search button"]
    C --> D["SignFinderThread searches for pattern in background"]
    D --> E{"Pattern found?"}
    E -- Yes --> F["Match highlighted in PE-bear"]
    F --> G{"Search for more?"}
    G -- Yes --> H["Continue search from next position"]
    H --> D
    G -- No --> I["Search complete"]
    E -- No --> I
```

Sources: [pe-bear/gui/windows/PatternSearchWindow.cpp:48-83](), [pe-bear/gui/windows/PatternSearchWindow.cpp:96-124]()

## Components and Architecture

The Pattern Search feature is implemented through several cooperating components:

```mermaid
flowchart LR
    subgraph "GUI Layer"
        A["PatternSearchWindow"]
    end
    
    subgraph "Thread Management"
        B["SignFinderThreadManager"]
        C["SignFinderThread"]
    end
    
    subgraph "Data Layer"
        D["MatchesCollection"]
        E["PE File Buffer"]
    end
    
    A <--> B
    B --> C
    C --> D
    C --> E
```

1. **PatternSearchWindow**: The UI dialog for pattern input and displaying results
2. **SignFinderThreadManager**: Manages the search thread lifecycle
3. **SignFinderThread**: Performs the actual pattern matching in a background thread
4. **MatchesCollection**: Stores the results of the search
5. **PE File Buffer**: The raw content of the PE file being searched

Sources: [pe-bear/gui/windows/PatternSearchWindow.h:12-67](), [pe-bear/base/threads/SignFinderThread.h:28-142]()

## Pattern Format

Patterns are specified in hexadecimal with optional wildcards. The format requirements are:

- Byte values are represented as two hexadecimal digits (00-FF)
- The wildcard `??` represents any byte value
- Bytes can be separated by spaces
- Example: `55 8B ?? 8B 45 0C` (searches for this pattern with any value in the third byte)

A regular expression validator ensures the pattern adheres to the expected format:

```
QRegularExpressionValidator *validator = new QRegularExpressionValidator(QRegularExpression("([0-9A-Fa-f\\?]{0,2} {0,1})*"), this);
```

Sources: [pe-bear/gui/windows/PatternSearchWindow.cpp:17-19]()

## Implementation Details

### Threading Model

The Pattern Search feature uses a background thread to avoid blocking the UI:

```mermaid
sequenceDiagram
    participant PatternSearchWindow
    participant SignFinderThreadManager
    participant SignFinderThread
    participant MatchesCollection
    
    PatternSearchWindow->>PatternSearchWindow: onSearchClicked()
    PatternSearchWindow->>SignFinderThreadManager: loadSignature()
    PatternSearchWindow->>SignFinderThreadManager: setStartOffset()
    PatternSearchWindow->>SignFinderThreadManager: recreateThread()
    SignFinderThreadManager->>SignFinderThread: create
    SignFinderThread->>SignFinderThread: run()
    SignFinderThread->>SignFinderThread: findInBuffer()
    SignFinderThread->>SignFinderThread: findPackerSign()
    SignFinderThread->>MatchesCollection: addFoundPackers()
    SignFinderThread-->>PatternSearchWindow: gotMatches signal
    PatternSearchWindow->>PatternSearchWindow: matchesFound()
    PatternSearchWindow->>PatternSearchWindow: Display results
```

Key aspects of the implementation:

1. **Thread Creation**: When the search button is clicked, the `PatternSearchWindow` creates a `SignFinderThreadManager` if needed
2. **Pattern Parsing**: The input pattern is parsed into a binary signature format
3. **Background Search**: The actual search is performed in a `SignFinderThread`
4. **Progress Updates**: The thread emits progress updates which are displayed in the UI
5. **Result Handling**: When matches are found, they are highlighted in the PE-bear interface

Sources: [pe-bear/base/threads/SignFinderThread.cpp:3-82](), [pe-bear/gui/windows/PatternSearchWindow.cpp:48-83]()

### Integration with PE-bear

The Pattern Search feature is integrated with PE-bear's main interface:

1. It can be accessed via the "Find signature" action in the context menu
2. Results are highlighted in the hex view
3. The search can be continued from the current position to find more matches

Sources: [pe-bear/gui/windows/MainWindow.cpp:276-277](), [pe-bear/gui/windows/MainWindow.h:62]()

## Search Continuation

When a match is found, the user is given the option to continue searching from the next position. This is implemented by:

1. Setting the new starting offset to be just after the current match
2. Re-creating the search thread with the new offset
3. Continuing the search process

Sources: [pe-bear/gui/windows/PatternSearchWindow.cpp:122-123]()

## Error Handling

The Pattern Search feature includes error handling for:

1. Invalid patterns that cannot be parsed
2. Searches that reach the end of the file
3. Searches that yield no results

Appropriate messages are displayed to the user in each case.

Sources: [pe-bear/gui/windows/PatternSearchWindow.cpp:69-71](), [pe-bear/gui/windows/PatternSearchWindow.cpp:99-102]()

---

# Page: Localization

# Localization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Language/PE-bear.ts](Language/PE-bear.ts)
- [Language/zh_CN/PELanguage.qm](Language/zh_CN/PELanguage.qm)
- [SIG.txt](SIG.txt)
- [pe-bear/base/MainSettings.cpp](pe-bear/base/MainSettings.cpp)
- [pe-bear/base/MainSettings.h](pe-bear/base/MainSettings.h)
- [pe-bear/gui/followable_table/OffsetedView.h](pe-bear/gui/followable_table/OffsetedView.h)
- [pe-bear/gui/windows/UserConfigWindow.cpp](pe-bear/gui/windows/UserConfigWindow.cpp)
- [pe-bear/gui/windows/UserConfigWindow.h](pe-bear/gui/windows/UserConfigWindow.h)
- [pe-bear/main.cpp](pe-bear/main.cpp)

</details>



This page documents the localization system in PE-bear, explaining how the application handles multiple languages, where translation files are stored, and the process for adding new translations. 

## Overview

PE-bear uses Qt's internationalization framework to provide a multilingual user interface. The application can automatically select the system language or use a user-specified language preference that persists between sessions.

```mermaid
graph TD
    User([User]) --> ConfigWindow["UserConfigWindow"]
    ConfigWindow --> Settings["MainSettings"]
    Settings --> MainApp["Application Startup"]
    MainApp --> Translator["QTranslator"]
    Translator --> TransFiles["Translation Files (.qm)"]
    Translator --> UI["Translated User Interface"]
    UI --> User
```

Sources: `main.cpp`, `base/MainSettings.h`, `base/MainSettings.cpp`, `gui/windows/UserConfigWindow.cpp`

## Translation Files and Structure

PE-bear's translation system is organized into the following structure:

1. **Source Translation File**: `Language/PE-bear.ts` - XML-based template containing all translatable strings
2. **Compiled Translation Files**: `Language/[language_code]/PELanguage.qm` - Binary translation files used at runtime

The language code follows standard locale format (e.g., "zh_CN" for Simplified Chinese).

A typical translation entry in the source file looks like:

```xml
<context>
    <name>AddressInputDialog</name>
    <message>
        <location filename="../pe-bear/pe-bear/pe-bear/gui_base/AddressInputDialog.cpp" line="12"/>
        <source>Go to address</source>
        <translation type="unfinished"></translation>
    </message>
</context>
```

Sources: `Language/PE-bear.ts`, `Language/zh_CN/PELanguage.qm`

## Language Loading Process

The language loading process occurs during application startup in the main function:

```mermaid
flowchart TD
    Start([Application Start]) --> ReadSettings["Read language setting"]
    ReadSettings --> CheckLanguage{"Language specified?"}
    CheckLanguage -- No --> GetSystemLanguage["Use system locale"]
    CheckLanguage -- Yes --> BuildPath["Build path to .qm file"]
    GetSystemLanguage --> BuildPath
    BuildPath --> TryLoad["Try loading translation file"]
    TryLoad --> CheckSuccess{"Load successful?"}
    CheckSuccess -- Yes --> InstallTranslator["Install translator to application"]
    CheckSuccess -- No --> SetDefault["Reset to default language"]
    InstallTranslator --> FinishStartup([Continue startup])
    SetDefault --> FinishStartup
```

The implementation checks for translation files in two locations:
1. The application directory
2. The user data directory

Sources: `main.cpp:37-51`

## Language Configuration

Users can select their preferred language through the settings dialog. The process is handled by the `UserConfigWindow` class.

```mermaid
classDiagram
    class MainSettings {
        +QString language
        +static const QString languageDir
        +readPersistent()
        +writePersistent()
    }
    
    class UserConfigWindow {
        -QComboBox languageEdit
        -MainSettings* settings
        +loadAvailableTranslations()
        +getLanguageIndex()
        -onOkClicked()
    }
    
    UserConfigWindow --> MainSettings : uses
```

When a user changes the language, the application notifies them that a restart is required for the change to take effect:

```mermaid
sequenceDiagram
    actor User
    participant UI as Settings UI
    participant Config as UserConfigWindow
    participant Settings as MainSettings
    
    User->>UI: Open settings dialog
    UI->>Config: Show dialog
    Config->>Config: loadAvailableTranslations()
    User->>UI: Select new language
    User->>UI: Click "Save"
    UI->>Config: onOkClicked()
    Config->>Settings: Update language setting
    Config->>Settings: writePersistent()
    Config->>User: Display restart notification
```

Sources: `gui/windows/UserConfigWindow.cpp:37-47`, `gui/windows/UserConfigWindow.cpp:83-98`, `gui/windows/UserConfigWindow.cpp:152-174`

## Implementation Details

### Translation Initialization

The translation mechanism is initialized in the `main()` function:

```cpp
// Load language file
QTranslator translator;
QString currLanguage = mainSettings.language;
if (currLanguage.length() == 0) {
    currLanguage = QLocale::system().name();
}
QString trPath = QDir::separator() + MainSettings::languageDir + QDir::separator() + 
                  currLanguage + QDir::separator() + "PELanguage.qm";
if (translator.load(QCoreApplication::applicationDirPath() + trPath) 
    || translator.load(mainSettings.userDataDir() + trPath))
{
    app.installTranslator(&translator);
    mainSettings.language = currLanguage;
} else {
    mainSettings.language = ""; //reset to default
}
```

This code checks if a language is specified in settings, falls back to the system locale if not, and attempts to load the appropriate translation file.

Sources: `main.cpp:37-51`

### Settings Persistence

The language preference is persisted using Qt's `QSettings` mechanism:

```cpp
// In MainSettings::readPersistent()
this->language = settings.value("language", false).toString();

// In MainSettings::writePersistent()
settings.setValue("language", this->language);
```

The language setting is stored along with other application preferences.

Sources: `base/MainSettings.cpp:109`, `base/MainSettings.cpp:125`

### Available Languages Detection

PE-bear scans for available language directories at runtime to populate the language dropdown in settings:

```cpp
int UserConfigWindow::loadAvailableTranslations(const QString &rootDir)
{
    languageEdit.clear();
    languageEdit.insertItem(0, tr("en_US (default)"));

    int cntr = 0;
    QString dir = rootDir + QDir::separator() + MainSettings::languageDir;
    QDirIterator iter(dir, QDir::Dirs | QDir::NoDotAndDotDot);
    while(iter.hasNext()) {
        cntr++;
        QString item = iter.next();
        QFileInfo f(item);
        languageEdit.insertItem(1, f.baseName());
    }
    return cntr;
}
```

This method checks both the application directory and user data directory for language folders.

Sources: `gui/windows/UserConfigWindow.cpp:83-98`

## Adding New Translations

To add a new translation to PE-bear:

1. Create a subdirectory in the `Language` folder with the appropriate language code (e.g., `fr_FR` for French)
2. Place a compiled `PELanguage.qm` file in this directory
3. The language will automatically appear in the settings dialog the next time the application launches

No code changes are required to add new languages as the system dynamically detects available translation files.

Sources: `gui/windows/UserConfigWindow.cpp:83-98`, `main.cpp:37-51`

## Translation in Code

Throughout the codebase, translatable strings are marked using Qt's `tr()` function:

```cpp
setWindowTitle(tr("Configure..."));
uddDirLabel.setText(tr("User Data Directory: "));
languageLabel.setText(tr("Language"));
```

These strings are automatically collected into the translation source file and can be translated without modifying the original code.

Sources: `gui/windows/UserConfigWindow.cpp:25-39`

---

# Page: Settings and Configuration

# Settings and Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pe-bear/REbear.h](pe-bear/REbear.h)
- [pe-bear/base/MainSettings.cpp](pe-bear/base/MainSettings.cpp)
- [pe-bear/base/MainSettings.h](pe-bear/base/MainSettings.h)
- [pe-bear/gui/windows/UserConfigWindow.cpp](pe-bear/gui/windows/UserConfigWindow.cpp)
- [pe-bear/gui/windows/UserConfigWindow.h](pe-bear/gui/windows/UserConfigWindow.h)
- [pe-bear/main.cpp](pe-bear/main.cpp)

</details>



This document provides a detailed overview of the settings and configuration system in PE-bear. It covers how user preferences are stored, managed, and accessed throughout the application. The settings system allows users to customize the application's behavior, appearance, and functionality to suit their needs.

For information about the user interface components that display these settings, see [User Interface](#4).

## Configuration Architecture

PE-bear implements a multi-layered settings system that separates different types of configuration options into specialized classes. The system uses Qt's persistent storage mechanisms to save user preferences across application sessions.

```mermaid
classDiagram
    class MainSettings {
        +QString userDataDir
        +bool autoSaveTags
        +t_reload_mode autoReloadOnFileChange
        +bool followOnClick
        +QString language
        +readPersistent()
        +writePersistent()
    }
    
    class GuiSettings {
        +HexViewSettings hexVSettings
        +DisasmViewSettings disasmVSettings
        +QFont defaultGlobalFont
        +QMap nameToStyle
        +readPersistent()
        +writePersistent()
        +resetFontsToDefaults()
        +setStyleByName()
    }
    
    class ColorSettings {
        +QColor rawColor
        +QColor rvaColor
        +QColor vaColor
        +QColor flagsColor
        +addrTypeToColor()
    }
    
    class UserConfigWindow {
        +setMainSettings()
        +getReloadMode()
        +refreshSettingsView()
    }
    
    MainSettings "1" -- "1" UserConfigWindow : configures
    GuiSettings "1" -- "*" QApplication : applies to
    ColorSettings -- GuiSettings : used by
```

Sources: [base/MainSettings.h:373-423](), [base/MainSettings.cpp:17-132](), [gui/windows/UserConfigWindow.h:21-58]()

## Primary Settings Components

PE-bear's settings system is composed of three main components:

1. **MainSettings** - Core application settings (reload behavior, user directories)
2. **GuiSettings** - User interface appearance settings (fonts, styles)
3. **ColorSettings** - Color scheme for different application elements

The settings are initialized during application startup in main.cpp and are accessible throughout the application lifecycle.

```mermaid
flowchart TD
    A["Application Start"] --> B["Load MainSettings"]
    B --> C["Read Persistent Settings"]
    C --> D["Apply Language Settings"]
    D --> E["Load User Interface"]
    E --> F["Apply Style Settings"]
    F --> G["Display Main Window"]
    H["UserConfigWindow"] --> I["Edit Settings"]
    I --> J["Save Persistent Settings"]
    J --> K["Apply Changes"]
    
    subgraph "Settings Storage"
        L["QSettings\n(PE-bear registry/config)"]
    end
    
    C -.-> L
    J -.-> L
```

Sources: [main.cpp:33-36](), [base/MainSettings.cpp:100-130]()

## User Configurable Options

The following table outlines the primary user-configurable settings available in PE-bear:

| Setting Category | Setting Name | Description | Default Value | Source |
|-----------------|--------------|-------------|---------------|--------|
| Application | User Data Directory | Directory for user data files | "" (empty) | [base/MainSettings.h:399-400]() |
| Application | Auto Save Tags | Whether to auto-save tags | true | [base/MainSettings.h:405-406]() |
| Application | Reload on File Change | How to handle external file changes | RELOAD_ASK | [base/MainSettings.h:408-409]() |
| Application | Follow On Click | Navigation behavior | false | [base/MainSettings.h:396-397]() |
| Interface | Language | UI language | System locale | [main.cpp:39-51]() |
| Interface | Style | UI style theme | System default | [base/MainSettings.cpp:63-95]() |
| Interface | Fonts | Font settings for different views | System dependent | [base/MainSettings.h:258-266]() |

Sources: [base/MainSettings.h:373-423](), [gui/windows/UserConfigWindow.cpp:22-111]()

## Settings Storage and Persistence

PE-bear uses Qt's `QSettings` framework to store user preferences persistently. Settings are saved to platform-specific locations:

- **Windows**: Registry under `HKEY_CURRENT_USER\Software\PE-bear`
- **macOS**: Property list file at `~/Library/Preferences/PE-bear.plist`
- **Linux**: INI file at `~/.config/PE-bear/PE-bear.conf`

The `readPersistent()` and `writePersistent()` methods handle loading and saving settings:

```mermaid
sequenceDiagram
    participant App as "PE-bear Application"
    participant MS as "MainSettings"
    participant GS as "GuiSettings"
    participant QS as "QSettings (Storage)"
    
    App->>MS: readPersistent()
    MS->>QS: value("AutoSaveTags")
    MS->>QS: value("AutoReloadOnChage")
    MS->>QS: value("UDD")
    MS->>QS: value("language")
    QS-->>MS: Return stored values
    
    App->>GS: readPersistent()
    GS->>QS: value("globalFont")
    GS->>QS: value("hexFont")
    GS->>QS: value("disasmFont")
    GS->>QS: value("style")
    QS-->>GS: Return stored values
    
    Note over App,QS: When settings change
    
    App->>MS: writePersistent()
    MS->>QS: setValue("AutoSaveTags", value)
    MS->>QS: setValue("AutoReloadOnChage", value)
    MS->>QS: setValue("UDD", value)
    MS->>QS: setValue("language", value)
    
    App->>GS: writePersistent()
    GS->>QS: setValue("globalFont", value)
    GS->>QS: setValue("hexFont", value)
    GS->>QS: setValue("disasmFont", value)
    GS->>QS: setValue("style", value)
```

Sources: [base/MainSettings.cpp:100-206](), [main.cpp:33-36]()

## File Reload Settings

PE-bear provides options for how to handle external file changes, which is particularly important for analysis workflows where files might be modified by other tools:

```mermaid
flowchart TD
    A["File Changed\nExternally"] --> B{"Check Reload Mode"}
    B -->|"RELOAD_ASK"| C["Prompt User"]
    B -->|"RELOAD_IGNORE"| D["Ignore Changes"]
    B -->|"RELOAD_AUTO"| E["Reload File"]
    C -->|"Yes"| E
    C -->|"No"| D
```

The reload mode is defined as an enumeration in MainSettings:

```cpp
typedef enum _reload_mode {
    RELOAD_ASK = 0,
    RELOAD_IGNORE = 1,
    RELOAD_AUTO = 2,
    RELOAD_MODES_COUNT
} t_reload_mode;
```

Sources: [base/MainSettings.h:363-368](), [gui/windows/UserConfigWindow.cpp:49-56]()

## User Interface for Configuration

PE-bear provides a dedicated configuration window (`UserConfigWindow`) for modifying settings. This window is accessible from the main application interface.

The configuration window allows users to modify:
- User data directory
- Language selection
- Auto-save tags behavior
- File reload behavior

```mermaid
flowchart TD
    A["UserConfigWindow"] --> B["User Data Directory Setting"]
    A --> C["Language Selection"]
    A --> D["Auto-save Tags Option"]
    A --> E["File Reload Behavior"]
    
    B --> F["Directory Validation"]
    C --> G["Language File Loading"]
    
    F --> H["Invalid Directory\nHighlight"]
    G --> I["Translation\nApplication"]
    
    subgraph "Save Process"
        J["Save Button"] --> K["Update Settings Object"]
        K --> L["Write to Persistent Storage"]
        L --> M["Apply Changes"]
        M --> N["Notify if Restart Required"]
    end
```

Sources: [gui/windows/UserConfigWindow.cpp:22-193](), [gui/windows/UserConfigWindow.h:21-58]()

## Language Configuration

PE-bear supports localization through its language settings system. Translations are stored in `.qm` files in a language-specific subdirectory.

The language configuration process:

1. Language selection in the settings UI
2. Loading of appropriate translation file
3. Application of translations to the UI
4. Persistence of language preference

Language files are sought in two locations:
- Application directory: `<app_dir>/Language/<lang>/PELanguage.qm`
- User data directory: `<user_data_dir>/Language/<lang>/PELanguage.qm`

```mermaid
flowchart TD
    A["Language Setting"] --> B{"Translation File\nExists?"}
    B -->|"Yes"| C["Load Translation"]
    B -->|"No"| D["Use Default (English)"]
    C --> E["Apply to Application"]
    D --> E
    
    F["Change Language"] --> G["Save Setting"]
    G --> H["Notify User of\nRequired Restart"]
```

Sources: [main.cpp:37-51](), [gui/windows/UserConfigWindow.cpp:134-174]()

## Color Configuration

PE-bear uses a `ColorSettings` class to manage color schemes for different elements of the application:

- Raw addresses (defaulted to green)
- RVA addresses (defaulted to blue)
- VA addresses (defaulted to purple)
- Flags backgrounds
- Data directory displays

These colors are defined in the `REbear.h` file with default values and can be applied via Qt stylesheets.

Sources: [REbear.h:12-27](), [base/MainSettings.h:13-124](), [base/MainSettings.cpp:17-49]()

## Style Settings

PE-bear supports multiple UI styles, including a dark mode. The style system allows:

- Setting style by name
- Detecting system dark mode
- Applying custom stylesheets
- Resetting to default styles

The style selection affects the entire application appearance and is persistently stored.

```mermaid
flowchart TD
    A["Style Selection"] --> B{"Dark Mode\nDetected?"}
    B -->|"Yes"| C["Apply Dark Style"]
    B -->|"No"| D["Apply Selected Style"]
    C --> E["Update UI"]
    D --> E
    
    F["Default Style"] --> G["System Default Style"]
    G --> E
    
    H["Custom Style"] --> I["Apply Custom Stylesheet"]
    I --> E
```

Sources: [base/MainSettings.cpp:63-96](), [base/MainSettings.cpp:165-206]()

## Programmatic Access to Settings

Throughout the PE-bear codebase, components access settings through the `MainSettings` and `GuiSettings` objects. The settings objects emit signals when values change, allowing components to update accordingly.

Key methods for accessing settings:

- `mainSettings.userDataDir()` - Get the user data directory
- `mainSettings.isAutoSaveTags()` - Check auto-save setting
- `mainSettings.isReloadOnFileChange()` - Get file reload behavior
- `guiSettings.getHexViewFont()` - Get the hex view font
- `guiSettings.setStyleByName()` - Change the UI style

Sources: [base/MainSettings.h:388-423](), [main.cpp:57]()

---

# Page: Build System

# Build System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CMakeLists.txt](CMakeLists.txt)
- [build.sh](build.sh)
- [build_qt4.sh](build_qt4.sh)
- [build_qt5.sh](build_qt5.sh)
- [build_qt6.sh](build_qt6.sh)
- [disasm/CMakeLists.txt](disasm/CMakeLists.txt)
- [pe-bear/CMakeLists.txt](pe-bear/CMakeLists.txt)
- [pe-bear/gui/GeneralPanel.h](pe-bear/gui/GeneralPanel.h)

</details>



This document provides a comprehensive overview of the PE-bear build system, which is based on CMake. It covers the build configuration, dependencies, and instructions for building the application across different platforms and with different Qt versions. For information about dependencies specifically, see [Dependencies](#5.1).

## 1. CMake Structure

PE-bear uses CMake as its build system. The project has a hierarchical CMake structure with a main CMakeLists.txt file at the root level and additional CMakeLists.txt files in subdirectories.

```mermaid
graph TD
    subgraph "Root CMake"
        RootCMake["CMakeLists.txt"]
    end
    
    subgraph "Component CMakes"
        PeBearCMake["pe-bear/CMakeLists.txt"]
        BearParserCMake["bearparser/parser/CMakeLists.txt"]
        SigFinderCMake["sig_finder/sig_finder/CMakeLists.txt"]
        DisasmCMake["disasm/CMakeLists.txt"]
        CapstoneCMake["capstone/CMakeLists.txt"]
    end
    
    RootCMake --> PeBearCMake
    RootCMake --> BearParserCMake
    RootCMake --> SigFinderCMake
    RootCMake --> DisasmCMake
    RootCMake --> CapstoneCMake
```

The root CMakeLists.txt sets up the project and defines paths to all dependencies, while each component's CMakeLists.txt handles the building of that specific component.

Sources: [CMakeLists.txt:1-96](), [pe-bear/CMakeLists.txt:1-360](), [disasm/CMakeLists.txt:1-79]()

## 2. Dependencies Management

PE-bear has several dependencies that are built as part of the project:

```mermaid
graph LR
    PEBear["PE-bear"] --> BearParser["bearparser"]
    PEBear --> SigFinder["sig_finder"]
    PEBear --> Disasm["libdisasm"]
    Disasm --> Capstone["capstone"]
    Disasm --> BearParser
    PEBear --> Qt["Qt Framework"]
```

The root CMakeLists.txt defines modules for each dependency:

```
set ( M_SIGFIND "sig_finder/sig_finder" )
set ( M_BEARPARSER "bearparser/parser" )
set ( M_DISASM "disasm" )
set ( M_CAPSTONE "capstone" )
```

Each dependency is added as a subdirectory and built before PE-bear. Dependencies between components are established with CMake's `add_dependencies` command:

```
add_dependencies(libdisasm bearparser capstone)
add_dependencies(PE-bear bearparser sig_finder libdisasm capstone)
```

Sources: [CMakeLists.txt:4-9](), [CMakeLists.txt:78-89](), [CMakeLists.txt:93-95]()

## 3. Qt Version Support

PE-bear supports multiple Qt versions (4, 5, and 6) through CMake options. The build system automatically selects the appropriate Qt commands based on the Qt version being used.

```mermaid
flowchart TD
    BuildProcess["Build Process"]
    
    BuildProcess --> CheckQtVersion{"Check Qt Version"}
    
    CheckQtVersion -->|"USE_QT4=ON"| Qt4["Use Qt4"]
    CheckQtVersion -->|"USE_QT5=ON"| Qt5["Use Qt5"]
    CheckQtVersion -->|"Both OFF"| Qt6["Use Qt6"]
    
    Qt4 --> Qt4Commands["qt4_add_resources\nqt4_wrap_cpp"]
    Qt5 --> Qt5Commands["qt5_add_resources\nqt5_wrap_cpp"]
    Qt6 --> Qt6Commands["qt_add_resources\nqt_wrap_cpp"]
    
    Qt4Commands --> LinkQt4["Link Qt4 Libraries"]
    Qt5Commands --> LinkQt5["Link Qt5 Libraries"]
    Qt6Commands --> LinkQt6["Link Qt6 Libraries"]
```

The CMake code for Qt version selection:

```cmake
if(USE_QT4)
    # Qt4 specific commands
elseif(USE_QT5)
    # Qt5 specific commands
else()
    # Qt6 specific commands
endif()
```

Sources: [CMakeLists.txt:10-12](), [pe-bear/CMakeLists.txt:21-34](), [pe-bear/CMakeLists.txt:268-279](), [pe-bear/CMakeLists.txt:325-329]()

## 4. Build Scripts

PE-bear provides shell scripts to simplify the build process for different Qt versions:

| Script | Purpose |
|--------|---------|
| build.sh | Entry point that calls build_qt6.sh |
| build_qt4.sh | Builds PE-bear with Qt4 |
| build_qt5.sh | Builds PE-bear with Qt5 |
| build_qt6.sh | Builds PE-bear with Qt6 |

Each script follows a similar pattern:
1. Check if the required Qt version is installed
2. Check if CMake is installed
3. Create a build directory
4. Run CMake with appropriate options
5. Build the project

Example from build_qt5.sh:
```bash
mkdir build_qt5
cd build_qt5
cmake -DUSE_QT5=ON -DCMAKE_INSTALL_PREFIX:PATH=$(pwd) ..
cmake --build . --target install
make
```

Sources: [build.sh:1-3](), [build_qt4.sh:1-40](), [build_qt5.sh:1-44](), [build_qt6.sh:1-43]()

## 5. Source File Organization

The PE-bear source files are organized into logical groups in the CMakeLists.txt file. This helps with project navigation and Visual Studio solution organization.

```mermaid
graph TD
    subgraph "Source Groups"
        Base["base/ - Core functionality"]
        GUI["gui/ - GUI components"]
        PEModels["gui/pe_models/ - PE data models"]
        Windows["gui/windows/ - Application windows"]
        GuiBase["gui_base/ - Base GUI classes"]
    end
    
    SourceFiles["Source Files"] --> Base
    SourceFiles --> GUI
    SourceFiles --> PEModels
    SourceFiles --> Windows
    SourceFiles --> GuiBase
```

The source file groups are defined using `SOURCE_GROUP` commands in the CMakeLists.txt file:

```cmake
SOURCE_GROUP("Source Files\\base" FILES ${pebear_base_srcs} )
SOURCE_GROUP("Source Files\\gui" FILES ${pebear_gui_srcs} )
SOURCE_GROUP("Source Files\\gui\\pe_models" FILES ${pebear_gui_pe_mod_srcs} )
SOURCE_GROUP("Source Files\\gui\\windows" FILES ${pebear_windows_srcs} )
SOURCE_GROUP("Source Files\\gui_base" FILES ${pebear_gui_base_srcs} )
```

Sources: [pe-bear/CMakeLists.txt:40-264](), [pe-bear/CMakeLists.txt:281-292]()

## 6. Platform-Specific Configuration

The build system includes platform-specific configurations for Windows and macOS:

### Windows
- Option to hide the console window (`SHOW_CONSOLE`)
- Sets appropriate linker flags for Windows subsystem

```cmake
IF (WIN32)
    IF(NOT SHOW_CONSOLE)
        #console hidden
        set(CMAKE_EXE_LINKER_FLAGS "${CMAKE_EXE_LINKER_FLAGS} /SUBSYSTEM:WINDOWS /ENTRY:mainCRTStartup")
    ENDIF()
ENDIF()
```

### macOS
- Creates a macOS bundle
- Sets macOS-specific properties

```cmake
IF(MACOSX)
    add_executable (${PROJECT_NAME} MACOSX_BUNDLE resources.rc ${pebear_hdrs} ${pebear_srcs} ${pebear_hdrs_moc} ${pebear_rcc_src} )

    set_target_properties(${PROJECT_NAME} PROPERTIES
        BUNDLE True
        MACOSX_BUNDLE_BUNDLE_NAME ${PROJECT_NAME}
        MACOSX_BUNDLE_BUNDLE_VERSION "0.1"
        MACOSX_BUNDLE_SHORT_VERSION_STRING "0.1"
    )
ELSE()
    add_executable (${PROJECT_NAME} resources.rc ${pebear_hdrs} ${pebear_srcs} ${pebear_hdrs_moc} ${pebear_rcc_src} )
ENDIF()
```

### Linux/Unix
- Adds desktop integration files
- Installs icons and metadata

Sources: [pe-bear/CMakeLists.txt:294-299](), [pe-bear/CMakeLists.txt:303-320](), [pe-bear/CMakeLists.txt:337-359]()

## 7. Installation Configuration

The build system defines installation targets for the PE-bear executable and, on non-Windows platforms, supporting files for desktop integration:

```cmake
install(TARGETS ${PROJECT_NAME}
    BUNDLE DESTINATION ${CMAKE_INSTALL_BINDIR}
    RUNTIME DESTINATION ${CMAKE_INSTALL_BINDIR}
    COMPONENT ${PROJECT_NAME}
)

IF (NOT WIN32)
    install(FILES "${CMAKE_SOURCE_DIR}/logo/main_ico.png"
        DESTINATION "${CMAKE_INSTALL_DATADIR}/pixmaps"
        RENAME "${SCHEME_NAME}.png"
    )
    # Install desktop and metainfo files
endif()
```

Sources: [pe-bear/CMakeLists.txt:331-359]()

## 8. Build Process Flow

The complete build process flow is as follows:

```mermaid
flowchart TD
    Start["Build Started"] --> ConfigureCMake["Configure CMake"]
    
    ConfigureCMake --> BuildCapstone["Build capstone library"]
    BuildCapstone --> BuildBearParser["Build bearparser library"]
    BuildBearParser --> BuildDisasm["Build disasm library"]
    BuildDisasm --> BuildSigFinder["Build sig_finder library"]
    BuildSigFinder --> BuildPEBear["Build PE-bear executable"]
    
    BuildPEBear --> InstallTarget["Install PE-bear and assets"]
    InstallTarget --> End["Build Completed"]
```

The dependencies between components are explicitly defined in the root CMakeLists.txt:

```cmake
add_dependencies(libdisasm bearparser capstone)
add_dependencies(PE-bear bearparser sig_finder libdisasm capstone)
```

This ensures that components are built in the correct order, with dependencies built before the components that depend on them.

Sources: [CMakeLists.txt:78-95]()

## 9. Summary

The PE-bear build system is a well-structured CMake-based system that provides:

1. Cross-platform support (Windows, macOS, Linux)
2. Support for multiple Qt versions (4, 5, and 6)
3. Automatic building of all dependencies
4. Organized source file structure
5. Platform-specific configurations
6. Installation targets for the application and supporting files
7. Simplified build scripts for common build scenarios

To build PE-bear, users can either use one of the provided scripts (build.sh, build_qt4.sh, build_qt5.sh, build_qt6.sh) or run CMake commands directly with the appropriate options.

Sources: [CMakeLists.txt:1-96](), [pe-bear/CMakeLists.txt:1-360](), [build.sh:1-3](), [build_qt4.sh:1-40](), [build_qt5.sh:1-44](), [build_qt6.sh:1-43]()

---

# Page: Dependencies

# Dependencies

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CMakeLists.txt](CMakeLists.txt)
- [disasm/CMakeLists.txt](disasm/CMakeLists.txt)
- [pe-bear/CMakeLists.txt](pe-bear/CMakeLists.txt)
- [pe-bear/REbear.h](pe-bear/REbear.h)
- [pe-bear/gui/GeneralPanel.h](pe-bear/gui/GeneralPanel.h)

</details>



This page documents the external libraries and dependencies required by PE-bear. Understanding these dependencies is crucial for building, maintaining, and extending the application. For information about building PE-bear, see [Build System](#5.0), and for cross-platform compatibility details, see [Cross-Platform Support](#5.3).

## 1. Core Dependencies Overview

PE-bear relies on several key external libraries and frameworks to provide its functionality:

- **Qt Framework**: The GUI layer
- **bearparser**: PE file parsing library
- **sig_finder**: Signature detection library
- **disasm**: Disassembly wrapper library
- **Capstone**: Low-level disassembly engine

```mermaid
graph TD
    subgraph "PE-bear Application"
        PEbear["PE-bear"]
    end
    
    subgraph "External Dependencies"
        Qt["Qt Framework"]
        bearparser["bearparser"]
        sig_finder["sig_finder"]
        disasm["disasm"]
        capstone["Capstone"]
    end
    
    PEbear --> Qt
    PEbear --> bearparser
    PEbear --> sig_finder
    PEbear --> disasm
    disasm --> capstone
    disasm --> bearparser
```

Sources: [CMakeLists.txt:4-9](), [pe-bear/CMakeLists.txt:322-328](), [disasm/CMakeLists.txt:67-71]()

## 2. Qt Framework

PE-bear's GUI is built using the Qt framework. The application supports multiple Qt versions:

| Qt Version | Support Status | Configuration Option |
|------------|----------------|----------------------|
| Qt4        | Supported      | USE_QT4              |
| Qt5        | Supported      | USE_QT5              |
| Qt6        | Default        | (default)            |

The application uses several Qt modules:

- **QtCore**: For basic non-GUI functionality
- **QtWidgets**: For the user interface components

```mermaid
graph TD
    subgraph "PE-bear"
        MainWindow["MainWindow"]
        PEViewsManager["PEViewsManager"]
        DetailsTab["DetailsTab"]
    end
    
    subgraph "Qt Dependencies"
        Qt["Qt Framework"]
        QtCore["Qt::Core"]
        QtWidgets["Qt::Widgets"]
    end
    
    Qt --> QtCore
    Qt --> QtWidgets
    MainWindow --> QtWidgets
    PEViewsManager --> QtWidgets
    DetailsTab --> QtWidgets
```

Sources: [CMakeLists.txt:10-12](), [pe-bear/CMakeLists.txt:21-34](), [pe-bear/CMakeLists.txt:325-328]()

## 3. bearparser Library

The bearparser library is a fundamental dependency for PE-bear, handling the parsing and analysis of PE file structures.

### Key Features

- PE file structure parsing
- Access to headers, sections, directories, and other PE elements
- Low-level file buffer handling

```mermaid
graph TD
    subgraph "PE-bear Core Components"
        PeHandler["PeHandler"]
        PeHandlersManager["PeHandlersManager"]
    end
    
    subgraph "bearparser Library"
        PEFile["PEFile"]
        FileBuffer["FileBuffer"]
        ExeElementWrapper["ExeElementWrapper"]
    end
    
    PeHandler --> PEFile
    PeHandler --> FileBuffer
    PeHandlersManager --> PeHandler
```

Sources: [pe-bear/REbear.h:3](), [CMakeLists.txt:6](), [CMakeLists.txt:81-82]()

## 4. sig_finder Library

The sig_finder library is used for detecting signatures, patterns, and packers in PE files.

### Usage in PE-bear

- Signature detection for known packers
- Pattern searching functionality
- Integration with the PackersTableModel

```mermaid
graph TD
    subgraph "PE-bear Components"
        PackersTableModel["PackersTableModel"]
        PatternSearchWindow["PatternSearchWindow"]
    end
    
    subgraph "sig_finder Library"
        SigFinder["Signature Finder"]
        PatternFinder["Pattern Finder"]
    end
    
    PackersTableModel --> SigFinder
    PatternSearchWindow --> PatternFinder
```

Sources: [CMakeLists.txt:5](), [CMakeLists.txt:87-88](), [pe-bear/gui/GeneralPanel.h:8](), [pe-bear/gui/GeneralPanel.h:60]()

## 5. disasm Library

The disasm library provides an abstraction layer over the lower-level disassembly engine (Capstone).

### Components

- PeDisasm: PE-specific disassembly implementation
- CDisasm: Capstone-based disassembler wrapper

```mermaid
graph TD
    subgraph "PE-bear Components"
        DisasmView["DisasmView"]
    end
    
    subgraph "disasm Library"
        PeDisasm["PeDisasm"]
        Disasm["Disasm"]
        CDisasm["CDisasm"]
    end
    
    subgraph "Low-level Disassembly"
        Capstone["Capstone Engine"]
    end
    
    DisasmView --> PeDisasm
    PeDisasm --> Disasm
    Disasm --> CDisasm
    CDisasm --> Capstone
```

Sources: [CMakeLists.txt:7](), [CMakeLists.txt:84-85](), [disasm/CMakeLists.txt:32-37]()

## 6. Capstone Engine

Capstone is the underlying disassembly engine used by PE-bear (via the disasm library) to provide disassembly functionality.

### Configuration Options

PE-bear's build system provides several configuration options for Capstone:

| Architecture Support | Build Option | Default |
|----------------------|--------------|---------|
| x86                  | CAPSTONE_X86_SUPPORT | ON |
| ARM                  | CAPSTONE_ARM_SUPPORT | ON |
| ARM64                | CAPSTONE_ARM64_SUPPORT | ON |
| MIPS                 | CAPSTONE_MIPS_SUPPORT | OFF |
| PowerPC              | CAPSTONE_PPC_SUPPORT | OFF |
| Sparc                | CAPSTONE_SPARC_SUPPORT | OFF |
| SystemZ              | CAPSTONE_SYSZ_SUPPORT | OFF |
| Other Architectures  | Various | OFF |

Sources: [CMakeLists.txt:8](), [CMakeLists.txt:35-64](), [CMakeLists.txt:78-79]()

## 7. Dependencies Management

PE-bear's CMake build system manages dependencies through a series of variables and subdirectory inclusions.

### Library Paths and Directory Variables

| Library | Path Variable | Library Variable |
|---------|---------------|------------------|
| bearparser | PARSER_DIR | PARSER_LIB |
| sig_finder | SIGFIND_DIR | SIGFIND_LIB |
| disasm | DISASM_DIR | DISASM_LIB |
| Capstone | CAPSTONE_DIR | CAPSTONE_LIB |

### Build Dependencies

The build system establishes dependency relationships to ensure correct build order:

```mermaid
graph TD
    PEbear["PE-bear"]
    bearparser["bearparser"]
    sig_finder["sig_finder"]
    libdisasm["libdisasm"]
    capstone["capstone"]
    
    PEbear --> bearparser
    PEbear --> sig_finder
    PEbear --> libdisasm
    PEbear --> capstone
    libdisasm --> bearparser
    libdisasm --> capstone
```

Sources: [CMakeLists.txt:23-33](), [CMakeLists.txt:93-94]()

## 8. Additional Resources

PE-bear includes links to the license information for its key dependencies:

- Capstone License: [https://github.com/capstone-engine/capstone/blob/master/LICENSE.TXT](https://github.com/capstone-engine/capstone/blob/master/LICENSE.TXT)
- Bearparser License: [https://github.com/hasherezade/bearparser/blob/master/LICENSE](https://github.com/hasherezade/bearparser/blob/master/LICENSE)

Sources: [pe-bear/REbear.h:34-35]()

---

# Page: CI/CD Pipeline

# CI/CD Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.appveyor.yml](.appveyor.yml)
- [build.sh](build.sh)
- [build_qt4.sh](build_qt4.sh)
- [build_qt5.sh](build_qt5.sh)
- [build_qt6.sh](build_qt6.sh)
- [macos_wrap.sh](macos_wrap.sh)

</details>



This document provides a technical overview of the Continuous Integration/Continuous Deployment (CI/CD) pipeline implemented for PE-bear. The pipeline automates the process of building, testing, and packaging PE-bear across multiple platforms and configurations, ensuring consistent and reliable releases. For information about build dependencies, see [Dependencies](#5.1), and for cross-platform support details, see [Cross-Platform Support](#5.3).

## 1. CI/CD Infrastructure Overview

PE-bear uses AppVeyor as its CI/CD platform to automate builds across multiple operating systems and configurations. The pipeline is configured to build the application for Windows, Linux (Ubuntu), and macOS, supporting both 32-bit (x86) and 64-bit (x64) architectures where applicable.

```mermaid
flowchart TD
    A["Code Repository
    (GitHub)"] --> |"git push to main branch"| B["AppVeyor CI/CD"]
    
    B --> C1["Windows Build
    (VS 2019/2022)"]
    B --> C2["Linux Build
    (Ubuntu 2204)"]
    B --> C3["macOS Build"]
    
    C1 --> D1["Windows Artifacts
    (.exe + dependencies)"]
    C2 --> D2["Linux Artifacts
    (tar.gz)"]
    C3 --> D3["macOS Artifacts
    (.app.zip)"]
    
    D1 --> E["Artifact Storage
    (AppVeyor)"]
    D2 --> E
    D3 --> E
```

Sources: [.appveyor.yml:1-39]()

## 2. Build Configuration Matrix

PE-bear's CI/CD pipeline uses a build matrix to define combinations of platforms, build configurations, and Qt versions. The matrix enables efficient building and testing across multiple environments simultaneously.

### 2.1 Matrix Organization

The build matrix is organized by:
- **Image**: Visual Studio 2022, Visual Studio 2019, Ubuntu 2204, macOS
- **Platform**: x64, x86
- **Configuration**: Release, Debug

Some combinations are excluded to optimize build resources and focus on relevant configurations.

```mermaid
flowchart TD
    subgraph "Matrix"
        subgraph "Windows"
            W1["VS 2022 (x64/Release)"]
            W2["VS 2022 (x64/Debug)"]
            W3["VS 2019 (x86/Release)"]
            W4["VS 2019 (x86/Debug)"]
        end
        
        subgraph "Linux"
            L1["Ubuntu 2204
            (x64/Release)"]
        end
        
        subgraph "macOS"
            M1["macOS
            (x64/Release)"]
        end
    end
```

Sources: [.appveyor.yml:4-31]()

### 2.2 Matrix Exclusions

The pipeline configuration excludes certain combinations to optimize build resources:

| Excluded Combination | Reason |
|----------------------|--------|
| x86 on VS 2022 | Modern focus on 64-bit |
| x64 on VS 2019 | Using VS 2022 for 64-bit builds |
| x86 on macOS | macOS is 64-bit only |
| x86 on Ubuntu | Modern Linux focus on 64-bit |
| Debug on macOS/Ubuntu | Focus on release builds for non-Windows platforms |

Sources: [.appveyor.yml:10-23]()

## 3. Platform-Specific Build Processes

The CI/CD pipeline implements different build processes for each supported platform, addressing platform-specific requirements and dependencies.

### 3.1 Windows Build Process

Windows builds use Visual Studio 2022 for 64-bit (x64) builds with Qt6 and Visual Studio 2019 for 32-bit (x86) builds with Qt5.

```mermaid
flowchart TD
    A["Initialize Windows Build"] --> B["Update Submodules"]
    B --> C["Configure Qt Environment"]
    C --> D["Create Build Directory"]
    D --> E["Run CMake"]
    E --> F["Build with CMake"]
    F --> G["Package Artifacts"]
    G --> H["Copy Qt DLLs"]
    H --> I["Copy Qt Plugins"]
    I --> J["Create Final Artifact"]
```

Key steps in the Windows build process:
1. Update git submodules
2. Set up Qt environment variables based on platform
3. Configure build with CMake
4. Build the project
5. Package the executable with required Qt dependencies

Sources: [.appveyor.yml:96-136]()

### 3.2 Linux Build Process

Linux builds run on Ubuntu 2204 and use Qt6 for 64-bit builds.

```mermaid
flowchart TD
    A["Initialize Linux Build"] --> B["Update Submodules"]
    B --> C["Set Qt Path"]
    C --> D["Run build_qt6.sh Script"]
    D --> E["Package Artifacts (tar.gz)"]
```

The Linux build uses the `build_qt6.sh` script which:
1. Verifies Qt6 is available
2. Checks for CMake
3. Creates a build directory
4. Configures with CMake and builds

Sources: [.appveyor.yml:45-69](), [build_qt6.sh:1-43]()

### 3.3 macOS Build Process

macOS builds use a specialized workflow involving Qt6 and macdeployqt for application bundling.

```mermaid
flowchart TD
    A["Initialize macOS Build"] --> B["Update Submodules"]
    B --> C["Configure Qt Environment"]
    C --> D["Run macos_wrap.sh Script"]
    D --> E["Package as PE-bear.app.zip"]
    
    subgraph "macos_wrap.sh Process"
        M1["Clean Previous Build"] --> M2["Build with build_qt6.sh"]
        M2 --> M3["Strip Binary"]
        M3 --> M4["Run macdeployqt"]
        M4 --> M5["Zip .app Bundle"]
    end
```

The macOS build process:
1. Uses `macos_wrap.sh` to handle the entire build pipeline
2. Leverages macdeployqt to create a properly bundled macOS application
3. Packages the application as a zip file

Sources: [.appveyor.yml:70-94](), [macos_wrap.sh:1-41]()

## 4. Artifact Generation

The CI/CD pipeline generates platform-specific artifacts:

| Platform | Artifact Format | Contents |
|----------|----------------|----------|
| Windows | Directory | PE-bear.exe with Qt DLLs and plugins |
| Linux | tar.gz | PE-bear executable |
| macOS | .app.zip | PE-bear.app bundle with dependencies |

The artifact naming convention includes project name, commit hash, configuration, and platform:
```
$(APPVEYOR_PROJECT_NAME)-$(APPVEYOR_REPO_COMMIT)-$(CONFIGURATION)-$(PLATFORM)
```

Sources: [.appveyor.yml:41-42](), [.appveyor.yml:67-68](), [.appveyor.yml:92-93](), [.appveyor.yml:135-136]()

## 5. CI/CD Workflow Details

The complete CI/CD workflow involves several key processes that are triggered when code is pushed to the main branch.

```mermaid
sequenceDiagram
    actor Developer
    participant GitHub
    participant AppVeyor
    participant BuildMatrix
    participant Artifacts
    
    Developer->>GitHub: Push to main branch
    GitHub->>AppVeyor: Trigger build
    AppVeyor->>BuildMatrix: Create build jobs
    
    par Windows Builds
        BuildMatrix->>AppVeyor: Build Windows (VS2022/x64)
        AppVeyor->>Artifacts: Store Windows x64 artifacts
        BuildMatrix->>AppVeyor: Build Windows (VS2019/x86)
        AppVeyor->>Artifacts: Store Windows x86 artifacts
    and Linux Builds
        BuildMatrix->>AppVeyor: Build Ubuntu 2204
        AppVeyor->>Artifacts: Store Linux artifacts
    and macOS Builds
        BuildMatrix->>AppVeyor: Build macOS
        AppVeyor->>Artifacts: Store macOS artifacts
    end
```

Sources: [.appveyor.yml:1-39]()

## 6. Building Locally with CI/CD Scripts

The CI/CD scripts can also be used for local development to ensure consistent builds:

| Script | Purpose | Platform |
|--------|---------|----------|
| `build_qt6.sh` | Build with Qt6 | Linux/macOS |
| `build_qt5.sh` | Build with Qt5 | Linux/macOS |
| `build_qt4.sh` | Build with Qt4 (legacy) | Linux/macOS |
| `macos_wrap.sh` | macOS-specific build | macOS |
| `build.sh` | Simple wrapper for build_qt6.sh | Linux/macOS |

These scripts follow the same pattern:
1. Check for Qt availability
2. Check for CMake
3. Create build directory
4. Configure with CMake
5. Build the project

Sources: [build_qt6.sh:1-43](), [build_qt5.sh:1-44](), [build_qt4.sh:1-40](), [macos_wrap.sh:1-41](), [build.sh:1-4]()

## 7. Branch and Trigger Configuration

The CI/CD pipeline is configured to run only on the `main` branch, with detailed build logs enabled:

```yaml
branches:
  only:
    - main

build:
  verbosity: detailed
```

This ensures that resources are focused on the main development branch while providing comprehensive logs for troubleshooting any build issues.

Sources: [.appveyor.yml:33-38]()

## 8. CI/CD Infrastructure Diagram

This diagram illustrates the complete CI/CD infrastructure setup for PE-bear:

```mermaid
graph TD
    subgraph "CI/CD System"
        direction TB
        
        subgraph "Source Control"
            GH["GitHub Repository"]
        end
        
        subgraph "Build Triggering"
            AT["AppVeyor Trigger"]
            BR["Branch Filter (main)"]
            GH --> AT
            AT --> BR
        end
        
        subgraph "Build Matrix"
            direction TB
            BM["Build Matrix Generation"]
            BR --> BM
            
            BM --> WIN["Windows Builds"]
            BM --> LIN["Linux Builds"]
            BM --> MAC["macOS Builds"]
        end
        
        subgraph "Build Process"
            WIN --> W1["VS2022/x64 Build Process"]
            WIN --> W2["VS2019/x86 Build Process"]
            LIN --> L1["Ubuntu Build Process"]
            MAC --> M1["macOS Build Process"]
            
            W1 --> BS1["CMake Build (Qt6)"]
            W2 --> BS2["CMake Build (Qt5)"]
            L1 --> BS3["build_qt6.sh"]
            M1 --> BS4["macos_wrap.sh"]
        end
        
        subgraph "Artifact Generation"
            BS1 --> A1["Windows x64 Artifact"]
            BS2 --> A2["Windows x86 Artifact"]
            BS3 --> A3["Linux Artifact (tar.gz)"]
            BS4 --> A4["macOS Artifact (.app.zip)"]
        end
        
        subgraph "Storage"
            A1 --> S["AppVeyor Artifact Storage"]
            A2 --> S
            A3 --> S
            A4 --> S
        end
    end
```

Sources: [.appveyor.yml:1-138]()

---

# Page: Cross-Platform Support

# Cross-Platform Support

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.appveyor.yml](.appveyor.yml)
- [build.sh](build.sh)
- [build_qt4.sh](build_qt4.sh)
- [build_qt5.sh](build_qt5.sh)
- [build_qt6.sh](build_qt6.sh)
- [macos_wrap.sh](macos_wrap.sh)
- [pe-bear/CMakeLists.txt](pe-bear/CMakeLists.txt)
- [pe-bear/gui/GeneralPanel.h](pe-bear/gui/GeneralPanel.h)

</details>



This document details the cross-platform capabilities of PE-bear, explaining how the application is designed, built, and deployed across Windows, Linux, and macOS operating systems. While PE-bear's core functionality is PE file analysis, this page focuses specifically on the technical aspects that enable its operation across multiple platforms and with different Qt versions. For information about the build system in general, see [Build System](#5) and for dependency management, see [Dependencies](#5.1).

## 1. Supported Platforms and Qt Versions

PE-bear is designed to run on multiple platforms using a consistent codebase. The application employs Qt for cross-platform GUI functionality and CMake for unified build configuration.

### 1.1 Platform Support Matrix

| Operating System | Architectures | Compiler/Toolchain | Status |
|------------------|---------------|-------------------|--------|
| Windows          | x86, x64      | MSVC 2019, MSVC 2022 | Fully supported |
| Linux (Ubuntu)   | x64           | GCC               | Fully supported |
| macOS            | x64           | Clang             | Fully supported |

### 1.2 Qt Version Compatibility

PE-bear maintains compatibility with multiple Qt versions to maximize platform coverage:

| Qt Version | Supported Platforms | Notes |
|------------|---------------------|-------|
| Qt4        | Windows, Linux      | Legacy support, used mainly for older systems |
| Qt5        | Windows, Linux      | Preferred for 32-bit Windows builds |
| Qt6        | Windows, Linux, macOS | Default for all 64-bit builds |

Sources: [pe-bear/CMakeLists.txt:21-34](), [.appveyor.yml:103-107]()

## 2. Cross-Platform Architecture

PE-bear achieves cross-platform compatibility through careful architectural design and platform abstraction.

### Cross-Platform Architecture Diagram

```mermaid
graph TD
    subgraph "Platform-Independent Core"
        PEParser["PEFile Parser"]
        PeHandler["PeHandler"]
        CoreLogic["Core Analysis Logic"]
    end

    subgraph "Cross-Platform UI Layer"
        QtFramework["Qt Framework"]
        MainWindow["MainWindow"]
        UIComponents["UI Components"]
    end

    subgraph "Platform-Specific Adaptations"
        Win["Windows Specific"]
        Linux["Linux Specific"]
        Mac["macOS Specific"]
    end

    PEParser --> PeHandler
    PeHandler --> CoreLogic
    CoreLogic --> QtFramework
    QtFramework --> MainWindow
    MainWindow --> UIComponents
    
    QtFramework --> Win
    QtFramework --> Linux
    QtFramework --> Mac
    
    QtCompat["QtCompat.h"] --> QtFramework
```

The architecture isolates platform-specific code behind Qt's abstraction layer, with additional compatibility provided through the `QtCompat.h` header, which normalizes differences between Qt versions.

Sources: [pe-bear/CMakeLists.txt:255]()

## 3. Qt Version Compatibility Layer

PE-bear implements a Qt version compatibility layer to maintain a consistent codebase while supporting multiple Qt versions.

### 3.1 Qt Compatibility Mechanism

```mermaid
flowchart TD
    subgraph "Application Code"
        AppCode["PE-bear Code"]
    end

    subgraph "Compatibility Layer"
        QtCompat["QtCompat.h"]
        CMakeConfig["CMake Qt Detection"]
    end

    subgraph "Qt Versions"
        Qt4["Qt4 API"]
        Qt5["Qt5 API"]
        Qt6["Qt6 API"]
    end

    AppCode --> QtCompat
    QtCompat --> Qt4
    QtCompat --> Qt5
    QtCompat --> Qt6
    
    CMakeConfig --> QtCompat
```

The compatibility layer consists of:

1. `QtCompat.h` - Header file that provides abstraction over different Qt versions
2. CMake configuration that detects and configures the build for the appropriate Qt version

### 3.2 Build-Time Qt Version Detection

CMake automatically detects and configures the build system for the appropriate Qt version:

```mermaid
flowchart TD
    Start["CMake Configure"] --> UseQT4{"USE_QT4?"}
    UseQT4 -->|"Yes"| Qt4["Use Qt4 Libraries"]
    UseQT4 -->|"No"| UseQT5{"USE_QT5?"}
    UseQT5 -->|"Yes"| Qt5["Use Qt5 Libraries"]
    UseQT5 -->|"No"| Qt6["Use Qt6 Libraries (Default)"]
    
    Qt4 --> ResourceHandling["Resource Processing"]
    Qt5 --> ResourceHandling
    Qt6 --> ResourceHandling
    
    ResourceHandling --> Linking["Library Linking"]
    Linking --> Complete["Build Complete"]
```

Sources: [pe-bear/CMakeLists.txt:21-34](), [pe-bear/CMakeLists.txt:268-329]()

## 4. Platform-Specific Considerations

Each supported platform requires specific adaptations and handling in the codebase.

### 4.1 Windows Support

PE-bear on Windows supports both 32-bit and 64-bit architectures, with different Qt versions used based on architecture:

- 32-bit builds use Qt5 (on Visual Studio 2019)
- 64-bit builds use Qt6 (on Visual Studio 2022)

Special considerations for Windows:
- Console display can be toggled with the `SHOW_CONSOLE` CMake option
- Windows resources (icon, version info) are handled through `resources.rc`
- Windows-specific deployment requires copying Qt DLLs and plugin directories

Sources: [pe-bear/CMakeLists.txt:294-299](), [.appveyor.yml:103-133]()

### 4.2 Linux Support

Linux builds primarily target 64-bit systems using either Qt5 or Qt6:

- Desktop integration for Linux includes:
  - Installation of application icons
  - Desktop launcher file
  - AppStream metadata

Linux builds also include proper desktop integration through XDG standards, making the application appear in application menus and launchers.

Sources: [pe-bear/CMakeLists.txt:337-359](), [.appveyor.yml:47-69]()

### 4.3 macOS Support

macOS builds use Qt6 exclusively and package the application as a macOS application bundle:

- The application is built as a `.app` bundle structure
- `macdeployqt` is used to handle Qt dependencies and create a self-contained application
- A special wrapper script (`macos_wrap.sh`) automates the build and deployment process

Sources: [pe-bear/CMakeLists.txt:303-320](), [macos_wrap.sh:1-41](), [.appveyor.yml:72-93]()

## 5. Build System Implementation

PE-bear's build system uses CMake to provide a unified build experience across all supported platforms.

### 5.1 CMake Configuration

The main CMakeLists.txt provides conditional configuration based on the target platform:

```mermaid
flowchart TD
    CMake["CMake Configuration"] --> DetectQt["Detect Qt Version"]
    DetectQt --> PlatformCheck{"Check Platform"}
    
    PlatformCheck -->|"Windows"| WinConfig["Configure Windows Build"]
    PlatformCheck -->|"macOS"| MacConfig["Configure macOS Bundle"]
    PlatformCheck -->|"Linux"| LinuxConfig["Configure Linux Build"]
    
    WinConfig --> BuildTarget["Generate Build Target"]
    MacConfig --> BuildTarget
    LinuxConfig --> BuildTarget
    
    BuildTarget --> LinkLibs["Link Libraries"]
    LinkLibs --> InstallRules["Configure Install Rules"]
```

The build system automatically adapts to the platform it's running on, using platform-specific compiler flags, linker settings, and installation paths.

Sources: [pe-bear/CMakeLists.txt:1-360]()

### 5.2 Platform-Specific Build Scripts

PE-bear provides several platform-specific build scripts to simplify building on different environments:

- `build_qt4.sh` - Builds PE-bear with Qt4
- `build_qt5.sh` - Builds PE-bear with Qt5
- `build_qt6.sh` - Builds PE-bear with Qt6 (default)
- `macos_wrap.sh` - Builds and packages PE-bear for macOS

Each script handles platform-specific configurations and ensures that all dependencies are available before starting the build process.

Sources: [build_qt4.sh:1-40](), [build_qt5.sh:1-44](), [build_qt6.sh:1-43](), [macos_wrap.sh:1-41]()

## 6. Continuous Integration and Cross-Platform Testing

PE-bear utilizes AppVeyor CI/CD to automatically build and test the application on all supported platforms.

### 6.1 AppVeyor CI/CD Pipeline

```mermaid
flowchart TD
    Source["Source Code Repository"] --> AppVeyor["AppVeyor CI/CD"]
    
    AppVeyor --> Win1["Windows (VS2019/x86)"]
    AppVeyor --> Win2["Windows (VS2022/x64)"]
    AppVeyor --> Linux["Ubuntu 22.04 (x64)"]
    AppVeyor --> Mac["macOS (x64)"]
    
    Win1 --> WinBuild["Build with Qt5"]
    Win2 --> Win2Build["Build with Qt6"]
    Linux --> LinuxBuild["Build with Qt6"]
    Mac --> MacBuild["Build with Qt6 + macdeployqt"]
    
    WinBuild --> WinPackage["Package Win32 Application"]
    Win2Build --> Win64Package["Package Win64 Application"]
    LinuxBuild --> LinuxPackage["Package Linux Application"]
    MacBuild --> MacPackage["Package macOS Application"]
    
    WinPackage --> Artifacts["Deployment Artifacts"]
    Win64Package --> Artifacts
    LinuxPackage --> Artifacts
    MacPackage --> Artifacts
```

The AppVeyor configuration defines a build matrix that covers all supported platforms and configurations, with platform-specific build steps and artifact packaging.

Sources: [.appveyor.yml:1-138]()

## 7. Deployment Considerations

### 7.1 Windows Deployment

Windows builds require additional DLLs and plugin directories to be included with the application:

- Qt Core, GUI, and Widgets DLLs
- Platform plugins (qwindows.dll)
- Style plugins (qwindowsvistastyle.dll or qmodernwindowsstyle.dll)
- Image format plugins (qico.dll)

Sources: [.appveyor.yml:124-133]()

### 7.2 Linux Deployment

Linux builds include desktop integration files:

- Application icon
- Desktop file (.desktop)
- AppStream metadata

These files enable proper integration with Linux desktop environments.

Sources: [pe-bear/CMakeLists.txt:337-359]()

### 7.3 macOS Deployment

macOS builds are packaged as `.app` bundles and processed with `macdeployqt` to create a self-contained application that includes all necessary Qt frameworks and plugins.

Sources: [macos_wrap.sh:28-40](), [.appveyor.yml:87-92]()

## 8. Summary

PE-bear achieves cross-platform compatibility through:

1. A unified codebase using Qt for platform-independent GUI
2. CMake build system that adapts to different platforms
3. Compatibility layer for supporting multiple Qt versions
4. Platform-specific build scripts and packaging processes
5. Automated CI/CD for testing on all supported platforms

This architecture allows PE-bear to maintain a single codebase while supporting Windows, Linux, and macOS platforms with minimal platform-specific adaptations.

Sources: [pe-bear/CMakeLists.txt:1-360](), [.appveyor.yml:1-138]()