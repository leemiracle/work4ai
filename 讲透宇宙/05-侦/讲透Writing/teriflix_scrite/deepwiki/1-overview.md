<!-- source: DeepWiki mcp.deepwiki.com · repo teriflix/scrite · page 1 Overview · fetched 2026-11-12 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- 3rdparty/openssl/README
- 3rdparty/openssl/license.txt
- 3rdparty/openssl/openssl-1.1.1w-src.zip
- Info.plist
- LICENSE.txt
- main.cpp
- main.qml
- packaging/linux/Scrite.desktop
- packaging/linux/package.sh
- packaging/mac/package.sh
- packaging/windows/installer-x64.nsi.in
- packaging/windows/installer-x86.nsi.in
- packaging/windows/package-x64.bat
- packaging/windows/package-x86.bat
- qml/NotebookView.qml
- qml/ScreenplayEditor.qml
- qml/StructureView.qml
- scrite.pro
- scrite_ui.qrc
- src/core/application.cpp
- src/document/scene.cpp
- src/document/scene.h
- src/document/screenplay.cpp
- src/document/screenplay.h
- src/document/scritedocument.cpp
- src/document/scritedocument.h
- src/document/structure.cpp
- src/document/structure.h

</details>



## Purpose and Scope

Scrite is a multilingual screenplay writing application designed for professional screenwriters. This document provides a technical overview of the Scrite codebase architecture, covering its core systems, data models, and architectural patterns. The system is built using Qt/C++ for the backend and QML for the user interface, supporting cross-platform deployment on Windows, macOS, and Linux.

For specific information about individual subsystems, see [Application Architecture](#2) for core application services, [Document System](#4) for data models, [User Interface](#3) for QML components, and [Import/Export System](#6) for format handling.

## System Architecture Overview

Scrite follows a layered architecture with clear separation between the presentation layer (QML), business logic (C++), and data persistence. The application is structured around a central document model that supports dual representation of screenplay content: linear screenplay format and visual structure canvas.

```mermaid
graph TB
    subgraph "Presentation Layer"
        MAIN["main.qml<br/>Application Root"]
        SE["ScreenplayEditor.qml<br/>Linear Script View"]
        SV["StructureView.qml<br/>Visual Canvas"]
        NV["NotebookView.qml<br/>Notes Management"]
    end
    
    subgraph "Application Layer"
        APP["Application<br/>Core Services"]
        RUNTIME["Runtime<br/>Global State"]
        SCRITE["Scrite<br/>Singleton Access"]
    end
    
    subgraph "Document Model"
        DOC["ScriteDocument<br/>Document Manager"]
        STRUCT["Structure<br/>Visual Elements"]
        SCRIPT["Screenplay<br/>Linear Elements"]
        SCENES["Scene<br/>Content Units"]
    end
    
    subgraph "Core Services"
        FMT["ScreenplayFormat<br/>Text Formatting"]
        DFS["DocumentFileSystem<br/>File Storage"]
        USER["User<br/>Authentication"]
        TRANS["TransliterationEngine<br/>Multi-language"]
    end
    
    MAIN --> SE
    MAIN --> SV  
    MAIN --> NV
    SE --> DOC
    SV --> DOC
    NV --> DOC
    APP --> DOC
    RUNTIME --> DOC
    DOC --> STRUCT
    DOC --> SCRIPT
    STRUCT --> SCENES
    SCRIPT --> SCENES
    DOC --> FMT
    DOC --> DFS
    APP --> USER
    FMT --> TRANS
```

Sources: [main.cpp:27-65](), [main.qml:1-119](), [src/core/application.cpp:117-256](), [src/document/scritedocument.cpp:1-50]()

## Core Application Bootstrap

The application initialization follows a specific sequence managed by the `Application` class and coordinated through the main QML file. The bootstrap process establishes core services, initializes singletons, and sets up the user interface.

```mermaid
graph LR
    START["main()"] --> PREP["Application::prepare()"]
    PREP --> INIT["Application constructor"]
    INIT --> SINGLETONS["Initialize Singletons"]
    SINGLETONS --> QML_ROOT["Load main.qml"]
    QML_ROOT --> RUNTIME_INIT["Runtime.init()"]
    RUNTIME_INIT --> UI_READY["UI Ready"]
    
    subgraph "Singletons"
        USER_INST["User::instance()"]
        TRANS_INST["TransliterationEngine::instance()"]
        DOC_INST["ScriteDocument::instance()"]
        SHORTCUTS["ShortcutsModel::instance()"]
    end
    
    SINGLETONS --> USER_INST
    SINGLETONS --> TRANS_INST
    SINGLETONS --> DOC_INST
    SINGLETONS --> SHORTCUTS
```

The `Application` class extends Qt's application framework to provide cross-platform services including font management, system integration, and platform-specific adaptations.

Sources: [main.cpp:44-65](), [main.qml:48-116](), [src/core/application.cpp:277-376]()

## Document Model Architecture

The document system implements a dual-representation model where screenplay content exists both as a linear sequence (`Screenplay`) and as a visual structure (`Structure`). Both representations share the same underlying `Scene` objects, ensuring data consistency.

```mermaid
graph TB
    subgraph "ScriteDocument"
        DOC_CORE["ScriteDocument<br/>Central Manager"]
        DFS["DocumentFileSystem<br/>Zip-based Storage"]
        FORMATS["ScreenplayFormat<br/>Display & Print"]
    end
    
    subgraph "Dual Representation"
        STRUCTURE["Structure<br/>Visual Canvas Model"]
        SCREENPLAY["Screenplay<br/>Linear Script Model"]
    end
    
    subgraph "Shared Content"
        SCENE["Scene<br/>Dialogue & Action"]
        HEADING["SceneHeading<br/>Location & Time"]
        ELEMENTS["SceneElement<br/>Formatted Text"]
        NOTES["Notes<br/>Annotations"]
    end
    
    subgraph "Structure Specific"
        STRUCT_ELEM["StructureElement<br/>Canvas Positioning"]
        STACKS["StructureElementStack<br/>Layered Elements"]
        ANNOTATIONS["Annotation<br/>Visual Notes"]
    end
    
    subgraph "Screenplay Specific"
        SCREEN_ELEM["ScreenplayElement<br/>Sequential Order"]
        BREAKS["Break Elements<br/>Acts & Episodes"]
    end
    
    DOC_CORE --> STRUCTURE
    DOC_CORE --> SCREENPLAY
    DOC_CORE --> DFS
    DOC_CORE --> FORMATS
    
    STRUCTURE --> STRUCT_ELEM
    STRUCTURE --> STACKS
    STRUCTURE --> ANNOTATIONS
    SCREENPLAY --> SCREEN_ELEM
    SCREENPLAY --> BREAKS
    
    STRUCT_ELEM --> SCENE
    SCREEN_ELEM --> SCENE
    SCENE --> HEADING
    SCENE --> ELEMENTS
    SCENE --> NOTES
```

The `Scene` class serves as the atomic unit of content, containing formatted text elements that represent dialogue, action, and other screenplay components. Each scene can be referenced by both structure and screenplay elements simultaneously.

Sources: [src/document/scritedocument.cpp:1-100](), [src/document/structure.cpp:48-99](), [src/document/screenplay.cpp:29-65](), [src/document/scene.cpp:196-233]()

## User Interface Component Hierarchy

The QML-based user interface is organized around three primary views that provide different perspectives on the same document data. The `ScriteMainWindow` coordinates between these views and manages global UI state through the `Runtime` singleton.

```mermaid
graph TB
    subgraph "Main Application"
        ROOT["main.qml<br/>Application Root"]
        MAIN_WIN["ScriteMainWindow<br/>Primary Window"]
        RUNTIME["Runtime<br/>Global State Manager"]
    end
    
    subgraph "Primary Views"
        SE["ScreenplayEditor<br/>Linear Script Editing"]
        SV["StructureView<br/>Visual Canvas"]
        NV["NotebookView<br/>Notes & Research"]
    end
    
    subgraph "Data Adapters"
        SA["ScreenplayAdapter<br/>UI Data Binding"]
        STD["ScreenplayTextDocument<br/>Formatted Display"]
        NM["NotebookModel<br/>Hierarchical Tree"]
    end
    
    subgraph "Specialized Components"
        TOOLBAR["Toolbar Components"]
        DIALOGS["Dialog System"]
        FLOATING["FloatingDockPanels"]
    end
    
    ROOT --> MAIN_WIN
    MAIN_WIN --> RUNTIME
    MAIN_WIN --> SE
    MAIN_WIN --> SV
    MAIN_WIN --> NV
    
    SE --> SA
    SE --> STD
    NV --> NM
    
    MAIN_WIN --> TOOLBAR
    MAIN_WIN --> DIALOGS
    MAIN_WIN --> FLOATING
    
    SA --> DOC_DATA["Document Data"]
    STD --> DOC_DATA
    NM --> DOC_DATA
```

Each primary view operates independently but shares data through the central document model. The `Runtime` singleton provides coordinated state management and inter-view communication.

Sources: [main.qml:42-45](), [qml/ScreenplayEditor.qml:34-84](), [qml/StructureView.qml:30-35](), [qml/NotebookView.qml:34-44]()

## Core Data Flow and State Management

State management in Scrite follows a centralized pattern where the `ScriteDocument` serves as the single source of truth, with various adapter classes providing view-specific interfaces to the data.

```mermaid
graph LR
    subgraph "User Actions"
        EDIT["Text Editing"]
        CANVAS["Canvas Manipulation"] 
        NOTES["Note Taking"]
    end
    
    subgraph "View Adapters"
        SA["ScreenplayAdapter"]
        CANVAS_MODEL["Structure Model"]
        NOTEBOOK_MODEL["NotebookModel"]
    end
    
    subgraph "Document Core"
        SCRITE_DOC["ScriteDocument"]
        UNDO_STACK["UndoStack"]
    end
    
    subgraph "Persistence"
        FILE_SYSTEM["DocumentFileSystem"]
        AUTO_SAVE["Auto-save Timer"]
    end
    
    EDIT --> SA
    CANVAS --> CANVAS_MODEL
    NOTES --> NOTEBOOK_MODEL
    
    SA --> SCRITE_DOC
    CANVAS_MODEL --> SCRITE_DOC
    NOTEBOOK_MODEL --> SCRITE_DOC
    
    SCRITE_DOC --> UNDO_STACK
    SCRITE_DOC --> FILE_SYSTEM
    SCRITE_DOC --> AUTO_SAVE
    
    FILE_SYSTEM --> DISK["Scrite Files"]
    AUTO_SAVE --> BACKUP["Backup Files"]
```

The system implements comprehensive undo/redo functionality through Qt's undo framework, with specialized undo commands for different types of operations. All modifications flow through the central document, ensuring consistency across views.

Sources: [src/document/scritedocument.cpp:500-600](), [src/document/undoredo.cpp](), [qml/ScreenplayEditor.qml:79-98]()

## Key Subsystems Integration

Scrite integrates several specialized subsystems that provide essential functionality for screenplay writing, including formatting, multilingual support, import/export capabilities, and user management.

```mermaid
graph TB
    subgraph "Text Processing"
        FMT["ScreenplayFormat<br/>Display Formatting"]
        PRINT_FMT["ScreenplayFormat<br/>Print Formatting"]
        STD["ScreenplayTextDocument<br/>Paginated Rendering"]
        TRANS["TransliterationEngine<br/>Language Support"]
    end
    
    subgraph "Import/Export"
        ABS_IMP["AbstractImporter"]
        ABS_EXP["AbstractExporter"] 
        FOUNTAIN["FountainImporter/<br/>FountainExporter"]
        FDX["FinalDraftImporter/<br/>FinalDraftExporter"]
        REPORTS["Report Generators"]
    end
    
    subgraph "Network Services"
        USER["User<br/>Authentication"]
        REST_API["RestApi<br/>HTTP Client"]
        FEATURES["AppFeature<br/>Subscription Control"]
    end
    
    subgraph "Core Document"
        DOC["ScriteDocument"]
    end
    
    DOC --> FMT
    DOC --> PRINT_FMT
    DOC --> STD
    FMT --> TRANS
    
    DOC --> ABS_IMP
    DOC --> ABS_EXP
    ABS_IMP --> FOUNTAIN
    ABS_IMP --> FDX
    ABS_EXP --> FOUNTAIN
    ABS_EXP --> FDX
    ABS_EXP --> REPORTS
    
    DOC --> USER
    USER --> REST_API
    USER --> FEATURES
```

These subsystems operate as services that can be accessed by UI components and other parts of the application. The formatting system handles multilingual text rendering, while the import/export system provides compatibility with industry-standard screenplay formats.

Sources: [src/document/formatting.h](), [src/document/transliteration.h](), [src/interfaces/abstractimporter.h](), [src/interfaces/abstractexporter.h](), [src/network/user.cpp:1-50]()

---

