<!-- source: DeepWiki mcp.deepwiki.com · repo hasherezade/pe-bear · page 2 Architecture · fetched 2026-11-16 -->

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

