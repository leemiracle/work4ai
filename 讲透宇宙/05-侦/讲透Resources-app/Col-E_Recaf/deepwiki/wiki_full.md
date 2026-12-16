# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [README.md](README.md)
- [docs/index.html](docs/index.html)
- [recaf-core/src/main/java/software/coley/recaf/Bootstrap.java](recaf-core/src/main/java/software/coley/recaf/Bootstrap.java)
- [recaf-core/src/main/java/software/coley/recaf/ExitCodes.java](recaf-core/src/main/java/software/coley/recaf/ExitCodes.java)
- [recaf-core/src/main/java/software/coley/recaf/ExitDebugLoggingHook.java](recaf-core/src/main/java/software/coley/recaf/ExitDebugLoggingHook.java)
- [recaf-core/src/main/java/software/coley/recaf/services/compile/JavacCompiler.java](recaf-core/src/main/java/software/coley/recaf/services/compile/JavacCompiler.java)
- [recaf-core/src/main/java/software/coley/recaf/util/ClassDefiner.java](recaf-core/src/main/java/software/coley/recaf/util/ClassDefiner.java)
- [recaf-core/src/main/java/software/coley/recaf/util/InternalPath.java](recaf-core/src/main/java/software/coley/recaf/util/InternalPath.java)
- [recaf-core/src/main/java/software/coley/recaf/util/JavaVersion.java](recaf-core/src/main/java/software/coley/recaf/util/JavaVersion.java)
- [recaf-core/src/main/java/software/coley/recaf/util/JdkValidation.java](recaf-core/src/main/java/software/coley/recaf/util/JdkValidation.java)
- [recaf-core/src/main/java/software/coley/recaf/util/ModulesIOUtil.java](recaf-core/src/main/java/software/coley/recaf/util/ModulesIOUtil.java)
- [recaf-core/src/main/java/software/coley/recaf/util/UnsafeIO.java](recaf-core/src/main/java/software/coley/recaf/util/UnsafeIO.java)
- [recaf-ui/src/main/java/software/coley/recaf/Main.java](recaf-ui/src/main/java/software/coley/recaf/Main.java)
- [recaf-ui/src/main/java/software/coley/recaf/ui/pane/editing/jvm/JvmDecompilerPaneConfigurator.java](recaf-ui/src/main/java/software/coley/recaf/ui/pane/editing/jvm/JvmDecompilerPaneConfigurator.java)
- [recaf-ui/src/main/java/software/coley/recaf/util/JFXValidation.java](recaf-ui/src/main/java/software/coley/recaf/util/JFXValidation.java)

</details>



Recaf is a modern Java bytecode editor designed to make working with compiled Java applications accessible and intuitive by abstracting away the complexities of bytecode manipulation. This document provides a high-level introduction to Recaf, its purpose, and key features.

## Purpose and Scope

Recaf serves as a tool for analyzing, editing, and transforming Java and Android bytecode. It aims to simplify bytecode editing by handling complex details like constant pool management, stack frame calculation, and correct instruction selection, allowing users to focus on the logic they want to modify rather than the intricacies of the JVM bytecode format. [README.md:5-6](), [README.md:17-22]()

For detailed information about Recaf's architecture and component interactions, see [Architecture](#1.1).

Sources: [README.md:1-6](), [README.md:17-22]()

## Key Features

Recaf offers a comprehensive set of features for Java bytecode manipulation:

| Feature Category | Description |
|-----------------|-------------|
| Bytecode Editing | High and low-level bytecode editing with abstraction of complex details like the constant pool and stack frames. [README.md:17-22]() |
| Platform Support | Support for standard Java and Android applications. [README.md:24]() |
| Decompilation | Multiple configurable decompilers (Vineflower, CFR, Procyon). [README.md:25]() |
| Recompilation | Built-in compiler (`JavacCompiler`) allowing recompilation of decompiled classes even with missing dependencies. [README.md:26](), [recaf-core/src/main/java/software/coley/recaf/services/compile/JavacCompiler.java:44-45]() |
| Assembly | Bytecode assembler with a simple syntax and stack/variable state visualization. [README.md:27-30]() |
| Analysis | Searching for strings, constants, references, and instruction patterns. [README.md:31]() |
| Deobfuscation | Tools for automatically patching tools-crashing classes and renaming obfuscated members. [README.md:32-37]() |
| Instrumentation | Attach to running Java processes to modify code at runtime. [README.md:38]() |
| Extensibility | Modular API supporting automation via scripts and plugins. [README.md:43-47]() |

For more information about deobfuscation capabilities, see [Deobfuscation Tools](#5.2).

Sources: [README.md:15-39](), [recaf-core/src/main/java/software/coley/recaf/services/compile/JavacCompiler.java:44-58]()

## System Architecture

Recaf is organized around a central bytecode editing core that interacts with specialized components for various transformation, assembly, and navigation tasks. The application is bootstrapped using a CDI (Contexts and Dependency Injection) container via Weld. [recaf-core/src/main/java/software/coley/recaf/Bootstrap.java:20-43]()

```mermaid
graph TD
    subgraph "Bootstrap & Lifecycle"
        Main["Main"]
        Bootstrap["Bootstrap"]
        Weld["Weld CDI Container"]
    end
    
    subgraph "Core Services"
        WorkspaceManager["WorkspaceManager"]
        JavacCompiler["JavacCompiler"]
        PluginManager["PluginManager"]
        ScriptEngine["ScriptEngine"]
    end
    
    subgraph "UI Layer (recaf-ui)"
        RecafApp["RecafApplication (JavaFX)"]
        Editor["Editor Component"]
        DecompilerPane["JvmDecompilerPane"]
    end

    Main --> Bootstrap
    Bootstrap --> Weld
    Weld --> WorkspaceManager
    Weld --> JavacCompiler
    Weld --> PluginManager
    
    Main --> RecafApp
    RecafApp --> Editor
    Editor --> DecompilerPane
    DecompilerPane --> JavacCompiler
```

**High-Level Architecture Overview**

The diagram shows how the major components in Recaf interact:
- `Main` initializes the environment and invokes the `Bootstrap` to create the CDI container. [recaf-ui/src/main/java/software/coley/recaf/Main.java:98-116]()
- `Bootstrap` configures `Weld` to manage the lifecycle of services like `WorkspaceManager` and `JavacCompiler`. [recaf-core/src/main/java/software/coley/recaf/Bootstrap.java:63-84]()
- The UI layer, built with JavaFX, utilizes these services to provide editing capabilities. [recaf-ui/src/main/java/software/coley/recaf/Main.java:132]()

For more detailed information about the architecture, see [Architecture](#1.1).

Sources: [recaf-ui/src/main/java/software/coley/recaf/Main.java:51-134](), [recaf-core/src/main/java/software/coley/recaf/Bootstrap.java:20-86]()

## Core Component Relationships

```mermaid
graph TB
    subgraph "Resource Management"
        Workspace["Workspace"]
        WorkspaceManager["WorkspaceManager"]
        ResourceImporter["ResourceImporter"]
    end
    
    subgraph "Compilation & Assembly"
        JavacCompiler["JavacCompiler"]
        CompilerResult["CompilerResult"]
        JvmAssembler["JvmAssembler"]
    end
    
    subgraph "Decompilation"
        DecompilerManager["DecompilerManager"]
        JvmDecompiler["JvmDecompiler Interface"]
    end
    
    subgraph "Extensibility"
        PluginManager["PluginManager"]
        ScriptEngine["ScriptEngine"]
    end
    
    WorkspaceManager --> Workspace
    ResourceImporter --> Workspace
    
    JavacCompiler --> Workspace
    JavacCompiler --> CompilerResult
    
    DecompilerManager --> JvmDecompiler
    
    PluginManager --> WorkspaceManager
    ScriptEngine --> WorkspaceManager
```

**Core Component Relationships**

This diagram illustrates how Recaf's main components interact:
- `WorkspaceManager` maintains the current `Workspace`, which is the primary data model. [recaf-ui/src/main/java/software/coley/recaf/Main.java:23]()
- `JavacCompiler` uses the `Workspace` to provide a classpath for recompiling classes. [recaf-core/src/main/java/software/coley/recaf/services/compile/JavacCompiler.java:72-76]()
- `DecompilerManager` abstracts the various decompiler implementations. [recaf-ui/src/main/java/software/coley/recaf/pane/editing/jvm/JvmDecompilerPaneConfigurator.java:12]()
- `PluginManager` and `ScriptEngine` allow external code to interact with the workspace and services. [recaf-ui/src/main/java/software/coley/recaf/Main.java:19-21]()

For a deeper understanding of the workspace and resource system, see [Workspace and Resources](#4).

Sources: [recaf-ui/src/main/java/software/coley/recaf/Main.java:17-24](), [recaf-core/src/main/java/software/coley/recaf/services/compile/JavacCompiler.java:44-58]()

## Usage Scenarios

Recaf is designed for a variety of users and use cases:

1. **Developers**: Debugging third-party libraries or examining compiled output.
2. **Security researchers**: Analyzing applications for vulnerabilities or malware behavior.
3. **Reverse engineers**: Deobfuscating applications using built-in mapping and transformation tools. [README.md:32-37]()
4. **Mod developers**: Editing compiled classes for applications like Minecraft.
5. **Educational purposes**: Learning JVM bytecode and class file structures. [README.md:17-22]()

For getting started with Recaf, see [Getting Started](#1.2).

Sources: [README.md:15-39]()

## Extensibility

Recaf is designed to be extended through plugins and scripts:

- **Plugins**: Managed by `PluginManager`, these can register hooks into Recaf's APIs. [recaf-ui/src/main/java/software/coley/recaf/Main.java:19]()
- **Scripts**: Managed by `ScriptEngine`, allowing for quick automation of workspace tasks. [recaf-ui/src/main/java/software/coley/recaf/Main.java:21]()
- **Command Line**: Recaf supports a headless mode for batch processing via `LaunchArguments`. [recaf-ui/src/main/java/software/coley/recaf/Main.java:106-108]()

For more information about development and extending Recaf, see [Developer Guide](#8).

Sources: [README.md:43-51](), [recaf-ui/src/main/java/software/coley/recaf/Main.java:17-23]()

---

# Page: Architecture

# Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [recaf-core/src/main/java/software/coley/recaf/Recaf.java](recaf-core/src/main/java/software/coley/recaf/Recaf.java)
- [recaf-core/src/main/java/software/coley/recaf/analytics/logging/DebuggingLogger.java](recaf-core/src/main/java/software/coley/recaf/analytics/logging/DebuggingLogger.java)
- [recaf-core/src/main/java/software/coley/recaf/analytics/logging/InterceptingLogger.java](recaf-core/src/main/java/software/coley/recaf/analytics/logging/InterceptingLogger.java)
- [recaf-core/src/main/java/software/coley/recaf/analytics/logging/LogConsumer.java](recaf-core/src/main/java/software/coley/recaf/analytics/logging/LogConsumer.java)
- [recaf-core/src/main/java/software/coley/recaf/analytics/logging/Logging.java](recaf-core/src/main/java/software/coley/recaf/analytics/logging/Logging.java)
- [recaf-core/src/main/java/software/coley/recaf/analytics/logging/RecafLoggingFilter.java](recaf-core/src/main/java/software/coley/recaf/analytics/logging/RecafLoggingFilter.java)
- [recaf-core/src/main/java/software/coley/recaf/behavior/PriorityKeys.java](recaf-core/src/main/java/software/coley/recaf/behavior/PriorityKeys.java)
- [recaf-core/src/main/java/software/coley/recaf/behavior/PrioritySortable.java](recaf-core/src/main/java/software/coley/recaf/behavior/PrioritySortable.java)
- [recaf-core/src/main/java/software/coley/recaf/cdi/EagerInitialization.java](recaf-core/src/main/java/software/coley/recaf/cdi/EagerInitialization.java)
- [recaf-core/src/main/java/software/coley/recaf/config/BasicConfigValue.java](recaf-core/src/main/java/software/coley/recaf/config/BasicConfigValue.java)
- [recaf-core/src/main/java/software/coley/recaf/launch/LaunchCommand.java](recaf-core/src/main/java/software/coley/recaf/launch/LaunchCommand.java)
- [recaf-core/src/main/java/software/coley/recaf/services/assembler/WorkspaceFieldValueLookup.java](recaf-core/src/main/java/software/coley/recaf/services/assembler/WorkspaceFieldValueLookup.java)
- [recaf-core/src/main/java/software/coley/recaf/services/file/RecafDirectoriesConfig.java](recaf-core/src/main/java/software/coley/recaf/services/file/RecafDirectoriesConfig.java)
- [recaf-core/src/main/java/software/coley/recaf/services/inheritance/InheritanceGraphService.java](recaf-core/src/main/java/software/coley/recaf/services/inheritance/InheritanceGraphService.java)
- [recaf-core/src/main/java/software/coley/recaf/services/mapping/UniqueKeyMappings.java](recaf-core/src/main/java/software/coley/recaf/services/mapping/UniqueKeyMappings.java)
- [recaf-core/src/main/java/software/coley/recaf/services/workspace/WorkspaceCloseCondition.java](recaf-core/src/main/java/software/coley/recaf/services/workspace/WorkspaceCloseCondition.java)
- [recaf-core/src/main/java/software/coley/recaf/services/workspace/WorkspaceCloseListener.java](recaf-core/src/main/java/software/coley/recaf/services/workspace/WorkspaceCloseListener.java)
- [recaf-core/src/main/java/software/coley/recaf/services/workspace/WorkspaceManager.java](recaf-core/src/main/java/software/coley/recaf/services/workspace/WorkspaceManager.java)
- [recaf-core/src/main/java/software/coley/recaf/services/workspace/WorkspaceOpenListener.java](recaf-core/src/main/java/software/coley/recaf/services/workspace/WorkspaceOpenListener.java)
- [recaf-core/src/main/java/software/coley/recaf/services/workspace/io/WorkspaceExporter.java](recaf-core/src/main/java/software/coley/recaf/services/workspace/io/WorkspaceExporter.java)
- [recaf-core/src/main/java/software/coley/recaf/util/AccessPatcher.java](recaf-core/src/main/java/software/coley/recaf/util/AccessPatcher.java)
- [recaf-core/src/main/java/software/coley/recaf/util/ReflectUtil.java](recaf-core/src/main/java/software/coley/recaf/util/ReflectUtil.java)
- [recaf-core/src/main/java/software/coley/recaf/workspace/model/WorkspaceModificationListener.java](recaf-core/src/main/java/software/coley/recaf/workspace/model/WorkspaceModificationListener.java)
- [recaf-core/src/test/java/software/coley/recaf/BootstrapTest.java](recaf-core/src/test/java/software/coley/recaf/BootstrapTest.java)
- [recaf-core/src/test/java/software/coley/recaf/services/decompile/FallbackDecompilerTest.java](recaf-core/src/test/java/software/coley/recaf/services/decompile/FallbackDecompilerTest.java)
- [recaf-core/src/test/java/software/coley/recaf/services/inheritance/InheritanceAndRenamingTest.java](recaf-core/src/test/java/software/coley/recaf/services/inheritance/InheritanceAndRenamingTest.java)
- [recaf-core/src/test/java/software/coley/recaf/services/inheritance/InheritanceGraphTest.java](recaf-core/src/test/java/software/coley/recaf/services/inheritance/InheritanceGraphTest.java)
- [recaf-ui/src/main/java/software/coley/recaf/RecafApplication.java](recaf-ui/src/main/java/software/coley/recaf/RecafApplication.java)
- [recaf-ui/src/main/java/software/coley/recaf/services/navigation/Navigable.java](recaf-ui/src/main/java/software/coley/recaf/services/navigation/Navigable.java)
- [recaf-ui/src/main/java/software/coley/recaf/services/navigation/NavigableAddListener.java](recaf-ui/src/main/java/software/coley/recaf/services/navigation/NavigableAddListener.java)
- [recaf-ui/src/main/java/software/coley/recaf/services/navigation/NavigableRemoveListener.java](recaf-ui/src/main/java/software/coley/recaf/services/navigation/NavigableRemoveListener.java)
- [recaf-ui/src/main/java/software/coley/recaf/services/navigation/NavigationManager.java](recaf-ui/src/main/java/software/coley/recaf/services/navigation/NavigationManager.java)
- [recaf-ui/src/main/java/software/coley/recaf/ui/control/AutoScrollPane.java](recaf-ui/src/main/java/software/coley/recaf/ui/control/AutoScrollPane.java)
- [recaf-ui/src/main/java/software/coley/recaf/ui/control/VirtualizedScrollPaneWrapper.java](recaf-ui/src/main/java/software/coley/recaf/ui/control/VirtualizedScrollPaneWrapper.java)
- [recaf-ui/src/main/java/software/coley/recaf/ui/docking/DockingManager.java](recaf-ui/src/main/java/software/coley/recaf/ui/docking/DockingManager.java)
- [recaf-ui/src/main/java/software/coley/recaf/ui/docking/EmbeddedBento.java](recaf-ui/src/main/java/software/coley/recaf/ui/docking/EmbeddedBento.java)
- [recaf-ui/src/main/java/software/coley/recaf/ui/pane/WorkspaceExplorerPane.java](recaf-ui/src/main/java/software/coley/recaf/ui/pane/WorkspaceExplorerPane.java)
- [recaf-ui/src/main/java/software/coley/recaf/ui/pane/WorkspaceInformationPane.java](recaf-ui/src/main/java/software/coley/recaf/ui/pane/WorkspaceInformationPane.java)
- [recaf-ui/src/main/java/software/coley/recaf/ui/pane/editing/AbstractContentPane.java](recaf-ui/src/main/java/software/coley/recaf/ui/pane/editing/AbstractContentPane.java)

</details>



This document provides an overview of Recaf's architecture, including the major components, their relationships, and the overall system organization. It explains how the bytecode editor is structured to enable Java and Android bytecode manipulation, deobfuscation, assembly, and analysis.

For information about building Recaf, see [Build System](#2). For details about how the user interface is implemented, see [User Interface](#3).

## Project Structure

Recaf is organized as a modular application with two primary modules:

```mermaid
graph TD
    subgraph "Project Structure"
        Core["recaf-core"]
        UI["recaf-ui"]
    end
    
    UI --> Core
```

- **recaf-core**: Contains the core functionality for bytecode manipulation, workspace management, transformation services, and all non-UI components.
- **recaf-ui**: Implements the user interface using JavaFX and depends on `recaf-core`.

This modular separation allows the core functionality to be used independently of the user interface, which is useful for scripting and automation.

Sources: [recaf-ui/build.gradle:16-17]()

## Dependency Injection (CDI)

Recaf utilizes Weld (Jakarta CDI) for dependency injection and lifecycle management. This allows services to be loosely coupled and easily discoverable.

- **Application Scoping**: Many core services like `WorkspaceManager` and `DockingManager` use `@ApplicationScoped` to maintain state throughout the application's life. [recaf-ui/src/main/java/software/coley/recaf/ui/docking/DockingManager.java:67-68](), [recaf-core/src/main/java/software/coley/recaf/services/inheritance/InheritanceGraphService.java:23-24]()
- **Eager Initialization**: Services that need to start immediately upon application launch are marked with `@EagerInitialization`. [recaf-core/src/main/java/software/coley/recaf/services/inheritance/InheritanceGraphService.java:22-22]()
- **UI Initialization**: The `RecafApplication` triggers a `UiInitializationEvent` after the primary stage is shown, allowing UI-dependent services to finalize setup. [recaf-ui/src/main/java/software/coley/recaf/RecafApplication.java:85-86]()

Sources: [recaf-ui/src/main/java/software/coley/recaf/ui/docking/DockingManager.java:67-68](), [recaf-core/src/main/java/software/coley/recaf/services/inheritance/InheritanceGraphService.java:22-24](), [recaf-ui/src/main/java/software/coley/recaf/RecafApplication.java:8-8](), [recaf-ui/src/main/java/software/coley/recaf/RecafApplication.java:85-86]()

## Workspace and Path Node System

The Workspace model is the backbone of Recaf's data management. It organizes classes and files into a hierarchical structure represented by `PathNode` objects.

### Workspace Hierarchy
- **Workspace**: The root container for a session.
- **WorkspaceResource**: Represents a JAR, APK, or directory.
- **Bundle**: A collection within a resource (e.g., `JvmClassBundle`, `FileBundle`).
- **Info**: The actual data (e.g., `JvmClassInfo`, `FileInfo`).

### Path Node System
Recaf uses a "Path Node" system to represent the location of any entity within a workspace. This is used extensively for navigation and UI synchronization.

```mermaid
graph TD
    WNode["WorkspacePathNode (Workspace)"] --> RNode["ResourcePathNode (WorkspaceResource)"]
    RNode --> BNode["BundlePathNode (Bundle)"]
    BNode --> CNode["ClassPathNode (ClassInfo)"]
    BNode --> FNode["FilePathNode (FileInfo)"]
    CNode --> MNode["MemberPathNode (ClassMember)"]

    style WNode stroke-dasharray: 5 5
```

The `NavigationManager` tracks open `Navigable` UI components by their `PathNode`. When a user clicks a class in the `WorkspaceExplorerPane`, the `NavigationManager` can find if that class is already open or needs to be opened. [recaf-ui/src/main/java/software/coley/recaf/services/navigation/NavigationManager.java:54-65]()

Sources: [recaf-ui/src/main/java/software/coley/recaf/services/navigation/Navigable.java:31-38](), [recaf-ui/src/main/java/software/coley/recaf/services/navigation/NavigationManager.java:22-28](), [recaf-ui/src/main/java/software/coley/recaf/services/navigation/NavigationManager.java:54-65](), [recaf-ui/src/main/java/software/coley/recaf/ui/pane/WorkspaceInformationPane.java:53-62]()

## UI Architecture: Docking and Navigation

Recaf's UI is built on a docking framework (BentoFX) managed by the `DockingManager`.

### Docking System
The `DockingManager` facilitates the creation and management of dockable tabs. It defines specific regions like `ID_CONTAINER_ROOT_TOP` and `ID_CONTAINER_ROOT_BOTTOM`. [recaf-ui/src/main/java/software/coley/recaf/ui/docking/DockingManager.java:71-80]()

### Navigation and Navigable Components
UI components that represent workspace content implement the `Navigable` interface.
- **`getNavigableChildren()`**: Allows the UI to be traversed like a tree. [recaf-ui/src/main/java/software/coley/recaf/services/navigation/Navigable.java:40-43]()
- **`requestFocus()`**: Brings the component to the front. [recaf-ui/src/main/java/software/coley/recaf/services/navigation/Navigable.java:93-95]()
- **`disable()`**: Safely tears down the component when the associated workspace or resource is closed. [recaf-ui/src/main/java/software/coley/recaf/services/navigation/Navigable.java:98-107]()

```mermaid
graph LR
    subgraph "Navigation Flow"
        NavMgr["NavigationManager"] -- "finds" --> NavUI["Navigable UI Component"]
        NavUI -- "has" --> PNode["PathNode"]
        NavMgr -- "listens to" --> Bento["BentoFX Events"]
    end

    subgraph "Code Entities"
        DockMgr["software.coley.recaf.ui.docking.DockingManager"]
        NavInt["software.coley.recaf.services.navigation.Navigable"]
    end

    NavMgr --> DockMgr
    NavUI -.-> NavInt
```

Sources: [recaf-ui/src/main/java/software/coley/recaf/ui/docking/DockingManager.java:68-84](), [recaf-ui/src/main/java/software/coley/recaf/services/navigation/NavigationManager.java:65-80](), [recaf-ui/src/main/java/software/coley/recaf/services/navigation/Navigable.java:30-43](), [recaf-ui/src/main/java/software/coley/recaf/services/navigation/Navigable.java:93-107]()

## Core Services

Recaf provides several high-level services for analysis and configuration:

| Service | Responsibility |
| :--- | :--- |
| `InheritanceGraphService` | Builds and maintains a graph of class hierarchies, enabling `isAssignableFrom` checks and common parent lookups. [recaf-core/src/main/java/software/coley/recaf/services/inheritance/InheritanceGraphService.java:24-29]() |
| `WorkspaceManager` | Manages the lifecycle of the current workspace (open, close, modify). [recaf-ui/src/main/java/software/coley/recaf/RecafApplication.java:47-47]() |
| `RecafDirectoriesConfig` | Manages filesystem paths for logs, plugins, and configuration. [recaf-core/src/main/java/software/coley/recaf/services/file/RecafDirectoriesConfig.java:29-38]() |
| `Logging` | A wrapper around SLF4J that allows UI components to consume log messages in real-time (e.g., `LoggingPane`). [recaf-core/src/main/java/software/coley/recaf/analytics/logging/Logging.java:29-34]() |

### Inheritance Graph Example
The `InheritanceGraph` is used to determine relationships between classes, which is critical for remapping and stack analysis.

```mermaid
graph TD
    IGS["InheritanceGraphService"] -- "creates" --> IG["InheritanceGraph"]
    IG -- "contains" --> IV["InheritanceVertex"]
    IV -- "links to" --> Parents["Parent Vertices"]
    IV -- "links to" --> Children["Child Vertices"]
    
    subgraph "Logic"
        IV -- "check" --> isLibraryMethod["isLibraryMethod()"]
    end
```

Sources: [recaf-core/src/main/java/software/coley/recaf/services/inheritance/InheritanceGraphService.java:24-29](), [recaf-core/src/test/java/software/coley/recaf/services/inheritance/InheritanceGraphTest.java:51-68](), [recaf-core/src/main/java/software/coley/recaf/services/file/RecafDirectoriesConfig.java:29-38](), [recaf-core/src/main/java/software/coley/recaf/analytics/logging/Logging.java:29-34]()

## Application Lifecycle and Startup

Recaf starts via `Bootstrap`, which initializes the CDI container. The UI is then launched via `RecafApplication`.

1.  **CLI Parsing**: `LaunchCommand` parses arguments like `--input` or `--script`. [recaf-core/src/main/java/software/coley/recaf/launch/LaunchCommand.java:30-40]()
2.  **Container Setup**: CDI container is booted.
3.  **UI Launch**: JavaFX `start(Stage)` is called.
4.  **Service Discovery**: Services like `DockingManager` and `WindowManager` are retrieved from the container. [recaf-ui/src/main/java/software/coley/recaf/RecafApplication.java:43-48]()
5.  **Main UI Construction**: `MainMenu` and the docking root are added to the primary scene. [recaf-ui/src/main/java/software/coley/recaf/RecafApplication.java:53-58]()

Sources: [recaf-ui/src/main/java/software/coley/recaf/RecafApplication.java:28-35](), [recaf-ui/src/main/java/software/coley/recaf/RecafApplication.java:43-58](), [recaf-core/src/main/java/software/coley/recaf/launch/LaunchCommand.java:30-40]()

---

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [README.md](README.md)
- [docs/index.html](docs/index.html)
- [recaf-core/src/main/java/software/coley/recaf/Bootstrap.java](recaf-core/src/main/java/software/coley/recaf/Bootstrap.java)
- [recaf-core/src/main/java/software/coley/recaf/ExitCodes.java](recaf-core/src/main/java/software/coley/recaf/ExitCodes.java)
- [recaf-core/src/main/java/software/coley/recaf/ExitDebugLoggingHook.java](recaf-core/src/main/java/software/coley/recaf/ExitDebugLoggingHook.java)
- [recaf-core/src/main/java/software/coley/recaf/services/compile/JavacCompiler.java](recaf-core/src/main/java/software/coley/recaf/services/compile/JavacCompiler.java)
- [recaf-core/src/main/java/software/coley/recaf/util/ClassDefiner.java](recaf-core/src/main/java/software/coley/recaf/util/ClassDefiner.java)
- [recaf-core/src/main/java/software/coley/recaf/util/InternalPath.java](recaf-core/src/main/java/software/coley/recaf/util/InternalPath.java)
- [recaf-core/src/main/java/software/coley/recaf/util/JavaVersion.java](recaf-core/src/main/java/software/coley/recaf/util/JavaVersion.java)
- [recaf-core/src/main/java/software/coley/recaf/util/JdkValidation.java](recaf-core/src/main/java/software/coley/recaf/util/JdkValidation.java)
- [recaf-core/src/main/java/software/coley/recaf/util/ModulesIOUtil.java](recaf-core/src/main/java/software/coley/recaf/util/ModulesIOUtil.java)
- [recaf-core/src/main/java/software/coley/recaf/util/UnsafeIO.java](recaf-core/src/main/java/software/coley/recaf/util/UnsafeIO.java)
- [recaf-ui/src/main/java/software/coley/recaf/Main.java](recaf-ui/src/main/java/software/coley/recaf/Main.java)
- [recaf-ui/src/main/java/software/coley/recaf/ui/control/BoundHyperlink.java](recaf-ui/src/main/java/software/coley/recaf/ui/control/BoundHyperlink.java)
- [recaf-ui/src/main/java/software/coley/recaf/ui/control/PannableView.java](recaf-ui/src/main/java/software/coley/recaf/ui/control/PannableView.java)
- [recaf-ui/src/main/java/software/coley/recaf/ui/pane/WelcomePane.java](recaf-ui/src/main/java/software/coley/recaf/ui/pane/WelcomePane.java)
- [recaf-ui/src/main/java/software/coley/recaf/ui/pane/editing/jvm/JvmDecompilerPaneConfigurator.java](recaf-ui/src/main/java/software/coley/recaf/ui/pane/editing/jvm/JvmDecompilerPaneConfigurator.java)
- [recaf-ui/src/main/java/software/coley/recaf/ui/pane/editing/media/ImagePane.java](recaf-ui/src/main/java/software/coley/recaf/ui/pane/editing/media/ImagePane.java)
- [recaf-ui/src/main/java/software/coley/recaf/util/Icons.java](recaf-ui/src/main/java/software/coley/recaf/util/Icons.java)
- [recaf-ui/src/main/java/software/coley/recaf/util/JFXValidation.java](recaf-ui/src/main/java/software/coley/recaf/util/JFXValidation.java)
- [recaf-ui/src/main/resources/icons/duke_think.png](recaf-ui/src/main/resources/icons/duke_think.png)
- [recaf-ui/src/main/resources/icons/duke_thumbs.png](recaf-ui/src/main/resources/icons/duke_thumbs.png)
- [recaf-ui/src/main/resources/icons/duke_tumble.png](recaf-ui/src/main/resources/icons/duke_tumble.png)
- [recaf-ui/src/main/resources/icons/duke_wave.png](recaf-ui/src/main/resources/icons/duke_wave.png)

</details>



This guide provides technical instructions for installing, building, and launching Recaf, a modern Java bytecode editor. It covers system requirements, the bootstrap process, and command-line configuration.

## System Requirements

Recaf is a Java application that requires a **JDK (Java Development Kit)** version 17 or newer. A standard JRE is insufficient because Recaf utilizes the `javac` compiler API for recompilation features [recaf-ui/src/main/java/software/coley/recaf/Main.java:95-96]().

| Component | Requirement |
| :--- | :--- |
| **Java Runtime** | JDK 17+ (JDK 21+ recommended) [recaf-core/src/main/java/software/coley/recaf/util/JavaVersion.java:24-26]() |
| **Graphics** | JavaFX compatible environment [recaf-ui/src/main/java/software/coley/recaf/util/JFXValidation.java:15-18]() |
| **Memory** | Minimum 2GB RAM recommended for large JAR analysis |

Sources: [README.md:1-46](), [recaf-ui/src/main/java/software/coley/recaf/Main.java:95-96](), [recaf-core/src/main/java/software/coley/recaf/util/JavaVersion.java:24-26]()

## Installation and Build

### Building from Source
Recaf uses Gradle as its build system. The project is structured as a multi-module build, with `recaf-ui` being the primary entry point for the desktop application.

1. **Clone the repository**:
   ```bash
   git clone https://github.com/Col-E/Recaf.git
   ```
2. **Build the Fat JAR**:
   ```bash
   ./gradlew build
   ```
   The resulting artifact is located at `recaf-ui/build/libs/recaf-ui-{VERSION}-all.jar` [README.md:63-65]().

### IDE Setup
To develop Recaf:
1. Import the root `build.gradle` into IntelliJ IDEA or Eclipse.
2. Configure the main class as `software.coley.recaf.Main` [README.md:61-61]().
3. Use the provided code style settings located in the `/setup` directory [CONTRIBUTING.md:70-71]().

Sources: [README.md:55-65](), [CONTRIBUTING.md:70-71]()

## Execution and Bootstrapping

Recaf's entry point is `software.coley.recaf.Main`. It initializes the CDI (Contexts and Dependency Injection) container via `software.coley.recaf.Bootstrap`.

### Application Startup Flow

The following diagram illustrates the transition from the OS entry point to the initialized Recaf environment.

**Startup Logic Flow**
```mermaid
sequenceDiagram
    participant OS as "Operating System"
    participant Main as "software.coley.recaf.Main"
    participant Boot as "software.coley.recaf.Bootstrap"
    participant Weld as "org.jboss.weld.Weld"
    participant UI as "software.coley.recaf.ui.RecafApplication"

    OS->>Main: main(args)
    Main->>Main: JFXValidation.validateJFX()
    Main->>Main: JdkValidation.validateJdk()
    Main->>Boot: get()
    Boot->>Weld: new Weld("recaf")
    Weld-->>Boot: SeContainer
    Boot-->>Main: Recaf Instance
    Main->>Main: fireInitEvent() (InitializationEvent)
    Main->>UI: launch(RecafApplication.class)
```
Sources: [recaf-ui/src/main/java/software/coley/recaf/Main.java:60-116](), [recaf-core/src/main/java/software/coley/recaf/Bootstrap.java:29-49]()

### Initialization Stages
Recaf uses `InitializationEvent` to trigger services marked with `@EagerInitialization` [recaf-ui/src/main/java/software/coley/recaf/Main.java:179-181](). 
- **Headless Mode**: Skips JavaFX initialization and agent setup [recaf-ui/src/main/java/software/coley/recaf/Main.java:123-126]().
- **UI Mode**: Initializes translations (`Lang`), UI scaling, and launches the JavaFX `RecafApplication` [recaf-ui/src/main/java/software/coley/recaf/Main.java:127-133]().

## Command Line Arguments

Recaf uses `picocli` to parse arguments via the `LaunchCommand` class [recaf-ui/src/main/java/software/coley/recaf/Main.java:72-77]().

| Argument | Description |
| :--- | :--- |
| `--help` | Displays usage and all available arguments [README.md:51-51](). |
| `--headless` | Runs Recaf without a GUI, useful for script automation [recaf-ui/src/main/java/software/coley/recaf/Main.java:106-108](). |
| `--script <file>` | Executes a script at startup via the `ScriptEngine` [recaf-ui/src/main/java/software/coley/recaf/Main.java:21-22](). |
| `-javaagent:...` | (Internal) Used for `AccessCheck` to debug JavaFX thread violations [recaf-ui/src/main/java/software/coley/recaf/Main.java:150-153](). |

Sources: [README.md:49-51](), [recaf-ui/src/main/java/software/coley/recaf/Main.java:71-83]()

## Initial Usage: The Welcome Pane

Upon launching the UI, Recaf displays the `WelcomePane`. This component facilitates quick access to recent files and documentation [recaf-ui/src/main/java/software/coley/recaf/ui/pane/WelcomePane.java:60-61]().

**Data Flow: Loading a Workspace**
```mermaid
flowchart TD
    subgraph "Natural Language Space"
        "UserAction"["User drops a JAR file on the WelcomePane"]
    end

    subgraph "Code Entity Space"
        "WelcomePane"["software.coley.recaf.ui.pane.WelcomePane"]
        "DropListener"["software.coley.recaf.ui.dnd.WorkspaceLoadingDropListener"]
        "PathManager"["software.coley.recaf.workspace.PathLoadingManager"]
        "WorkspaceManager"["software.coley.recaf.services.workspace.WorkspaceManager"]
    end

    "UserAction" -- "triggers" --> "WelcomePane"
    "WelcomePane" -- "delegates to" --> "DropListener"
    "DropListener" -- "calls load(List<Path>)" --> "PathManager"
    "PathManager" -- "creates Workspace and calls setCurrent()" --> "WorkspaceManager"
```
Sources: [recaf-ui/src/main/java/software/coley/recaf/ui/pane/WelcomePane.java:63-80](), [recaf-ui/src/main/java/software/coley/recaf/ui/pane/WelcomePane.java:131-145]()

## Diagnostics and Error Handling

Recaf includes a specialized shutdown hook, `ExitDebugLoggingHook`, which captures the exit code and system state if the application crashes or is closed unexpectedly [recaf-core/src/main/java/software/coley/recaf/ExitDebugLoggingHook.java:40-42]().

- **Stack Walking**: It uses the `StackWalker` API to detect the origin of `System.exit(int)` calls [recaf-core/src/main/java/software/coley/recaf/ExitDebugLoggingHook.java:86-89]().
- **Logging**: Detailed logs are written to the base directory configured in `RecafDirectoriesConfig` [recaf-ui/src/main/java/software/coley/recaf/Main.java:187-193]().

Sources: [recaf-core/src/main/java/software/coley/recaf/ExitDebugLoggingHook.java:70-99](), [recaf-ui/src/main/java/software/coley/recaf/Main.java:186-193]()

---

# Page: Build System

# Build System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/build.yml](.github/workflows/build.yml)
- [build.gradle](build.gradle)
- [gradle.properties](gradle.properties)
- [gradle/libs.versions.toml](gradle/libs.versions.toml)
- [gradle/tasks.gradle](gradle/tasks.gradle)
- [gradle/wrapper/gradle-wrapper.properties](gradle/wrapper/gradle-wrapper.properties)
- [recaf-core/build.gradle](recaf-core/build.gradle)
- [recaf-ui/build.gradle](recaf-ui/build.gradle)
- [settings.gradle](settings.gradle)

</details>



This document describes the Gradle-based build system used in Recaf. It covers the multi-module project structure, centralized dependency management via version catalogs, and key build tasks. For details on automated testing and deployment, see [CI/CD Pipeline](#2.1). For local environment setup, see [Developer Setup](#2.2).

## Project Structure

Recaf is organized as a multi-module Gradle project. The root project orchestrates common configurations, while specific functionality is split between core logic and the user interface.

| Module | Purpose |
| :--- | :--- |
| `recaf-core` | Contains the workspace model, bytecode manipulation services, and analysis engines. |
| `recaf-ui` | Contains the JavaFX-based user interface and the application entry point. |

### Module Hierarchy and Build Files

```mermaid
graph TD
    Root["Recaf (Root Project)"]
    Core["[:recaf-core] Module"]
    UI["[:recaf-ui] Module"]
    
    Root --- Settings["settings.gradle"]
    Root --- RootBuild["build.gradle"]
    Root --- Catalog["gradle/libs.versions.toml"]
    
    Root --> Core
    Root --> UI
    UI -- "implementation project(':recaf-core')" --> Core
    
    Core --- CoreBuild["recaf-core/build.gradle"]
    UI --- UIBuild["recaf-ui/build.gradle"]
```

Sources: [settings.gradle:1-4](), [build.gradle:12-16](), [recaf-ui/build.gradle:16-16]()

## Dependency Management

Recaf uses Gradle's Version Catalog (`libs.versions.toml`) to manage all external libraries and plugins in a single location. This ensures version consistency across modules.

### Dependency Categories

The build system categorizes dependencies into bundles for easier inclusion:

*   **Bytecode & Analysis**: Includes `asm`, `jasm`, `cafedude`, and various decompilers (`vineflower`, `cfr`, `procyon`).
*   **Platform Support**: Libraries for Android (`dex`), PE files (`pe`), and ELF files (`jelf`).
*   **UI Framework**: JavaFX modules, `atlantafx` for styling, and `docking` for the window system.
*   **Infrastructure**: `cdi` (Weld) for dependency injection and `logging` (Logback).

### Code-to-Catalog Mapping

The following diagram bridges the names used in `build.gradle` files to the definitions in the version catalog.

```mermaid
graph LR
    subgraph "Code Entity Space (build.gradle)"
        CoreDeps["libs.bundles.asm"]
        UIDeps["libs.atlantafx"]
        JFXPlugin["libs.plugins.javafx"]
    end

    subgraph "Natural Language / Catalog Space (libs.versions.toml)"
        AsmDef["[bundles] asm = ['asm-core', 'asm-analysis', ...]"]
        AtlantaDef["[libraries] atlantafx = { module = 'io.github.mkpaz:atlantafx-base' }"]
        JFXDef["[plugins] javafx = { id = 'org.openjfx.javafxplugin' }"]
    end

    CoreDeps -.-> AsmDef
    UIDeps -.-> AtlantaDef
    JFXPlugin -.-> JFXDef
```

Sources: [gradle/libs.versions.toml:54-191](), [recaf-core/build.gradle:10-40](), [recaf-ui/build.gradle:15-27]()

## Build Tasks and Lifecycle

The build system defines several key tasks to manage the compilation and packaging lifecycle.

### Key Build Tasks

| Task | Module | Description |
| :--- | :--- | :--- |
| `createVersionFile` | `recaf-core` | Automatically generates `RecafBuildConfig.java` with the current version and build timestamp. |
| `test` | Root | Aggregates and runs all subproject tests using JUnit 5. |
| `shadowJar` | `recaf-ui` | Creates a "fat" executable JAR containing all dependencies. |
| `cacheToMavenLocal` | Root | Utility to copy all project dependencies to the local Maven repository for offline use. |

### Compilation Workflow

Recaf targets Java 22. The build process ensures that generated source code is available before the main compilation begins.

```mermaid
graph TD
    Start["./gradlew build"]
    GVersion["conditionalBuildConfigUpdate (gversion)"]
    Compile["compileJava (Java 22)"]
    Test["test (JUnit Platform)"]
    Shadow["shadowJar (recaf-ui)"]
    
    Start --> GVersion
    GVersion --> Compile
    Compile --> Test
    Test --> Shadow
    
    subgraph "Generated Entities"
        RecafBuildConfig["software.coley.recaf.RecafBuildConfig"]
    end
    
    GVersion -- "Generates" --> RecafBuildConfig
    RecafBuildConfig -- "Included in" --> Compile
```

Sources: [build.gradle:58-62](), [recaf-core/build.gradle:48-65](), [recaf-ui/build.gradle:43-54](), [gradle/tasks.gradle:7-10]()

## Common Configurations

Shared logic is defined in the `allprojects` and `subprojects` blocks of the root `build.gradle` file:

*   **Toolchains**: Forces the use of Java 22 (or a version specified via `TARGET_VERSION` environment variable).
*   **Compiler Args**: Enables `-Xlint:unchecked`, `-Xlint:deprecation`, and `-parameters` for reflection support.
*   **Testing**: Configures JUnit 5 with parallel execution enabled and dynamic agent loading for Mockito compatibility.
*   **Exclusions**: Filters out transitive annotation libraries (e.g., `org.checkerframework`, `com.google.code.findbugs`) to keep the classpath clean.

Sources: [build.gradle:38-52](), [build.gradle:58-69](), [build.gradle:79-92]()

## Build Performance

Recaf leverages several Gradle features to maintain fast build times:
*   **Build Cache**: Enabled locally in `settings.gradle` and globally via `gradle.properties`.
*   **Incremental Compilation**: Configured in `JavaCompile` tasks.
*   **Parallel Testing**: JUnit 5 is configured to run tests concurrently.

Sources: [settings.gradle:6-11](), [gradle.properties:1-1](), [build.gradle:68-68](), [build.gradle:85-86]()

---

# Page: CI/CD Pipeline

# CI/CD Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/build.yml](.github/workflows/build.yml)
- [build.gradle](build.gradle)
- [gradle.properties](gradle.properties)
- [gradle/libs.versions.toml](gradle/libs.versions.toml)
- [gradle/tasks.gradle](gradle/tasks.gradle)
- [gradle/wrapper/gradle-wrapper.properties](gradle/wrapper/gradle-wrapper.properties)
- [jitpack.yml](jitpack.yml)
- [recaf-core/build.gradle](recaf-core/build.gradle)
- [recaf-ui/build.gradle](recaf-ui/build.gradle)
- [settings.gradle](settings.gradle)

</details>



This document details the Continuous Integration and Continuous Deployment (CI/CD) pipeline used in Recaf. The pipeline automates testing, building, and releasing processes, ensuring code quality and streamlining the delivery of new versions.

## Overview

Recaf uses GitHub Actions for its CI/CD pipeline, primarily defined in `.github/workflows/build.yml` [[.github/workflows/build.yml:1-18]](). The pipeline ensures that code changes are properly tested before merging and simplifies the release of new versions through JReleaser.

### Data Flow and Code Entity Mapping

The following diagram maps the logical CI/CD stages to the specific Gradle tasks and GitHub Actions entities that implement them.

**Diagram: CI/CD Logic to Code Entity Mapping**
```mermaid
flowchart TD
    subgraph "Natural Language Space"
        Trigger["Workflow Trigger"]
        TestStage["Test & Coverage"]
        ArtifactStage["Artifact Generation"]
        ReleaseStage["Production Release"]
    end

    subgraph "Code Entity Space"
        BuildYaml[".github/workflows/build.yml"]
        GradleTest["./gradlew test"]
        GradleAssemble["./gradlew assemble"]
        JReleaser["jreleaser/release-action"]
        Jacoco["jacocoAggregation"]
    end

    Trigger --> BuildYaml
    TestStage --> GradleTest
    TestStage --> Jacoco
    ArtifactStage --> GradleAssemble
    ReleaseStage --> JReleaser
```
Sources: [.github/workflows/build.yml:1-18](), [build.gradle:143-157](), [.github/workflows/build.yml:145-147]()

## Workflow Triggers

The CI/CD pipeline can be triggered in three ways:
1. **Push**: To the `master` branch [[.github/workflows/build.yml:4-6]]().
2. **Pull Request**: Targeting the `master` branch [[.github/workflows/build.yml:7-9]]().
3. **Workflow Dispatch**: Manual trigger via the GitHub UI, which includes a boolean input `is-a-release` to determine if a production deployment should be attempted [[.github/workflows/build.yml:10-14]]().

## Job Structure

The workflow is divided into three functional jobs that coordinate the lifecycle of a commit.

| Job | Purpose | Key Commands / Actions |
|-----|---------|------------------------|
| `test` | Core validation and snapshot building | `./gradlew test`, `codecov/codecov-action` [[.github/workflows/build.yml:20-68]]() |
| `publish-test-results` | UI reporting for unit tests | `EnricoMi/publish-unit-test-result-action` [[.github/workflows/build.yml:71-89]]() |
| `build-and-release` | Automated deployment via JReleaser | `./gradlew publish`, `jreleaser/release-action` [[.github/workflows/build.yml:93-164]]() |

## Test Job Implementation

The `test` job runs on `ubuntu-latest` using Java 22 [[.github/workflows/build.yml:25-27]](). It is configured with a 10-minute timeout [[.github/workflows/build.yml:28]]().

### Testing and Coverage Pipeline
The job executes `./gradlew test` [[.github/workflows/build.yml:44]](). This triggers the `test` task in the root `build.gradle`, which depends on all subproject tests [[build.gradle:151-152]]().
* **Coverage**: Recaf uses the `jacoco` plugin [[build.gradle:14]](). Coverage is aggregated via the `jacocoAggregation` block, producing both HTML and XML reports [[build.gradle:143-146]]().
* **Exclusions**: To ensure accurate metrics, the pipeline excludes test classes and internal Weld proxies from coverage analysis [[build.gradle:125]]().
* **Reporting**: Coverage data is uploaded to CodeCov using the `CODECOV_TOKEN` secret [[.github/workflows/build.yml:45-48]]().

### Snapshot Artifacts
The job creates a "thin" distribution JAR for testing purposes. It runs `assemble` while skipping test compilation and setting `-Dskip_jfx_bundle=true` [[.github/workflows/build.yml:60]](). This property is checked in `recaf-ui/build.gradle` to determine whether to exclude OpenJFX dependencies from the `shadowJar` [[recaf-ui/build.gradle:8-53]]().

## Release Automation with JReleaser

The `build-and-release` job handles production delivery. It only runs if `is-a-release` is true, the repository is `Col-E/Recaf`, and the branch is `master` [[.github/workflows/build.yml:96]]().

### Version Validation
Before releasing, the pipeline extracts the `PROJECT_VERSION` from Gradle [[.github/workflows/build.yml:119]](). It performs a Git check to ensure no tag exists for the current version [[.github/workflows/build.yml:126]](). This prevents overwriting existing releases.

### Deployment Flow
The release process uses `jreleaser/release-action` with the `full-release` argument [[.github/workflows/build.yml:146-148]]().

**Diagram: Deployment Data Flow**
```mermaid
graph TD
    subgraph "GitHub Environment"
        Secrets["GitHub Secrets\n(GPG Keys, Maven Tokens)"]
    end

    subgraph "Gradle Build"
        PublishTask["./gradlew publish"]
        MavenLocal["mavenLocal()"]
    end

    subgraph "JReleaser Engine"
        JRelAction["jreleaser-action"]
        Sign["GPG Signing"]
        GHRel["GitHub Release Creator"]
    end

    PublishTask --> MavenLocal
    MavenLocal --> JRelAction
    Secrets --> JRelAction
    JRelAction --> Sign
    Sign --> GHRel
    Sign --> MavenCentral["Maven Central / OSSRH"]
```
Sources: [.github/workflows/build.yml:143-156](), [build.gradle:130-139]()

## Build System Integration

The CI/CD pipeline relies on specific configurations in the Gradle build files:
* **Toolchains**: The pipeline and local builds both target Java 22, controlled by the `TARGET_VERSION` environment variable [[build.gradle:58-62]]().
* **Shadowing**: The `recaf-ui` module uses the `shadow` plugin to create executable fat JARs [[recaf-ui/build.gradle:4-43]]().
* **Metadata**: The `recaf-core` module includes a `conditionalBuildConfigUpdate` task that generates `RecafBuildConfig.java`, embedding the version and build timestamp into the compiled code [[recaf-core/build.gradle:48-65]]().

Sources: [build.gradle:58-62](), [recaf-ui/build.gradle:4-43](), [recaf-core/build.gradle:48-65]()

## Dependency Analysis
The CI/CD environment also supports automated dependency updates. The `ben-manes.versions` plugin is applied to all projects [[build.gradle:2-16]](), allowing developers to check for outdated libraries defined in `gradle/libs.versions.toml` [[gradle/libs.versions.toml:1-191]]().

Sources: [build.gradle:2-16](), [gradle/libs.versions.toml:1-191]()

---

# Page: Developer Setup

# Developer Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/build.yml](.github/workflows/build.yml)
- [.gitignore](.gitignore)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [README.md](README.md)
- [build.gradle](build.gradle)
- [docs/index.html](docs/index.html)
- [gradle.properties](gradle.properties)
- [gradle/libs.versions.toml](gradle/libs.versions.toml)
- [gradle/tasks.gradle](gradle/tasks.gradle)
- [gradle/wrapper/gradle-wrapper.properties](gradle/wrapper/gradle-wrapper.properties)
- [recaf-core/build.gradle](recaf-core/build.gradle)
- [recaf-ui/build.gradle](recaf-ui/build.gradle)
- [settings.gradle](settings.gradle)
- [setup/code-style-eclipsej.xml](setup/code-style-eclipsej.xml)
- [setup/code-style-intellij.xml](setup/code-style-intellij.xml)

</details>



This page provides technical details for setting up a development environment for Recaf. Recaf is a multi-module Gradle project requiring Java 22 or higher [build.gradle:58-62]().

## IDE Configuration

Recaf is primarily developed using IntelliJ IDEA, but it supports any IDE capable of importing Gradle projects [README.md:59-61]().

### Project Import
1. Clone the repository: `git clone https://github.com/Col-E/Recaf.git` [README.md:55]().
2. Import the project using the root `build.gradle` file [README.md:60]().
3. Ensure the project SDK is set to Java 22 or higher [build.gradle:60]().

### Code Style
Recaf enforces a specific code style to maintain consistency across the codebase. Configuration files for major IDEs are located in the `/setup` directory [CONTRIBUTING.md:70-71]().

| IDE | Configuration File |
| :--- | :--- |
| **IntelliJ IDEA** | `setup/code-style-intellij.xml` |
| **Eclipse** | `setup/code-style-eclipsej.xml` |

Key style requirements include:
* **Indentation**: Mixed tabs/spaces with a size of 4 [setup/code-style-eclipsej.xml:4-7]().
* **Annotations**: Standardized use of `jakarta.annotation` for nullability [build.gradle:30-31]().
* **Documentation**: Mandatory commenting for public APIs [CONTRIBUTING.md:18]().

### Run Configuration
To run Recaf from within your IDE, create a Java application run configuration with the following parameters:
* **Main Class**: `software.coley.recaf.Main` [recaf-ui/build.gradle:31]()
* **Module**: `recaf-ui` [recaf-ui/build.gradle:16]()
* **VM Options**: `-XX:+EnableDynamicAgentLoading` (Required for Mockito and instrumentation features) [build.gradle:82-83]()

**Sources:** [README.md:53-62](), [CONTRIBUTING.md:68-74](), [build.gradle:30-31](), [recaf-ui/build.gradle:30-32]().

## Build System Integration

Recaf uses a multi-module Gradle structure. The build logic is distributed between the root `build.gradle` and subproject-specific files.

### Module Dependency Flow
The `recaf-ui` module depends on `recaf-core`, which contains the headless logic and service definitions.

#### System Entity Mapping
The following diagram illustrates how Gradle entities map to the physical code structure.

**Gradle Project Structure**
```mermaid
graph TD
    subgraph "Natural Language: Build Project"
        ROOT["Root Project: Recaf"]
    end

    subgraph "Code Entity: Gradle Modules"
        CORE[":recaf-core"]
        UI[":recaf-ui"]
    end

    ROOT --> CORE
    ROOT --> UI
    UI -- "implementation project(':recaf-core')" --> CORE
    
    CORE -- "Source Set" --> GEN_JAVA["src/generated/java"]
    CORE -- "Source Set" --> MAIN_JAVA["src/main/java"]
```
**Sources:** [settings.gradle:1-4](), [recaf-ui/build.gradle:16](), [recaf-core/build.gradle:67-74]().

### Build Lifecycle and Tasks
Recaf utilizes several custom Gradle plugins and tasks to manage code generation and artifacts.

* **gversion**: Automatically generates `software.coley.recaf.RecafBuildConfig` containing version and build timestamps [recaf-core/build.gradle:56-65]().
* **Shadow**: Used in `recaf-ui` to create a fat-jar (all-in-one) distribution [recaf-ui/build.gradle:43-54]().
* **Jacoco**: Aggregates test coverage across all modules [build.gradle:143-146]().

**Sources:** [recaf-core/build.gradle:48-65](), [recaf-ui/build.gradle:1-5](), [build.gradle:142-157]().

## Offline Development and Local Publishing

For developers working on libraries that Recaf depends on (e.g., `cafedude`, `lljzip`), or for those needing to work offline, Recaf is configured to prioritize `mavenLocal()`.

### cacheToMavenLocal Utility
The build system is configured to publish all subproject artifacts to the local Maven repository. This is useful for testing Recaf as a dependency in other projects or for local versioning.

**Publication Flow**
```mermaid
graph LR
    subgraph "Code Entity: Gradle Tasks"
        PUB["publishToMavenLocal"]
        PUB_TASK["mavenJava(MavenPublication)"]
    end

    subgraph "Data Flow: Artifact Storage"
        LOCAL_M2["~/.m2/repository/software/coley/"]
    end

    PUB --> PUB_TASK
    PUB_TASK --> LOCAL_M2
```

The root `build.gradle` defines the publication logic:
1. It applies the `maven-publish` plugin to all subprojects [build.gradle:15]().
2. It configures the `mavenJava` publication to include the Java component [build.gradle:132-134]().
3. It sets `mavenLocal()` as a target repository [build.gradle:137-139]().

### Repository Resolution Order
To support local development, the `repositories` block in `allprojects` is ordered as follows:
1. `mavenLocal()` [build.gradle:19]()
2. `mavenCentral()` [build.gradle:20]()
3. `google()` [build.gradle:21]()
4. `JitPack` [build.gradle:22-25]()

This ensures that if a local version of a dependency exists in your `.m2` folder, it will be used instead of the remote version.

**Sources:** [build.gradle:12-26](), [build.gradle:129-140]().

## Dependency Management

Recaf uses a Gradle Version Catalog (`gradle/libs.versions.toml`) to centralize dependency management. This ensures that all modules use consistent versions of libraries like ASM or CDI.

### Key Dependencies
| Group | Libraries | Role |
| :--- | :--- | :--- |
| **Bytecode** | `asm`, `cafedude`, `jasm` | Manipulation and parsing [gradle/libs.versions.toml:151-166]() |
| **UI** | `atlantafx`, `bento-fx`, `richtextfx` | Theming, docking, and code editing [gradle/libs.versions.toml:65, 82, 142]() |
| **Injection** | `weld-se-core`, `jakarta.enterprise.cdi-api` | CDI implementation [gradle/libs.versions.toml:171-174]() |
| **Decompilers** | `vineflower`, `cfr`, `procyon` | Java decompilation engines [gradle/libs.versions.toml:146, 75, 135]() |

**Sources:** [gradle/libs.versions.toml:1-186]().

---

# Page: User Interface

# User Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [recaf-core/src/main/java/software/coley/recaf/behavior/PriorityKeys.java](recaf-core/src/main/java/software/coley/recaf/behavior/PriorityKeys.java)
- [recaf-core/src/main/java/software/coley/recaf/behavior/PrioritySortable.java](recaf-core/src/main/java/software/coley/recaf/behavior/PrioritySortable.java)
- [recaf-core/src/main/java/software/coley/recaf/cdi/EagerInitialization.java](recaf-core/src/main/java/software/coley/recaf/cdi/EagerInitialization.java)
- [recaf-core/src/main/java/software/coley/recaf/services/assembler/WorkspaceFieldValueLookup.java](recaf-core/src/main/java/software/coley/recaf/services/assembler/WorkspaceFieldValueLookup.java)
- [recaf-core/src/main/java/software/coley/recaf/services/callgraph/CallGraphUpdater.java](recaf-core/src/main/java/software/coley/recaf/services/callgraph/CallGraphUpdater.java)
- [recaf-core/src/main/java/software/coley/recaf/services/callgraph/MethodVertex.java](recaf-core/src/main/java/software/coley/recaf/services/callgraph/MethodVertex.java)
- [recaf-core/src/main/java/software/coley/recaf/services/callgraph/MutableMethodVertex.java](recaf-core/src/main/java/software/coley/recaf/services/callgraph/MutableMethodVertex.java)
- [recaf-core/src/main/java/software/coley/recaf/services/mapping/UniqueKeyMappings.java](recaf-core/src/main/java/software/coley/recaf/services/mapping/UniqueKeyMappings.java)
- [recaf-core/src/main/java/software/coley/recaf/services/workspace/WorkspaceCloseCondition.java](recaf-core/src/main/java/software/coley/recaf/services/workspace/WorkspaceCloseCondition.java)
- [recaf-core/src/main/java/software/coley/recaf/services/workspace/WorkspaceCloseListener.java](recaf-core/src/main/java/software/coley/recaf/services/workspace/WorkspaceCloseListener.java)
- [recaf-core/src/main/java/software/coley/recaf/services/workspace/WorkspaceOpenListener.java](recaf-core/src/main/java/software/coley/recaf/services/workspace/WorkspaceOpenListener.java)
- [recaf-core/src/main/java/software/coley/recaf/workspace/model/WorkspaceModificationListener.java](recaf-core/src/main/java/software/coley/recaf/workspace/model/WorkspaceModificationListener.java)
- [recaf-ui/src/main/java/software/coley/recaf/services/cell/context/BasicClassContextMenuProviderFactory.java](recaf-ui/src/main/java/software/coley/recaf/services/cell/context/BasicClassContextMenuProviderFactory.java)
- [recaf-ui/src/main/java/software/coley/recaf/services/cell/context/BasicFieldContextMenuProviderFactory.java](recaf-ui/src/main/java/software/coley/recaf/services/cell/context/BasicFieldContextMenuProviderFactory.java)
- [recaf-ui/src/main/java/software/coley/recaf/services/cell/context/BasicMethodContextMenuProviderFactory.java](recaf-ui/src/main/java/software/coley/recaf/services/cell/context/BasicMethodContextMenuProviderFactory.java)
- [recaf-ui/src/main/java/software/coley/recaf/services/navigation/Actions.java](recaf-ui/src/main/java/software/coley/recaf/services/navigation/Actions.java)
- [recaf-ui/src/main/java/software/coley/recaf/ui/control/graph/MethodCallGraphTreePane.java](recaf-ui/src/main/java/software/coley/recaf/ui/control/graph/MethodCallGraphTreePane.java)
- [recaf-ui/src/main/java/software/coley/recaf/ui/control/graph/MethodCallGraphTreesPane.java](recaf-ui/src/main/java/software/coley/recaf/ui/control/graph/MethodCallGraphTreesPane.java)
- [recaf-ui/src/main/java/software/coley/recaf/ui/control/popup/OpenUrlPopup.java](recaf-ui/src/main/java/software/coley/recaf/ui/control/popup/OpenUrlPopup.java)
- [recaf-ui/src/main/java/software/coley/recaf/ui/docking/DockingManager.java](recaf-ui/src/main/java/software/coley/recaf/ui/docking/DockingManager.java)
- [recaf-ui/src/main/java/software/coley/recaf/ui/docking/EmbeddedBento.java](recaf-ui/src/main/java/software/coley/recaf/ui/docking/EmbeddedBento.java)
- [recaf-ui/src/main/java/software/coley/recaf/ui/menubar/FileMenu.java](recaf-ui/src/main/java/software/coley/recaf/ui/menubar/FileMenu.java)
- [recaf-ui/src/main/java/software/coley/recaf/ui/pane/RemoteVirtualMachinesPane.java](recaf-ui/src/main/java/software/coley/recaf/ui/pane/RemoteVirtualMachinesPane.java)
- [recaf-ui/src/main/java/software/coley/recaf/ui/pane/editing/AbstractContentPane.java](recaf-ui/src/main/java/software/coley/recaf/ui/pane/editing/AbstractContentPane.java)
- [recaf-ui/src/main/java/software/coley/recaf/ui/pane/editing/assembler/JvmStackAnalysisPane.java](recaf-ui/src/main/java/software/coley/recaf/ui/pane/editing/assembler/JvmStackAnalysisPane.java)
- [recaf-ui/src/main/java/software/coley/recaf/ui/pane/editing/assembler/JvmVariablesPane.java](recaf-ui/src/main/java/software/coley/recaf/ui/pane/editing/assembler/JvmVariablesPane.java)
- [recaf-ui/src/main/java/software/coley/recaf/ui/pane/editing/assembler/TypeTableCell.java](recaf-ui/src/main/java/software/coley/recaf/ui/pane/editing/assembler/TypeTableCell.java)
- [recaf-ui/src/main/java/software/coley/recaf/ui/pane/search/SearchContextSource.java](recaf-ui/src/main/java/software/coley/recaf/ui/pane/search/SearchContextSource.java)
- [recaf-ui/src/main/java/software/coley/recaf/ui/window/ConfigWindow.java](recaf-ui/src/main/java/software/coley/recaf/ui/window/ConfigWindow.java)
- [recaf-ui/src/main/java/software/coley/recaf/ui/window/MappingApplicationWindow.java](recaf-ui/src/main/java/software/coley/recaf/ui/window/MappingApplicationWindow.java)
- [recaf-ui/src/main/java/software/coley/recaf/ui/window/MappingProgressWindow.java](recaf-ui/src/main/java/software/coley/recaf/ui/window/MappingProgressWindow.java)
- [recaf-ui/src/main/java/software/coley/recaf/ui/window/QuickNavWindow.java](recaf-ui/src/main/java/software/coley/recaf/ui/window/QuickNavWindow.java)
- [recaf-ui/src/main/java/software/coley/recaf/ui/window/RecafStage.java](recaf-ui/src/main/java/software/coley/recaf/ui/window/RecafStage.java)
- [recaf-ui/src/main/java/software/coley/recaf/ui/window/RemoteVirtualMachinesWindow.java](recaf-ui/src/main/java/software/coley/recaf/ui/window/RemoteVirtualMachinesWindow.java)
- [recaf-ui/src/main/java/software/coley/recaf/util/SceneUtils.java](recaf-ui/src/main/java/software/coley/recaf/util/SceneUtils.java)
- [recaf-ui/src/main/resources/style/recaf.css](recaf-ui/src/main/resources/style/recaf.css)
- [recaf-ui/src/main/resources/style/tweaks.css](recaf-ui/src/main/resources/style/tweaks.css)

</details>



This document provides an overview of Recaf's user interface architecture, components, and design patterns. Recaf's UI is built on JavaFX and utilizes the **BentoFX** docking system to provide a flexible, multi-window environment for bytecode analysis and manipulation.

## UI Architecture Overview

Recaf's UI is primarily contained within the `recaf-ui` module and follows a component-based design managed by CDI (Weld). The interface is organized around a central docking system that manages various tool panes and editor windows.

### Main Window and Docking System
The `DockingManager` [recaf-ui/src/main/java/software/coley/recaf/ui/docking/DockingManager.java:68-68]() is the central service responsible for managing the layout. It uses BentoFX to handle `Dockable` [recaf-ui/src/main/java/software/coley/recaf/ui/pane/editing/AbstractContentPane.java:15-15]() components, which can be dragged, docked, or floated into separate windows.

*   **Root Layout**: The UI is split into a top region (`layout-root-top`) for primary editors and a bottom region (`layout-root-bottom`) for tools like logging [recaf-ui/src/main/java/software/coley/recaf/ui/docking/DockingManager.java:78-80]().
*   **Workspace Explorer**: When a workspace is open, the `WorkspaceExplorerPane` is docked to the left [recaf-ui/src/main/java/software/coley/recaf/ui/docking/DockingManager.java:73-74]().
*   **Welcome Screen**: When no workspace is loaded, a `WelcomePane` is displayed [recaf-ui/src/main/java/software/coley/recaf/ui/docking/DockingManager.java:60-60]().

### UI Component Relationships

```mermaid
graph TD
    subgraph "Core UI Services"
        WindowManager["WindowManager"]
        DockingManager["DockingManager"]
        Actions["Actions Service"]
    end

    subgraph "Main Components"
        MainMenu["MainMenu"]
        WorkspaceExplorer["WorkspaceExplorerPane"]
        ContentPane["AbstractContentPane"]
    end

    subgraph "Editor Implementation"
        JvmClassPane["JvmClassPane"]
        AndroidClassPane["AndroidClassPane"]
        FilePane["FilePane"]
        AssemblerPane["AssemblerPane"]
    end

    WindowManager --> DockingManager
    DockingManager --> WorkspaceExplorer
    DockingManager --> ContentPane
    
    ContentPane -- "specialized by" --> JvmClassPane
    ContentPane -- "specialized by" --> AndroidClassPane
    ContentPane -- "specialized by" --> FilePane
    
    Actions -- "triggers display in" --> ContentPane
    Actions -- "opens" --> AssemblerPane
```
Sources: [recaf-ui/src/main/java/software/coley/recaf/ui/docking/DockingManager.java:68-160](), [recaf-ui/src/main/java/software/coley/recaf/services/navigation/Actions.java:142-160]()

## Core UI Components

### Navigation and Actions
The `Actions` [recaf-ui/src/main/java/software/coley/recaf/services/navigation/Actions.java:142-142]() service acts as the bridge between the core logic and the UI. It provides high-level methods for common tasks:
*   **Navigation**: `gotoDeclaration` methods for classes and members [recaf-ui/src/main/java/software/coley/recaf/services/navigation/Actions.java:247-280]().
*   **Editing**: Opening the assembler [recaf-ui/src/main/java/software/coley/recaf/services/navigation/Actions.java:490-490]() or adding members [recaf-ui/src/main/java/software/coley/recaf/services/navigation/Actions.java:708-708]().
*   **Search**: Opening various search panes (String, Number, Reference) [recaf-ui/src/main/java/software/coley/recaf/services/navigation/Actions.java:401-440]().

### Menus and Context Menus
Recaf uses a context-aware menu system. The `MainMenu` contains standard categories like `FileMenu` [recaf-ui/src/main/java/software/coley/recaf/ui/menubar/FileMenu.java:51-51](), while specialized factories generate context menus for workspace items.

| Factory Class | Purpose |
| :--- | :--- |
| `BasicClassContextMenuProviderFactory` | Generates menus for JVM and Android classes [recaf-ui/src/main/java/software/coley/recaf/services/cell/context/BasicClassContextMenuProviderFactory.java:40-41]() |
| `BasicMethodContextMenuProviderFactory` | Handles method-specific actions like "Go to declaration" or "Open Assembler" [recaf-ui/src/main/java/software/coley/recaf/services/cell/context/BasicMethodContextMenuProviderFactory.java:43-43]() |
| `BasicFieldContextMenuProviderFactory` | Handles field-specific actions |

### Quick Navigation
The `QuickNavWindow` [recaf-ui/src/main/java/software/coley/recaf/ui/window/QuickNavWindow.java:83-83]() provides a "Search Everywhere" style interface (typically bound to `Ctrl+G`). It allows for rapid filtering and jumping to classes, members, or files across the entire workspace [recaf-ui/src/main/java/software/coley/recaf/ui/window/QuickNavWindow.java:92-160]().

## Visual Design and Styling

Recaf uses **AtlantaFX** for its modern look and feel, supplemented by custom CSS tweaks.
*   **Theming**: Styles are defined in `recaf.css` and `tweaks.css` [recaf-ui/src/main/resources/style/tweaks.css:1-1]().
*   **Icons**: Recaf uses the **Ikonli** library, specifically the `CarbonIcons` set [recaf-ui/src/main/java/software/coley/recaf/ui/docking/DockingManager.java:19-19]().
*   **Fonts**: Monospaced code is rendered using 'JetBrains Mono' [recaf-ui/src/main/resources/style/tweaks.css:41-43]().

### Code-to-UI Mapping

This diagram maps internal code services to the UI components they manage.

```mermaid
graph LR
    subgraph "Backend Services"
        AttachManager["AttachManager"]
        WorkspaceManager["WorkspaceManager"]
        SearchService["SearchService"]
    end

    subgraph "UI Views"
        RemoteVM["RemoteVirtualMachinesPane"]
        Explorer["WorkspaceExplorerPane"]
        SearchPane["AbstractSearchPane"]
    end

    AttachManager -- "feeds data to" --> RemoteVM
    WorkspaceManager -- "structure shown in" --> Explorer
    SearchService -- "results displayed in" --> SearchPane

    RemoteVM -- "managed by" --> RemoteVMWindow["RemoteVirtualMachinesWindow"]
    Explorer -- "docked via" --> DockingManager
```
Sources: [recaf-ui/src/main/java/software/coley/recaf/ui/pane/RemoteVirtualMachinesPane.java:89-105](), [recaf-ui/src/main/java/software/coley/recaf/ui/docking/DockingManager.java:153-160]()

## Specialized Panes

Recaf includes several highly specialized panes for deep analysis:
*   **Assembler Tools**: The `JvmVariablesPane` [recaf-ui/src/main/java/software/coley/recaf/ui/pane/editing/assembler/JvmVariablesPane.java:72-72]() and `JvmStackAnalysisPane` [recaf-ui/src/main/java/software/coley/recaf/ui/pane/editing/assembler/JvmStackAnalysisPane.java:51-51]() provide real-time feedback during bytecode assembly, showing local variable states and stack frames at the current caret position [recaf-ui/src/main/java/software/coley/recaf/ui/pane/editing/assembler/JvmStackAnalysisPane.java:107-150]().
*   **Remote VM Attach**: The `RemoteVirtualMachinesPane` [recaf-ui/src/main/java/software/coley/recaf/ui/pane/RemoteVirtualMachinesPane.java:89-89]() allows users to attach Recaf to running JVM processes via the Attach API [recaf-ui/src/main/java/software/coley/recaf/ui/pane/RemoteVirtualMachinesPane.java:124-160]().

---

## Child Pages

For more detailed information on specific UI subsystems, refer to the following pages:

- [Editing System](#3.1) — Details on the rich text `Editor`, decompiler panes, and how class/file content is displayed and modified.
- [Internationalization](#3.2) — Information on the `.lang` file format and the `Lang` utility for multi-language support.
- [Workspace Tree and Navigation](#3.3) — How the workspace is represented as a tree and the logic behind the `NavigationManager`.
- [Search UI](#3.4) — A deep dive into the various search panes and the Quick Nav system.

---

# Page: Editing System

# Editing System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [recaf-core/src/main/java/software/coley/recaf/info/ArscFileInfo.java](recaf-core/src/main/java/software/coley/recaf/info/ArscFileInfo.java)
- [recaf-core/src/main/java/software/coley/recaf/info/BasicArscFileInfo.java](recaf-core/src/main/java/software/coley/recaf/info/BasicArscFileInfo.java)
- [recaf-core/src/main/java/software/coley/recaf/info/JvmClassInfo.java](recaf-core/src/main/java/software/coley/recaf/info/JvmClassInfo.java)
- [recaf-core/src/main/java/software/coley/recaf/info/properties/builtin/ReferencedClassesProperty.java](recaf-core/src/main/java/software/coley/recaf/info/properties/builtin/ReferencedClassesProperty.java)
- [recaf-core/src/main/java/software/coley/recaf/info/properties/builtin/StringDefinitionsProperty.java](recaf-core/src/main/java/software/coley/recaf/info/properties/builtin/StringDefinitionsProperty.java)
- [recaf-core/src/main/java/software/coley/recaf/services/compile/CompilerDiagnostic.java](recaf-core/src/main/java/software/coley/recaf/services/compile/CompilerDiagnostic.java)
- [recaf-core/src/main/java/software/coley/recaf/util/DesktopUtil.java](recaf-core/src/main/java/software/coley/recaf/util/DesktopUtil.java)
- [recaf-core/src/main/java/software/coley/recaf/util/PlatformType.java](recaf-core/src/main/java/software/coley/recaf/util/PlatformType.java)
- [recaf-core/src/main/java/software/coley/recaf/util/android/AndroidRes.java](recaf-core/src/main/java/software/coley/recaf/util/android/AndroidRes.java)
- [recaf-core/src/main/java/software/coley/recaf/util/visitors/TypeVisitor.java](recaf-core/src/main/java/software/coley/recaf/util/visitors/TypeVisitor.java)
- [recaf-ui/src/main/java/software/coley/recaf/services/cell/icon/BasicFileIconProviderFactory.java](recaf-ui/src/main/java/software/coley/recaf/services/cell/icon/BasicFileIconProviderFactory.java)
- [recaf-ui/src/main/java/software/coley/recaf/ui/config/MemberDisplayFormatConfig.java](recaf-ui/src/main/java/software/coley/recaf/ui/config/MemberDisplayFormatConfig.java)
- [recaf-ui/src/main/java/software/coley/recaf/ui/control/richtext/Editor.java](recaf-ui/src/main/java/software/coley/recaf/ui/control/richtext/Editor.java)
- [recaf-ui/src/main/java/software/coley/recaf/ui/control/richtext/linegraphics/AbstractTextBoundLineGraphicFactory.java](recaf-ui/src/main/java/software/coley/recaf/ui/control/richtext/linegraphics/AbstractTextBoundLineGraphicFactory.java)
- [recaf-ui/src/main/java/software/coley/recaf/ui/control/richtext/linegraphics/LineContainer.java](recaf-ui/src/main/java/software/coley/recaf/ui/control/richtext/linegraphics/LineContainer.java)
- [recaf-ui/src/main/java/software/coley/recaf/ui/control/richtext/linegraphics/LineGraphicFactory.java](recaf-ui/src/main/java/software/coley/recaf/ui/control/richtext/linegraphics/LineGraphicFactory.java)
- [recaf-ui/src/main/java/software/coley/recaf/ui/control/richtext/linegraphics/LineNumberFactory.java](recaf-ui/src/main/java/software/coley/recaf/ui/control/richtext/linegraphics/LineNumberFactory.java)
- [recaf-ui/src/main/java/software/coley/recaf/ui/control/richtext/linegraphics/RootLineGraphicFactory.java](recaf-ui/src/main/java/software/coley/recaf/ui/control/richtext/linegraphics/RootLineGraphicFactory.java)
- [recaf-ui/src/main/java/software/coley/recaf/ui/control/richtext/problem/Problem.java](recaf-ui/src/main/java/software/coley/recaf/ui/control/richtext/problem/Problem.java)
- [recaf-ui/src/main/java/software/coley/recaf/ui/control/richtext/problem/ProblemGutterGraphicFactory.java](recaf-ui/src/main/java/software/coley/recaf/ui/control/richtext/problem/ProblemGutterGraphicFactory.java)
- [recaf-ui/src/main/java/software/coley/recaf/ui/control/richtext/problem/ProblemSquiggleGraphicFactory.java](recaf-ui/src/main/java/software/coley/recaf/ui/control/richtext/problem/ProblemSquiggleGraphicFactory.java)
- [recaf-ui/src/main/java/software/coley/recaf/ui/control/richtext/problem/ProblemTracking.java](recaf-ui/src/main/java/software/coley/recaf/ui/control/richtext/problem/ProblemTracking.java)
- [recaf-ui/src/main/java/software/coley/recaf/ui/control/richtext/source/JavaContextActionSupport.java](recaf-ui/src/main/java/software/coley/recaf/ui/control/richtext/source/JavaContextActionSupport.java)
- [recaf-ui/src/main/java/software/coley/recaf/ui/pane/CommentEditPane.java](recaf-ui/src/main/java/software/coley/recaf/ui/pane/CommentEditPane.java)
- [recaf-ui/src/main/java/software/coley/recaf/ui/pane/ScriptManagerPane.java](recaf-ui/src/main/java/software/coley/recaf/ui/pane/ScriptManagerPane.java)
- [recaf-ui/src/main/java/software/coley/recaf/ui/pane/SystemInformationPane.java](recaf-ui/src/main/java/software/coley/recaf/ui/pane/SystemInformationPane.java)
- [recaf-ui/src/main/java/software/coley/recaf/ui/pane/editing/AbstractDecompilePane.java](recaf-ui/src/main/java/software/coley/recaf/ui/pane/editing/AbstractDecompilePane.java)
- [recaf-ui/src/main/java/software/coley/recaf/ui/pane/editing/FileDisplayMode.java](recaf-ui/src/main/java/software/coley/recaf/ui/pane/editing/FileDisplayMode.java)
- [recaf-ui/src/main/java/software/coley/recaf/ui/pane/editing/FilePane.java](recaf-ui/src/main/java/software/coley/recaf/ui/pane/editing/FilePane.java)
- [recaf-ui/src/main/java/software/coley/recaf/ui/pane/editing/ProblemOverlay.java](recaf-ui/src/main/java/software/coley/recaf/ui/pane/editing/ProblemOverlay.java)
- [recaf-ui/src/main/java/software/coley/recaf/ui/pane/editing/android/AndroidDecompilerPane.java](recaf-ui/src/main/java/software/coley/recaf/ui/pane/editing/android/AndroidDecompilerPane.java)
- [recaf-ui/src/main/java/software/coley/recaf/ui/pane/editing/assembler/ControlFlowLines.java](recaf-ui/src/main/java/software/coley/recaf/ui/pane/editing/assembler/ControlFlowLines.java)
- [recaf-ui/src/main/java/software/coley/recaf/ui/pane/editing/assembler/JvmExpressionCompilerPane.java](recaf-ui/src/main/java/software/coley/recaf/ui/pane/editing/assembler/JvmExpressionCompilerPane.java)
- [recaf-ui/src/main/java/software/coley/recaf/ui/pane/editing/assembler/SnippetsPane.java](recaf-ui/src/main/java/software/coley/recaf/ui/pane/editing/assembler/SnippetsPane.java)
- [recaf-ui/src/main/java/software/coley/recaf/ui/pane/editing/binary/ArscPane.java](recaf-ui/src/main/java/software/coley/recaf/ui/pane/editing/binary/ArscPane.java)
- [recaf-ui/src/main/java/software/coley/recaf/ui/pane/editing/binary/DecodingXmlPane.java](recaf-ui/src/main/java/software/coley/recaf/ui/pane/editing/binary/DecodingXmlPane.java)
- [recaf-ui/src/main/java/software/coley/recaf/ui/pane/editing/jvm/JvmClassEditorType.java](recaf-ui/src/main/java/software/coley/recaf/ui/pane/editing/jvm/JvmClassEditorType.java)
- [recaf-ui/src/main/java/software/coley/recaf/ui/pane/editing/jvm/JvmClassPane.java](recaf-ui/src/main/java/software/coley/recaf/ui/pane/editing/jvm/JvmClassPane.java)
- [recaf-ui/src/main/java/software/coley/recaf/ui/pane/editing/jvm/JvmDecompilerPane.java](recaf-ui/src/main/java/software/coley/recaf/ui/pane/editing/jvm/JvmDecompilerPane.java)
- [recaf-ui/src/main/java/software/coley/recaf/ui/pane/editing/jvm/lowlevel/ClassElement.java](recaf-ui/src/main/java/software/coley/recaf/ui/pane/editing/jvm/lowlevel/ClassElement.java)
- [recaf-ui/src/main/java/software/coley/recaf/ui/pane/editing/jvm/lowlevel/ClassItem.java](recaf-ui/src/main/java/software/coley/recaf/ui/pane/editing/jvm/lowlevel/ClassItem.java)
- [recaf-ui/src/main/java/software/coley/recaf/ui/pane/editing/jvm/lowlevel/JvmLowLevelPane.java](recaf-ui/src/main/java/software/coley/recaf/ui/pane/editing/jvm/lowlevel/JvmLowLevelPane.java)
- [recaf-ui/src/main/java/software/coley/recaf/ui/pane/editing/jvm/lowlevel/LazyClassElement.java](recaf-ui/src/main/java/software/coley/recaf/ui/pane/editing/jvm/lowlevel/LazyClassElement.java)
- [recaf-ui/src/main/java/software/coley/recaf/ui/pane/editing/text/TextPane.java](recaf-ui/src/main/java/software/coley/recaf/ui/pane/editing/text/TextPane.java)
- [recaf-ui/src/main/java/software/coley/recaf/util/Colors.java](recaf-ui/src/main/java/software/coley/recaf/util/Colors.java)
- [recaf-ui/src/main/resources/style/code-editor.css](recaf-ui/src/main/resources/style/code-editor.css)
- [recaf-ui/src/main/resources/syntax/xml.json](recaf-ui/src/main/resources/syntax/xml.json)
- [recaf-ui/src/test/java/software/coley/recaf/ui/control/richtext/problem/ProblemTrackingTest.java](recaf-ui/src/test/java/software/coley/recaf/ui/control/richtext/problem/ProblemTrackingTest.java)

</details>



The Editing System in Recaf provides the core functionality for viewing and modifying various types of resources such as Java classes, Android classes, text files, binary files, and more. It combines specialized editors with a unified navigation framework to enable seamless content viewing and modification.

## Overall Architecture

The Editing System is organized around several key components that work together to provide a cohesive editing experience. At the center is the `Editor` component, which is wrapped by various "Panes" that handle specific data types.

Title: Editing System Architecture
```mermaid
graph TD
    subgraph "Editing System"
        NavManager["NavigationManager"]
        Actions["Actions Service"]
        
        subgraph "Editor Components"
            AbstractContent["AbstractDecompilePane"]
            ClassPane["JvmClassPane"]
            FilePane["FilePane"]
            
            subgraph "Class Editors"
                JvmClassPane["JvmClassPane"]
                AndroidClassPane["AndroidDecompilerPane"]
                
                subgraph "JVM View Types"
                    DecompilerPane["JvmDecompilerPane"]
                    HexAdapter["HexAdapter"]
                    Assembler["AssemblerPane"]
                end
                
                subgraph "Android View Types"
                    AndroidDecompilerPane["AndroidDecompilerPane"]
                end
            end
            
            subgraph "File Editors"
                TextFilePane["TextPane"]
                BinaryXmlPane["DecodingXmlPane"]
                ArscPane["ArscPane"]
            end
        end
        
        subgraph "Common Components"
            Editor["Editor"]
            SearchBar["SearchBar"]
            ToolsContainer["ToolsContainerComponent"]
            ContextActions["JavaContextActionSupport"]
            ProblemTracking["ProblemTracking"]
        end
    end
    
    ClassPane --> JvmClassPane
    
    JvmClassPane --> DecompilerPane
    JvmClassPane --> HexAdapter
    JvmClassPane --> Assembler
    
    AndroidClassPane --> Editor
    
    FilePane --> TextFilePane
    FilePane --> BinaryXmlPane
    FilePane --> ArscPane
    
    Actions --> DecompilerPane
    
    DecompilerPane --> Editor
    TextFilePane --> Editor
    BinaryXmlPane --> Editor
    
    Editor --> SearchBar
    Editor --> ToolsContainer
    Editor --> ProblemTracking
    DecompilerPane --> ContextActions
```

Sources:
- [recaf-ui/src/main/java/software/coley/recaf/ui/control/richtext/Editor.java:75-100]()
- [recaf-ui/src/main/java/software/coley/recaf/ui/pane/editing/jvm/JvmDecompilerPane.java:80-112]()
- [recaf-ui/src/main/java/software/coley/recaf/ui/pane/editing/AbstractDecompilePane.java:76-126]()
- [recaf-ui/src/main/java/software/coley/recaf/ui/pane/editing/text/TextPane.java:36-67]()

## Navigation and Contextual Actions

Navigation is handled via the `Actions` service, while contextual awareness within the code is provided by `JavaContextActionSupport`. This component parses the source text using `AstService` to provide intelligent context menus and "Go to Definition" functionality.

Title: Contextual Navigation Data Flow
```mermaid
sequenceDiagram
    participant User
    participant Editor as "Editor (SafeCodeArea)"
    participant ContextSupport as "JavaContextActionSupport"
    participant AstService as "AstService"
    participant Actions as "Actions Service"

    User->>Editor: Right Click / F3
    Editor->>ContextSupport: resolvePosition(caret)
    ContextSupport->>AstService: getSharedJavaParser()
    AstService-->>ContextSupport: CompilationUnitModel
    ContextSupport->>ContextSupport: resolvePath(node)
    ContextSupport-->>User: Show ContextMenu
    User->>ContextSupport: Click "Go to Definition"
    ContextSupport->>Actions: gotoDeclaration(PathNode)
```

Sources:
- [recaf-ui/src/main/java/software/coley/recaf/ui/control/richtext/source/JavaContextActionSupport.java:92-131]()
- [recaf-ui/src/main/java/software/coley/recaf/ui/control/richtext/source/JavaContextActionSupport.java:152-180]()
- [recaf-ui/src/main/java/software/coley/recaf/ui/pane/editing/jvm/JvmDecompilerPane.java:126-138]()

## Core Editor Component

The `Editor` class is a modular wrapper around `CodeArea` (from RichTextFX). It manages syntax highlighting, bracket tracking, and line-based graphics.

### Key Features
- **Syntax Highlighting**: Managed via `SyntaxHighlighter` and `StyleResult` [recaf-ui/src/main/java/software/coley/recaf/ui/control/richtext/Editor.java:41-42]().
- **Problem Tracking**: The `ProblemTracking` class maintains a map of `Problem` objects indexed by line number [recaf-ui/src/main/java/software/coley/recaf/ui/control/richtext/problem/ProblemTracking.java:15-25]().
- **Line Graphics**: `RootLineGraphicFactory` coordinates multiple factories (line numbers, debugger breakpoints, etc.) [recaf-ui/src/main/java/software/coley/recaf/ui/control/richtext/linegraphics/RootLineGraphicFactory.java:18-25]().
- **Assembler Assistance**: For bytecode assembly, `ControlFlowLines` draws jump arrows using a `PixelCanvas` [recaf-ui/src/main/java/software/coley/recaf/ui/pane/editing/assembler/ControlFlowLines.java:68-84]().

Sources:
- [recaf-ui/src/main/java/software/coley/recaf/ui/control/richtext/Editor.java:81-99]()
- [recaf-ui/src/main/java/software/coley/recaf/ui/control/richtext/problem/ProblemTracking.java:15-45]()
- [recaf-ui/src/main/java/software/coley/recaf/ui/pane/editing/assembler/ControlFlowLines.java:88-113]()

## Decompiler Panes

`AbstractDecompilePane` provides the base for `JvmDecompilerPane` and `AndroidDecompilerPane`. It manages the decompiler state and the `Editor` instance.

### JVM Decompiler Pane
The `JvmDecompilerPane` handles Java source compilation via `JavacCompiler` [recaf-ui/src/main/java/software/coley/recaf/ui/pane/editing/jvm/JvmDecompilerPane.java:87-101]().
- **Save Operation**: Triggered by `KeybindingConfig.getSave()`. It compiles the current editor text and updates the `JvmClassBundle` [recaf-ui/src/main/java/software/coley/recaf/ui/pane/editing/jvm/JvmDecompilerPane.java:115-120]().
- **Configurators**: `JvmDecompilerPaneConfigurator` adds UI controls for selecting decompilers and compiler versions [recaf-ui/src/main/java/software/coley/recaf/ui/pane/editing/jvm/JvmDecompilerPane.java:109-111]().

### Android Decompiler Pane
`AndroidDecompilerPane` specializes in Android content, often converting Dalvik bytecode to a JVM-like representation for standard Java decompilers [recaf-ui/src/main/java/software/coley/recaf/ui/pane/editing/android/AndroidDecompilerPane.java:31-45]().

Sources:
- [recaf-ui/src/main/java/software/coley/recaf/ui/pane/editing/AbstractDecompilePane.java:108-126]()
- [recaf-ui/src/main/java/software/coley/recaf/ui/pane/editing/jvm/JvmDecompilerPane.java:114-138]()

## File and Binary Panes

Recaf handles non-class files through specialized panes:

| Pane Class | Purpose | Key Functionality |
| :--- | :--- | :--- |
| `TextPane` | Plain text editing | Uses `FileTypeSyntaxAssociationService` for highlighting [recaf-ui/src/main/java/software/coley/recaf/ui/pane/editing/text/TextPane.java:126-130](). |
| `DecodingXmlPane` | Android Binary XML | Uses `XmlDecoder` to turn binary chunks into readable XML [recaf-ui/src/main/java/software/coley/recaf/ui/pane/editing/binary/DecodingXmlPane.java:132-150](). |
| `ArscPane` | Android Resources | Displays `resources.arsc` content [recaf-ui/src/main/java/software/coley/recaf/ui/pane/editing/binary/ArscPane.java:1-24](). |
| `ScriptManagerPane` | Scripting | Integrated editor for running Recaf scripts [recaf-ui/src/main/java/software/coley/recaf/ui/pane/ScriptManagerPane.java:187-200](). |

Sources:
- [recaf-ui/src/main/java/software/coley/recaf/ui/pane/editing/text/TextPane.java:43-67]()
- [recaf-ui/src/main/java/software/coley/recaf/ui/pane/editing/binary/DecodingXmlPane.java:50-61]()
- [recaf-ui/src/main/java/software/coley/recaf/ui/pane/ScriptManagerPane.java:145-150]()

## Problem and Overlay System

Recaf uses an overlay system to provide feedback without interrupting the code view.

- **ProblemOverlay**: A `Group` added to the `Editor`'s stack pane. it displays a count of errors/warnings and provides a clickable list to navigate to them [recaf-ui/src/main/java/software/coley/recaf/ui/pane/editing/ProblemOverlay.java:49-65]().
- **DecompileProgressOverlay**: Shown in `AbstractDecompilePane` when a decompiler background task is active [recaf-ui/src/main/java/software/coley/recaf/ui/pane/editing/AbstractDecompilePane.java:117-122]().

Sources:
- [recaf-ui/src/main/java/software/coley/recaf/ui/pane/editing/ProblemOverlay.java:146-173]()
- [recaf-ui/src/main/java/software/coley/recaf/ui/control/richtext/problem/ProblemTracking.java:66-73]()

---

# Page: Internationalization

# Internationalization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [recaf-core/src/main/java/software/coley/recaf/services/source/AstMapper.java](recaf-core/src/main/java/software/coley/recaf/services/source/AstMapper.java)
- [recaf-core/src/main/java/software/coley/recaf/services/source/AstResolveResult.java](recaf-core/src/main/java/software/coley/recaf/services/source/AstResolveResult.java)
- [recaf-core/src/test/java/software/coley/recaf/services/source/AstServiceTest.java](recaf-core/src/test/java/software/coley/recaf/services/source/AstServiceTest.java)
- [recaf-ui/src/main/java/software/coley/recaf/services/info/summary/ResourceSummaryServiceConfig.java](recaf-ui/src/main/java/software/coley/recaf/services/info/summary/ResourceSummaryServiceConfig.java)
- [recaf-ui/src/main/java/software/coley/recaf/services/info/summary/SummaryConsumer.java](recaf-ui/src/main/java/software/coley/recaf/services/info/summary/SummaryConsumer.java)
- [recaf-ui/src/main/java/software/coley/recaf/services/mapping/MappingHelper.java](recaf-ui/src/main/java/software/coley/recaf/services/mapping/MappingHelper.java)
- [recaf-ui/src/main/java/software/coley/recaf/services/translation/LangConfig.java](recaf-ui/src/main/java/software/coley/recaf/services/translation/LangConfig.java)
- [recaf-ui/src/main/java/software/coley/recaf/ui/control/richtext/syntax/AbstractSyntaxHighlighter.java](recaf-ui/src/main/java/software/coley/recaf/ui/control/richtext/syntax/AbstractSyntaxHighlighter.java)
- [recaf-ui/src/main/java/software/coley/recaf/ui/control/richtext/syntax/RegexSyntaxHighlighter.java](recaf-ui/src/main/java/software/coley/recaf/ui/control/richtext/syntax/RegexSyntaxHighlighter.java)
- [recaf-ui/src/main/java/software/coley/recaf/ui/menubar/MappingMenu.java](recaf-ui/src/main/java/software/coley/recaf/ui/menubar/MappingMenu.java)
- [recaf-ui/src/main/java/software/coley/recaf/ui/pane/MappingApplicationPane.java](recaf-ui/src/main/java/software/coley/recaf/ui/pane/MappingApplicationPane.java)
- [recaf-ui/src/main/java/software/coley/recaf/ui/pane/editing/tabs/FieldsAndMethodsPane.java](recaf-ui/src/main/java/software/coley/recaf/ui/pane/editing/tabs/FieldsAndMethodsPane.java)
- [recaf-ui/src/main/java/software/coley/recaf/ui/window/MappingGeneratorWindow.java](recaf-ui/src/main/java/software/coley/recaf/ui/window/MappingGeneratorWindow.java)
- [recaf-ui/src/main/java/software/coley/recaf/util/FileChooserBuilder.java](recaf-ui/src/main/java/software/coley/recaf/util/FileChooserBuilder.java)
- [recaf-ui/src/main/java/software/coley/recaf/util/FileChooserBundle.java](recaf-ui/src/main/java/software/coley/recaf/util/FileChooserBundle.java)
- [recaf-ui/src/main/java/software/coley/recaf/util/Lang.java](recaf-ui/src/main/java/software/coley/recaf/util/Lang.java)
- [recaf-ui/src/main/resources/translations/cs_CZ.lang](recaf-ui/src/main/resources/translations/cs_CZ.lang)
- [recaf-ui/src/main/resources/translations/de_DE.lang](recaf-ui/src/main/resources/translations/de_DE.lang)
- [recaf-ui/src/main/resources/translations/en_US.lang](recaf-ui/src/main/resources/translations/en_US.lang)
- [recaf-ui/src/main/resources/translations/ja_JP.lang](recaf-ui/src/main/resources/translations/ja_JP.lang)
- [recaf-ui/src/main/resources/translations/pl_PL.lang](recaf-ui/src/main/resources/translations/pl_PL.lang)
- [recaf-ui/src/main/resources/translations/ru_RU.lang](recaf-ui/src/main/resources/translations/ru_RU.lang)
- [recaf-ui/src/main/resources/translations/sv_SE.lang](recaf-ui/src/main/resources/translations/sv_SE.lang)
- [recaf-ui/src/main/resources/translations/zh_CN.lang](recaf-ui/src/main/resources/translations/zh_CN.lang)

</details>



This page documents Recaf's internationalization (i18n) system, which enables the application to support multiple languages. The system uses a straightforward key-value approach for storing translations and provides utilities for applying translations throughout the user interface via JavaFX bindings.

## Overview

Recaf's internationalization system consists of several key components:

1.  **Translation Resources**: `.lang` files stored in `recaf-ui/src/main/resources/translations/`.
2.  **Lang Utility**: The `software.coley.recaf.util.Lang` class which manages loading, switching, and accessing translations.
3.  **Configuration**: `software.coley.recaf.services.translation.LangConfig` which persists the user's language preference.
4.  **Binding Mechanism**: Uses `StringBinding` to update UI components automatically when the language changes.

### Data Flow: From Resource to UI

The following diagram illustrates how a translation key in a `.lang` file reaches a UI component.

```mermaid
graph TD
    subgraph "Natural Language Space (.lang files)"
        EN["en_US.lang"]
        ZH["zh_CN.lang"]
    end

    subgraph "Code Entity Space"
        Lang["software.coley.recaf.util.Lang"]
        LangConfig["software.coley.recaf.services.translation.LangConfig"]
        Binding["javafx.beans.binding.StringBinding"]
        UI["JavaFX Components (e.g. BoundLabel)"]
    end

    EN -->|Loaded into Map| Lang
    ZH -->|Loaded into Map| Lang
    LangConfig -->|Triggers| Lang
    Lang -->|getBinding(key)| Binding
    Binding -->|binds to| UI
```

Sources: [recaf-ui/src/main/java/software/coley/recaf/util/Lang.java:28-37](), [recaf-ui/src/main/java/software/coley/recaf/services/translation/LangConfig.java:18-26]()

## Translation Files

Recaf uses a custom `.lang` format, which is essentially a UTF-8 properties-like format.

-   **Location**: `recaf-ui/src/main/resources/translations/` [recaf-ui/src/main/resources/translations/en_US.lang:1-2]()
-   **Format**: `key=value`. Lines starting with `#` are comments [recaf-ui/src/main/resources/translations/en_US.lang:1-5]().
-   **Naming**: Files are named using `language_COUNTRY` codes (e.g., `en_US`, `de_DE`, `ja_JP`).

### Supported Languages
Recaf currently includes translations for:
*   **English (US)**: `en_US.lang` [recaf-ui/src/main/resources/translations/en_US.lang:2]()
*   **Chinese (Simplified)**: `zh_CN.lang` [recaf-ui/src/main/resources/translations/zh_CN.lang:2]()
*   **German**: `de_DE.lang` [recaf-ui/src/main/resources/translations/de_DE.lang:2]()
*   **Czech**: `cs_CZ.lang` [recaf-ui/src/main/resources/translations/cs_CZ.lang:2]()
*   **Japanese**: `ja_JP.lang` [recaf-ui/src/main/resources/translations/ja_JP.lang:2]()
*   **Russian**: `ru_RU.lang`
*   **Swedish**: `sv_SE.lang` [recaf-ui/src/main/resources/translations/sv_SE.lang:2]()

Sources: [recaf-ui/src/main/java/software/coley/recaf/services/translation/LangConfig.java:39-47](), [recaf-ui/src/main/resources/translations/en_US.lang:1-30]()

## The Lang Utility Class

The `Lang` class is the central hub for translation logic. It maintains a `ConcurrentHashMap` of all loaded translations [recaf-ui/src/main/java/software/coley/recaf/util/Lang.java:33]().

### Key Functions

| Function | Purpose |
| :--- | :--- |
| `get(key)` | Returns a raw `String` for the current language [recaf-ui/src/main/java/software/coley/recaf/util/Lang.java:250](). |
| `getBinding(key)` | Returns a `StringBinding` that updates when `currentTranslation` changes [recaf-ui/src/main/java/software/coley/recaf/util/Lang.java:116-130](). |
| `format(key, args)` | Returns a binding for a template string (e.g., `Hello %s`) [recaf-ui/src/main/java/software/coley/recaf/util/Lang.java:164-178](). |
| `setCurrentTranslations(key)` | Switches the active language map and triggers UI updates [recaf-ui/src/main/java/software/coley/recaf/util/Lang.java:67-81](). |

### Internal Logic Diagram

```mermaid
sequenceDiagram
    participant C as LangConfig
    participant L as Lang Utility
    participant B as StringBinding
    participant UI as JavaFX Node

    C->>L: setCurrentTranslations("zh_CN")
    L->>L: Update currentTranslationProperty
    L->>B: invalidate()
    B->>L: computeValue()
    L->>L: lookup key in zh_CN map
    B->>UI: Set text to "分析" (Analysis)
```

Sources: [recaf-ui/src/main/java/software/coley/recaf/util/Lang.java:116-130](), [recaf-ui/src/main/java/software/coley/recaf/services/translation/LangConfig.java:25]()

## Implementation in UI Components

Recaf uses several patterns to apply translations to the user interface.

### BoundLabel and BoundTab
Components like `BoundLabel` (extending `Label`) and `BoundTab` (extending `Tab`) are initialized with a `ObservableValue<String>` (usually from `Lang.getBinding`) to ensure they stay reactive [recaf-ui/src/main/java/software/coley/recaf/ui/pane/editing/tabs/FieldsAndMethodsPane.java:126]().

### Menu Items
Menus use `getBinding(key)` to set their text properties. For example, the `MappingMenu` binds its text to `menu.mappings` [recaf-ui/src/main/java/software/coley/recaf/ui/menubar/MappingMenu.java:65]().

### Example: Fields and Methods Pane
In `FieldsAndMethodsPane`, the empty state overlay uses a `BoundLabel` with the key `fieldsandmethods.empty` [recaf-ui/src/main/java/software/coley/recaf/ui/pane/editing/tabs/FieldsAndMethodsPane.java:126]().

Sources: [recaf-ui/src/main/java/software/coley/recaf/ui/pane/editing/tabs/FieldsAndMethodsPane.java:121-126](), [recaf-ui/src/main/java/software/coley/recaf/ui/menubar/MappingMenu.java:65-71]()

## Adding New Translations

To add support for a new language or add keys to an existing one:

1.  **New Language**: Create a new `.lang` file in `recaf-ui/src/main/resources/translations/`.
2.  **Register**: Add the language to the `SupportedLanguage` enum in `LangConfig` [recaf-ui/src/main/java/software/coley/recaf/services/translation/LangConfig.java:39-47]().
3.  **New Keys**: Add the key-value pair to `en_US.lang` first (as the primary reference) and then to other language files.
4.  **Usage**: Access the key in code using `Lang.getBinding("your.key")`.

### Fallback Mechanism
If a key is requested for a language that does not contain it, the system attempts to fall back to the `DEFAULT_TRANSLATIONS` (English/`en_US`) [recaf-ui/src/main/java/software/coley/recaf/util/Lang.java:29]().

Sources: [recaf-ui/src/main/java/software/coley/recaf/util/Lang.java:67-81](), [recaf-ui/src/main/java/software/coley/recaf/services/translation/LangConfig.java:18-47]()

---

# Page: Workspace Tree and Navigation

# Workspace Tree and Navigation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [recaf-core/src/main/java/software/coley/recaf/info/Named.java](recaf-core/src/main/java/software/coley/recaf/info/Named.java)
- [recaf-core/src/main/java/software/coley/recaf/path/EmbeddedResourceContainerPathNode.java](recaf-core/src/main/java/software/coley/recaf/path/EmbeddedResourceContainerPathNode.java)
- [recaf-core/src/main/java/software/coley/recaf/services/callgraph/CallGraphUpdater.java](recaf-core/src/main/java/software/coley/recaf/services/callgraph/CallGraphUpdater.java)
- [recaf-core/src/main/java/software/coley/recaf/services/callgraph/MethodVertex.java](recaf-core/src/main/java/software/coley/recaf/services/callgraph/MethodVertex.java)
- [recaf-core/src/main/java/software/coley/recaf/services/callgraph/MutableMethodVertex.java](recaf-core/src/main/java/software/coley/recaf/services/callgraph/MutableMethodVertex.java)
- [recaf-ui/src/main/java/software/coley/recaf/services/cell/CellConfigurationService.java](recaf-ui/src/main/java/software/coley/recaf/services/cell/CellConfigurationService.java)
- [recaf-ui/src/main/java/software/coley/recaf/services/cell/context/BasicClassContextMenuProviderFactory.java](recaf-ui/src/main/java/software/coley/recaf/services/cell/context/BasicClassContextMenuProviderFactory.java)
- [recaf-ui/src/main/java/software/coley/recaf/services/cell/context/BasicFieldContextMenuProviderFactory.java](recaf-ui/src/main/java/software/coley/recaf/services/cell/context/BasicFieldContextMenuProviderFactory.java)
- [recaf-ui/src/main/java/software/coley/recaf/services/cell/context/BasicMethodContextMenuProviderFactory.java](recaf-ui/src/main/java/software/coley/recaf/services/cell/context/BasicMethodContextMenuProviderFactory.java)
- [recaf-ui/src/main/java/software/coley/recaf/services/cell/text/TextProviderService.java](recaf-ui/src/main/java/software/coley/recaf/services/cell/text/TextProviderService.java)
- [recaf-ui/src/main/java/software/coley/recaf/services/navigation/Actions.java](recaf-ui/src/main/java/software/coley/recaf/services/navigation/Actions.java)
- [recaf-ui/src/main/java/software/coley/recaf/ui/control/PathNodeTree.java](recaf-ui/src/main/java/software/coley/recaf/ui/control/PathNodeTree.java)
- [recaf-ui/src/main/java/software/coley/recaf/ui/control/graph/MethodCallGraphTreePane.java](recaf-ui/src/main/java/software/coley/recaf/ui/control/graph/MethodCallGraphTreePane.java)
- [recaf-ui/src/main/java/software/coley/recaf/ui/control/graph/MethodCallGraphTreesPane.java](recaf-ui/src/main/java/software/coley/recaf/ui/control/graph/MethodCallGraphTreesPane.java)
- [recaf-ui/src/main/java/software/coley/recaf/ui/control/popup/ClassSelectionPopup.java](recaf-ui/src/main/java/software/coley/recaf/ui/control/popup/ClassSelectionPopup.java)
- [recaf-ui/src/main/java/software/coley/recaf/ui/control/tree/FilterableTreeItem.java](recaf-ui/src/main/java/software/coley/recaf/ui/control/tree/FilterableTreeItem.java)
- [recaf-ui/src/main/java/software/coley/recaf/ui/control/tree/TreeFiltering.java](recaf-ui/src/main/java/software/coley/recaf/ui/control/tree/TreeFiltering.java)
- [recaf-ui/src/main/java/software/coley/recaf/ui/control/tree/TreeItems.java](recaf-ui/src/main/java/software/coley/recaf/ui/control/tree/TreeItems.java)
- [recaf-ui/src/main/java/software/coley/recaf/ui/control/tree/WorkspaceRootTreeNode.java](recaf-ui/src/main/java/software/coley/recaf/ui/control/tree/WorkspaceRootTreeNode.java)
- [recaf-ui/src/main/java/software/coley/recaf/ui/control/tree/WorkspaceTree.java](recaf-ui/src/main/java/software/coley/recaf/ui/control/tree/WorkspaceTree.java)
- [recaf-ui/src/main/java/software/coley/recaf/ui/control/tree/WorkspaceTreeCell.java](recaf-ui/src/main/java/software/coley/recaf/ui/control/tree/WorkspaceTreeCell.java)
- [recaf-ui/src/main/java/software/coley/recaf/ui/control/tree/WorkspaceTreeFilterPane.java](recaf-ui/src/main/java/software/coley/recaf/ui/control/tree/WorkspaceTreeFilterPane.java)
- [recaf-ui/src/main/java/software/coley/recaf/ui/control/tree/WorkspaceTreeNode.java](recaf-ui/src/main/java/software/coley/recaf/ui/control/tree/WorkspaceTreeNode.java)
- [recaf-ui/src/main/java/software/coley/recaf/ui/pane/editing/tabs/InheritancePane.java](recaf-ui/src/main/java/software/coley/recaf/ui/pane/editing/tabs/InheritancePane.java)
- [recaf-ui/src/main/java/software/coley/recaf/ui/pane/search/SearchContextSource.java](recaf-ui/src/main/java/software/coley/recaf/ui/pane/search/SearchContextSource.java)
- [recaf-ui/src/main/resources/style/recaf.css](recaf-ui/src/main/resources/style/recaf.css)
- [recaf-ui/src/test/java/software/coley/recaf/ui/control/tree/WorkspaceTreeNodeTest.java](recaf-ui/src/test/java/software/coley/recaf/ui/control/tree/WorkspaceTreeNodeTest.java)

</details>



The Workspace Tree is the primary UI component for navigating the contents of a Recaf workspace. It maps the underlying `Workspace` model—including primary and supporting resources, class bundles, and file bundles—into a hierarchical visual representation using JavaFX `TreeView`.

## Workspace Tree Hierarchy

The tree structure is built using `WorkspaceTreeNode` objects, which wrap `PathNode` instances. This mapping ensures that every element in the UI corresponds to a specific location in the workspace data model.

### Tree Node Types
| Class | Role | Path Node Value |
| :--- | :--- | :--- |
| `WorkspaceRootTreeNode` | The root of the tree, manages building the initial model and listening for workspace updates. | `WorkspacePathNode` |
| `WorkspaceTreeNode` | General purpose node for resources, bundles, packages, and classes. | `ResourcePathNode`, `BundlePathNode`, `DirectoryPathNode`, `ClassPathNode`, `FilePathNode` |
| `FilterableTreeItem` | Base class providing filtering capabilities and reflection-based performance optimizations for JavaFX `TreeItem`. | Generic `T` |

### Structural Mapping
The tree follows a specific hierarchy to organize workspace contents:
1. **Workspace Root**: The container for all resources.
2. **Resources**: Individual JARs, APKs, or directories.
3. **Bundles**: Logical groupings within a resource (e.g., JVM classes, Android DEX classes, Files).
4. **Packages/Directories**: Virtual nodes created from the slashes in class/file names.
5. **Leaves**: `ClassInfo` or `FileInfo` objects.

#### Building the Tree
The `WorkspaceRootTreeNode` performs an initial recursive build of the tree in a background thread using `build()` [recaf-ui/src/main/java/software/coley/recaf/ui/control/tree/WorkspaceRootTreeNode.java:69-85](). It utilizes `getOrInsertIntoTree` to map flat class/file names into a nested directory structure [recaf-ui/src/main/java/software/coley/recaf/ui/control/tree/WorkspaceTreeNode.java:188-210]().

### Data Flow: Workspace to UI
The following diagram illustrates how a `Workspace` is transformed into a navigable tree structure.

**Workspace Tree Construction**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["User opens JAR"]
        B["User views packages"]
        C["User clicks Class"]
    end

    subgraph "Code Entity Space"
        WS["Workspace"] -->|"getAllResources()"| RES["WorkspaceResource"]
        RES -->|"classBundleStream()"| BUNDLE["ClassBundle"]
        BUNDLE -->|"values()"| INFO["ClassInfo"]
        
        TREE["WorkspaceTree"] -->|"setRoot()"| ROOT["WorkspaceRootTreeNode"]
        ROOT -->|"build()"| NODE["WorkspaceTreeNode"]
        NODE -->|"getOrInsertIntoTree()"| DIR["DirectoryPathNode"]
        DIR -->|"child()"| C_PATH["ClassPathNode"]
    end

    A --> WS
    B --> DIR
    C --> C_PATH
```
Sources: [recaf-ui/src/main/java/software/coley/recaf/ui/control/tree/WorkspaceTree.java:86-107](), [recaf-ui/src/main/java/software/coley/recaf/ui/control/tree/WorkspaceRootTreeNode.java:69-125](), [recaf-ui/src/main/java/software/coley/recaf/ui/control/tree/WorkspaceTreeNode.java:188-230]()

## FilterableTreeItem System

To support real-time searching and filtering within the tree, Recaf uses a custom `FilterableTreeItem`. This class extends the standard JavaFX `TreeItem` but uses reflection to bypass expensive `getChildren()` calls and directly manage an underlying `FilteredList` [recaf-ui/src/main/java/software/coley/recaf/ui/control/tree/FilterableTreeItem.java:33-60]().

- **Predicate Binding**: The `predicateProperty` is bound to the children, ensuring that when a filter is applied at the root, it propagates down the hierarchy [recaf-ui/src/main/java/software/coley/recaf/ui/control/tree/FilterableTreeItem.java:45-56]().
- **Visibility Logic**: If a child matches the filter, its parent hierarchy is automatically expanded via `TreeItems.expandParents(child)` [recaf-ui/src/main/java/software/coley/recaf/ui/control/tree/FilterableTreeItem.java:115-122]().
- **Performance**: By using `CHILDREN_FIELD` reflection [recaf-ui/src/main/java/software/coley/recaf/ui/control/tree/FilterableTreeItem.java:139-154](), the tree avoids the overhead of JavaFX's default listener management during massive updates (like loading a large library).

Sources: [recaf-ui/src/main/java/software/coley/recaf/ui/control/tree/FilterableTreeItem.java:1-230]()

## Cell Configuration and Interaction

The `CellConfigurationService` is responsible for the visual and interactive state of nodes in the tree. It configures the `WorkspaceTreeCell` with appropriate icons, text, and context menus based on the `PathNode` type.

- **Text**: Provided by `TextProviderService`, which handles name filtering and formatting (e.g., removing package prefixes) [recaf-ui/src/main/java/software/coley/recaf/services/cell/text/TextProviderService.java:47-82]().
- **Icons**: Provided by `IconProviderService`, mapping class types (Interface, Enum, etc.) to specific icons.
- **Context Menus**: Generated via `ContextMenuProviderService`. For example, a method node receives a menu with "Go to declaration", "Assemble", and "Search references" [recaf-ui/src/main/java/software/coley/recaf/services/cell/context/BasicMethodContextMenuProviderFactory.java:65-135]().

Sources: [recaf-ui/src/main/java/software/coley/recaf/services/cell/CellConfigurationService.java:144-155](), [recaf-ui/src/main/java/software/coley/recaf/services/cell/text/TextProviderService.java:1-210]()

## Navigation and Actions Service

The `Actions` service acts as the central hub for UI-triggered operations. It decouples the tree component from the logic of opening editors or performing refactors.

### Navigation Flow
When a user interacts with a tree node (e.g., double-clicking or pressing Enter), the following occurs:
1. `PathNodeTree` catches the event [recaf-ui/src/main/java/software/coley/recaf/ui/control/PathNodeTree.java:42-57]().
2. It calls `actions.gotoDeclaration(path)` [recaf-ui/src/main/java/software/coley/recaf/ui/control/PathNodeTree.java:71]().
3. The `Actions` service resolves the `PathNode` and interacts with `DockingManager` to open the appropriate editor pane (e.g., `JvmClassPane` or `FilePane`).

### Common Navigation Actions
| Function | Description |
| :--- | :--- |
| `gotoDeclaration(PathNode)` | Navigates to the definition of a class, field, or method. |
| `openAssembler(PathNode)` | Opens the JASM assembler for the target class or method [recaf-ui/src/main/java/software/coley/recaf/services/cell/context/BasicMethodContextMenuProviderFactory.java:88-93](). |
| `rename(PathNode)` | Triggers the refactoring/mapping UI for the selected entity [recaf-ui/src/main/java/software/coley/recaf/ui/control/tree/WorkspaceTree.java:56-62](). |

**Navigation Action Flow**
```mermaid
sequenceDiagram
    participant Tree as WorkspaceTree
    participant Cell as WorkspaceTreeCell
    participant Act as Actions Service
    participant Dock as DockingManager

    Tree->>Cell: User Double-Click
    Cell->>Act: gotoDeclaration(PathNode)
    Act->>Act: resolvePath(PathNode)
    Note over Act: Identify if JVM, Android, or File
    Act->>Dock: createTab(ContentPane)
    Dock-->>Tree: Focus New Editor Tab
```
Sources: [recaf-ui/src/main/java/software/coley/recaf/services/navigation/Actions.java:142-160](), [recaf-ui/src/main/java/software/coley/recaf/ui/control/PathNodeTree.java:68-81](), [recaf-ui/src/main/java/software/coley/recaf/services/cell/CellConfigurationService.java:164-182]()

## Sorting Logic
Recaf uses path-aware comparators to ensure that the tree mimics a standard file explorer.
- **Natural Ordering**: Names are compared case-insensitively using `CaseInsensitiveSimpleNaturalComparator` [recaf-core/src/main/java/software/coley/recaf/info/Named.java:20-26]().
- **Path Separation**: `NAMED_PATH_COMPARATOR` ensures that subdirectories are grouped and shown before individual files within the same parent [recaf-core/src/main/java/software/coley/recaf/info/Named.java:44-82]().

Sources: [recaf-core/src/main/java/software/coley/recaf/info/Named.java:15-95]()

---

# Page: Search UI

# Search UI

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [recaf-core/src/main/java/software/coley/recaf/services/search/match/NumberPredicateProvider.java](recaf-core/src/main/java/software/coley/recaf/services/search/match/NumberPredicateProvider.java)
- [recaf-core/src/main/java/software/coley/recaf/services/search/query/InstructionQuery.java](recaf-core/src/main/java/software/coley/recaf/services/search/query/InstructionQuery.java)
- [recaf-core/src/main/java/software/coley/recaf/services/search/result/ClassReferenceResult.java](recaf-core/src/main/java/software/coley/recaf/services/search/result/ClassReferenceResult.java)
- [recaf-core/src/main/java/software/coley/recaf/services/search/result/MemberReferenceResult.java](recaf-core/src/main/java/software/coley/recaf/services/search/result/MemberReferenceResult.java)
- [recaf-core/src/main/java/software/coley/recaf/services/search/result/NumberResult.java](recaf-core/src/main/java/software/coley/recaf/services/search/result/NumberResult.java)
- [recaf-core/src/main/java/software/coley/recaf/services/search/result/Result.java](recaf-core/src/main/java/software/coley/recaf/services/search/result/Result.java)
- [recaf-core/src/main/java/software/coley/recaf/services/search/result/StringResult.java](recaf-core/src/main/java/software/coley/recaf/services/search/result/StringResult.java)
- [recaf-core/src/test/java/software/coley/recaf/services/search/SearchServiceTest.java](recaf-core/src/test/java/software/coley/recaf/services/search/SearchServiceTest.java)
- [recaf-ui/src/main/java/software/coley/recaf/ui/control/popup/OpenUrlPopup.java](recaf-ui/src/main/java/software/coley/recaf/ui/control/popup/OpenUrlPopup.java)
- [recaf-ui/src/main/java/software/coley/recaf/ui/control/richtext/syntax/SyntaxHighlighter.java](recaf-ui/src/main/java/software/coley/recaf/ui/control/richtext/syntax/SyntaxHighlighter.java)
- [recaf-ui/src/main/java/software/coley/recaf/ui/menubar/FileMenu.java](recaf-ui/src/main/java/software/coley/recaf/ui/menubar/FileMenu.java)
- [recaf-ui/src/main/java/software/coley/recaf/ui/menubar/SearchMenu.java](recaf-ui/src/main/java/software/coley/recaf/ui/menubar/SearchMenu.java)
- [recaf-ui/src/main/java/software/coley/recaf/ui/pane/RemoteVirtualMachinesPane.java](recaf-ui/src/main/java/software/coley/recaf/ui/pane/RemoteVirtualMachinesPane.java)
- [recaf-ui/src/main/java/software/coley/recaf/ui/pane/editing/assembler/JvmStackAnalysisPane.java](recaf-ui/src/main/java/software/coley/recaf/ui/pane/editing/assembler/JvmStackAnalysisPane.java)
- [recaf-ui/src/main/java/software/coley/recaf/ui/pane/editing/assembler/JvmVariablesPane.java](recaf-ui/src/main/java/software/coley/recaf/ui/pane/editing/assembler/JvmVariablesPane.java)
- [recaf-ui/src/main/java/software/coley/recaf/ui/pane/editing/assembler/TypeTableCell.java](recaf-ui/src/main/java/software/coley/recaf/ui/pane/editing/assembler/TypeTableCell.java)
- [recaf-ui/src/main/java/software/coley/recaf/ui/pane/search/AbstractMemberSearchPane.java](recaf-ui/src/main/java/software/coley/recaf/ui/pane/search/AbstractMemberSearchPane.java)
- [recaf-ui/src/main/java/software/coley/recaf/ui/pane/search/AbstractSearchPane.java](recaf-ui/src/main/java/software/coley/recaf/ui/pane/search/AbstractSearchPane.java)
- [recaf-ui/src/main/java/software/coley/recaf/ui/pane/search/ClassReferenceSearchPane.java](recaf-ui/src/main/java/software/coley/recaf/ui/pane/search/ClassReferenceSearchPane.java)
- [recaf-ui/src/main/java/software/coley/recaf/ui/pane/search/InstructionSearchPane.java](recaf-ui/src/main/java/software/coley/recaf/ui/pane/search/InstructionSearchPane.java)
- [recaf-ui/src/main/java/software/coley/recaf/ui/pane/search/MemberReferenceSearchPane.java](recaf-ui/src/main/java/software/coley/recaf/ui/pane/search/MemberReferenceSearchPane.java)
- [recaf-ui/src/main/java/software/coley/recaf/ui/pane/search/NumberSearchPane.java](recaf-ui/src/main/java/software/coley/recaf/ui/pane/search/NumberSearchPane.java)
- [recaf-ui/src/main/java/software/coley/recaf/ui/pane/search/SearchOptions.java](recaf-ui/src/main/java/software/coley/recaf/ui/pane/search/SearchOptions.java)
- [recaf-ui/src/main/java/software/coley/recaf/ui/pane/search/StringSearchPane.java](recaf-ui/src/main/java/software/coley/recaf/ui/pane/search/StringSearchPane.java)
- [recaf-ui/src/main/java/software/coley/recaf/ui/pane/search/StringTablePane.java](recaf-ui/src/main/java/software/coley/recaf/ui/pane/search/StringTablePane.java)
- [recaf-ui/src/main/java/software/coley/recaf/ui/window/ConfigWindow.java](recaf-ui/src/main/java/software/coley/recaf/ui/window/ConfigWindow.java)
- [recaf-ui/src/main/java/software/coley/recaf/ui/window/MappingApplicationWindow.java](recaf-ui/src/main/java/software/coley/recaf/ui/window/MappingApplicationWindow.java)
- [recaf-ui/src/main/java/software/coley/recaf/ui/window/MappingProgressWindow.java](recaf-ui/src/main/java/software/coley/recaf/ui/window/MappingProgressWindow.java)
- [recaf-ui/src/main/java/software/coley/recaf/ui/window/QuickNavWindow.java](recaf-ui/src/main/java/software/coley/recaf/ui/window/QuickNavWindow.java)
- [recaf-ui/src/main/java/software/coley/recaf/ui/window/RecafStage.java](recaf-ui/src/main/java/software/coley/recaf/ui/window/RecafStage.java)
- [recaf-ui/src/main/java/software/coley/recaf/ui/window/RemoteVirtualMachinesWindow.java](recaf-ui/src/main/java/software/coley/recaf/ui/window/RemoteVirtualMachinesWindow.java)
- [recaf-ui/src/main/java/software/coley/recaf/util/SceneUtils.java](recaf-ui/src/main/java/software/coley/recaf/util/SceneUtils.java)
- [recaf-ui/src/main/resources/style/tweaks.css](recaf-ui/src/main/resources/style/tweaks.css)

</details>



Recaf provides a robust suite of search tools designed to locate data within a workspace, ranging from high-level class references to low-level bytecode instructions. These tools are accessible via the `SearchMenu` [recaf-ui/src/main/java/software/coley/recaf/ui/menubar/SearchMenu.java:20-41]() and are implemented as dockable panes.

The search system is built upon a reactive architecture where input changes trigger asynchronous queries through the `SearchService`, with results being streamed back to a live-updating tree view.

## Search Panes Architecture

All search panes extend `AbstractSearchPane` [recaf-ui/src/main/java/software/coley/recaf/ui/pane/search/AbstractSearchPane.java:64](), which provides the common layout and logic for handling search queries and displaying results in a `PathNodeTree`.

### Implementation Hierarchy

The following diagram illustrates the relationship between UI components and the core search services.

**Search UI Class Hierarchy and Data Flow**
```mermaid
graph TD
    subgraph "UI Space (recaf-ui)"
        A["AbstractSearchPane"] --> B["StringSearchPane"]
        A --> C["NumberSearchPane"]
        A --> D["AbstractMemberSearchPane"]
        D --> E["MemberReferenceSearchPane"]
        D --> F["MemberDeclarationSearchPane"]
        A --> G["ClassReferenceSearchPane"]
        A --> H["InstructionSearchPane"]
        
        I["SearchOptions"] -.-> A
        J["PathNodeTree"] -- "Displays Results" --- A
    end

    subgraph "Core Service Space (recaf-core)"
        K["SearchService"] -- "Executes" --> L["Query"]
        L --> M["StringQuery"]
        L --> N["NumberQuery"]
        L --> O["ReferenceQuery"]
        L --> P["InstructionQuery"]
        
        K -- "Returns" --> Q["Results"]
        Q -- "Contains" --> R["Result"]
    end

    A -- "Calls SearchService.search(Query)" --> K
    Q -- "Async Update" --> J
```
Sources: [recaf-ui/src/main/java/software/coley/recaf/ui/pane/search/AbstractSearchPane.java:64-102](), [recaf-ui/src/main/java/software/coley/recaf/ui/pane/search/StringSearchPane.java:45-56](), [recaf-ui/src/main/java/software/coley/recaf/ui/pane/search/MemberReferenceSearchPane.java:23-31](), [recaf-core/src/main/java/software/coley/recaf/services/search/SearchService.java:1]().

### Search Execution Flow
1. **Input**: User modifies a field in a search pane (e.g., `stringValue` in `StringSearchPane` [recaf-ui/src/main/java/software/coley/recaf/ui/pane/search/StringSearchPane.java:79-83]()).
2. **Debounce**: `EventStreams` reduce successions of changes with a short delay (typically 500ms) before calling `search()` [recaf-ui/src/main/java/software/coley/recaf/ui/pane/search/AbstractSearchPane.java:180-189]().
3. **Query Construction**: The implementation calls `buildQuery()`. For example, `MemberReferenceSearchPane` constructs a `ReferenceQuery` using predicates for owner, name, and descriptor [recaf-ui/src/main/java/software/coley/recaf/ui/pane/search/MemberReferenceSearchPane.java:33-40]().
4. **Service Call**: `AbstractSearchPane.search()` calls `SearchService.search(query)` [recaf-ui/src/main/java/software/coley/recaf/ui/pane/search/AbstractSearchPane.java:214-230]().
5. **Result Handling**: Results are batched and added to the `liveResultsTree`. The `CellConfigurationService` is used to style the tree cells according to the result type [recaf-ui/src/main/java/software/coley/recaf/ui/pane/search/AbstractSearchPane.java:232-260]().

## Available Search Types

| Search Type | Implementation Class | Description |
| :--- | :--- | :--- |
| **String** | `StringSearchPane` | Finds string constants using predicates (contains, regex, etc) [recaf-ui/src/main/java/software/coley/recaf/ui/pane/search/StringSearchPane.java:45](). |
| **Number** | `NumberSearchPane` | Finds numeric constants (int, long, float, double) [recaf-ui/src/main/java/software/coley/recaf/ui/pane/search/NumberSearchPane.java:1](). |
| **Class Reference** | `ClassReferenceSearchPane` | Finds references to a specific class type [recaf-ui/src/main/java/software/coley/recaf/ui/pane/search/ClassReferenceSearchPane.java:1](). |
| **Member Reference** | `MemberReferenceSearchPane` | Finds calls to methods or accesses to fields [recaf-ui/src/main/java/software/coley/recaf/ui/pane/search/MemberReferenceSearchPane.java:23](). |
| **Member Declaration** | `MemberDeclarationSearchPane` | Finds where methods/fields are defined based on name/descriptor [recaf-ui/src/main/java/software/coley/recaf/ui/pane/search/MemberDeclarationSearchPane.java:1](). |
| **Instruction** | `InstructionSearchPane` | Finds specific bytecode instruction patterns [recaf-ui/src/main/java/software/coley/recaf/ui/pane/search/InstructionSearchPane.java:1](). |

### Search Options
The `SearchOptions` [recaf-ui/src/main/java/software/coley/recaf/ui/pane/search/SearchOptions.java:1]() class allows filtering search results by:
*   **Scope**: Search only in classes, only in files, or both [recaf-ui/src/main/java/software/coley/recaf/ui/pane/search/AbstractSearchPane.java:163-175]().
*   **Packages**: Include or exclude specific package patterns [recaf-ui/src/main/java/software/coley/recaf/ui/pane/search/AbstractSearchPane.java:180-189]().

## Quick Nav Window

The `QuickNavWindow` [recaf-ui/src/main/java/software/coley/recaf/ui/window/QuickNavWindow.java:83]() provides a "Spotlight-style" search for rapid navigation. Unlike the dedicated search panes, Quick Nav is designed for immediate jumping to classes, members, or files by name.

**Quick Nav Logic**
```mermaid
graph LR
    subgraph "QuickNavWindow (Stage)"
        SearchField["Search TextField"] --> FilterLogic["Regex/String Matcher"]
        FilterLogic --> TabPane["TabPane"]
        TabPane --> Classes["Classes Tab"]
        TabPane --> Members["Members Tab"]
        TabPane --> Files["Files Tab"]
    end

    subgraph "Data Sources"
        Workspace["WorkspaceManager.getCurrent()"] --> ClassStream["classesStream()"]
        Workspace --> FileStream["filesStream()"]
    end

    ClassStream --> Classes
    ClassStream --> Members
    FileStream --> Files
    
    Classes -- "On Select" --> Actions["Actions.openPath(PathNode)"]
```
Sources: [recaf-ui/src/main/java/software/coley/recaf/ui/window/QuickNavWindow.java:92-151](), [recaf-ui/src/main/java/software/coley/recaf/ui/window/QuickNavWindow.java:264-280]().

### Key Features of Quick Nav
*   **One-to-One Content**: Uses `OneToOneContentPane` to map workspace entities to list cells [recaf-ui/src/main/java/software/coley/recaf/ui/window/QuickNavWindow.java:92]().
*   **Cell Styling**: Integrates `CellConfigurationService` to display icons and formatted names (e.g., showing the package name as a secondary label) [recaf-ui/src/main/java/software/coley/recaf/ui/window/QuickNavWindow.java:103-115]().
*   **Action Integration**: Selecting an item triggers `Actions.openPath(...)`, which handles opening the appropriate editor for the `PathNode` [recaf-ui/src/main/java/software/coley/recaf/ui/window/QuickNavWindow.java:264-280]().

## Specialized Search Views

### String Table
Accessible via `Search -> String Table`, the `StringTablePane` [recaf-ui/src/main/java/software/coley/recaf/ui/pane/search/StringTablePane.java:1]() provides a flat list of all unique string constants found in the workspace. This is useful for identifying encryption keys, URLs, or obfuscated logic.

### Assembler Variable Search
Within the JVM Assembler, the `JvmVariablesPane` [recaf-ui/src/main/java/software/coley/recaf/ui/pane/editing/assembler/JvmVariablesPane.java:72]() and `JvmStackAnalysisPane` [recaf-ui/src/main/java/software/coley/recaf/ui/pane/editing/assembler/JvmStackAnalysisPane.java:51]() provide a localized search/analysis view. 
*   **Usage Tracking**: Clicking a variable in the `JvmVariablesPane` table triggers a search for all `AstUsages` (reads/writes) of that variable within the method [recaf-ui/src/main/java/software/coley/recaf/ui/pane/editing/assembler/JvmVariablesPane.java:129-152]().
*   **Navigation**: The editor caret is automatically moved to the next occurrence of the variable usage [recaf-ui/src/main/java/software/coley/recaf/ui/pane/editing/assembler/JvmVariablesPane.java:144-150]().

Sources: [recaf-ui/src/main/java/software/coley/recaf/ui/pane/editing/assembler/JvmVariablesPane.java:87-126](), [recaf-ui/src/main/java/software/coley/recaf/ui/pane/editing/assembler/JvmStackAnalysisPane.java:102-140]().

---

# Page: Workspace and Resources

# Workspace and Resources

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [recaf-core/src/main/java/software/coley/recaf/path/AnnotationPathNode.java](recaf-core/src/main/java/software/coley/recaf/path/AnnotationPathNode.java)
- [recaf-core/src/main/java/software/coley/recaf/path/BundlePathNode.java](recaf-core/src/main/java/software/coley/recaf/path/BundlePathNode.java)
- [recaf-core/src/main/java/software/coley/recaf/path/ClassMemberPathNode.java](recaf-core/src/main/java/software/coley/recaf/path/ClassMemberPathNode.java)
- [recaf-core/src/main/java/software/coley/recaf/path/ClassPathNode.java](recaf-core/src/main/java/software/coley/recaf/path/ClassPathNode.java)
- [recaf-core/src/main/java/software/coley/recaf/path/DirectoryPathNode.java](recaf-core/src/main/java/software/coley/recaf/path/DirectoryPathNode.java)
- [recaf-core/src/main/java/software/coley/recaf/path/FilePathNode.java](recaf-core/src/main/java/software/coley/recaf/path/FilePathNode.java)
- [recaf-core/src/main/java/software/coley/recaf/path/InnerClassPathNode.java](recaf-core/src/main/java/software/coley/recaf/path/InnerClassPathNode.java)
- [recaf-core/src/main/java/software/coley/recaf/path/LineNumberPathNode.java](recaf-core/src/main/java/software/coley/recaf/path/LineNumberPathNode.java)
- [recaf-core/src/main/java/software/coley/recaf/path/ResourcePathNode.java](recaf-core/src/main/java/software/coley/recaf/path/ResourcePathNode.java)
- [recaf-core/src/main/java/software/coley/recaf/services/inheritance/ClassPathNodeProvider.java](recaf-core/src/main/java/software/coley/recaf/services/inheritance/ClassPathNodeProvider.java)
- [recaf-core/src/main/java/software/coley/recaf/services/inheritance/InheritanceGraph.java](recaf-core/src/main/java/software/coley/recaf/services/inheritance/InheritanceGraph.java)
- [recaf-core/src/main/java/software/coley/recaf/services/inheritance/InheritanceVertex.java](recaf-core/src/main/java/software/coley/recaf/services/inheritance/InheritanceVertex.java)
- [recaf-core/src/main/java/software/coley/recaf/services/mapping/Mappings.java](recaf-core/src/main/java/software/coley/recaf/services/mapping/Mappings.java)
- [recaf-core/src/main/java/software/coley/recaf/services/mapping/MappingsAdapter.java](recaf-core/src/main/java/software/coley/recaf/services/mapping/MappingsAdapter.java)
- [recaf-core/src/main/java/software/coley/recaf/services/mapping/aggregate/AggregateMappingManager.java](recaf-core/src/main/java/software/coley/recaf/services/mapping/aggregate/AggregateMappingManager.java)
- [recaf-core/src/main/java/software/coley/recaf/services/mapping/format/SrgMappings.java](recaf-core/src/main/java/software/coley/recaf/services/mapping/format/SrgMappings.java)
- [recaf-core/src/main/java/software/coley/recaf/services/phantom/GeneratedPhantomWorkspaceResource.java](recaf-core/src/main/java/software/coley/recaf/services/phantom/GeneratedPhantomWorkspaceResource.java)
- [recaf-core/src/main/java/software/coley/recaf/services/workspace/BasicWorkspaceManager.java](recaf-core/src/main/java/software/coley/recaf/services/workspace/BasicWorkspaceManager.java)
- [recaf-core/src/main/java/software/coley/recaf/services/workspace/io/WorkspaceExportOptions.java](recaf-core/src/main/java/software/coley/recaf/services/workspace/io/WorkspaceExportOptions.java)
- [recaf-core/src/main/java/software/coley/recaf/workspace/model/BasicWorkspace.java](recaf-core/src/main/java/software/coley/recaf/workspace/model/BasicWorkspace.java)
- [recaf-core/src/main/java/software/coley/recaf/workspace/model/EmptyWorkspace.java](recaf-core/src/main/java/software/coley/recaf/workspace/model/EmptyWorkspace.java)
- [recaf-core/src/main/java/software/coley/recaf/workspace/model/Workspace.java](recaf-core/src/main/java/software/coley/recaf/workspace/model/Workspace.java)
- [recaf-core/src/main/java/software/coley/recaf/workspace/model/bundle/BasicBundle.java](recaf-core/src/main/java/software/coley/recaf/workspace/model/bundle/BasicBundle.java)
- [recaf-core/src/main/java/software/coley/recaf/workspace/model/bundle/BasicVersionedJvmClassBundle.java](recaf-core/src/main/java/software/coley/recaf/workspace/model/bundle/BasicVersionedJvmClassBundle.java)
- [recaf-core/src/main/java/software/coley/recaf/workspace/model/bundle/Bundle.java](recaf-core/src/main/java/software/coley/recaf/workspace/model/bundle/Bundle.java)
- [recaf-core/src/main/java/software/coley/recaf/workspace/model/bundle/VersionedJvmClassBundle.java](recaf-core/src/main/java/software/coley/recaf/workspace/model/bundle/VersionedJvmClassBundle.java)
- [recaf-core/src/main/java/software/coley/recaf/workspace/model/resource/AgentServerRemoteVmResource.java](recaf-core/src/main/java/software/coley/recaf/workspace/model/resource/AgentServerRemoteVmResource.java)
- [recaf-core/src/main/java/software/coley/recaf/workspace/model/resource/AndroidApiResource.java](recaf-core/src/main/java/software/coley/recaf/workspace/model/resource/AndroidApiResource.java)
- [recaf-core/src/main/java/software/coley/recaf/workspace/model/resource/BasicWorkspaceFileResource.java](recaf-core/src/main/java/software/coley/recaf/workspace/model/resource/BasicWorkspaceFileResource.java)
- [recaf-core/src/main/java/software/coley/recaf/workspace/model/resource/BasicWorkspaceResource.java](recaf-core/src/main/java/software/coley/recaf/workspace/model/resource/BasicWorkspaceResource.java)
- [recaf-core/src/main/java/software/coley/recaf/workspace/model/resource/WorkspaceDirectoryResourceBuilder.java](recaf-core/src/main/java/software/coley/recaf/workspace/model/resource/WorkspaceDirectoryResourceBuilder.java)
- [recaf-core/src/main/java/software/coley/recaf/workspace/model/resource/WorkspaceFileResourceBuilder.java](recaf-core/src/main/java/software/coley/recaf/workspace/model/resource/WorkspaceFileResourceBuilder.java)
- [recaf-core/src/main/java/software/coley/recaf/workspace/model/resource/WorkspaceResource.java](recaf-core/src/main/java/software/coley/recaf/workspace/model/resource/WorkspaceResource.java)
- [recaf-core/src/main/java/software/coley/recaf/workspace/model/resource/WorkspaceResourceBuilder.java](recaf-core/src/main/java/software/coley/recaf/workspace/model/resource/WorkspaceResourceBuilder.java)
- [recaf-core/src/test/java/software/coley/recaf/services/mapping/MappingApplierTest.java](recaf-core/src/test/java/software/coley/recaf/services/mapping/MappingApplierTest.java)
- [recaf-core/src/test/java/software/coley/recaf/services/mapping/aggregate/AggregateMappingManagerTest.java](recaf-core/src/test/java/software/coley/recaf/services/mapping/aggregate/AggregateMappingManagerTest.java)
- [recaf-core/src/test/java/software/coley/recaf/workspace/model/WorkspaceModelTest.java](recaf-core/src/test/java/software/coley/recaf/workspace/model/WorkspaceModelTest.java)
- [recaf-core/src/testFixtures/java/software/coley/recaf/test/dummy/DiamondA.java](recaf-core/src/testFixtures/java/software/coley/recaf/test/dummy/DiamondA.java)
- [recaf-core/src/testFixtures/java/software/coley/recaf/test/dummy/DiamondB.java](recaf-core/src/testFixtures/java/software/coley/recaf/test/dummy/DiamondB.java)
- [recaf-core/src/testFixtures/java/software/coley/recaf/test/dummy/DiamondC.java](recaf-core/src/testFixtures/java/software/coley/recaf/test/dummy/DiamondC.java)
- [recaf-ui/src/main/java/software/coley/recaf/workspace/PathLoadingManager.java](recaf-ui/src/main/java/software/coley/recaf/workspace/PathLoadingManager.java)

</details>



This document provides an overview of the Workspace and Resource systems in Recaf — the core components that manage and organize the code content being edited, such as classes, files, and other resources.

## What are Workspaces and Resources?

In Recaf, a `Workspace` [recaf-core/src/main/java/software/coley/recaf/workspace/model/Workspace.java:44]() is a central container that manages one or more `WorkspaceResource` [recaf-core/src/main/java/software/coley/recaf/workspace/model/resource/WorkspaceResource.java:31]() instances. Resources are collections of content such as Java classes, Android classes, and general files. Each Workspace has a primary Resource (the file or directory you're directly editing) and may contain supporting Resources that provide additional context.

```mermaid
graph TD
    subgraph "Workspace Model [BasicWorkspace]"
        WS["Workspace"] --> PR["Primary Resource"]
        WS --> SR["Supporting Resources"]
        WS --> IR["Internal Resources (Runtime/Android API)"]
        
        PR --> JB["JvmClassBundle"]
        PR --> VB["VersionedJvmClassBundles (Map)"]
        PR --> AB["AndroidClassBundles (Map)"]
        PR --> FB["FileBundle"]
        PR --> ER["EmbeddedResources (Map)"]
    end
```
Sources: [recaf-core/src/main/java/software/coley/recaf/workspace/model/Workspace.java:44-62](), [recaf-core/src/main/java/software/coley/recaf/workspace/model/BasicWorkspace.java:25-74](), [recaf-core/src/main/java/software/coley/recaf/workspace/model/resource/WorkspaceResource.java:31-85]()

## Resource Architecture

A `WorkspaceResource` is a container for various types of content bundles. These bundles store specific types of information, such as JVM classes, Android classes, and general files.

```mermaid
classDiagram
    class WorkspaceResource {
        <<interface>>
        +getJvmClassBundle() JvmClassBundle
        +getVersionedJvmClassBundles() NavigableMap
        +getAndroidClassBundles() Map
        +getFileBundle() FileBundle
        +getEmbeddedResources() Map
        +getContainingResource() WorkspaceResource
    }
    
    class BasicWorkspaceResource {
        -jvmClassBundle JvmClassBundle
        -fileBundle FileBundle
        -androidClassBundles Map
        -embeddedResources Map
        +setup() void
    }
    
    class AgentServerRemoteVmResource {
        -virtualMachine VirtualMachine
        -client Client
        +connect() void
    }
    
    WorkspaceResource <|-- BasicWorkspaceResource
    WorkspaceResource <|-- AgentServerRemoteVmResource
    
    class Bundle {
        <<interface>>
        +get(String key) I
        +put(I info) I
        +remove(Object key) I
        +getHistory(String key) Stack
    }
    
    class BasicBundle {
        -backing Map
        -history Map
        +initialPut(I info) void
    }
    
    Bundle <|-- BasicBundle
    WorkspaceResource --> "*" Bundle : contains
```
Sources: [recaf-core/src/main/java/software/coley/recaf/workspace/model/resource/WorkspaceResource.java:31-92](), [recaf-core/src/main/java/software/coley/recaf/workspace/model/resource/BasicWorkspaceResource.java:34-86](), [recaf-core/src/main/java/software/coley/recaf/workspace/model/bundle/Bundle.java:15-20](), [recaf-core/src/main/java/software/coley/recaf/workspace/model/bundle/BasicBundle.java:33-104](), [recaf-core/src/main/java/software/coley/recaf/workspace/model/resource/AgentServerRemoteVmResource.java:38-58]()

### Key Resource Types

1.  **BasicWorkspaceResource**: The standard implementation representing files or directories [recaf-core/src/main/java/software/coley/recaf/workspace/model/resource/BasicWorkspaceResource.java:34]().
2.  **RuntimeWorkspaceResource**: A special resource providing access to JVM runtime classes, automatically added to all workspaces [recaf-core/src/main/java/software/coley/recaf/workspace/model/BasicWorkspace.java:65]().
3.  **AndroidApiResource**: Provides Android API classes for workspaces containing Android content [recaf-core/src/main/java/software/coley/recaf/workspace/model/BasicWorkspace.java:69]().
4.  **AgentServerRemoteVmResource**: Represents a resource connected to a remote JVM via an instrumentation agent [recaf-core/src/main/java/software/coley/recaf/workspace/model/resource/AgentServerRemoteVmResource.java:38]().

## Content Bundles

Resources organize content into different types of `Bundle` [recaf-core/src/main/java/software/coley/recaf/workspace/model/bundle/Bundle.java:15]() objects, each holding a specific kind of `Info` [recaf-core/src/main/java/software/coley/recaf/workspace/model/bundle/BasicBundle.java:33]():

*   **JVM Class Bundle**: Contains `JvmClassInfo` [recaf-core/src/main/java/software/coley/recaf/workspace/model/resource/WorkspaceResource.java:44]().
*   **Versioned JVM Class Bundle**: Stores version-specific classes for Multi-Release JARs [recaf-core/src/main/java/software/coley/recaf/workspace/model/resource/WorkspaceResource.java:53]().
*   **Android Class Bundle**: Contains `AndroidClassInfo` extracted from DEX files [recaf-core/src/main/java/software/coley/recaf/workspace/model/resource/WorkspaceResource.java:64]().
*   **File Bundle**: Contains general `FileInfo` [recaf-core/src/main/java/software/coley/recaf/workspace/model/resource/WorkspaceResource.java:70]().
*   **Embedded Resources**: Map of nested containers (e.g., JAR-in-JAR) [recaf-core/src/main/java/software/coley/recaf/workspace/model/resource/WorkspaceResource.java:85]().

Bundles support a history system via `Stack<I>` [recaf-core/src/main/java/software/coley/recaf/workspace/model/bundle/BasicBundle.java:35](), allowing for changes to be tracked and reverted.

## Resource Management

### Importing and Exporting
Recaf provides specialized services for moving data in and out of the workspace.
*   **Importing**: Handled by `BasicResourceImporter` [recaf-core/src/main/java/software/coley/recaf/services/workspace/io/BasicResourceImporter.java:1-10]() and `BasicInfoImporter` [recaf-core/src/main/java/software/coley/recaf/services/workspace/io/BasicInfoImporter.java:1-10]().
*   **Exporting**: Configured via `WorkspaceExportOptions` [recaf-core/src/main/java/software/coley/recaf/services/workspace/io/WorkspaceExportOptions.java:1-10]().

For details, see [Resource Import/Export](#4.1).

### Class and File Info Model
The content within bundles follows a strict hierarchy of `ClassInfo` and `FileInfo` types, built using the builder pattern (e.g., `JvmClassInfoBuilder` [recaf-core/src/main/java/software/coley/recaf/info/builder/JvmClassInfoBuilder.java:21]()).

For details, see [Class and File Info Model](#4.2).

## Path Node System

Recaf uses a `PathNode` [recaf-core/src/main/java/software/coley/recaf/path/PathNodes.java:15]() system to represent specific locations within a workspace. This hierarchy allows services to identify the exact context of a code entity.

```mermaid
graph LR
    WPN["WorkspacePathNode"] --> RPN["ResourcePathNode"]
    RPN --> BPN["BundlePathNode"]
    BPN --> DPN["DirectoryPathNode"]
    DPN --> CPN["ClassPathNode"]
    CPN --> MPN["ClassMemberPathNode"]
    DPN --> FPN["FilePathNode"]
```
Sources: [recaf-core/src/main/java/software/coley/recaf/path/ResourcePathNode.java:23](), [recaf-core/src/main/java/software/coley/recaf/path/BundlePathNode.java:21](), [recaf-core/src/main/java/software/coley/recaf/path/ClassPathNode.java:20](), [recaf-core/src/main/java/software/coley/recaf/path/ClassMemberPathNode.java:23](), [recaf-core/src/main/java/software/coley/recaf/path/FilePathNode.java:17]()

For details, see [Path Node System](#4.3).

## Inheritance and Analysis
Workspaces are integrated with analysis services like the `InheritanceGraph` [recaf-core/src/main/java/software/coley/recaf/services/inheritance/InheritanceGraph.java:43](), which builds a navigable map of class relationships across all resources in the workspace [recaf-core/src/main/java/software/coley/recaf/services/inheritance/InheritanceGraph.java:65-79]().

For details on hierarchy analysis, see [Inheritance Graph](#7.4).

---

# Page: Resource Import/Export

# Resource Import/Export

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [recaf-core/src/main/java/software/coley/recaf/info/properties/builtin/ZipEntryIndexProperty.java](recaf-core/src/main/java/software/coley/recaf/info/properties/builtin/ZipEntryIndexProperty.java)
- [recaf-core/src/main/java/software/coley/recaf/info/properties/builtin/ZipMarkerProperty.java](recaf-core/src/main/java/software/coley/recaf/info/properties/builtin/ZipMarkerProperty.java)
- [recaf-core/src/main/java/software/coley/recaf/services/transform/TransformationApplierConfig.java](recaf-core/src/main/java/software/coley/recaf/services/transform/TransformationApplierConfig.java)
- [recaf-core/src/main/java/software/coley/recaf/services/transform/TransformationApplierService.java](recaf-core/src/main/java/software/coley/recaf/services/transform/TransformationApplierService.java)
- [recaf-core/src/main/java/software/coley/recaf/services/workspace/io/BasicClassPatcher.java](recaf-core/src/main/java/software/coley/recaf/services/workspace/io/BasicClassPatcher.java)
- [recaf-core/src/main/java/software/coley/recaf/services/workspace/io/BasicInfoImporter.java](recaf-core/src/main/java/software/coley/recaf/services/workspace/io/BasicInfoImporter.java)
- [recaf-core/src/main/java/software/coley/recaf/services/workspace/io/BasicResourceImporter.java](recaf-core/src/main/java/software/coley/recaf/services/workspace/io/BasicResourceImporter.java)
- [recaf-core/src/main/java/software/coley/recaf/services/workspace/io/ByteArrayWorkspaceExportConsumer.java](recaf-core/src/main/java/software/coley/recaf/services/workspace/io/ByteArrayWorkspaceExportConsumer.java)
- [recaf-core/src/main/java/software/coley/recaf/services/workspace/io/InfoImporterConfig.java](recaf-core/src/main/java/software/coley/recaf/services/workspace/io/InfoImporterConfig.java)
- [recaf-core/src/main/java/software/coley/recaf/services/workspace/io/PathWorkspaceExportConsumer.java](recaf-core/src/main/java/software/coley/recaf/services/workspace/io/PathWorkspaceExportConsumer.java)
- [recaf-core/src/main/java/software/coley/recaf/services/workspace/io/ResourceImporterConfig.java](recaf-core/src/main/java/software/coley/recaf/services/workspace/io/ResourceImporterConfig.java)
- [recaf-core/src/main/java/software/coley/recaf/services/workspace/io/WorkspaceCompressType.java](recaf-core/src/main/java/software/coley/recaf/services/workspace/io/WorkspaceCompressType.java)
- [recaf-core/src/main/java/software/coley/recaf/services/workspace/io/WorkspaceExportConsumer.java](recaf-core/src/main/java/software/coley/recaf/services/workspace/io/WorkspaceExportConsumer.java)
- [recaf-core/src/main/java/software/coley/recaf/util/ShortcutUtil.java](recaf-core/src/main/java/software/coley/recaf/util/ShortcutUtil.java)
- [recaf-core/src/test/java/software/coley/recaf/services/workspace/io/InfoImporterTest.java](recaf-core/src/test/java/software/coley/recaf/services/workspace/io/InfoImporterTest.java)
- [recaf-core/src/test/java/software/coley/recaf/services/workspace/io/ResourceImporterTest.java](recaf-core/src/test/java/software/coley/recaf/services/workspace/io/ResourceImporterTest.java)
- [recaf-core/src/test/java/software/coley/recaf/services/workspace/io/WorkspaceExporterTest.java](recaf-core/src/test/java/software/coley/recaf/services/workspace/io/WorkspaceExporterTest.java)
- [recaf-ui/src/main/java/software/coley/recaf/ui/config/ExportConfig.java](recaf-ui/src/main/java/software/coley/recaf/ui/config/ExportConfig.java)
- [recaf-ui/src/main/java/software/coley/recaf/ui/dnd/WorkspaceLoadingDropListener.java](recaf-ui/src/main/java/software/coley/recaf/ui/dnd/WorkspaceLoadingDropListener.java)
- [recaf-ui/src/main/java/software/coley/recaf/util/ErrorDialogs.java](recaf-ui/src/main/java/software/coley/recaf/util/ErrorDialogs.java)
- [recaf-ui/src/main/java/software/coley/recaf/util/RecafURLStreamHandlerProvider.java](recaf-ui/src/main/java/software/coley/recaf/util/RecafURLStreamHandlerProvider.java)
- [recaf-ui/src/main/java/software/coley/recaf/workspace/PathExportingManager.java](recaf-ui/src/main/java/software/coley/recaf/workspace/PathExportingManager.java)

</details>



This document details the Resource Import/Export system in Recaf, which handles the conversion between external file formats (JARs, classes, DEX files, etc.) and Recaf's internal workspace model. The import process reads various file formats into structured workspace resources, while the export process writes workspace data back to files or directories, preserving the original structure and metadata.

For information about the Workspace model itself, see [Workspace and Resources](#4).

## System Overview

```mermaid
graph TD
    subgraph "External Sources"
        FILE["File (.jar, .class, .dex)"]
        URL["Remote URL"]
        DIR["Directory"]
        BYTES["Raw Bytes"]
    end

    subgraph "Import Process"
        RI["BasicResourceImporter"]
        II["BasicInfoImporter"]
        CP["BasicClassPatcher"]
    end

    subgraph "Internal Model"
        WR["WorkspaceResource"]
        JCB["JvmClassBundle"]
        VCB["VersionedJvmClassBundle"]
        ACB["AndroidClassBundle"]
        FB["FileBundle"]
        ER["EmbeddedResources"]
    end

    subgraph "Export Process"
        WE["WorkspaceExporter"]
        WEO["WorkspaceExportOptions"]
        WEC["WorkspaceExportConsumer"]
        PEM["PathExportingManager"]
    end

    subgraph "Output Targets"
        OUTFILE["Single File (JAR/ZIP)"]
        OUTDIR["Directory Structure"]
    end

    FILE --> RI
    URL --> RI
    DIR --> RI
    BYTES --> RI

    RI --> II
    II --> CP
    II --> WR

    WR --> JCB
    WR --> VCB
    WR --> ACB
    WR --> FB
    WR --> ER

    WR --> PEM
    PEM --> WE
    WEO --> WE
    WE --> WEC

    WEC --> OUTFILE
    WEC --> OUTDIR
```

Sources: [recaf-core/src/main/java/software/coley/recaf/services/workspace/io/BasicResourceImporter.java:1-101](), [recaf-core/src/main/java/software/coley/recaf/services/workspace/io/BasicInfoImporter.java:1-53](), [recaf-ui/src/main/java/software/coley/recaf/workspace/PathExportingManager.java:48-174]()

## Resource Import System

The import system is responsible for reading files and transforming them into workspace resources that Recaf can manipulate.

### Import Components

| Component | Class | Description |
| :--- | :--- | :--- |
| **Resource Importer** | `BasicResourceImporter` | High-level service for creating `WorkspaceResource` from various sources. [recaf-core/src/main/java/software/coley/recaf/services/workspace/io/BasicResourceImporter.java:90-90]() |
| **Info Importer** | `BasicInfoImporter` | Low-level service for reading individual `Info` objects (classes or files) from byte sources. [recaf-core/src/main/java/software/coley/recaf/services/workspace/io/BasicInfoImporter.java:42-42]() |
| **Class Patcher** | `BasicClassPatcher` | Uses CafeDude to fix malformed or obfuscated bytecode that would otherwise crash ASM. [recaf-core/src/main/java/software/coley/recaf/services/workspace/io/BasicClassPatcher.java:38-38]() |
| **Drop Listener** | `WorkspaceLoadingDropListener` | Handles drag-and-drop events from the UI to load or append to workspaces. [recaf-ui/src/main/java/software/coley/recaf/ui/dnd/WorkspaceLoadingDropListener.java:32-32]() |

### Import Process Flow

The import process follows these general steps:

1. A source (file, URL, bytes) is passed to `ResourceImporter.importResource()`. [recaf-core/src/main/java/software/coley/recaf/services/workspace/io/BasicResourceImporter.java:626-646]()
2. The importer identifies the type of content. `BasicInfoImporter.readInfo` uses byte headers to match types like DEX, ZIP, or Java classes. [recaf-core/src/main/java/software/coley/recaf/services/workspace/io/BasicInfoImporter.java:57-115]()
3. If content is a class, `BasicClassPatcher` may be invoked based on `InfoImporterConfig.getClassPatchMode()`. [recaf-core/src/main/java/software/coley/recaf/services/workspace/io/BasicInfoImporter.java:176-183]()
4. Different handling paths are chosen based on the content type:
   - **Single class file**: Created as a `JvmClassInfo` and wrapped in a bundle. [recaf-core/src/main/java/software/coley/recaf/services/workspace/io/BasicResourceImporter.java:124-142]()
   - **ZIP/JAR container**: Processed via `handleZip`, which iterates through entries and recursively processes embedded archives. [recaf-core/src/main/java/software/coley/recaf/services/workspace/io/BasicResourceImporter.java:177-265]()
   - **Directory**: Processed via `handleDirectory`, walking the file tree. [recaf-core/src/main/java/software/coley/recaf/services/workspace/io/BasicResourceImporter.java:266-304]()

```mermaid
flowchart TD
    Start([Start Import]) --> Identify["BasicInfoImporter.readInfo"]
    Identify --> MatchHeader{Match Header?}
    
    MatchHeader -->|Class| Patch["BasicClassPatcher.patch"]
    MatchHeader -->|ZIP/JAR| Zip["BasicResourceImporter.handleZip"]
    MatchHeader -->|DEX| Dex["DexIOUtil.read"]
    MatchHeader -->|Other| File["FileInfoBuilder"]

    Patch --> AddJvm["Add to BasicJvmClassBundle"]
    Zip --> Recurse["Recursive Entry Processing"]
    Dex --> AddAndroid["Add to AndroidClassBundle"]
    File --> AddFile["Add to BasicFileBundle"]
```

Sources: [recaf-core/src/main/java/software/coley/recaf/services/workspace/io/BasicInfoImporter.java:57-115](), [recaf-core/src/main/java/software/coley/recaf/services/workspace/io/BasicResourceImporter.java:177-265]()

### Drag-and-Drop Loading

The `WorkspaceLoadingDropListener` handles file drops onto the UI. Depending on the `WorkspaceExplorerConfig`, it either creates a new workspace using `PathLoadingManager.asyncNewWorkspace` or appends the files to the current workspace. [recaf-ui/src/main/java/software/coley/recaf/ui/dnd/WorkspaceLoadingDropListener.java:48-80]()

## Resource Export System

The export system transforms workspace resources back into files or directories.

### Export Management

The `PathExportingManager` serves as the primary UI-facing entry point for exporting. It handles:
- Validating the current workspace. [recaf-ui/src/main/java/software/coley/recaf/workspace/PathExportingManager.java:66-73]()
- Prompting the user for a save location using `FileChooser` or `DirectoryChooser`. [recaf-ui/src/main/java/software/coley/recaf/workspace/PathExportingManager.java:115-158]()
- Warning users if no changes (dirty keys) are present in the workspace. [recaf-ui/src/main/java/software/coley/recaf/workspace/PathExportingManager.java:101-112]()

### Export Configuration

`WorkspaceExportOptions` configures the `WorkspaceExporter`. Key settings include:
- **`WorkspaceCompressType`**: Determines if the output should be compressed (MATCH_ORIGINAL, ALWAYS, NEVER, SMART). [recaf-core/src/main/java/software/coley/recaf/services/workspace/io/WorkspaceCompressType.java:8-33]()
- **`WorkspaceOutputType`**: Choice between a single `FILE` (JAR/ZIP) or a `DIRECTORY` structure. [recaf-core/src/main/java/software/coley/recaf/services/workspace/io/WorkspaceOutputType.java:8-17]()
- **`WorkspaceExportConsumer`**: Defines how bytes are actually written (e.g., `PathWorkspaceExportConsumer` writes to disk). [recaf-core/src/main/java/software/coley/recaf/services/workspace/io/PathWorkspaceExportConsumer.java:16-21]()

### Export Process Flow

1. `WorkspaceExporter.export(Workspace)` is called.
2. The exporter populates a map of all contents from the primary resource and (optionally) supporting resources. [recaf-core/src/main/java/software/coley/recaf/services/workspace/io/WorkspaceExportOptions.java:114-172]()
3. Classes are mapped back to their original paths using `PathOriginalNameProperty` or `PathPrefixProperty`. [recaf-core/src/main/java/software/coley/recaf/services/workspace/io/WorkspaceExportOptions.java:206-217]()
4. Multi-release classes are written to `META-INF/versions/`. [recaf-core/src/main/java/software/coley/recaf/services/workspace/io/WorkspaceExportOptions.java:222-230]()
5. The `WorkspaceExportConsumer` writes the final data. [recaf-core/src/main/java/software/coley/recaf/services/workspace/io/WorkspaceExportOptions.java:164-168]()

```mermaid
graph LR
    subgraph "Workspace Data"
        W[Workspace] --> PR[Primary Resource]
        PR --> JCB[JvmClassBundle]
        PR --> FB[FileBundle]
    end

    subgraph "Exporter Logic"
        WE[WorkspaceExporter]
        WEO[WorkspaceExportOptions]
    end

    subgraph "Output"
        WEC[WorkspaceExportConsumer]
        OUT[File / Directory]
    end

    W --> WE
    WEO --> WE
    WE --> WEC
    WEC --> OUT
```

Sources: [recaf-core/src/main/java/software/coley/recaf/services/workspace/io/WorkspaceExportOptions.java:114-172](), [recaf-ui/src/main/java/software/coley/recaf/workspace/PathExportingManager.java:161-174]()

## Configuration and Strategies

### ZIP Strategies
Recaf supports multiple strategies for reading ZIP archives via `ResourceImporterConfig`:
- **JVM**: Uses a logic similar to the standard `java.util.zip` but with enhancements for handling duplicate entries. [recaf-core/src/main/java/software/coley/recaf/services/workspace/io/ResourceImporterConfig.java:167-169]()
- **STANDARD**: A forward-scanning reader. [recaf-core/src/main/java/software/coley/recaf/services/workspace/io/ResourceImporterConfig.java:153-165]()
- **NAIVE**: A local-file-header-only reader for malformed archives. [recaf-core/src/main/java/software/coley/recaf/services/workspace/io/ResourceImporterConfig.java:148-150]()

### Class Patching Modes
`InfoImporterConfig` defines how strictly Recaf validates classes during import:
- **`ALWAYS_FILTER`**: Always run the `BasicClassPatcher`.
- **`CHECK_BASIC_THEN_FILTER`**: Check for basic class validity before patching.
- **`SKIP_FILTER`**: Do not patch; use for maximum speed on known-good classes.

Sources: [recaf-core/src/main/java/software/coley/recaf/services/workspace/io/ResourceImporterConfig.java:38-58](), [recaf-core/src/main/java/software/coley/recaf/services/workspace/io/InfoImporterConfig.java:45-62]()

---

# Page: Class and File Info Model

# Class and File Info Model

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [recaf-core/src/main/java/software/coley/recaf/info/AndroidClassInfo.java](recaf-core/src/main/java/software/coley/recaf/info/AndroidClassInfo.java)
- [recaf-core/src/main/java/software/coley/recaf/info/BasicClassInfo.java](recaf-core/src/main/java/software/coley/recaf/info/BasicClassInfo.java)
- [recaf-core/src/main/java/software/coley/recaf/info/BasicFileInfo.java](recaf-core/src/main/java/software/coley/recaf/info/BasicFileInfo.java)
- [recaf-core/src/main/java/software/coley/recaf/info/BasicInnerClassInfo.java](recaf-core/src/main/java/software/coley/recaf/info/BasicInnerClassInfo.java)
- [recaf-core/src/main/java/software/coley/recaf/info/BasicJvmClassInfo.java](recaf-core/src/main/java/software/coley/recaf/info/BasicJvmClassInfo.java)
- [recaf-core/src/main/java/software/coley/recaf/info/BasicNativeLibraryFileInfo.java](recaf-core/src/main/java/software/coley/recaf/info/BasicNativeLibraryFileInfo.java)
- [recaf-core/src/main/java/software/coley/recaf/info/BasicTextFileInfo.java](recaf-core/src/main/java/software/coley/recaf/info/BasicTextFileInfo.java)
- [recaf-core/src/main/java/software/coley/recaf/info/ClassInfo.java](recaf-core/src/main/java/software/coley/recaf/info/ClassInfo.java)
- [recaf-core/src/main/java/software/coley/recaf/info/FileInfo.java](recaf-core/src/main/java/software/coley/recaf/info/FileInfo.java)
- [recaf-core/src/main/java/software/coley/recaf/info/Info.java](recaf-core/src/main/java/software/coley/recaf/info/Info.java)
- [recaf-core/src/main/java/software/coley/recaf/info/NativeLibraryFileInfo.java](recaf-core/src/main/java/software/coley/recaf/info/NativeLibraryFileInfo.java)
- [recaf-core/src/main/java/software/coley/recaf/info/StubClassInfo.java](recaf-core/src/main/java/software/coley/recaf/info/StubClassInfo.java)
- [recaf-core/src/main/java/software/coley/recaf/info/StubFieldMember.java](recaf-core/src/main/java/software/coley/recaf/info/StubFieldMember.java)
- [recaf-core/src/main/java/software/coley/recaf/info/StubFileInfo.java](recaf-core/src/main/java/software/coley/recaf/info/StubFileInfo.java)
- [recaf-core/src/main/java/software/coley/recaf/info/StubMember.java](recaf-core/src/main/java/software/coley/recaf/info/StubMember.java)
- [recaf-core/src/main/java/software/coley/recaf/info/StubMethodMember.java](recaf-core/src/main/java/software/coley/recaf/info/StubMethodMember.java)
- [recaf-core/src/main/java/software/coley/recaf/info/TextFileInfo.java](recaf-core/src/main/java/software/coley/recaf/info/TextFileInfo.java)
- [recaf-core/src/main/java/software/coley/recaf/info/builder/AudioFileInfoBuilder.java](recaf-core/src/main/java/software/coley/recaf/info/builder/AudioFileInfoBuilder.java)
- [recaf-core/src/main/java/software/coley/recaf/info/builder/FileInfoBuilder.java](recaf-core/src/main/java/software/coley/recaf/info/builder/FileInfoBuilder.java)
- [recaf-core/src/main/java/software/coley/recaf/info/builder/JvmClassInfoBuilder.java](recaf-core/src/main/java/software/coley/recaf/info/builder/JvmClassInfoBuilder.java)
- [recaf-core/src/main/java/software/coley/recaf/info/builder/NativeLibraryFileInfoBuilder.java](recaf-core/src/main/java/software/coley/recaf/info/builder/NativeLibraryFileInfoBuilder.java)
- [recaf-core/src/main/java/software/coley/recaf/info/builder/TextFileInfoBuilder.java](recaf-core/src/main/java/software/coley/recaf/info/builder/TextFileInfoBuilder.java)
- [recaf-core/src/main/java/software/coley/recaf/services/attach/BasicAttachManager.java](recaf-core/src/main/java/software/coley/recaf/services/attach/BasicAttachManager.java)
- [recaf-core/src/main/java/software/coley/recaf/util/ByteHeaderUtil.java](recaf-core/src/main/java/software/coley/recaf/util/ByteHeaderUtil.java)
- [recaf-core/src/main/java/software/coley/recaf/util/StringDecodingResult.java](recaf-core/src/main/java/software/coley/recaf/util/StringDecodingResult.java)
- [recaf-core/src/main/java/software/coley/recaf/util/io/ByteSources.java](recaf-core/src/main/java/software/coley/recaf/util/io/ByteSources.java)
- [recaf-core/src/main/java/software/coley/recaf/util/io/LocalFileHeaderSource.java](recaf-core/src/main/java/software/coley/recaf/util/io/LocalFileHeaderSource.java)
- [recaf-core/src/main/java/software/coley/recaf/util/io/MemorySegmentDataSource.java](recaf-core/src/main/java/software/coley/recaf/util/io/MemorySegmentDataSource.java)
- [recaf-core/src/main/java/software/coley/recaf/util/threading/ThreadPoolFactory.java](recaf-core/src/main/java/software/coley/recaf/util/threading/ThreadPoolFactory.java)
- [recaf-core/src/main/java/software/coley/recaf/util/threading/ThreadUtil.java](recaf-core/src/main/java/software/coley/recaf/util/threading/ThreadUtil.java)
- [recaf-core/src/main/java/software/coley/recaf/workspace/model/resource/RuntimeWorkspaceResource.java](recaf-core/src/main/java/software/coley/recaf/workspace/model/resource/RuntimeWorkspaceResource.java)
- [recaf-core/src/test/java/software/coley/recaf/info/ClassInfoTest.java](recaf-core/src/test/java/software/coley/recaf/info/ClassInfoTest.java)
- [recaf-core/src/test/java/software/coley/recaf/info/JvmClassInfoTest.java](recaf-core/src/test/java/software/coley/recaf/info/JvmClassInfoTest.java)
- [recaf-core/src/test/java/software/coley/recaf/info/member/FieldMemberTest.java](recaf-core/src/test/java/software/coley/recaf/info/member/FieldMemberTest.java)
- [recaf-core/src/test/java/software/coley/recaf/services/mapping/gen/MappingGeneratorTest.java](recaf-core/src/test/java/software/coley/recaf/services/mapping/gen/MappingGeneratorTest.java)
- [recaf-core/src/test/java/software/coley/recaf/util/TypesTest.java](recaf-core/src/test/java/software/coley/recaf/util/TypesTest.java)

</details>



The Class and File Info model provides a structured, object-oriented representation of all content within a Recaf workspace. Rather than working with raw bytes or low-level ASM/Dex structures directly, Recaf uses an abstraction layer that unifies metadata, member data, and properties for both JVM and Android classes, as well as various file types.

## Info Hierarchy

All primary data entities in Recaf implement the `Info` interface [recaf-core/src/main/java/software/coley/recaf/info/Info.java](). This interface extends `PropertyContainer`, allowing arbitrary metadata to be attached to any class or file.

### Class Info Model
Classes are represented by the `ClassInfo` interface [recaf-core/src/main/java/software/coley/recaf/info/ClassInfo.java:25](). This interface provides a unified view of a class regardless of whether it originates from a Java Virtual Machine (JVM) or an Android (Dex) environment.

*   **`JvmClassInfo`**: Represents a standard Java class file. It provides access to the raw bytecode and an ASM `ClassReader` [recaf-core/src/main/java/software/coley/recaf/info/JvmClassInfo.java]().
*   **`AndroidClassInfo`**: Represents a class within a Dalvik Executable (DEX). It wraps a `ClassDefinition` from the Dalvik-specific libraries [recaf-core/src/main/java/software/coley/recaf/info/AndroidClassInfo.java]().

### File Info Model
Non-class resources are represented by the `FileInfo` interface [recaf-core/src/main/java/software/coley/recaf/info/FileInfo.java:12](). Recaf specializes these based on binary signatures (magic bytes) [recaf-core/src/main/java/software/coley/recaf/util/ByteHeaderUtil.java]().

| Type | Interface | Implementation |
| :--- | :--- | :--- |
| **Text** | `TextFileInfo` | `BasicTextFileInfo` |
| **Image** | `ImageFileInfo` | `BasicImageFileInfo` |
| **Audio** | `AudioFileInfo` | `BasicAudioFileInfo` |
| **Video** | `VideoFileInfo` | `BasicVideoFileInfo` |
| **Native Library** | `NativeLibraryFileInfo` | `BasicNativeLibraryFileInfo` |
| **Zip/Archive** | `ZipFileInfo` | `BasicZipFileInfo` |

### Code Entity Mapping
The following diagram illustrates how the abstract interfaces map to specific implementation classes and builders.

**Model Entity Relationships**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["JVM Class"]
        B["Android Class"]
        C["Text File"]
        D["Binary File"]
    end

    subgraph "Code Entity Space"
        A --> JCI["JvmClassInfo"]
        B --> ACI["AndroidClassInfo"]
        C --> TFI["TextFileInfo"]
        D --> FI["FileInfo"]

        JCI -.-> BJCI["BasicJvmClassInfo"]
        ACI -.-> BACI["BasicAndroidClassInfo"]
        TFI -.-> BTFI["BasicTextFileInfo"]
        FI -.-> BFI["BasicFileInfo"]

        BJCI -- "Built by" --> JCIB["JvmClassInfoBuilder"]
        BTFI -- "Built by" --> TFIB["TextFileInfoBuilder"]
    end
```
Sources: [recaf-core/src/main/java/software/coley/recaf/info/ClassInfo.java:25-26](), [recaf-core/src/main/java/software/coley/recaf/info/BasicClassInfo.java:29-47](), [recaf-core/src/main/java/software/coley/recaf/info/BasicJvmClassInfo.java:14-27](), [recaf-core/src/main/java/software/coley/recaf/info/FileInfo.java:12-162]().

## Class Members and Annotations

Classes contain `FieldMember` and `MethodMember` instances, both of which inherit from `ClassMember` [recaf-core/src/main/java/software/coley/recaf/info/member/ClassMember.java]().

*   **Members**: Store access flags, name, descriptor, and signature [recaf-core/src/main/java/software/coley/recaf/info/member/BasicMember.java:17-40]().
*   **Annotations**: Both classes and members can be `Annotated`. Annotations are stored as `AnnotationInfo` [recaf-core/src/main/java/software/coley/recaf/info/annotation/AnnotationInfo.java](), which contains a map of `AnnotationElement` values [recaf-core/src/main/java/software/coley/recaf/info/annotation/BasicAnnotationInfo.java:18-30]().
*   **Inner Classes**: Metadata about nested types is stored in `InnerClassInfo` objects [recaf-core/src/main/java/software/coley/recaf/info/BasicInnerClassInfo.java:12-25]().

**Class Composition Diagram**
```mermaid
classDiagram
    class ClassInfo {
        <<interface>>
        +getName() String
        +getFields() List~FieldMember~
        +getMethods() List~MethodMember~
        +getAnnotations() List~AnnotationInfo~
    }
    class ClassMember {
        <<interface>>
        +getDeclaringClass() ClassInfo
        +getName() String
        +getDescriptor() String
    }
    class JvmClassInfo {
        <<interface>>
        +getBytecode() byte[]
        +getVersion() int
    }
    
    ClassInfo <|-- JvmClassInfo
    ClassInfo "1" *-- "many" ClassMember
    ClassMember <|-- FieldMember
    ClassMember <|-- MethodMember
    ClassInfo "1" *-- "many" AnnotationInfo
```
Sources: [recaf-core/src/main/java/software/coley/recaf/info/ClassInfo.java:191-201](), [recaf-core/src/main/java/software/coley/recaf/info/member/ClassMember.java](), [recaf-core/src/main/java/software/coley/recaf/info/JvmClassInfo.java]().

## Builder Pattern

Recaf uses a fluent builder pattern to construct `Info` objects. This is critical for ensuring immutability once an object is added to the workspace, while allowing flexible construction from various sources (ASM `ClassReader`, raw bytes, or existing info objects).

### JvmClassInfoBuilder
The `JvmClassInfoBuilder` [recaf-core/src/main/java/software/coley/recaf/info/builder/JvmClassInfoBuilder.java:56]() is the primary way to create JVM class models. It can:
1.  **Adapt from bytes**: Uses an internal `ClassVisitor` to populate fields [recaf-core/src/main/java/software/coley/recaf/info/builder/JvmClassInfoBuilder.java:176-178]().
2.  **Clone existing info**: Allows modifying a class by creating a builder from a current `JvmClassInfo`, changing a field, and calling `build()` [recaf-core/src/main/java/software/coley/recaf/info/builder/JvmClassInfoBuilder.java:76-80]().

### FileInfoBuilder
The `FileInfoBuilder` [recaf-core/src/main/java/software/coley/recaf/info/builder/FileInfoBuilder.java]() uses `ByteHeaderUtil` to automatically determine the correct `FileInfo` implementation based on the file's magic bytes [recaf-core/src/main/java/software/coley/recaf/info/builder/FileInfoBuilder.java:55-75]().

**Data Flow: Bytecode to Model**
```mermaid
graph LR
    Bytes["byte[] / ClassReader"] --> JCIB["JvmClassInfoBuilder"]
    JCIB --> Adapter["ClassBuilderAdapter (ASM ClassVisitor)"]
    Adapter --> BJCI["BasicJvmClassInfo"]
    BJCI --> Result["JvmClassInfo"]
```
Sources: [recaf-core/src/main/java/software/coley/recaf/info/builder/JvmClassInfoBuilder.java:176-205](), [recaf-core/src/main/java/software/coley/recaf/info/builder/FileInfoBuilder.java:55-80]().

## Stub Implementations

Recaf provides "Stub" implementations (e.g., `StubClassInfo`, `StubFileInfo`) used as placeholders or for testing [recaf-core/src/main/java/software/coley/recaf/info/StubClassInfo.java:28](). These are useful when a class name is known but its content is not yet available or is irrelevant to the current operation (such as during mapping generation tests) [recaf-core/src/test/java/software/coley/recaf/services/mapping/gen/MappingGeneratorTest.java:70-94]().

## Runtime Workspace Resource

A special implementation of a resource, the `RuntimeWorkspaceResource`, uses these models to represent classes from the Recaf process's own classpath or the system's boot classpath [recaf-core/src/main/java/software/coley/recaf/workspace/model/resource/RuntimeWorkspaceResource.java:39](). It lazily populates `JvmClassInfo` objects by reading system resources [recaf-core/src/main/java/software/coley/recaf/workspace/model/resource/RuntimeWorkspaceResource.java:120-130]().

Sources: [recaf-core/src/main/java/software/coley/recaf/workspace/model/resource/RuntimeWorkspaceResource.java:79-116](), [recaf-core/src/main/java/software/coley/recaf/info/StubClassInfo.java:28-55]().

---

# Page: Path Node System

# Path Node System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [recaf-core/src/main/java/software/coley/recaf/path/AnnotationPathNode.java](recaf-core/src/main/java/software/coley/recaf/path/AnnotationPathNode.java)
- [recaf-core/src/main/java/software/coley/recaf/path/BundlePathNode.java](recaf-core/src/main/java/software/coley/recaf/path/BundlePathNode.java)
- [recaf-core/src/main/java/software/coley/recaf/path/CatchPathNode.java](recaf-core/src/main/java/software/coley/recaf/path/CatchPathNode.java)
- [recaf-core/src/main/java/software/coley/recaf/path/ClassMemberPathNode.java](recaf-core/src/main/java/software/coley/recaf/path/ClassMemberPathNode.java)
- [recaf-core/src/main/java/software/coley/recaf/path/ClassPathNode.java](recaf-core/src/main/java/software/coley/recaf/path/ClassPathNode.java)
- [recaf-core/src/main/java/software/coley/recaf/path/DirectoryPathNode.java](recaf-core/src/main/java/software/coley/recaf/path/DirectoryPathNode.java)
- [recaf-core/src/main/java/software/coley/recaf/path/FilePathNode.java](recaf-core/src/main/java/software/coley/recaf/path/FilePathNode.java)
- [recaf-core/src/main/java/software/coley/recaf/path/InnerClassPathNode.java](recaf-core/src/main/java/software/coley/recaf/path/InnerClassPathNode.java)
- [recaf-core/src/main/java/software/coley/recaf/path/LineNumberPathNode.java](recaf-core/src/main/java/software/coley/recaf/path/LineNumberPathNode.java)
- [recaf-core/src/main/java/software/coley/recaf/path/LocalVariablePathNode.java](recaf-core/src/main/java/software/coley/recaf/path/LocalVariablePathNode.java)
- [recaf-core/src/main/java/software/coley/recaf/path/PathNode.java](recaf-core/src/main/java/software/coley/recaf/path/PathNode.java)
- [recaf-core/src/main/java/software/coley/recaf/path/PathNodes.java](recaf-core/src/main/java/software/coley/recaf/path/PathNodes.java)
- [recaf-core/src/main/java/software/coley/recaf/path/ResourcePathNode.java](recaf-core/src/main/java/software/coley/recaf/path/ResourcePathNode.java)
- [recaf-core/src/main/java/software/coley/recaf/path/ThrowsPathNode.java](recaf-core/src/main/java/software/coley/recaf/path/ThrowsPathNode.java)
- [recaf-core/src/main/java/software/coley/recaf/path/WorkspacePathNode.java](recaf-core/src/main/java/software/coley/recaf/path/WorkspacePathNode.java)
- [recaf-core/src/main/java/software/coley/recaf/services/mapping/MappingApplierConfig.java](recaf-core/src/main/java/software/coley/recaf/services/mapping/MappingApplierConfig.java)
- [recaf-core/src/main/java/software/coley/recaf/util/visitors/IndexCountingMethodVisitor.java](recaf-core/src/main/java/software/coley/recaf/util/visitors/IndexCountingMethodVisitor.java)
- [recaf-core/src/test/java/software/coley/recaf/path/PathNodeTest.java](recaf-core/src/test/java/software/coley/recaf/path/PathNodeTest.java)
- [recaf-core/src/test/java/software/coley/recaf/services/comment/CommentManagerTest.java](recaf-core/src/test/java/software/coley/recaf/services/comment/CommentManagerTest.java)

</details>



The Path Node System is a modular value-type framework used to represent specific locations within a Recaf `Workspace`. It provides a hierarchical "chain" of data, allowing any component to traverse from a specific entity (like a method instruction) up to the containing `Workspace` [recaf-core/src/main/java/software/coley/recaf/path/PathNode.java:13-15]().

## Overview

A `PathNode` wraps a value and maintains a reference to its parent node. This structure ensures that specific nodes (e.g., a `ClassMemberPathNode`) retain the context of their environment (the class, the bundle, the resource, and the workspace) without needing to pass those objects individually [recaf-core/src/main/java/software/coley/recaf/path/PathNode.java:28-34]().

### Hierarchy Structure

The hierarchy follows the natural containment of Java and Android applications:

| Node Type | Value Type | Parent Type | Description |
| :--- | :--- | :--- | :--- |
| `WorkspacePathNode` | `Workspace` | `null` | The root of all paths [recaf-core/src/main/java/software/coley/recaf/path/WorkspacePathNode.java:15-28](). |
| `ResourcePathNode` | `WorkspaceResource` | `WorkspacePathNode` | Represents a JAR, APK, or directory [recaf-core/src/main/java/software/coley/recaf/path/ResourcePathNode.java:23-51](). |
| `BundlePathNode` | `Bundle` | `ResourcePathNode` | A collection of classes or files [recaf-core/src/main/java/software/coley/recaf/path/BundlePathNode.java:21-49](). |
| `DirectoryPathNode` | `String` | `BundlePathNode` | Represents a Java package or file directory [recaf-core/src/main/java/software/coley/recaf/path/DirectoryPathNode.java:20-48](). |
| `ClassPathNode` | `ClassInfo` | `DirectoryPathNode` | A JVM or Android class [recaf-core/src/main/java/software/coley/recaf/path/ClassPathNode.java:20-48](). |
| `ClassMemberPathNode`| `ClassMember` | `ClassPathNode` | A field or method within a class [recaf-core/src/main/java/software/coley/recaf/path/ClassMemberPathNode.java:23-51](). |

Sources: [recaf-core/src/main/java/software/coley/recaf/path/PathNode.java:1-200](), [recaf-core/src/main/java/software/coley/recaf/path/ClassPathNode.java:1-169](), [recaf-core/src/main/java/software/coley/recaf/path/BundlePathNode.java:1-187]().

## Key Features

### Value Resolution
Nodes provide utility methods to search the hierarchy for specific types. 
- `getValueOfType(Class<T> type)`: Searches the current node and its parents for a value assignable to the requested type [recaf-core/src/main/java/software/coley/recaf/path/PathNode.java:146-154]().
- `getPathOfType(Class<T> type)`: Similar to above, but returns the `PathNode` wrapper instead of the raw value [recaf-core/src/main/java/software/coley/recaf/path/PathNode.java:123-131]().

### Equality and Comparison
Path nodes implement `Comparable` and `equals` based on their location, not just their identity. 
- `equals(Object)`: Two nodes are equal if their values represent the same entity and their parents are also equal [recaf-core/src/main/java/software/coley/recaf/path/ClassPathNode.java:158-168]().
- `localCompare(PathNode<?> o)`: Provides sorting logic for UI components. For example, `ClassMemberPathNode` sorts fields before methods [recaf-core/src/main/java/software/coley/recaf/path/ClassMemberPathNode.java:183-188]().

### Descendant Checking
The system can determine if one path is a child of another using `isDescendantOf(PathNode<?> other)`. This is used extensively for UI tree updates and context menu logic [recaf-core/src/main/java/software/coley/recaf/path/PathNode.java:221-233]().

## Path Node Factory

The `PathNodes` class provides static utility methods to construct paths from scratch. While individual nodes can create children (e.g., `ClassPathNode.child(ClassMember)`), `PathNodes` is preferred for one-time path generation [recaf-core/src/main/java/software/coley/recaf/path/PathNodes.java:21-34]().

### Path Construction Flow

This diagram illustrates how the `PathNodes` factory builds a method path from workspace components.

Title: Method Path Construction Flow
```mermaid
graph TD
    subgraph "Natural Language Space"
        W["'The Workspace'"]
        R["'The Primary JAR'"]
        B["'The Class Bundle'"]
        C["'com.example.MyClass'"]
        M["'void main(String[])'"]
    end

    subgraph "Code Entity Space"
        W_OBJ["Workspace"]
        R_OBJ["WorkspaceResource"]
        B_OBJ["JvmClassBundle"]
        C_OBJ["JvmClassInfo"]
        M_OBJ["MethodMember"]
        
        PN_W["WorkspacePathNode"]
        PN_R["ResourcePathNode"]
        PN_B["BundlePathNode"]
        PN_D["DirectoryPathNode"]
        PN_C["ClassPathNode"]
        PN_M["ClassMemberPathNode"]
    end

    W -- "wraps" --> W_OBJ
    W_OBJ -- "PathNodes.workspacePath()" --> PN_W
    
    R -- "wraps" --> R_OBJ
    PN_W -- "child(resource)" --> PN_R
    
    B -- "wraps" --> B_OBJ
    PN_R -- "child(bundle)" --> PN_B
    
    C -- "wraps" --> C_OBJ
    PN_B -- "child(packageName)" --> PN_D
    PN_D -- "child(classInfo)" --> PN_C
    
    M -- "wraps" --> M_OBJ
    PN_C -- "child(member)" --> PN_M
```
Sources: [recaf-core/src/main/java/software/coley/recaf/path/PathNodes.java:34-141](), [recaf-core/src/main/java/software/coley/recaf/path/WorkspacePathNode.java:39-53]().

## Implementation Details

### AbstractPathNode
Most nodes extend `AbstractPathNode`, which handles the storage of the `typeId`, `parent`, and `value`. It also provides a cached `hashCode` to speed up comparison operations in large workspaces [recaf-core/src/main/java/software/coley/recaf/path/ClassPathNode.java:20](), [recaf-core/src/main/java/software/coley/recaf/path/ClassPathNode.java:163]().

### Embedded Resources
Recaf supports embedded resources (e.g., a JAR inside another JAR). When a resource is embedded, `WorkspacePathNode.child(WorkspaceResource)` automatically detects this and inserts an `EmbeddedResourceContainerPathNode` into the hierarchy to represent the nesting [recaf-core/src/main/java/software/coley/recaf/path/WorkspacePathNode.java:39-53]().

### Instruction and Member Metadata
The system extends deep into class structures:
- **Instructions**: `JvmInstructionPathNode` and `AndroidInstructionPathNode` include an `index` to identify specific opcodes within a method [recaf-core/src/main/java/software/coley/recaf/path/ClassMemberPathNode.java:126-145]().
- **Annotations**: `AnnotationPathNode` can be children of classes, members, or even other annotations [recaf-core/src/main/java/software/coley/recaf/path/ClassPathNode.java:102-104]().

Title: Class Content Path Hierarchy
```mermaid
graph BT
    subgraph "Code Entity Space"
        direction BT
        M_ANNO["AnnotationPathNode"]
        M_INSN["JvmInstructionPathNode"]
        M_VAR["LocalVariablePathNode"]
        M_THROWS["ThrowsPathNode"]
        M_CATCH["CatchPathNode"]
        
        M_NODE["ClassMemberPathNode"]
        C_NODE["ClassPathNode"]
        D_NODE["DirectoryPathNode"]
    end

    M_ANNO -- "childAnnotation()" --> M_NODE
    M_INSN -- "childInsn()" --> M_NODE
    M_VAR -- "childVariable()" --> M_NODE
    M_THROWS -- "childThrows()" --> M_NODE
    M_CATCH -- "childCatch()" --> M_NODE
    
    M_NODE -- "child()" --> C_NODE
    C_NODE -- "child()" --> D_NODE
```
Sources: [recaf-core/src/main/java/software/coley/recaf/path/ClassMemberPathNode.java:74-145](), [recaf-core/src/main/java/software/coley/recaf/path/ClassPathNode.java:80-104]().

## Practical Applications

### Context Menus
When a user right-clicks an item in the UI, Recaf retrieves the associated `PathNode`. Services use `getPathOfType(...)` to determine which actions are available. For example, a "Remap" action is available if a `ClassPathNode` or `ClassMemberPathNode` is present in the path.

### Comment Management
The `CommentManager` uses path nodes to associate comments with specific code entities. When a class is remapped, the manager migrates comments by updating the path nodes to reflect the new class/member names [recaf-core/src/test/java/software/coley/recaf/services/comment/CommentManagerTest.java:54-63](), [recaf-core/src/test/java/software/coley/recaf/services/comment/CommentManagerTest.java:92-117]().

### Navigation
The method `withCurrentWorkspaceContent()` allows Recaf to take a stale path node (pointing to an old version of a class) and resolve it to the most recent version currently stored in the workspace bundle [recaf-core/src/main/java/software/coley/recaf/path/ClassPathNode.java:108-116]().

Sources: [recaf-core/src/main/java/software/coley/recaf/path/PathNode.java:56-58](), [recaf-core/src/main/java/software/coley/recaf/path/ClassPathNode.java:108-116](), [recaf-core/src/test/java/software/coley/recaf/services/comment/CommentManagerTest.java:1-118]().

---

# Page: Bytecode Manipulation

# Bytecode Manipulation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [recaf-core/src/main/java/software/coley/recaf/services/deobfuscation/transform/generic/IllegalNameMappingTransformer.java](recaf-core/src/main/java/software/coley/recaf/services/deobfuscation/transform/generic/IllegalNameMappingTransformer.java)
- [recaf-core/src/main/java/software/coley/recaf/services/mapping/gen/filter/IncludeKeywordNameFilter.java](recaf-core/src/main/java/software/coley/recaf/services/mapping/gen/filter/IncludeKeywordNameFilter.java)
- [recaf-core/src/main/java/software/coley/recaf/services/mapping/gen/filter/IncludeNonAsciiNameFilter.java](recaf-core/src/main/java/software/coley/recaf/services/mapping/gen/filter/IncludeNonAsciiNameFilter.java)
- [recaf-core/src/main/java/software/coley/recaf/services/mapping/gen/filter/IncludeNonJavaIdentifierNameFilter.java](recaf-core/src/main/java/software/coley/recaf/services/mapping/gen/filter/IncludeNonJavaIdentifierNameFilter.java)
- [recaf-core/src/main/java/software/coley/recaf/services/transform/JvmClassTransformer.java](recaf-core/src/main/java/software/coley/recaf/services/transform/JvmClassTransformer.java)
- [recaf-core/src/main/java/software/coley/recaf/services/transform/JvmTransformerContext.java](recaf-core/src/main/java/software/coley/recaf/services/transform/JvmTransformerContext.java)
- [recaf-core/src/main/java/software/coley/recaf/services/transform/TransformResult.java](recaf-core/src/main/java/software/coley/recaf/services/transform/TransformResult.java)
- [recaf-core/src/main/java/software/coley/recaf/services/transform/TransformationApplier.java](recaf-core/src/main/java/software/coley/recaf/services/transform/TransformationApplier.java)
- [recaf-core/src/main/java/software/coley/recaf/util/Keywords.java](recaf-core/src/main/java/software/coley/recaf/util/Keywords.java)
- [recaf-core/src/main/java/software/coley/recaf/util/StringUtil.java](recaf-core/src/main/java/software/coley/recaf/util/StringUtil.java)
- [recaf-core/src/main/java/software/coley/recaf/util/visitors/DuplicateAnnotationRemovingVisitor.java](recaf-core/src/main/java/software/coley/recaf/util/visitors/DuplicateAnnotationRemovingVisitor.java)
- [recaf-core/src/main/java/software/coley/recaf/util/visitors/IllegalSignatureRemovingVisitor.java](recaf-core/src/main/java/software/coley/recaf/util/visitors/IllegalSignatureRemovingVisitor.java)
- [recaf-core/src/test/java/software/coley/recaf/services/deobfuscation/CycleRemovingTest.java](recaf-core/src/test/java/software/coley/recaf/services/deobfuscation/CycleRemovingTest.java)
- [recaf-core/src/test/java/software/coley/recaf/services/transform/TransformationApplierTest.java](recaf-core/src/test/java/software/coley/recaf/services/transform/TransformationApplierTest.java)
- [recaf-core/src/test/java/software/coley/recaf/util/StringUtilTest.java](recaf-core/src/test/java/software/coley/recaf/util/StringUtilTest.java)
- [recaf-ui/src/main/resources/syntax/java.json](recaf-ui/src/main/resources/syntax/java.json)

</details>



This page describes the bytecode manipulation system in Recaf, which provides programmatic control over Java bytecode transformation. It enables modification of bytecode for purposes like deobfuscation, optimization, and analysis. For information about assembling or disassembling bytecode, see the [Assembler System](#6).

## Core Components

The bytecode manipulation system is built around a transformation pipeline that applies a series of transformers to Java classes. The main components are:

```mermaid
graph TD
    User["User"] --> TransformationApplier["TransformationApplier"]
    TransformationApplier --> JvmTransformerContext["JvmTransformerContext"]
    JvmTransformerContext --> Transformers["JvmClassTransformers"]
    JvmTransformerContext --> ClassData["classData (Map)"]
    JvmTransformerContext --> Mappings["AggregatedMappings"]
    ClassData --> Node["ClassNode Representations"]
    ClassData --> Bytecode["Bytecode Representations"]
    
    Transformers --> Deobfuscators["Deobfuscation Transformers"]
    Transformers --> Optimizers["Optimization Transformers"]
    Transformers --> StructuralTransformers["Structural Transformers"]
    
    TransformationApplier --> TransformResult["JvmTransformResult"]
    TransformResult --> ModifiedClasses["Modified Classes"]
    TransformResult --> ResultMappings["Generated Mappings"]
```

Sources:
- [recaf-core/src/main/java/software/coley/recaf/services/transform/TransformationApplier.java:44-75]()
- [recaf-core/src/main/java/software/coley/recaf/services/transform/JvmTransformerContext.java:49-90]()
- [recaf-core/src/main/java/software/coley/recaf/services/transform/JvmClassTransformer.java:18-61]()

### JvmClassTransformer Interface

The `JvmClassTransformer` interface defines the contract for transformers that operate on JVM bytecode. All bytecode transformers implement this interface. For implementation details on how these are applied, see [Transformation Pipeline](#5.1).

```mermaid
classDiagram
    class JvmClassTransformer {
        <<interface>>
        +setup(context, workspace)
        +transform(context, workspace, resource, bundle, initialClassState)
        +dependencies() Set~ClassTransformer~
        +name() String
    }
    
    JvmClassTransformer <|-- DeadCodeRemovingTransformer
    JvmClassTransformer <|-- IllegalNameMappingTransformer
    JvmClassTransformer <|-- IllegalSignatureRemovingTransformer
    
    IllegalNameMappingTransformer ..> DeadCodeRemovingTransformer : depends on
```

Key methods:
- `setup()`: Used for workspace-level setup before transformation begins [[recaf-core/src/main/java/software/coley/recaf/services/transform/JvmClassTransformer.java:27-27]()]
- `transform()`: The main method that performs the actual bytecode transformation [[recaf-core/src/main/java/software/coley/recaf/services/transform/JvmClassTransformer.java:58-60]()]
- `name()`: Returns a human-readable name for the transformer.

Sources:
- [recaf-core/src/main/java/software/coley/recaf/services/transform/JvmClassTransformer.java:18-61]()

### JvmTransformerContext

The `JvmTransformerContext` maintains state during transformation operations. It tracks modified classes, provides access to other transformers, and manages intermediate mappings. It also handles the conversion of `ClassNode` back to `byte[]`, including optional frame recomputation using `WorkspaceClassWriter` [[recaf-core/src/main/java/software/coley/recaf/services/transform/JvmTransformerContext.java:114-124]()].

Key capabilities:
- **Node Tracking**: Stores `ClassNode` representations in `classData` map [[recaf-core/src/main/java/software/coley/recaf/services/transform/JvmTransformerContext.java:52-52]()].
- **Mapping Support**: Uses `AggregatedMappings` to track name changes registered during transformation [[recaf-core/src/main/java/software/coley/recaf/services/transform/JvmTransformerContext.java:89-89]()].
- **Frame Management**: Tracks classes requiring frame recomputation in `recomputeFrameClasses` [[recaf-core/src/main/java/software/coley/recaf/services/transform/JvmTransformerContext.java:53-53]()].

Sources:
- [recaf-core/src/main/java/software/coley/recaf/services/transform/JvmTransformerContext.java:49-155]()

### TransformationApplier

The `TransformationApplier` orchestrates the application of transformers. It resolves dependencies between transformers using a `TransformerQueue` and can parallelize transformation across classes if configured via `TransformationApplierConfig` [[recaf-core/src/main/java/software/coley/recaf/services/transform/TransformationApplier.java:148-151]()].

```mermaid
sequenceDiagram
    participant Applier as TransformationApplier
    participant Queue as TransformerQueue
    participant Context as JvmTransformerContext
    participant Transformer as JvmClassTransformer
    
    Applier->>Queue: buildQueue(transformerClasses)
    Applier->>Context: new JvmTransformerContext(...)
    
    loop Setup Phase
        Applier->>Transformer: setup(context, workspace)
    end
    
    loop Transformation Passes (maxPasses)
        loop Per Class Bundle
            Applier->>Transformer: transform(context, workspace, ..., cls)
        end
    end
    
    Applier->>Context: buildChangeMap(inheritanceGraph)
    Context-->>Applier: Map<ClassPathNode, JvmClassInfo>
```

Sources:
- [recaf-core/src/main/java/software/coley/recaf/services/transform/TransformationApplier.java:120-170]()

## Transformation Pipeline

The transformation pipeline processes classes through multiple "passes" if `maxPasses` is set greater than 1 [[recaf-core/src/main/java/software/coley/recaf/services/transform/TransformationApplier.java:154-154]()]. This is useful for transformers that reveal new transformation opportunities (e.g., constant folding revealing dead code). For a deep dive into the pipeline architecture, see [Transformation Pipeline](#5.1).

## Deobfuscation Tools

Recaf provides specialized transformers for cleaning up obfuscated bytecode. These include:
- **Control Flow Cleanup**: Removing dead code and simplifying jumps.
- **Metadata Cleanup**: Stripping illegal signatures [[recaf-core/src/main/java/software/coley/recaf/util/visitors/IllegalSignatureRemovingVisitor.java:18-20]()] or duplicate annotations [[recaf-core/src/main/java/software/coley/recaf/util/visitors/DuplicateAnnotationRemovingVisitor.java:22-25]()].
- **String/Constant Recovery**: Constant folding and opaque predicate removal.

For details on specific tools and the deobfuscation UI, see [Deobfuscation Tools](#5.2).

## Mapping and Renaming

Renaming is a critical part of bytecode manipulation. Recaf supports:
- **Mapping Generation**: Creating new names based on strategies (e.g., using `IncludeKeywordNameFilter` to find members named after Java keywords [[recaf-core/src/main/java/software/coley/recaf/services/mapping/gen/filter/IncludeKeywordNameFilter.java:21-21]()]).
- **Mapping Application**: Updating all references in the workspace to reflect new names.

For details on generating and applying renames, see [Mapping Generation](#5.3).

## Static Analysis Engine

Complex transformations, such as opaque predicate folding, rely on a static analysis engine to simulate code execution. This engine uses:
- **ReInterpreter**: A custom interpreter for bytecode analysis [[recaf-core/src/main/java/software/coley/recaf/services/transform/JvmTransformerContext.java:21-21]()].
- **Lookups**: Interfaces for resolving field and method values during analysis (e.g., `GetStaticLookup`, `InvokeVirtualLookup`) [[recaf-core/src/main/java/software/coley/recaf/services/transform/JvmTransformerContext.java:55-57]()].

For details on the analysis engine, see [Static Analysis Engine](#5.4).

Sources:
- [recaf-core/src/main/java/software/coley/recaf/services/transform/TransformationApplier.java:44-170]()
- [recaf-core/src/main/java/software/coley/recaf/services/transform/JvmTransformerContext.java:49-155]()
- [recaf-core/src/main/java/software/coley/recaf/services/mapping/gen/filter/IncludeKeywordNameFilter.java:21-77]()
- [recaf-core/src/main/java/software/coley/recaf/util/visitors/IllegalSignatureRemovingVisitor.java:18-79]()

---

# Page: Transformation Pipeline

# Transformation Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [recaf-core/src/main/java/software/coley/recaf/services/deobfuscation/transform/generic/DeadCodeRemovingTransformer.java](recaf-core/src/main/java/software/coley/recaf/services/deobfuscation/transform/generic/DeadCodeRemovingTransformer.java)
- [recaf-core/src/main/java/software/coley/recaf/services/transform/JvmClassTransformer.java](recaf-core/src/main/java/software/coley/recaf/services/transform/JvmClassTransformer.java)
- [recaf-core/src/main/java/software/coley/recaf/services/transform/JvmTransformerContext.java](recaf-core/src/main/java/software/coley/recaf/services/transform/JvmTransformerContext.java)
- [recaf-core/src/main/java/software/coley/recaf/services/transform/TransformResult.java](recaf-core/src/main/java/software/coley/recaf/services/transform/TransformResult.java)
- [recaf-core/src/main/java/software/coley/recaf/services/transform/TransformationApplier.java](recaf-core/src/main/java/software/coley/recaf/services/transform/TransformationApplier.java)
- [recaf-core/src/main/java/software/coley/recaf/services/transform/TransformationManager.java](recaf-core/src/main/java/software/coley/recaf/services/transform/TransformationManager.java)
- [recaf-core/src/main/java/software/coley/recaf/services/workspace/WorkspaceProcessingConfig.java](recaf-core/src/main/java/software/coley/recaf/services/workspace/WorkspaceProcessingConfig.java)
- [recaf-core/src/main/java/software/coley/recaf/services/workspace/WorkspaceProcessingService.java](recaf-core/src/main/java/software/coley/recaf/services/workspace/WorkspaceProcessingService.java)
- [recaf-core/src/main/java/software/coley/recaf/services/workspace/WorkspaceProcessor.java](recaf-core/src/main/java/software/coley/recaf/services/workspace/WorkspaceProcessor.java)
- [recaf-core/src/test/java/software/coley/recaf/services/deobfuscation/CycleRemovingTest.java](recaf-core/src/test/java/software/coley/recaf/services/deobfuscation/CycleRemovingTest.java)
- [recaf-core/src/test/java/software/coley/recaf/services/transform/TransformationApplierTest.java](recaf-core/src/test/java/software/coley/recaf/services/transform/TransformationApplierTest.java)

</details>



The Transformation Pipeline is a core component of Recaf that enables systematic modification of JVM bytecode. It provides a framework for applying transformations such as deobfuscation, optimization, and structure analysis to classes in a workspace. This page explains how the pipeline works, its key components, and the flow of data during transformation.

For information about specific transformation implementations, see [Deobfuscation Tools](#5.2).

## Overview

The Transformation Pipeline manages the entire process of transforming JVM classes, from creating and ordering transformers to tracking changes and applying results. It ensures transformers run in the correct dependency order, maintains state during transformation, and provides utilities for common transforming operations.

```mermaid
flowchart TD
    subgraph "Transformation Pipeline"
        direction LR
        TA["TransformationApplier"] --> TQ["TransformerQueue"]
        TA --> JTC["JvmTransformerContext"]
        
        TQ --> T1["Transformer 1"]
        TQ --> T2["Transformer 2"]
        TQ --> TN["Transformer N"]
        
        T1 --> JTC
        T2 --> JTC
        TN --> JTC
        
        JTC --> CM["Class Manipulation"]
        JTC --> IM["Intermediate Mappings"]
        
        CM --> TR["Transform Result"]
        IM --> TR
    end
    
    TMS["TransformationManager"] --> TA
    W["Workspace"] --> TA
    IG["InheritanceGraph"] --> TA
    MA["MappingApplier"] --> TA
    
    TR --> WO["Workspace Update"]
```

Sources: [recaf-core/src/main/java/software/coley/recaf/services/transform/TransformationApplier.java:44-145](), [recaf-core/src/main/java/software/coley/recaf/services/transform/JvmTransformerContext.java:49-90](), [recaf-core/src/main/java/software/coley/recaf/services/transform/TransformationManager.java:27-58]().

## Key Components

### TransformationApplier

The `TransformationApplier` is the entry point for the pipeline. It coordinates the transformation process by building a queue of transformers based on their dependencies, creating contexts for transformers to share state, and collecting results. It supports multi-pass transformations via `setMaxPasses(int)` [recaf-core/src/main/java/software/coley/recaf/services/transform/TransformationApplier.java:88-90]() and can parallelize work across classes in a bundle [recaf-core/src/main/java/software/coley/recaf/services/transform/TransformationApplier.java:148-164]().

```mermaid
classDiagram
    class TransformationApplier {
        -TransformationManager transformationManager
        -InheritanceGraph inheritanceGraph
        -MappingApplier mappingApplier
        -Workspace workspace
        -int maxPasses
        +transformJvm(transformerClasses) JvmTransformResult
        +setMaxPasses(maxPasses) void
    }
    
    class JvmTransformResult {
        +getTransformerFailures() Map
        +getTransformedClasses() Map
        +getMappingsToApply() IntermediateMappings
        +getModifiedClassesPerTransformer() Map
        +apply() void
    }
    
    TransformationApplier ..> JvmTransformResult : returns
```

Sources: [recaf-core/src/main/java/software/coley/recaf/services/transform/TransformationApplier.java:44-150](), [recaf-core/src/main/java/software/coley/recaf/services/transform/TransformResult.java:17-63]().

### JvmTransformerContext

The `JvmTransformerContext` manages state during transformation and provides utilities for transformers. It tracks "dirty" classes via `JvmClassData` [recaf-core/src/main/java/software/coley/recaf/services/transform/JvmTransformerContext.java:52](), manages `AggregatedMappings` [recaf-core/src/main/java/software/coley/recaf/services/transform/JvmTransformerContext.java:51](), and handles the conversion of `ClassNode` back to `byte[]` during the final phase, including optional frame recomputation via `ClassWriter.COMPUTE_FRAMES` [recaf-core/src/main/java/software/coley/recaf/services/transform/JvmTransformerContext.java:113-116]().

```mermaid
classDiagram
    class JvmTransformerContext {
        -Map~String, JvmClassData~ classData
        -AggregatedMappings mappings
        -Set~String~ recomputeFrameClasses
        +buildChangeMap(inheritanceGraph) Map
        +getNode(bundle, info) ClassNode
        +setNode(bundle, info, node) void
        +setBytecode(bundle, info, bytecode) void
        +setRecomputeFrames(className) void
    }
    
    class JvmClassData {
        -JvmClassBundle bundle
        -JvmClassInfo initialClass
        -byte[] bytecode
        -ClassNode node
        -boolean dirty
        +isDirty() boolean
    }
    
    JvmTransformerContext *-- JvmClassData : tracks
```

Sources: [recaf-core/src/main/java/software/coley/recaf/services/transform/JvmTransformerContext.java:49-155]().

### JvmClassTransformer

The `JvmClassTransformer` interface defines the contract for JVM transformations. Implementations can override `setup(...)` for initialization [recaf-core/src/main/java/software/coley/recaf/services/transform/JvmClassTransformer.java:27]() and must implement `transform(...)` [recaf-core/src/main/java/software/coley/recaf/services/transform/JvmClassTransformer.java:58-60]().

| Method | Purpose |
| :--- | :--- |
| `setup(context, workspace)` | Pre-transform initialization at the workspace level. |
| `transform(context, workspace, resource, bundle, initialClassState)` | Per-class transformation logic. |
| `recommendedPredecessors()` | Suggests other transformers that should run before this one. |

Sources: [recaf-core/src/main/java/software/coley/recaf/services/transform/JvmClassTransformer.java:18-61](), [recaf-core/src/main/java/software/coley/recaf/services/deobfuscation/transform/generic/DeadCodeRemovingTransformer.java:175-180]().

## Transformation Process

The transformation process follows these steps:

### 1. Building the Transformer Queue
The `TransformationApplier` resolves the execution order of requested transformers by analyzing their dependencies. It uses a `TransformerQueue` to store this order and detects cycles to prevent infinite loops [recaf-core/src/test/java/software/coley/recaf/services/transform/TransformationApplierTest.java:93-111]().

### 2. Initialization and Setup
Before processing classes, the applier iterates through all selected transformers and calls their `setup` method [recaf-core/src/main/java/software/coley/recaf/services/transform/TransformationApplier.java:136-145]().

### 3. Execution Passes
Transformers are applied to every class in the primary resource's bundles. If `maxPasses` is greater than 1, the applier repeats the entire sequence of transformers [recaf-core/src/main/java/software/coley/recaf/services/transform/TransformationApplier.java:154-160]().

### 4. Handling Results
After all passes, `JvmTransformerContext.buildChangeMap(...)` is called to generate the final modified classes [recaf-core/src/main/java/software/coley/recaf/services/transform/JvmTransformerContext.java:106-155](). The resulting `JvmTransformResult` contains:
- **Transformed Classes**: Map of paths to new class info [recaf-core/src/main/java/software/coley/recaf/services/transform/TransformResult.java:56]().
- **Mappings**: Any renames generated during transformation [recaf-core/src/main/java/software/coley/recaf/services/transform/TransformResult.java:28]().
- **Failures**: Detailed map of exceptions per class/transformer [recaf-core/src/main/java/software/coley/recaf/services/transform/TransformResult.java:46]().

## Example: Dead Code Removal
The `DeadCodeRemovingTransformer` demonstrates a standard pipeline participant. It retrieves a `ClassNode` from the context, prunes instructions not reachable in the control flow, and updates the context if changes were made [recaf-core/src/main/java/software/coley/recaf/services/deobfuscation/transform/generic/DeadCodeRemovingTransformer.java:44-54]().

```mermaid
flowchart LR
    Start["transform()"] --> GetNode["context.getNode()"]
    GetNode --> Prune["prune(method)"]
    Prune --> Visited["visit() Control Flow"]
    Visited --> Remove["instructions.remove()"]
    Remove --> SetNode["context.setNode()"]
```

Sources: [recaf-core/src/main/java/software/coley/recaf/services/deobfuscation/transform/generic/DeadCodeRemovingTransformer.java:42-135]().

## Summary
The Transformation Pipeline provides a robust framework for systematic bytecode modification. By decoupling transformer logic from workspace management and class writing, Recaf ensures that complex deobfuscation and optimization tasks can be performed reliably across large codebases.

---

# Page: Deobfuscation Tools

# Deobfuscation Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [recaf-core/src/main/java/software/coley/recaf/services/deobfuscation/transform/generic/CycleClassRemovingTransformer.java](recaf-core/src/main/java/software/coley/recaf/services/deobfuscation/transform/generic/CycleClassRemovingTransformer.java)
- [recaf-core/src/main/java/software/coley/recaf/services/deobfuscation/transform/generic/DuplicateAnnotationRemovingTransformer.java](recaf-core/src/main/java/software/coley/recaf/services/deobfuscation/transform/generic/DuplicateAnnotationRemovingTransformer.java)
- [recaf-core/src/main/java/software/coley/recaf/services/deobfuscation/transform/generic/DuplicateCatchMergingTransformer.java](recaf-core/src/main/java/software/coley/recaf/services/deobfuscation/transform/generic/DuplicateCatchMergingTransformer.java)
- [recaf-core/src/main/java/software/coley/recaf/services/deobfuscation/transform/generic/EnumNameRestorationTransformer.java](recaf-core/src/main/java/software/coley/recaf/services/deobfuscation/transform/generic/EnumNameRestorationTransformer.java)
- [recaf-core/src/main/java/software/coley/recaf/services/deobfuscation/transform/generic/ExceptionCollectionTransformer.java](recaf-core/src/main/java/software/coley/recaf/services/deobfuscation/transform/generic/ExceptionCollectionTransformer.java)
- [recaf-core/src/main/java/software/coley/recaf/services/deobfuscation/transform/generic/GotoInliningTransformer.java](recaf-core/src/main/java/software/coley/recaf/services/deobfuscation/transform/generic/GotoInliningTransformer.java)
- [recaf-core/src/main/java/software/coley/recaf/services/deobfuscation/transform/generic/IllegalAnnotationRemovingTransformer.java](recaf-core/src/main/java/software/coley/recaf/services/deobfuscation/transform/generic/IllegalAnnotationRemovingTransformer.java)
- [recaf-core/src/main/java/software/coley/recaf/services/deobfuscation/transform/generic/IllegalSignatureRemovingTransformer.java](recaf-core/src/main/java/software/coley/recaf/services/deobfuscation/transform/generic/IllegalSignatureRemovingTransformer.java)
- [recaf-core/src/main/java/software/coley/recaf/services/deobfuscation/transform/generic/IllegalVarargsRemovingTransformer.java](recaf-core/src/main/java/software/coley/recaf/services/deobfuscation/transform/generic/IllegalVarargsRemovingTransformer.java)
- [recaf-core/src/main/java/software/coley/recaf/services/deobfuscation/transform/generic/KotlinMetadataCollectionTransformer.java](recaf-core/src/main/java/software/coley/recaf/services/deobfuscation/transform/generic/KotlinMetadataCollectionTransformer.java)
- [recaf-core/src/main/java/software/coley/recaf/services/deobfuscation/transform/generic/KotlinNameRestorationTransformer.java](recaf-core/src/main/java/software/coley/recaf/services/deobfuscation/transform/generic/KotlinNameRestorationTransformer.java)
- [recaf-core/src/main/java/software/coley/recaf/services/deobfuscation/transform/generic/LongAnnotationRemovingTransformer.java](recaf-core/src/main/java/software/coley/recaf/services/deobfuscation/transform/generic/LongAnnotationRemovingTransformer.java)
- [recaf-core/src/main/java/software/coley/recaf/services/deobfuscation/transform/generic/LongExceptionRemovingTransformer.java](recaf-core/src/main/java/software/coley/recaf/services/deobfuscation/transform/generic/LongExceptionRemovingTransformer.java)
- [recaf-core/src/main/java/software/coley/recaf/services/deobfuscation/transform/generic/OpaqueConstantFoldingTransformer.java](recaf-core/src/main/java/software/coley/recaf/services/deobfuscation/transform/generic/OpaqueConstantFoldingTransformer.java)
- [recaf-core/src/main/java/software/coley/recaf/services/deobfuscation/transform/generic/OpaquePredicateFoldingTransformer.java](recaf-core/src/main/java/software/coley/recaf/services/deobfuscation/transform/generic/OpaquePredicateFoldingTransformer.java)
- [recaf-core/src/main/java/software/coley/recaf/services/deobfuscation/transform/generic/RedundantTryCatchRemovingTransformer.java](recaf-core/src/main/java/software/coley/recaf/services/deobfuscation/transform/generic/RedundantTryCatchRemovingTransformer.java)
- [recaf-core/src/main/java/software/coley/recaf/services/deobfuscation/transform/generic/SourceNameRestorationTransformer.java](recaf-core/src/main/java/software/coley/recaf/services/deobfuscation/transform/generic/SourceNameRestorationTransformer.java)
- [recaf-core/src/main/java/software/coley/recaf/services/deobfuscation/transform/generic/StaticValueCollectionTransformer.java](recaf-core/src/main/java/software/coley/recaf/services/deobfuscation/transform/generic/StaticValueCollectionTransformer.java)
- [recaf-core/src/main/java/software/coley/recaf/services/deobfuscation/transform/generic/StaticValueInliningTransformer.java](recaf-core/src/main/java/software/coley/recaf/services/deobfuscation/transform/generic/StaticValueInliningTransformer.java)
- [recaf-core/src/main/java/software/coley/recaf/services/deobfuscation/transform/generic/VariableFoldingTransformer.java](recaf-core/src/main/java/software/coley/recaf/services/deobfuscation/transform/generic/VariableFoldingTransformer.java)
- [recaf-core/src/main/java/software/coley/recaf/services/deobfuscation/transform/specific/DashOpaqueSeedFoldingTransformer.java](recaf-core/src/main/java/software/coley/recaf/services/deobfuscation/transform/specific/DashOpaqueSeedFoldingTransformer.java)
- [recaf-core/src/main/java/software/coley/recaf/services/mapping/IntermediateMappings.java](recaf-core/src/main/java/software/coley/recaf/services/mapping/IntermediateMappings.java)
- [recaf-core/src/main/java/software/coley/recaf/services/mapping/aggregate/AggregatedMappings.java](recaf-core/src/main/java/software/coley/recaf/services/mapping/aggregate/AggregatedMappings.java)
- [recaf-core/src/main/java/software/coley/recaf/util/AsmInsnUtil.java](recaf-core/src/main/java/software/coley/recaf/util/AsmInsnUtil.java)
- [recaf-core/src/main/java/software/coley/recaf/util/Types.java](recaf-core/src/main/java/software/coley/recaf/util/Types.java)
- [recaf-core/src/main/java/software/coley/recaf/util/analysis/value/DoubleValue.java](recaf-core/src/main/java/software/coley/recaf/util/analysis/value/DoubleValue.java)
- [recaf-core/src/main/java/software/coley/recaf/util/analysis/value/FloatValue.java](recaf-core/src/main/java/software/coley/recaf/util/analysis/value/FloatValue.java)
- [recaf-core/src/main/java/software/coley/recaf/util/analysis/value/IntValue.java](recaf-core/src/main/java/software/coley/recaf/util/analysis/value/IntValue.java)
- [recaf-core/src/main/java/software/coley/recaf/util/analysis/value/LongValue.java](recaf-core/src/main/java/software/coley/recaf/util/analysis/value/LongValue.java)
- [recaf-core/src/main/java/software/coley/recaf/util/analysis/value/ObjectValue.java](recaf-core/src/main/java/software/coley/recaf/util/analysis/value/ObjectValue.java)
- [recaf-core/src/main/java/software/coley/recaf/util/analysis/value/impl/ObjectValueBoxImpl.java](recaf-core/src/main/java/software/coley/recaf/util/analysis/value/impl/ObjectValueBoxImpl.java)
- [recaf-core/src/main/java/software/coley/recaf/util/kotlin/KotlinMetadata.java](recaf-core/src/main/java/software/coley/recaf/util/kotlin/KotlinMetadata.java)
- [recaf-core/src/main/java/software/coley/recaf/util/visitors/KotlinMetadataVisitor.java](recaf-core/src/main/java/software/coley/recaf/util/visitors/KotlinMetadataVisitor.java)
- [recaf-core/src/main/java/software/coley/recaf/util/visitors/SkippingClassVisitor.java](recaf-core/src/main/java/software/coley/recaf/util/visitors/SkippingClassVisitor.java)
- [recaf-core/src/test/java/software/coley/recaf/services/deobfuscation/BaseDeobfuscationTest.java](recaf-core/src/test/java/software/coley/recaf/services/deobfuscation/BaseDeobfuscationTest.java)
- [recaf-core/src/test/java/software/coley/recaf/services/deobfuscation/FoldingDeobfuscationTest.java](recaf-core/src/test/java/software/coley/recaf/services/deobfuscation/FoldingDeobfuscationTest.java)
- [recaf-core/src/test/java/software/coley/recaf/services/deobfuscation/RegressionDeobfuscationTest.java](recaf-core/src/test/java/software/coley/recaf/services/deobfuscation/RegressionDeobfuscationTest.java)
- [recaf-core/src/test/java/software/coley/recaf/services/deobfuscation/TryCatchDeobfuscationTest.java](recaf-core/src/test/java/software/coley/recaf/services/deobfuscation/TryCatchDeobfuscationTest.java)
- [recaf-ui/src/main/java/software/coley/recaf/ui/control/BoundIntSpinner.java](recaf-ui/src/main/java/software/coley/recaf/ui/control/BoundIntSpinner.java)
- [recaf-ui/src/main/java/software/coley/recaf/ui/menubar/AnalysisMenu.java](recaf-ui/src/main/java/software/coley/recaf/ui/menubar/AnalysisMenu.java)
- [recaf-ui/src/main/java/software/coley/recaf/ui/window/DeobfuscationWindow.java](recaf-ui/src/main/java/software/coley/recaf/ui/window/DeobfuscationWindow.java)

</details>



This page documents the deobfuscation tools available in Recaf for transforming and cleaning up obfuscated bytecode. Deobfuscation tools help make bytecode more readable and analyzable by reversing common obfuscation techniques such as opaque predicates, redundant control flow, and obfuscated constant values. These tools are implemented as bytecode transformers that operate on Java class files.

The deobfuscation tools are part of the broader transformation pipeline described in [Transformation Pipeline](5.1).

## Overview of Deobfuscation Transformers

The deobfuscation tools in Recaf are implemented as a set of transformers that implement the `JvmClassTransformer` interface [recaf-core/src/main/java/software/coley/recaf/services/transform/JvmClassTransformer.java:23-23](). Each transformer specializes in countering a specific obfuscation technique.

```mermaid
graph TD
    JCT["JvmClassTransformer<br>Interface"]
    
    CFT["Control Flow<br>Transformers"]
    CHT["Constant Handling<br>Transformers"]
    CCT["Code Cleaning<br>Transformers"]
    EHT["Exception Handling<br>Transformers"]
    
    GI["GotoInliningTransformer"]
    OPF["OpaquePredicateFoldingTransformer"]
    OCF["OpaqueConstantFoldingTransformer"]
    VF["VariableFoldingTransformer"]
    SVC["StaticValueCollectionTransformer"]
    SVI["StaticValueInliningTransformer"]
    DCR["DeadCodeRemovingTransformer"]
    RTCR["RedundantTryCatchRemovingTransformer"]
    DCM["DuplicateCatchMergingTransformer"]
    ENR["EnumNameRestorationTransformer"]
    ISR["IllegalSignatureRemovingTransformer"]
    IAR["IllegalAnnotationRemovingTransformer"]
    IVR["IllegalVarargsRemovingTransformer"]
    
    JCT --> CFT
    JCT --> CHT
    JCT --> CCT
    JCT --> EHT
    
    CFT --> GI
    CFT --> OPF
    
    CHT --> OCF
    CHT --> VF
    CHT --> SVC
    CHT --> SVI
    
    CCT --> DCR
    CCT --> ENR
    CCT --> ISR
    CCT --> IAR
    CCT --> IVR
    
    EHT --> RTCR
    EHT --> DCM
```

Sources: [recaf-core/src/main/java/software/coley/recaf/services/deobfuscation/transform/generic/GotoInliningTransformer.java:42-42](), [recaf-core/src/main/java/software/coley/recaf/services/deobfuscation/transform/generic/OpaquePredicateFoldingTransformer.java:46-46](), [recaf-core/src/main/java/software/coley/recaf/services/deobfuscation/transform/generic/OpaqueConstantFoldingTransformer.java:62-62](), [recaf-core/src/main/java/software/coley/recaf/services/deobfuscation/transform/generic/VariableFoldingTransformer.java:53-53](), [recaf-core/src/main/java/software/coley/recaf/services/deobfuscation/transform/generic/DeadCodeRemovingTransformer.java:55-55]()

## Control Flow Transformers

Control flow transformers focus on simplifying the flow of execution in bytecode by removing unnecessary jumps and branches.

### GotoInlining Transformer

The `GotoInliningTransformer` inlines redundant `GOTO` instructions to simplify control flow [recaf-core/src/main/java/software/coley/recaf/services/deobfuscation/transform/generic/GotoInliningTransformer.java:37-41](). This addresses a common obfuscation technique where extra jumps are inserted to fragment code blocks.

Key features:
- Detects `GOTO` instructions that jump to the immediate next instruction [recaf-core/src/main/java/software/coley/recaf/services/deobfuscation/transform/generic/GotoInliningTransformer.java:160-168]().
- Records label visit counts to determine if a block can be safely moved or inlined [recaf-core/src/main/java/software/coley/recaf/services/deobfuscation/transform/generic/GotoInliningTransformer.java:84-147]().
- Integrates with `DeadCodeRemovingTransformer` to prune unreachable segments after inlining [recaf-core/src/main/java/software/coley/recaf/services/deobfuscation/transform/generic/GotoInliningTransformer.java:81-81]().

Sources: [recaf-core/src/main/java/software/coley/recaf/services/deobfuscation/transform/generic/GotoInliningTransformer.java:37-170]()

### Opaque Predicate Folding Transformer

The `OpaquePredicateFoldingTransformer` identifies and simplifies predicates that always evaluate to the same result (true or false), rendering conditional branching unnecessary [recaf-core/src/main/java/software/coley/recaf/services/deobfuscation/transform/generic/OpaquePredicateFoldingTransformer.java:41-44]().

Key features:
- Uses `ReFrame` and `ReValue` to determine if stack values are known constants [recaf-core/src/main/java/software/coley/recaf/services/deobfuscation/transform/generic/OpaquePredicateFoldingTransformer.java:117-124]().
- Replaces conditional branches (`IFEQ`, `IFNE`, etc.) with `GOTO` or `NOP` when the outcome is deterministic [recaf-core/src/main/java/software/coley/recaf/services/deobfuscation/transform/generic/OpaquePredicateFoldingTransformer.java:136-157]().
- Flattens switch instructions (`TableSwitchInsnNode`, `LookupSwitchInsnNode`) that have all labels pointing to the same destination [recaf-core/src/main/java/software/coley/recaf/services/deobfuscation/transform/generic/OpaquePredicateFoldingTransformer.java:79-95]().

Sources: [recaf-core/src/main/java/software/coley/recaf/services/deobfuscation/transform/generic/OpaquePredicateFoldingTransformer.java:46-157]()

## Constant and Variable Handling

### Opaque Constant Folding Transformer

The `OpaqueConstantFoldingTransformer` folds sequences of computed values into constants [recaf-core/src/main/java/software/coley/recaf/services/deobfuscation/transform/generic/OpaqueConstantFoldingTransformer.java:57-62](). It operates in two passes:
1. **Pass 1: Stack Manipulation**: Inlines stack operations like `DUP`, `SWAP`, and `DUP_X` by simplifying the stack state [recaf-core/src/main/java/software/coley/recaf/services/deobfuscation/transform/generic/OpaqueConstantFoldingTransformer.java:92-93]().
2. **Pass 2: Sequence Folding**: Iteratively finds operations on known stack values and replaces them with a single constant instruction [recaf-core/src/main/java/software/coley/recaf/services/deobfuscation/transform/generic/OpaqueConstantFoldingTransformer.java:95-97]().

Sources: [recaf-core/src/main/java/software/coley/recaf/services/deobfuscation/transform/generic/OpaqueConstantFoldingTransformer.java:85-117]()

### Variable Folding Transformer

The `VariableFoldingTransformer` reduces redundancy by folding variable uses [recaf-core/src/main/java/software/coley/recaf/services/deobfuscation/transform/generic/VariableFoldingTransformer.java:46-51]().
- **Dead Store Removal**: Removes `ISTORE`, `ASTORE`, and `IINC` instructions if the variable is not live after the instruction [recaf-core/src/main/java/software/coley/recaf/services/deobfuscation/transform/generic/VariableFoldingTransformer.java:132-145]().
- **Constant Propagation**: Replaces variable loads (`ILOAD`, etc.) with constant instructions if the variable's value is known from the current frame [recaf-core/src/main/java/software/coley/recaf/services/deobfuscation/transform/generic/VariableFoldingTransformer.java:106-115]().
- **Redundant Copy Folding**: Identifies variables that are just copies of other variables and merges their usage [recaf-core/src/main/java/software/coley/recaf/services/deobfuscation/transform/generic/VariableFoldingTransformer.java:150-181]().

Sources: [recaf-core/src/main/java/software/coley/recaf/services/deobfuscation/transform/generic/VariableFoldingTransformer.java:97-181]()

## Exception Handling Transformers

### Redundant Try-Catch Removing Transformer

The `RedundantTryCatchRemovingTransformer` removes try-catch blocks that are logically impossible to trigger or provide no functional value [recaf-core/src/main/java/software/coley/recaf/services/deobfuscation/transform/generic/RedundantTryCatchRemovingTransformer.java:57-62]().

Key logic stages:
1. **Range Merging**: Merges continuous try-catch ranges with the same handler [recaf-core/src/main/java/software/coley/recaf/services/deobfuscation/transform/generic/RedundantTryCatchRemovingTransformer.java:151-151]().
2. **Shadow Removal**: Removes ranges that are completely shadowed by an earlier handler [recaf-core/src/main/java/software/coley/recaf/services/deobfuscation/transform/generic/RedundantTryCatchRemovingTransformer.java:153-153]().
3. **Impossibility Analysis**: Uses `ExceptionCollectionTransformer` to check if instructions within a range can actually throw the caught exception type [recaf-core/src/main/java/software/coley/recaf/services/deobfuscation/transform/generic/RedundantTryCatchRemovingTransformer.java:157-157]().

Sources: [recaf-core/src/main/java/software/coley/recaf/services/deobfuscation/transform/generic/RedundantTryCatchRemovingTransformer.java:142-169]()

## DeobfuscationWindow UI

The `DeobfuscationWindow` provides a user interface for selecting and applying these transformers.

```mermaid
graph LR
    DW["DeobfuscationWindow"]
    TO["transformerOrder<br>ObservableList"]
    TA["TransformationApplier"]
    
    DW --> TO
    TO --> |"Selected Transformers"| TA
    TA --> |"Apply to Workspace"| Workspace
```

Key UI Components:
- **Transformer List**: A `ListView` allowing users to reorder and enable/disable specific deobfuscation passes [recaf-ui/src/main/java/software/coley/recaf/ui/window/DeobfuscationWindow.java:130-131]().
- **Preview Editor**: Uses the `Editor` component to show deobfuscated code before committing changes [recaf-ui/src/main/java/software/coley/recaf/ui/window/DeobfuscationWindow.java:95-95]().
- **Progress Tracking**: Includes a `ProgressBar` for long-running batch deobfuscation tasks [recaf-ui/src/main/java/software/coley/recaf/ui/window/DeobfuscationWindow.java:27-27]().

Sources: [recaf-ui/src/main/java/software/coley/recaf/ui/window/DeobfuscationWindow.java:124-131]()

## ASM Instruction Utilities

The `AsmInsnUtil` class provides the foundational logic for instruction analysis used by all deobfuscation tools.

| Function | Purpose |
| :--- | :--- |
| `isVarStore(int)` | Checks if an opcode is a variable store [recaf-core/src/main/java/software/coley/recaf/util/AsmInsnUtil.java:150-152]() |
| `isVarLoad(int)` | Checks if an opcode is a variable load [recaf-core/src/main/java/software/coley/recaf/util/AsmInsnUtil.java:160-162]() |
| `opcodeToTag(int)` | Converts an opcode to an invokedynamic handle tag [recaf-core/src/main/java/software/coley/recaf/util/AsmInsnUtil.java:75-87]() |
| `createVarLoad(int, Type)` | Generates the correct load instruction for a given type [recaf-core/src/main/java/software/coley/recaf/util/AsmInsnUtil.java:173-175]() |

Sources: [recaf-core/src/main/java/software/coley/recaf/util/AsmInsnUtil.java:46-230]()

---

# Page: Mapping Generation

# Mapping Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [recaf-core/src/main/java/software/coley/recaf/services/mapping/BasicMappingsRemapper.java](recaf-core/src/main/java/software/coley/recaf/services/mapping/BasicMappingsRemapper.java)
- [recaf-core/src/main/java/software/coley/recaf/services/mapping/MappingApplicationListener.java](recaf-core/src/main/java/software/coley/recaf/services/mapping/MappingApplicationListener.java)
- [recaf-core/src/main/java/software/coley/recaf/services/mapping/MappingApplier.java](recaf-core/src/main/java/software/coley/recaf/services/mapping/MappingApplier.java)
- [recaf-core/src/main/java/software/coley/recaf/services/mapping/MappingApplierService.java](recaf-core/src/main/java/software/coley/recaf/services/mapping/MappingApplierService.java)
- [recaf-core/src/main/java/software/coley/recaf/services/mapping/MappingResults.java](recaf-core/src/main/java/software/coley/recaf/services/mapping/MappingResults.java)
- [recaf-core/src/main/java/software/coley/recaf/services/mapping/Mappings.java](recaf-core/src/main/java/software/coley/recaf/services/mapping/Mappings.java)
- [recaf-core/src/main/java/software/coley/recaf/services/mapping/MappingsAdapter.java](recaf-core/src/main/java/software/coley/recaf/services/mapping/MappingsAdapter.java)
- [recaf-core/src/main/java/software/coley/recaf/services/mapping/WorkspaceBackedRemapper.java](recaf-core/src/main/java/software/coley/recaf/services/mapping/WorkspaceBackedRemapper.java)
- [recaf-core/src/main/java/software/coley/recaf/services/mapping/aggregate/AggregateMappingManager.java](recaf-core/src/main/java/software/coley/recaf/services/mapping/aggregate/AggregateMappingManager.java)
- [recaf-core/src/main/java/software/coley/recaf/services/mapping/data/AbstractMappingKey.java](recaf-core/src/main/java/software/coley/recaf/services/mapping/data/AbstractMappingKey.java)
- [recaf-core/src/main/java/software/coley/recaf/services/mapping/data/MappingKey.java](recaf-core/src/main/java/software/coley/recaf/services/mapping/data/MappingKey.java)
- [recaf-core/src/main/java/software/coley/recaf/services/mapping/format/EnigmaMappings.java](recaf-core/src/main/java/software/coley/recaf/services/mapping/format/EnigmaMappings.java)
- [recaf-core/src/main/java/software/coley/recaf/services/mapping/format/InvalidMappingException.java](recaf-core/src/main/java/software/coley/recaf/services/mapping/format/InvalidMappingException.java)
- [recaf-core/src/main/java/software/coley/recaf/services/mapping/format/JadxMappings.java](recaf-core/src/main/java/software/coley/recaf/services/mapping/format/JadxMappings.java)
- [recaf-core/src/main/java/software/coley/recaf/services/mapping/format/MappingFileFormat.java](recaf-core/src/main/java/software/coley/recaf/services/mapping/format/MappingFileFormat.java)
- [recaf-core/src/main/java/software/coley/recaf/services/mapping/format/MappingTreeReader.java](recaf-core/src/main/java/software/coley/recaf/services/mapping/format/MappingTreeReader.java)
- [recaf-core/src/main/java/software/coley/recaf/services/mapping/format/ProguardMappings.java](recaf-core/src/main/java/software/coley/recaf/services/mapping/format/ProguardMappings.java)
- [recaf-core/src/main/java/software/coley/recaf/services/mapping/format/SimpleMappings.java](recaf-core/src/main/java/software/coley/recaf/services/mapping/format/SimpleMappings.java)
- [recaf-core/src/main/java/software/coley/recaf/services/mapping/format/SrgMappings.java](recaf-core/src/main/java/software/coley/recaf/services/mapping/format/SrgMappings.java)
- [recaf-core/src/main/java/software/coley/recaf/services/mapping/format/TinyV1Mappings.java](recaf-core/src/main/java/software/coley/recaf/services/mapping/format/TinyV1Mappings.java)
- [recaf-core/src/main/java/software/coley/recaf/services/mapping/format/TinyV2Mappings.java](recaf-core/src/main/java/software/coley/recaf/services/mapping/format/TinyV2Mappings.java)
- [recaf-core/src/main/java/software/coley/recaf/services/search/match/StringPredicateProvider.java](recaf-core/src/main/java/software/coley/recaf/services/search/match/StringPredicateProvider.java)
- [recaf-core/src/main/java/software/coley/recaf/services/text/TextFormatConfig.java](recaf-core/src/main/java/software/coley/recaf/services/text/TextFormatConfig.java)
- [recaf-core/src/main/java/software/coley/recaf/services/workspace/BasicWorkspaceManager.java](recaf-core/src/main/java/software/coley/recaf/services/workspace/BasicWorkspaceManager.java)
- [recaf-core/src/main/java/software/coley/recaf/util/AccessFlag.java](recaf-core/src/main/java/software/coley/recaf/util/AccessFlag.java)
- [recaf-core/src/main/java/software/coley/recaf/util/EscapeUtil.java](recaf-core/src/main/java/software/coley/recaf/util/EscapeUtil.java)
- [recaf-core/src/main/java/software/coley/recaf/util/NumberUtil.java](recaf-core/src/main/java/software/coley/recaf/util/NumberUtil.java)
- [recaf-core/src/main/java/software/coley/recaf/util/visitors/IllegalVarargsRemovingVisitor.java](recaf-core/src/main/java/software/coley/recaf/util/visitors/IllegalVarargsRemovingVisitor.java)
- [recaf-core/src/main/java/software/coley/recaf/workspace/model/BasicWorkspace.java](recaf-core/src/main/java/software/coley/recaf/workspace/model/BasicWorkspace.java)
- [recaf-core/src/test/java/software/coley/recaf/services/mapping/MappingApplierTest.java](recaf-core/src/test/java/software/coley/recaf/services/mapping/MappingApplierTest.java)
- [recaf-core/src/test/java/software/coley/recaf/services/mapping/aggregate/AggregateMappingManagerTest.java](recaf-core/src/test/java/software/coley/recaf/services/mapping/aggregate/AggregateMappingManagerTest.java)
- [recaf-core/src/test/java/software/coley/recaf/services/mapping/format/MappingImplementationTest.java](recaf-core/src/test/java/software/coley/recaf/services/mapping/format/MappingImplementationTest.java)
- [recaf-core/src/test/java/software/coley/recaf/services/mapping/format/MappingIntermediateTest.java](recaf-core/src/test/java/software/coley/recaf/services/mapping/format/MappingIntermediateTest.java)
- [recaf-core/src/test/java/software/coley/recaf/util/AccessFlagTest.java](recaf-core/src/test/java/software/coley/recaf/util/AccessFlagTest.java)
- [recaf-core/src/test/java/software/coley/recaf/util/EscapeUtilTest.java](recaf-core/src/test/java/software/coley/recaf/util/EscapeUtilTest.java)
- [recaf-core/src/test/java/software/coley/recaf/util/NumberUtilTest.java](recaf-core/src/test/java/software/coley/recaf/util/NumberUtilTest.java)
- [recaf-core/src/testFixtures/java/software/coley/recaf/test/dummy/DiamondA.java](recaf-core/src/testFixtures/java/software/coley/recaf/test/dummy/DiamondA.java)
- [recaf-core/src/testFixtures/java/software/coley/recaf/test/dummy/DiamondB.java](recaf-core/src/testFixtures/java/software/coley/recaf/test/dummy/DiamondB.java)
- [recaf-core/src/testFixtures/java/software/coley/recaf/test/dummy/DiamondC.java](recaf-core/src/testFixtures/java/software/coley/recaf/test/dummy/DiamondC.java)
- [recaf-ui/src/main/java/software/coley/recaf/services/info/summary/builtin/AntiDecompilationSummarizer.java](recaf-ui/src/main/java/software/coley/recaf/services/info/summary/builtin/AntiDecompilationSummarizer.java)
- [recaf-ui/src/main/java/software/coley/recaf/ui/control/BoundBiDiComboBox.java](recaf-ui/src/main/java/software/coley/recaf/ui/control/BoundBiDiComboBox.java)
- [recaf-ui/src/main/java/software/coley/recaf/ui/control/BoundComboBox.java](recaf-ui/src/main/java/software/coley/recaf/ui/control/BoundComboBox.java)
- [recaf-ui/src/main/java/software/coley/recaf/ui/pane/MappingGeneratorPane.java](recaf-ui/src/main/java/software/coley/recaf/ui/pane/MappingGeneratorPane.java)
- [recaf-ui/src/main/java/software/coley/recaf/ui/pane/editing/assembler/ValueTableCell.java](recaf-ui/src/main/java/software/coley/recaf/ui/pane/editing/assembler/ValueTableCell.java)
- [recaf-ui/src/main/java/software/coley/recaf/util/TextDisplayUtil.java](recaf-ui/src/main/java/software/coley/recaf/util/TextDisplayUtil.java)
- [recaf-ui/src/main/java/software/coley/recaf/workspace/PathLoadingManager.java](recaf-ui/src/main/java/software/coley/recaf/workspace/PathLoadingManager.java)

</details>



## Purpose and Scope

The Mapping Generation system in Recaf provides tools to generate name mappings for obfuscated code elements. These mappings can be used to rename classes, methods, fields, and variables with more meaningful identifiers, making obfuscated code easier to understand and analyze. This system is particularly useful for reverse engineering applications where original code names have been obfuscated or intentionally made unintelligible.

For related functionality on applying existing mappings, see [Transformation Pipeline](#5.1). For information on specific deobfuscation techniques, see [Deobfuscation Tools](#5.2).

## Components of the Mapping Generation System

The system is built around a modular architecture involving filters, name generators, and appliers.

```mermaid
graph TD
    User --> MappingGeneratorPane["MappingGeneratorPane"]
    MappingGeneratorPane --> FilterConfiguration["Filter Configuration"]
    MappingGeneratorPane --> NameGeneratorSelection["Name Generator Selection"]
    MappingGeneratorPane --> MappingGeneration["Mapping Generation"]
    MappingGeneratorPane --> MappingPreview["Mapping Preview"]
    MappingGeneratorPane --> MappingApplication["Mapping Application"]
    
    FilterConfiguration --> FilterChain["Filter Chain"]
    FilterChain --> NameGeneratorFilter["NameGeneratorFilter"]
    
    NameGeneratorFilter --> ExcludeFilters["Exclude Filters"]
    NameGeneratorFilter --> IncludeFilters["Include Filters"]
    
    ExcludeFilters --> ExcludeNameFilter["ExcludeNameFilter"]
    ExcludeFilters --> ExcludeClassesFilter["ExcludeClassesFilter"]
    ExcludeFilters --> ExcludeModifiersNameFilter["ExcludeModifiersNameFilter"]
    ExcludeFilters --> ExcludeExistingMappedFilter["ExcludeExistingMappedFilter"]
    
    IncludeFilters --> IncludeNameFilter["IncludeNameFilter"]
    IncludeFilters --> IncludeClassesFilter["IncludeClassesFilter"]
    IncludeFilters --> IncludeLongNameFilter["IncludeLongNameFilter"]
    IncludeFilters --> IncludeWhitespaceNameFilter["IncludeWhitespaceNameFilter"]
    IncludeFilters --> IncludeNonAsciiNameFilter["IncludeNonAsciiNameFilter"]
    IncludeFilters --> IncludeKeywordNameFilter["IncludeKeywordNameFilter"]
    
    NameGeneratorSelection --> NameGeneratorProviders["NameGeneratorProviders"]
    NameGeneratorProviders --> IncrementingNameGeneratorProvider["IncrementingNameGeneratorProvider"]
    NameGeneratorProviders --> DeconflictingNameGenerator["DeconflictingNameGenerator"]
    
    MappingGeneration --> IntermediateMappings["IntermediateMappings"]
    MappingPreview --> EnigmaMappings["EnigmaMappings format"]
    
    MappingApplication --> MappingApplier["MappingApplier"]
    MappingApplier --> MappingResults["MappingResults"]
    MappingResults --> WorkspaceUpdate["Workspace Update"]
```

Sources:
- [recaf-ui/src/main/java/software/coley/recaf/ui/pane/MappingGeneratorPane.java:62-82]()
- [recaf-ui/src/main/java/software/coley/recaf/ui/pane/MappingGeneratorPane.java:122-143]()

### User Interface Components

The primary UI component is the `MappingGeneratorPane`, which orchestrates the generation process. It allows users to define a chain of `NameGeneratorFilter` implementations and select a `NameGeneratorProvider`.

1. **Filter Configuration**: Users add filters to a `ListView` in the pane. Filters are linked such that an element must pass the entire chain to be renamed.
2. **Name Generator Selection**: Choosing between strategies like `IncrementingNameGeneratorProvider`.
3. **Mapping Preview**: Uses an `Editor` component with `EnigmaMappings` syntax highlighting to show generated mappings before application.
4. **Mapping Application**: Uses `MappingApplierService` to commit changes to the `Workspace`.

Sources:
- [recaf-ui/src/main/java/software/coley/recaf/ui/pane/MappingGeneratorPane.java:122-145]()
- [recaf-ui/src/main/java/software/coley/recaf/ui/pane/MappingGeneratorPane.java:276-318]()
- [recaf-ui/src/main/java/software/coley/recaf/ui/pane/MappingGeneratorPane.java:355-432]()

### Filter Types

Filters determine which code entities (classes, fields, methods) are eligible for renaming.

#### Exclude Filters
| Filter | Class | Purpose |
|--------|-------|---------|
| Exclude Name | `ExcludeNameFilter` | Excludes elements matching a string predicate. |
| Exclude Classes | `ExcludeClassesFilter` | Excludes all members of specific classes. |
| Exclude Modifiers | `ExcludeModifiersNameFilter` | Excludes based on `AccessFlag` (e.g., public). |
| Exclude Existing | `ExcludeExistingMappedFilter` | Skips items already present in the current `AggregatedMappings`. |

#### Include Filters
| Filter | Class | Purpose |
|--------|-------|---------|
| Include Name | `IncludeNameFilter` | Includes elements matching a string predicate. |
| Include Classes | `IncludeClassesFilter` | Includes all members of specific classes. |
| Include Long Name | `IncludeLongNameFilter` | Targets names exceeding a specific character length. |
| Include Whitespace | `IncludeWhitespaceNameFilter` | Targets names containing spaces or tabs. |
| Include Non-ASCII | `IncludeNonAsciiNameFilter` | Targets names with Unicode/non-standard characters. |
| Include Keywords | `IncludeKeywordNameFilter` | Targets names that are reserved Java keywords. |

Sources:
- [recaf-ui/src/main/java/software/coley/recaf/ui/pane/MappingGeneratorPane.java:62-74]()
- [recaf-ui/src/main/java/software/coley/recaf/ui/pane/MappingGeneratorPane.java:482-829]()

## Mapping Generation Process

The generation process follows a strict sequence from entity selection to final workspace modification.

```mermaid
sequenceDiagram
    participant U as User
    participant MG P as MappingGeneratorPane
    participant MG as MappingGenerator
    participant NG as NameGenerator
    participant MA as MappingApplier
    participant W as Workspace

    U->>MG P: Configure Filters & Generator
    U->>MG P: Click Generate
    MG P->>MG: generate(workspace, resource, inheritanceGraph, generator, filter)
    MG->>NG: mapClass / mapMethod / mapField
    NG-->>MG: New Name
    MG-->>MG P: IntermediateMappings
    MG P->>U: Display Preview (Enigma Format)
    U->>MG P: Click Apply
    MG P->>MA: applyToPrimaryResource(mappings)
    MA->>W: Update Class Bundles
    MA-->>MG P: MappingResults
```

Sources:
- [recaf-ui/src/main/java/software/coley/recaf/ui/pane/MappingGeneratorPane.java:224-255]()
- [recaf-core/src/main/java/software/coley/recaf/services/mapping/MappingApplier.java:154-180]()

### Intermediate Mappings and Formats

Recaf uses `IntermediateMappings` as an internal representation. This can be exported to or imported from various industry-standard formats via `MappingFileFormat`.

| Format | Implementation | Characteristics |
|--------|----------------|-----------------|
| **Enigma** | `EnigmaMappings` | Supports nested class indentation and parameter mapping. |
| **Tiny (V1/V2)** | `TinyV1Mappings`, `TinyV2Mappings` | Used by Fabric/Quilt; supports multiple namespaces. |
| **Srg / X-Srg** | `SrgMappings` | Standard MCP format for Minecraft modding. |
| **Proguard** | `ProguardMappings` | Reverse-engineered from obfuscation logs. |
| **Jadx** | `JadxMappings` | Compatibility with Jadx project files. |

Sources:
- [recaf-core/src/main/java/software/coley/recaf/services/mapping/format/EnigmaMappings.java:31-49]()
- [recaf-core/src/test/java/software/coley/recaf/services/mapping/format/MappingImplementationTest.java:14-119]()
- [recaf-core/src/main/java/software/coley/recaf/services/mapping/format/MappingFileFormat.java:37-78]()

## Mapping Application

The `MappingApplier` is responsible for transforming the bytecode based on the generated `Mappings`.

1. **Remapping**: It uses `BasicMappingsRemapper` (an ASM `Remapper` subclass) to visit classes and update descriptors, signatures, and names.
2. **Aggregation**: If a workspace is active, `AggregateMappingManager` tracks the application to ensure subsequent generation steps can "see" what has already been renamed via `ExcludeExistingMappedFilter`.
3. **Results**: The process returns `MappingResults`, which contain a map of pre-mapping to post-mapping `ClassPathNode` objects.

```mermaid
graph LR
    subgraph "Mapping Application Logic"
        MA["MappingApplier"] --> BMR["BasicMappingsRemapper"]
        BMR --> ASM["ASM ClassReader/Writer"]
    end
    
    subgraph "Workspace Entities"
        ASM --> JCI["JvmClassInfo"]
        ASM --> ACI["AndroidClassInfo"]
    end
    
    MA --> AMM["AggregateMappingManager"]
    AMM --> AM["AggregatedMappings"]
    
    MA --> MR["MappingResults"]
    MR --> CB["ClassBundle"]
```

Sources:
- [recaf-core/src/main/java/software/coley/recaf/services/mapping/MappingApplier.java:43-70]()
- [recaf-core/src/main/java/software/coley/recaf/services/mapping/BasicMappingsRemapper.java:13-25]()
- [recaf-core/src/main/java/software/coley/recaf/services/mapping/aggregate/AggregateMappingManager.java:30-59]()
- [recaf-core/src/main/java/software/coley/recaf/services/mapping/MappingResults.java:109-162]()

## Integration with Anti-Decompilation Tools

The `AntiDecompilationSummarizer` automatically detects classes with "illegal" names (whitespace, non-ASCII, keywords) and suggests opening the `MappingGeneratorPane` pre-populated with relevant filters.

When the user clicks the "Illegal Names" patch button:
1. It instantiates a `MappingGeneratorWindow`.
2. It adds `IncludeNonAsciiNames`, `IncludeKeywordNames`, `IncludeWhitespaceNames`, and `IncludeLongName` filters.
3. It triggers an immediate `generate()` call to show the user the proposed cleanup.

Sources:
- [recaf-ui/src/main/java/software/coley/recaf/services/info/summary/builtin/AntiDecompilationSummarizer.java:62-66]()
- [recaf-ui/src/main/java/software/coley/recaf/services/info/summary/builtin/AntiDecompilationSummarizer.java:112-131]()

---

# Page: Static Analysis Engine

# Static Analysis Engine

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [recaf-core/src/main/java/software/coley/recaf/services/deobfuscation/transform/generic/CallResultInliningTransformer.java](recaf-core/src/main/java/software/coley/recaf/services/deobfuscation/transform/generic/CallResultInliningTransformer.java)
- [recaf-core/src/main/java/software/coley/recaf/util/analysis/Branching.java](recaf-core/src/main/java/software/coley/recaf/util/analysis/Branching.java)
- [recaf-core/src/main/java/software/coley/recaf/util/analysis/Nullness.java](recaf-core/src/main/java/software/coley/recaf/util/analysis/Nullness.java)
- [recaf-core/src/main/java/software/coley/recaf/util/analysis/ReAnalyzer.java](recaf-core/src/main/java/software/coley/recaf/util/analysis/ReAnalyzer.java)
- [recaf-core/src/main/java/software/coley/recaf/util/analysis/ReFrame.java](recaf-core/src/main/java/software/coley/recaf/util/analysis/ReFrame.java)
- [recaf-core/src/main/java/software/coley/recaf/util/analysis/ReInterpreter.java](recaf-core/src/main/java/software/coley/recaf/util/analysis/ReInterpreter.java)
- [recaf-core/src/main/java/software/coley/recaf/util/analysis/eval/EvaluationException.java](recaf-core/src/main/java/software/coley/recaf/util/analysis/eval/EvaluationException.java)
- [recaf-core/src/main/java/software/coley/recaf/util/analysis/eval/EvaluationFailureResult.java](recaf-core/src/main/java/software/coley/recaf/util/analysis/eval/EvaluationFailureResult.java)
- [recaf-core/src/main/java/software/coley/recaf/util/analysis/eval/EvaluationResult.java](recaf-core/src/main/java/software/coley/recaf/util/analysis/eval/EvaluationResult.java)
- [recaf-core/src/main/java/software/coley/recaf/util/analysis/eval/EvaluationThrowsResult.java](recaf-core/src/main/java/software/coley/recaf/util/analysis/eval/EvaluationThrowsResult.java)
- [recaf-core/src/main/java/software/coley/recaf/util/analysis/eval/EvaluationYieldResult.java](recaf-core/src/main/java/software/coley/recaf/util/analysis/eval/EvaluationYieldResult.java)
- [recaf-core/src/main/java/software/coley/recaf/util/analysis/eval/Evaluator.java](recaf-core/src/main/java/software/coley/recaf/util/analysis/eval/Evaluator.java)
- [recaf-core/src/main/java/software/coley/recaf/util/analysis/eval/FieldCacheManager.java](recaf-core/src/main/java/software/coley/recaf/util/analysis/eval/FieldCacheManager.java)
- [recaf-core/src/main/java/software/coley/recaf/util/analysis/lookup/BasicGetStaticLookup.java](recaf-core/src/main/java/software/coley/recaf/util/analysis/lookup/BasicGetStaticLookup.java)
- [recaf-core/src/main/java/software/coley/recaf/util/analysis/lookup/BasicInvokeStaticLookup.java](recaf-core/src/main/java/software/coley/recaf/util/analysis/lookup/BasicInvokeStaticLookup.java)
- [recaf-core/src/main/java/software/coley/recaf/util/analysis/lookup/BasicInvokeVirtualLookup.java](recaf-core/src/main/java/software/coley/recaf/util/analysis/lookup/BasicInvokeVirtualLookup.java)
- [recaf-core/src/main/java/software/coley/recaf/util/analysis/lookup/BasicLookupUtils.java](recaf-core/src/main/java/software/coley/recaf/util/analysis/lookup/BasicLookupUtils.java)
- [recaf-core/src/main/java/software/coley/recaf/util/analysis/lookup/GetFieldLookup.java](recaf-core/src/main/java/software/coley/recaf/util/analysis/lookup/GetFieldLookup.java)
- [recaf-core/src/main/java/software/coley/recaf/util/analysis/lookup/GetStaticLookup.java](recaf-core/src/main/java/software/coley/recaf/util/analysis/lookup/GetStaticLookup.java)
- [recaf-core/src/main/java/software/coley/recaf/util/analysis/lookup/InvokeStaticLookup.java](recaf-core/src/main/java/software/coley/recaf/util/analysis/lookup/InvokeStaticLookup.java)
- [recaf-core/src/main/java/software/coley/recaf/util/analysis/lookup/InvokeVirtualLookup.java](recaf-core/src/main/java/software/coley/recaf/util/analysis/lookup/InvokeVirtualLookup.java)
- [recaf-core/src/main/java/software/coley/recaf/util/analysis/value/ArrayValue.java](recaf-core/src/main/java/software/coley/recaf/util/analysis/value/ArrayValue.java)
- [recaf-core/src/main/java/software/coley/recaf/util/analysis/value/ReValue.java](recaf-core/src/main/java/software/coley/recaf/util/analysis/value/ReValue.java)
- [recaf-core/src/main/java/software/coley/recaf/util/analysis/value/impl/ArrayValueImpl.java](recaf-core/src/main/java/software/coley/recaf/util/analysis/value/impl/ArrayValueImpl.java)
- [recaf-core/src/main/java/software/coley/recaf/util/analysis/value/impl/BoxedBooleanValueImpl.java](recaf-core/src/main/java/software/coley/recaf/util/analysis/value/impl/BoxedBooleanValueImpl.java)
- [recaf-core/src/main/java/software/coley/recaf/util/analysis/value/impl/BoxedByteValueImpl.java](recaf-core/src/main/java/software/coley/recaf/util/analysis/value/impl/BoxedByteValueImpl.java)
- [recaf-core/src/main/java/software/coley/recaf/util/analysis/value/impl/BoxedCharacterValueImpl.java](recaf-core/src/main/java/software/coley/recaf/util/analysis/value/impl/BoxedCharacterValueImpl.java)
- [recaf-core/src/main/java/software/coley/recaf/util/analysis/value/impl/BoxedDoubleValueImpl.java](recaf-core/src/main/java/software/coley/recaf/util/analysis/value/impl/BoxedDoubleValueImpl.java)
- [recaf-core/src/main/java/software/coley/recaf/util/analysis/value/impl/DoubleValueImpl.java](recaf-core/src/main/java/software/coley/recaf/util/analysis/value/impl/DoubleValueImpl.java)
- [recaf-core/src/main/java/software/coley/recaf/util/analysis/value/impl/FloatValueImpl.java](recaf-core/src/main/java/software/coley/recaf/util/analysis/value/impl/FloatValueImpl.java)
- [recaf-core/src/main/java/software/coley/recaf/util/analysis/value/impl/IntValueImpl.java](recaf-core/src/main/java/software/coley/recaf/util/analysis/value/impl/IntValueImpl.java)
- [recaf-core/src/main/java/software/coley/recaf/util/analysis/value/impl/LongValueImpl.java](recaf-core/src/main/java/software/coley/recaf/util/analysis/value/impl/LongValueImpl.java)
- [recaf-core/src/main/java/software/coley/recaf/util/analysis/value/impl/ObjectValueImpl.java](recaf-core/src/main/java/software/coley/recaf/util/analysis/value/impl/ObjectValueImpl.java)
- [recaf-core/src/main/java/software/coley/recaf/util/analysis/value/impl/StringValueImpl.java](recaf-core/src/main/java/software/coley/recaf/util/analysis/value/impl/StringValueImpl.java)
- [recaf-core/src/main/java/software/coley/recaf/util/analysis/value/impl/UninitializedValueImpl.java](recaf-core/src/main/java/software/coley/recaf/util/analysis/value/impl/UninitializedValueImpl.java)
- [recaf-core/src/test/java/software/coley/recaf/services/deobfuscation/EvaluatorTest.java](recaf-core/src/test/java/software/coley/recaf/services/deobfuscation/EvaluatorTest.java)

</details>



The static analysis engine in Recaf provides a framework for deep bytecode inspection and symbolic execution. It is designed to track exact values across control flow paths, enabling advanced deobfuscation techniques such as constant folding, opaque predicate removal, and call result inlining.

## Core Analysis Components

The engine extends the standard ASM `tree.analysis` package to provide enhanced value tracking and control flow hinting.

### ReInterpreter
`ReInterpreter` is the primary engine for instruction-level logic. Unlike standard interpreters that only track types, `ReInterpreter` tracks the state and content of values through the stack and local variables [recaf-core/src/main/java/software/coley/recaf/util/analysis/ReInterpreter.java:51-62](). It utilizes lookup interfaces to resolve values from fields and method calls that would otherwise be opaque during static analysis [recaf-core/src/main/java/software/coley/recaf/util/analysis/ReInterpreter.java:84-98]().

### ReFrame and ReAnalyzer
`ReFrame` extends ASM's `Frame` to record snapshots of locals and stack slots before instruction execution [recaf-core/src/main/java/software/coley/recaf/util/analysis/ReFrame.java:26-51](). It works in tandem with `ReAnalyzer` to provide "control flow hinting."
*   **Branching Tracking**: `ReFrame` notifies the analyzer of branching decisions (Taken, Not Taken, or Unknown) based on the known state of values [recaf-core/src/main/java/software/coley/recaf/util/analysis/ReFrame.java:106-149]().
*   **Unreachable Code**: `ReAnalyzer` uses these hints to identify and remove frames for code paths that are mathematically proven to be unreachable [recaf-core/src/main/java/software/coley/recaf/util/analysis/ReAnalyzer.java:80-91]().

### Analysis Data Flow
The following diagram illustrates how the analysis components interact during the evaluation of a method.

"Static Analysis Execution Flow"
```mermaid
graph TD
    subgraph "ASM Analysis Wrapper"
        A["ReAnalyzer"] -- "manages" --> B["ReFrame"]
    end
    
    B -- "execute(insn)" --> C["ReInterpreter"]
    
    subgraph "Value Resolution"
        C -- "lookup field" --> D["GetStaticLookup"]
        C -- "lookup method" --> E["InvokeStaticLookup"]
        C -- "lookup virtual" --> F["InvokeVirtualLookup"]
    end
    
    D & E & F -- "return" --> G["ReValue (with state)"]
    G -- "update stack/locals" --> B
    
    B -- "notify branching" --> A
    A -- "prune unreachable" --> H["Analysis Result"]
```
Sources: [recaf-core/src/main/java/software/coley/recaf/util/analysis/ReAnalyzer.java:25-50](), [recaf-core/src/main/java/software/coley/recaf/util/analysis/ReFrame.java:69-82](), [recaf-core/src/main/java/software/coley/recaf/util/analysis/ReInterpreter.java:199-204]()

## Value System (ReValue)

The `ReValue` hierarchy represents the data tracked during analysis. Every value on the stack or in a local variable is an instance of `ReValue` [recaf-core/src/main/java/software/coley/recaf/util/analysis/value/ReValue.java:19]().

### Value Types
| Class | Description | Known Value Example |
| :--- | :--- | :--- |
| `IntValue` | Tracks `int`, `boolean`, `char`, `short`, `byte`. | `IntValue.of(1)` [recaf-core/src/main/java/software/coley/recaf/util/analysis/value/impl/IntValueImpl.java:20]() |
| `LongValue` | Tracks 64-bit integers. | `LongValue.of(100L)` [recaf-core/src/main/java/software/coley/recaf/util/analysis/value/impl/LongValueImpl.java:20]() |
| `FloatValue` / `DoubleValue` | Tracks floating point numbers. | `FloatValue.of(0.5f)` |
| `ObjectValue` | Tracks class instances and `null`. | `ObjectValue.string("foo")` [recaf-core/src/main/java/software/coley/recaf/util/analysis/value/ReValue.java:40]() |
| `ArrayValue` | Tracks array types, length, and contents. | `ArrayValue.of(type, nullness, length)` [recaf-core/src/main/java/software/coley/recaf/util/analysis/value/ArrayValue.java:78]() |

### Array Tracking
`ArrayValueImpl` is capable of tracking the specific contents of an array if the length and all elements are known [recaf-core/src/main/java/software/coley/recaf/util/analysis/value/impl/ArrayValueImpl.java:147-151](). It supports `setValue` operations, which create a new updated copy of the array state, allowing the engine to simulate array modifications [recaf-core/src/main/java/software/coley/recaf/util/analysis/value/impl/ArrayValueImpl.java:101-113]().

Sources: [recaf-core/src/main/java/software/coley/recaf/util/analysis/value/ReValue.java:19-59](), [recaf-core/src/main/java/software/coley/recaf/util/analysis/value/ArrayValue.java:19-40](), [recaf-core/src/main/java/software/coley/recaf/util/analysis/value/impl/ArrayValueImpl.java:27-61]()

## The Evaluator

The `Evaluator` class provides a high-level API to "run" a method statically. It takes a method's owner, name, descriptor, and arguments, then simulates its execution using the `ReInterpreter` [recaf-core/src/test/java/software/coley/recaf/services/deobfuscation/EvaluatorTest.java:172-180]().

### Evaluation Outcomes
Evaluation results are encapsulated in the `EvaluationResult` sealed hierarchy:
*   `EvaluationYieldResult`: The method completed and returned a specific `ReValue` [recaf-core/src/test/java/software/coley/recaf/services/deobfuscation/EvaluatorTest.java:181-183]().
*   `EvaluationThrowsResult`: The method execution resulted in a thrown exception [recaf-core/src/test/java/software/coley/recaf/services/deobfuscation/EvaluatorTest.java:185-186]().
*   `EvaluationFailureResult`: The engine could not complete analysis (e.g., hit a step limit) [recaf-core/src/test/java/software/coley/recaf/services/deobfuscation/EvaluatorTest.java:184]().

### Use Case: Call Result Inlining
The `CallResultInliningTransformer` uses the `Evaluator` to replace method calls with their literal return values if the arguments are constants and the method is side-effect free [recaf-core/src/main/java/software/coley/recaf/services/deobfuscation/transform/generic/CallResultInliningTransformer.java:104-118]().

"Call Result Inlining Process"
```mermaid
graph LR
    subgraph "Transformer Logic"
        A["CallResultInliningTransformer"] -- "checks" --> B["MethodInsnNode"]
    end
    
    subgraph "Static Execution"
        B -- "request eval" --> C["Evaluator"]
        C -- "simulate" --> D["ReInterpreter"]
        D -- "return result" --> C
    end
    
    C -- "EvaluationYieldResult" --> E["InsnList.set(min, replacement)"]
    
    subgraph "Code Entity Mapping"
        F["INVOKESTATIC"] --> B
        G["LDC / ICONST"] --> E
    end
```
Sources: [recaf-core/src/main/java/software/coley/recaf/services/deobfuscation/transform/generic/CallResultInliningTransformer.java:79-121](), [recaf-core/src/test/java/software/coley/recaf/services/deobfuscation/EvaluatorTest.java:172-188]()

## Lookup Interfaces

To resolve values from the standard library or constant fields, the engine uses lookup interfaces. These allow the static analyzer to "know" the result of `Math.max(10, 20)` or the value of `Integer.MAX_VALUE`.

*   **`GetStaticLookup`**: Resolves `GETSTATIC` instructions. `BasicGetStaticLookup` provides values for standard constants like `Integer.MAX_VALUE` or `Double.NaN` [recaf-core/src/main/java/software/coley/recaf/util/analysis/lookup/BasicGetStaticLookup.java:52-88]().
*   **`InvokeStaticLookup`**: Resolves `INVOKESTATIC` calls. `BasicInvokeStaticLookup` maps common JDK methods (Math, String, Objects) to their Java implementations [recaf-core/src/main/java/software/coley/recaf/util/analysis/lookup/BasicInvokeStaticLookup.java:72-128]().
*   **`InvokeVirtualLookup`**: Resolves `INVOKEVIRTUAL` calls by taking an instance context. `BasicInvokeVirtualLookup` handles methods like `String.length()`, `String.charAt(int)`, and boxed primitive methods like `Integer.intValue()` [recaf-core/src/main/java/software/coley/recaf/util/analysis/lookup/BasicInvokeVirtualLookup.java:73-107]().

### Conversion Utilities
The `BasicLookupUtils` class provides bridge methods to convert between `ReValue` types and native Java types (e.g., `str(StringValue)` to `java.lang.String`), enabling the lookups to use standard Java APIs for computation [recaf-core/src/main/java/software/coley/recaf/util/analysis/lookup/BasicLookupUtils.java:39-63]().

Sources: [recaf-core/src/main/java/software/coley/recaf/util/analysis/lookup/BasicInvokeStaticLookup.java:34-60](), [recaf-core/src/main/java/software/coley/recaf/util/analysis/lookup/BasicInvokeVirtualLookup.java:31-60](), [recaf-core/src/main/java/software/coley/recaf/util/analysis/lookup/BasicGetStaticLookup.java:22-39]()

---

# Page: Assembler System

# Assembler System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [recaf-core/src/main/java/software/coley/recaf/info/member/FieldMember.java](recaf-core/src/main/java/software/coley/recaf/info/member/FieldMember.java)
- [recaf-core/src/main/java/software/coley/recaf/services/assembler/AbstractAssemblerPipeline.java](recaf-core/src/main/java/software/coley/recaf/services/assembler/AbstractAssemblerPipeline.java)
- [recaf-core/src/main/java/software/coley/recaf/services/assembler/AndroidAssemblerPipeline.java](recaf-core/src/main/java/software/coley/recaf/services/assembler/AndroidAssemblerPipeline.java)
- [recaf-core/src/main/java/software/coley/recaf/services/assembler/AndroidAssemblerPipelineConfig.java](recaf-core/src/main/java/software/coley/recaf/services/assembler/AndroidAssemblerPipelineConfig.java)
- [recaf-core/src/main/java/software/coley/recaf/services/assembler/AssemblerPipeline.java](recaf-core/src/main/java/software/coley/recaf/services/assembler/AssemblerPipeline.java)
- [recaf-core/src/main/java/software/coley/recaf/services/assembler/AssemblerPipelineConfig.java](recaf-core/src/main/java/software/coley/recaf/services/assembler/AssemblerPipelineConfig.java)
- [recaf-core/src/main/java/software/coley/recaf/services/assembler/AssemblerPipelineGeneralConfig.java](recaf-core/src/main/java/software/coley/recaf/services/assembler/AssemblerPipelineGeneralConfig.java)
- [recaf-core/src/main/java/software/coley/recaf/services/assembler/AssemblerPipelineManager.java](recaf-core/src/main/java/software/coley/recaf/services/assembler/AssemblerPipelineManager.java)
- [recaf-core/src/main/java/software/coley/recaf/services/assembler/JvmAssemblerPipeline.java](recaf-core/src/main/java/software/coley/recaf/services/assembler/JvmAssemblerPipeline.java)
- [recaf-core/src/main/java/software/coley/recaf/services/assembler/JvmAssemblerPipelineConfig.java](recaf-core/src/main/java/software/coley/recaf/services/assembler/JvmAssemblerPipelineConfig.java)
- [recaf-ui/src/main/java/software/coley/recaf/ui/control/BoundLabel.java](recaf-ui/src/main/java/software/coley/recaf/ui/control/BoundLabel.java)
- [recaf-ui/src/main/java/software/coley/recaf/ui/pane/editing/assembler/AssemblerPane.java](recaf-ui/src/main/java/software/coley/recaf/ui/pane/editing/assembler/AssemblerPane.java)
- [recaf-ui/src/main/java/software/coley/recaf/ui/pane/editing/assembler/AssemblerToolTabs.java](recaf-ui/src/main/java/software/coley/recaf/ui/pane/editing/assembler/AssemblerToolTabs.java)
- [recaf-ui/src/main/java/software/coley/recaf/ui/pane/editing/assembler/AstUsages.java](recaf-ui/src/main/java/software/coley/recaf/ui/pane/editing/assembler/AstUsages.java)
- [recaf-ui/src/main/java/software/coley/recaf/ui/pane/editing/assembler/LabelData.java](recaf-ui/src/main/java/software/coley/recaf/ui/pane/editing/assembler/LabelData.java)
- [recaf-ui/src/main/java/software/coley/recaf/ui/pane/editing/assembler/VariableData.java](recaf-ui/src/main/java/software/coley/recaf/ui/pane/editing/assembler/VariableData.java)

</details>



## Overview

The Assembler System in Recaf provides the core functionality for converting between textual assembly code and bytecode. It enables users to inspect, modify, and create class files through a text-based representation of the bytecode using the JASM language. The system supports both JVM and Android bytecode formats.

This system sits between the user interface and the bytecode manipulation core, allowing for more intuitive editing than direct bytecode modification. For information about the bytecode manipulation core, see [Bytecode Manipulation](#5).

Sources: [software/coley/recaf/services/assembler/AssemblerPipeline.java:34-204]()

## Architecture

The Assembler System is built around a pipeline architecture that processes textual assembly code through multiple stages to produce executable bytecode, and vice versa.

```mermaid
flowchart TB
    subgraph "Input/Output"
        textInput["Assembly Text Input"]
        bytecodeOutput["Bytecode Output"]
        bytecodeInput["Bytecode Input"]
        textOutput["Assembly Text Output"]
    end

    subgraph "Pipeline Stages"
        tokenize["tokenize()"]
        roughParse["roughParse()"]
        concreteParse["concreteParse()"]
        assemble["assemble()"]
        disassemble["disassemble()"]
    end

    textInput --> tokenize
    tokenize --> roughParse
    roughParse --> concreteParse
    concreteParse --> assemble
    assemble --> bytecodeOutput
    
    bytecodeInput --> disassemble
    disassemble --> textOutput
    
    style assemble stroke-width:2px
    style disassemble stroke-width:2px
```

**Diagram: Assembler Pipeline Flow**

The pipeline consists of the following stages defined in the `AssemblerPipeline` interface:

1.  **Tokenization**: Converts input text into `Token` objects using a `Tokenizer` [software/coley/recaf/services/assembler/AssemblerPipeline.java:45-47]().
2.  **Rough Parsing**: Initial parsing of tokens into `ASTElement` declarations using a `DeclarationParser` [software/coley/recaf/services/assembler/AssemblerPipeline.java:66-68]().
3.  **Concrete Parsing**: Finalizes the AST construction, processing the contents of declarations [software/coley/recaf/services/assembler/AssemblerPipeline.java:80-80]().
4.  **Assembly**: Converts the complete AST into bytecode representation [software/coley/recaf/services/assembler/AssemblerPipeline.java:114-114]().
5.  **Disassembly**: Converts bytecode back into textual assembly using a `ClassPrinter` [software/coley/recaf/services/assembler/AbstractAssemblerPipeline.java:108-110]().

Sources: [software/coley/recaf/services/assembler/AssemblerPipeline.java:34-204](), [software/coley/recaf/services/assembler/AbstractAssemblerPipeline.java:33-199]()

## Pipeline Components

The Assembler System uses a hierarchical structure of interfaces and implementations to provide its functionality. The `AssemblerPipelineManager` is responsible for selecting the correct pipeline based on the `PathNode` context [software/coley/recaf/services/assembler/AssemblerPipelineManager.java:65-78]().

```mermaid
classDiagram
    class AssemblerPipeline {
        <<interface>>
        +tokenize(input, source)
        +roughParse(tokens)
        +concreteParse(elements)
        +assemble(elements, path)
        +disassemble(path)
    }
    
    class AbstractAssemblerPipeline {
        <<abstract>>
        #pipelineConfig
        #generalConfig
        #context
        +compile(elements, path)
        #classPrinter(path)
    }
    
    class JvmAssemblerPipeline {
        -processor ASTProcessor
        -inheritanceGraph InheritanceGraph
        -workspace Workspace
        +concreteParse(elements)
        #getCompiler() JvmCompiler
    }
    
    class AndroidAssemblerPipeline {
        -processor ASTProcessor
    }
    
    class AssemblerPipelineManager {
        -workspaceManager WorkspaceManager
        -graphService InheritanceGraphService
        +getPipeline(path)
        +newJvmAssemblerPipeline(workspace)
        +newAndroidAssemblerPipeline(workspace)
    }
    
    AssemblerPipeline <|-- AbstractAssemblerPipeline
    AbstractAssemblerPipeline <|-- JvmAssemblerPipeline
    AbstractAssemblerPipeline <|-- AndroidAssemblerPipeline
    AssemblerPipelineManager --> JvmAssemblerPipeline : creates
    AssemblerPipelineManager --> AndroidAssemblerPipeline : creates
```

**Diagram: Assembler Pipeline Class Structure**

Sources: [software/coley/recaf/services/assembler/AssemblerPipeline.java:34-204](), [software/coley/recaf/services/assembler/AbstractAssemblerPipeline.java:33-199](), [software/coley/recaf/services/assembler/JvmAssemblerPipeline.java:37-109](), [software/coley/recaf/services/assembler/AssemblerPipelineManager.java:29-108]()

### JVM Assembler Pipeline

The `JvmAssemblerPipeline` implementation leverages `JvmCompiler` and `JvmClassPrinter` from the JASM library. It integrates with Recaf's `InheritanceGraph` to provide an `InheritanceChecker` for stack map frame generation during assembly [software/coley/recaf/services/assembler/AbstractAssemblerPipeline.java:84-96](). It also supports value analysis through `ValuedJvmAnalysisEngine` [software/coley/recaf/services/assembler/JvmAssemblerPipeline.java:71-77]().

For details, see [Assembler Pipeline](#6.1).

## UI Components

The primary entry point for the assembler UI is the `AssemblerPane`. It contains an `Editor` configured with JASM syntax highlighting, problem tracking for compiler errors, and tab completion [software/coley/recaf/ui/pane/editing/assembler/AssemblerPane.java:111-123]().

The `AssemblerToolTabs` component manages supplementary panes such as:
*   **Stack Analysis**: `JvmStackAnalysisPane` for visualizing the operand stack.
*   **Variables**: `JvmVariablesPane` for tracking local variable states.
*   **Playground**: `JvmExpressionCompilerPane` for compiling Java expressions into bytecode.

```mermaid
flowchart LR
    subgraph "AssemblerPane"
        Editor["Editor (JASM)"]
        ToolTabs["AssemblerToolTabs"]
    end
    
    subgraph "Supplementary Panes"
        Stack["JvmStackAnalysisPane"]
        Vars["JvmVariablesPane"]
        Expr["JvmExpressionCompilerPane"]
        CFG["ControlFlowLines"]
    end
    
    ToolTabs --> Stack
    ToolTabs --> Vars
    ToolTabs --> Expr
    ToolTabs --> CFG
    Editor -- "notifies AST updates" --> ToolTabs
```

**Diagram: Assembler UI Architecture**

For details, see [Assembler UI](#6.2).

## Configuration System

The Assembler System uses a hierarchical configuration structure managed by CDI:

| Configuration | Description | Default |
|---------------|-------------|---------|
| `valueAnalysis` | Use detailed frame models with values for primitives and strings [software/coley/recaf/services/assembler/JvmAssemblerPipelineConfig.java:18]() | `true` |
| `simulateJvmCalls` | Enhance analysis with field/method value lookup [software/coley/recaf/services/assembler/JvmAssemblerPipelineConfig.java:19]() | `true` |
| `disassemblyIndent` | String used for code indentation [software/coley/recaf/services/assembler/AssemblerPipelineGeneralConfig.java:21]() | `"    "` |
| `disassemblyAstParseDelay` | Delay in ms between text changes and re-parsing [software/coley/recaf/services/assembler/AssemblerPipelineGeneralConfig.java:22]() | `100` |

Sources: [software/coley/recaf/services/assembler/AssemblerPipelineGeneralConfig.java:20-57](), [software/coley/recaf/services/assembler/JvmAssemblerPipelineConfig.java:17-47]()

## Summary

The Assembler System provides a robust interface for bytecode manipulation via the JASM language. It bridges the gap between raw class data and human-readable text through a multi-stage pipeline and a rich set of UI analysis tools.

- [Assembler Pipeline](#6.1) — Detail how the assembler pipeline processes and generates bytecode.
- [Assembler UI](#6.2) — Explain the user interface components for bytecode assembly.
- [Tab Completion and Assistance](#6.3) — Describe how code completion and assistance works in the assembler.

---

# Page: Assembler Pipeline

# Assembler Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [recaf-core/src/main/java/software/coley/recaf/info/member/FieldMember.java](recaf-core/src/main/java/software/coley/recaf/info/member/FieldMember.java)
- [recaf-core/src/main/java/software/coley/recaf/services/assembler/AbstractAssemblerPipeline.java](recaf-core/src/main/java/software/coley/recaf/services/assembler/AbstractAssemblerPipeline.java)
- [recaf-core/src/main/java/software/coley/recaf/services/assembler/AndroidAssemblerPipeline.java](recaf-core/src/main/java/software/coley/recaf/services/assembler/AndroidAssemblerPipeline.java)
- [recaf-core/src/main/java/software/coley/recaf/services/assembler/AndroidAssemblerPipelineConfig.java](recaf-core/src/main/java/software/coley/recaf/services/assembler/AndroidAssemblerPipelineConfig.java)
- [recaf-core/src/main/java/software/coley/recaf/services/assembler/AssemblerPipeline.java](recaf-core/src/main/java/software/coley/recaf/services/assembler/AssemblerPipeline.java)
- [recaf-core/src/main/java/software/coley/recaf/services/assembler/AssemblerPipelineConfig.java](recaf-core/src/main/java/software/coley/recaf/services/assembler/AssemblerPipelineConfig.java)
- [recaf-core/src/main/java/software/coley/recaf/services/assembler/AssemblerPipelineGeneralConfig.java](recaf-core/src/main/java/software/coley/recaf/services/assembler/AssemblerPipelineGeneralConfig.java)
- [recaf-core/src/main/java/software/coley/recaf/services/assembler/AssemblerPipelineManager.java](recaf-core/src/main/java/software/coley/recaf/services/assembler/AssemblerPipelineManager.java)
- [recaf-core/src/main/java/software/coley/recaf/services/assembler/ExpressionCompileException.java](recaf-core/src/main/java/software/coley/recaf/services/assembler/ExpressionCompileException.java)
- [recaf-core/src/main/java/software/coley/recaf/services/assembler/ExpressionCompiler.java](recaf-core/src/main/java/software/coley/recaf/services/assembler/ExpressionCompiler.java)
- [recaf-core/src/main/java/software/coley/recaf/services/assembler/ExpressionResult.java](recaf-core/src/main/java/software/coley/recaf/services/assembler/ExpressionResult.java)
- [recaf-core/src/main/java/software/coley/recaf/services/assembler/JvmAssemblerPipeline.java](recaf-core/src/main/java/software/coley/recaf/services/assembler/JvmAssemblerPipeline.java)
- [recaf-core/src/main/java/software/coley/recaf/services/assembler/JvmAssemblerPipelineConfig.java](recaf-core/src/main/java/software/coley/recaf/services/assembler/JvmAssemblerPipelineConfig.java)
- [recaf-core/src/main/java/software/coley/recaf/services/compile/stub/ClassStubGenerator.java](recaf-core/src/main/java/software/coley/recaf/services/compile/stub/ClassStubGenerator.java)
- [recaf-core/src/main/java/software/coley/recaf/services/compile/stub/ExpressionHostingClassStubGenerator.java](recaf-core/src/main/java/software/coley/recaf/services/compile/stub/ExpressionHostingClassStubGenerator.java)
- [recaf-core/src/main/java/software/coley/recaf/services/compile/stub/InnerClassStubGenerator.java](recaf-core/src/main/java/software/coley/recaf/services/compile/stub/InnerClassStubGenerator.java)
- [recaf-core/src/test/java/software/coley/recaf/services/assembler/ExpressionCompilerTest.java](recaf-core/src/test/java/software/coley/recaf/services/assembler/ExpressionCompilerTest.java)
- [recaf-core/src/testFixtures/java/software/coley/recaf/test/dummy/ArrayTypeAnno.java](recaf-core/src/testFixtures/java/software/coley/recaf/test/dummy/ArrayTypeAnno.java)
- [recaf-core/src/testFixtures/java/software/coley/recaf/test/dummy/ClassWithFieldsAndMethods.java](recaf-core/src/testFixtures/java/software/coley/recaf/test/dummy/ClassWithFieldsAndMethods.java)
- [recaf-core/src/testFixtures/java/software/coley/recaf/test/dummy/ClassWithInnerAndMembers.java](recaf-core/src/testFixtures/java/software/coley/recaf/test/dummy/ClassWithInnerAndMembers.java)
- [recaf-core/src/testFixtures/java/software/coley/recaf/test/dummy/ClassWithRequiredConstructor.java](recaf-core/src/testFixtures/java/software/coley/recaf/test/dummy/ClassWithRequiredConstructor.java)
- [recaf-core/src/testFixtures/java/software/coley/recaf/test/dummy/ClassWithToString.java](recaf-core/src/testFixtures/java/software/coley/recaf/test/dummy/ClassWithToString.java)
- [recaf-core/src/testFixtures/java/software/coley/recaf/test/dummy/MethodWithTypeAnno.java](recaf-core/src/testFixtures/java/software/coley/recaf/test/dummy/MethodWithTypeAnno.java)
- [recaf-core/src/testFixtures/java/software/coley/recaf/test/dummy/SealedCircle.java](recaf-core/src/testFixtures/java/software/coley/recaf/test/dummy/SealedCircle.java)
- [recaf-core/src/testFixtures/java/software/coley/recaf/test/dummy/SealedOtherShape.java](recaf-core/src/testFixtures/java/software/coley/recaf/test/dummy/SealedOtherShape.java)
- [recaf-core/src/testFixtures/java/software/coley/recaf/test/dummy/SealedShape.java](recaf-core/src/testFixtures/java/software/coley/recaf/test/dummy/SealedShape.java)
- [recaf-core/src/testFixtures/java/software/coley/recaf/test/dummy/SealedSquare.java](recaf-core/src/testFixtures/java/software/coley/recaf/test/dummy/SealedSquare.java)
- [recaf-core/src/testFixtures/java/software/coley/recaf/test/dummy/TypeAnnotationImpl.java](recaf-core/src/testFixtures/java/software/coley/recaf/test/dummy/TypeAnnotationImpl.java)
- [recaf-ui/src/main/java/software/coley/recaf/ui/pane/editing/assembler/resolve/AssemblyResolver.java](recaf-ui/src/main/java/software/coley/recaf/ui/pane/editing/assembler/resolve/AssemblyResolver.java)
- [recaf-ui/src/main/java/software/coley/recaf/ui/pane/editing/assembler/resolve/ClassExtends.java](recaf-ui/src/main/java/software/coley/recaf/ui/pane/editing/assembler/resolve/ClassExtends.java)
- [recaf-ui/src/main/resources/syntax/jasm.css](recaf-ui/src/main/resources/syntax/jasm.css)
- [recaf-ui/src/main/resources/syntax/jasm.json](recaf-ui/src/main/resources/syntax/jasm.json)

</details>



The Assembler Pipeline is a core component of Recaf that handles the conversion between textual assembly representation and bytecode. It provides functionality for tokenizing, parsing, assembling, and disassembling Java bytecode. This document explains the architecture, components, and workflow of the assembler pipeline system, including the advanced `ExpressionCompiler`.

For information on the Assembler UI, see [Assembler UI](#6.2).

## Overview

The Assembler Pipeline serves as the backend for Recaf's code editing capabilities, enabling users to read and write bytecode using a textual assembly language called **JASM**. The pipeline is responsible for:

1.  **Tokenizing**: Converting textual representation into tokens.
2.  **Rough Parsing**: Identifying class/method/field declarations.
3.  **Concrete Parsing**: Fully resolving the AST, including instruction bodies.
4.  **Assembling**: Generating bytecode from the AST.
5.  **Disassembling**: Converting bytecode back into JASM text.

The system is designed to be extensible, with specialized implementations for JVM and Android (Dalvik) bytecode.

**Diagram: Assembler Pipeline Workflow**

```mermaid
flowchart LR
    subgraph "Text Representation"
        TextCode["JASM Code"]
    end
    
    subgraph "Pipeline Processing"
        Tokenizer["Tokenizer.tokenize()"]
        RoughParser["DeclarationParser.parseDeclarations()"]
        ConcreteParser["ASTProcessor.processAST()"]
        Assembler["Compiler.compile()"]
        Disassembler["ClassPrinter.print()"]
    end
    
    subgraph "Bytecode"
        ClassBytes["Class Bytecode"]
    end
    
    TextCode --> Tokenizer
    Tokenizer --> |"Tokens"| RoughParser
    RoughParser --> |"Partial AST"| ConcreteParser
    ConcreteParser --> |"Full AST"| Assembler
    Assembler --> |"Bytecode"| ClassBytes
    ClassBytes --> Disassembler
    Disassembler --> TextCode
```

Sources: [recaf-core/src/main/java/software/coley/recaf/services/assembler/AssemblerPipeline.java:34-102](), [recaf-core/src/main/java/software/coley/recaf/services/assembler/AbstractAssemblerPipeline.java:102-123](), [recaf-core/src/main/java/software/coley/recaf/services/assembler/JvmAssemblerPipeline.java:55-57]()

## Architecture Components

The Assembler Pipeline consists of several key components working together:

**Diagram: Assembler Pipeline Architecture**

```mermaid
classDiagram
    class AssemblerPipeline {
        <<interface>>
        +tokenize(input, source)
        +roughParse(tokens)
        +concreteParse(elements)
        +fullParse(tokens)
        +assemble(elements, path)
        +disassemble(path)
    }
    
    class AbstractAssemblerPipeline {
        <<abstract>>
        #pipelineConfig
        #context PrintContext
        +compile(elements, path)
        #memberPrinter(path)
    }
    
    class JvmAssemblerPipeline {
        -processor ASTProcessor
        -inheritanceGraph InheritanceGraph
        +concreteParse(elements)
        +getCompiler() JvmCompiler
    }

    class AndroidAssemblerPipeline {
        +concreteParse(elements)
    }
    
    class AssemblerPipelineManager {
        -currentJvmPipeline JvmAssemblerPipeline
        -currentAndroidPipeline AndroidAssemblerPipeline
        +getPipeline(path)
        +newJvmAssemblerPipeline(workspace)
    }
    
    AssemblerPipeline <|-- AbstractAssemblerPipeline
    AbstractAssemblerPipeline <|-- JvmAssemblerPipeline
    AbstractAssemblerPipeline <|-- AndroidAssemblerPipeline
    AssemblerPipelineManager --> JvmAssemblerPipeline : manages
    AssemblerPipelineManager --> AndroidAssemblerPipeline : manages
```

Sources: [recaf-core/src/main/java/software/coley/recaf/services/assembler/AssemblerPipeline.java:34-204](), [recaf-core/src/main/java/software/coley/recaf/services/assembler/AbstractAssemblerPipeline.java:45-110](), [recaf-core/src/main/java/software/coley/recaf/services/assembler/JvmAssemblerPipeline.java:37-51](), [recaf-core/src/main/java/software/coley/recaf/services/assembler/AssemblerPipelineManager.java:29-78]()

### Core Components

1.  **AssemblerPipeline Interface**: Defines the contract for processing JASM, including the multi-stage parsing logic [recaf-core/src/main/java/software/coley/recaf/services/assembler/AssemblerPipeline.java:34-43]().
2.  **AbstractAssemblerPipeline**: Handles common logic like `PrintContext` management for disassembly and the `InheritanceChecker` bridge to Recaf's `InheritanceGraph` [recaf-core/src/main/java/software/coley/recaf/services/assembler/AbstractAssemblerPipeline.java:45-96]().
3.  **JvmAssemblerPipeline**: Concrete implementation for JVM. It configures the `JvmCompiler` and can enable a `ValuedJvmAnalysisEngine` for advanced stack/variable analysis during assembly [recaf-core/src/main/java/software/coley/recaf/services/assembler/JvmAssemblerPipeline.java:61-79]().
4.  **AssemblerPipelineManager**: An `@ApplicationScoped` service that provides the correct pipeline based on the `ClassInfo` type (JVM vs Android) [recaf-core/src/main/java/software/coley/recaf/services/assembler/AssemblerPipelineManager.java:27-68]().

## Expression Compiler

The `ExpressionCompiler` is a high-level utility that allows users to write Java source code expressions and compile them directly into JASM [recaf-core/src/main/java/software/coley/recaf/services/assembler/ExpressionCompiler.java:41-47]().

### Workflow

1.  **Context Injection**: The compiler can be seeded with a `JvmClassInfo` and `MethodMember`. This allows the expression to "see" existing fields, methods, and local variables [recaf-core/src/main/java/software/coley/recaf/services/assembler/ExpressionCompiler.java:105-140]().
2.  **Stub Generation**: Recaf generates a temporary Java class using `ExpressionHostingClassStubGenerator`. This generator creates "stubs" for all members of the target class so that the `javac` compiler can resolve references [recaf-core/src/main/java/software/coley/recaf/services/compile/stub/ExpressionHostingClassStubGenerator.java:38-110]().
3.  **Compilation**: The generated source is compiled using `JavacCompiler` [recaf-core/src/main/java/software/coley/recaf/services/assembler/ExpressionCompiler.java:179-180]().
4.  **Decompilation to JASM**: The resulting `.class` bytecode is processed by a `JvmClassPrinter` to produce JASM instructions, which can then be inserted into the editor [recaf-core/src/main/java/software/coley/recaf/services/assembler/ExpressionCompiler.java:204-210]().

**Diagram: Expression Compiler Pipeline**

```mermaid
flowchart TD
    Expr["Java Expression String"] --> StubGen["ExpressionHostingClassStubGenerator"]
    Context["Class/Method Context"] --> StubGen
    StubGen --> Source["Java Source Stub"]
    Source --> Javac["JavacCompiler"]
    Javac --> Bytecode["Temporary Bytecode"]
    Bytecode --> Printer["MethodPrinter (JASM)"]
    Printer --> JASM["JASM Instructions"]
```

Sources: [recaf-core/src/main/java/software/coley/recaf/services/assembler/ExpressionCompiler.java:167-210](), [recaf-core/src/main/java/software/coley/recaf/services/compile/stub/ExpressionHostingClassStubGenerator.java:112-127]()

## JASM Syntax and Highlighting

JASM is the assembly language used by Recaf. Its syntax is defined in `jasm.json` and styled via `jasm.css`.

### Syntax Elements
| Element | Description | Example |
| :--- | :--- | :--- |
| **Keywords** | Bytecode instructions and JASM directives | `.method`, `getstatic`, `invokevirtual` |
| **Directives** | Metadata markers | `.class`, `.field`, `.limit stack` |
| **Comments** | Single and multi-line support | `// comment` or `/* comment */` |
| **Labels** | Jump targets | `LABEL_01:` |

Sources: [recaf-ui/src/main/resources/syntax/jasm.json:1-48](), [recaf-ui/src/main/java/software/coley/recaf/ui/pane/editing/assembler/resolve/AssemblyResolver.java:54-82]()

## Configuration

The pipeline behavior is controlled by several configuration containers:

*   **AssemblerPipelineGeneralConfig**: Controls disassembly indentation and AST parse delays [recaf-core/src/main/java/software/coley/recaf/services/assembler/AssemblerPipelineGeneralConfig.java:20-32]().
*   **JvmAssemblerPipelineConfig**: Enables value analysis and simulation of common JVM calls (e.g., `System.out.println`) to improve stack tracking [recaf-core/src/main/java/software/coley/recaf/services/assembler/JvmAssemblerPipeline.java:69-77]().

Sources: [recaf-core/src/main/java/software/coley/recaf/services/assembler/AssemblerPipelineGeneralConfig.java:1-57](), [recaf-core/src/main/java/software/coley/recaf/services/assembler/JvmAssemblerPipeline.java:66-79]()

---

# Page: Assembler UI

# Assembler UI

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [recaf-core/src/main/java/software/coley/recaf/services/compile/CompilerDiagnostic.java](recaf-core/src/main/java/software/coley/recaf/services/compile/CompilerDiagnostic.java)
- [recaf-ui/src/main/java/software/coley/recaf/ui/control/BoundLabel.java](recaf-ui/src/main/java/software/coley/recaf/ui/control/BoundLabel.java)
- [recaf-ui/src/main/java/software/coley/recaf/ui/control/popup/OpenUrlPopup.java](recaf-ui/src/main/java/software/coley/recaf/ui/control/popup/OpenUrlPopup.java)
- [recaf-ui/src/main/java/software/coley/recaf/ui/control/richtext/Editor.java](recaf-ui/src/main/java/software/coley/recaf/ui/control/richtext/Editor.java)
- [recaf-ui/src/main/java/software/coley/recaf/ui/control/richtext/linegraphics/AbstractTextBoundLineGraphicFactory.java](recaf-ui/src/main/java/software/coley/recaf/ui/control/richtext/linegraphics/AbstractTextBoundLineGraphicFactory.java)
- [recaf-ui/src/main/java/software/coley/recaf/ui/control/richtext/linegraphics/LineNumberFactory.java](recaf-ui/src/main/java/software/coley/recaf/ui/control/richtext/linegraphics/LineNumberFactory.java)
- [recaf-ui/src/main/java/software/coley/recaf/ui/control/richtext/problem/Problem.java](recaf-ui/src/main/java/software/coley/recaf/ui/control/richtext/problem/Problem.java)
- [recaf-ui/src/main/java/software/coley/recaf/ui/menubar/FileMenu.java](recaf-ui/src/main/java/software/coley/recaf/ui/menubar/FileMenu.java)
- [recaf-ui/src/main/java/software/coley/recaf/ui/pane/RemoteVirtualMachinesPane.java](recaf-ui/src/main/java/software/coley/recaf/ui/pane/RemoteVirtualMachinesPane.java)
- [recaf-ui/src/main/java/software/coley/recaf/ui/pane/SystemInformationPane.java](recaf-ui/src/main/java/software/coley/recaf/ui/pane/SystemInformationPane.java)
- [recaf-ui/src/main/java/software/coley/recaf/ui/pane/editing/assembler/AssemblerPane.java](recaf-ui/src/main/java/software/coley/recaf/ui/pane/editing/assembler/AssemblerPane.java)
- [recaf-ui/src/main/java/software/coley/recaf/ui/pane/editing/assembler/AssemblerToolTabs.java](recaf-ui/src/main/java/software/coley/recaf/ui/pane/editing/assembler/AssemblerToolTabs.java)
- [recaf-ui/src/main/java/software/coley/recaf/ui/pane/editing/assembler/AstUsages.java](recaf-ui/src/main/java/software/coley/recaf/ui/pane/editing/assembler/AstUsages.java)
- [recaf-ui/src/main/java/software/coley/recaf/ui/pane/editing/assembler/ControlFlowLines.java](recaf-ui/src/main/java/software/coley/recaf/ui/pane/editing/assembler/ControlFlowLines.java)
- [recaf-ui/src/main/java/software/coley/recaf/ui/pane/editing/assembler/JvmStackAnalysisPane.java](recaf-ui/src/main/java/software/coley/recaf/ui/pane/editing/assembler/JvmStackAnalysisPane.java)
- [recaf-ui/src/main/java/software/coley/recaf/ui/pane/editing/assembler/JvmVariablesPane.java](recaf-ui/src/main/java/software/coley/recaf/ui/pane/editing/assembler/JvmVariablesPane.java)
- [recaf-ui/src/main/java/software/coley/recaf/ui/pane/editing/assembler/LabelData.java](recaf-ui/src/main/java/software/coley/recaf/ui/pane/editing/assembler/LabelData.java)
- [recaf-ui/src/main/java/software/coley/recaf/ui/pane/editing/assembler/TypeTableCell.java](recaf-ui/src/main/java/software/coley/recaf/ui/pane/editing/assembler/TypeTableCell.java)
- [recaf-ui/src/main/java/software/coley/recaf/ui/pane/editing/assembler/VariableData.java](recaf-ui/src/main/java/software/coley/recaf/ui/pane/editing/assembler/VariableData.java)
- [recaf-ui/src/main/java/software/coley/recaf/ui/window/ConfigWindow.java](recaf-ui/src/main/java/software/coley/recaf/ui/window/ConfigWindow.java)
- [recaf-ui/src/main/java/software/coley/recaf/ui/window/MappingApplicationWindow.java](recaf-ui/src/main/java/software/coley/recaf/ui/window/MappingApplicationWindow.java)
- [recaf-ui/src/main/java/software/coley/recaf/ui/window/MappingProgressWindow.java](recaf-ui/src/main/java/software/coley/recaf/ui/window/MappingProgressWindow.java)
- [recaf-ui/src/main/java/software/coley/recaf/ui/window/QuickNavWindow.java](recaf-ui/src/main/java/software/coley/recaf/ui/window/QuickNavWindow.java)
- [recaf-ui/src/main/java/software/coley/recaf/ui/window/RecafStage.java](recaf-ui/src/main/java/software/coley/recaf/ui/window/RecafStage.java)
- [recaf-ui/src/main/java/software/coley/recaf/ui/window/RemoteVirtualMachinesWindow.java](recaf-ui/src/main/java/software/coley/recaf/ui/window/RemoteVirtualMachinesWindow.java)
- [recaf-ui/src/main/java/software/coley/recaf/util/Colors.java](recaf-ui/src/main/java/software/coley/recaf/util/Colors.java)
- [recaf-ui/src/main/java/software/coley/recaf/util/SceneUtils.java](recaf-ui/src/main/java/software/coley/recaf/util/SceneUtils.java)
- [recaf-ui/src/main/resources/style/code-editor.css](recaf-ui/src/main/resources/style/code-editor.css)
- [recaf-ui/src/main/resources/style/tweaks.css](recaf-ui/src/main/resources/style/tweaks.css)

</details>



The Assembler UI provides an interactive interface for viewing and editing JVM bytecode in a human-readable assembly format. It allows developers to directly modify bytecode through a specialized editor with syntax highlighting, code completion, and real-time error checking. This page describes the components and functionality of Recaf's bytecode assembly editing interface.

For information about the underlying assembly pipeline that processes the bytecode, see [Assembler Pipeline](#6.1).

## Overview

The Assembler UI system functions as a specialized code editor for bytecode assembly language. It displays disassembled bytecode from Java classes, allows editing of the assembly code, validates changes in real-time, and provides assistance through intelligent code completion and specialized tools for analyzing stack behavior and local variables.

```mermaid
graph TD
    subgraph "Assembler UI System"
        AssemblerPane["AssemblerPane"] --> Editor["Editor Component"]
        AssemblerPane --> TabCompletion["Tab Completion"]
        AssemblerPane --> ToolTabs["AssemblerToolTabs"]
        
        Editor --> SyntaxHighlighter["Syntax Highlighter"]
        Editor --> ProblemTracking["Problem Tracking"]
        
        ToolTabs --> StackAnalysis["JvmStackAnalysisPane"]
        ToolTabs --> VariablesPane["JvmVariablesPane"]
        ToolTabs --> ExpressionCompiler["JvmExpressionCompilerPane"]
        ToolTabs --> SnippetsPane["SnippetsPane"]
        ToolTabs --> ControlFlowLines["ControlFlowLines"]
    end
    
    AssemblerPipeline["Assembler Pipeline"] <--> AssemblerPane
    
    AssemblerPane --> DisassembleMethod["Disassemble Method/Class"]
    AssemblerPane --> ParseAssembly["Parse Assembly Text"]
    AssemblerPane --> AssembleCode["Assemble Code"]
```

Sources: [recaf-ui/src/main/java/software/coley/recaf/ui/pane/editing/assembler/AssemblerPane.java:72-136](), [recaf-ui/src/main/java/software/coley/recaf/ui/pane/editing/assembler/AssemblerToolTabs.java:31-85]()

## Main Components

### AssemblerPane

The `AssemblerPane` is the primary UI component that hosts the editor and manages the assembly/disassembly process. It handles loading the bytecode, displaying it as text, parsing user edits, and updating the workspace when changes are saved.

```mermaid
sequenceDiagram
    participant User
    participant AssemblerPane
    participant Pipeline as "AssemblerPipeline"
    participant Workspace
    
    User->>AssemblerPane: Open class/method
    AssemblerPane->>Pipeline: disassemble(path)
    Pipeline-->>AssemblerPane: Disassembly result
    AssemblerPane->>AssemblerPane: setText(result)
    
    User->>AssemblerPane: Edit text
    Note over AssemblerPane: Debounced assemble() call
    AssemblerPane->>Pipeline: tokenize/parse stages
    Pipeline-->>AssemblerPane: AST & Analysis
    
    User->>AssemblerPane: Save (Ctrl+S)
    AssemblerPane->>Pipeline: assemble(ast, path)
    Pipeline-->>AssemblerPane: ClassResult
    AssemblerPane->>Workspace: bundle.put(assembledClass)
```

Sources: [recaf-ui/src/main/java/software/coley/recaf/ui/pane/editing/assembler/AssemblerPane.java:121-136](), [recaf-ui/src/main/java/software/coley/recaf/ui/pane/editing/assembler/AssemblerPane.java:333-345](), [recaf-ui/src/main/java/software/coley/recaf/ui/pane/editing/assembler/AssemblerPane.java:414-536]()

### Editor Component

The `Editor` is a modular text editor based on RichTextFX, customized for assembly. It integrates several key services:
- **Syntax Highlighting**: Uses `RegexSyntaxHighlighter` with JASM language rules [recaf-ui/src/main/java/software/coley/recaf/ui/pane/editing/assembler/AssemblerPane.java:118]().
- **Problem Tracking**: Visualizes `Problem` objects as gutter icons and text overlays [recaf-ui/src/main/java/software/coley/recaf/ui/control/richtext/Editor.java:97-98]().
- **Line Graphics**: `RootLineGraphicFactory` allows components like `ControlFlowLines` to draw custom visuals in the editor margins [recaf-ui/src/main/java/software/coley/recaf/ui/control/richtext/Editor.java:88]().

## Specialized Analysis Panes

The Assembler UI includes several specialized tool tabs managed by `AssemblerToolTabs` [recaf-ui/src/main/java/software/coley/recaf/ui/pane/editing/assembler/AssemblerToolTabs.java:31-32]().

### JVM Stack Analysis

The `JvmStackAnalysisPane` provides a side-by-side view of the operand stack and local variable states for the instruction at the current caret position.

| Feature | Implementation |
| :--- | :--- |
| **Data Source** | Retrieves `AnalysisResults` from the pipeline for the current method [recaf-ui/src/main/java/software/coley/recaf/ui/pane/editing/assembler/JvmStackAnalysisPane.java:141-142](). |
| **Stack Table** | Displays `JvmStackState` including types and simulated values [recaf-ui/src/main/java/software/coley/recaf/ui/pane/editing/assembler/JvmStackAnalysisPane.java:75-81](). |
| **Variable Table** | Shows local variable slots and their inferred types/values at the specific instruction [recaf-ui/src/main/java/software/coley/recaf/ui/pane/editing/assembler/JvmStackAnalysisPane.java:65-73](). |
| **Change Tracking** | Highlights values that changed between the previous and current instruction using `.analysis-value-changed` CSS [recaf-ui/src/main/resources/style/tweaks.css:117-119](). |

Sources: [recaf-ui/src/main/java/software/coley/recaf/ui/pane/editing/assembler/JvmStackAnalysisPane.java:51-100]()

### JVM Variables Pane

The `JvmVariablesPane` offers a high-level view of all local variables within a method's scope.

- **Variable Tracking**: Lists variables by name, type, and usage frequency [recaf-ui/src/main/java/software/coley/recaf/ui/pane/editing/assembler/JvmVariablesPane.java:87-92]().
- **Read-Before-Write Warning**: Displays a warning icon if a variable (not a parameter) is read before being initialized [recaf-ui/src/main/java/software/coley/recaf/ui/pane/editing/assembler/JvmVariablesPane.java:115-119]().
- **Navigation**: Clicking a variable row cycles the editor caret through all AST elements where that variable is used [recaf-ui/src/main/java/software/coley/recaf/ui/pane/editing/assembler/JvmVariablesPane.java:129-152]().

Sources: [recaf-ui/src/main/java/software/coley/recaf/ui/pane/editing/assembler/JvmVariablesPane.java:72-165]()

### Control Flow Lines

The `ControlFlowLines` component visualizes jumps and branches by drawing lines between instructions and their target labels.

- **Dynamic Rendering**: Uses a `PixelCanvas` to draw lines based on the `ASTInstruction` under the caret [recaf-ui/src/main/java/software/coley/recaf/ui/pane/editing/assembler/ControlFlowLines.java:166-186]().
- **Instruction Support**: Tracks standard jumps (e.g., `goto`, `if_icmpeq`) and switch instructions (`tableswitch`, `lookupswitch`) [recaf-ui/src/main/java/software/coley/recaf/ui/pane/editing/assembler/ControlFlowLines.java:70-72]().
- **Factory Integration**: Plugs into the editor's `RootLineGraphicFactory` to overlay graphics on the text area [recaf-ui/src/main/java/software/coley/recaf/ui/pane/editing/assembler/ControlFlowLines.java:91]().

Sources: [recaf-ui/src/main/java/software/coley/recaf/ui/pane/editing/assembler/ControlFlowLines.java:68-113]()

## Expression Compiler Playground

The `JvmExpressionCompilerPane` (Playground) allows users to write high-level Java expressions that are automatically compiled into bytecode instructions. This is useful for generating complex instruction sequences without manual stack management.

Sources: [recaf-ui/src/main/java/software/coley/recaf/ui/pane/editing/assembler/AssemblerToolTabs.java:70-78]()

## Code Completion and Assistance

The `AssemblerTabCompleter` provides context-aware suggestions within the editor [recaf-ui/src/main/java/software/coley/recaf/ui/pane/editing/assembler/AssemblerPane.java:111-115]().

- **Opcode Completion**: Suggests valid JASM instructions.
- **Member Completion**: Suggests fields and methods based on the current workspace and inheritance graph [recaf-ui/src/main/java/software/coley/recaf/ui/pane/editing/assembler/AssemblerPane.java:110-113]().
- **Type Completion**: Assists with class names and descriptors.

Sources: [recaf-ui/src/main/java/software/coley/recaf/ui/pane/editing/assembler/AssemblerPane.java:103-115]()

## Error Handling

The UI displays errors from multiple phases:
1. **Tokenization/Parsing**: Reported as syntax errors in the editor [recaf-ui/src/main/java/software/coley/recaf/ui/pane/editing/assembler/AssemblerPane.java:547-558]().
2. **Analysis**: Stack imbalances or type mismatches identified during frame computation [recaf-ui/src/main/java/software/coley/recaf/ui/pane/editing/assembler/AssemblerPane.java:560-571]().
3. **Assembly**: Final bytecode generation errors [recaf-ui/src/main/java/software/coley/recaf/ui/pane/editing/assembler/AssemblerPane.java:573-582]().

Problems are collected in `ProblemTracking` and rendered as overlays in the `Editor` [recaf-ui/src/main/java/software/coley/recaf/ui/pane/editing/assembler/AssemblerPane.java:77-78]().

Sources: [recaf-ui/src/main/java/software/coley/recaf/ui/pane/editing/assembler/AssemblerPane.java:547-584]()

---

# Page: Tab Completion and Assistance

# Tab Completion and Assistance

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [recaf-ui/src/main/java/software/coley/recaf/services/cell/icon/BasicClassIconProviderFactory.java](recaf-ui/src/main/java/software/coley/recaf/services/cell/icon/BasicClassIconProviderFactory.java)
- [recaf-ui/src/main/java/software/coley/recaf/ui/LanguageStylesheets.java](recaf-ui/src/main/java/software/coley/recaf/ui/LanguageStylesheets.java)
- [recaf-ui/src/main/java/software/coley/recaf/ui/control/FontIconView.java](recaf-ui/src/main/java/software/coley/recaf/ui/control/FontIconView.java)
- [recaf-ui/src/main/java/software/coley/recaf/ui/control/richtext/suggest/AssemblerTabCompleter.java](recaf-ui/src/main/java/software/coley/recaf/ui/control/richtext/suggest/AssemblerTabCompleter.java)
- [recaf-ui/src/main/java/software/coley/recaf/ui/control/richtext/suggest/CompletionPopup.java](recaf-ui/src/main/java/software/coley/recaf/ui/control/richtext/suggest/CompletionPopup.java)
- [recaf-ui/src/main/java/software/coley/recaf/ui/control/richtext/suggest/CompletionPopupFocuser.java](recaf-ui/src/main/java/software/coley/recaf/ui/control/richtext/suggest/CompletionPopupFocuser.java)
- [recaf-ui/src/main/java/software/coley/recaf/ui/control/richtext/suggest/CompletionPopupUpdater.java](recaf-ui/src/main/java/software/coley/recaf/ui/control/richtext/suggest/CompletionPopupUpdater.java)
- [recaf-ui/src/main/java/software/coley/recaf/ui/control/richtext/suggest/CompletionValueGraphicMapper.java](recaf-ui/src/main/java/software/coley/recaf/ui/control/richtext/suggest/CompletionValueGraphicMapper.java)
- [recaf-ui/src/main/java/software/coley/recaf/ui/control/richtext/suggest/CompletionValueTextifier.java](recaf-ui/src/main/java/software/coley/recaf/ui/control/richtext/suggest/CompletionValueTextifier.java)
- [recaf-ui/src/main/java/software/coley/recaf/ui/control/richtext/suggest/ExistingWordTabCompleter.java](recaf-ui/src/main/java/software/coley/recaf/ui/control/richtext/suggest/ExistingWordTabCompleter.java)
- [recaf-ui/src/main/java/software/coley/recaf/ui/control/richtext/suggest/TabCompleter.java](recaf-ui/src/main/java/software/coley/recaf/ui/control/richtext/suggest/TabCompleter.java)
- [recaf-ui/src/main/java/software/coley/recaf/ui/control/richtext/suggest/TabCompletionConfig.java](recaf-ui/src/main/java/software/coley/recaf/ui/control/richtext/suggest/TabCompletionConfig.java)
- [recaf-ui/src/main/java/software/coley/recaf/ui/control/richtext/syntax/RegexLanguages.java](recaf-ui/src/main/java/software/coley/recaf/ui/control/richtext/syntax/RegexLanguages.java)
- [recaf-ui/src/main/java/software/coley/recaf/ui/control/richtext/syntax/RegexRule.java](recaf-ui/src/main/java/software/coley/recaf/ui/control/richtext/syntax/RegexRule.java)
- [recaf-ui/src/main/java/software/coley/recaf/util/SVG.java](recaf-ui/src/main/java/software/coley/recaf/util/SVG.java)
- [recaf-ui/src/main/resources/icons/exception-breakpoint.svg](recaf-ui/src/main/resources/icons/exception-breakpoint.svg)
- [recaf-ui/src/main/resources/icons/read-access.svg](recaf-ui/src/main/resources/icons/read-access.svg)
- [recaf-ui/src/main/resources/icons/type-conversion.svg](recaf-ui/src/main/resources/icons/type-conversion.svg)
- [recaf-ui/src/main/resources/icons/write-access.svg](recaf-ui/src/main/resources/icons/write-access.svg)
- [recaf-ui/src/main/resources/syntax/json.css](recaf-ui/src/main/resources/syntax/json.css)
- [recaf-ui/src/main/resources/syntax/json.json](recaf-ui/src/main/resources/syntax/json.json)

</details>



The Tab Completion and Assistance system provides intelligent code completion and visual aids for the bytecode assembler in Recaf. This feature helps users write and edit bytecode by suggesting opcodes, field references, method references, and types while typing, as well as providing syntax highlighting for the JASM language.

## Overview

The tab completion system in Recaf is context-aware, providing different suggestions based on what the user is currently typing. For example, when typing an opcode at the beginning of a line, it suggests valid JVM opcodes. When using field or method references, it suggests available fields or methods from the relevant class.

```mermaid
flowchart TD
    User["User typing in editor"] --> Keystroke["Keystroke detected"]
    Keystroke --> Context["Context determination"]
    Context --> Suggest["Generate suggestions"]
    Suggest --> Display["Display completion popup"]
    Display --> Select["User selects completion"]
    Select --> Insert["Insert completion into editor"]
    
    Context -- "EmptyContext" --> Skip["Skip completion"]
    Context -- "CodeOpcodeContext" --> OpcodeSuggest["Suggest opcodes"]
    Context -- "CodeFieldContext" --> FieldSuggest["Suggest fields"]
    Context -- "CodeMethodContext" --> MethodSuggest["Suggest methods"]
    Context -- "CodeTypeContext" --> TypeSuggest["Suggest types"]
```

*Diagram: Tab Completion Workflow*

Sources: [recaf-ui/src/main/java/software/coley/recaf/ui/control/richtext/suggest/AssemblerTabCompleter.java:45-523](), [recaf-ui/src/main/java/software/coley/recaf/ui/control/richtext/suggest/CompletionPopup.java:36-137]()

## Component Architecture

The tab completion system consists of several interconnected components that work together to provide completion functionality. The core interfaces and classes define the behavior, while specific implementations provide the assembler-specific completion logic.

```mermaid
classDiagram
    class TabCompleter {
        <<interface>>
        +requestCompletion(KeyEvent)
        +computeCurrentCompletions()
        +onFineTextUpdate(PlainTextChange)
        +onRoughTextUpdate(List~PlainTextChange~)
        +isSpecialCompletableKeyCode(KeyCode)
        +install(Editor)
        +uninstall(Editor)
    }
    
    class AssemblerTabCompleter {
        -completionPopup: CompletionPopup
        -workspace: Workspace
        -inheritanceGraph: InheritanceGraph
        -configurationService: CellConfigurationService
        -config: TabCompletionConfig
        -ast: List~ASTElement~
        -context: Context
        +setAst(List~ASTElement~)
        +clearAst()
        -recomputeLineContext()
    }

    class ExistingWordTabCompleter {
        -words: Set~String~
        -completionPopup: CompletionPopup
        +computeCurrentCompletions()
    }
    
    class CompletionPopup {
        -popup: Popup
        -listView: ListView
        -scrollPane: ScrollPane
        -textifier: CompletionValueTextifier
        -config: TabCompletionConfig
        +install(CodeArea, TabCompleter)
        +uninstall()
        +completeCurrentSelection()
        +show()
        +hide()
        +updateItems(List)
        +doComplete(String)
    }
    
    class TabCompletionConfig {
        -popupPosition: ObservableObject~PopupPosition~
        -enabledInAssembler: ObservableBoolean
        -maxCompletionRows: ObservableInteger
        -maxCompletionLength: ObservableInteger
    }
    
    TabCompleter <|.. AssemblerTabCompleter
    TabCompleter <|.. ExistingWordTabCompleter
    AssemblerTabCompleter --> CompletionPopup
    ExistingWordTabCompleter --> CompletionPopup
    CompletionPopup --> TabCompletionConfig
```

*Diagram: Tab Completion Component Architecture*

Sources: [recaf-ui/src/main/java/software/coley/recaf/ui/control/richtext/suggest/TabCompleter.java:21-66](), [recaf-ui/src/main/java/software/coley/recaf/ui/control/richtext/suggest/AssemblerTabCompleter.java:45-74](), [recaf-ui/src/main/java/software/coley/recaf/ui/control/richtext/suggest/ExistingWordTabCompleter.java:24-36](), [recaf-ui/src/main/java/software/coley/recaf/ui/control/richtext/suggest/CompletionPopup.java:36-137](), [recaf-ui/src/main/java/software/coley/recaf/ui/control/richtext/suggest/TabCompletionConfig.java:20-33]()

## Completion Contexts

The `AssemblerTabCompleter` uses the current cursor position and the line content to derive a `Context`. This context determines what items are fetched from the `Workspace` or `InheritanceGraph`.

| Context Class | Trigger Pattern (Regex) | Target Data |
| :--- | :--- | :--- |
| `CodeOpcodeContext` | `^\s*(\w+)\s*$` | JVM Opcodes from `BlwOpcodes` |
| `CodeFieldContext` | `(?:get\|put)(?:static\|field)` | Fields via `Workspace` search |
| `CodeMethodContext` | `(?:invoke)(?:virtual\|interface\|special\|static)` | Methods via `InheritanceGraph` |
| `CodeTypeContext` | `new\|checkcast\|instanceof` | Class names in `Workspace` |

Sources: [recaf-ui/src/main/java/software/coley/recaf/ui/control/richtext/suggest/AssemblerTabCompleter.java:182-223](), [recaf-ui/src/main/java/software/coley/recaf/ui/control/richtext/suggest/AssemblerTabCompleter.java:286-523]()

## Completion Popup Implementation

The `CompletionPopup` manages a JavaFX `Popup` containing a `ListView` of suggestions. It is responsible for positioning the suggestion list relative to the caret.

*   **Updater**: `CompletionPopupUpdater` listens for `KEY_RELEASED` events to refresh the suggestion list [recaf-ui/src/main/java/software/coley/recaf/ui/control/richtext/suggest/CompletionPopupUpdater.java:18-84]().
*   **Focuser**: `CompletionPopupFocuser` handles `KEY_TYPED` events to move focus into the list when the user uses arrow keys [recaf-ui/src/main/java/software/coley/recaf/ui/control/richtext/suggest/CompletionPopupFocuser.java:16-35]().
*   **Visuals**: Icons for suggestions are rendered using `FontIconView` (for Ikonli icons) or `SVG` (for custom Recaf icons) [recaf-ui/src/main/java/software/coley/recaf/ui/control/FontIconView.java:24-64](), [recaf-ui/src/main/java/software/coley/recaf/util/SVG.java:51-115]().

Sources: [recaf-ui/src/main/java/software/coley/recaf/ui/control/richtext/suggest/CompletionPopup.java:36-137](), [recaf-ui/src/main/java/software/coley/recaf/ui/control/richtext/suggest/AssemblerTabCompleter.java:237-274]()

## Existing Word Completion

Outside of the specialized assembler logic, Recaf provides `ExistingWordTabCompleter`. This component indexes all words currently present in the document and suggests them as the user types. It maintains a `ConcurrentHashMap` of words found in the `PlainTextChange` events from the editor [recaf-ui/src/main/java/software/coley/recaf/ui/control/richtext/suggest/ExistingWordTabCompleter.java:24-81]().

Sources: [recaf-ui/src/main/java/software/coley/recaf/ui/control/richtext/suggest/ExistingWordTabCompleter.java:24-152]()

## Syntax Highlighting

Recaf uses a regex-based syntax highlighting system defined in `RegexLanguages` and `LanguageStylesheets`.

1.  **Rules**: `RegexRule` objects (often loaded from JSON files) define the patterns for keywords, strings, and comments [recaf-ui/src/main/java/software/coley/recaf/ui/control/richtext/syntax/RegexLanguages.java:27-53]().
2.  **Styles**: Corresponding CSS files define the colors and styles for the classes identified by the rules [recaf-ui/src/main/java/software/coley/recaf/ui/LanguageStylesheets.java:20-38]().
3.  **JASM Support**: The assembler specifically uses the JASM language definition [recaf-ui/src/main/java/software/coley/recaf/ui/control/richtext/syntax/RegexLanguages.java:139-147](), [recaf-ui/src/main/java/software/coley/recaf/ui/LanguageStylesheets.java:108-116]().

```mermaid
graph LR
    subgraph "Resource Space"
        JASM_JSON["/syntax/jasm.json"]
        JASM_CSS["/syntax/jasm.css"]
    end
    
    subgraph "Code Entity Space"
        RL["RegexLanguages"]
        LS["LanguageStylesheets"]
        RR["RegexRule"]
    end
    
    JASM_JSON -- "Parsed by GSON" --> RL
    RL -- "Creates" --> RR
    JASM_CSS -- "Path registered" --> LS
    
    RR -- "Defines patterns for" --> JASM_ASM["JASM Assembler Text"]
    LS -- "Applies styles to" --> JASM_ASM
```

*Diagram: Syntax Highlighting Data Flow*

Sources: [recaf-ui/src/main/java/software/coley/recaf/ui/control/richtext/syntax/RegexLanguages.java:31-53](), [recaf-ui/src/main/java/software/coley/recaf/ui/LanguageStylesheets.java:32-38](), [recaf-ui/src/main/resources/syntax/json.json:1-23](), [recaf-ui/src/main/resources/syntax/json.css:1-7]()

## Configuration

The system is controlled via `TabCompletionConfig`, allowing users to customize the behavior:

*   **Position**: `popupPosition` (ABOVE_RIGHT, BELOW_RIGHT, etc.) [recaf-ui/src/main/java/software/coley/recaf/ui/control/richtext/suggest/TabCompletionConfig.java:21-21]().
*   **Limits**: `maxCompletionRows` (default 15) and `maxCompletionLength` (default 200) [recaf-ui/src/main/java/software/coley/recaf/ui/control/richtext/suggest/TabCompletionConfig.java:23-24]().
*   **Toggle**: `enabledInAssembler` allows disabling the feature specifically for bytecode editing [recaf-ui/src/main/java/software/coley/recaf/ui/control/richtext/suggest/TabCompletionConfig.java:22-22]().

Sources: [recaf-ui/src/main/java/software/coley/recaf/ui/control/richtext/suggest/TabCompletionConfig.java:20-90]()

---

# Page: Analysis Tools

# Analysis Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [recaf-core/src/main/java/software/coley/recaf/services/inheritance/ClassPathNodeProvider.java](recaf-core/src/main/java/software/coley/recaf/services/inheritance/ClassPathNodeProvider.java)
- [recaf-core/src/main/java/software/coley/recaf/services/inheritance/InheritanceGraph.java](recaf-core/src/main/java/software/coley/recaf/services/inheritance/InheritanceGraph.java)
- [recaf-core/src/main/java/software/coley/recaf/services/inheritance/InheritanceVertex.java](recaf-core/src/main/java/software/coley/recaf/services/inheritance/InheritanceVertex.java)
- [recaf-core/src/main/java/software/coley/recaf/services/search/CancellableSearchFeedback.java](recaf-core/src/main/java/software/coley/recaf/services/search/CancellableSearchFeedback.java)
- [recaf-core/src/main/java/software/coley/recaf/services/search/SearchFeedback.java](recaf-core/src/main/java/software/coley/recaf/services/search/SearchFeedback.java)
- [recaf-core/src/main/java/software/coley/recaf/services/search/SearchService.java](recaf-core/src/main/java/software/coley/recaf/services/search/SearchService.java)
- [recaf-core/src/main/java/software/coley/recaf/services/transform/CancellableTransformationFeedback.java](recaf-core/src/main/java/software/coley/recaf/services/transform/CancellableTransformationFeedback.java)
- [recaf-core/src/main/java/software/coley/recaf/services/transform/TransformationFeedback.java](recaf-core/src/main/java/software/coley/recaf/services/transform/TransformationFeedback.java)
- [recaf-core/src/main/java/software/coley/recaf/workspace/model/Workspace.java](recaf-core/src/main/java/software/coley/recaf/workspace/model/Workspace.java)
- [recaf-core/src/main/java/software/coley/recaf/workspace/model/resource/AgentServerRemoteVmResource.java](recaf-core/src/main/java/software/coley/recaf/workspace/model/resource/AgentServerRemoteVmResource.java)
- [recaf-core/src/main/java/software/coley/recaf/workspace/model/resource/BasicWorkspaceFileResource.java](recaf-core/src/main/java/software/coley/recaf/workspace/model/resource/BasicWorkspaceFileResource.java)
- [recaf-core/src/main/java/software/coley/recaf/workspace/model/resource/WorkspaceDirectoryResourceBuilder.java](recaf-core/src/main/java/software/coley/recaf/workspace/model/resource/WorkspaceDirectoryResourceBuilder.java)
- [recaf-core/src/main/java/software/coley/recaf/workspace/model/resource/WorkspaceFileResourceBuilder.java](recaf-core/src/main/java/software/coley/recaf/workspace/model/resource/WorkspaceFileResourceBuilder.java)
- [recaf-core/src/main/java/software/coley/recaf/workspace/model/resource/WorkspaceResource.java](recaf-core/src/main/java/software/coley/recaf/workspace/model/resource/WorkspaceResource.java)
- [recaf-core/src/test/java/software/coley/recaf/workspace/model/WorkspaceModelTest.java](recaf-core/src/test/java/software/coley/recaf/workspace/model/WorkspaceModelTest.java)
- [recaf-ui/src/main/java/software/coley/recaf/services/info/summary/builtin/EntryPointSummarizer.java](recaf-ui/src/main/java/software/coley/recaf/services/info/summary/builtin/EntryPointSummarizer.java)
- [recaf-ui/src/test/java/software/coley/recaf/services/script/ScriptRunControllerTest.java](recaf-ui/src/test/java/software/coley/recaf/services/script/ScriptRunControllerTest.java)

</details>



The Analysis Tools in Recaf provide high-level capabilities for exploring, examining, and understanding code within a loaded workspace. These tools bridge the gap between raw bytecode and structural understanding, offering insights into class hierarchies, method call flows, and content discovery.

## Overview

Recaf's analysis suite is composed of several specialized services that index and query workspace content. These services are globally accessible via CDI and maintain internal state synchronized with the active workspace.

1.  **[Call Graph Analysis](#7.1)** — Visualizes method call relationships and program flow.
2.  **[Navigation and Search](#7.2)** — Provides the infrastructure for finding specific content via queries.
3.  **[Decompiler System](#7.3)** — Manages the translation of bytecode back into high-level Java source.
4.  **[Inheritance Graph](#7.4)** — Models the class hierarchy to support type-hierarchy lookups and mapping.

### System Interaction Map

The following diagram illustrates how the core analysis services interact with the workspace model and each other.

```mermaid
graph TD
    subgraph "Core Workspace"
        W["Workspace"]
        WR["WorkspaceResource"]
        W --> WR
    end

    subgraph "Analysis Services"
        IG["InheritanceGraph"]
        SS["SearchService"]
        DM["DecompilerManager"]
        CG["CallGraph"]
    end

    W --> IG
    W --> SS
    W --> CG
    
    IG -->|Provides Hierarchy| CG
    IG -->|Resolves Types| DM
    SS -->|Scans| WR
    DM -->|Analyzes| WR
```

Sources:
- [recaf-core/src/main/java/software/coley/recaf/workspace/model/Workspace.java:44-114]()
- [recaf-core/src/main/java/software/coley/recaf/services/inheritance/InheritanceGraph.java:43-79]()
- [recaf-core/src/main/java/software/coley/recaf/services/search/SearchService.java:56-148]()

---

## Call Graph Analysis {#7.1}

The Call Graph system builds a directional graph of method calls within the workspace. It allows users to visualize "who calls this method" (inbound) and "what does this method call" (outbound).

*   **Key Classes**: `CallGraph`, `CallGraphUpdater`, `MethodVertex`.
*   **Behavior**: It listens for workspace changes to incrementally update the graph, ensuring that method references remain accurate even after class modifications.
*   **For details, see [Call Graph Analysis](#7.1)** (Child Page).

---

## Navigation and Search {#7.2}

The `SearchService` is the primary entry point for discovering data within a workspace. It abstracts the complexity of iterating over multiple resources, bundles, and class types.

*   **Queries**: Supports `StringQuery`, `NumberQuery`, `ReferenceQuery`, and `DeclarationQuery` [recaf-core/src/main/java/software/coley/recaf/services/search/SearchService.java:18-25]().
*   **Feedback**: Uses `SearchFeedback` to allow for early cancellation and result filtering [recaf-core/src/main/java/software/coley/recaf/services/search/SearchFeedback.java:19-77]().
*   **Parallelism**: Search operations are distributed across a thread pool for performance [recaf-core/src/main/java/software/coley/recaf/services/search/SearchService.java:137-142]().
*   **For details, see [Navigation and Search](#7.2)** (Child Page).

---

## Decompiler System {#7.3}

The `DecompilerManager` coordinates the decompilation of JVM bytecode into readable Java code. It acts as a facade for multiple backends.

*   **Backends**: Includes integrated support for Vineflower, CFR, and Procyon.
*   **Management**: Handles decompiler selection, configuration, and caching of results to improve UI responsiveness.
*   **For details, see [Decompiler System](#7.3)** (Child Page).

---

## Inheritance Graph {#7.4}

The `InheritanceGraph` represents class inheritance as a navigable graph [recaf-core/src/main/java/software/coley/recaf/services/inheritance/InheritanceGraph.java:39-43](). It is essential for tasks that require knowledge of the type hierarchy, such as finding common supertypes or identifying overridden methods.

*   **Vertices**: Each class is represented by an `InheritanceVertex` which caches its parents and children [recaf-core/src/main/java/software/coley/recaf/services/inheritance/InheritanceVertex.java:29-54]().
*   **Lookup**: Uses `ClassPathNodeProvider` to resolve classes from the workspace efficiently [recaf-core/src/main/java/software/coley/recaf/services/inheritance/ClassPathNodeProvider.java:17-57]().
*   **Dynamic Updates**: Automatically refreshes when the primary resource is modified or when mappings are applied [recaf-core/src/main/java/software/coley/recaf/services/inheritance/InheritanceGraph.java:71-89]().
*   **For details, see [Inheritance Graph](#7.4)** (Child Page).

### Inheritance Data Flow

This diagram shows how the `InheritanceGraph` maps `ClassInfo` entities into a navigable structure.

```mermaid
graph LR
    subgraph "Code Entity Space"
        CI["ClassInfo (Jvm/Android)"]
        MB["MethodMember"]
    end

    subgraph "Analysis Space"
        IV["InheritanceVertex"]
        IG["InheritanceGraph"]
    end

    CI -->|Wrapped by| IV
    IV -->|Indexed in| IG
    IG -->|Queries| IV
    IV -->|Checks overrides| MB
```

Sources:
- [recaf-core/src/main/java/software/coley/recaf/services/inheritance/InheritanceGraph.java:48-79]()
- [recaf-core/src/main/java/software/coley/recaf/services/inheritance/InheritanceVertex.java:104-148]()

---

## Integration with UI

Analysis tools are primarily exposed in the UI through specialized panes and the "Summary" view. For example, the `EntryPointSummarizer` uses workspace scanning to identify `main` methods and Android Activities, presenting them as clickable entry points for the user [recaf-ui/src/main/java/software/coley/recaf/services/info/summary/builtin/EntryPointSummarizer.java:51-121]().

Sources:
- [recaf-ui/src/main/java/software/coley/recaf/services/info/summary/builtin/EntryPointSummarizer.java:83-101]()
- [recaf-core/src/main/java/software/coley/recaf/services/search/SearchService.java:118-142]()

---

# Page: Call Graph Analysis

# Call Graph Analysis

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [recaf-core/src/main/java/software/coley/recaf/services/callgraph/CallGraph.java](recaf-core/src/main/java/software/coley/recaf/services/callgraph/CallGraph.java)
- [recaf-core/src/main/java/software/coley/recaf/services/callgraph/CallGraphUpdater.java](recaf-core/src/main/java/software/coley/recaf/services/callgraph/CallGraphUpdater.java)
- [recaf-core/src/main/java/software/coley/recaf/services/callgraph/MethodVertex.java](recaf-core/src/main/java/software/coley/recaf/services/callgraph/MethodVertex.java)
- [recaf-core/src/main/java/software/coley/recaf/services/callgraph/MutableMethodVertex.java](recaf-core/src/main/java/software/coley/recaf/services/callgraph/MutableMethodVertex.java)
- [recaf-core/src/main/java/software/coley/recaf/services/compile/VirtualFileManager.java](recaf-core/src/main/java/software/coley/recaf/services/compile/VirtualFileManager.java)
- [recaf-core/src/main/java/software/coley/recaf/services/decompile/vineflower/ClassSource.java](recaf-core/src/main/java/software/coley/recaf/services/decompile/vineflower/ClassSource.java)
- [recaf-core/src/main/java/software/coley/recaf/services/decompile/vineflower/LibrarySource.java](recaf-core/src/main/java/software/coley/recaf/services/decompile/vineflower/LibrarySource.java)
- [recaf-core/src/main/java/software/coley/recaf/services/decompile/vineflower/VineflowerDecompiler.java](recaf-core/src/main/java/software/coley/recaf/services/decompile/vineflower/VineflowerDecompiler.java)
- [recaf-core/src/main/java/software/coley/recaf/services/decompile/vineflower/WorkspaceEntriesCache.java](recaf-core/src/main/java/software/coley/recaf/services/decompile/vineflower/WorkspaceEntriesCache.java)
- [recaf-core/src/main/java/software/coley/recaf/services/mapping/gen/MappingGenerator.java](recaf-core/src/main/java/software/coley/recaf/services/mapping/gen/MappingGenerator.java)
- [recaf-core/src/main/java/software/coley/recaf/services/phantom/JPhantomGenerator.java](recaf-core/src/main/java/software/coley/recaf/services/phantom/JPhantomGenerator.java)
- [recaf-core/src/main/java/software/coley/recaf/services/workspace/processors/ThrowablePropertyAssigningProcessor.java](recaf-core/src/main/java/software/coley/recaf/services/workspace/processors/ThrowablePropertyAssigningProcessor.java)
- [recaf-core/src/test/java/software/coley/recaf/services/callgraph/CallGraphTest.java](recaf-core/src/test/java/software/coley/recaf/services/callgraph/CallGraphTest.java)
- [recaf-ui/src/main/java/software/coley/recaf/services/cell/context/BasicClassContextMenuProviderFactory.java](recaf-ui/src/main/java/software/coley/recaf/services/cell/context/BasicClassContextMenuProviderFactory.java)
- [recaf-ui/src/main/java/software/coley/recaf/services/cell/context/BasicFieldContextMenuProviderFactory.java](recaf-ui/src/main/java/software/coley/recaf/services/cell/context/BasicFieldContextMenuProviderFactory.java)
- [recaf-ui/src/main/java/software/coley/recaf/services/cell/context/BasicMethodContextMenuProviderFactory.java](recaf-ui/src/main/java/software/coley/recaf/services/cell/context/BasicMethodContextMenuProviderFactory.java)
- [recaf-ui/src/main/java/software/coley/recaf/services/navigation/Actions.java](recaf-ui/src/main/java/software/coley/recaf/services/navigation/Actions.java)
- [recaf-ui/src/main/java/software/coley/recaf/ui/control/graph/MethodCallGraphTreePane.java](recaf-ui/src/main/java/software/coley/recaf/ui/control/graph/MethodCallGraphTreePane.java)
- [recaf-ui/src/main/java/software/coley/recaf/ui/control/graph/MethodCallGraphTreesPane.java](recaf-ui/src/main/java/software/coley/recaf/ui/control/graph/MethodCallGraphTreesPane.java)
- [recaf-ui/src/main/java/software/coley/recaf/ui/pane/search/SearchContextSource.java](recaf-ui/src/main/java/software/coley/recaf/ui/pane/search/SearchContextSource.java)
- [recaf-ui/src/main/resources/style/recaf.css](recaf-ui/src/main/resources/style/recaf.css)

</details>



This page explains how Recaf's call graph analysis system works, which enables users to visualize and navigate method call relationships in Java and Android applications. The call graph is a key feature within Recaf's navigation tools that helps users understand dependencies between methods and trace execution paths through an application.

## Core Concepts

The call graph represents methods as vertices (nodes) and method calls as directed edges (connections) between these vertices. This allows users to:

1. View methods called by a specific method (outbound calls).
2. View methods that call a specific method (inbound calls).
3. Navigate between related methods by clicking on them.

The call graph is dynamically built by analyzing bytecode instructions, particularly focusing on method invocation instructions across JVM and Android environments.

Sources: [recaf-core/src/main/java/software/coley/recaf/services/callgraph/CallGraph.java:28-34]()

## System Architecture

The call graph system consists of several key components that work together to create and display method call relationships:

### Logic Space to Code Space Mapping
The following diagram maps high-level call graph concepts to their specific implementation classes in the Recaf codebase.

```mermaid
classDiagram
    direction TB
    class CallGraph["CallGraph (Logic: The Graph)"] {
        [recaf-core] software.coley.recaf.services.callgraph.CallGraph
    }
    class CallGraphUpdater["CallGraphUpdater (Logic: Incremental Builder)"] {
        [recaf-core] software.coley.recaf.services.callgraph.CallGraphUpdater
    }
    class MethodVertex["MethodVertex (Logic: Immutable Node)"] {
        [recaf-core] software.coley.recaf.services.callgraph.MethodVertex
    }
    class MutableMethodVertex["MutableMethodVertex (Logic: Mutable Node)"] {
        [recaf-core] software.coley.recaf.services.callgraph.MutableMethodVertex
    }
    class MethodCallGraphTreesPane["MethodCallGraphTreesPane (Logic: UI Root)"] {
        [recaf-ui] software.coley.recaf.ui.control.graph.MethodCallGraphTreesPane
    }

    CallGraph o-- CallGraphUpdater : "delegates updates to"
    CallGraphUpdater o-- MutableMethodVertex : "manages"
    MutableMethodVertex --|> MethodVertex : "implements"
    MethodCallGraphTreesPane --> CallGraph : "queries data from"
```
Sources:
- [recaf-core/src/main/java/software/coley/recaf/services/callgraph/CallGraph.java:35-51]()
- [recaf-core/src/main/java/software/coley/recaf/services/callgraph/CallGraphUpdater.java:1-20]()
- [recaf-core/src/main/java/software/coley/recaf/services/callgraph/MethodVertex.java:1-15]()
- [recaf-ui/src/main/java/software/coley/recaf/ui/control/graph/MethodCallGraphTreesPane.java:1-25]()

### Component Responsibilities
| Class | Responsibility |
| :--- | :--- |
| `CallGraph` | Main entry point for the graph. Manages the `isReady` state and coordinates with workspace listeners. [recaf-core/src/main/java/software/coley/recaf/services/callgraph/CallGraph.java:35-51]() |
| `CallGraphUpdater` | Handles the heavy lifting of visiting classes, parsing instructions, and updating the internal maps of vertices. [recaf-core/src/main/java/software/coley/recaf/services/callgraph/CallGraphUpdater.java:1-20]() |
| `MethodVertex` | Interface for a node in the graph. Provides access to `getCalls()` (outbound) and `getCallers()` (inbound). [recaf-core/src/main/java/software/coley/recaf/services/callgraph/MethodVertex.java:1-15]() |
| `MutableMethodVertex` | Implementation of `MethodVertex` used during the building phase to link callers and callees. [recaf-core/src/main/java/software/coley/recaf/services/callgraph/MutableMethodVertex.java:1-10]() |
| `MethodCallGraphTreesPane` | JavaFX component that renders the call graph as a tree structure for UI navigation. [recaf-ui/src/main/java/software/coley/recaf/ui/control/graph/MethodCallGraphTreesPane.java:66-66]() |

## Graph Building and Lifecycle

The call graph is initialized asynchronously when a workspace is opened or when the service is first accessed.

### Data Flow Diagram
This diagram illustrates how bytecode information flows from a workspace into the call graph structure.

```mermaid
flowchart LR
    subgraph WorkspaceSpace ["Workspace Space"]
        JvmClass["JvmClassInfo"]
        AndroidClass["AndroidClassInfo"]
    end

    subgraph AnalysisSpace ["Analysis Space"]
        Updater["CallGraphUpdater"]
        Vertex["MutableMethodVertex"]
    end

    subgraph UISpace ["UI Space"]
        TreesPane["MethodCallGraphTreesPane"]
    end

    JvmClass -- "visitClass(cls)" --> Updater
    AndroidClass -- "visitClass(cls)" --> Updater
    Updater -- "Link instructions" --> Vertex
    Vertex -- "getCalls() / getCallers()" --> TreesPane
```
Sources:
- [recaf-core/src/main/java/software/coley/recaf/services/callgraph/CallGraph.java:94-113]()
- [recaf-core/src/main/java/software/coley/recaf/services/callgraph/CallGraphUpdater.java:1-20]()

### Initialization
When `initialize()` is called, the `CallGraph` registers a `ListenerHost` to the workspace. This listener monitors for new, updated, or removed classes to keep the graph in sync with the workspace state.
[recaf-core/src/main/java/software/coley/recaf/services/callgraph/CallGraph.java:94-113]()

1. **Initial Scan**: The graph performs an async scan of all existing resources in the workspace using a dedicated thread pool. [recaf-core/src/main/java/software/coley/recaf/services/callgraph/CallGraph.java:102-105]()
2. **Instruction Analysis**: `CallGraphUpdater` visits each method's bytecode. It identifies call sites and maps them to target `MethodVertex` instances.
3. **Ready State**: Once the initial scan is complete, the `isReady` observable boolean is set to `true`. [recaf-core/src/main/java/software/coley/recaf/services/callgraph/CallGraph.java:107-107]()

### Handling Unresolved Calls
If a method calls a class that is not currently in the workspace, the `CallGraphUpdater` tracks these as "unresolved declarations". If the missing class is later added to the workspace, the `ListenerHost` triggers an update that resolves these pending edges.
[recaf-core/src/main/java/software/coley/recaf/services/callgraph/CallGraph.java:143-150]()

## UI Integration

The primary way users interact with the call graph is through the context menu on methods.

### Opening the Graph
The `Actions` service provides the `openMethodCallGraphTree` function, which is typically invoked from the `BasicMethodContextMenuProviderFactory`.
[recaf-ui/src/main/java/software/coley/recaf/services/cell/context/BasicMethodContextMenuProviderFactory.java:116-117]()

### The MethodCallGraphTreesPane
This pane displays the graph using a tree-based navigation system.
- **Inbound Tree**: Shows all methods that call the target method.
- **Outbound Tree**: Shows all methods that the target method calls.

The UI is updated via the `Actions` service, which handles docking the pane into the Recaf layout.
[recaf-ui/src/main/java/software/coley/recaf/services/navigation/Actions.java:66-66]()

## Implementation Details

### CallGraph.java
The `CallGraph` class manages the lifecycle and provides access to vertices.
- `getVertex(MethodMember method)`: Retrieves the vertex for a specific method. [recaf-core/src/main/java/software/coley/recaf/services/callgraph/CallGraph.java:87-89]()
- `getClassMethodsContainer(ClassInfo classInfo)`: Returns a container for all method vertices within a class. [recaf-core/src/main/java/software/coley/recaf/services/callgraph/CallGraph.java:75-77]()

### CallGraphUpdater.java
This class maintains the internal mapping and performs the actual graph modification. It uses `visitClass(ClassInfo)` and `removeClass(ClassInfo)` to update the graph as the workspace evolves.
[recaf-core/src/main/java/software/coley/recaf/services/callgraph/CallGraph.java:165-195]()

### Testing the Graph
The `CallGraphTest` class demonstrates the resolution of calls, including complex scenarios like:
- **Unresolved Calls**: Verifying that calls to missing classes are recorded and then resolved once the class is added. [recaf-core/src/test/java/software/coley/recaf/services/callgraph/CallGraphTest.java:89-112]()
- **Class Updates**: Ensuring that when a class is modified (e.g., a method is removed), the graph correctly reflects the loss of that vertex and its associated edges. [recaf-core/src/test/java/software/coley/recaf/services/callgraph/CallGraphTest.java:131-137]()

Sources:
- [recaf-core/src/main/java/software/coley/recaf/services/callgraph/CallGraph.java:1-197]()
- [recaf-core/src/test/java/software/coley/recaf/services/callgraph/CallGraphTest.java:41-141]()
- [recaf-ui/src/main/java/software/coley/recaf/services/cell/context/BasicMethodContextMenuProviderFactory.java:43-118]()

---

# Page: Navigation and Search

# Navigation and Search

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [recaf-core/src/main/java/software/coley/recaf/services/search/CancellableSearchFeedback.java](recaf-core/src/main/java/software/coley/recaf/services/search/CancellableSearchFeedback.java)
- [recaf-core/src/main/java/software/coley/recaf/services/search/SearchFeedback.java](recaf-core/src/main/java/software/coley/recaf/services/search/SearchFeedback.java)
- [recaf-core/src/main/java/software/coley/recaf/services/search/SearchService.java](recaf-core/src/main/java/software/coley/recaf/services/search/SearchService.java)
- [recaf-core/src/main/java/software/coley/recaf/services/search/match/NumberPredicateProvider.java](recaf-core/src/main/java/software/coley/recaf/services/search/match/NumberPredicateProvider.java)
- [recaf-core/src/main/java/software/coley/recaf/services/search/query/DeclarationQuery.java](recaf-core/src/main/java/software/coley/recaf/services/search/query/DeclarationQuery.java)
- [recaf-core/src/main/java/software/coley/recaf/services/search/query/ReferenceQuery.java](recaf-core/src/main/java/software/coley/recaf/services/search/query/ReferenceQuery.java)
- [recaf-core/src/main/java/software/coley/recaf/services/transform/CancellableTransformationFeedback.java](recaf-core/src/main/java/software/coley/recaf/services/transform/CancellableTransformationFeedback.java)
- [recaf-core/src/main/java/software/coley/recaf/services/transform/TransformationFeedback.java](recaf-core/src/main/java/software/coley/recaf/services/transform/TransformationFeedback.java)
- [recaf-ui/src/main/java/software/coley/recaf/services/info/summary/builtin/EntryPointSummarizer.java](recaf-ui/src/main/java/software/coley/recaf/services/info/summary/builtin/EntryPointSummarizer.java)
- [recaf-ui/src/main/java/software/coley/recaf/ui/pane/search/AbstractMemberSearchPane.java](recaf-ui/src/main/java/software/coley/recaf/ui/pane/search/AbstractMemberSearchPane.java)
- [recaf-ui/src/main/java/software/coley/recaf/ui/pane/search/AbstractSearchPane.java](recaf-ui/src/main/java/software/coley/recaf/ui/pane/search/AbstractSearchPane.java)
- [recaf-ui/src/main/java/software/coley/recaf/ui/pane/search/ClassReferenceSearchPane.java](recaf-ui/src/main/java/software/coley/recaf/ui/pane/search/ClassReferenceSearchPane.java)
- [recaf-ui/src/main/java/software/coley/recaf/ui/pane/search/MemberReferenceSearchPane.java](recaf-ui/src/main/java/software/coley/recaf/ui/pane/search/MemberReferenceSearchPane.java)
- [recaf-ui/src/main/java/software/coley/recaf/ui/pane/search/NumberSearchPane.java](recaf-ui/src/main/java/software/coley/recaf/ui/pane/search/NumberSearchPane.java)
- [recaf-ui/src/main/java/software/coley/recaf/ui/pane/search/SearchOptions.java](recaf-ui/src/main/java/software/coley/recaf/ui/pane/search/SearchOptions.java)
- [recaf-ui/src/main/java/software/coley/recaf/ui/pane/search/StringSearchPane.java](recaf-ui/src/main/java/software/coley/recaf/ui/pane/search/StringSearchPane.java)
- [recaf-ui/src/test/java/software/coley/recaf/services/script/ScriptRunControllerTest.java](recaf-ui/src/test/java/software/coley/recaf/services/script/ScriptRunControllerTest.java)

</details>



This page details the navigation and search capabilities in Recaf, focusing on the `SearchService`, its underlying query model, and the user interface components that facilitate efficient code exploration.

## Overview

Recaf's search system is designed to handle large-scale workspaces by leveraging multi-threaded scanning and a modular query architecture. The system is split between `recaf-core`, which handles the search logic and data processing, and `recaf-ui`, which provides the interactive panes and result visualization.

## Search Service Architecture

The `SearchService` is the central entry point for all global search operations. It utilizes a visitor-based pattern to scan classes (JVM and Android) and files within a `Workspace`.

### Search Execution Flow

When a search is initiated, the `SearchService` performs the following steps:
1. **Query Translation**: Queries (e.g., `StringQuery`, `ReferenceQuery`) provide specialized visitors (`JvmClassSearchVisitor`, `AndroidClassSearchVisitor`, `FileSearchVisitor`) [recaf-core/src/main/java/software/coley/recaf/services/search/SearchService.java:124-134]().
2. **Resource Iteration**: The service iterates through all resources in the workspace, including embedded resources [recaf-core/src/main/java/software/coley/recaf/services/search/SearchService.java:139-141]().
3. **Parallel Processing**: It uses a fixed thread pool to process classes and files concurrently [recaf-core/src/main/java/software/coley/recaf/services/search/SearchService.java:137-142]().
4. **Feedback & Filtering**: The `SearchFeedback` interface allows for early cancellation and result filtering [recaf-core/src/main/java/software/coley/recaf/services/search/SearchFeedback.java:19-77]().

### Data Flow Diagram

The following diagram bridges the user-facing search request to the core execution logic.

```mermaid
graph TD
    subgraph "recaf-ui (Natural Language Space)"
        UI_Input["User Input (String/Number/Ref)"]
        SearchPane["AbstractSearchPane Implementation"]
        BuildQuery["buildQuery()"]
    end

    subgraph "recaf-core (Code Entity Space)"
        Svc["SearchService"]
        QueryObj["Query (e.g., ReferenceQuery)"]
        Visitor["SearchVisitor (ASM/Dex)"]
        Feedback["SearchFeedback"]
        Results["Results Object"]
    end

    UI_Input --> SearchPane
    SearchPane --> BuildQuery
    BuildQuery --> |"Instantiates"| QueryObj
    SearchPane --> |"Calls search(workspace, query)"| Svc
    Svc --> |"Requests visitor"| QueryObj
    QueryObj --> |"Returns"| Visitor
    Svc --> |"Executes with"| Feedback
    Visitor --> |"Populates"| Results
    Results --> |"Displayed in"| SearchPane
```

Sources: [recaf-core/src/main/java/software/coley/recaf/services/search/SearchService.java:74-148](), [recaf-ui/src/main/java/software/coley/recaf/ui/pane/search/AbstractSearchPane.java:237-259]()

## Search Queries

Queries define the criteria for finding specific bytecode or file elements.

| Query Class | Purpose | Implementation Detail |
| :--- | :--- | :--- |
| `StringQuery` | Finds string literals. | Uses `StringPredicate` to match against constant pool or instructions [recaf-ui/src/main/java/software/coley/recaf/ui/pane/search/StringSearchPane.java:111-129](). |
| `NumberQuery` | Finds numeric constants. | Uses `NumberPredicate` to match `int`, `long`, `float`, and `double` values [recaf-ui/src/main/java/software/coley/recaf/ui/pane/search/NumberSearchPane.java:118-132](). |
| `ReferenceQuery` | Finds usages of types or members. | Scans instructions (e.g., `FieldInsnNode`, `MethodInsnNode`), signatures, and annotations [recaf-core/src/main/java/software/coley/recaf/services/search/query/ReferenceQuery.java:89-132](). |
| `DeclarationQuery` | Finds where elements are defined. | Scans class structures for matching names and descriptors. |

### Reference Search Logic
`ReferenceQuery` is particularly complex as it must handle both JVM (ASM) and Android (Dex) bytecode. It can be configured for "Class only" searches or "Member" searches [recaf-core/src/main/java/software/coley/recaf/services/search/query/ReferenceQuery.java:101-132](). It checks for matches in:
- Instruction operands (LDC, Invoke, Field access) [recaf-core/src/main/java/software/coley/recaf/services/search/query/ReferenceQuery.java:41-55]().
- Class inheritance and interfaces.
- Method/Field descriptors and signatures.
- Annotation values [recaf-core/src/main/java/software/coley/recaf/services/search/query/ReferenceQuery.java:61-63]().

Sources: [recaf-core/src/main/java/software/coley/recaf/services/search/query/ReferenceQuery.java:89-150](), [recaf-ui/src/main/java/software/coley/recaf/ui/pane/search/NumberSearchPane.java:118-132]()

## Search UI Panes

The search UI is built upon `AbstractSearchPane`, which provides a standardized layout: an input area at the top and a live-updating results tree at the center [recaf-ui/src/main/java/software/coley/recaf/ui/pane/search/AbstractSearchPane.java:136-150]().

### Common Components
- **Live Results Tree**: A `PathNodeTree` that displays results as they are found [recaf-ui/src/main/java/software/coley/recaf/ui/pane/search/AbstractSearchPane.java:71-72]().
- **Search Options**: Advanced filtering for including/excluding specific packages or directories [recaf-ui/src/main/java/software/coley/recaf/ui/pane/search/AbstractSearchPane.java:180-189]().
- **Throttling**: UI updates are throttled using `EventStreams` to prevent lag during rapid typing [recaf-ui/src/main/java/software/coley/recaf/ui/pane/search/StringSearchPane.java:80-83]().

### Specialized Panes
- **`StringSearchPane`**: Allows choosing matching modes (Contains, Regex, etc.) via `StringPredicateProvider` [recaf-ui/src/main/java/software/coley/recaf/ui/pane/search/StringSearchPane.java:60-66]().
- **`NumberSearchPane`**: Supports different numeric types (`Integer`, `Long`, etc.) and comparison operators [recaf-ui/src/main/java/software/coley/recaf/ui/pane/search/NumberSearchPane.java:46-48]().
- **`MemberReferenceSearchPane`**: Provides fields for Owner, Name, and Descriptor matching [recaf-ui/src/main/java/software/coley/recaf/ui/pane/search/MemberReferenceSearchPane.java:33-39]().

Sources: [recaf-ui/src/main/java/software/coley/recaf/ui/pane/search/AbstractSearchPane.java:64-102](), [recaf-ui/src/main/java/software/coley/recaf/ui/pane/search/StringSearchPane.java:45-86]()

## Quick Navigation

The Quick Navigation system (accessed via `Ctrl+G`) provides a high-speed alternative to global search for known entities.

### Integration with Actions
Navigation is often powered by the `Actions` service, which handles the logic for "jumping" to a specific `PathNode`.

```mermaid
graph LR
    subgraph "Navigation Trigger"
        QuickNav["QuickNavWindow"]
        Summary["EntryPointSummarizer"]
        SearchTree["Search Results Tree"]
    end

    subgraph "Action Logic"
        Actions["Actions Service"]
        Goto["gotoDeclaration()"]
    end

    subgraph "Target"
        Editor["Class/File Editor"]
    end

    QuickNav --> Actions
    Summary --> |"Mouse Click"| Actions
    SearchTree --> |"Double Click"| Actions
    Actions --> Goto
    Goto --> Editor
```

### Entry Point Summarizer
The `EntryPointSummarizer` is a specialized navigation tool that scans for application entry points (e.g., `main` methods in JVM, or Activities in `AndroidManifest.xml`) and provides direct links to them in the resource summary view [recaf-ui/src/main/java/software/coley/recaf/services/info/summary/builtin/EntryPointSummarizer.java:51-123]().

Sources: [recaf-ui/src/main/java/software/coley/recaf/services/info/summary/builtin/EntryPointSummarizer.java:85-118](), [recaf-ui/src/main/java/software/coley/recaf/ui/pane/search/AbstractSearchPane.java:31-32]()

## Feedback and Cancellation

Search operations are asynchronous and can be cancelled by the user via the UI.

- **`SearchFeedback`**: Interface used by the core to check if it should stop processing [recaf-core/src/main/java/software/coley/recaf/services/search/SearchFeedback.java:19-32]().
- **`CancellableSearchFeedback`**: A concrete implementation that holds a `cancelled` volatile flag [recaf-core/src/main/java/software/coley/recaf/services/search/CancellableSearchFeedback.java:8-22]().
- **UI Integration**: `AbstractSearchPane` manages the `lastSearchFeedback` and calls `cancel()` when a new search starts or the pane is closed [recaf-ui/src/main/java/software/coley/recaf/ui/pane/search/AbstractSearchPane.java:237-241]().

Sources: [recaf-core/src/main/java/software/coley/recaf/services/search/CancellableSearchFeedback.java:8-22](), [recaf-ui/src/main/java/software/coley/recaf/ui/pane/search/AbstractSearchPane.java:237-259]()

---

# Page: Decompiler System

# Decompiler System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [recaf-core/src/main/java/software/coley/recaf/config/BasicConfigContainer.java](recaf-core/src/main/java/software/coley/recaf/config/BasicConfigContainer.java)
- [recaf-core/src/main/java/software/coley/recaf/services/callgraph/CallGraph.java](recaf-core/src/main/java/software/coley/recaf/services/callgraph/CallGraph.java)
- [recaf-core/src/main/java/software/coley/recaf/services/compile/VirtualFileManager.java](recaf-core/src/main/java/software/coley/recaf/services/compile/VirtualFileManager.java)
- [recaf-core/src/main/java/software/coley/recaf/services/decompile/AbstractDecompiler.java](recaf-core/src/main/java/software/coley/recaf/services/decompile/AbstractDecompiler.java)
- [recaf-core/src/main/java/software/coley/recaf/services/decompile/AbstractJvmDecompiler.java](recaf-core/src/main/java/software/coley/recaf/services/decompile/AbstractJvmDecompiler.java)
- [recaf-core/src/main/java/software/coley/recaf/services/decompile/BaseDecompilerConfig.java](recaf-core/src/main/java/software/coley/recaf/services/decompile/BaseDecompilerConfig.java)
- [recaf-core/src/main/java/software/coley/recaf/services/decompile/DecompileResult.java](recaf-core/src/main/java/software/coley/recaf/services/decompile/DecompileResult.java)
- [recaf-core/src/main/java/software/coley/recaf/services/decompile/Decompiler.java](recaf-core/src/main/java/software/coley/recaf/services/decompile/Decompiler.java)
- [recaf-core/src/main/java/software/coley/recaf/services/decompile/DecompilerManager.java](recaf-core/src/main/java/software/coley/recaf/services/decompile/DecompilerManager.java)
- [recaf-core/src/main/java/software/coley/recaf/services/decompile/DecompilerManagerConfig.java](recaf-core/src/main/java/software/coley/recaf/services/decompile/DecompilerManagerConfig.java)
- [recaf-core/src/main/java/software/coley/recaf/services/decompile/JvmDecompiler.java](recaf-core/src/main/java/software/coley/recaf/services/decompile/JvmDecompiler.java)
- [recaf-core/src/main/java/software/coley/recaf/services/decompile/NoopDecompilerConfig.java](recaf-core/src/main/java/software/coley/recaf/services/decompile/NoopDecompilerConfig.java)
- [recaf-core/src/main/java/software/coley/recaf/services/decompile/cfr/CfrConfig.java](recaf-core/src/main/java/software/coley/recaf/services/decompile/cfr/CfrConfig.java)
- [recaf-core/src/main/java/software/coley/recaf/services/decompile/cfr/ClassSource.java](recaf-core/src/main/java/software/coley/recaf/services/decompile/cfr/ClassSource.java)
- [recaf-core/src/main/java/software/coley/recaf/services/decompile/cfr/SinkFactoryImpl.java](recaf-core/src/main/java/software/coley/recaf/services/decompile/cfr/SinkFactoryImpl.java)
- [recaf-core/src/main/java/software/coley/recaf/services/decompile/fallback/FallbackDecompiler.java](recaf-core/src/main/java/software/coley/recaf/services/decompile/fallback/FallbackDecompiler.java)
- [recaf-core/src/main/java/software/coley/recaf/services/decompile/fallback/print/MethodPrinter.java](recaf-core/src/main/java/software/coley/recaf/services/decompile/fallback/print/MethodPrinter.java)
- [recaf-core/src/main/java/software/coley/recaf/services/decompile/fallback/print/PrintUtils.java](recaf-core/src/main/java/software/coley/recaf/services/decompile/fallback/print/PrintUtils.java)
- [recaf-core/src/main/java/software/coley/recaf/services/decompile/fallback/print/Printer.java](recaf-core/src/main/java/software/coley/recaf/services/decompile/fallback/print/Printer.java)
- [recaf-core/src/main/java/software/coley/recaf/services/decompile/filter/JvmBytecodeFilter.java](recaf-core/src/main/java/software/coley/recaf/services/decompile/filter/JvmBytecodeFilter.java)
- [recaf-core/src/main/java/software/coley/recaf/services/decompile/filter/OutputTextFilter.java](recaf-core/src/main/java/software/coley/recaf/services/decompile/filter/OutputTextFilter.java)
- [recaf-core/src/main/java/software/coley/recaf/services/decompile/procyon/ProcyonConfig.java](recaf-core/src/main/java/software/coley/recaf/services/decompile/procyon/ProcyonConfig.java)
- [recaf-core/src/main/java/software/coley/recaf/services/decompile/procyon/ProcyonDecompiler.java](recaf-core/src/main/java/software/coley/recaf/services/decompile/procyon/ProcyonDecompiler.java)
- [recaf-core/src/main/java/software/coley/recaf/services/decompile/vineflower/BaseSource.java](recaf-core/src/main/java/software/coley/recaf/services/decompile/vineflower/BaseSource.java)
- [recaf-core/src/main/java/software/coley/recaf/services/decompile/vineflower/ClassSource.java](recaf-core/src/main/java/software/coley/recaf/services/decompile/vineflower/ClassSource.java)
- [recaf-core/src/main/java/software/coley/recaf/services/decompile/vineflower/DecompiledOutputSink.java](recaf-core/src/main/java/software/coley/recaf/services/decompile/vineflower/DecompiledOutputSink.java)
- [recaf-core/src/main/java/software/coley/recaf/services/decompile/vineflower/DummyResultSaver.java](recaf-core/src/main/java/software/coley/recaf/services/decompile/vineflower/DummyResultSaver.java)
- [recaf-core/src/main/java/software/coley/recaf/services/decompile/vineflower/LibrarySource.java](recaf-core/src/main/java/software/coley/recaf/services/decompile/vineflower/LibrarySource.java)
- [recaf-core/src/main/java/software/coley/recaf/services/decompile/vineflower/VineflowerConfig.java](recaf-core/src/main/java/software/coley/recaf/services/decompile/vineflower/VineflowerConfig.java)
- [recaf-core/src/main/java/software/coley/recaf/services/decompile/vineflower/VineflowerDecompiler.java](recaf-core/src/main/java/software/coley/recaf/services/decompile/vineflower/VineflowerDecompiler.java)
- [recaf-core/src/main/java/software/coley/recaf/services/decompile/vineflower/VineflowerLogger.java](recaf-core/src/main/java/software/coley/recaf/services/decompile/vineflower/VineflowerLogger.java)
- [recaf-core/src/main/java/software/coley/recaf/services/decompile/vineflower/WorkspaceEntriesCache.java](recaf-core/src/main/java/software/coley/recaf/services/decompile/vineflower/WorkspaceEntriesCache.java)
- [recaf-core/src/main/java/software/coley/recaf/services/mapping/gen/MappingGenerator.java](recaf-core/src/main/java/software/coley/recaf/services/mapping/gen/MappingGenerator.java)
- [recaf-core/src/main/java/software/coley/recaf/services/phantom/JPhantomGenerator.java](recaf-core/src/main/java/software/coley/recaf/services/phantom/JPhantomGenerator.java)
- [recaf-core/src/main/java/software/coley/recaf/services/workspace/processors/ThrowablePropertyAssigningProcessor.java](recaf-core/src/main/java/software/coley/recaf/services/workspace/processors/ThrowablePropertyAssigningProcessor.java)
- [recaf-core/src/main/java/software/coley/recaf/util/visitors/BogusNameRemovingVisitor.java](recaf-core/src/main/java/software/coley/recaf/util/visitors/BogusNameRemovingVisitor.java)
- [recaf-core/src/test/java/software/coley/recaf/services/callgraph/CallGraphTest.java](recaf-core/src/test/java/software/coley/recaf/services/callgraph/CallGraphTest.java)
- [recaf-core/src/test/java/software/coley/recaf/services/decompile/DecompileManagerTest.java](recaf-core/src/test/java/software/coley/recaf/services/decompile/DecompileManagerTest.java)
- [recaf-ui/src/main/java/software/coley/recaf/services/config/factories/ProcyonLanguageComponentFactory.java](recaf-ui/src/main/java/software/coley/recaf/services/config/factories/ProcyonLanguageComponentFactory.java)

</details>



The decompiler system in Recaf provides a unified management layer for converting Java bytecode back into readable source code. It supports multiple backend implementations for both JVM and Android classes, featuring a robust filtering pipeline for bytecode pre-processing and text post-processing.

## Decompiler Management

The central coordinator for all decompilation tasks is the `DecompilerManager`. It handles the registration of decompiler implementations, manages the decompilation thread pool, and provides caching logic to avoid redundant computations.

### DecompilerManager Features
*   **Implementation Registry**: Tracks available `JvmDecompiler` and `AndroidDecompiler` instances [recaf-core/src/main/java/software/coley/recaf/services/decompile/DecompilerManager.java:58-59]().
*   **Asynchronous Execution**: Uses a fixed thread pool named `decompilers` to run tasks without blocking the UI [recaf-core/src/main/java/software/coley/recaf/services/decompile/DecompilerManager.java:55]().
*   **Caching**: Stores results in `CachedDecompileProperty`. Caches are invalidated if the decompiler's configuration hash changes [recaf-core/src/main/java/software/coley/recaf/services/decompile/DecompilerManager.java:136-148]().
*   **Preference Tracking**: Maintains observable objects for the user's preferred JVM and Android decompilers [recaf-core/src/main/java/software/coley/recaf/services/decompile/DecompilerManager.java:61-62]().

### Decompilation Data Flow
The following diagram illustrates how a request to decompile a `JvmClassInfo` flows through the system.

**Decompilation Execution Pipeline**
```mermaid
graph TD
    subgraph "Natural Language Space"
        UserRequest["User requests decompile"]
        Preprocessing["Bytecode Cleanup"]
        Postprocessing["Text Filtering"]
    end

    subgraph "Code Entity Space"
        DM["DecompilerManager::decompile"]
        JBF["JvmBytecodeFilter::applyFilters"]
        Backend["JvmDecompiler::decompileInternal"]
        OTF["OutputTextFilter::filter"]
        Cache["CachedDecompileProperty"]
    end

    UserRequest --> DM
    DM --> Cache
    Cache -- "Miss" --> JBF
    JBF --> Backend
    Backend --> OTF
    OTF --> DM
    DM -- "Return Result" --> UserRequest
```
**Sources:** [recaf-core/src/main/java/software/coley/recaf/services/decompile/DecompilerManager.java:117-170](), [recaf-core/src/main/java/software/coley/recaf/services/decompile/AbstractJvmDecompiler.java:44-60]()

## The Decompiler Interface Hierarchy

Recaf uses a structured interface hierarchy to distinguish between general decompilation capabilities and platform-specific (JVM vs Android) requirements.

*   **`Decompiler`**: The base interface providing metadata like `getName()` and `getVersion()` [recaf-core/src/main/java/software/coley/recaf/services/decompile/Decompiler.java:12]().
*   **`JvmDecompiler`**: Extends decompiler for Java Virtual Machine classes, supporting `JvmBytecodeFilter` registrations [recaf-core/src/main/java/software/coley/recaf/services/decompile/JvmDecompiler.java:12]().
*   **`AbstractJvmDecompiler`**: A base implementation that handles the boilerplate of applying bytecode filters before calling the implementation-specific `decompileInternal` method [recaf-core/src/main/java/software/coley/recaf/services/decompile/AbstractJvmDecompiler.java:17-73]().

## Built-in JVM Decompilers

Recaf bundles three primary third-party decompilers and one native fallback.

| Decompiler | Class Name | Description |
| :--- | :--- | :--- |
| **Vineflower** | `VineflowerDecompiler` | A modern fork of Fernflower with improved support for newer Java features [recaf-core/src/main/java/software/coley/recaf/services/decompile/vineflower/VineflowerDecompiler.java:20](). |
| **CFR** | `CfrDecompiler` | Highly capable decompiler known for handling modern Java syntax and obfuscation well [recaf-core/src/main/java/software/coley/recaf/services/decompile/cfr/CfrDecompiler.java:31](). |
| **Procyon** | `ProcyonDecompiler` | Excellent at handling declarations and complex generic signatures [recaf-core/src/main/java/software/coley/recaf/services/decompile/procyon/ProcyonDecompiler.java:27](). |
| **Fallback** | `FallbackDecompiler` | A Recaf-native implementation that prints a pseudo-code representation of the class structure if others fail [recaf-core/src/main/java/software/coley/recaf/services/decompile/fallback/FallbackDecompiler.java:22](). |

### Vineflower Implementation Detail
Vineflower integration uses a `ClassSource` and `LibrarySource` to provide the decompiler with context from the current Recaf `Workspace` [recaf-core/src/main/java/software/coley/recaf/services/decompile/vineflower/VineflowerDecompiler.java:47-49](). It uses a `WorkspaceEntriesCache` to efficiently provide library classes to the decompiler context [recaf-core/src/main/java/software/coley/recaf/services/decompile/vineflower/VineflowerDecompiler.java:25]().

## Filtering System

The system allows for two stages of filtering during the decompilation process.

### 1. JVM Bytecode Filters
These filters modify the class bytecode *before* it is sent to the decompiler backend. This is often used to strip obfuscation that confuses decompilers.
*   **`SyntheticRemovingVisitor`**: Strips synthetic and bridge modifiers [recaf-core/src/main/java/software/coley/recaf/services/decompile/DecompilerManager.java:30]().
*   **`ClassHollowingVisitor`**: Removes method bodies, leaving only signatures [recaf-core/src/main/java/software/coley/recaf/services/decompile/DecompilerManager.java:24]().
*   **`IllegalSignatureRemovingVisitor`**: Removes malformed generic signatures [recaf-core/src/main/java/software/coley/recaf/services/decompile/DecompilerManager.java:27]().

### 2. Output Text Filters
These filters modify the resulting String *after* the decompiler has finished.
*   Registered via `DecompilerManager.addOutputTextFilter(OutputTextFilter)` [recaf-core/src/main/java/software/coley/recaf/services/decompile/DecompilerManager.java:214]().
*   Applied in `AbstractJvmDecompiler.decompile(...)` after successful backend execution [recaf-core/src/main/java/software/coley/recaf/services/decompile/AbstractJvmDecompiler.java:52-57]().

## Configuration
The system configuration is managed by `DecompilerManagerConfig`, which includes settings for preferred decompilers and toggles for various bytecode filters [recaf-core/src/main/java/software/coley/recaf/services/decompile/DecompilerManagerConfig.java:20-36]().

**Decompiler System Entity Map**
```mermaid
classDiagram
    class DecompilerManager {
        <<ApplicationScoped>>
        -Map jvmDecompilers
        -ExecutorService decompileThreadPool
        +decompile(Workspace, JvmClassInfo)
    }
    class JvmDecompiler {
        <<Interface>>
        +decompile(Workspace, JvmClassInfo)
    }
    class AbstractJvmDecompiler {
        <<Abstract>>
        #decompileInternal(Workspace, JvmClassInfo)
    }
    class VineflowerDecompiler {
        -Fernflower fernflower
    }
    class CfrDecompiler {
        -CfrDriver driver
    }
    class DecompilerManagerConfig {
        -ObservableString preferredJvmDecompiler
        -ObservableBoolean cacheDecompilations
    }

    DecompilerManager o-- JvmDecompiler : manages
    DecompilerManager o-- DecompilerManagerConfig : configured by
    JvmDecompiler <|-- AbstractJvmDecompiler
    AbstractJvmDecompiler <|-- VineflowerDecompiler
    AbstractJvmDecompiler <|-- CfrDecompiler
```
**Sources:** [recaf-core/src/main/java/software/coley/recaf/services/decompile/DecompilerManager.java:49-62](), [recaf-core/src/main/java/software/coley/recaf/services/decompile/AbstractJvmDecompiler.java:17](), [recaf-core/src/main/java/software/coley/recaf/services/decompile/vineflower/VineflowerDecompiler.java:20](), [recaf-core/src/main/java/software/coley/recaf/services/decompile/DecompilerManagerConfig.java:20-25]()

---

# Page: Inheritance Graph

# Inheritance Graph

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [recaf-core/src/main/java/software/coley/recaf/Recaf.java](recaf-core/src/main/java/software/coley/recaf/Recaf.java)
- [recaf-core/src/main/java/software/coley/recaf/services/inheritance/ClassPathNodeProvider.java](recaf-core/src/main/java/software/coley/recaf/services/inheritance/ClassPathNodeProvider.java)
- [recaf-core/src/main/java/software/coley/recaf/services/inheritance/InheritanceGraph.java](recaf-core/src/main/java/software/coley/recaf/services/inheritance/InheritanceGraph.java)
- [recaf-core/src/main/java/software/coley/recaf/services/inheritance/InheritanceGraphService.java](recaf-core/src/main/java/software/coley/recaf/services/inheritance/InheritanceGraphService.java)
- [recaf-core/src/main/java/software/coley/recaf/services/inheritance/InheritanceVertex.java](recaf-core/src/main/java/software/coley/recaf/services/inheritance/InheritanceVertex.java)
- [recaf-core/src/main/java/software/coley/recaf/services/workspace/WorkspaceManager.java](recaf-core/src/main/java/software/coley/recaf/services/workspace/WorkspaceManager.java)
- [recaf-core/src/main/java/software/coley/recaf/services/workspace/io/WorkspaceExporter.java](recaf-core/src/main/java/software/coley/recaf/services/workspace/io/WorkspaceExporter.java)
- [recaf-core/src/main/java/software/coley/recaf/workspace/model/Workspace.java](recaf-core/src/main/java/software/coley/recaf/workspace/model/Workspace.java)
- [recaf-core/src/main/java/software/coley/recaf/workspace/model/resource/AgentServerRemoteVmResource.java](recaf-core/src/main/java/software/coley/recaf/workspace/model/resource/AgentServerRemoteVmResource.java)
- [recaf-core/src/main/java/software/coley/recaf/workspace/model/resource/BasicWorkspaceFileResource.java](recaf-core/src/main/java/software/coley/recaf/workspace/model/resource/BasicWorkspaceFileResource.java)
- [recaf-core/src/main/java/software/coley/recaf/workspace/model/resource/WorkspaceDirectoryResourceBuilder.java](recaf-core/src/main/java/software/coley/recaf/workspace/model/resource/WorkspaceDirectoryResourceBuilder.java)
- [recaf-core/src/main/java/software/coley/recaf/workspace/model/resource/WorkspaceFileResourceBuilder.java](recaf-core/src/main/java/software/coley/recaf/workspace/model/resource/WorkspaceFileResourceBuilder.java)
- [recaf-core/src/main/java/software/coley/recaf/workspace/model/resource/WorkspaceResource.java](recaf-core/src/main/java/software/coley/recaf/workspace/model/resource/WorkspaceResource.java)
- [recaf-core/src/test/java/software/coley/recaf/BootstrapTest.java](recaf-core/src/test/java/software/coley/recaf/BootstrapTest.java)
- [recaf-core/src/test/java/software/coley/recaf/services/inheritance/InheritanceAndRenamingTest.java](recaf-core/src/test/java/software/coley/recaf/services/inheritance/InheritanceAndRenamingTest.java)
- [recaf-core/src/test/java/software/coley/recaf/services/inheritance/InheritanceGraphTest.java](recaf-core/src/test/java/software/coley/recaf/services/inheritance/InheritanceGraphTest.java)
- [recaf-core/src/test/java/software/coley/recaf/workspace/model/WorkspaceModelTest.java](recaf-core/src/test/java/software/coley/recaf/workspace/model/WorkspaceModelTest.java)

</details>



The `InheritanceGraph` service provides a navigable model of class hierarchies within a Recaf workspace. It is essential for bytecode analysis tasks such as determining type compatibility, finding common supertypes, and identifying method overrides that cannot be safely renamed during mapping operations.

## Overview

Recaf models inheritance using a vertex-based graph where each class is represented by an `InheritanceVertex`. The graph is bidirectional, allowing traversal from child to parent (superclasses and interfaces) and from parent to child.

The graph is managed by the `InheritanceGraphService` [recaf-core/src/main/java/software/coley/recaf/services/inheritance/InheritanceGraphService.java:24-24](), which ensures that a graph is automatically created and synchronized with the lifecycle of the current workspace [recaf-core/src/main/java/software/coley/recaf/services/inheritance/InheritanceGraphService.java:75-91]().

### Key Features
- **Bidirectional Traversal**: Access parents (super-types) and children (sub-types) of any class [recaf-core/src/main/java/software/coley/recaf/services/inheritance/InheritanceVertex.java:29-36]().
- **Type Analysis**: Implementations for `isAssignableFrom` and `getCommon` (finding the nearest shared super-type) [recaf-core/src/main/java/software/coley/recaf/services/inheritance/InheritanceGraph.java:266-320]().
- **Library Awareness**: Distinguishes between "Primary" classes (editable) and "Library" classes (read-only dependencies) to prevent illegal refactoring of API-defined methods [recaf-core/src/main/java/software/coley/recaf/services/inheritance/InheritanceVertex.java:197-210]().
- **Live Synchronization**: Listens to workspace changes and mapping applications to update the graph in real-time [recaf-core/src/main/java/software/coley/recaf/services/inheritance/InheritanceGraph.java:72-75]().

---

## Implementation Details

The graph is built by scanning all classes in a `Workspace`. It populates a `parentToChild` map to enable downward traversal, while upward traversal is derived from the `superName` and `interfaces` fields within the `ClassInfo` model.

### Data Structures and Flow

The following diagram illustrates how the `InheritanceGraphService` manages the relationship between the Recaf Workspace and the inheritance model.

**Inheritance Service Architecture**
```mermaid
graph TD
    subgraph "Workspace Model"
        W["Workspace"] --> PR["Primary Resource"]
        W --> SR["Supporting Resources"]
        W --> IR["Internal Resources (Runtime)"]
    end

    subgraph "Inheritance Service Space"
        IGS["InheritanceGraphService"] -- "manages" --> IG["InheritanceGraph"]
        IG -- "queries" --> W
        IG -- "contains" --> IV["InheritanceVertex Map"]
        IV -- "wraps" --> CI["ClassInfo"]
    end

    subgraph "Updates"
        ML["MappingListeners"] -- "onMappingApplied" --> IG
        WML["WorkspaceModificationListener"] -- "onClassUpdate" --> IG
    end

    IGS -- "CDI Inject" --> Recaf["Recaf Instance"]
```
Sources: [recaf-core/src/main/java/software/coley/recaf/services/inheritance/InheritanceGraphService.java:24-41](), [recaf-core/src/main/java/software/coley/recaf/services/inheritance/InheritanceGraph.java:60-79]()

### InheritanceVertex

An `InheritanceVertex` is a wrapper around `ClassInfo`. It provides high-level queries about the class's position in the hierarchy:

| Method | Description |
| :--- | :--- |
| `getParents()` | Returns direct super-types (superclass and interfaces) [recaf-core/src/main/java/software/coley/recaf/services/inheritance/InheritanceVertex.java:302-314](). |
| `getChildren()` | Returns direct sub-types [recaf-core/src/main/java/software/coley/recaf/services/inheritance/InheritanceVertex.java:323-333](). |
| `allParents()` | Returns a stream of all transitive super-types [recaf-core/src/main/java/software/coley/recaf/services/inheritance/InheritanceVertex.java:335-341](). |
| `isLibraryMethod(...)` | Checks if a method is defined in a library class in the hierarchy, implying it shouldn't be renamed [recaf-core/src/main/java/software/coley/recaf/services/inheritance/InheritanceVertex.java:197-210](). |

---

## Algorithms

### Type Compatibility (`isAssignableFrom`)

The `isAssignableFrom(parent, child)` method determines if a type `child` can be assigned to a variable of type `parent`. 

1. It retrieves the vertex for the `child` class.
2. It checks if the `parent` name matches the `child` name.
3. It traverses the `allParents()` stream of the child to see if the `parent` name exists in the super-type hierarchy [recaf-core/src/main/java/software/coley/recaf/services/inheritance/InheritanceGraph.java:266-282]().

### Common Supertype (`getCommon`)

Used primarily during stack frame calculation, `getCommon(type1, type2)` finds the nearest shared ancestor.

1. It gathers the full hierarchy (all parents) for both types.
2. It iterates through the hierarchy of `type1` and returns the first type that also exists in the hierarchy of `type2`.
3. If no commonality is found (other than `java/lang/Object`), it returns `java/lang/Object` [recaf-core/src/main/java/software/coley/recaf/services/inheritance/InheritanceGraph.java:292-320]().

---

## Integration with Mapping Operations

The `InheritanceGraph` is a critical consumer of mapping events. When classes are renamed via a `MappingApplier`, the graph must be updated to reflect the new names, or queries using the old names will fail.

**Mapping Update Flow**
```mermaid
sequenceDiagram
    participant MA as MappingApplier
    participant ML as MappingListeners
    participant IG as InheritanceGraph
    participant IV as InheritanceVertex

    MA->>ML: fireMappingApplication(results)
    ML->>IG: onMappingApplied(results)
    Note over IG: refreshChildLookup()
    IG->>IG: parentToChild.clear()
    loop For each renamed class
        IG->>IV: clearCachedVertices()
        IG->>IG: stubs.remove(newName)
    end
    IG->>IG: refreshChildLookup()
```
Sources: [recaf-core/src/main/java/software/coley/recaf/services/inheritance/InheritanceGraph.java:491-525](), [recaf-core/src/test/java/software/coley/recaf/services/inheritance/InheritanceAndRenamingTest.java:42-92]()

### Stub Vertices
If a class is referenced as a super-type but is not present in the `Workspace` (including the Java runtime), the graph uses a `STUB` vertex [recaf-core/src/main/java/software/coley/recaf/services/inheritance/InheritanceGraph.java:45-45](). This prevents `NullPointerException` during traversal while signaling that the hierarchy is incomplete.

Sources:
- `InheritanceGraph`: [recaf-core/src/main/java/software/coley/recaf/services/inheritance/InheritanceGraph.java:43-52]()
- `InheritanceGraphService`: [recaf-core/src/main/java/software/coley/recaf/services/inheritance/InheritanceGraphService.java:24-30]()
- `InheritanceVertex`: [recaf-core/src/main/java/software/coley/recaf/services/inheritance/InheritanceVertex.java:29-54]()
- `ClassPathNodeProvider`: [recaf-core/src/main/java/software/coley/recaf/services/inheritance/ClassPathNodeProvider.java:17-17]()

---

# Page: Developer Guide

# Developer Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [recaf-core/src/main/java/software/coley/recaf/plugin/Plugin.java](recaf-core/src/main/java/software/coley/recaf/plugin/Plugin.java)
- [recaf-core/src/main/java/software/coley/recaf/services/comment/ClassComments.java](recaf-core/src/main/java/software/coley/recaf/services/comment/ClassComments.java)
- [recaf-core/src/main/java/software/coley/recaf/services/comment/CommentInsertingVisitor.java](recaf-core/src/main/java/software/coley/recaf/services/comment/CommentInsertingVisitor.java)
- [recaf-core/src/main/java/software/coley/recaf/services/comment/CommentManager.java](recaf-core/src/main/java/software/coley/recaf/services/comment/CommentManager.java)
- [recaf-core/src/main/java/software/coley/recaf/services/comment/DelegatingClassComments.java](recaf-core/src/main/java/software/coley/recaf/services/comment/DelegatingClassComments.java)
- [recaf-core/src/main/java/software/coley/recaf/services/comment/PersistClassComments.java](recaf-core/src/main/java/software/coley/recaf/services/comment/PersistClassComments.java)
- [recaf-core/src/main/java/software/coley/recaf/services/config/ConfigManager.java](recaf-core/src/main/java/software/coley/recaf/services/config/ConfigManager.java)
- [recaf-core/src/main/java/software/coley/recaf/services/mapping/MappingListeners.java](recaf-core/src/main/java/software/coley/recaf/services/mapping/MappingListeners.java)
- [recaf-core/src/main/java/software/coley/recaf/services/plugin/BasicPluginManager.java](recaf-core/src/main/java/software/coley/recaf/services/plugin/BasicPluginManager.java)
- [recaf-core/src/main/java/software/coley/recaf/services/plugin/CdiClassAllocator.java](recaf-core/src/main/java/software/coley/recaf/services/plugin/CdiClassAllocator.java)
- [recaf-core/src/main/java/software/coley/recaf/services/plugin/LoadedPlugin.java](recaf-core/src/main/java/software/coley/recaf/services/plugin/LoadedPlugin.java)
- [recaf-core/src/main/java/software/coley/recaf/services/plugin/PluginClassLoader.java](recaf-core/src/main/java/software/coley/recaf/services/plugin/PluginClassLoader.java)
- [recaf-core/src/main/java/software/coley/recaf/services/plugin/PluginGraph.java](recaf-core/src/main/java/software/coley/recaf/services/plugin/PluginGraph.java)
- [recaf-core/src/main/java/software/coley/recaf/services/plugin/PluginId.java](recaf-core/src/main/java/software/coley/recaf/services/plugin/PluginId.java)
- [recaf-core/src/main/java/software/coley/recaf/services/plugin/PluginManager.java](recaf-core/src/main/java/software/coley/recaf/services/plugin/PluginManager.java)
- [recaf-core/src/main/java/software/coley/recaf/services/plugin/PluginManagerConfig.java](recaf-core/src/main/java/software/coley/recaf/services/plugin/PluginManagerConfig.java)
- [recaf-core/src/main/java/software/coley/recaf/services/script/CancellationSingleton.java](recaf-core/src/main/java/software/coley/recaf/services/script/CancellationSingleton.java)
- [recaf-core/src/main/java/software/coley/recaf/services/script/GenerateResult.java](recaf-core/src/main/java/software/coley/recaf/services/script/GenerateResult.java)
- [recaf-core/src/main/java/software/coley/recaf/services/script/InsertCancelSignalVisitor.java](recaf-core/src/main/java/software/coley/recaf/services/script/InsertCancelSignalVisitor.java)
- [recaf-core/src/main/java/software/coley/recaf/services/script/JavacScriptEngine.java](recaf-core/src/main/java/software/coley/recaf/services/script/JavacScriptEngine.java)
- [recaf-core/src/main/java/software/coley/recaf/services/script/ScriptEngine.java](recaf-core/src/main/java/software/coley/recaf/services/script/ScriptEngine.java)
- [recaf-core/src/main/java/software/coley/recaf/services/script/ScriptResult.java](recaf-core/src/main/java/software/coley/recaf/services/script/ScriptResult.java)
- [recaf-core/src/main/java/software/coley/recaf/services/script/ScriptTemplate.java](recaf-core/src/main/java/software/coley/recaf/services/script/ScriptTemplate.java)
- [recaf-core/src/main/java/software/coley/recaf/util/TestEnvironment.java](recaf-core/src/main/java/software/coley/recaf/util/TestEnvironment.java)
- [recaf-core/src/test/java/software/coley/recaf/services/plugin/PluginManagerTest.java](recaf-core/src/test/java/software/coley/recaf/services/plugin/PluginManagerTest.java)
- [recaf-core/src/test/java/software/coley/recaf/services/script/JavacScriptEngineTest.java](recaf-core/src/test/java/software/coley/recaf/services/script/JavacScriptEngineTest.java)
- [recaf-core/src/testFixtures/java/software/coley/recaf/test/TestBase.java](recaf-core/src/testFixtures/java/software/coley/recaf/test/TestBase.java)
- [recaf-core/src/testFixtures/java/software/coley/recaf/test/TestClassUtils.java](recaf-core/src/testFixtures/java/software/coley/recaf/test/TestClassUtils.java)
- [recaf-core/src/testFixtures/java/software/coley/recaf/test/TestConfigSetup.java](recaf-core/src/testFixtures/java/software/coley/recaf/test/TestConfigSetup.java)
- [recaf-ui/src/main/java/software/coley/recaf/services/script/ScriptRunController.java](recaf-ui/src/main/java/software/coley/recaf/services/script/ScriptRunController.java)
- [recaf-ui/src/main/java/software/coley/recaf/ui/control/ActionButton.java](recaf-ui/src/main/java/software/coley/recaf/ui/control/ActionButton.java)
- [recaf-ui/src/main/java/software/coley/recaf/ui/menubar/ConfigMenu.java](recaf-ui/src/main/java/software/coley/recaf/ui/menubar/ConfigMenu.java)
- [recaf-ui/src/test/java/software/coley/recaf/ui/BaseFxTest.java](recaf-ui/src/test/java/software/coley/recaf/ui/BaseFxTest.java)

</details>



## Purpose and Scope

This guide is intended for developers who want to contribute to or extend the Recaf bytecode editor. It covers the plugin system, scripting engine, CDI architecture, configuration system, and comment/annotation features. For a broader overview of the project architecture and build system, see [Architecture](#1.1).

## Plugin System

Recaf features a robust plugin architecture managed by the `PluginManager` [recaf-core/src/main/java/software/coley/recaf/services/plugin/PluginManager.java:18-104](). Plugins allow for modular extension of Recaf's core and UI capabilities without modifying the main codebase.

### Core Plugin Components

*   **PluginManager**: The central service for loading, unloading, and querying plugins [recaf-core/src/main/java/software/coley/recaf/services/plugin/BasicPluginManager.java:24-103]().
*   **PluginLoader**: Interface for defining how plugins are read from sources. The `ZipPluginLoader` is the default implementation for loading JAR/ZIP-based plugins [recaf-core/src/main/java/software/coley/recaf/services/plugin/zip/ZipPluginLoader.java]().
*   **PluginGraph**: Manages dependency ordering between plugins, ensuring that if Plugin A depends on Plugin B, they are initialized in the correct order [recaf-core/src/main/java/software/coley/recaf/services/plugin/PluginGraph.java]().
*   **CdiClassAllocator**: Integrates the plugin system with Recaf's CDI (Contexts and Dependency Injection) container, allowing plugins to use `@Inject` to access core services [recaf-core/src/main/java/software/coley/recaf/services/plugin/CdiClassAllocator.java:20-57]().

For details on how to write and load a plugin, see [Plugin System](#8.1).

Sources: [recaf-core/src/main/java/software/coley/recaf/services/plugin/PluginManager.java:18-104](), [recaf-core/src/main/java/software/coley/recaf/services/plugin/BasicPluginManager.java:24-103](), [recaf-core/src/main/java/software/coley/recaf/services/plugin/CdiClassAllocator.java:20-57]().

## Scripting Engine

The scripting engine provides a way to automate Recaf tasks using Java syntax. Scripts are compiled on-the-fly using `JavacCompiler` and executed within the application context [recaf-core/src/main/java/software/coley/recaf/services/script/JavacScriptEngine.java:45-134]().

### Scripting Architecture

| Component | Role |
| :--- | :--- |
| `JavacScriptEngine` | Compiles and runs scripts, providing a set of default imports for Recaf services [recaf-core/src/main/java/software/coley/recaf/services/script/JavacScriptEngine.java:51-91](). |
| `ScriptManager` | Manages the lifecycle and storage of script files. |
| `GenerateResult` | Represents the output of a script compilation, including the compiled `Class` and diagnostics [recaf-core/src/main/java/software/coley/recaf/services/script/GenerateResult.java:20-65](). |
| `CancellationSingleton` | Injected into scripts to allow for graceful cancellation via `poll()` calls inserted into loops [recaf-core/src/main/java/software/coley/recaf/services/script/CancellationSingleton.java:15-44](). |

```mermaid
sequenceDiagram
    participant User
    participant JSE as "JavacScriptEngine"
    participant Alloc as "CdiClassAllocator"
    participant Script as "Generated Script"

    User->>JSE: run(scriptSource)
    JSE->>JSE: generate(scriptSource)
    JSE->>Alloc: instance(compiledClass)
    Alloc-->>JSE: scriptInstance
    JSE->>Script: run()
    Note over Script: Best-effort cancellation via poll()
```

For details, see [Scripting Engine](#8.2).

Sources: [recaf-core/src/main/java/software/coley/recaf/services/script/JavacScriptEngine.java:45-134](), [recaf-core/src/main/java/software/coley/recaf/services/script/GenerateResult.java:20-65](), [recaf-core/src/main/java/software/coley/recaf/services/script/CancellationSingleton.java:15-44]().

## Configuration System

Recaf uses a centralized configuration system to manage application settings. The `ConfigManager` tracks `ConfigContainer` instances, which group related `ConfigValue` entries [recaf-core/src/main/java/software/coley/recaf/services/config/ConfigManager.java:56-73]().

### Key Configuration Entities

*   **ConfigManager**: Handles the persistence of settings to disk in JSON format via `GsonProvider` [recaf-core/src/main/java/software/coley/recaf/services/config/ConfigManager.java:83-115]().
*   **ConfigContainer**: A logical group of settings (e.g., "Keybindings", "Decompiler").
*   **ConfigValue**: A single setting with a specific type and default value.
*   **RestoreAwareConfigContainer**: An interface for containers that need to perform actions after their values are loaded from disk [recaf-core/src/main/java/software/coley/recaf/services/config/ConfigManager.java:158-160]().

For details on creating new configuration sections, see [Configuration System](#8.3).

Sources: [recaf-core/src/main/java/software/coley/recaf/services/config/ConfigManager.java:56-161]().

## Comments and Annotations

Recaf supports adding persistent comments to classes, fields, and methods. These comments are managed by the `CommentManager` and are preserved across sessions [recaf-core/src/main/java/software/coley/recaf/services/comment/CommentManager.java:59-80]().

### Comment Integration Logic

Recaf uses a two-stage filter process to display comments in decompiled code:
1.  **JvmBytecodeFilter**: Inserts temporary marker annotations (e.g., `@RecafComment_...`) into the bytecode before it is sent to a decompiler [recaf-core/src/main/java/software/coley/recaf/services/comment/CommentManager.java:83-115]().
2.  **OutputTextFilter**: Replaces these marker annotations in the resulting decompiled text with the actual user-defined comment strings [recaf-core/src/main/java/software/coley/recaf/services/comment/CommentManager.java:116-160]().

```mermaid
graph TD
    subgraph "Comment Processing"
        CM["CommentManager"] -->|Uses| CIV["CommentInsertingVisitor"]
        CIV -->|Annotates| Bytecode["JVM Bytecode"]
        Bytecode -->|Decompile| Text["Decompiled Java"]
        Text -->|Filter| FinalText["Java with Comments"]
    end

    subgraph "Data Storage"
        CM -->|Manages| WC["WorkspaceComments"]
        WC -->|Contains| CC["ClassComments"]
    end
```

For details on the comment system, see [Comments and Annotations](#8.4).

Sources: [recaf-core/src/main/java/software/coley/recaf/services/comment/CommentManager.java:59-160](), [recaf-core/src/main/java/software/coley/recaf/services/comment/CommentInsertingVisitor.java]().

---

# Page: Plugin System

# Plugin System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [recaf-core/src/main/java/software/coley/recaf/plugin/Plugin.java](recaf-core/src/main/java/software/coley/recaf/plugin/Plugin.java)
- [recaf-core/src/main/java/software/coley/recaf/services/plugin/BasicPluginManager.java](recaf-core/src/main/java/software/coley/recaf/services/plugin/BasicPluginManager.java)
- [recaf-core/src/main/java/software/coley/recaf/services/plugin/LoadedPlugin.java](recaf-core/src/main/java/software/coley/recaf/services/plugin/LoadedPlugin.java)
- [recaf-core/src/main/java/software/coley/recaf/services/plugin/PluginClassLoader.java](recaf-core/src/main/java/software/coley/recaf/services/plugin/PluginClassLoader.java)
- [recaf-core/src/main/java/software/coley/recaf/services/plugin/PluginClassLoaderImpl.java](recaf-core/src/main/java/software/coley/recaf/services/plugin/PluginClassLoaderImpl.java)
- [recaf-core/src/main/java/software/coley/recaf/services/plugin/PluginContainerImpl.java](recaf-core/src/main/java/software/coley/recaf/services/plugin/PluginContainerImpl.java)
- [recaf-core/src/main/java/software/coley/recaf/services/plugin/PluginGraph.java](recaf-core/src/main/java/software/coley/recaf/services/plugin/PluginGraph.java)
- [recaf-core/src/main/java/software/coley/recaf/services/plugin/PluginId.java](recaf-core/src/main/java/software/coley/recaf/services/plugin/PluginId.java)
- [recaf-core/src/main/java/software/coley/recaf/services/plugin/PluginManager.java](recaf-core/src/main/java/software/coley/recaf/services/plugin/PluginManager.java)
- [recaf-core/src/main/java/software/coley/recaf/services/plugin/PluginManagerConfig.java](recaf-core/src/main/java/software/coley/recaf/services/plugin/PluginManagerConfig.java)
- [recaf-core/src/main/java/software/coley/recaf/services/plugin/PreparedPlugin.java](recaf-core/src/main/java/software/coley/recaf/services/plugin/PreparedPlugin.java)
- [recaf-core/src/main/java/software/coley/recaf/services/plugin/discovery/DirectoryPluginDiscoverer.java](recaf-core/src/main/java/software/coley/recaf/services/plugin/discovery/DirectoryPluginDiscoverer.java)
- [recaf-core/src/main/java/software/coley/recaf/services/plugin/discovery/PathPluginDiscoverer.java](recaf-core/src/main/java/software/coley/recaf/services/plugin/discovery/PathPluginDiscoverer.java)
- [recaf-core/src/main/java/software/coley/recaf/services/plugin/discovery/PluginDiscoverer.java](recaf-core/src/main/java/software/coley/recaf/services/plugin/discovery/PluginDiscoverer.java)
- [recaf-core/src/main/java/software/coley/recaf/services/plugin/zip/ZipPluginLoader.java](recaf-core/src/main/java/software/coley/recaf/services/plugin/zip/ZipPluginLoader.java)
- [recaf-core/src/main/java/software/coley/recaf/services/plugin/zip/ZipPreparedPlugin.java](recaf-core/src/main/java/software/coley/recaf/services/plugin/zip/ZipPreparedPlugin.java)
- [recaf-core/src/main/java/software/coley/recaf/services/plugin/zip/ZipSource.java](recaf-core/src/main/java/software/coley/recaf/services/plugin/zip/ZipSource.java)
- [recaf-core/src/main/java/software/coley/recaf/util/TestEnvironment.java](recaf-core/src/main/java/software/coley/recaf/util/TestEnvironment.java)
- [recaf-core/src/test/java/software/coley/recaf/services/plugin/PluginManagerTest.java](recaf-core/src/test/java/software/coley/recaf/services/plugin/PluginManagerTest.java)
- [recaf-core/src/testFixtures/java/software/coley/recaf/test/TestBase.java](recaf-core/src/testFixtures/java/software/coley/recaf/test/TestBase.java)
- [recaf-core/src/testFixtures/java/software/coley/recaf/test/TestClassUtils.java](recaf-core/src/testFixtures/java/software/coley/recaf/test/TestClassUtils.java)
- [recaf-core/src/testFixtures/java/software/coley/recaf/test/TestConfigSetup.java](recaf-core/src/testFixtures/java/software/coley/recaf/test/TestConfigSetup.java)
- [recaf-ui/src/test/java/software/coley/recaf/ui/BaseFxTest.java](recaf-ui/src/test/java/software/coley/recaf/ui/BaseFxTest.java)

</details>



The Recaf plugin system provides a modular architecture for extending the editor's functionality. It manages the lifecycle of external code, including discovery, dependency resolution, class loading, and instantiation. The system is built on top of Recaf's CDI (Context and Dependency Injection) environment, allowing plugins to interact with core services seamlessly.

### Core Architecture

The plugin system is centered around the `PluginManager` and its implementation, `BasicPluginManager`. This service handles the registration of loaders and the execution of the plugin discovery and loading pipeline.

#### Plugin Discovery and Loading Flow
The process of bringing a plugin into Recaf involves several stages:
1.  **Discovery**: A `PluginDiscoverer` identifies potential plugin sources (e.g., files in a directory).
2.  **Preparation**: A `PluginLoader` (like `ZipPluginLoader`) inspects the source to validate it and extract metadata (`PluginInfo`).
3.  **Graph Integration**: The `PluginGraph` processes `PreparedPlugin` objects, resolving dependencies and determining load order.
4.  **Allocation**: The `ClassAllocator` (specifically `CdiClassAllocator`) instantiates the plugin class.
5.  **Activation**: The `Plugin.onEnable()` method is called.

**Plugin Loading Sequence**
```mermaid
sequenceDiagram
    participant PM as "BasicPluginManager"
    participant PD as "PluginDiscoverer"
    participant ZL as "ZipPluginLoader"
    participant PG as "PluginGraph"
    participant CA as "CdiClassAllocator"

    PM->>PD: findSources()
    PD-->>PM: List<DiscoveredPluginSource>
    loop For each source
        PM->>ZL: prepare(ByteSource)
        ZL-->>PM: PreparedPlugin
    end
    PM->>PG: apply(List<PreparedPlugin>)
    PG->>PG: Resolve Dependencies
    loop For each plugin in order
        PG->>CA: instance(Class<T>)
        CA-->>PG: Plugin Instance
        PG->>PG: plugin.onEnable()
    end
    PG-->>PM: Collection<PluginContainer>
```
Sources: [recaf-core/src/main/java/software/coley/recaf/services/plugin/BasicPluginManager.java:66-79](), [recaf-core/src/main/java/software/coley/recaf/services/plugin/PluginGraph.java:41-102]()

---

### Key Components

#### PluginManager
The `PluginManager` is the primary entry point for plugin operations. It maintains a collection of `PluginLoader` instances and manages the `PluginGraph`.
*   **Implementation**: `BasicPluginManager` is an `@ApplicationScoped` service [recaf-core/src/main/java/software/coley/recaf/services/plugin/BasicPluginManager.java:24]().
*   **Loading**: It uses `loadPlugins(PluginDiscoverer)` to batch load discovered sources [recaf-core/src/main/java/software/coley/recaf/services/plugin/BasicPluginManager.java:66]().
*   **Management**: It provides methods to retrieve loaded plugins by ID or type [recaf-core/src/main/java/software/coley/recaf/services/plugin/PluginManager.java:36-59]().

#### PluginGraph and Dependency Ordering
The `PluginGraph` manages the relationships between plugins. It ensures that if Plugin B depends on Plugin A, Plugin A is enabled first and disabled last.
*   **Dependency Resolution**: It inspects `PluginInfo` for `dependencies` and `softDependencies` [recaf-core/src/main/java/software/coley/recaf/services/plugin/PluginGraph.java:58-77]().
*   **Unloading**: When a plugin is unloaded, `PluginGraph` recursively identifies and unloads all dependants to prevent class-loading leaks or broken references [recaf-core/src/main/java/software/coley/recaf/services/plugin/PluginGraph.java:154-188]().

#### ZipPluginLoader
The default loader for JAR/ZIP based plugins.
*   **Validation**: It checks for a service entry at `META-INF/services/software.coley.recaf.plugin.Plugin` [recaf-core/src/main/java/software/coley/recaf/services/plugin/zip/ZipPluginLoader.java:144-146]().
*   **Metadata Extraction**: It parses the `@PluginInformation` annotation directly from the class bytecode using `cafedude` to avoid loading the class into the system JVM before necessary [recaf-core/src/main/java/software/coley/recaf/services/plugin/zip/ZipPluginLoader.java:88-108]().

#### PluginClassLoaderImpl
Each plugin is isolated within its own `PluginClassLoaderImpl`. 
*   **Resource Lookup**: It searches the plugin's own `PluginSource` [recaf-core/src/main/java/software/coley/recaf/services/plugin/PluginClassLoaderImpl.java:29-33]().
*   **Dependency Delegation**: If a class is not found locally, it delegates to the class loaders of the plugin's declared dependencies via `graph.getDependencyClassloaders(id)` [recaf-core/src/main/java/software/coley/recaf/services/plugin/PluginClassLoaderImpl.java:85-89]().

Sources: [recaf-core/src/main/java/software/coley/recaf/services/plugin/PluginGraph.java:17-18](), [recaf-core/src/main/java/software/coley/recaf/services/plugin/zip/ZipPluginLoader.java:38](), [recaf-core/src/main/java/software/coley/recaf/services/plugin/PluginClassLoaderImpl.java:16]()

---

### Writing a Plugin

To create a plugin, a class must implement the `Plugin` interface and be annotated with `@PluginInformation`.

**Plugin Structure Requirements**
| Requirement | Description |
| :--- | :--- |
| **Interface** | Must implement `software.coley.recaf.plugin.Plugin` [recaf-core/src/main/java/software/coley/recaf/plugin/Plugin.java:9](). |
| **Annotation** | Must have `@PluginInformation` with `id`, `name`, and `version`. |
| **Service File** | A file at `META-INF/services/software.coley.recaf.plugin.Plugin` containing the FQN of the implementation class [recaf-core/src/main/java/software/coley/recaf/services/plugin/zip/ZipPluginLoader.java:144-146](). |

#### Example Implementation
```java
@PluginInformation(id = "example.plugin", name = "Example", version = "1.0.0")
public class ExamplePlugin implements Plugin {
    @Override
    public void onEnable() {
        // Initialization logic
    }

    @Override
    public void onDisable() {
        // Cleanup logic
    }
}
```

### Class Allocation and CDI
Plugins are instantiated using a `ClassAllocator`. In the standard distribution, `CdiClassAllocator` is used. This allows plugins to use `@Inject` to access Recaf services.

**Component Interaction Map**
```mermaid
graph TD
    subgraph "Plugin System Internal Space"
        BPM["BasicPluginManager"]
        PG["PluginGraph"]
        PCL["PluginClassLoaderImpl"]
        LP["LoadedPlugin"]
    end

    subgraph "Code Entity Space"
        PI["PluginInformation (Annotation)"]
        P["Plugin (Interface)"]
        PC["PluginContainer"]
        ZPL["ZipPluginLoader"]
    end

    BPM -->|"uses"| PG
    BPM -->|"registers"| ZPL
    PG -->|"manages"| LP
    LP -->|"wraps"| PC
    PC -->|"owns"| PCL
    PC -->|"contains"| P
    P -.->|"must have"| PI
```
Sources: [recaf-core/src/main/java/software/coley/recaf/services/plugin/BasicPluginManager.java:31-34](), [recaf-core/src/main/java/software/coley/recaf/services/plugin/PluginGraph.java:41-57](), [recaf-core/src/main/java/software/coley/recaf/plugin/Plugin.java:9]()

---

### Unloading Plugins
Unloading is a multi-step process handled via `PluginUnloader`.
1.  **Dependant Identification**: The system finds all plugins that depend on the target plugin [recaf-core/src/main/java/software/coley/recaf/services/plugin/PluginGraph.java:198-207]().
2.  **Recursive Disable**: Dependants are disabled first, followed by the target plugin [recaf-core/src/main/java/software/coley/recaf/services/plugin/PluginGraph.java:160-173]().
3.  **Resource Release**: The `PluginClassLoaderImpl` is closed if it implements `AutoCloseable` to release file handles [recaf-core/src/main/java/software/coley/recaf/services/plugin/PluginGraph.java:175-177]().

Sources: [recaf-core/src/main/java/software/coley/recaf/services/plugin/PluginGraph.java:111-141](), [recaf-core/src/main/java/software/coley/recaf/services/plugin/PluginGraph.java:154-188]()

---

# Page: Scripting Engine

# Scripting Engine

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [recaf-core/src/main/java/software/coley/recaf/services/plugin/CdiClassAllocator.java](recaf-core/src/main/java/software/coley/recaf/services/plugin/CdiClassAllocator.java)
- [recaf-core/src/main/java/software/coley/recaf/services/script/CancellationSingleton.java](recaf-core/src/main/java/software/coley/recaf/services/script/CancellationSingleton.java)
- [recaf-core/src/main/java/software/coley/recaf/services/script/GenerateResult.java](recaf-core/src/main/java/software/coley/recaf/services/script/GenerateResult.java)
- [recaf-core/src/main/java/software/coley/recaf/services/script/InsertCancelSignalVisitor.java](recaf-core/src/main/java/software/coley/recaf/services/script/InsertCancelSignalVisitor.java)
- [recaf-core/src/main/java/software/coley/recaf/services/script/JavacScriptEngine.java](recaf-core/src/main/java/software/coley/recaf/services/script/JavacScriptEngine.java)
- [recaf-core/src/main/java/software/coley/recaf/services/script/ScriptEngine.java](recaf-core/src/main/java/software/coley/recaf/services/script/ScriptEngine.java)
- [recaf-core/src/main/java/software/coley/recaf/services/script/ScriptResult.java](recaf-core/src/main/java/software/coley/recaf/services/script/ScriptResult.java)
- [recaf-core/src/main/java/software/coley/recaf/services/script/ScriptTemplate.java](recaf-core/src/main/java/software/coley/recaf/services/script/ScriptTemplate.java)
- [recaf-core/src/main/java/software/coley/recaf/services/search/CancellableSearchFeedback.java](recaf-core/src/main/java/software/coley/recaf/services/search/CancellableSearchFeedback.java)
- [recaf-core/src/main/java/software/coley/recaf/services/search/SearchFeedback.java](recaf-core/src/main/java/software/coley/recaf/services/search/SearchFeedback.java)
- [recaf-core/src/main/java/software/coley/recaf/services/search/SearchService.java](recaf-core/src/main/java/software/coley/recaf/services/search/SearchService.java)
- [recaf-core/src/main/java/software/coley/recaf/services/transform/CancellableTransformationFeedback.java](recaf-core/src/main/java/software/coley/recaf/services/transform/CancellableTransformationFeedback.java)
- [recaf-core/src/main/java/software/coley/recaf/services/transform/TransformationFeedback.java](recaf-core/src/main/java/software/coley/recaf/services/transform/TransformationFeedback.java)
- [recaf-core/src/test/java/software/coley/recaf/services/script/JavacScriptEngineTest.java](recaf-core/src/test/java/software/coley/recaf/services/script/JavacScriptEngineTest.java)
- [recaf-ui/src/main/java/software/coley/recaf/services/info/summary/builtin/EntryPointSummarizer.java](recaf-ui/src/main/java/software/coley/recaf/services/info/summary/builtin/EntryPointSummarizer.java)
- [recaf-ui/src/main/java/software/coley/recaf/services/script/ScriptRunController.java](recaf-ui/src/main/java/software/coley/recaf/services/script/ScriptRunController.java)
- [recaf-ui/src/main/java/software/coley/recaf/ui/control/ActionButton.java](recaf-ui/src/main/java/software/coley/recaf/ui/control/ActionButton.java)
- [recaf-ui/src/test/java/software/coley/recaf/services/script/ScriptRunControllerTest.java](recaf-ui/src/test/java/software/coley/recaf/services/script/ScriptRunControllerTest.java)

</details>



The Scripting Engine provides a mechanism for users to automate Recaf tasks using Java-based scripts. It leverages the `JavacCompiler` to transform source code into executable classes that can interact with the workspace and all registered services. The engine includes advanced features for script lifecycle management, including best-effort cancellation support and automatic dependency injection via CDI.

## Script Engine Architecture

The scripting system is built around the `ScriptEngine` interface, with the primary implementation being `JavacScriptEngine`. It handles the compilation of raw source code, class definition, and execution of the resulting bytecode.

### Key Components

| Class | Role |
| :--- | :--- |
| `JavacScriptEngine` | The core service that manages the compilation and execution lifecycle. [recaf-core/src/main/java/software/coley/recaf/services/script/JavacScriptEngine.java:45-45]() |
| `ScriptRunController` | A UI-layer service that manages running script instances, ensuring only one script runs at a time and providing hooks for cancellation. [recaf-ui/src/main/java/software/coley/recaf/services/script/ScriptRunController.java:23-23]() |
| `CdiClassAllocator` | Used to instantiate script classes while satisfying `@Inject` requirements, allowing scripts to access Recaf services easily. [recaf-core/src/main/java/software/coley/recaf/services/plugin/CdiClassAllocator.java:20-20]() |
| `GenerateResult` | A wrapper containing the compiled `Class` reference and any compiler diagnostics. [recaf-core/src/main/java/software/coley/recaf/services/script/GenerateResult.java:20-20]() |
| `ScriptResult` | Represents the outcome of an execution, including potential exceptions or cancellation signals. [recaf-core/src/main/java/software/coley/recaf/services/script/ScriptResult.java:13-13]() |

### Script Compilation Data Flow

The following diagram illustrates how a raw script string is transformed into an executable instance.

**Script Execution Pipeline**
```mermaid
graph TD
    Source["Script Source String"] --> JSE["JavacScriptEngine.compile(source)"]
    JSE --> Javac["JavacCompiler"]
    Javac --> ASM["InsertCancelSignalVisitor (ASM)"]
    ASM --> Definer["ClassDefiner"]
    Definer --> GenResult["GenerateResult (Class Reference)"]
    GenResult --> Alloc["CdiClassAllocator.instance(cls)"]
    Alloc --> Exec["ScriptInstance.run()"]
    
    subgraph "Natural Language Space"
    Source
    Exec
    end

    subgraph "Code Entity Space"
    JSE
    Javac
    ASM
    Alloc
    end
```
**Sources:** `[recaf-core/src/main/java/software/coley/recaf/services/script/JavacScriptEngine.java:120-134]()`, `[recaf-core/src/main/java/software/coley/recaf/services/script/ScriptTemplate.java:37-54]()`, `[recaf-core/src/main/java/software/coley/recaf/services/plugin/CdiClassAllocator.java:33-50]()`

## Script Generation and Injection

The engine supports two modes of script generation:
1.  **Standard Class:** If the script contains a class definition matching `PATTERN_CLASS_NAME`, it is compiled as-is. [recaf-core/src/main/java/software/coley/recaf/services/script/JavacScriptEngine.java:196-197]()
2.  **Script Wrapper:** If no class is defined, the engine wraps the code in a generated class within the `software.coley.recaf.generated` package, implementing a `run()` method. [recaf-core/src/main/java/software/coley/recaf/services/script/JavacScriptEngine.java:47-47]()

### Default Imports
To simplify scripting, `JavacScriptEngine` provides a large set of `DEFAULT_IMPORTS` including core Java utilities, ASM, and Recaf services such as `software.coley.recaf.services.workspace.*` and `software.coley.recaf.util.*`. [recaf-core/src/main/java/software/coley/recaf/services/script/JavacScriptEngine.java:51-91]()

## Cancellation Support

Recaf provides "best-effort" cancellation for scripts. This is achieved by modifying the script's bytecode during the compilation phase.

### Implementation Details
*   **`CancellationSingleton`**: A per-script-classloader singleton that holds a `shouldStop` volatile boolean. [recaf-core/src/main/java/software/coley/recaf/services/script/CancellationSingleton.java:15-17]()
*   **`InsertCancelSignalVisitor`**: An ASM-based `ClassVisitor` that identifies loop headers (backwards jump targets) and switch targets. It inserts a call to `CancellationSingleton.poll()` at these locations. [recaf-core/src/main/java/software/coley/recaf/services/script/InsertCancelSignalVisitor.java:38-72]()
*   **`CancelSignal`**: If `poll()` detects a stop request, it throws a `CancelSignal` (a specialized `RuntimeException`). [recaf-core/src/main/java/software/coley/recaf/services/script/CancellationSingleton.java:40-44]()
*   **Rethrow Logic**: The visitor also ensures that if a user's script has a generic `catch (Exception e)` block, the `CancelSignal` is rethrown so it can reach the engine's execution handler. [recaf-core/src/main/java/software/coley/recaf/services/script/InsertCancelSignalVisitor.java:175-187]()

**Cancellation Mechanism**
```mermaid
sequenceDiagram
    participant User
    participant SRC as ScriptRunController
    participant GR as GenerateResult
    participant CS as CancellationSingleton
    participant SI as ScriptInstance

    User->>SRC: requestStop()
    SRC->>GR: requestStop()
    GR->>CS: stop() (sets shouldStop=true)
    Note over SI: Running Loop...
    SI->>CS: poll()
    CS-->>SI: throw CancelSignal
    SI-->>SRC: ScriptResult.cancelled()
```
**Sources:** `[recaf-core/src/main/java/software/coley/recaf/services/script/GenerateResult.java:38-40]()`, `[recaf-core/src/main/java/software/coley/recaf/services/script/CancellationSingleton.java:23-25]()`, `[recaf-core/src/main/java/software/coley/recaf/services/script/InsertCancelSignalVisitor.java:101-102]()`

## Interaction with Services

Scripts interact with Recaf primarily through CDI. Because the `JavacScriptEngine` uses `CdiClassAllocator` to create the script instance, scripts can use `@Inject` to obtain references to any `ApplicationScoped` service.

### Common Service Interactions
*   **Workspace Access**: Scripts can inject `WorkspaceManager` to manipulate the current workspace.
*   **Search**: Using `SearchService` to find specific instructions or class references. [recaf-core/src/main/java/software/coley/recaf/services/search/SearchService.java:56-56]()
*   **UI Feedback**: UI-based scripts can use `Actions` to navigate the editor or `TextProviderService` for localized strings. [recaf-ui/src/main/java/software/coley/recaf/services/info/summary/builtin/EntryPointSummarizer.java:57-63]()

### Script Management
The `ScriptRunController` ensures execution safety by:
*   Preventing multiple scripts from running simultaneously. [recaf-ui/src/test/java/software/coley/recaf/services/script/ScriptRunControllerTest.java:62-83]()
*   Tracking the `CompletableFuture<ScriptResult>` for the active script. [recaf-ui/src/main/java/software/coley/recaf/services/script/ScriptRunController.java:34-45]()
*   Providing a centralized `requestStop()` method that interacts with the `GenerateResult` of the currently running script. [recaf-ui/src/test/java/software/coley/recaf/services/script/ScriptRunControllerTest.java:41-41]()

**Sources:** `[recaf-core/src/main/java/software/coley/recaf/services/script/JavacScriptEngine.java:149-152]()`, `[recaf-ui/src/test/java/software/coley/recaf/services/script/ScriptRunControllerTest.java:19-24]()`

---

# Page: Configuration System

# Configuration System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [recaf-core/src/main/java/software/coley/recaf/services/comment/ClassComments.java](recaf-core/src/main/java/software/coley/recaf/services/comment/ClassComments.java)
- [recaf-core/src/main/java/software/coley/recaf/services/comment/CommentInsertingVisitor.java](recaf-core/src/main/java/software/coley/recaf/services/comment/CommentInsertingVisitor.java)
- [recaf-core/src/main/java/software/coley/recaf/services/comment/CommentManager.java](recaf-core/src/main/java/software/coley/recaf/services/comment/CommentManager.java)
- [recaf-core/src/main/java/software/coley/recaf/services/comment/DelegatingClassComments.java](recaf-core/src/main/java/software/coley/recaf/services/comment/DelegatingClassComments.java)
- [recaf-core/src/main/java/software/coley/recaf/services/comment/PersistClassComments.java](recaf-core/src/main/java/software/coley/recaf/services/comment/PersistClassComments.java)
- [recaf-core/src/main/java/software/coley/recaf/services/config/ConfigManager.java](recaf-core/src/main/java/software/coley/recaf/services/config/ConfigManager.java)
- [recaf-core/src/main/java/software/coley/recaf/services/json/GsonProvider.java](recaf-core/src/main/java/software/coley/recaf/services/json/GsonProvider.java)
- [recaf-core/src/main/java/software/coley/recaf/services/json/GsonProviderConfig.java](recaf-core/src/main/java/software/coley/recaf/services/json/GsonProviderConfig.java)
- [recaf-core/src/main/java/software/coley/recaf/services/mapping/MappingListeners.java](recaf-core/src/main/java/software/coley/recaf/services/mapping/MappingListeners.java)
- [recaf-core/src/main/java/software/coley/recaf/services/mapping/gen/naming/NameGeneratorProvidersConfig.java](recaf-core/src/main/java/software/coley/recaf/services/mapping/gen/naming/NameGeneratorProvidersConfig.java)
- [recaf-core/src/test/java/software/coley/recaf/services/json/GsonProviderTest.java](recaf-core/src/test/java/software/coley/recaf/services/json/GsonProviderTest.java)
- [recaf-ui/src/main/java/software/coley/recaf/services/config/ConfigComponentFactory.java](recaf-ui/src/main/java/software/coley/recaf/services/config/ConfigComponentFactory.java)
- [recaf-ui/src/main/java/software/coley/recaf/services/config/ConfigComponentManager.java](recaf-ui/src/main/java/software/coley/recaf/services/config/ConfigComponentManager.java)
- [recaf-ui/src/main/java/software/coley/recaf/services/config/KeyedConfigComponentFactory.java](recaf-ui/src/main/java/software/coley/recaf/services/config/KeyedConfigComponentFactory.java)
- [recaf-ui/src/main/java/software/coley/recaf/services/config/TypedConfigComponentFactory.java](recaf-ui/src/main/java/software/coley/recaf/services/config/TypedConfigComponentFactory.java)
- [recaf-ui/src/main/java/software/coley/recaf/services/config/factories/AndroidDecompilerComponentFactory.java](recaf-ui/src/main/java/software/coley/recaf/services/config/factories/AndroidDecompilerComponentFactory.java)
- [recaf-ui/src/main/java/software/coley/recaf/services/config/factories/BooleanComponentFactory.java](recaf-ui/src/main/java/software/coley/recaf/services/config/factories/BooleanComponentFactory.java)
- [recaf-ui/src/main/java/software/coley/recaf/services/config/factories/EnumComponentFactory.java](recaf-ui/src/main/java/software/coley/recaf/services/config/factories/EnumComponentFactory.java)
- [recaf-ui/src/main/java/software/coley/recaf/services/config/factories/IntegerComponentFactory.java](recaf-ui/src/main/java/software/coley/recaf/services/config/factories/IntegerComponentFactory.java)
- [recaf-ui/src/main/java/software/coley/recaf/services/config/factories/JvmDecompilerComponentFactory.java](recaf-ui/src/main/java/software/coley/recaf/services/config/factories/JvmDecompilerComponentFactory.java)
- [recaf-ui/src/main/java/software/coley/recaf/services/config/factories/StringComponentFactory.java](recaf-ui/src/main/java/software/coley/recaf/services/config/factories/StringComponentFactory.java)
- [recaf-ui/src/main/java/software/coley/recaf/ui/config/Binding.java](recaf-ui/src/main/java/software/coley/recaf/ui/config/Binding.java)
- [recaf-ui/src/main/java/software/coley/recaf/ui/config/BindingCreator.java](recaf-ui/src/main/java/software/coley/recaf/ui/config/BindingCreator.java)
- [recaf-ui/src/main/java/software/coley/recaf/ui/config/KeybindingConfig.java](recaf-ui/src/main/java/software/coley/recaf/ui/config/KeybindingConfig.java)
- [recaf-ui/src/main/java/software/coley/recaf/ui/config/RecentFilesConfig.java](recaf-ui/src/main/java/software/coley/recaf/ui/config/RecentFilesConfig.java)
- [recaf-ui/src/main/java/software/coley/recaf/ui/config/WindowScaleConfig.java](recaf-ui/src/main/java/software/coley/recaf/ui/config/WindowScaleConfig.java)
- [recaf-ui/src/main/java/software/coley/recaf/ui/menubar/ConfigMenu.java](recaf-ui/src/main/java/software/coley/recaf/ui/menubar/ConfigMenu.java)
- [recaf-ui/src/main/java/software/coley/recaf/ui/pane/ConfigPane.java](recaf-ui/src/main/java/software/coley/recaf/ui/pane/ConfigPane.java)
- [recaf-ui/src/main/java/software/coley/recaf/util/Effects.java](recaf-ui/src/main/java/software/coley/recaf/util/Effects.java)

</details>



The configuration system in Recaf provides a centralized, persistent, and UI-aware framework for managing application settings. It handles everything from simple boolean flags to complex keybinding bundles, ensuring that settings are serialized to disk, restorable across sessions, and editable via a generated user interface.

## Core Architecture

Recaf's configuration is built around containers that hold individual configuration values. These containers are managed by a central service that handles their lifecycle and persistence.

### ConfigManager
The `ConfigManager` is the central hub for the configuration system [recaf-core/src/main/java/software/coley/recaf/services/config/ConfigManager.java:56](). It tracks all `ConfigContainer` instances and manages their serialization to JSON.
- **Loading**: On initialization, it reads JSON files from the local configuration directory [recaf-core/src/main/java/software/coley/recaf/services/config/ConfigManager.java:121-161]().
- **Saving**: It persists values to disk when the application shuts down or when a manual save is triggered [recaf-core/src/main/java/software/coley/recaf/services/config/ConfigManager.java:83-115]().
- **Profiles**: Supports exporting and importing configuration profiles as ZIP files [recaf-core/src/main/java/software/coley/recaf/services/config/ConfigManager.java:172-193]().

### ConfigContainer and ConfigValue
- **ConfigContainer**: An interface representing a logical group of settings (e.g., "Decompiler", "Keybindings") [recaf-core/src/main/java/software/coley/recaf/config/ConfigContainer.java](). Most implementations extend `BasicConfigContainer` [recaf-ui/src/main/java/software/coley/recaf/ui/config/KeybindingConfig.java:55]().
- **ConfigValue**: Represents a single setting with an ID, a type, and an observable value [recaf-core/src/main/java/software/coley/recaf/config/ConfigValue.java]().

### Configuration System Flow
This diagram illustrates the flow from a UI change to disk persistence.

| Component | Role |
| :--- | :--- |
| `ConfigValue` | Holds the live state of a setting in memory. |
| `ConfigManager` | Orchestrates the `load()` and `save()` operations. |
| `GsonProvider` | Provides the configured `Gson` instance for JSON mapping. |
| `RecafDirectoriesConfig` | Defines the file paths where config JSONs are stored. |

**Data Flow Diagram**
```mermaid
graph TD
    subgraph "Memory Space"
        CC["ConfigContainer"] --> CV["ConfigValue (Observable)"]
        CV --> UI["UI Component (TextField, CheckBox)"]
    end

    subgraph "Service Space"
        CM["ConfigManager"] -- "save()" --> GP["GsonProvider"]
        CM -- "load()" --> GP
    end

    subgraph "Storage Space"
        GP -- "Serialize" --> JSON["config-group.json"]
        JSON -- "Deserialize" --> GP
    end

    UI -- "User Input" --> CV
    CV -- "Triggers Change" --> CC
    CM -- "Tracks" --> CC
```
Sources: [recaf-core/src/main/java/software/coley/recaf/services/config/ConfigManager.java:56-115](), [recaf-ui/src/main/java/software/coley/recaf/ui/config/KeybindingConfig.java:70-85](), [recaf-core/src/main/java/software/coley/recaf/services/json/GsonProvider.java:40-50]()

## JSON Serialization via GsonProvider

Recaf uses Google's Gson library for serialization, but wraps it in a `GsonProvider` to ensure consistency across the application [recaf-core/src/main/java/software/coley/recaf/services/json/GsonProvider.java:26]().

- **Global Adapters**: Services can register custom `TypeAdapter`, `JsonSerializer`, or `JsonDeserializer` implementations via the provider [recaf-core/src/main/java/software/coley/recaf/services/json/GsonProvider.java:61-128]().
- **Pretty Printing**: Controlled via `GsonProviderConfig`, allowing users to toggle readable JSON files [recaf-core/src/main/java/software/coley/recaf/services/json/GsonProvider.java:46-47]().

**Serialization Mapping**
```mermaid
classDiagram
    class ConfigManager {
        +save()
        +load()
    }
    class GsonProvider {
        +getGson()
        +addTypeAdapter()
    }
    class ConfigContainer {
        +getValues()
    }
    ConfigManager ..> GsonProvider : requests Gson
    ConfigManager ..> ConfigContainer : iterates values
```
Sources: [recaf-core/src/main/java/software/coley/recaf/services/json/GsonProvider.java:26-50](), [recaf-core/src/main/java/software/coley/recaf/services/config/ConfigManager.java:88-98]()

## UI Configuration Components

The `ConfigPane` provides the user interface for editing settings [recaf-ui/src/main/java/software/coley/recaf/ui/pane/ConfigPane.java:45](). It dynamically generates UI components based on the type of the `ConfigValue`.

### Component Factories
The `ConfigComponentManager` maintains a registry of `ConfigComponentFactory` instances [recaf-ui/src/main/java/software/coley/recaf/services/config/ConfigComponentManager.java]().
- **Typed Factories**: Recaf includes factories for standard types like `String` [recaf-ui/src/main/java/software/coley/recaf/services/config/factories/StringComponentFactory.java:18](), `Integer` [recaf-ui/src/main/java/software/coley/recaf/services/config/factories/IntegerComponentFactory.java:24](), and `Boolean`.
- **Custom Factories**: Complex types (like decompiler choices) have specialized factories [recaf-ui/src/main/java/software/coley/recaf/services/config/factories/JvmDecompilerComponentFactory.java]().

### Input Validation
Factories handle validation. For example, the `IntegerComponentFactory` applies an error border (`Effects.ERROR_BORDER`) if a non-numeric string is entered [recaf-ui/src/main/java/software/coley/recaf/services/config/factories/IntegerComponentFactory.java:37-44]().

Sources: [recaf-ui/src/main/java/software/coley/recaf/ui/pane/ConfigPane.java:51-60](), [recaf-ui/src/main/java/software/coley/recaf/services/config/factories/IntegerComponentFactory.java:33-53]()

## Keybinding Configuration

The `KeybindingConfig` class manages keyboard shortcuts [recaf-ui/src/main/java/software/coley/recaf/ui/config/KeybindingConfig.java:55](). Unlike simple values, keybindings are stored in a `BindingBundle`.

- **BindingBundle**: A map of IDs to `Binding` objects [recaf-ui/src/main/java/software/coley/recaf/ui/config/KeybindingConfig.java:74]().
- **Platform Sensitivity**: Bindings can be defined with platform-specific modifiers (e.g., `CONTROL` on Windows/Linux vs `META` on macOS) [recaf-ui/src/main/java/software/coley/recaf/ui/config/KeybindingConfig.java:75-83]().
- **Custom UI**: A specialized `BindingInputField` allows users to record new key combinations by pressing them [recaf-ui/src/main/java/software/coley/recaf/ui/config/KeybindingConfig.java:118]().

**Keybinding Implementation Logic**
```mermaid
graph LR
    subgraph "KeybindingConfig"
        ID_SAVE["editor.save"] --> BIND["Binding (List of KeyNames)"]
    end
    BIND -- "Serialized as" --> JSON["['control', 's']"]
    BIND -- "UI Display" --> GRID["GridPane with BindingInputField"]
    GRID -- "KeyEvent" --> MATCH["Binding.match(event)"]
```
Sources: [recaf-ui/src/main/java/software/coley/recaf/ui/config/KeybindingConfig.java:55-85](), [recaf-ui/src/main/java/software/coley/recaf/ui/config/Binding.java:154-165]()

## Recent Files Configuration

The `RecentFilesConfig` tracks workspace history and export paths [recaf-ui/src/main/java/software/coley/recaf/ui/config/RecentFilesConfig.java:37]().
- **Workspace Tracking**: Stores `WorkspaceModel` objects which contain paths for the primary resource and supporting libraries [recaf-ui/src/main/java/software/coley/recaf/ui/config/RecentFilesConfig.java:150]().
- **Validation**: Includes a `clearUnloadable()` method that prunes the history of files that no longer exist on disk [recaf-ui/src/main/java/software/coley/recaf/ui/config/RecentFilesConfig.java:90-97]().

Sources: [recaf-ui/src/main/java/software/coley/recaf/ui/config/RecentFilesConfig.java:37-54](), [recaf-ui/src/main/java/software/coley/recaf/ui/config/RecentFilesConfig.java:150-165]()

---

# Page: Comments and Annotations

# Comments and Annotations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [recaf-core/src/main/java/software/coley/recaf/services/attach/PostScanListener.java](recaf-core/src/main/java/software/coley/recaf/services/attach/PostScanListener.java)
- [recaf-core/src/main/java/software/coley/recaf/services/comment/ClassComments.java](recaf-core/src/main/java/software/coley/recaf/services/comment/ClassComments.java)
- [recaf-core/src/main/java/software/coley/recaf/services/comment/CommentContainerListener.java](recaf-core/src/main/java/software/coley/recaf/services/comment/CommentContainerListener.java)
- [recaf-core/src/main/java/software/coley/recaf/services/comment/CommentInsertingVisitor.java](recaf-core/src/main/java/software/coley/recaf/services/comment/CommentInsertingVisitor.java)
- [recaf-core/src/main/java/software/coley/recaf/services/comment/CommentManager.java](recaf-core/src/main/java/software/coley/recaf/services/comment/CommentManager.java)
- [recaf-core/src/main/java/software/coley/recaf/services/comment/CommentUpdateListener.java](recaf-core/src/main/java/software/coley/recaf/services/comment/CommentUpdateListener.java)
- [recaf-core/src/main/java/software/coley/recaf/services/comment/DelegatingClassComments.java](recaf-core/src/main/java/software/coley/recaf/services/comment/DelegatingClassComments.java)
- [recaf-core/src/main/java/software/coley/recaf/services/comment/DelegatingWorkspaceComments.java](recaf-core/src/main/java/software/coley/recaf/services/comment/DelegatingWorkspaceComments.java)
- [recaf-core/src/main/java/software/coley/recaf/services/comment/PersistClassComments.java](recaf-core/src/main/java/software/coley/recaf/services/comment/PersistClassComments.java)
- [recaf-core/src/main/java/software/coley/recaf/services/comment/PersistWorkspaceComments.java](recaf-core/src/main/java/software/coley/recaf/services/comment/PersistWorkspaceComments.java)
- [recaf-core/src/main/java/software/coley/recaf/services/comment/WorkspaceComments.java](recaf-core/src/main/java/software/coley/recaf/services/comment/WorkspaceComments.java)
- [recaf-core/src/main/java/software/coley/recaf/services/config/ConfigManager.java](recaf-core/src/main/java/software/coley/recaf/services/config/ConfigManager.java)
- [recaf-core/src/main/java/software/coley/recaf/services/config/ManagedConfigListener.java](recaf-core/src/main/java/software/coley/recaf/services/config/ManagedConfigListener.java)
- [recaf-core/src/main/java/software/coley/recaf/services/mapping/MappingListeners.java](recaf-core/src/main/java/software/coley/recaf/services/mapping/MappingListeners.java)
- [recaf-core/src/main/java/software/coley/recaf/util/ClasspathUtil.java](recaf-core/src/main/java/software/coley/recaf/util/ClasspathUtil.java)
- [recaf-ui/src/main/java/software/coley/recaf/ui/menubar/ConfigMenu.java](recaf-ui/src/main/java/software/coley/recaf/ui/menubar/ConfigMenu.java)
- [recaf-ui/src/main/java/software/coley/recaf/ui/pane/CommentListPane.java](recaf-ui/src/main/java/software/coley/recaf/ui/pane/CommentListPane.java)

</details>



The comment management system in Recaf provides a mechanism for users to attach arbitrary text documentation to classes and class members (fields and methods). These comments are persisted across sessions and integrated directly into the decompilation output by leveraging temporary bytecode annotations.

## Core Architecture

The system is managed by the `CommentManager`, which acts as a central hub for tracking comments across multiple workspaces. It utilizes a delegating model to separate data persistence from event notification.

### Data Model
- **`WorkspaceComments`**: An interface representing the collection of all comments within a specific workspace [recaf-core/src/main/java/software/coley/recaf/services/comment/WorkspaceComments.java:15-15]().
- **`ClassComments`**: An interface for comments associated with a specific class and its members [recaf-core/src/main/java/software/coley/recaf/services/comment/ClassComments.java:15-15]().
- **`PersistWorkspaceComments` / `PersistClassComments`**: Implementations focused on data storage and JSON serialization [recaf-core/src/main/java/software/coley/recaf/services/comment/PersistClassComments.java:16-16]().
- **`DelegatingWorkspaceComments` / `DelegatingClassComments`**: Wrappers that intercept data changes to fire events via `CommentUpdateListener` and `CommentContainerListener` [recaf-core/src/main/java/software/coley/recaf/services/comment/DelegatingClassComments.java:16-16]().

### Comment Lifecycle and Persistence
Comments are stored in the Recaf directory as JSON files. The `CommentManager` handles the loading and saving of these files, mapping them to specific workspaces using a hash of the workspace's primary resource [recaf-core/src/main/java/software/coley/recaf/services/comment/CommentManager.java:62-65]().

| Component | Responsibility |
| :--- | :--- |
| `CommentManager` | Manages the lifecycle of `WorkspaceComments` and coordinates with the decompiler [recaf-core/src/main/java/software/coley/recaf/services/comment/CommentManager.java:59-59](). |
| `CommentUpdateListener` | Notifies UI components when a specific comment string is changed [recaf-core/src/main/java/software/coley/recaf/services/comment/CommentUpdateListener.java:11-11](). |
| `CommentContainerListener` | Notifies when a class comment container is created or removed [recaf-core/src/main/java/software/coley/recaf/services/comment/CommentContainerListener.java:11-11](). |

**Comment Data Flow Diagram**
This diagram shows how a comment update moves from the UI through the delegating layers to persistence.

```mermaid
graph TD
    subgraph "Natural Language Space"
        User["User Input (CommentEditPane)"]
    end

    subgraph "Code Entity Space"
        DCC["DelegatingClassComments"]
        PCC["PersistClassComments"]
        CM["CommentManager"]
        CUL["CommentUpdateListener"]
    end

    User -->|setMethodComment| DCC
    DCC -->|1. Update Data| PCC
    DCC -->|2. Trigger Event| CUL
    CUL -->|3. Notify| CM
    CM -->|4. Persist to Disk| Disk[("comments.json")]
```
Sources: [recaf-core/src/main/java/software/coley/recaf/services/comment/DelegatingClassComments.java:89-95](), [recaf-core/src/main/java/software/coley/recaf/services/comment/PersistClassComments.java:77-83](), [recaf-core/src/main/java/software/coley/recaf/services/comment/CommentManager.java:59-65]()

---

## Decompiler Integration

To display comments in the decompiled Java view, Recaf uses a two-stage "Annotation Injection" process. This ensures that comments appear as standard Java comments in the final output regardless of which decompiler backend is used.

### 1. Bytecode Injection
The `CommentManager` registers a `JvmBytecodeFilter`. When a class is about to be decompiled, this filter uses the `CommentInsertingVisitor` (an ASM `ClassVisitor`) to insert temporary annotations into the bytecode [recaf-core/src/main/java/software/coley/recaf/services/comment/CommentManager.java:83-115]().

- These annotations follow the format `@RecafComment_XXXXX` where `XXXXX` is a unique hash derived from the `PathNode` of the class or member [recaf-core/src/main/java/software/coley/recaf/services/comment/CommentInsertingVisitor.java:53-56]().
- **`CommentInsertingVisitor`**: Overrides `visit`, `visitField`, and `visitMethod` to append these markers [recaf-core/src/main/java/software/coley/recaf/services/comment/CommentInsertingVisitor.java:20-20]().

### 2. Text Replacement
After the decompiler produces Java source code, an `OutputTextFilter` scans the text for the `@RecafComment_` markers. It extracts the hash, looks up the corresponding comment text in the `CommentManager`, and replaces the annotation with a standard `/* comment */` block [recaf-core/src/main/java/software/coley/recaf/services/comment/CommentManager.java:116-136]().

**Decompilation Integration Diagram**
```mermaid
sequenceDiagram
    participant CM as CommentManager
    participant CIV as CommentInsertingVisitor
    participant DEC as Decompiler Engine
    participant OTF as OutputTextFilter

    CM->>CIV: Provide ClassComments
    CIV->>CIV: visitMethod()
    Note right of CIV: Inserts @RecafComment_HASH
    CIV->>DEC: Modified Bytecode
    DEC->>OTF: Decompiled Java Text
    Note over OTF: Locates @RecafComment_HASH
    OTF->>CM: Lookup HASH
    CM-->>OTF: Return "User Comment Text"
    OTF->>OTF: Replace with /* User Comment Text */
```
Sources: [recaf-core/src/main/java/software/coley/recaf/services/comment/CommentManager.java:83-155](), [recaf-core/src/main/java/software/coley/recaf/services/comment/CommentInsertingVisitor.java:78-93]()

---

## UI Components

The user interface for managing comments is split into specialized panes for viewing and editing.

### CommentListPane
A navigable pane that lists all comments currently existing in the workspace [recaf-ui/src/main/java/software/coley/recaf/ui/pane/CommentListPane.java:43-43]().
- It listens for global comment updates to keep the list synchronized [recaf-ui/src/main/java/software/coley/recaf/ui/pane/CommentListPane.java:88-108]().
- It uses `ClassCommentPane` sub-components to group comments by the class they belong to [recaf-ui/src/main/java/software/coley/recaf/ui/pane/CommentListPane.java:180-180]().

### CommentEditPane
A dialog or inline component (depending on context) used to modify the text of a comment. It interacts directly with the `ClassComments` container of the target class or member.

**UI System Mapping**
| UI Class | Associated Service/Logic | Purpose |
| :--- | :--- | :--- |
| `CommentListPane` | `CommentManager` | Displays a searchable list of all comments in the current workspace [recaf-ui/src/main/java/software/coley/recaf/ui/pane/CommentListPane.java:43](). |
| `ClassCommentPane` | `DelegatingClassComments` | A UI block representing all comments within a single class [recaf-ui/src/main/java/software/coley/recaf/ui/pane/CommentListPane.java:180](). |
| `CommentSearchPane` | N/A | Filtering logic for the `CommentListPane` [recaf-ui/src/main/java/software/coley/recaf/ui/pane/CommentListPane.java:46](). |

Sources: [recaf-ui/src/main/java/software/coley/recaf/ui/pane/CommentListPane.java:43-79](), [recaf-ui/src/main/java/software/coley/recaf/ui/pane/CommentListPane.java:180-195]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [README.md](README.md)
- [docs/index.html](docs/index.html)
- [recaf-core/src/main/java/software/coley/recaf/path/AnnotationPathNode.java](recaf-core/src/main/java/software/coley/recaf/path/AnnotationPathNode.java)
- [recaf-core/src/main/java/software/coley/recaf/path/BundlePathNode.java](recaf-core/src/main/java/software/coley/recaf/path/BundlePathNode.java)
- [recaf-core/src/main/java/software/coley/recaf/path/ClassMemberPathNode.java](recaf-core/src/main/java/software/coley/recaf/path/ClassMemberPathNode.java)
- [recaf-core/src/main/java/software/coley/recaf/path/ClassPathNode.java](recaf-core/src/main/java/software/coley/recaf/path/ClassPathNode.java)
- [recaf-core/src/main/java/software/coley/recaf/path/DirectoryPathNode.java](recaf-core/src/main/java/software/coley/recaf/path/DirectoryPathNode.java)
- [recaf-core/src/main/java/software/coley/recaf/path/FilePathNode.java](recaf-core/src/main/java/software/coley/recaf/path/FilePathNode.java)
- [recaf-core/src/main/java/software/coley/recaf/path/InnerClassPathNode.java](recaf-core/src/main/java/software/coley/recaf/path/InnerClassPathNode.java)
- [recaf-core/src/main/java/software/coley/recaf/path/LineNumberPathNode.java](recaf-core/src/main/java/software/coley/recaf/path/LineNumberPathNode.java)
- [recaf-core/src/main/java/software/coley/recaf/path/ResourcePathNode.java](recaf-core/src/main/java/software/coley/recaf/path/ResourcePathNode.java)
- [recaf-core/src/main/java/software/coley/recaf/services/inheritance/ClassPathNodeProvider.java](recaf-core/src/main/java/software/coley/recaf/services/inheritance/ClassPathNodeProvider.java)
- [recaf-core/src/main/java/software/coley/recaf/services/inheritance/InheritanceGraph.java](recaf-core/src/main/java/software/coley/recaf/services/inheritance/InheritanceGraph.java)
- [recaf-core/src/main/java/software/coley/recaf/services/inheritance/InheritanceVertex.java](recaf-core/src/main/java/software/coley/recaf/services/inheritance/InheritanceVertex.java)
- [recaf-core/src/main/java/software/coley/recaf/services/source/AstMapper.java](recaf-core/src/main/java/software/coley/recaf/services/source/AstMapper.java)
- [recaf-core/src/main/java/software/coley/recaf/services/source/AstResolveResult.java](recaf-core/src/main/java/software/coley/recaf/services/source/AstResolveResult.java)
- [recaf-core/src/main/java/software/coley/recaf/services/transform/JvmClassTransformer.java](recaf-core/src/main/java/software/coley/recaf/services/transform/JvmClassTransformer.java)
- [recaf-core/src/main/java/software/coley/recaf/services/transform/JvmTransformerContext.java](recaf-core/src/main/java/software/coley/recaf/services/transform/JvmTransformerContext.java)
- [recaf-core/src/main/java/software/coley/recaf/services/transform/TransformResult.java](recaf-core/src/main/java/software/coley/recaf/services/transform/TransformResult.java)
- [recaf-core/src/main/java/software/coley/recaf/services/transform/TransformationApplier.java](recaf-core/src/main/java/software/coley/recaf/services/transform/TransformationApplier.java)
- [recaf-core/src/main/java/software/coley/recaf/workspace/model/Workspace.java](recaf-core/src/main/java/software/coley/recaf/workspace/model/Workspace.java)
- [recaf-core/src/main/java/software/coley/recaf/workspace/model/resource/AgentServerRemoteVmResource.java](recaf-core/src/main/java/software/coley/recaf/workspace/model/resource/AgentServerRemoteVmResource.java)
- [recaf-core/src/main/java/software/coley/recaf/workspace/model/resource/BasicWorkspaceFileResource.java](recaf-core/src/main/java/software/coley/recaf/workspace/model/resource/BasicWorkspaceFileResource.java)
- [recaf-core/src/main/java/software/coley/recaf/workspace/model/resource/WorkspaceDirectoryResourceBuilder.java](recaf-core/src/main/java/software/coley/recaf/workspace/model/resource/WorkspaceDirectoryResourceBuilder.java)
- [recaf-core/src/main/java/software/coley/recaf/workspace/model/resource/WorkspaceFileResourceBuilder.java](recaf-core/src/main/java/software/coley/recaf/workspace/model/resource/WorkspaceFileResourceBuilder.java)
- [recaf-core/src/main/java/software/coley/recaf/workspace/model/resource/WorkspaceResource.java](recaf-core/src/main/java/software/coley/recaf/workspace/model/resource/WorkspaceResource.java)
- [recaf-core/src/test/java/software/coley/recaf/services/deobfuscation/CycleRemovingTest.java](recaf-core/src/test/java/software/coley/recaf/services/deobfuscation/CycleRemovingTest.java)
- [recaf-core/src/test/java/software/coley/recaf/services/source/AstServiceTest.java](recaf-core/src/test/java/software/coley/recaf/services/source/AstServiceTest.java)
- [recaf-core/src/test/java/software/coley/recaf/services/transform/TransformationApplierTest.java](recaf-core/src/test/java/software/coley/recaf/services/transform/TransformationApplierTest.java)
- [recaf-core/src/test/java/software/coley/recaf/workspace/model/WorkspaceModelTest.java](recaf-core/src/test/java/software/coley/recaf/workspace/model/WorkspaceModelTest.java)
- [recaf-ui/src/main/java/software/coley/recaf/services/info/summary/ResourceSummaryServiceConfig.java](recaf-ui/src/main/java/software/coley/recaf/services/info/summary/ResourceSummaryServiceConfig.java)
- [recaf-ui/src/main/java/software/coley/recaf/services/info/summary/SummaryConsumer.java](recaf-ui/src/main/java/software/coley/recaf/services/info/summary/SummaryConsumer.java)
- [recaf-ui/src/main/java/software/coley/recaf/ui/control/BoundLabel.java](recaf-ui/src/main/java/software/coley/recaf/ui/control/BoundLabel.java)
- [recaf-ui/src/main/java/software/coley/recaf/ui/pane/editing/assembler/AssemblerPane.java](recaf-ui/src/main/java/software/coley/recaf/ui/pane/editing/assembler/AssemblerPane.java)
- [recaf-ui/src/main/java/software/coley/recaf/ui/pane/editing/assembler/AssemblerToolTabs.java](recaf-ui/src/main/java/software/coley/recaf/ui/pane/editing/assembler/AssemblerToolTabs.java)
- [recaf-ui/src/main/java/software/coley/recaf/ui/pane/editing/assembler/AstUsages.java](recaf-ui/src/main/java/software/coley/recaf/ui/pane/editing/assembler/AstUsages.java)
- [recaf-ui/src/main/java/software/coley/recaf/ui/pane/editing/assembler/LabelData.java](recaf-ui/src/main/java/software/coley/recaf/ui/pane/editing/assembler/LabelData.java)
- [recaf-ui/src/main/java/software/coley/recaf/ui/pane/editing/assembler/VariableData.java](recaf-ui/src/main/java/software/coley/recaf/ui/pane/editing/assembler/VariableData.java)
- [recaf-ui/src/main/java/software/coley/recaf/ui/pane/editing/tabs/FieldsAndMethodsPane.java](recaf-ui/src/main/java/software/coley/recaf/ui/pane/editing/tabs/FieldsAndMethodsPane.java)
- [recaf-ui/src/main/resources/translations/cs_CZ.lang](recaf-ui/src/main/resources/translations/cs_CZ.lang)
- [recaf-ui/src/main/resources/translations/de_DE.lang](recaf-ui/src/main/resources/translations/de_DE.lang)
- [recaf-ui/src/main/resources/translations/en_US.lang](recaf-ui/src/main/resources/translations/en_US.lang)
- [recaf-ui/src/main/resources/translations/ja_JP.lang](recaf-ui/src/main/resources/translations/ja_JP.lang)
- [recaf-ui/src/main/resources/translations/pl_PL.lang](recaf-ui/src/main/resources/translations/pl_PL.lang)
- [recaf-ui/src/main/resources/translations/sv_SE.lang](recaf-ui/src/main/resources/translations/sv_SE.lang)
- [recaf-ui/src/main/resources/translations/zh_CN.lang](recaf-ui/src/main/resources/translations/zh_CN.lang)

</details>



This page provides definitions for codebase-specific terms, jargon, and domain concepts used throughout Recaf. It serves as a technical reference for onboarding engineers to understand the implementation details and data flow of core systems.

## Core Concepts

### Workspace
The top-level container representing a collection of user inputs. A `Workspace` consists of a primary resource (the main file being edited) and multiple supporting resources (libraries, dependencies).
*   **Primary Resource**: The main `WorkspaceResource` that the user is actively modifying.
*   **Supporting Resources**: Additional resources used for context, such as classpath dependencies for compilation or inheritance analysis.
*   **Internal Resources**: Automatically managed resources (like the Java runtime) added by Recaf to provide basic system classes.

**Implementation Details:**
The `Workspace` interface provides methods to query classes across all contained resources using a prioritized search (Primary → Supporting → Internal).

| Class/Interface | Description |
| :--- | :--- |
| `Workspace` | Root interface for workspace management. [recaf-core/src/main/java/software/coley/recaf/workspace/model/Workspace.java:44-44]() |
| `WorkspaceResource` | Represents a single source of data (JAR, ZIP, Directory, etc.). [recaf-core/src/main/java/software/coley/recaf/workspace/model/resource/WorkspaceResource.java:22-22]() |

**Sources:** [recaf-core/src/main/java/software/coley/recaf/workspace/model/Workspace.java:44-97](), [recaf-core/src/main/java/software/coley/recaf/workspace/model/resource/WorkspaceResource.java:22-22]()

### Path Nodes
A hierarchical addressing system used to locate any entity within a `Workspace`. Instead of passing raw strings or detached info objects, Recaf uses `PathNode` objects which maintain a reference to their parent.

**Hierarchy Example:**
`WorkspacePathNode` → `ResourcePathNode` → `BundlePathNode` → `ClassPathNode` → `ClassMemberPathNode`.

**Diagram: Path Node Hierarchy and Data Flow**
```mermaid
graph TD
    subgraph "Path Node Hierarchy"
        WPN["WorkspacePathNode"] --> RPN["ResourcePathNode"]
        RPN --> BPN["BundlePathNode"]
        BPN --> CPN["ClassPathNode"]
        CPN --> CMPN["ClassMemberPathNode"]
    end

    subgraph "Code Entities"
        W["Workspace.java"]
        WR["WorkspaceResource.java"]
        B["Bundle.java"]
        CI["ClassInfo.java"]
        CM["ClassMember.java"]
    end

    WPN -.->|refers to| W
    RPN -.->|refers to| WR
    BPN -.->|refers to| B
    CPN -.->|refers to| CI
    CMPN -.->|refers to| CM
```

**Sources:** [recaf-core/src/main/java/software/coley/recaf/path/PathNodes.java:15-15](), [recaf-core/src/main/java/software/coley/recaf/path/ClassPathNode.java:12-12](), [recaf-core/src/main/java/software/coley/recaf/path/ClassMemberPathNode.java:10-10]()

---

## Bytecode & Transformation

### JASM
The assembly language used by Recaf for low-level bytecode editing. It abstracts away the constant pool and stack frame calculation while allowing direct instruction manipulation.

**Assembler Components:**
*   **AssemblerPane**: The UI component for editing JASM. It uses `ProblemTracking` to highlight syntax and semantic errors. [recaf-ui/src/main/java/software/coley/recaf/ui/pane/editing/assembler/AssemblerPane.java:72-78]()
*   **AssemblerPipeline**: Manages the lifecycle of assembling code from tokens to a `ClassRepresentation`. [recaf-ui/src/main/java/software/coley/recaf/ui/pane/editing/assembler/AssemblerPane.java:80-80]()

**Sources:** [recaf-ui/src/main/java/software/coley/recaf/ui/pane/editing/assembler/AssemblerPane.java:1-136](), [README.md:27-30]()

### Transformer Context
An environment for running `JvmClassTransformer` instances. It tracks changes to classes, manages mappings generated during transformation, and handles frame recomputation via `WorkspaceClassWriter`.

**Key Functions:**
*   `buildChangeMap()`: Converts modified `ClassNode` objects back into `byte[]` and updates the workspace. [recaf-core/src/main/java/software/coley/recaf/services/transform/JvmTransformerContext.java:106-155]()
*   `recomputeFrameClasses`: A set of class names that require stack frame recalculation after modification. [recaf-core/src/main/java/software/coley/recaf/services/transform/JvmTransformerContext.java:53-53]()

**Sources:** [recaf-core/src/main/java/software/coley/recaf/services/transform/JvmTransformerContext.java:49-155]()

---

## Analysis & Metadata

### Inheritance Graph
A navigable graph representing the class hierarchy within a workspace. It is used to determine common supertypes, identify method overrides, and support mapping applications.

**Vertex System:**
The graph is composed of `InheritanceVertex` objects. If a class is not found in the workspace, a `StubClassInfo` is used to represent it in the graph.

**Diagram: Inheritance Graph Update Flow**
```mermaid
graph LR
    subgraph "Workspace Events"
        L["ResourceJvmClassListener"]
        M["MappingApplicationListener"]
    end

    subgraph "InheritanceGraph.java"
        VC["vertices (Map)"]
        PTC["parentToChild (Map)"]
        RC["refreshChildLookup()"]
    end

    L -->|onJvmClassUpdated| RC
    M -->|onMappingApplied| RC
    RC --> PTC
    RC --> VC
```

**Sources:** [recaf-core/src/main/java/software/coley/recaf/services/inheritance/InheritanceGraph.java:43-78](), [recaf-core/src/main/java/software/coley/recaf/services/inheritance/InheritanceVertex.java:10-10]()

### Transformation Applier
The service responsible for executing a sequence of transformers over a workspace. It supports multi-pass transformations and parallel execution.

**Implementation Details:**
*   `transformJvm()`: The entry point for running a list of transformer classes. [recaf-core/src/main/java/software/coley/recaf/services/transform/TransformationApplier.java:103-121]()
*   `maxPasses`: Configures how many times the transformation sequence should be repeated to resolve interdependent changes. [recaf-core/src/main/java/software/coley/recaf/services/transform/TransformationApplier.java:80-90]()

**Sources:** [recaf-core/src/main/java/software/coley/recaf/services/transform/TransformationApplier.java:44-167]()

---

## UI Terminology

### Navigable
An interface implemented by UI components that can be "focused" or "navigated to" via a `PathNode`.
*   **UpdatableNavigable**: A navigable component that can refresh its state when the underlying data (e.g., a class being edited) changes. [recaf-ui/src/main/java/software/coley/recaf/ui/pane/editing/tabs/FieldsAndMethodsPane.java:78-78]()

### Language Keys
Recaf uses `.lang` files for internationalization. UI components refer to these keys via the `Lang` utility or `BoundLabel`.

| Term | Translation Key | Description |
| :--- | :--- | :--- |
| Decompile | `menu.mode.class.decompile` | Switch view to decompiler output. |
| Assemble | `menu.edit.assemble.method` | Open method in JASM assembler. |
| Quick Nav | `bind.quicknav` | Global search for classes/members. |

**Sources:** [recaf-ui/src/main/resources/translations/en_US.lang:132-132](), [recaf-ui/src/main/resources/translations/en_US.lang:46-46](), [recaf-ui/src/main/resources/translations/en_US.lang:167-167](), [recaf-ui/src/main/java/software/coley/recaf/ui/pane/editing/tabs/FieldsAndMethodsPane.java:126-126]()