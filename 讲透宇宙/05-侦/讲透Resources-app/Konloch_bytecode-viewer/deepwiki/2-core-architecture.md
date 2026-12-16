<!-- source: DeepWiki mcp.deepwiki.com · repo Konloch/bytecode-viewer · page 2 Core Architecture · fetched 2026-11-16 -->

# Core Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/main/java/the/bytecode/club/bytecodeviewer/BytecodeViewer.java](src/main/java/the/bytecode/club/bytecodeviewer/BytecodeViewer.java)
- [src/main/java/the/bytecode/club/bytecodeviewer/GlobalHotKeys.java](src/main/java/the/bytecode/club/bytecodeviewer/GlobalHotKeys.java)
- [src/main/java/the/bytecode/club/bytecodeviewer/gui/MainViewerGUI.java](src/main/java/the/bytecode/club/bytecodeviewer/gui/MainViewerGUI.java)
- [src/main/java/the/bytecode/club/bytecodeviewer/plugin/PluginWriter.java](src/main/java/the/bytecode/club/bytecodeviewer/plugin/PluginWriter.java)
- [src/main/java/the/bytecode/club/bytecodeviewer/resources/ResourceDecompiling.java](src/main/java/the/bytecode/club/bytecodeviewer/resources/ResourceDecompiling.java)
- [src/main/java/the/bytecode/club/bytecodeviewer/resources/exporting/impl/APKExport.java](src/main/java/the/bytecode/club/bytecodeviewer/resources/exporting/impl/APKExport.java)
- [src/main/java/the/bytecode/club/bytecodeviewer/resources/exporting/impl/DexExport.java](src/main/java/the/bytecode/club/bytecodeviewer/resources/exporting/impl/DexExport.java)
- [src/main/java/the/bytecode/club/bytecodeviewer/resources/exporting/impl/RunnableJarExporter.java](src/main/java/the/bytecode/club/bytecodeviewer/resources/exporting/impl/RunnableJarExporter.java)
- [src/main/java/the/bytecode/club/bytecodeviewer/resources/exporting/impl/ZipExport.java](src/main/java/the/bytecode/club/bytecodeviewer/resources/exporting/impl/ZipExport.java)

</details>



This page explains the fundamental architecture and design patterns of Bytecode Viewer (BCV). It covers the high-level system organization, component relationships, and how the various subsystems work together. For details about specific components like the BytecodeViewer class, see [BytecodeViewer Class](#2.1), and for details about resource handling, see [Resource Handling](#2.2).

## System Overview

Bytecode Viewer is built on a modular architecture that separates functionality into distinct subsystems. The core of the system orchestrates these subsystems to provide a cohesive experience for analyzing and modifying Java and Android applications.

```mermaid
graph TD
    subgraph "Core"
        BCV["BytecodeViewer"] --> Configuration
        BCV --> ResourceMgmt["Resource Management"]
        BCV --> SecurityMan
        BCV --> TaskManager
    end
    
    subgraph "Resource Processing"
        ResourceMgmt --> ResourceContainer
        ResourceContainer --> Importers["Resource Importers"]
        ResourceContainer --> Exporters["Resource Exporters"]
        
        Importers --> ClassImporter
        Importers --> JarImporter
        Importers --> APKImporter
        Importers --> DEXImporter
    end
    
    subgraph "Decompilation"
        BCV --> DecompilerFramework["Decompiler Framework"]
        DecompilerFramework --> AbstractDecompiler
        AbstractDecompiler --> ProcyonDecompiler
        AbstractDecompiler --> CFRDecompiler
        AbstractDecompiler --> FernFlowerDecompiler
        AbstractDecompiler --> KrakatauDecompiler
        AbstractDecompiler --> JDDecompiler
        AbstractDecompiler --> JADXDecompiler
        AbstractDecompiler --> BytecodeDisassembler
        AbstractDecompiler --> SmaliDisassembler
    end
    
    subgraph "UI Architecture"
        BCV --> MainViewerGUI
        MainViewerGUI --> ResourceListPane
        MainViewerGUI --> SearchBoxPane
        MainViewerGUI --> Workspace
        Workspace --> ClassViewer
        Workspace --> FileViewer
        ClassViewer --> BytecodeViewPanel
    end
    
    subgraph "Plugin System"
        BCV --> PluginManager
        PluginManager --> PluginWriter
        PluginManager --> PluginConsole
    end
```

Sources: [src/main/java/the/bytecode/club/bytecodeviewer/BytecodeViewer.java:60-123]()

## Core Components

At the heart of Bytecode Viewer is the `BytecodeViewer` class, which serves as the entry point and central orchestrator for the application. This core component coordinates the initialization, operation, and communication between all subsystems.

### Primary Core Components

| Component | Description | Key Responsibilities |
|-----------|-------------|---------------------|
| `BytecodeViewer` | Main orchestrator class | Application entry point, resource management, system coordination |
| `Configuration` | System-wide settings | Store and manage application settings |
| `SecurityMan` | Security manager | Sandbox potentially malicious code execution |
| `TaskManager` | Background task handler | Manage asynchronous tasks and operations |

### Initialization and Boot Process

Bytecode Viewer follows a structured boot sequence when started:

```mermaid
sequenceDiagram
    participant User
    participant Main as "main()"
    participant Boot as "boot()"
    participant Viewer as "MainViewerGUI"
    participant Resources as "ResourceManagement"
    
    User->>Main: Start application
    Main->>Main: Set security manager
    Main->>Main: Initialize CLI
    Main->>Main: Preload settings
    Main->>Main: Set LAF theme
    
    alt GUI Mode
        Main->>Viewer: Create GUI
        Main->>Main: Load settings
        Main->>Boot: Call boot()
        Boot->>Boot: Clean temp folder
        Boot->>Boot: Add shutdown hooks
        Boot->>Boot: Start task manager
        Boot->>Viewer: Setup viewer
        Boot->>Viewer: Set visible
        Boot->>Resources: Open files from args
    else CLI Mode
        Main->>Main: Process CLI commands
    end
```

The main initialization sequence in `BytecodeViewer.java` handles:
1. Setting up the security manager to sandbox code execution
2. Processing command-line arguments
3. Loading configuration settings
4. Creating the UI components (in GUI mode)
5. Setting up shutdown hooks
6. Starting the background task manager
7. Opening any files specified on the command line

Sources: [src/main/java/the/bytecode/club/bytecodeviewer/BytecodeViewer.java:164-240](), [src/main/java/the/bytecode/club/bytecodeviewer/BytecodeViewer.java:245-291]()

## Resource Management System

The resource management system handles loading, processing, and maintaining all file resources within the application. This system is responsible for importing various file formats (JAR, APK, DEX, etc.), extracting classes, and making them available for analysis.

### Resource Container Architecture

```mermaid
classDiagram
    class ResourceContainer {
        +String name
        +Map~String, byte[]~ resourceFiles
        +Map~String, ClassNode~ resourceClasses
        +File APKToolContents
        +getClassNode(String name)
        +updateClassNodeBytes()
    }
    
    class BytecodeViewer {
        +Map~String, ResourceContainer~ resourceContainers
        +addResourceContainer(ResourceContainer)
        +getFileContainer(String)
        +getResourceContainers()
    }
    
    class ImportResource {
        +run()
        +openFiles(File[])
    }
    
    BytecodeViewer "1" --> "*" ResourceContainer: manages
    ImportResource --> BytecodeViewer: adds to
    ImportResource --> ResourceContainer: creates
```

Resource containers serve as holders for loaded resources, organizing them by their source file. Each container maintains:
- Reference to the original file
- Map of class names to their ASM ClassNode representations
- Map of resource file names to their raw byte content
- References to any APKTool-processed contents (for APK files)

Sources: [src/main/java/the/bytecode/club/bytecodeviewer/BytecodeViewer.java:134-137](), [src/main/java/the/bytecode/club/bytecodeviewer/BytecodeViewer.java:316-331]()

### Resource Processing Pipeline

The processing of resources follows a pipeline pattern:

```mermaid
flowchart LR
    Input["Input File"] --> ImportResource
    ImportResource --> ResourceContainerImporter
    
    ResourceContainerImporter --> |JAR/ZIP| JarUtils
    ResourceContainerImporter --> |APK| APKTool
    ResourceContainerImporter --> |DEX| Dex2Jar/Enjarify
    
    JarUtils --> ResourceContainer
    APKTool --> ResourceContainer
    Dex2Jar/Enjarify --> ResourceContainer
    
    ResourceContainer --> ResourceListPane
    ResourceListPane --> |".class"| ClassViewer
    ResourceListPane --> |Other| FileViewer
```

When a file is imported:
1. The `ImportResource` thread processes the file(s)
2. Based on file type, appropriate importers are used
3. For JAR/ZIP files, direct extraction occurs
4. For APK files, APKTool processes the Android resources
5. For DEX files, conversion to JAR happens via Dex2Jar or Enjarify
6. All imported resources are stored in a ResourceContainer
7. The UI is updated to display the new resources

Sources: [src/main/java/the/bytecode/club/bytecodeviewer/BytecodeViewer.java:557-573](), [src/main/java/the/bytecode/club/bytecodeviewer/resources/ResourceContainer.java]()

## Decompiler Framework

Bytecode Viewer incorporates multiple decompilers through a unified abstraction layer, allowing users to view decompiled code using their preferred decompiler or compare outputs from different decompilers.

### Decompiler Architecture

```mermaid
classDiagram
    class AbstractDecompiler {
        <<abstract>>
        +decompileClassNode(ClassNode, byte[]) String
        +decompileToZip(String, String) void
    }
    
    class Decompiler {
        <<enum>>
        PROCYON_DECOMPILER
        CFR_DECOMPILER
        FERNFLOWER_DECOMPILER
        BYTECODE_DISASSEMBLER
        SMALI_DISASSEMBLER
        KRAKATAU_DECOMPILER
        KRAKATAU_DISASSEMBLER
        JD_DECOMPILER
        JADX_DECOMPILER
        +getDecompiler() AbstractDecompiler
    }
    
    AbstractDecompiler <|-- ProcyonDecompiler
    AbstractDecompiler <|-- CFRDecompiler
    AbstractDecompiler <|-- FernFlowerDecompiler
    AbstractDecompiler <|-- BytecodeDisassembler
    AbstractDecompiler <|-- SmaliDisassembler
    AbstractDecompiler <|-- KrakatauDecompiler
    AbstractDecompiler <|-- JDDecompiler
    AbstractDecompiler <|-- JADXDecompiler
    
    Decompiler --> AbstractDecompiler: creates
```

The decompiler system uses the Strategy pattern:
1. `AbstractDecompiler` defines the interface for all decompilers
2. Each concrete decompiler implements the decompilation logic
3. The `Decompiler` enum serves as a factory for creating decompiler instances
4. UI components request decompilation through this abstraction

This architecture enables easy extension with new decompilers while maintaining a consistent interface for UI components to interact with any decompiler.

### Decompilation Process

The decompilation process typically follows these steps:

```mermaid
sequenceDiagram
    participant BVP as "BytecodeViewPanel"
    participant Decompiler
    participant Concrete as "Concrete Decompiler"
    participant ExternalRes as "ExternalResources"
    
    BVP->>Decompiler: getDecompiler()
    Decompiler->>Concrete: create
    BVP->>Concrete: decompileClassNode(ClassNode, byte[])
    
    alt External Decompiler
        Concrete->>ExternalRes: getJavaCommand()/getPython2Command()
        ExternalRes-->>Concrete: command
        Concrete->>Concrete: Execute external process
    else Internal Decompiler
        Concrete->>Concrete: Direct decompilation
    end
    
    Concrete-->>BVP: Decompiled source code
    BVP->>BVP: Display in text area
```

The system supports both:
- Java-based decompilers that run in-process (Procyon, CFR, etc.)
- External decompilers that run as separate processes (Krakatau)

Sources: [src/main/java/the/bytecode/club/bytecodeviewer/decompilers/]()

## Plugin System

Bytecode Viewer includes a flexible plugin system that allows users to extend functionality for analyzing and modifying Java bytecode.

### Plugin Architecture

```mermaid
classDiagram
    class Plugin {
        <<interface>>
        +execute(List~ClassNode~)
    }
    
    class PluginManager {
        +runPlugin(File)
        +runPlugin(Plugin)
        +addExceptionUI(ExceptionUI)
        +addConsole(PluginConsole)
    }
    
    class PluginWriter {
        -SearchableRSyntaxTextArea area
        -File savePath
        +save()
        +runPlugin()
    }
    
    class PluginConsole {
        +appendText(String)
        +getTextArea()
    }
    
    class ConcretePlugin {
        +execute(List~ClassNode~)
    }
    
    Plugin <|.. ConcretePlugin
    PluginManager --> Plugin: executes
    PluginWriter --> PluginManager: creates plugins
    PluginManager --> PluginConsole: outputs to
```

The plugin system uses a simple but effective pattern:
1. All plugins implement the `Plugin` interface with a single `execute` method
2. The `PluginManager` handles loading and running plugins
3. `PluginWriter` provides an editor for creating and modifying plugins
4. `PluginConsole` displays output and errors from plugin execution

This architecture allows plugins to be written in Java or JavaScript, and either loaded at runtime or written directly in the application.

### Plugin Execution Flow

```mermaid
flowchart TD
    Start["Start Plugin"] --> LoadPlugin["Load Plugin"]
    LoadPlugin --> ValidatePlugin["Validate Plugin"]
    
    ValidatePlugin --> |"Valid"| PrepareExecution["Prepare Execution Environment"]
    ValidatePlugin --> |"Invalid"| ShowError["Show Error"]
    
    PrepareExecution --> CollectResources["Collect ClassNodes"]
    CollectResources --> ExecutePlugin["Execute Plugin"]
    
    ExecutePlugin --> |"Success"| UpdateUI["Update UI if needed"]
    ExecutePlugin --> |"Error"| HandleException["Handle Exception"]
    
    UpdateUI --> End["End"]
    HandleException --> End
    ShowError --> End
```

Plugins have access to:
- All loaded class files via ASM ClassNode objects
- Ability to modify bytecode
- Utilities for analysis and transformation
- Console output for displaying results

Sources: [src/main/java/the/bytecode/club/bytecodeviewer/plugin/PluginWriter.java:58-346](), [src/main/java/the/bytecode/club/bytecodeviewer/plugin/]()

## User Interface Architecture

The BCV user interface follows a multi-pane layout that organizes functionality into distinct areas.

### UI Component Structure

```mermaid
classDiagram
    class MainViewerGUI {
        +List~VisibleComponent~ uiComponents
        +Workspace workPane
        +ResourceListPane resourcePane
        +SearchBoxPane searchBoxPane
        +JSplitPane splitPane1
        +JSplitPane splitPane2
    }
    
    class Workspace {
        +JTabbedPane tabs
        +getActiveResource()
        +getLastActiveClass()
    }
    
    class ResourceListPane {
        +JTree tree
        +addResourceContainer(ResourceContainer)
    }
    
    class ClassViewer {
        +BytecodeViewPanel bytecodeViewPanel1
        +BytecodeViewPanel bytecodeViewPanel2
        +BytecodeViewPanel bytecodeViewPanel3
    }
    
    class BytecodeViewPanel {
        +DecompilerSelectionPane pane
        +SearchableRSyntaxTextArea textArea
        +refresh()
        +compile()
    }
    
    MainViewerGUI --> Workspace: contains
    MainViewerGUI --> ResourceListPane: contains
    MainViewerGUI --> SearchBoxPane: contains
    Workspace --> ClassViewer: displays
    ClassViewer --> BytecodeViewPanel: contains
```

The main UI components are organized as:
1. Main window (`MainViewerGUI`) containing split panes
2. Left side containing:
   - `ResourceListPane` for navigating loaded resources
   - `SearchBoxPane` for searching across resources
3. Right side containing:
   - `Workspace` with tabs for open resources
   - Each resource tab can show up to three decompilation views

This UI architecture allows users to:
- Browse the structure of loaded resources
- Search across all resources
- View multiple resources simultaneously
- Compare decompilations from different decompilers

Sources: [src/main/java/the/bytecode/club/bytecodeviewer/gui/MainViewerGUI.java:76-343]()

### Component Initialization and Relationships

The UI components are initialized through a structured process that establishes their relationships:

```mermaid
flowchart TD
    Init["MainViewerGUI constructor"] --> BuildMenuBar["Build Menu Bar"]
    BuildMenuBar --> BuildFileMenu["Build File Menu"]
    BuildFileMenu --> BuildViewMenu["Build View Menu"]
    BuildViewMenu --> BuildSettingsMenu["Build Settings Menu"]
    BuildSettingsMenu --> BuildPluginMenu["Build Plugin Menu"]
    BuildPluginMenu --> BuildObfuscateMenu["Build Obfuscate Menu"]
    
    BuildObfuscateMenu --> CreateSplitPanes["Create Split Panes"]
    CreateSplitPanes --> RegisterComponents["Register UI Components"]
    RegisterComponents --> SetDefaultViews["Set Default Views"]
```

The main window layout uses JSplitPane components to organize:
- A vertical split between ResourceListPane and SearchBoxPane
- A horizontal split between the left pane (resources/search) and right pane (workspace)

Sources: [src/main/java/the/bytecode/club/bytecodeviewer/gui/MainViewerGUI.java:294-343]()

## Export and Save System

Bytecode Viewer provides multiple ways to export and save resources after they've been loaded, viewed, or modified.

### Export Options

| Export Type | Purpose | Implementation |
|-------------|---------|----------------|
| Zip/Jar | Save all resources as a JAR/ZIP file | `ZipExport` |
| Runnable JAR | Create an executable JAR with specified main class | `RunnableJarExporter` |
| DEX | Export as Android DEX file | `DexExport` |
| APK | Rebuild as Android APK | `APKExport` |
| Decompiled Source | Export decompiled source code | `ResourceDecompiling` |

### Export Process Flow

```mermaid
flowchart TD
    Start["Export Request"] --> CheckResources["Check Loaded Resources"]
    CheckResources --> |"No Resources"| ShowError["Show Error Message"]
    CheckResources --> |"Has Resources"| AutoCompile["Auto-Compile if needed"]
    
    AutoCompile --> PromptSaveLocation["Prompt for Save Location"]
    PromptSaveLocation --> |"Cancelled"| End["End"]
    PromptSaveLocation --> |"Location Selected"| ProcessExport["Process Export"]
    
    ProcessExport --> |"Zip/Jar"| SaveAsJar["JarUtils.saveAsJar()"]
    ProcessExport --> |"Runnable JAR"| ExportJar["ExportJar Dialog"]
    ProcessExport --> |"DEX"| Dex2JarProcess["Process with Dex2Jar"]
    ProcessExport --> |"APK"| APKToolProcess["Process with APKTool"]
    ProcessExport --> |"Decompiled Source"| Decompile["Decompile with selected decompiler"]
    
    SaveAsJar --> UpdateUI["Update UI Status"]
    ExportJar --> UpdateUI
    Dex2JarProcess --> UpdateUI
    APKToolProcess --> UpdateUI
    Decompile --> UpdateUI
    
    UpdateUI --> End
    ShowError --> End
```

All export operations follow a similar pattern:
1. Verify resources are loaded
2. Auto-compile if needed
3. Prompt for save location
4. Process the export using appropriate tools
5. Update UI status during and after export

Sources: [src/main/java/the/bytecode/club/bytecodeviewer/resources/exporting/impl/ZipExport.java:37-94](), [src/main/java/the/bytecode/club/bytecodeviewer/resources/exporting/impl/RunnableJarExporter.java:35-78](), [src/main/java/the/bytecode/club/bytecodeviewer/resources/exporting/impl/DexExport.java:41-111](), [src/main/java/the/bytecode/club/bytecodeviewer/resources/exporting/impl/APKExport.java:47-146](), [src/main/java/the/bytecode/club/bytecodeviewer/resources/ResourceDecompiling.java:43-280]()

## Global Hotkey System

Bytecode Viewer implements a global hotkey system that provides keyboard shortcuts for common operations throughout the application.

```mermaid
flowchart TD
    KeyEvent["Key Event"] --> CheckTimestamp["Check Last Execution Time"]
    CheckTimestamp --> |"Too Recent"| Ignore["Ignore Event"]
    CheckTimestamp --> |"Sufficient Time Passed"| CheckHotkey["Check Which Hotkey"]
    
    CheckHotkey --> |"Ctrl+O"| OpenFile["Open File"]
    CheckHotkey --> |"Ctrl+N"| NewWorkspace["New Workspace"]
    CheckHotkey --> |"Ctrl+T"| Compile["Compile"]
    CheckHotkey --> |"Ctrl+R"| RunCode["Run Code"]
    CheckHotkey --> |"Ctrl+S"| ExportResources["Export Resources"]
    CheckHotkey --> |"Ctrl+W"| CloseTab["Close Active Tab"]
    CheckHotkey --> |"Ctrl+L"| OpenRecent["Open Recent File"]
    
    OpenFile --> UpdateStatus["Update UI Status"]
    NewWorkspace --> UpdateStatus
    Compile --> UpdateStatus
    RunCode --> UpdateStatus
    ExportResources --> UpdateStatus
    CloseTab --> UpdateStatus
    OpenRecent --> UpdateStatus
```

The hotkey system is implemented in the `GlobalHotKeys` class, which intercepts key events from the Swing UI. Key combinations trigger various actions like:
- Opening files (Ctrl+O)
- Creating a new workspace (Ctrl+N)
- Compiling code (Ctrl+T)
- Running code (Ctrl+R)
- Exporting resources (Ctrl+S)
- Closing tabs (Ctrl+W)
- Opening recent files (Ctrl+L)

Sources: [src/main/java/the/bytecode/club/bytecodeviewer/GlobalHotKeys.java:38-183]()

## Threading and Task Management

Bytecode Viewer uses a task management system to handle background operations without freezing the UI.

```mermaid
classDiagram
    class TaskManager {
        +start()
        +runTask(Runnable)
        +delayLoop(int, Consumer)
    }
    
    class BytecodeViewer {
        +getTaskManager()
        +updateBusyStatus(boolean)
        +clearBusyStatus()
    }
    
    class ImportResource {
        +run()
    }
    
    BytecodeViewer --> TaskManager: uses
    ImportResource --> TaskManager: scheduled on
```

Many operations in BCV run in separate threads:
- Loading resources via `ImportResource` thread
- Compilation via dedicated threads
- Export operations
- Plugin execution
- Decompilation processes

The task manager coordinates these background operations while the UI remains responsive. Status updates are provided to the user through the `updateBusyStatus` method.

Sources: [src/main/java/the/bytecode/club/bytecodeviewer/BytecodeViewer.java:153-157](), [src/main/java/the/bytecode/club/bytecodeviewer/BytecodeViewer.java:642-653]()

## Error Handling and Debugging

BCV implements a centralized error handling system to capture, report, and manage exceptions throughout the application.

```mermaid
flowchart TD
    Exception["Exception Occurs"] --> HandleException["BytecodeViewer.handleException()"]
    HandleException --> IsCLI{"Is CLI Mode?"}
    
    IsCLI --> |"Yes"| PrintStackTrace["Print Stack Trace"]
    IsCLI --> |"No"| CreateExceptionUI["Create ExceptionUI"]
    
    CreateExceptionUI --> ShowDialog["Show Exception Dialog"]
    ShowDialog --> OptionsToUser["Options to user:\n- Report bug\n- Copy details\n- View details"]
```

The error handling system:
1. Centralizes exception handling through `BytecodeViewer.handleException()`
2. Provides different handling for CLI vs. GUI modes
3. In GUI mode, creates a user-friendly ExceptionUI dialog
4. Allows users to report bugs, copy details, or view exception details

This system ensures that exceptions don't crash the application and provides useful information for debugging and reporting issues.

Sources: [src/main/java/the/bytecode/club/bytecodeviewer/BytecodeViewer.java:686-700]()

---

