<!-- source: DeepWiki mcp.deepwiki.com · repo deathmarine/Luyten · page 2 Architecture · fetched 2026-11-16 -->

# Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/resources/Luyten.png](src/resources/Luyten.png)
- [src/us/deathmarine/luyten/Luyten.java](src/us/deathmarine/luyten/Luyten.java)
- [src/us/deathmarine/luyten/MainWindow.java](src/us/deathmarine/luyten/MainWindow.java)
- [src/us/deathmarine/luyten/Model.java](src/us/deathmarine/luyten/Model.java)

</details>



## Purpose and Scope

This document provides a comprehensive overview of the Luyten decompiler's system architecture. It covers the major components, their relationships, data flow, and design principles behind the application. This page focuses on the high-level architectural aspects - for details about specific components, see [System Components](#2.1), and for information about the decompilation process itself, see [Decompilation Process](#5.1).

Luyten is a Java decompiler with a graphical user interface that allows users to open, explore, and decompile Java bytecode (`.class` files) and JAR/ZIP archives. It utilizes the Procyon decompiler as its core decompilation engine while providing a user-friendly interface for navigating and viewing the decompiled code.

## High-Level Architecture

### Component Overview Diagram

```mermaid
graph TD
    User([User]) --- LuytenApp

    subgraph LuytenApp["Luyten Application"]
        direction TB
        CoreComponents --- UIComponents
        CoreComponents --- ConfigSystem
        CoreComponents --- DecompSystem
        UIComponents --- ConfigSystem
        DecompSystem --- ConfigSystem
    end
    
    LuytenApp --- ExternalLibs
    
    subgraph ExternalLibs["External Libraries"]
        direction TB
        Procyon["Procyon Decompiler"]
        RSyntax["RSyntaxTextArea"]
        AppleExt["Apple Java Extensions"]
    end
```

Luyten follows a modular architecture with clear separation between its subsystems:

- **Core Components**: Application entry point, main window, and decompilation model
- **UI Components**: User interface elements for interaction and display
- **Configuration System**: Manages user preferences and application settings
- **Decompilation System**: Interfaces with Procyon for bytecode decompilation
- **External Libraries**: Third-party dependencies providing key functionality

Sources: [src/us/deathmarine/luyten/Luyten.java:37-276](), [src/us/deathmarine/luyten/MainWindow.java:30-498](), [src/us/deathmarine/luyten/Model.java:71-1062]()

## Core System Components

### Core Components Diagram

```mermaid
graph TD
    subgraph CoreSystem["Core System Components"]
        Luyten["Luyten.java"] -->|"creates"| MainWindow
        MainWindow["MainWindow.java"] -->|"uses"| Model
        Model["Model.java"] -->|"handles decompilation"| ProcyonBinding
        LuytenOsx["LuytenOsx.java"] -->|"extends"| Luyten
    end
```

The core system consists of:

- **Luyten.java**: The application entry point, responsible for initializing the application, managing the single-instance mechanism, and handling command line arguments.

- **MainWindow.java**: The primary container window that manages tabs for multiple open files, houses the menu bar, and coordinates UI actions.

- **Model.java**: Central component that manages file loading, tree view creation, decompilation process orchestration, and tab management for each open file.

- **LuytenOsx.java**: Extension of the Luyten class that provides macOS-specific functionality.

Sources: [src/us/deathmarine/luyten/Luyten.java:37-156](), [src/us/deathmarine/luyten/MainWindow.java:30-135](), [src/us/deathmarine/luyten/Model.java:71-117]()

## Single-Instance Mechanism

Luyten implements a single-instance architecture that prevents multiple instances of the application from running simultaneously. When launched, it:

```mermaid
sequenceDiagram
    participant NewInstance["New Luyten Instance"]
    participant Socket["Socket (port 3456)"]
    participant RunningInstance["Running Luyten Instance"]
    
    NewInstance->>Socket: Try to bind to port 3456
    alt Port available (first instance)
        Socket-->>NewInstance: Binding successful
        NewInstance->>NewInstance: Start main application
        NewInstance->>NewInstance: Start socket server thread
    else Port already in use (subsequent instance)
        Socket-->>NewInstance: Binding fails
        NewInstance->>RunningInstance: Connect to port 3456
        NewInstance->>RunningInstance: Send file path to open
        NewInstance->>NewInstance: Exit
    end
```

This mechanism ensures that:
1. Only one instance of Luyten runs at a time
2. Files opened from the command line in subsequent launches are sent to the running instance
3. System resources are efficiently utilized

Sources: [src/us/deathmarine/luyten/Luyten.java:43-146]()

## User Interface Architecture

### UI Components Diagram

```mermaid
graph TD
    subgraph UserInterface["User Interface Components"]
        MainWindow["MainWindow.java"] -->|"contains"| MainMenuBar["MainMenuBar.java"]
        MainWindow -->|"uses"| FileDialog["FileDialog.java"]
        MainWindow -->|"creates"| FindBox["FindBox.java"]
        MainWindow -->|"creates"| FindAllBox["FindAllBox.java"]
        MainWindow -->|"manages"| JarsTabbedPane["JarsTabbedPane"]
        JarsTabbedPane -->|"contains"| Model["Model.java"]
        Model -->|"creates"| OpenFile["OpenFile.java"]
        OpenFile -->|"uses"| RSyntaxTextArea["RSyntaxTextArea"]
    end
```

The User Interface consists of:

- **MainWindow**: The primary container that holds all other UI components
- **MainMenuBar**: Application menu with file operations and settings
- **FileDialog**: Handles file open/save operations
- **FindBox/FindAllBox**: Search interfaces for finding text in decompiled code
- **JarsTabbedPane**: A tabbed pane for managing multiple open JAR files
- **Model**: Contains the tree view of JAR contents and manages tabs for open files
- **OpenFile**: Represents a single decompiled file with syntax highlighting

Sources: [src/us/deathmarine/luyten/MainWindow.java:36-135](), [src/us/deathmarine/luyten/Model.java:80-175](), [src/us/deathmarine/luyten/Model.java:591-626]()

## Decompilation Process

### Decompilation Flow Diagram

```mermaid
flowchart TD
    subgraph DecompProcess["Decompilation Process"]
        FileLoad["Load File"] --> TreeBuild["Build Tree View"]
        TreeBuild --> ClassSelect["Select Class"]
        ClassSelect --> TypeResolution["Resolve Type"]
        TypeResolution --> Decompilation["Decompile"]
        Decompilation --> Display["Display Code"]
    end

    subgraph Implementation["Implementation Components"]
        Model["Model.loadFile()"] -.-> FileLoad
        Model["Model.loadTree()"] -.-> TreeBuild
        Model["Model.openEntryByTreePath()"] -.-> ClassSelect
        MetadataSystem["metadataSystem.lookupType()"] -.-> TypeResolution
        ProcyonDecomp["decompilationOptions.getSettings().getLanguage().decompileType()"] -.-> Decompilation
        OpenFile["OpenFile.setContent()"] -.-> Display
    end
```

The decompilation process follows these steps:

1. **File Loading**: The user selects a JAR, ZIP, or class file to open, which is processed by `Model.loadFile()`
2. **Tree Building**: The application scans the file and builds a navigable tree structure in `Model.loadTree()`
3. **Class Selection**: The user selects a class from the tree, triggering `Model.openEntryByTreePath()`
4. **Type Resolution**: The selected class is resolved through Procyon's metadata system
5. **Decompilation**: The resolved type is decompiled using Procyon's decompiler with configured settings
6. **Display**: The decompiled source is displayed in a syntax-highlighted editor tab

Sources: [src/us/deathmarine/luyten/Model.java:673-763](), [src/us/deathmarine/luyten/Model.java:314-391](), [src/us/deathmarine/luyten/Model.java:393-436]()

## Configuration System

```mermaid
graph TD
    subgraph ConfigSystem["Configuration System"]
        ConfigSaver["ConfigSaver.java"] -->|"manages"| LuytenPrefs["LuytenPreferences.java"]
        ConfigSaver -->|"manages"| DecompSettings["DecompilerSettings"]
        ConfigSaver -->|"manages"| WindowPos["WindowPosition"]
        DirPrefs["DirPreferences.java"] -->|"uses"| LuytenPrefs
    end
    
    subgraph Persistence["Persistence Layer"]
        JavaPrefs["Java Preferences API"]
    end
    
    ConfigSaver -->|"uses"| JavaPrefs
```

The configuration system handles:

- **User Preferences**: UI themes, font sizes, tree display options
- **Decompiler Settings**: Controls for the Procyon decompiler (show synthetic members, language level, etc.)
- **Window State**: Position, size, and maximized state of the application window
- **Directory Preferences**: Recently used folders for file operations

Configuration is persisted between sessions using the Java Preferences API, allowing settings to be saved per user.

Sources: [src/us/deathmarine/luyten/Model.java:101-117](), [src/us/deathmarine/luyten/MainWindow.java:50-52]()

## Tab and Document Management

```mermaid
graph TB
    subgraph TabSystem["Tab and Document Management"]
        MainWindow["MainWindow.java"] -->|"contains"| JarsTabs["JarsTabbedPane"]
        JarsTabs -->|"contains"| Model1["Model (JAR 1)"]
        JarsTabs -->|"contains"| Model2["Model (JAR 2)"]
        Model1 -->|"contains"| DocTabs1["house JTabbedPane"]
        DocTabs1 -->|"contains"| OpenFile1["OpenFile (Class 1)"]
        DocTabs1 -->|"contains"| OpenFile2["OpenFile (Class 2)"]
        Model2 -->|"contains"| DocTabs2["house JTabbedPane"]
    end
```

Luyten uses a two-level tabbing system:

1. **Top Level (JarsTabbedPane)**: Each JAR file opens in its own top-level tab managed by MainWindow
2. **Second Level (house JTabbedPane)**: Within each JAR tab, decompiled classes open in individual tabs managed by Model

This system allows users to have multiple JAR files open simultaneously, with multiple decompiled classes open within each JAR context.

Sources: [src/us/deathmarine/luyten/MainWindow.java:82-92](), [src/us/deathmarine/luyten/Model.java:81-81](), [src/us/deathmarine/luyten/Model.java:141-143]()

## External Dependencies Integration

Luyten integrates with several key external libraries:

1. **Procyon Decompiler**
   - Used for the core decompilation functionality
   - Integrated through the `MetadataSystem`, `TypeReference`, and `DecompilerSettings` classes
   - Settings configurable through Luyten's preferences system

2. **RSyntaxTextArea**
   - Provides syntax highlighting and text editing for decompiled code
   - Supports theming through XML theme files
   - Used in OpenFile instances for displaying decompiled source

3. **Apple Java Extensions**
   - Enables macOS-specific integration for better platform experience
   - Used by LuytenOsx for native menu bar integration

Sources: [src/us/deathmarine/luyten/Model.java:56-66](), [src/us/deathmarine/luyten/Model.java:175-177]()

## State Management

```mermaid
flowchart TD
    subgraph StateManagement["State Management"]
        FileOpen["File Open State"] -->|"persisted in"| ModelState["Model.state"]
        UIState["UI State"] -->|"persisted in"| WindowPosition["WindowPosition"]
        TreeState["Tree Expansion State"] -->|"persisted in"| TreeExpansionState["Model.treeExpansionState"]
        ConfigState["Configuration State"] -->|"persisted in"| ConfigSaver["ConfigSaver"]
    end
```

Luyten maintains several types of state:

1. **File State**: Tracks open files, loaded JARs, and decompiler state through Model.state
2. **UI State**: Window position, size, and maximized state saved between sessions
3. **Tree State**: Expansion state of the file tree preserved when switching between tabs
4. **Configuration State**: User preferences and decompiler settings

State is maintained during the application session and, where appropriate, persisted between sessions using the configuration system.

Sources: [src/us/deathmarine/luyten/Model.java:92-92](), [src/us/deathmarine/luyten/Model.java:561-589](), [src/us/deathmarine/luyten/MainWindow.java:456-469]()

## Error Handling

Luyten implements a comprehensive error handling system that:

1. Catches exceptions during decompilation and file operations
2. Displays user-friendly error messages in the status bar
3. Provides detailed exception dialogs with stack traces for troubleshooting
4. Includes a "Submit to GitHub issues" link for easy bug reporting

This approach ensures that errors don't crash the application and provides users with actionable information when problems occur.

Sources: [src/us/deathmarine/luyten/Luyten.java:195-275](), [src/us/deathmarine/luyten/Model.java:379-390]()

## Design Patterns

Luyten uses several design patterns:

1. **Singleton Pattern**: For ConfigSaver to ensure only one instance manages configuration
2. **Model-View-Controller (MVC)**: Separation between data (Model), UI (MainWindow), and control logic
3. **Observer Pattern**: For updating UI when decompilation is complete
4. **Factory Method**: For creating appropriate decompiler instances based on settings

These patterns contribute to a maintainable codebase with clear separation of concerns.

Sources: [src/us/deathmarine/luyten/Model.java:96-143](), [src/us/deathmarine/luyten/MainWindow.java:152-194]()

## Cross-Platform Considerations

Luyten is designed to work across multiple platforms:

1. **Windows**: Standard functionality with Windows-style UI
2. **macOS**: Enhanced with LuytenOsx class for better integration (native menu bar, etc.)
3. **Linux**: Standard functionality with system look and feel

Platform-specific code is isolated to dedicated classes, keeping the core architecture platform-agnostic.

Sources: [src/us/deathmarine/luyten/Luyten.java:56-60]()

## Summary

Luyten's architecture demonstrates several strong design principles:

1. **Modularity**: Clear separation between components
2. **Single Responsibility**: Each class has a well-defined purpose
3. **Extensibility**: Easy to add new features or modify existing ones
4. **User-Centric Design**: Focus on usability and error handling
5. **Resource Efficiency**: Single-instance mechanism and careful resource management

This architecture provides a solid foundation that makes Luyten both powerful and user-friendly while maintaining code that is maintainable and extensible.

---

