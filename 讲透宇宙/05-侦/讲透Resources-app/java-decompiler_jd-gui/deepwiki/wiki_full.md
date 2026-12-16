# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [src/osx/resources/universalJavaApplicationStub.sh](src/osx/resources/universalJavaApplicationStub.sh)
- [src/website/img/btn_donate_euro.gif](src/website/img/btn_donate_euro.gif)
- [src/website/img/btn_donate_usd.gif](src/website/img/btn_donate_usd.gif)
- [src/website/img/jd-gui.png](src/website/img/jd-gui.png)

</details>



This document provides an introduction to JD-GUI, a standalone graphical utility that displays Java source code from `.class` files. It explains the purpose of the application, its main features, and presents a high-level overview of its architecture.

## What is JD-GUI?

JD-GUI is a Java decompiler with a graphical user interface that enables users to browse reconstructed Java source code from compiled class files. It provides immediate access to methods and fields without requiring the original source code, making it an essential tool for developers working with third-party libraries, legacy code, or lost source code.

Sources: [README.md:1-13]()

## Key Features

JD-GUI offers several key capabilities:

- Decompilation of Java class files into readable source code
- Browsing of reconstructed source code with instant access to methods and fields
- Support for opening single class files or archive files (JAR, WAR, etc.)
- Navigation through packages, classes, and their members
- Search functionality across decompiled code
- Ability to save decompiled source code
- Cross-platform support (Windows, macOS, Linux)

Sources: [README.md:10-13](), [README.md:35-38]()

## System Architecture Overview

JD-GUI is built using a modular architecture centered around the MVC (Model-View-Controller) pattern with extensive use of the Service Provider Interface (SPI) mechanism for extensibility.

### Core Components Diagram

```mermaid
graph TD
    subgraph "User Interface Components"
        App["App (Main Entry Point)"]
        MainView["MainView"]
        MainTabbedPanel["MainTabbedPanel"]
        TreeTabbedPanel["TreeTabbedPanel"]
        MenuBar["MenuBar"]
        ToolBar["ToolBar"]
    end
    
    subgraph "Controller Layer"
        MainController["MainController"]
    end
    
    subgraph "API and Service Layer"
        API["API Interface"]
        FileLoader["FileLoaderService"]
        SourceLoader["SourceLoaderService"]
        Indexer["IndexerService"]
        TreeNodeFactory["TreeNodeFactoryService"]
        TypeFactory["TypeFactoryService"]
        SourceSaver["SourceSaverService"]
    end
    
    subgraph "Decompilation System"
        ClassFilePage["ClassFilePage"]
        Decompiler["ClassFileToJavaSourceDecompiler"]
        ClassFilePrinter["ClassFilePrinter"]
    end
    
    subgraph "Container System"
        Container["Container"]
        JarContainer["JarContainer"]
        WarContainer["WarContainer"]
        GenericContainer["GenericContainer"]
    end
    
    App --> MainController
    MainController --> MainView
    MainView --> MainTabbedPanel
    MainView --> TreeTabbedPanel
    MainView --> MenuBar
    MainView --> ToolBar
    
    MainController --> API
    API --> FileLoader
    API --> SourceLoader
    API --> Indexer
    API --> TreeNodeFactory
    API --> TypeFactory
    API --> SourceSaver
    
    FileLoader --> Container
    Container --> JarContainer
    Container --> WarContainer
    Container --> GenericContainer
    
    MainTabbedPanel --> ClassFilePage
    ClassFilePage --> Decompiler
    Decompiler --> ClassFilePrinter
```

Sources: Architecture diagrams provided in the task description

### Decompilation Process Flow

The following sequence diagram illustrates how JD-GUI processes a class file:

```mermaid
sequenceDiagram
    participant User
    participant MC as "MainController"
    participant CF as "ClassFilePage"
    participant DC as "ClassFileToJavaSourceDecompiler"
    participant CP as "ClassFilePrinter"
    participant SL as "SourceLoader"
    
    User->>MC: Open .class file
    MC->>CF: Create page for class file
    
    alt Source code available
        CF->>SL: Try to load original source
        SL-->>CF: Return source code
    else Source code not available
        CF->>DC: decompile(entry)
        DC->>CP: print Java code
        CP-->>CF: Return formatted code
    end
    
    CF->>MC: Display code
    
    opt Background Source Loading
        CF->>SL: loadSource(entry, listener)
        Note over SL: Potentially download from Maven.org
        SL-->>CF: sourceLoaded(source)
        CF->>CF: Replace decompiled with source
    end
```

Sources: Architecture diagrams provided in the task description

## Extensibility via Service Provider Interface (SPI)

One of JD-GUI's key architectural features is its extensibility through Java's Service Provider Interface (SPI) mechanism. This allows components to be plugged in without modifying the core application code.

```mermaid
graph LR
    API["API Core"] --> SPIs["SPIs (Service Provider Interfaces)"]
    
    SPIs --> FileLoader["FileLoader"]
    SPIs --> TreeNodeFactory["TreeNodeFactory"]
    SPIs --> ContainerFactory["ContainerFactory"]
    SPIs --> Indexer["Indexer"]
    SPIs --> SourceLoader["SourceLoader"]
    SPIs --> SourceSaver["SourceSaver"]
    SPIs --> TypeFactory["TypeFactory"]
    
    FileLoader --> ClassFileLoader["ClassFileLoaderProvider"]
    FileLoader --> JarFileLoader["JarFileLoaderProvider"]
    
    ContainerFactory --> JarContainer["JarContainerFactoryProvider"]
    ContainerFactory --> WarContainer["WarContainerFactoryProvider"]
    ContainerFactory --> GenericContainer["GenericContainerFactoryProvider"]
    
    SourceLoader --> MavenOrgSourceLoader["MavenOrgSourceLoaderProvider"]
```

For more detailed information about the SPI architecture, see [Service Provider Interface System](#2.2).

Sources: Architecture diagrams provided in the task description

## Building and Package Distribution

JD-GUI is built using Gradle and can be packaged for multiple platforms:

| Platform | Output Format |
|----------|--------------|
| Windows  | .exe executable |
| macOS    | .app bundle |
| Linux    | .deb and .rpm packages |
| All      | .jar file |

```mermaid
flowchart TD
    Build["./gradlew build"] --> Jar["Generate JAR files"]
    Jar --> MinJar["jd-gui-x.y.z-min.jar"]
    Jar --> FullJar["jd-gui-x.y.z.jar"]
    
    Build --> Distributions["Platform Distributions"]
    Distributions --> Windows["Windows: jd-gui-windows-x.y.z.zip"]
    Distributions --> macOS["macOS: jd-gui-osx-x.y.z.tar"]
    Distributions --> Linux["Linux: jd-gui-x.y.z.deb, jd-gui-x.y.z.rpm"]
```

Sources: [README.md:15-27](), [src/osx/resources/universalJavaApplicationStub.sh:1-308]()

## Running JD-GUI

JD-GUI can be started in several ways:

- Double-clicking on the JAR file
- Using the platform-specific application (Windows .exe, macOS app, Linux package)
- Running via command line: `java -jar jd-gui-x.y.z.jar`

Basic operations include:
- Opening files via "File > Open File..." menu
- Using recent files from "File > Recent Files" menu
- Drag and drop files from the file explorer

Sources: [README.md:29-38]()

## Extending JD-GUI

JD-GUI can be extended by developing additional services that implement the SPI interfaces. Extensions can be added to the classpath when launching the application:

```
java -classpath jd-gui-x.y.z.jar;myextension1.jar;myextension2.jar org.jd.gui.App
```

For more detailed information about development guidelines and extension mechanisms, see [Development Guidelines](#8).

Sources: [README.md:40-52]()

## Related Information

For more detailed information about specific aspects of JD-GUI, refer to the following pages:

- [Architecture](#2) - Detailed architecture of JD-GUI
- [MVC Pattern](#2.1) - MVC implementation in JD-GUI
- [Service Provider Interface System](#2.2) - Detailed explanation of SPI architecture
- [Build System](#3) - How JD-GUI is built and packaged
- [Decompilation System](#4.1) - How class files are decompiled
- [Container and Navigation System](#6) - How JD-GUI handles file containers and navigation

---

# Page: Architecture

# Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/src/main/java/org/jd/gui/App.java](app/src/main/java/org/jd/gui/App.java)
- [app/src/main/java/org/jd/gui/controller/MainController.java](app/src/main/java/org/jd/gui/controller/MainController.java)
- [app/src/main/java/org/jd/gui/view/MainView.java](app/src/main/java/org/jd/gui/view/MainView.java)
- [app/src/main/resources/org/jd/gui/images/jd_icon_32.png](app/src/main/resources/org/jd/gui/images/jd_icon_32.png)
- [services/src/main/java/org/jd/gui/service/indexer/ZipFileIndexerProvider.java](services/src/main/java/org/jd/gui/service/indexer/ZipFileIndexerProvider.java)
- [services/src/main/java/org/jd/gui/service/sourcesaver/ZipFileSourceSaverProvider.java](services/src/main/java/org/jd/gui/service/sourcesaver/ZipFileSourceSaverProvider.java)
- [services/src/main/resources/META-INF/services/org.jd.gui.spi.ContainerFactory](services/src/main/resources/META-INF/services/org.jd.gui.spi.ContainerFactory)
- [services/src/main/resources/META-INF/services/org.jd.gui.spi.FileLoader](services/src/main/resources/META-INF/services/org.jd.gui.spi.FileLoader)
- [services/src/main/resources/META-INF/services/org.jd.gui.spi.TreeNodeFactory](services/src/main/resources/META-INF/services/org.jd.gui.spi.TreeNodeFactory)

</details>



This document describes the high-level architecture of JD-GUI, explaining how its main components interact to provide Java decompilation functionality. It covers the overall system structure, the MVC pattern implementation, the Service Provider Interface (SPI) system, and an overview of key subsystems.

For information about specific features and capabilities, see [Core Functionality](#4), and for build system details, see [Build System](#3).

## Overall System Architecture

JD-GUI implements a Model-View-Controller (MVC) architecture with a highly modular design built around a Service Provider Interface (SPI) system. This approach allows the application to be extended with new functionality without modifying core components.

```mermaid
graph TD
    subgraph "Application Entry Point"
        App[App] --> MainController
    end
    
    subgraph "MVC Architecture"
        MainController --> MainView
        MainController --> "Model(s)"
        MainView --> "UI Components"
    end
    
    subgraph "Service Provider Interface Layer"
        MainController --> API["API Interface"]
        API --> Services
    end
    
    subgraph "Services"
        Services --> FileLoaderService["FileLoaderService"]
        Services --> ContainerFactoryService["ContainerFactoryService"]
        Services --> TreeNodeFactoryService["TreeNodeFactoryService"]
        Services --> IndexerService["IndexerService"]
        Services --> SourceLoaderService["SourceLoaderService"]
        Services --> SourceSaverService["SourceSaverService"]
        Services --> PanelFactoryService["PanelFactoryService"]
        Services --> TypeFactoryService["TypeFactoryService"]
    end
    
    subgraph "UI Components"
        "UI Components" --> MainTabbedPanel
        "UI Components" --> TreeTabbedPanel
        "UI Components" --> ToolBar
        "UI Components" --> MenuBar
    end
    
    subgraph "Content Display"
        MainTabbedPanel --> ClassFilePage
        MainTabbedPanel --> JavaFilePage
        MainTabbedPanel --> OtherPages
    end

    style App fill:#fff,stroke:#333,stroke-width:2px
    style MainController fill:#fff,stroke:#333,stroke-width:2px
    style API fill:#fff,stroke:#333,stroke-width:2px
```

Sources: [app/src/main/java/org/jd/gui/App.java:61-62](), [app/src/main/java/org/jd/gui/controller/MainController.java:56-75](), [app/src/main/java/org/jd/gui/view/MainView.java:41-86]()

## The Application Lifecycle

```mermaid
sequenceDiagram
    participant App
    participant MainController
    participant Services
    participant MainView
    
    App->>MainController: 1. create(configuration)
    MainController->>MainView: 2. create view
    MainController->>MainController: 3. initialize controllers
    App->>MainController: 4. show(files)
    MainController->>MainView: 5. show UI
    
    Note over MainController,Services: Background services initialization
    MainController->>Services: 6. initialize services
    
    alt Files provided at startup
        MainController->>MainController: 7. openFiles(files)
    end
    
    Note over App: Application running...
    
    loop User actions
        MainView->>MainController: handleUserAction()
        MainController->>Services: useService()
        Services->>MainController: result
        MainController->>MainView: updateUI()
    end
```

Sources: [app/src/main/java/org/jd/gui/App.java:28-64](), [app/src/main/java/org/jd/gui/controller/MainController.java:76-168]()

## MVC Pattern Implementation

JD-GUI follows the Model-View-Controller architectural pattern to separate concerns and improve maintainability:

- **Model**: Represented by multiple classes like `Configuration`, `History`, and data structures maintained by the services
- **View**: Implemented by `MainView` and various UI components
- **Controller**: The `MainController` class serves as the central controller, with several specialized controllers for specific features

### Controller Layer

The `MainController` class is the central coordinator of the application. It:

1. Implements the `API` interface that provides services to other components
2. Creates and manages the main view
3. Initializes background services
4. Handles user actions passed from the view
5. Coordinates between the view and services

Several specialized controllers handle specific functionality:

- `GoToController`: Handles line navigation
- `OpenTypeController`: Manages the "Open Type" feature
- `SaveAllSourcesController`: Controls saving source files
- `SearchInConstantPoolsController`: Manages constant pool searches

Sources: [app/src/main/java/org/jd/gui/controller/MainController.java:56-704]()

### View Layer

The view layer is primarily implemented by the `MainView` class, which:

1. Creates and manages the main application frame
2. Organizes UI components (menu, toolbar, tabs, panels)
3. Handles UI events and forwards them to the controller
4. Updates the UI based on controller instructions

The `MainTabbedPanel` is a key component that manages content display through tabs.

Sources: [app/src/main/java/org/jd/gui/view/MainView.java:41-458]()

## Service Provider Interface (SPI) System

JD-GUI uses Java's Service Provider Interface (SPI) mechanism to implement a plugin architecture. This allows the application to be extended with new functionality without modifying core code.

```mermaid
graph TB
    subgraph "SPI System"
        MainController --> API
        API --> SPIs
        SPIs --> Implementations
    end
    
    subgraph "Service Provider Interfaces"
        SPIs --> FileLoader["FileLoader SPI"]
        SPIs --> ContainerFactory["ContainerFactory SPI"]
        SPIs --> TreeNodeFactory["TreeNodeFactory SPI"]
        SPIs --> Indexer["Indexer SPI"]
        SPIs --> SourceSaver["SourceSaver SPI"]
        SPIs --> PanelFactory["PanelFactory SPI"]
        SPIs --> TypeFactory["TypeFactory SPI"]
    end
    
    subgraph "Service Implementations"
        Implementations --> JarFileLoader["JarFileLoaderProvider"]
        Implementations --> ClassFileLoader["ClassFileLoaderProvider"]
        Implementations --> JarContainer["JarContainerFactoryProvider"]
        Implementations --> ClassTreeNode["ClassFileTreeNodeFactoryProvider"]
        Implementations --> ZipIndexer["ZipFileIndexerProvider"]
        Implementations --> JavaFileIndexer["JavaFileIndexerProvider"]
        Implementations --> ClassSourceSaver["ClassFileSourceSaverProvider"]
        Implementations --> ZipSourceSaver["ZipFileSourceSaverProvider"]
    end
    
    subgraph "Service Registration"
        Registration["META-INF/services files"] --> Implementations
    end
```

The SPI system works as follows:

1. SPI interfaces define extension points for functionality
2. Provider classes implement these interfaces
3. Providers are registered in `META-INF/services` files
4. Service loader classes discover and instantiate providers at runtime
5. The `MainController` accesses providers through service facades

Key SPI interfaces include:

- `FileLoader`: Loads different file types
- `ContainerFactory`: Creates containers for different file formats
- `TreeNodeFactory`: Creates tree nodes for navigation
- `Indexer`: Indexes content for search and navigation
- `SourceSaver`: Saves decompiled or original sources
- `PanelFactory`: Creates panels for different content types
- `TypeFactory`: Handles Java type information

Sources: [services/src/main/resources/META-INF/services/org.jd.gui.spi.TreeNodeFactory:1-35](), [services/src/main/resources/META-INF/services/org.jd.gui.spi.ContainerFactory:1-7](), [services/src/main/resources/META-INF/services/org.jd.gui.spi.FileLoader:1-10](), [app/src/main/java/org/jd/gui/controller/MainController.java:629-647]()

## Key Subsystems

### Container and Navigation System

The Container system provides a uniform abstraction for accessing content from various sources (JAR files, directories, etc.) and allows standardized navigation across different file formats.

```mermaid
graph TD
    subgraph "Container System"
        ContainerFactory --> Containers
        Containers --> JarContainer["JarContainer"]
        Containers --> WarContainer["WarContainer"]
        Containers --> GenericContainer["GenericContainer"]
        
        Containers --> Entries["Container.Entry"]
        Entries --> RootEntry["Root Entry"]
        Entries --> ChildEntries["Child Entries"]
    end
    
    subgraph "Navigation System"
        Entries --> TreeNodeFactory
        TreeNodeFactory --> TreeNodes
        TreeNodes --> ClassFileTreeNode["ClassFileTreeNode"]
        TreeNodes --> PackageTreeNode["PackageTreeNode"]
        TreeNodes --> JarFileTreeNode["JarFileTreeNode"]
    end
    
    subgraph "Content Display"
        Entries --> PanelFactory
        PanelFactory --> ClassFilePage
        PanelFactory --> JavaFilePage
    end
```

Key concepts:

- `Container`: Represents a file container (JAR, WAR, directory)
- `Container.Entry`: Represents a file or directory within a container
- `TreeNodeFactory`: Creates tree nodes for navigation based on entry types
- `PanelFactory`: Creates panels to display content based on entry types

Sources: [services/src/main/resources/META-INF/services/org.jd.gui.spi.ContainerFactory:1-7](), [app/src/main/java/org/jd/gui/controller/MainController.java:637]()

### Decompilation Process Flow

```mermaid
sequenceDiagram
    participant User
    participant MainController
    participant ClassFilePage
    participant Decompiler
    participant SourceLoader
    
    User->>MainController: Open .class file
    MainController->>ClassFilePage: Create page
    
    alt Source available
        ClassFilePage->>SourceLoader: Try to load source
        SourceLoader-->>ClassFilePage: Return source
    else Decompile
        ClassFilePage->>Decompiler: Decompile class
        Decompiler-->>ClassFilePage: Return decompiled code
    end
    
    ClassFilePage->>MainController: Display code
    
    Note over SourceLoader: Background source loading
    ClassFilePage->>SourceLoader: loadSource(entry, listener)
    SourceLoader-->>ClassFilePage: sourceLoaded(source)
    ClassFilePage->>ClassFilePage: Replace decompiled with source
```

The decompilation process:

1. When a class file is opened, JD-GUI attempts to find the original source
2. If unavailable, it decompiles the bytecode
3. In the background, JD-GUI continues searching for original sources, potentially from Maven repositories
4. If original source is found, it replaces the decompiled code

Sources: [app/src/main/java/org/jd/gui/controller/MainController.java:684-703]()

### Indexing and Search System

JD-GUI provides indexing and search capabilities to navigate through code easily:

```mermaid
graph TD
    subgraph "Indexing"
        IndexerService --> Indexers
        Indexers --> JavaFileIndexer["JavaFileIndexerProvider"]
        Indexers --> ZipFileIndexer["ZipFileIndexerProvider"]
        
        Indexers --> Indexes["Indexes"]
        Indexes --> TypeDeclarations["Type Declarations"]
        Indexes --> MethodReferences["Method References"]
        Indexes --> FieldReferences["Field References"]
        Indexes --> StringReferences["String References"]
    end
    
    subgraph "Search Features"
        TypeDeclarations --> OpenType["Open Type"]
        TypeDeclarations --> TypeHierarchy["Type Hierarchy"]
        MethodReferences --> SearchInConstantPools["Search in Constant Pools"]
        FieldReferences --> SearchInConstantPools
        StringReferences --> SearchInConstantPools
    end
```

The indexing system:

1. Scans files to build indexes of type declarations, methods, fields, and strings
2. Provides data for search features like "Open Type" and "Search in Constant Pools"
3. Maintains indexes for each open container
4. Updates indexes when containers are opened or closed

Sources: [services/src/main/java/org/jd/gui/service/indexer/ZipFileIndexerProvider.java:1-34](), [app/src/main/java/org/jd/gui/controller/MainController.java:601-626](), [app/src/main/java/org/jd/gui/controller/MainController.java:649-682]()

## Communication Between Components

```mermaid
flowchart TD
    subgraph "Event-Based Communication"
        MainView -->|"Events"| MainController
        MainController -->|"Callbacks"| MainView
    end
    
    subgraph "Service-Based Communication"
        MainController -->|"API calls"| Services
        Services -->|"Results"| MainController
    end
    
    subgraph "Listener Communication"
        Components -->|"Register listeners"| OtherComponents
        OtherComponents -->|"Notify listeners"| Components
    end
    
    subgraph "Preferences Communication"
        MainController -->|"getPreferences()"| Components
        Components -->|"preferencesChanged()"| Components
    end
```

Communication mechanisms:

1. **Event-Based**: UI components trigger events that are handled by controllers
2. **Service-Based**: Controllers access functionality through service interfaces
3. **Listener Pattern**: Components register listeners for notifications
4. **Preferences System**: Global preferences change notifications

Sources: [app/src/main/java/org/jd/gui/controller/MainController.java:400-416](), [app/src/main/java/org/jd/gui/view/MainView.java:264-310]()

## Source Storage and Saving

JD-GUI provides a mechanism to save decompiled sources:

```mermaid
graph TD
    subgraph "Source Saving"
        SourceSaverService --> SourceSavers
        SourceSavers --> ClassFileSourceSaver["ClassFileSourceSaverProvider"]
        SourceSavers --> ZipFileSourceSaver["ZipFileSourceSaverProvider"]
        
        ClassFileSourceSaver --> SaveSingleFile["Save Single Source"]
        ZipFileSourceSaver --> SaveAllSources["Save All Sources"]
    end
    
    subgraph "Source Loading"
        SourceLoaderService --> SourceLoaders
        SourceLoaders --> FileSystemSourceLoader["FileSystemSourceLoaderProvider"]
        SourceLoaders --> MavenSourceLoader["MavenOrgSourceLoaderProvider"]
        
        SourceLoaders --> LoadSource["Load Original Source"]
    end
```

Key source handling features:

1. **Source Loading**: Attempts to find original source before using decompiled code
2. **Source Saving**: Saves decompiled or original sources to files
3. **Multiple Formats**: Supports saving single files or entire structures

Sources: [services/src/main/java/org/jd/gui/service/sourcesaver/ZipFileSourceSaverProvider.java:1-67](), [app/src/main/java/org/jd/gui/controller/MainController.java:234-240]()

## Extension Points

JD-GUI's architecture provides several extension points for adding new functionality:

1. **File Type Support**: Add support for new file types by implementing `FileLoader` and `ContainerFactory` interfaces
2. **UI Components**: Add new panel types by implementing the `PanelFactory` interface
3. **Tree Navigation**: Support new file formats in the tree by implementing `TreeNodeFactory`
4. **Content Indexing**: Add indexing for new content types by implementing `Indexer`
5. **Source Saving**: Add source saving for new formats by implementing `SourceSaver`

Each extension point uses Java's SPI mechanism with providers registered in `META-INF/services` files.

Sources: [services/src/main/resources/META-INF/services/org.jd.gui.spi.TreeNodeFactory:1-35](), [services/src/main/resources/META-INF/services/org.jd.gui.spi.ContainerFactory:1-7]()

---

# Page: MVC Pattern

# MVC Pattern

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/src/main/java/org/jd/gui/App.java](app/src/main/java/org/jd/gui/App.java)
- [app/src/main/java/org/jd/gui/controller/MainController.java](app/src/main/java/org/jd/gui/controller/MainController.java)
- [app/src/main/java/org/jd/gui/view/AboutView.java](app/src/main/java/org/jd/gui/view/AboutView.java)
- [app/src/main/java/org/jd/gui/view/GoToView.java](app/src/main/java/org/jd/gui/view/GoToView.java)
- [app/src/main/java/org/jd/gui/view/MainView.java](app/src/main/java/org/jd/gui/view/MainView.java)
- [app/src/main/java/org/jd/gui/view/OpenTypeHierarchyView.java](app/src/main/java/org/jd/gui/view/OpenTypeHierarchyView.java)
- [app/src/main/java/org/jd/gui/view/OpenTypeView.java](app/src/main/java/org/jd/gui/view/OpenTypeView.java)
- [app/src/main/java/org/jd/gui/view/PreferencesView.java](app/src/main/java/org/jd/gui/view/PreferencesView.java)
- [app/src/main/java/org/jd/gui/view/SaveAllSourcesView.java](app/src/main/java/org/jd/gui/view/SaveAllSourcesView.java)
- [app/src/main/java/org/jd/gui/view/SearchInConstantPoolsView.java](app/src/main/java/org/jd/gui/view/SearchInConstantPoolsView.java)
- [app/src/main/java/org/jd/gui/view/SelectLocationView.java](app/src/main/java/org/jd/gui/view/SelectLocationView.java)
- [app/src/main/resources/org/jd/gui/images/jd_icon_32.png](app/src/main/resources/org/jd/gui/images/jd_icon_32.png)

</details>



This page describes the Model-View-Controller (MVC) architectural pattern as implemented in JD-GUI. It explains how the application is structured around this pattern, the key classes involved, and the flow of data and control between components. For information about the extensible Service Provider Interface (SPI) system, see [Service Provider Interface System](#2.2).

## Overview of MVC in JD-GUI

The Model-View-Controller pattern separates an application into three interconnected components to help organize code and promote maintainability. JD-GUI uses this pattern as the foundation of its architecture.

```mermaid
flowchart TD
    subgraph "Controller"
        MainController["MainController"]
        SecondaryControllers["Secondary Controllers\n(OpenType, GoTo, etc.)"]
    end
    
    subgraph "View"
        MainView["MainView"]
        Dialogs["Dialog Views\n(AboutView, etc.)"]
        Panels["Panel Components"]
    end
    
    subgraph "Model"
        Configuration["Configuration"]
        History["History"]
        Containers["Container Models"]
        Indexes["Indexes"]
    end
    
    User(("User")) -->|"Interacts with"| View
    View -->|"Notifies via\ncallbacks"| Controller
    Controller -->|"Updates"| Model
    Controller -->|"Updates"| View
    Model -.->|"State changes"| Controller
```

**Key Characteristics of JD-GUI's MVC Implementation:**

1. **Centralized Control**: The `MainController` acts as the primary orchestrator of the application.
2. **Callback-based Communication**: Views notify controllers of user actions through callback functions.
3. **Multiple Controllers**: Beyond the main controller, specialized controllers handle specific functionalities.
4. **Model Independence**: Model classes are independent of views and controllers.

Sources: [app/src/main/java/org/jd/gui/controller/MainController.java:56-704](), [app/src/main/java/org/jd/gui/view/MainView.java:41-458](), [app/src/main/java/org/jd/gui/App.java:23-88]()

## Model Components

The Model in JD-GUI represents the application's data and business logic. Key model components include:

```mermaid
classDiagram
    class Configuration {
        -mainWindowLocation: Point
        -mainWindowSize: Dimension
        -mainWindowMaximize: boolean
        -preferences: Map<String, String>
        +getPreferences(): Map
        +setRecentLoadDirectory(File)
        +setRecentSaveDirectory(File)
    }
    
    class History {
        -history: List~URI~
        -index: int
        +add(URI)
        +backward(): URI
        +forward(): URI
        +canBackward(): boolean
        +canForward(): boolean
    }
    
    class Container {
        +getRoot(): Entry
        +getEntry(path): Entry
    }
    
    class Indexes {
        -indexes: Map<String, Map>
        +getIndex(String): Map
    }
    
    MainController --> "1" Configuration: uses
    MainController --> "1" History: uses
    MainController --> "*" Container: manages
    MainController --> "*" Indexes: manages
```

1. **Configuration**: Stores application settings, window size and position, and user preferences.
   - Used by `MainController` to save and restore application state.
   - Accessed through `getPreferences()` to apply user preferences to various components.

2. **History**: Tracks the navigation history of URIs visited within the application.
   - Enables backward and forward navigation.
   - Maintained by `MainController` which adds URIs as the user navigates.

3. **Container Models**: Represent file containers like JARs, WARs, and directories.
   - Abstraction over different file systems and archives.
   - Provide uniform access to entries through a `Container.Entry` interface.

4. **Indexes**: Store indexed data for search and navigation capabilities.
   - Built by indexers for each container.
   - Used for features like "Open Type" and "Search in Constant Pools".

Sources: [app/src/main/java/org/jd/gui/controller/MainController.java:57-70](), [app/src/main/java/org/jd/gui/controller/MainController.java:647-682]()

## View Components

The View in JD-GUI is responsible for displaying the UI and capturing user input. The view hierarchy is organized as follows:

```mermaid
classDiagram
    class MainView {
        -mainFrame: JFrame
        -mainTabbedPanel: MainTabbedPanel
        -findPanel: Box
        -recentFiles: JMenu
        +show(location, size, maximize)
        +addMainPanel(title, icon, tip, component)
        +updateHistoryActions()
        +openUri(URI): boolean
    }
    
    class DialogViews {
        <<interface>>
    }
    
    class AboutView {
        -aboutDialog: JDialog
        +show()
    }
    
    class OpenTypeView {
        -openTypeDialog: JDialog
        -openTypeList: JList
        +show()
        +updateList(Map)
    }
    
    class SearchInConstantPoolsView {
        -searchInConstantPoolsDialog: JDialog
        -searchInConstantPoolsTree: Tree
        +show()
        +updateTree(Collection, int)
    }
    
    MainView --> DialogViews
    DialogViews <|.. AboutView
    DialogViews <|.. OpenTypeView
    DialogViews <|.. SearchInConstantPoolsView
```

1. **MainView**: The primary view class that creates and manages the main application window.
   - Creates the main window components (menu, toolbar, tabbed panels).
   - Registers callbacks with the controller for user actions.
   - Methods like `addMainPanel()` update the UI based on controller instructions.
   - Implements `UriOpenable` to handle opening URIs in the appropriate panels.

2. **Dialog Views**: Secondary windows for specific functionalities.
   - **AboutView**: Displays application information.
   - **OpenTypeView**: Allows searching and selecting Java types.
   - **SearchInConstantPoolsView**: Provides interface for searching constant pools.
   - **GoToView**: Enables jumping to specific line numbers.
   - **PreferencesView**: Shows and manages user preferences.

3. **Panel Components**: Content display panels within the main tabbed interface.
   - Implement features like `ContentSearchable`, `ContentSavable`, etc.
   - Provide specialized display for different file types (class, Java source, etc.).

The view components use the Observer pattern through callbacks to notify controllers of user actions, without direct references to controller classes, maintaining separation of concerns.

Sources: [app/src/main/java/org/jd/gui/view/MainView.java:41-458](), [app/src/main/java/org/jd/gui/view/AboutView.java:24-136](), [app/src/main/java/org/jd/gui/view/SearchInConstantPoolsView.java:36-434]()

## Controller Components

Controllers in JD-GUI coordinate user actions with model updates and view changes. The controller hierarchy includes:

```mermaid
classDiagram
    class API {
        <<interface>>
        +openURI(URI): boolean
        +addURI(URI)
        +addPanel(title, icon, tip, component)
        +getPreferences(): Map
    }
    
    class MainController {
        -configuration: Configuration
        -mainView: MainView
        -history: History
        -executor: ScheduledExecutorService
        +show(files)
        +openFile(File)
        +openURI(URI): boolean
        +getCollectionOfFutureIndexes()
    }
    
    class SecondaryControllers {
        <<interface>>
    }
    
    class OpenTypeController {
        -api: API
        -view: OpenTypeView
        +show(indexes, callback)
    }
    
    class GoToController {
        -configuration: Configuration
        -view: GoToView
        +show(navigator, callback)
    }
    
    API <|.. MainController: implements
    MainController --> SecondaryControllers: creates and uses
    SecondaryControllers <|.. OpenTypeController
    SecondaryControllers <|.. GoToController
```

1. **MainController**: The central controller that coordinates the application.
   - Implements the `API` interface to provide application services.
   - Creates and initializes the MainView.
   - Handles user actions from the MainView through callbacks.
   - Creates and manages secondary controllers.
   - Coordinates access to models and updates views.

2. **Secondary Controllers**: Specialized controllers for specific functionalities.
   - **GoToController**: Manages navigation to specific line numbers.
   - **OpenTypeController**: Handles type search and selection.
   - **OpenTypeHierarchyController**: Manages type hierarchy navigation.
   - **PreferencesController**: Handles user preference management.
   - **SearchInConstantPoolsController**: Coordinates constant pool searches.
   - **SaveAllSourcesController**: Manages saving all source files.

3. **Initialization Flow**:
   - `App` creates `MainController` with `Configuration`.
   - `MainController` initializes `MainView` with callbacks.
   - `MainController` creates secondary controllers when needed.

The controller layer insulates the model from direct view access and vice versa, maintaining separation of concerns and enabling easier modification of either component.

Sources: [app/src/main/java/org/jd/gui/controller/MainController.java:56-704](), [app/src/main/java/org/jd/gui/App.java:61-62]()

## Flow of Control in the MVC Pattern

To illustrate how the MVC pattern operates in JD-GUI, let's examine the flow of control for common user actions:

### Opening a File Flow

```mermaid
sequenceDiagram
    participant User
    participant MainView
    participant MainController
    participant FileLoaderService
    participant Container
    participant PanelFactory
    participant MainTabbedPanel
    
    User->>MainView: Click "Open File"
    MainView->>MainController: onOpen()
    MainController->>FileLoaderService: getFileLoader(file)
    FileLoaderService-->>MainController: FileLoader
    MainController->>FileLoaderService: loader.accept(file)
    MainController->>MainController: openURI(file.toURI())
    MainController->>MainView: openUri(uri)
    MainView->>MainTabbedPanel: openUri(uri)
    MainController->>Container: getContainerFactory(rootPath).make(rootPath)
    MainController->>PanelFactory: get(container)
    PanelFactory-->>MainController: Panel
    MainController->>MainTabbedPanel: addPanel(title, icon, tip, component)
    MainTabbedPanel-->>MainView: Update UI
    MainView-->>User: Display file content
```

1. The user clicks "Open File" in the UI.
2. `MainView` invokes the `onOpen()` callback in `MainController`.
3. `MainController` checks if the file is valid and gets the appropriate file loader.
4. `MainController` opens the URI and updates the history.
5. `MainController` creates the appropriate panel for the file type.
6. `MainController` adds the panel to the `MainView`.
7. `MainView` updates to display the file content.

### Preference Change Flow

```mermaid
sequenceDiagram
    participant User
    participant MainView
    participant MainController
    participant PreferencesController
    participant PreferencesView
    participant Configuration
    participant Component
    
    User->>MainView: Click "Preferences"
    MainView->>MainController: onPreferences()
    MainController->>PreferencesController: show(callback)
    PreferencesController->>PreferencesView: show(callback)
    PreferencesView-->>User: Display preferences dialog
    User->>PreferencesView: Change preferences and click OK
    PreferencesView->>Configuration: savePreferences(preferences)
    PreferencesView->>PreferencesController: Execute callback
    PreferencesController->>MainController: Execute callback
    MainController->>MainController: checkPreferencesChange(currentPage)
    MainController->>Component: preferencesChanged(preferences)
    MainController->>MainView: preferencesChanged(preferences)
    MainView-->>User: Update UI based on new preferences
```

1. The user clicks "Preferences" in the UI.
2. `MainView` calls the `onPreferences()` method in `MainController`.
3. `MainController` shows the `PreferencesController`.
4. `PreferencesController` shows the `PreferencesView`.
5. The user changes preferences and clicks OK.
6. `PreferencesView` saves the preferences and executes the callback.
7. `MainController` checks which components need to be updated.
8. Components are notified of the preference changes and update accordingly.

These flows demonstrate how the MVC pattern in JD-GUI separates concerns while enabling complex interactions:
- The View captures user input but delegates processing to the Controller.
- The Controller coordinates between the Model and View without either directly accessing the other.
- The Model stores application state independently of how it's displayed.

Sources: [app/src/main/java/org/jd/gui/controller/MainController.java:171-202](), [app/src/main/java/org/jd/gui/controller/MainController.java:388-417]()

## Communication Between MVC Components

JD-GUI implements several patterns for communication between MVC components:

### 1. Callback Registration

```mermaid
flowchart LR
    Controller["MainController"]
    View["MainView"]
    
    Controller -->|"Creates with callbacks"| View
    View -->|"Invokes callbacks\non user action"| Controller
```

The MainController registers callbacks with the MainView during initialization, allowing the view to notify the controller of user actions without holding a direct reference to the controller class:

```java
mainView = new MainView(
    configuration, this, history,
    e -> onOpen(),          // Open action callback
    e -> onClose(),         // Close action callback
    e -> onSaveSource(),    // Save action callback
    // ... more callbacks ...
    page -> onCurrentPageChanged((JComponent)page),
    file -> openFile((File)file));
```

Sources: [app/src/main/java/org/jd/gui/controller/MainController.java:86-114]()

### 2. Feature Interfaces

JD-GUI uses feature interfaces to enable components to provide specific capabilities without exposing their implementation details. These interfaces allow the controller to interact with different view components in a uniform way:

| Interface | Purpose | Implementers |
|-----------|---------|--------------|
| `UriGettable` | Provides access to the URI associated with a component | Panel components |
| `ContentSavable` | Allows content to be saved | Content panels |
| `ContentSearchable` | Enables text search within content | Text panels |
| `ContentSelectable` | Allows text selection | Text panels |
| `PreferencesChangeListener` | Notifies of preference changes | Various components |
| `IndexesChangeListener` | Notifies of index changes | Search-related components |

This approach allows views to declare capabilities without binding to specific controller implementations, maintaining MVC separation.

Sources: [app/src/main/java/org/jd/gui/controller/MainController.java:209-231](), [app/src/main/java/org/jd/gui/controller/MainController.java:400-429]()

### 3. API Interface

The MainController implements the API interface to provide services to other components:

```mermaid
classDiagram
    class API {
        <<interface>>
        +openURI(URI): boolean
        +addURI(URI)
        +addPanel(title, icon, tip, component)
        +getPreferences(): Map
        +getSource(entry): String
        +loadSource(entry, listener)
    }
    
    API <|.. MainController: implements
    Component ..> API: uses
```

This approach allows components to access application services without direct coupling to the MainController implementation, supporting modularity and testability.

Sources: [app/src/main/java/org/jd/gui/controller/MainController.java:549-703]()

## Benefits of MVC in JD-GUI

The MVC architecture provides several advantages for JD-GUI:

1. **Separation of Concerns**: UI code (views) is separate from business logic (controllers) and data (models), making the code more maintainable.

2. **Modularity**: New views can be added without changing controllers or models, as demonstrated by the various dialog views.

3. **Reusability**: View components can be reused with different controllers, and models can be accessed by multiple controllers.

4. **Extensibility**: The SPI architecture builds on the MVC foundation to allow third-party extensions without modifying core code.

5. **Testability**: Components can be tested in isolation due to the clear separation of responsibilities.

6. **Parallel Development**: UI designers can work on views while developers focus on controllers and models.

This separation is particularly valuable in JD-GUI due to its complex UI with multiple panels, dialogs, and interaction patterns, all coordinated through a consistent architecture.

Sources: [app/src/main/java/org/jd/gui/controller/MainController.java:56-704](), [app/src/main/java/org/jd/gui/view/MainView.java:41-458]()

## Conclusion

JD-GUI implements the MVC pattern with a clear separation between:
- **Models** that store application data and state (Configuration, History, Containers)
- **Views** that display the UI and capture user input (MainView and dialog views)
- **Controllers** that coordinate between models and views (MainController and secondary controllers)

Communication between these components happens through callbacks, feature interfaces, and the API interface, maintaining separation while enabling complex interactions. This architecture supports JD-GUI's extensible design and provides a foundation for its plugin system through the Service Provider Interface (SPI).

Sources: [app/src/main/java/org/jd/gui/controller/MainController.java](), [app/src/main/java/org/jd/gui/view/MainView.java](), [app/src/main/java/org/jd/gui/App.java]()

---

# Page: Service Provider Interface System

# Service Provider Interface System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [api/src/main/java/org/jd/gui/api/API.java](api/src/main/java/org/jd/gui/api/API.java)
- [api/src/main/java/org/jd/gui/spi/SourceLoader.java](api/src/main/java/org/jd/gui/spi/SourceLoader.java)
- [app/src/main/java/org/jd/gui/service/sourceloader/SourceLoaderService.java](app/src/main/java/org/jd/gui/service/sourceloader/SourceLoaderService.java)
- [services/src/main/java/org/jd/gui/service/indexer/ZipFileIndexerProvider.java](services/src/main/java/org/jd/gui/service/indexer/ZipFileIndexerProvider.java)
- [services/src/main/java/org/jd/gui/service/preferencespanel/MavenOrgSourceLoaderPreferencesProvider.java](services/src/main/java/org/jd/gui/service/preferencespanel/MavenOrgSourceLoaderPreferencesProvider.java)
- [services/src/main/java/org/jd/gui/service/sourceloader/MavenOrgSourceLoaderProvider.java](services/src/main/java/org/jd/gui/service/sourceloader/MavenOrgSourceLoaderProvider.java)
- [services/src/main/java/org/jd/gui/service/sourcesaver/ZipFileSourceSaverProvider.java](services/src/main/java/org/jd/gui/service/sourcesaver/ZipFileSourceSaverProvider.java)
- [services/src/main/java/org/jd/gui/view/component/DynamicPage.java](services/src/main/java/org/jd/gui/view/component/DynamicPage.java)
- [services/src/main/resources/META-INF/services/org.jd.gui.spi.ContainerFactory](services/src/main/resources/META-INF/services/org.jd.gui.spi.ContainerFactory)
- [services/src/main/resources/META-INF/services/org.jd.gui.spi.FileLoader](services/src/main/resources/META-INF/services/org.jd.gui.spi.FileLoader)
- [services/src/main/resources/META-INF/services/org.jd.gui.spi.TreeNodeFactory](services/src/main/resources/META-INF/services/org.jd.gui.spi.TreeNodeFactory)

</details>



This page documents the Service Provider Interface (SPI) architecture that enables JD-GUI's extensibility. The SPI system provides a modular approach to extend JD-GUI's functionality without modifying the core codebase. For information about the overall architecture, see [Architecture](#2).

## Overview

JD-GUI implements the Java Service Provider Interface (SPI) pattern to create a highly extensible application. The SPI pattern allows the core application to dynamically discover and load service implementations at runtime. This design enables developers to add support for new file formats, decompilation techniques, and UI components through plugins without modifying the core codebase.

Sources: [api/src/main/java/org/jd/gui/api/API.java:34-49]()

## SPI Architecture

```mermaid
graph TD
    subgraph "Core"
        API["API Interface"] --> SPIInterfaces["SPI Interfaces"]
        Services["Service Classes"] --> ExtensionService["ExtensionService"]
        ExtensionService --> SPIImplementations["Service Implementations"]
    end
    
    subgraph "SPI Interfaces"
        SPIInterfaces --> TreeNodeFactory["TreeNodeFactory"]
        SPIInterfaces --> FileLoader["FileLoader"]
        SPIInterfaces --> ContainerFactory["ContainerFactory"]
        SPIInterfaces --> SourceLoader["SourceLoader"]
        SPIInterfaces --> Indexer["Indexer"]
        SPIInterfaces --> SourceSaver["SourceSaver"]
        SPIInterfaces --> TypeFactory["TypeFactory"]
        SPIInterfaces --> PanelFactory["PanelFactory"]
        SPIInterfaces --> PreferencesPanel["PreferencesPanel"]
    end
    
    subgraph "META-INF/services"
        ServiceRegistration["Service Registration Files"] --> TreeNodeFactoryFile["org.jd.gui.spi.TreeNodeFactory"]
        ServiceRegistration --> FileLoaderFile["org.jd.gui.spi.FileLoader"]
        ServiceRegistration --> ContainerFactoryFile["org.jd.gui.spi.ContainerFactory"]
        ServiceRegistration --> SourceLoaderFile["org.jd.gui.spi.SourceLoader"]
    end
    
    API --> ServiceLookup["Service Lookup Methods"]
    ServiceLookup --> getFileLoader["getFileLoader()"]
    ServiceLookup --> getSourceLoader["getSourceLoader()"]
    ServiceLookup --> getTreeNodeFactory["getTreeNodeFactory()"]
```

The diagram illustrates the SPI architecture in JD-GUI. The core API provides methods to access various services through SPI interfaces. Service implementations are registered in `META-INF/services` directory and loaded by the ExtensionService.

Sources: [api/src/main/java/org/jd/gui/api/API.java:34-49](), [app/src/main/java/org/jd/gui/service/sourceloader/SourceLoaderService.java:23]()

## Core SPI Interfaces

JD-GUI defines multiple SPI interfaces that plugins can implement to extend functionality:

| SPI Interface | Purpose | Example Implementation | 
|---------------|---------|------------------------|
| `TreeNodeFactory` | Creates tree nodes for navigation | `ClassFileTreeNodeFactoryProvider` |
| `FileLoader` | Loads different file types | `JarFileLoaderProvider` |
| `ContainerFactory` | Creates containers for different archive types | `JarContainerFactoryProvider` |
| `SourceLoader` | Finds or retrieves source code | `MavenOrgSourceLoaderProvider` |
| `Indexer` | Indexes code for search functionality | `ZipFileIndexerProvider` |
| `SourceSaver` | Saves decompiled source code | `ZipFileSourceSaverProvider` |
| `TypeFactory` | Creates type models | Various implementations |
| `PanelFactory` | Creates UI panels | Various implementations |
| `PreferencesPanel` | Creates settings panels | `MavenOrgSourceLoaderPreferencesProvider` |

Sources: [api/src/main/java/org/jd/gui/spi/SourceLoader.java](), [services/src/main/java/org/jd/gui/service/sourcesaver/ZipFileSourceSaverProvider.java](), [services/src/main/java/org/jd/gui/service/indexer/ZipFileIndexerProvider.java]()

## Service Provider Registration

Service implementations are registered via files in the `META-INF/services` directory. Each file is named after the fully qualified interface name and contains the fully qualified class names of the implementations, one per line.

For example, the TreeNodeFactory SPI has multiple implementations registered in the following file:

```
META-INF/services/org.jd.gui.spi.TreeNodeFactory
```

A subset of the implementations for the TreeNodeFactory interface includes:

```
org.jd.gui.service.treenode.ClassFileTreeNodeFactoryProvider
org.jd.gui.service.treenode.JavaFileTreeNodeFactoryProvider
org.jd.gui.service.treenode.JarFileTreeNodeFactoryProvider
org.jd.gui.service.treenode.PackageTreeNodeFactoryProvider
...
```

The order of entries in the registration file can be important, as seen in the ContainerFactory file which specifically mentions that `GenericContainerFactoryProvider` must be the last entry.

Sources: [services/src/main/resources/META-INF/services/org.jd.gui.spi.TreeNodeFactory:1-35](), [services/src/main/resources/META-INF/services/org.jd.gui.spi.ContainerFactory:1-8](), [services/src/main/resources/META-INF/services/org.jd.gui.spi.FileLoader:1-11]()

## Service Loading Process

```mermaid
sequenceDiagram
    participant Client
    participant API as "API Interface"
    participant Service as "Service Class"
    participant ExtensionService
    participant ClassLoader
    participant Provider as "Service Provider"
    
    Client->>API: getSourceLoader(entry)
    API->>Service: SourceLoaderService.getInstance()
    Service->>ExtensionService: load(SourceLoader.class)
    ExtensionService->>ClassLoader: Load implementations
    ClassLoader-->>ExtensionService: Return loaded providers
    ExtensionService-->>Service: Return collection of providers
    Service->>Provider: For each provider: check applicability
    Provider-->>Service: Return result
    Service-->>API: Return appropriate provider
    API-->>Client: Return result
```

The diagram shows how services are loaded and used. When a client requests a service through the API, the service class uses the ExtensionService to load all registered implementations. The service then iterates through the providers to find the appropriate one for the requested operation.

Sources: [app/src/main/java/org/jd/gui/service/sourceloader/SourceLoaderService.java:23-59]()

## Example: SourceLoader SPI

The `SourceLoader` SPI is a good example of how the SPI system works in JD-GUI. It allows the application to find and load Java source code from various locations, such as local files or remote repositories.

```mermaid
graph LR
    subgraph "API Interface"
        apiMethods["API Methods"] --> getSource["getSource(entry)"]
        apiMethods --> loadSource["loadSource(entry, listener)"]
        apiMethods --> loadSourceFile["loadSourceFile(entry)"]
    end
    
    subgraph "Service Implementation"
        SourceLoaderService["SourceLoaderService"] --> providers["Collection<SourceLoader>"]
        providers --> MavenOrgSourceLoaderProvider["MavenOrgSourceLoaderProvider"]
        providers --> OtherProviders["Other SourceLoader Implementations"]
    end
    
    subgraph "Provider Implementation"
        MavenOrgSourceLoaderProvider --> getSource2["getSource() - Check cache"]
        MavenOrgSourceLoaderProvider --> loadSource2["loadSource() - Download from Maven"]
        MavenOrgSourceLoaderProvider --> loadSourceFile2["loadSourceFile() - Get or download jar"]
    end
    
    getSource --> SourceLoaderService
    loadSource --> SourceLoaderService
    loadSourceFile --> SourceLoaderService
    
    SourceLoaderService --> iterateProviders["Iterate through providers"]
    iterateProviders --> firstMatch["Return first non-null result"]
```

The `SourceLoader` interface defines three methods:
- `getSource()` - Returns source immediately if available
- `loadSource()` - Attempts to load source asynchronously
- `loadSourceFile()` - Loads the source file for saving

The `MavenOrgSourceLoaderProvider` implementation can download Java source files from Maven repositories based on the SHA-1 hash of the bytecode.

Sources: [api/src/main/java/org/jd/gui/spi/SourceLoader.java:16-21](), [services/src/main/java/org/jd/gui/service/sourceloader/MavenOrgSourceLoaderProvider.java:26-292]()

## Dynamic UI Updates with Source Loading

JD-GUI uses the SourceLoader SPI to provide a seamless experience when viewing Java classes. When a class file is opened:

1. The class file is initially decompiled and displayed
2. In the background, JD-GUI tries to find the original source code using the SourceLoader SPI
3. If the original source is found, the UI is updated to show the original source instead of the decompiled version

This process is implemented in the `DynamicPage` class, which handles the transition between decompiled code and original source code.

Sources: [services/src/main/java/org/jd/gui/view/component/DynamicPage.java:37-113]()

## Preferences Support

Some SPI implementations provide configurable preferences. For example, the `MavenOrgSourceLoaderProvider` has a corresponding preferences panel `MavenOrgSourceLoaderPreferencesProvider` that allows users to configure which package prefixes should be searched on Maven.org.

```
MavenOrgSourceLoaderPreferencesProvider:
- Enable/disable Maven.org source loading
- Configure package filters (e.g., +org +com.google -com +java +javax)
```

Sources: [services/src/main/java/org/jd/gui/service/preferencespanel/MavenOrgSourceLoaderPreferencesProvider.java:21-145]()

## Implementing New SPI Providers

To extend JD-GUI with a new feature, developers can implement the appropriate SPI interface and register it through the `META-INF/services` mechanism. For example, to add support for a new archive format:

1. Implement the `ContainerFactory` interface
2. Create a file at `META-INF/services/org.jd.gui.spi.ContainerFactory` 
3. Add the fully qualified name of your implementation class to the file

The application will automatically discover and use the new implementation.

Sources: [services/src/main/resources/META-INF/services/org.jd.gui.spi.ContainerFactory:1-8]()

## Summary

The Service Provider Interface system in JD-GUI provides a flexible and extensible architecture. It enables:

- Support for multiple file formats (JAR, WAR, EAR, ZIP, etc.)
- Various source code loading mechanisms (local files, Maven repositories)
- Different viewing and navigation components
- Indexing and search features across various file types

This modular approach allows JD-GUI to be extended with new capabilities without modifying the core codebase, making it adaptable to different use cases and environments.

---

# Page: Build System

# Build System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [api/build.gradle](api/build.gradle)
- [app/build.gradle](app/build.gradle)
- [build.gradle](build.gradle)
- [gradle/wrapper/gradle-wrapper.jar](gradle/wrapper/gradle-wrapper.jar)
- [gradle/wrapper/gradle-wrapper.properties](gradle/wrapper/gradle-wrapper.properties)
- [services/build.gradle](services/build.gradle)

</details>



## Purpose and Scope

This document describes the build system for JD-GUI, explaining how the codebase is compiled, packaged, and distributed across multiple platforms (Windows, macOS, and Linux). It covers the Gradle configuration, module organization, JAR creation process, and platform-specific packaging strategies.

Sources: [build.gradle:11-19]()

## Module Structure

JD-GUI is organized as a multi-module Gradle project consisting of three main modules:

```mermaid
graph TD
    Root["JD-GUI Root Project"]
    API["api module (v1.0.0)"]
    Services["services module"]
    App["app module"]
    
    Root --> API
    Root --> Services
    Root --> App
    
    Services --> API["compile dependency"]
    App --> API["compile dependency"]
    App -.-> Services["runtime dependency"]
    
    Services -- "compile" --> JDCore["org.jd:jd-core:1.1.3"]
    Services -- "compile" --> ANTLR["org.antlr:antlr4-runtime:4.5"]
    Services -- "compile" --> ASM["org.ow2.asm:asm:7.1"]
    Services -- "compile" --> RSyntaxTextArea["com.fifesoft:rsyntaxtextarea:3.0.4"]
    
    App -- "provided" --> OrangeExtensions["com.yuvimasory:orange-extensions:1.3.0"]
```

Each module has a specific role:
- **api**: Defines the interfaces and core abstractions
- **app**: Contains the main application and UI components
- **services**: Implements the interfaces defined in api

Sources: [api/build.gradle:1-4](), [app/build.gradle:1-9](), [services/build.gradle:1-9]()

## Build Configuration

### Core Settings

The build system uses Gradle 5.2.1 configured with:

```
rootProject.version = '1.6.6'
rootProject.ext.set('jdCoreVersion', '1.1.3')
targetCompatibility = '1.8'
sourceCompatibility = '1.8'
```

These settings establish the application version, dependency versions, and Java compatibility requirements.

Sources: [build.gradle:17-20](), [gradle/wrapper/gradle-wrapper.properties:1-7]()

### Applied Plugins

The root project applies several plugins:
- `java`: Standard Java build capabilities
- `distribution`: Package distribution creation
- `edu.sc.seis.launch4j`: Windows executable creation
- `nebula.ospackage`: Linux package creation

Sources: [build.gradle:12-15]()

### Common Configuration

Common configurations apply to all modules:
- Eclipse and IntelliJ IDEA integration
- Java 8 compatibility
- UTF-8 encoding
- Custom `provided` configuration (similar to Maven's provided scope)

Sources: [build.gradle:22-40]()

## Build and Packaging Process

The build process consists of several phases, from compilation to platform-specific package creation:

```mermaid
flowchart TD
    subgraph "Compilation"
        CompileModules["Compile all modules"] --> CollectOutput["Collect compiled output"]
    end
    
    subgraph "Packaging"
        CollectOutput --> MergeSPI["Merge SPI configuration files"]
        MergeSPI --> CreateJAR["Create single JAR with dependencies"]
        CreateJAR --> ProGuard["Minify with ProGuard"]
    end
    
    subgraph "Distribution"
        ProGuard --> CreateExe["Create Windows EXE"]
        ProGuard --> CreateDEB["Create Linux DEB"]
        ProGuard --> CreateRPM["Create Linux RPM"]
        ProGuard --> CreateMacApp["Create macOS App Bundle"]
    end
```

Sources: [build.gradle:50-100](), [build.gradle:102-109](), [build.gradle:112-185]()

### All-In-One JAR Creation

The build produces a single JAR file containing:

1. Compiled classes from all modules
2. Resources from all modules
3. External dependencies
4. Merged Service Provider Interface (SPI) configuration files

This JAR includes a manifest with:
- Main class: `org.jd.gui.App`
- Splash screen image
- JD-GUI and JD-Core version information

The build excludes unnecessary files like license files, duplicate properties, and unnecessary META-INF content.

Sources: [build.gradle:55-100]()

### SPI Configuration Merging

JD-GUI uses Java's Service Provider Interface (SPI) mechanism for extensibility. The build process:

1. Creates a temporary directory for merged SPI files
2. Copies and merges all SPI configuration files from all modules
3. Includes the merged files in the final JAR

This ensures proper integration of all service implementations across modules.

```mermaid
flowchart LR
    subgraph "Module SPI Files"
        SPI1["api/META-INF/services/*"]
        SPI2["app/META-INF/services/*"]
        SPI3["services/META-INF/services/*"]
    end
    
    subgraph "SPI Merging Process"
        TempDir["Temporary SPI directory"]
        MergeFiles["Merge files with same name"]
    end
    
    subgraph "Final JAR"
        MergedSPI["META-INF/services/*"]
    end
    
    SPI1 --> TempDir
    SPI2 --> TempDir
    SPI3 --> TempDir
    TempDir --> MergeFiles
    MergeFiles --> MergedSPI
```

Sources: [build.gradle:84-98]()

### ProGuard Minification

After creating the all-in-one JAR, ProGuard is used to:

1. Reduce JAR size by removing unused code
2. Optimize bytecode
3. Possibly obfuscate code (based on ProGuard configuration)

The ProGuard task depends on the JAR task and produces a minimized JAR file.

Sources: [build.gradle:102-109]()

## Cross-Platform Distribution

### Windows Executable

For Windows distribution, the build system:

1. Uses Launch4j to wrap the minified JAR as a Windows EXE
2. Configures application metadata (version, description, copyright)
3. Sets custom icon
4. Creates a distribution containing the EXE and documentation files

```mermaid
flowchart TD
    MinJAR["Minified JAR"] --> Launch4j["Launch4j Wrapper"]
    Launch4j --> WindowsEXE["jd-gui.exe"]
    WindowsEXE --> WindowsDist["Windows Distribution"]
    Documentation["LICENSE, NOTICE, README.md"] --> WindowsDist
```

Sources: [build.gradle:112-122](), [build.gradle:173-181]()

### Linux Packages

For Linux, the build system creates both DEB and RPM packages:

1. Configures package metadata (maintainer, description, etc.)
2. Sets installation directory (/opt/jd-gui)
3. Includes executable JAR, resources, and documentation
4. Adds post-install scripts for desktop integration
5. Adds pre-uninstall scripts for cleanup

```mermaid
flowchart TD
    MinJAR["Minified JAR"] --> OSPackage["Nebula OSPackage Plugin"]
    LinuxResources["Linux Resources"] --> OSPackage
    Documentation["LICENSE, NOTICE, README.md"] --> OSPackage
    
    OSPackage --> DEB["Debian Package (.deb)"]
    OSPackage --> RPM["RPM Package (.rpm)"]
    
    subgraph "Post-Install Actions"
        SymLink["Create symlink to JAR"]
        InstallIcon["Install icon with xdg-icon-resource"]
        InstallDesktop["Install desktop file with xdg-desktop-menu"]
    end
```

Sources: [build.gradle:124-150]()

### macOS App Bundle

For macOS, the build system:

1. Creates proper `.app` bundle structure
2. Configures Info.plist with application metadata
3. Includes universalJavaApplicationStub.sh for launching
4. Copies minified JAR to Resources/Java directory
5. Adds documentation files

```mermaid
flowchart TD
    MinJAR["Minified JAR"] --> AppBundle["JD-GUI.app Bundle"]
    InfoPlist["Info.plist (with version info)"] --> AppBundle
    UniversalStub["universalJavaApplicationStub.sh"] --> AppBundle
    Documentation["LICENSE, NOTICE, README.md"] --> MacDistribution["macOS Distribution"]
    AppBundle --> MacDistribution
```

Sources: [build.gradle:152-185]()

## Additional Build Features

### ANTLR Grammar Generation

The services module uses ANTLR for Java source code parsing. During the build:

1. ANTLR grammar files (`.g4`) are processed
2. Java parser code is generated in `src-generated/antlr/java`
3. Generated sources are included in compilation
4. IDE configurations are updated to include generated sources

```mermaid
flowchart LR
    GrammarFiles["ANTLR Grammar Files (.g4)"] --> ANTLR["ANTLR v4 Tool"]
    ANTLR --> GeneratedSources["Generated Java Sources"]
    GeneratedSources --> JavaCompilation["Java Compilation"]
    GeneratedSources --> IDEIntegration["IDE Integration"]
```

Sources: [services/build.gradle:13-67]()

### Gradle Wrapper

The project includes a Gradle Wrapper, allowing users to build the project without installing Gradle. The wrapper is configured to use Gradle 5.2.1 and is included in the repository.

Sources: [gradle/wrapper/gradle-wrapper.properties:1-7]()

## Build Tasks

The main build tasks include:

| Task Name | Description | Dependencies |
|-----------|-------------|--------------|
| `jar` | Creates all-in-one JAR | All module JARs |
| `proguard` | Minifies the JAR | `jar` |
| `createExe` | Creates Windows executable | `proguard` |
| `buildDeb` | Creates Debian package | `proguard` |
| `buildRpm` | Creates RPM package | `proguard` |
| `osxDistZip` | Creates macOS distribution ZIP | `proguard` |
| `windowsDistZip` | Creates Windows distribution ZIP | `createExe` |
| `build` | Main build task | `jar` + `proguard` |

The standard `build` task is configured to automatically run the `buildDeb` and `buildRpm` tasks when it completes.

Sources: [build.gradle:187-188]()

---

# Page: Cross-Platform Packaging

# Cross-Platform Packaging

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [build.gradle](build.gradle)
- [services/build.gradle](services/build.gradle)
- [settings.gradle](settings.gradle)
- [src/linux/resources/jd-gui.desktop](src/linux/resources/jd-gui.desktop)
- [src/osx/resources/Info.plist](src/osx/resources/Info.plist)
- [src/proguard/resources/proguard.config.txt](src/proguard/resources/proguard.config.txt)

</details>



## Overview

This document details the cross-platform packaging system used by JD-GUI to create platform-specific distributions for Windows, macOS, and Linux. The packaging system transforms the core Java application into native-looking executable applications for each supported platform, making JD-GUI accessible to users regardless of their operating system.

For information about the overall build system, see [Build System](#3). For information about the core application architecture, see [Architecture](#2).

## Build Process Overview

JD-GUI's build process follows a cascade of steps to transform the source code into platform-specific distributions.

```mermaid
flowchart TD
    subgraph "Input"
        source["Source Code"]
    end
    
    subgraph "Build Process"
        compile["Compile Code"]
        jar["Create All-in-One JAR"]
        minify["Minify with ProGuard"]
        
        compile --> jar
        jar --> minify
    end
    
    subgraph "Platform-Specific Packaging"
        windows["Windows EXE (Launch4j)"]
        mac["macOS App Bundle"]
        linux["Linux Packages (DEB/RPM)"]
        
        minify --> windows
        minify --> mac
        minify --> linux
    end
    
    source --> compile
```

Sources: [build.gradle:51-100](), [build.gradle:103-109](), [build.gradle:112-187]()

## Core JAR Creation

Before platform-specific packaging begins, JD-GUI builds a single, self-contained JAR file that includes all dependencies. This JAR serves as the foundation for all platform packages.

The JAR creation process involves:

1. Compiling all subproject code
2. Merging Service Provider Interface (SPI) configuration files
3. Including all dependencies from subprojects
4. Setting up the manifest with main class and version information 

```mermaid
flowchart TD
    subgraph "Subprojects"
        api["api Module"]
        app["app Module"]
        services["services Module"]
    end
    
    subgraph "JAR Assembly"
        classes["Compiled Classes"]
        resources["Resources"]
        deps["Dependencies"]
        spi["Merged SPI Configs"]
        
        manifest["Manifest with:
        - Main-Class: org.jd.gui.App
        - SplashScreen-Image
        - Version Information"]
    end
    
    api --> classes
    app --> classes
    services --> classes
    
    classes --> jar["All-in-One JAR"]
    resources --> jar
    deps --> jar
    spi --> jar
    manifest --> jar
    
    jar --> proguard["ProGuard Minification"]
    proguard --> minJar["Minimized JAR"]
```

The JAR task in the build script handles merging SPI service definitions from all subprojects, ensuring that the extension mechanism functions correctly in the final application.

Sources: [build.gradle:55-100]()

## ProGuard Minification

JD-GUI uses ProGuard to reduce the size of the final application by removing unused code and optimizing the JAR.

Key aspects of the ProGuard configuration:

1. Preserves the main entry points (`org.jd.gui.App` and `org.jd.gui.OsxApp`)
2. Maintains all API and SPI interfaces and implementations
3. Keeps required RSyntaxTextArea components
4. Ignores certain warnings (e.g., about Apple's EAWT classes)

The minified JAR becomes the input for all platform-specific packaging processes.

Sources: [build.gradle:103-109](), [src/proguard/resources/proguard.config.txt:1-41]()

## Platform-Specific Packaging

### Windows Packaging

For Windows, JD-GUI uses the Launch4j Gradle plugin to wrap the JAR file into a native Windows executable (.exe).

```mermaid
flowchart LR
    minJar["Minified JAR"] --> launch4j["Launch4j Wrapper"]
    icon["JD-GUI Icon (.ico)"] --> launch4j
    config["Launch4j Config:
    - Application Name
    - Version
    - Copyright
    - JRE Settings"] --> launch4j
    
    launch4j --> exe["jd-gui.exe"]
    
    exe --> winDist["Windows Distribution Package"]
    license["LICENSE, NOTICE, README.md"] --> winDist
```

The Windows executable:
- Has proper application metadata (version, name, description)
- Includes the JD-GUI icon
- Locates Java using the %JAVA_HOME% environment variable

Sources: [build.gradle:112-122](), [build.gradle:173-180]()

### macOS Packaging

For macOS, JD-GUI creates a standard .app bundle structure that integrates with macOS conventions.

```mermaid
flowchart TD
    minJar["Minified JAR"] --> macDist["macOS Distribution"]
    
    subgraph "JD-GUI.app Bundle"
        infoPlist["Info.plist:
        - Bundle Identifier
        - Version
        - File Associations
        - JVM Settings"]
        
        stub["universalJavaApplicationStub.sh"]
        
        resources["Resources/Java/
        minified JAR"]
    end
    
    infoPlist --> macDist
    stub --> macDist
    resources --> macDist
    license["LICENSE, NOTICE, README.md"] --> macDist
```

The macOS app bundle:
- Uses `universalJavaApplicationStub.sh` to launch the application
- Configures file associations for class files, JARs, and other supported formats
- Applies macOS-specific settings like using the screen menu bar
- Specifies JVM memory allocation (`-Xms512m`)

Sources: [build.gradle:154-172](), [src/osx/resources/Info.plist:1-160]()

### Linux Packaging

For Linux, JD-GUI creates both DEB and RPM packages using the Nebula OSPackage plugin.

```mermaid
flowchart TD
    minJar["Minified JAR"] --> ospackage["OSPackage Task"]
    
    config["Package Configuration:
    - Package Name: jd-gui
    - Maintainer
    - Description
    - License"]
    
    desktop["Desktop Integration:
    - .desktop File
    - Icon Resources"]
    
    scripts["Install Scripts:
    - Create Symlinks
    - Register Desktop Entry
    - Install Icon"]
    
    config --> ospackage
    desktop --> ospackage
    scripts --> ospackage
    
    ospackage --> deb["DEB Package"]
    ospackage --> rpm["RPM Package"]
```

The Linux packages:
- Install JD-GUI under `/opt/jd-gui/`
- Create a symlink to the JAR file for easier access
- Install desktop integration files (icons and .desktop file)
- Include scripts for post-installation setup and pre-uninstallation cleanup

Sources: [build.gradle:125-150](), [src/linux/resources/jd-gui.desktop:1-10]()

## Package Features Comparison

The following table compares the features and characteristics of the platform-specific packages:

| Feature | Windows (EXE) | macOS (App Bundle) | Linux (DEB/RPM) |
|---------|---------------|-------------------|-----------------|
| **Launcher Mechanism** | Launch4j wrapper | universalJavaApplicationStub.sh | Desktop entry (.desktop) |
| **Installation Location** | User-defined | User-defined | /opt/jd-gui/ |
| **Java Runtime** | Uses %JAVA_HOME% | JVM 1.8+ | System Java |
| **File Associations** | Limited to Windows registry | Comprehensive (class, jar, war, etc.) | Through MIME types |
| **Menu Integration** | Windows Start Menu | macOS menu bar | Desktop environment menu |
| **Icon Integration** | Built into EXE | Icon in app bundle (.icns) | XDG icon installation |
| **Memory Settings** | Standard | -Xms512m | Standard |

Sources: [build.gradle:112-185](), [src/osx/resources/Info.plist:20-144](), [src/linux/resources/jd-gui.desktop:1-10]()

## Build System Plugins

JD-GUI's cross-platform packaging relies on several Gradle plugins:

| Plugin | Purpose | Application |
|--------|---------|-------------|
| **Distribution** | Creates distributable packages | Creates zip/tar distributions for all platforms |
| **Launch4j** | Windows EXE wrapper | Creates Windows executable from JAR |
| **Nebula OSPackage** | Linux package creation | Creates DEB and RPM packages |
| **ProGuard** | Code minification | Reduces JAR size and obfuscates code |

Sources: [build.gradle:5-9](), [build.gradle:13-15]()

## File Association Support

JD-GUI provides comprehensive file association support across platforms. The macOS package offers the most extensive file associations through its Info.plist configuration:

| File Type | Extension | MIME Type | Role | Platform Support |
|-----------|-----------|-----------|------|-----------------|
| Class File | .class | application/java | Viewer | All platforms |
| Java Source | .java | text/plain | Viewer | All platforms |
| JAR Archive | .jar | application/java-archive | Viewer | All platforms |
| WAR Archive | .war | application/java-archive | Viewer | All platforms |
| EAR Archive | .ear | application/java-archive | Viewer | All platforms |
| Android Archive | .aar | - | Viewer | macOS, Linux |
| Java Module | .jmod | application/java-archive | Viewer | macOS |
| ZIP Archive | .zip | application/zip | Viewer | All platforms |
| Text/Log | .txt, .log | text/plain | Viewer | macOS |

Sources: [src/osx/resources/Info.plist:20-144](), [src/linux/resources/jd-gui.desktop:8]()

## Build Tasks Dependency Graph

The following diagram illustrates the dependency relationships between the key build tasks in the cross-platform packaging system:

```mermaid
flowchart TD
    build["build Task"] --> buildDeb["buildDeb Task"]
    build --> buildRpm["buildRpm Task"]
    
    jar["jar Task"] --> proguard["proguard Task"]
    
    proguard --> createExe["createExe Task"]
    proguard --> buildDeb
    proguard --> buildRpm
    proguard --> installOsxDist["installOsxDist Task"]
    proguard --> osxDistTar["osxDistTar Task"]
    proguard --> osxDistZip["osxDistZip Task"]
    
    createExe --> installWindowsDist["installWindowsDist Task"]
    createExe --> windowsDistTar["windowsDistTar Task"]
    createExe --> windowsDistZip["windowsDistZip Task"]
```

Sources: [build.gradle:178-184](), [build.gradle:187-188]()

## Packaging Best Practices

When maintaining or enhancing JD-GUI's cross-platform packaging system, consider the following best practices:

1. Test packages on all target platforms before releasing
2. Maintain backward compatibility with the minimum supported Java version (1.8)
3. Ensure file associations are properly registered on all platforms
4. Keep platform-specific scripts and resources separate in the source tree
5. Update ProGuard configuration when adding new dependencies or entry points
6. Verify license inclusion in all platform packages

Sources: [build.gradle:146-147](), [build.gradle:171](), [build.gradle:175]()

---

# Page: Core Functionality

# Core Functionality

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [app/src/main/java/org/jd/gui/service/configuration/ConfigurationXmlPersisterProvider.java](app/src/main/java/org/jd/gui/service/configuration/ConfigurationXmlPersisterProvider.java)
- [services/src/main/java/org/jd/gui/service/preferencespanel/ClassFileDecompilerPreferencesProvider.java](services/src/main/java/org/jd/gui/service/preferencespanel/ClassFileDecompilerPreferencesProvider.java)
- [services/src/main/java/org/jd/gui/service/preferencespanel/ClassFileSaverPreferencesProvider.java](services/src/main/java/org/jd/gui/service/preferencespanel/ClassFileSaverPreferencesProvider.java)
- [services/src/main/java/org/jd/gui/service/sourcesaver/ClassFileSourceSaverProvider.java](services/src/main/java/org/jd/gui/service/sourcesaver/ClassFileSourceSaverProvider.java)
- [services/src/main/java/org/jd/gui/view/component/ClassFilePage.java](services/src/main/java/org/jd/gui/view/component/ClassFilePage.java)
- [services/src/main/java/org/jd/gui/view/component/TextPage.java](services/src/main/java/org/jd/gui/view/component/TextPage.java)
- [src/osx/resources/universalJavaApplicationStub.sh](src/osx/resources/universalJavaApplicationStub.sh)
- [src/website/img/btn_donate_euro.gif](src/website/img/btn_donate_euro.gif)
- [src/website/img/btn_donate_usd.gif](src/website/img/btn_donate_usd.gif)
- [src/website/img/jd-gui.png](src/website/img/jd-gui.png)

</details>



This document provides an overview of the key features and capabilities that form the core functionality of JD-GUI. These are the essential capabilities that allow JD-GUI to function as a standalone graphical utility for displaying Java source code from CLASS files. For details about the decompilation process itself, see [Decompilation System](#4.1), and for information about how source code is loaded and displayed, see [Source Loading and Display](#4.2).

## Decompilation Overview

JD-GUI's primary function is to decompile Java bytecode (.class files) into readable Java source code. This functionality is implemented around the `ClassFileToJavaSourceDecompiler` class which transforms bytecode into Java source.

### Decompilation Process

The diagram below illustrates the flow of data through the decompilation system:

```mermaid
flowchart TD
    ClassFile["Class File Entry"] --> ContainerLoader["ContainerLoader"]
    ContainerLoader --> Decompiler["ClassFileToJavaSourceDecompiler"]
    Configuration["Configuration Parameters"] --> Decompiler
    Decompiler --> Printer["ClassFilePrinter"]
    Printer --> CodeDisplay["Display Code"]

    subgraph "Preferences"
        Configuration -.- Unicode["Escape Unicode Characters"]
        Configuration -.- LineNumbers["Realign Line Numbers"]
    end

    subgraph "Generated Content"
        Printer --> TypeDeclarations["Type Declarations"]
        Printer --> References["Method/Field References"]
        Printer --> Strings["String Constants"]
    end
```

Sources: [services/src/main/java/org/jd/gui/view/component/ClassFilePage.java:34-47](), [services/src/main/java/org/jd/gui/view/component/ClassFilePage.java:89-91]()

### Key Components

The decompilation system consists of several important components:

1. **DECOMPILER (ClassFileToJavaSourceDecompiler)**: A static instance that provides the core decompilation functionality
2. **ContainerLoader**: Loads class files from various container types (JAR files, directories)
3. **ClassFilePrinter**: Formats the decompiled code with syntax highlighting, line numbers, and references
4. **Configuration**: Contains user preferences that control decompilation behavior

These components work together to transform bytecode into readable Java source code.

Sources: [services/src/main/java/org/jd/gui/view/component/ClassFilePage.java:34](), [services/src/main/java/org/jd/gui/view/component/ClassFilePage.java:76-79]()

## Customizable Decompilation Options

JD-GUI provides several options to customize how class files are decompiled:

| Option | Preference Key | Description | Default |
|--------|----------------|-------------|---------|
| Escape Unicode Characters | ClassFileDecompilerPreferences.escapeUnicodeCharacters | Converts Unicode characters to `\uXXXX` sequences | Off |
| Realign Line Numbers | ClassFileDecompilerPreferences.realignLineNumbers | Attempts to preserve original source line numbers | Off |

These options are stored in the application's preferences system and can be modified through the UI.

Sources: [services/src/main/java/org/jd/gui/service/preferencespanel/ClassFileDecompilerPreferencesProvider.java:17-18](), [services/src/main/java/org/jd/gui/view/component/ClassFilePage.java:28-30]()

## Source Loading and Display

JD-GUI prioritizes showing the original source code when possible. It implements a fallback mechanism that first attempts to find the original source code before using decompilation.

### Source Loading Sequence

```mermaid
sequenceDiagram
    participant User as "User"
    participant ClassFilePage as "ClassFilePage"
    participant SourceLoader as "SourceLoader"
    participant Decompiler as "DECOMPILER"
    
    User->>ClassFilePage: Open .class file
    
    ClassFilePage->>SourceLoader: Try to load original source
    alt Original source found
        SourceLoader-->>ClassFilePage: Return source code
    else Source not found
        ClassFilePage->>Decompiler: decompile(entry)
        Decompiler->>ClassFilePage: Return decompiled code
    end
    
    ClassFilePage->>User: Display code
    
    note over ClassFilePage,SourceLoader: Background loading continues
    ClassFilePage->>SourceLoader: Search Maven repositories
    opt Source found later
        SourceLoader-->>ClassFilePage: sourceLoaded(source)
        ClassFilePage->>ClassFilePage: Replace decompiled code
    end
```

This two-phase approach ensures that users can immediately see decompiled code while JD-GUI continues to search for original source code in the background.

Sources: [services/src/main/java/org/jd/gui/view/component/ClassFilePage.java:47-55]()

## Source Saving Functionality

JD-GUI allows users to save decompiled source code to `.java` files through the `ClassFileSourceSaverProvider`.

### Source Saving Process

```mermaid
flowchart TD
    SaveCommand["Save Command"] --> ClassFileSourceSaverProvider["ClassFileSourceSaverProvider"]
    ClassFileSourceSaverProvider --> GetFilename["Convert .class to .java filename"]
    GetFilename --> LoadPreferences["Load user preferences"]
    LoadPreferences --> ConfigureOptions["Configure decompilation options"]
    ConfigureOptions --> Decompile["Decompile with DECOMPILER"]
    Decompile --> FormatOutput["Format output"]
    FormatOutput --> AddMetadata["Add metadata (optional)"]
    AddMetadata --> WriteFile["Write to file"]
    
    subgraph "Preferences"
        Preferences["User Preferences"] --> EscapeUnicode["Escape Unicode"]
        Preferences --> RealignLines["Realign Line Numbers"]
        Preferences --> WriteLineNumbers["Write Line Numbers"]
        Preferences --> WriteMetadata["Include Metadata"]
    end
    
    Preferences --> ConfigureOptions
```

When saving a file, JD-GUI:

1. Determines the output file name (replacing `.class` with `.java`)
2. Loads the user's preferences
3. Configures the decompiler with those preferences
4. Decompiles the class file
5. Optionally adds metadata (file location, compiler version, JD-Core version)
6. Writes the formatted source code to the file

Sources: [services/src/main/java/org/jd/gui/service/sourcesaver/ClassFileSourceSaverProvider.java:56-145]()

### Source Saving Options

Users can customize how source code is saved through several options:

| Option | Preference Key | Description | Default |
|--------|----------------|-------------|---------|
| Write Line Numbers | ClassFileSaverPreferences.writeLineNumbers | Include original line numbers | On |
| Write Metadata | ClassFileSaverPreferences.writeMetadata | Add location and version info | On |
| Escape Unicode | ClassFileDecompilerPreferences.escapeUnicodeCharacters | Escape Unicode characters | Off |
| Realign Line Numbers | ClassFileDecompilerPreferences.realignLineNumbers | Maintain original line numbering | Off |

Sources: [services/src/main/java/org/jd/gui/service/sourcesaver/ClassFileSourceSaverProvider.java:26-30](), [services/src/main/java/org/jd/gui/service/preferencespanel/ClassFileSaverPreferencesProvider.java:17-18]()

## Configuration and Preferences

JD-GUI's core functionality is highly configurable through its preferences system. The application stores preferences in an XML configuration file and propagates changes to all components.

### Configuration Management

```mermaid
graph TD
    ConfigFile["jd-gui.cfg XML File"] --> ConfigLoader["ConfigurationXmlPersisterProvider"]
    ConfigLoader --> Configuration["Configuration Object"]
    Configuration --> PrefMap["Preferences Map"]
    
    PrefMap --> DecompilerPrefs["Decompiler Preferences"]
    PrefMap --> SaverPrefs["Source Saver Preferences"]
    PrefMap --> UIPrefs["UI Preferences"]
    
    DecompilerPrefs --> ClassFilePage["ClassFilePage"]
    SaverPrefs --> SourceSaver["ClassFileSourceSaverProvider"]
    
    subgraph "User Interface"
        Configuration --> WindowSize["Window Size/Position"]
        Configuration --> RecentFiles["Recent Files List"]
        Configuration --> LookAndFeel["Look and Feel"]
    end
```

The configuration system:

1. Loads settings from the `jd-gui.cfg` XML file
2. Stores preferences in a centralized map within the `Configuration` object
3. Makes preferences available to all components that need them
4. Persists changes back to the configuration file

Sources: [app/src/main/java/org/jd/gui/service/configuration/ConfigurationXmlPersisterProvider.java:24-204]()

### JD-Core Version Tracking

JD-GUI tracks and displays the version of the JD-Core decompiler being used, which is stored in the `JdGuiPreferences.jdCoreVersion` preference. This version is displayed in saved files' metadata and can be useful for debugging.

Sources: [app/src/main/java/org/jd/gui/service/configuration/ConfigurationXmlPersisterProvider.java:26](), [app/src/main/java/org/jd/gui/service/configuration/ConfigurationXmlPersisterProvider.java:187-203]()

## Integrated Features and Core Functions

The core functionality of JD-GUI comprises several integrated features that work together to provide a complete decompilation experience:

| Feature | Description | Key Component |
|---------|-------------|---------------|
| Decompilation | Converts bytecode to Java source | ClassFileToJavaSourceDecompiler |
| Reference Parsing | Identifies types, methods, fields | ClassFilePrinter |
| Line Number Mapping | Maps between source and bytecode lines | LineNumberStringBuilderPrinter |
| Source Loading | Attempts to find original source code | SourceLoader |
| Configurability | Customizes behavior through preferences | ConfigurationXmlPersisterProvider |
| Source Saving | Exports decompiled source to files | ClassFileSourceSaverProvider |

These features combine to create a powerful tool for exploring and understanding Java bytecode.

Sources: [README.md:10-14](), [services/src/main/java/org/jd/gui/view/component/ClassFilePage.java:227-333]()

## Error Handling

JD-GUI includes robust error handling for decompilation failures. When it encounters errors during decompilation, it:

1. Catches and logs exceptions
2. Displays a simple error message in the UI ("// INTERNAL ERROR //")
3. Continues operation without crashing

This approach ensures that JD-GUI remains usable even when it encounters class files it cannot decompile.

Sources: [services/src/main/java/org/jd/gui/view/component/ClassFilePage.java:90-93](), [services/src/main/java/org/jd/gui/service/sourcesaver/ClassFileSourceSaverProvider.java:136-144]()

---

# Page: Decompilation System

# Decompilation System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/src/main/java/org/jd/gui/service/configuration/ConfigurationXmlPersisterProvider.java](app/src/main/java/org/jd/gui/service/configuration/ConfigurationXmlPersisterProvider.java)
- [services/src/main/java/org/jd/gui/service/preferencespanel/ClassFileDecompilerPreferencesProvider.java](services/src/main/java/org/jd/gui/service/preferencespanel/ClassFileDecompilerPreferencesProvider.java)
- [services/src/main/java/org/jd/gui/service/preferencespanel/ClassFileSaverPreferencesProvider.java](services/src/main/java/org/jd/gui/service/preferencespanel/ClassFileSaverPreferencesProvider.java)
- [services/src/main/java/org/jd/gui/service/sourcesaver/ClassFileSourceSaverProvider.java](services/src/main/java/org/jd/gui/service/sourcesaver/ClassFileSourceSaverProvider.java)
- [services/src/main/java/org/jd/gui/util/decompiler/LineNumberStringBuilderPrinter.java](services/src/main/java/org/jd/gui/util/decompiler/LineNumberStringBuilderPrinter.java)
- [services/src/main/java/org/jd/gui/util/decompiler/StringBuilderPrinter.java](services/src/main/java/org/jd/gui/util/decompiler/StringBuilderPrinter.java)
- [services/src/main/java/org/jd/gui/view/component/ClassFilePage.java](services/src/main/java/org/jd/gui/view/component/ClassFilePage.java)
- [services/src/main/java/org/jd/gui/view/component/TextPage.java](services/src/main/java/org/jd/gui/view/component/TextPage.java)

</details>



## Purpose and Scope

This document describes the decompilation system in JD-GUI, responsible for converting Java bytecode (.class files) to readable Java source code. This system is a core functionality of JD-GUI, enabling users to view and analyze Java classes without access to the original source code. For information about how source code is displayed in the UI, see [Source Loading and Display](#4.2).

## Overview

The decompilation system transforms compiled Java class files into human-readable Java source code. It's built around the JD-Core decompiler engine and includes components for processing, formatting, and displaying decompiled code.

```mermaid
flowchart TB
    subgraph "Decompilation Engine"
        CFJSD["ClassFileToJavaSourceDecompiler"]
    end
    
    subgraph "Input/Output"
        ContainerLoader["ContainerLoader"]
        StringBuilderPrinter["StringBuilderPrinter"]
        LineNumberStringBuilderPrinter["LineNumberStringBuilderPrinter"]
    end
    
    subgraph "UI Integration"
        ClassFilePage["ClassFilePage"]
        ClassFilePrinter["ClassFilePage.ClassFilePrinter"]
    end
    
    subgraph "Source Saving"
        ClassFileSourceSaverProvider["ClassFileSourceSaverProvider"]
    end
    
    subgraph "Configuration"
        DecompilerPreferences["ClassFileDecompilerPreferences"]
        SaverPreferences["ClassFileSaverPreferences"]
    end
    
    ContainerEntry["Container.Entry"] --> ContainerLoader
    ContainerLoader --> CFJSD
    CFJSD --> StringBuilderPrinter
    StringBuilderPrinter --> ClassFilePrinter
    ClassFilePrinter --> ClassFilePage
    DecompilerPreferences --> ClassFilePage
    DecompilerPreferences --> ClassFileSourceSaverProvider
    
    StringBuilderPrinter -.-> LineNumberStringBuilderPrinter
    LineNumberStringBuilderPrinter --> ClassFileSourceSaverProvider
    SaverPreferences --> ClassFileSourceSaverProvider
```

Sources: [services/src/main/java/org/jd/gui/view/component/ClassFilePage.java:12-13](), [services/src/main/java/org/jd/gui/view/component/ClassFilePage.java:34](), [services/src/main/java/org/jd/gui/service/sourcesaver/ClassFileSourceSaverProvider.java:10-15]()

## Core Components

### Decompilation Engine

The core of the decompilation system is the `ClassFileToJavaSourceDecompiler` class from the JD-Core library. This is a third-party component that handles the complex task of converting Java bytecode to source code.

```mermaid
sequenceDiagram
    participant CFP as "ClassFilePage"
    participant DEC as "ClassFileToJavaSourceDecompiler"
    participant Loader as "ContainerLoader"
    participant Printer as "Printer"
    
    CFP->>Loader: Load class file
    CFP->>Printer: Create printer
    CFP->>DEC: decompile(loader, printer, internalName, configuration)
    DEC->>Loader: Load bytecode
    Loader-->>DEC: Return bytecode
    DEC->>DEC: Process bytecode
    DEC->>Printer: Print Java source elements
    Printer-->>CFP: Return formatted code
    CFP->>CFP: Display code
```

Sources: [services/src/main/java/org/jd/gui/view/component/ClassFilePage.java:34](), [services/src/main/java/org/jd/gui/view/component/ClassFilePage.java:89](), [services/src/main/java/org/jd/gui/service/sourcesaver/ClassFileSourceSaverProvider.java:32]()

### Container Loader

The `ContainerLoader` class acts as a bridge between the JD-GUI container system and the decompiler. It provides class file data to the decompiler from various sources (JAR files, class files, etc.).

Sources: [services/src/main/java/org/jd/gui/view/component/ClassFilePage.java:76](), [services/src/main/java/org/jd/gui/service/sourcesaver/ClassFileSourceSaverProvider.java:34]()

### Printer System

The printer system processes and formats decompiled code. It consists of:

1. `StringBuilderPrinter` - The base printer that handles text formatting, indentation, and escaping of Unicode characters.
2. `LineNumberStringBuilderPrinter` - Extends the base printer to include line number information.
3. `ClassFilePrinter` - A specialized printer in `ClassFilePage` that processes decompiled output and adds hyperlinks, declarations, and references.

```mermaid
classDiagram
    class Printer {
        <<interface>>
        +start(maxLineNumber, majorVersion, minorVersion)
        +end()
        +printText(text)
        +printKeyword(keyword)
        +printReference(type, internalTypeName, name, descriptor, ownerInternalName)
        +startLine(lineNumber)
        +endLine()
    }
    
    class StringBuilderPrinter {
        #StringBuilder stringBuffer
        #boolean unicodeEscape
        #boolean realignmentLineNumber
        +setUnicodeEscape(unicodeEscape)
        +setRealignmentLineNumber(realignmentLineNumber)
        +getStringBuffer()
        #escape(s)
    }
    
    class LineNumberStringBuilderPrinter {
        #boolean showLineNumbers
        #int maxLineNumber
        #int digitCount
        +setShowLineNumbers(showLineNumbers)
    }
    
    class ClassFilePrinter {
        #HashMap referencesCache
        #int textAreaLineNumber
        +newReferenceData(internalName, name, descriptor, scopeInternalName)
    }
    
    Printer <|-- StringBuilderPrinter
    StringBuilderPrinter <|-- LineNumberStringBuilderPrinter
    StringBuilderPrinter <|-- ClassFilePrinter
```

Sources: [services/src/main/java/org/jd/gui/util/decompiler/StringBuilderPrinter.java](), [services/src/main/java/org/jd/gui/util/decompiler/LineNumberStringBuilderPrinter.java](), [services/src/main/java/org/jd/gui/view/component/ClassFilePage.java:228-333]()

## Decompilation Workflow

The decompilation process follows these steps:

1. A class file is opened by the user.
2. `ClassFilePage` is created to display the decompiled content.
3. The page initializes a `ContainerLoader` to access the class file contents.
4. A `ClassFilePrinter` is created to format the decompiled code.
5. The class internal name is extracted from the entry path.
6. The `ClassFileToJavaSourceDecompiler` is invoked with the loader, printer, and class name.
7. As decompilation proceeds, the decompiler calls printer methods to build the source code.
8. The printer formats the code, adds line numbers, and processes declarations and references.
9. The formatted source is displayed in the UI.

```mermaid
flowchart TD
    A["User Opens .class File"] --> B["Create ClassFilePage"]
    B --> C["Initialize ContainerLoader"]
    C --> D["Create ClassFilePrinter"]
    D --> E["Extract Class Internal Name"]
    E --> F["Invoke Decompiler"]
    F --> G["Process Bytecode"]
    G --> H["Build Source via Printer"]
    H --> I["Handle Declarations & References"]
    I --> J["Format with Line Numbers & Indentation"]
    J --> K["Display in UI"]
    
    subgraph "Source Saving"
        L["User Saves Source"] --> M["Create LineNumberStringBuilderPrinter"]
        M --> N["Invoke Decompiler"]
        N --> O["Process & Format Source"]
        O --> P["Add Metadata (Optional)"]
        P --> Q["Write to File"]
    end
```

Sources: [services/src/main/java/org/jd/gui/view/component/ClassFilePage.java:48-96](), [services/src/main/java/org/jd/gui/service/sourcesaver/ClassFileSourceSaverProvider.java:57-145]()

## Configuration and Preferences

The decompilation system offers several configurable options, managed through the user preferences system:

| Preference Key | Description | Default |
|----------------|-------------|---------|
| `ClassFileDecompilerPreferences.escapeUnicodeCharacters` | Convert non-ASCII characters to Unicode escape sequences | false |
| `ClassFileDecompilerPreferences.realignLineNumbers` | Align decompiled code with original line numbers | false |
| `ClassFileSaverPreferences.writeLineNumbers` | Include original line numbers in saved source | true |
| `ClassFileSaverPreferences.writeMetadata` | Add metadata comments about file location, compiler version | true |

These preferences affect both display in the UI and saving source code to files.

Sources: [services/src/main/java/org/jd/gui/view/component/ClassFilePage.java:28-32](), [services/src/main/java/org/jd/gui/service/preferencespanel/ClassFileDecompilerPreferencesProvider.java](), [services/src/main/java/org/jd/gui/service/preferencespanel/ClassFileSaverPreferencesProvider.java]()

## Source Code Saving

The `ClassFileSourceSaverProvider` implements source code saving functionality. It follows a similar process to the display workflow but specializes in producing files:

1. It accepts a Container.Entry for a class file
2. Creates appropriate output path by replacing .class extension with .java
3. Uses preferences to configure output options (line numbers, Unicode escaping)
4. Invokes the decompiler with a LineNumberStringBuilderPrinter
5. Optionally adds metadata comments with:
   - Original file location
   - Java compiler version
   - JD-Core version
6. Writes the resulting source to the specified file

The saved Java files include a comment block with metadata about the original class file:

```
/* Location:              path/to/original/file.class
 * Java compiler version: 8 (52.0)
 * JD-Core Version:       1.1.3
 */
```

Sources: [services/src/main/java/org/jd/gui/service/sourcesaver/ClassFileSourceSaverProvider.java](), [services/src/main/java/org/jd/gui/view/component/ClassFilePage.java:106-192]()

## Error Handling

The decompilation system includes error handling to gracefully manage decompilation failures:

1. If an exception occurs during decompilation, it's caught and reported
2. A simple error message "// INTERNAL ERROR //" is displayed instead of the source code
3. The system logs the error for debugging

This ensures the UI remains responsive even when dealing with unusual or corrupted class files.

Sources: [services/src/main/java/org/jd/gui/view/component/ClassFilePage.java:90-93](), [services/src/main/java/org/jd/gui/service/sourcesaver/ClassFileSourceSaverProvider.java:136-144]()

## Integration with User Interface

The decompiled source code is presented in a syntax-highlighted editor component. Key features include:

1. Syntax highlighting for Java code
2. Line number display
3. Hyperlinks for navigation to referenced types and methods
4. Ability to navigate to specific line numbers
5. Copy and save functionality

User interface updates are managed through the preferences system, allowing for real-time changes to decompilation settings.

Sources: [services/src/main/java/org/jd/gui/view/component/ClassFilePage.java:216-226](), [services/src/main/java/org/jd/gui/view/component/TextPage.java]()

---

# Page: Source Loading and Display

# Source Loading and Display

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [api/src/main/java/org/jd/gui/api/API.java](api/src/main/java/org/jd/gui/api/API.java)
- [api/src/main/java/org/jd/gui/spi/SourceLoader.java](api/src/main/java/org/jd/gui/spi/SourceLoader.java)
- [app/src/main/java/org/jd/gui/service/sourceloader/SourceLoaderService.java](app/src/main/java/org/jd/gui/service/sourceloader/SourceLoaderService.java)
- [services/src/main/java/org/jd/gui/service/preferencespanel/MavenOrgSourceLoaderPreferencesProvider.java](services/src/main/java/org/jd/gui/service/preferencespanel/MavenOrgSourceLoaderPreferencesProvider.java)
- [services/src/main/java/org/jd/gui/service/sourceloader/MavenOrgSourceLoaderProvider.java](services/src/main/java/org/jd/gui/service/sourceloader/MavenOrgSourceLoaderProvider.java)
- [services/src/main/java/org/jd/gui/service/treenode/ClassFileTreeNodeFactoryProvider.java](services/src/main/java/org/jd/gui/service/treenode/ClassFileTreeNodeFactoryProvider.java)
- [services/src/main/java/org/jd/gui/view/component/AbstractTextPage.java](services/src/main/java/org/jd/gui/view/component/AbstractTextPage.java)
- [services/src/main/java/org/jd/gui/view/component/CustomLineNumbersPage.java](services/src/main/java/org/jd/gui/view/component/CustomLineNumbersPage.java)
- [services/src/main/java/org/jd/gui/view/component/DynamicPage.java](services/src/main/java/org/jd/gui/view/component/DynamicPage.java)
- [services/src/main/java/org/jd/gui/view/component/JavaFilePage.java](services/src/main/java/org/jd/gui/view/component/JavaFilePage.java)

</details>



## Purpose and Scope

This document describes how JD-GUI loads, processes, and displays source code. This includes the mechanisms for locating original Java source files, the fallback to decompiled class files when necessary, and the user interface components used to display code. For information about the decompilation process itself, see [Decompilation System](#4.1).

## System Overview

The source loading and display system in JD-GUI is responsible for:

1. Attempting to locate original source code for Java classes
2. Displaying decompiled bytecode when original source isn't available
3. Dynamically replacing decompiled code with original source when found
4. Rendering source code with syntax highlighting and navigation features

### Source Loading and Display Architecture

```mermaid
flowchart TD
    A["User Opens .class File"] --> B["DynamicPage"]
    B --> C{"Original Source\nAvailable?"}
    C -->|"Yes"| D["JavaFilePage\n(Original Source)"]
    C -->|"No"| E["ClassFilePage\n(Decompiled Source)"]
    E -.-> F["Background Source\nLoading"]
    F --> G["MavenOrgSourceLoader"]
    G --> H{"Source Found?"}
    H -->|"Yes"| I["Replace ClassFilePage\nwith JavaFilePage"]
    H -->|"No"| J["Keep Decompiled View"]
    
    subgraph "Display Components"
        D --> K["AbstractTextPage"]
        E --> K
        K --> L["RSyntaxTextArea"]
        K --> M["CustomLineNumbers"]
    end
```

Sources: [services/src/main/java/org/jd/gui/view/component/DynamicPage.java:37-53](), [services/src/main/java/org/jd/gui/service/sourceloader/MavenOrgSourceLoaderProvider.java:27-43]()

## Source Loading Process

JD-GUI implements a multi-stage approach to locate and load source code:

1. **Initial Source Check**: When a class file is opened, JD-GUI first attempts to find its original source code
2. **Decompilation Fallback**: If the original source is not immediately available, JD-GUI shows decompiled code
3. **Background Source Loading**: While displaying decompiled code, JD-GUI continues searching for original source
4. **Dynamic Replacement**: If original source is found later, the decompiled view is replaced with the original source

### Source Loading Sequence

```mermaid
sequenceDiagram
    participant User
    participant DP as DynamicPage
    participant API as API Interface
    participant SLS as SourceLoaderService
    participant MOSLP as MavenOrgSourceLoader
    participant Maven as Maven.org Repository

    User->>DP: Open .class file
    DP->>API: getSource(entry)
    API->>SLS: getSource(api, entry)
    SLS->>MOSLP: getSource(api, entry)
    MOSLP-->>SLS: null (not in cache)
    SLS-->>API: null
    API-->>DP: null (source not available)
    
    Note over DP: Display decompiled code
    DP->>DP: Create ClassFilePage
    
    Note over DP: Try to find source in background
    DP->>API: loadSource(entry, listener)
    API->>SLS: loadSource(api, entry)
    SLS->>MOSLP: loadSource(api, entry)
    
    MOSLP->>MOSLP: Calculate SHA-1 hash of class
    MOSLP->>Maven: Search for source using SHA-1
    Maven-->>MOSLP: Return source JAR location
    MOSLP->>Maven: Download source JAR
    MOSLP->>MOSLP: Extract matching .java file
    MOSLP-->>SLS: Return source code
    SLS-->>API: Return source code
    API->>DP: sourceLoaded(source)
    
    Note over DP: Replace with original source
    DP->>DP: Create JavaFilePage
    DP->>DP: Transfer view state and listeners
```

Sources: [services/src/main/java/org/jd/gui/view/component/DynamicPage.java:37-53](), [services/src/main/java/org/jd/gui/view/component/DynamicPage.java:96-113](), [services/src/main/java/org/jd/gui/service/sourceloader/MavenOrgSourceLoaderProvider.java:54-69]()

### Maven Source Loading

The `MavenOrgSourceLoaderProvider` implements the most sophisticated source loading mechanism in JD-GUI. It attempts to find original source code from Maven.org using the following steps:

1. Calculate the SHA-1 hash of the class file
2. Query Maven.org to find artifacts matching this hash
3. Extract group ID, artifact ID, and version from search results
4. Download the corresponding source JAR file
5. Extract the matching source file from the JAR

If Maven metadata cannot be determined from the search, the provider attempts to locate it in the `META-INF/maven/*/*/pom.properties` file within the JAR.

Sources: [services/src/main/java/org/jd/gui/service/sourceloader/MavenOrgSourceLoaderProvider.java:115-220]()

### Source Filtering

JD-GUI allows users to configure which packages should be searched for sources through a filter system. By default, it searches for sources from common packages like:

```
+org +com.google +com.springsource +com.sun -com +java +javax +sun +sunw +spring +springframework +springmodules +tomcat +maven +edu
```

Each filter begins with `+` or `-` to indicate whether matching packages should be included or excluded. The `MavenOrgSourceLoaderPreferencesProvider` class provides a preferences panel for users to customize these filters.

Sources: [services/src/main/java/org/jd/gui/service/preferencespanel/MavenOrgSourceLoaderPreferencesProvider.java:25-28](), [services/src/main/java/org/jd/gui/service/sourceloader/MavenOrgSourceLoaderProvider.java:270-291]()

## Source Display Components

JD-GUI uses a hierarchy of specialized components to display source code:

### Component Hierarchy

```mermaid
classDiagram
    JPanel <|-- AbstractTextPage
    AbstractTextPage <|-- HyperlinkPage
    HyperlinkPage <|-- CustomLineNumbersPage
    CustomLineNumbersPage <|-- TypePage
    TypePage <|-- JavaFilePage
    TypePage <|-- ClassFilePage
    
    class AbstractTextPage {
        +RSyntaxTextArea textArea
        +setText(String)
        +highlightText(String, boolean)
        +preferencesChanged(Map)
    }
    
    class HyperlinkPage {
        +addHyperlink(HyperlinkData)
        +openHyperlink(HyperlinkData)
    }
    
    class CustomLineNumbersPage {
        +int[] lineNumberMap
        +initLineNumbers()
        +setLineNumber(int, int)
    }
    
    class TypePage {
        +String getFocusedTypeName()
        +Map declarations
        +Map references
    }
    
    class JavaFilePage {
        +ReferenceListener
        +DeclarationListener
    }
    
    class ClassFilePage {
        +DecompilationListener
    }
```

Sources: [services/src/main/java/org/jd/gui/view/component/AbstractTextPage.java:33-140](), [services/src/main/java/org/jd/gui/view/component/JavaFilePage.java:29-46](), [services/src/main/java/org/jd/gui/view/component/CustomLineNumbersPage.java:30-98]()

### Display Features

The text display system in JD-GUI provides several key features:

1. **Syntax Highlighting**: Uses RSyntaxTextArea to provide Java syntax highlighting
2. **Code Folding**: Allows collapsing methods, classes, and other code blocks
3. **Line Numbers**: Displays original source line numbers with custom rendering
4. **Hyperlinks**: Enables navigation between types, methods, and fields
5. **Search**: Provides text search with highlighting
6. **Zoom**: Allows adjusting font size with Ctrl+Mouse wheel

Sources: [services/src/main/java/org/jd/gui/view/component/AbstractTextPage.java:47-60](), [services/src/main/java/org/jd/gui/view/component/AbstractTextPage.java:97-132]()

### Line Number Handling

JD-GUI implements custom line number rendering to handle mapping between displayed line numbers and original source line numbers. This is particularly important when displaying decompiled code, where line numbers might not match the original source.

The `CustomLineNumbersPage` class provides:

1. A line number mapping array that associates display line numbers with original source line numbers
2. Custom rendering to display the original line numbers in the gutter
3. Support for detecting misalignments between displayed and original line numbers

Sources: [services/src/main/java/org/jd/gui/view/component/CustomLineNumbersPage.java:44-97](), [services/src/main/java/org/jd/gui/view/component/CustomLineNumbersPage.java:278-292]()

## Dynamic Source Replacement

A key feature of JD-GUI's source display system is its ability to dynamically replace decompiled code with original source code when found. This happens through the following process:

1. `DynamicPage` creates a `ClassFilePage` to initially display decompiled code
2. It registers itself as a `LoadSourceListener` with the API
3. When original source is found, the `sourceLoaded` method is called
4. `DynamicPage` replaces the `ClassFilePage` with a `JavaFilePage`
5. It transfers view state (scroll position) and active listeners to the new page

This approach provides a seamless user experience, as the interface updates automatically if better source code is found without requiring user interaction.

The view state transfer includes:

- Scroll position
- Previously opened URI (if any)
- Current collection of indexes for navigation

Sources: [services/src/main/java/org/jd/gui/view/component/DynamicPage.java:96-113]()

## Source Loader SPI Architecture

JD-GUI uses a Service Provider Interface (SPI) architecture for source loaders, allowing for extensibility. The core interfaces and implementations include:

```mermaid
classDiagram
    interface SourceLoader {
        +getSource(API, Container.Entry)
        +loadSource(API, Container.Entry)
        +loadSourceFile(API, Container.Entry)
    }
    
    class SourceLoaderService {
        -Collection~SourceLoader~ providers
        +getSource(API, Container.Entry)
        +loadSource(API, Container.Entry)
        +getSourceFile(API, Container.Entry)
    }
    
    class MavenOrgSourceLoaderProvider {
        -HashSet~Container.Entry~ failed
        -HashMap~Container.Entry, File~ cache
        +getSource(API, Container.Entry)
        +loadSource(API, Container.Entry)
        +loadSourceFile(API, Container.Entry)
    }
    
    SourceLoader <|.. MavenOrgSourceLoaderProvider
    SourceLoaderService --> SourceLoader : delegates to
```

The `SourceLoaderService` iterates through all registered `SourceLoader` implementations, trying each one until a source is found. Currently, the primary implementation is `MavenOrgSourceLoaderProvider`.

Sources: [api/src/main/java/org/jd/gui/spi/SourceLoader.java:15-21](), [app/src/main/java/org/jd/gui/service/sourceloader/SourceLoaderService.java:24-59](), [services/src/main/java/org/jd/gui/service/sourceloader/MavenOrgSourceLoaderProvider.java:27-43]()

## Configuration Options

Users can configure source loading behavior through the preferences panel. The key configuration options include:

1. **Enable/Disable Source Loading**: Turn on or off the automatic source loading feature
2. **Package Filters**: Specify which packages should have sources loaded from Maven.org

The preferences are stored persistently and applied across sessions. The default filters include common Java packages and popular open-source frameworks.

| Setting | Description | Default |
|---------|-------------|---------|
| Activation | Enable/disable Maven.org source loading | Enabled |
| Filters | Package include/exclude patterns | `+org +com.google +com.springsource +com.sun -com +java +javax +sun +sunw +spring +springframework +springmodules +tomcat +maven +edu` |

Sources: [services/src/main/java/org/jd/gui/service/preferencespanel/MavenOrgSourceLoaderPreferencesProvider.java:42-77](), [services/src/main/java/org/jd/gui/service/preferencespanel/MavenOrgSourceLoaderPreferencesProvider.java:105-107]()

## Integration with Other Systems

The source loading and display system integrates with other JD-GUI systems:

1. **Decompilation System**: Falls back to decompilation when original source isn't available
2. **Indexing and Search**: Enables type and reference search across both original and decompiled sources
3. **Container and Navigation System**: Accesses class files from various containers (JAR, WAR, directories)
4. **Preferences System**: Stores and retrieves source loading configuration

These integrations ensure a consistent user experience regardless of whether viewing original source code or decompiled bytecode.

Sources: [services/src/main/java/org/jd/gui/view/component/DynamicPage.java:77-85](), [services/src/main/java/org/jd/gui/view/component/DynamicPage.java:104-111]()

---

# Page: Indexing and Search

# Indexing and Search

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/src/main/java/org/jd/gui/controller/SearchInConstantPoolsController.java](app/src/main/java/org/jd/gui/controller/SearchInConstantPoolsController.java)
- [app/src/main/java/org/jd/gui/service/extension/ExtensionService.java](app/src/main/java/org/jd/gui/service/extension/ExtensionService.java)
- [app/src/main/java/org/jd/gui/service/treenode/TreeNodeFactoryService.java](app/src/main/java/org/jd/gui/service/treenode/TreeNodeFactoryService.java)
- [app/src/main/java/org/jd/gui/util/net/UriUtil.java](app/src/main/java/org/jd/gui/util/net/UriUtil.java)
- [app/src/main/java/org/jd/gui/view/component/panel/TreeTabbedPanel.java](app/src/main/java/org/jd/gui/view/component/panel/TreeTabbedPanel.java)
- [services/src/main/java/org/jd/gui/service/fileloader/AbstractFileLoaderProvider.java](services/src/main/java/org/jd/gui/service/fileloader/AbstractFileLoaderProvider.java)
- [services/src/main/java/org/jd/gui/service/indexer/JavaFileIndexerProvider.java](services/src/main/java/org/jd/gui/service/indexer/JavaFileIndexerProvider.java)
- [services/src/main/java/org/jd/gui/service/treenode/JavaFileTreeNodeFactoryProvider.java](services/src/main/java/org/jd/gui/service/treenode/JavaFileTreeNodeFactoryProvider.java)
- [services/src/main/java/org/jd/gui/service/treenode/ModuleInfoFileTreeNodeFactoryProvider.java](services/src/main/java/org/jd/gui/service/treenode/ModuleInfoFileTreeNodeFactoryProvider.java)
- [services/src/main/java/org/jd/gui/util/index/IndexesUtil.java](services/src/main/java/org/jd/gui/util/index/IndexesUtil.java)
- [services/src/main/java/org/jd/gui/util/parser/antlr/AbstractJavaListener.java](services/src/main/java/org/jd/gui/util/parser/antlr/AbstractJavaListener.java)
- [services/src/main/java/org/jd/gui/view/component/ModuleInfoFilePage.java](services/src/main/java/org/jd/gui/view/component/ModuleInfoFilePage.java)
- [services/src/main/java/org/jd/gui/view/component/TypePage.java](services/src/main/java/org/jd/gui/view/component/TypePage.java)

</details>



This page documents the indexing and search functionality in JD-GUI, which enables fast discovery and navigation of Java code elements. The indexing system builds an in-memory representation of all code elements, while the search system provides ways to query this index and navigate through the codebase.

For information on the decompilation process itself, see [Decompilation System](#4.1). For details on how source code is loaded and displayed, see [Source Loading and Display](#4.2).

## 1. Indexing Architecture

The indexing system in JD-GUI creates in-memory representations of Java code elements to enable quick searching and navigation. The system indexes various elements including types, methods, fields, strings, and as of Java 9, module-related components.

```mermaid
flowchart TD
    subgraph "Indexing Pipeline"
        direction LR
        Container["Container Entry"] --> Indexers
        Indexers --> Indexes["Indexes Repository"]
    end

    subgraph "Indexers"
        direction TB
        IndexerSPI["Indexer SPI"] --> JavaFileIndexer["JavaFileIndexerProvider"]
        IndexerSPI --> ClassFileIndexer["ClassFileIndexerProvider"]
        IndexerSPI --> ZipFileIndexer["ZipFileIndexerProvider"]
        IndexerSPI --> ModuleIndexer["ModuleIndexerProvider"]
    end

    subgraph "Indexed Elements"
        direction TB
        Indexes --> TypeDecl["Type Declarations"]
        Indexes --> MethodDecl["Method Declarations"]
        Indexes --> FieldDecl["Field Declarations"]
        Indexes --> TypeRef["Type References"]
        Indexes --> MethodRef["Method References"]
        Indexes --> FieldRef["Field References"]
        Indexes --> StringLiterals["String Literals"]
        Indexes --> ModuleDecl["Module Declarations"]
    end

    subgraph "Consumers"
        direction TB
        Indexes --> SearchEngine["SearchInConstantPoolsController"]
        Indexes --> HyperlinkResolver["Hyperlink Navigation"]
        Indexes --> TypeHierarchyView["Type Hierarchy View"]
    end
```

Sources: [services/src/main/java/org/jd/gui/service/indexer/JavaFileIndexerProvider.java:8-69](), [services/src/main/java/org/jd/gui/util/index/IndexesUtil.java:8-69]()

### 1.1 Indexing Process

The indexing process begins when a container (JAR, WAR, directory) is opened. Each file in the container is processed by appropriate indexer implementations that extract and catalog various code elements.

```mermaid
sequenceDiagram
    participant Container as "Container.Entry"
    participant API as "API"
    participant Indexer as "IndexerProvider"
    participant ANTLR as "ANTLRJavaParser"
    participant Indexes as "Indexes"
    
    Container->>API: getIndexes()
    API->>Indexer: index(api, entry, indexes)
    
    alt JavaFileIndexerProvider
        Indexer->>ANTLR: parse(inputStream, listener)
        ANTLR-->>Indexer: return parsed elements
        Indexer->>Indexes: addToIndexes("typeDeclarations", typeSet, entry)
        Indexer->>Indexes: addToIndexes("methodDeclarations", methodSet, entry)
        Indexer->>Indexes: addToIndexes("fieldDeclarations", fieldSet, entry)
        Indexer->>Indexes: addToIndexes("strings", stringSet, entry)
        Indexer->>Indexes: addToIndexes("subTypeNames", superTypeMap, entry)
    end
```

Sources: [services/src/main/java/org/jd/gui/service/indexer/JavaFileIndexerProvider.java:38-69]()

The central class for Java file indexing is the `JavaFileIndexerProvider`, which uses ANTLR to parse Java source files and extract declarations and references. For each entry, the indexer:

1. Parses the file using ANTLR
2. Extracts declarations (types, methods, fields, etc.)
3. Extracts references (type references, method calls, field access, etc.) 
4. Adds the extracted information to the indexes

### 1.2 Index Structure

JD-GUI maintains several indexes to support different kinds of searches and navigations. The main indexes include:

| Index Name | Description | Used For |
|------------|-------------|----------|
| typeDeclarations | Maps type names to their declaring entries | Finding type definitions, "Open Type" feature |
| methodDeclarations | Maps method names to their declaring entries | Finding method definitions |
| fieldDeclarations | Maps field names to their declaring entries | Finding field definitions |
| constructorDeclarations | Maps constructor names to their declaring entries | Finding constructor definitions |
| typeReferences | Maps type names to entries referencing them | Finding type usages |
| methodReferences | Maps method names to entries referencing them | Finding method usages |
| fieldReferences | Maps field names to entries referencing them | Finding field usages |
| constructorReferences | Maps constructor names to entries referencing them | Finding constructor usages |
| strings | Maps string literals to their containing entries | Finding string usages |
| subTypeNames | Maps supertype names to their subtypes | Building type hierarchies |
| javaModuleDeclarations | Maps module names to their declaring entries | Finding module definitions (Java 9+) |
| javaModuleReferences | Maps module names to entries referencing them | Finding module usages (Java 9+) |

Sources: [services/src/main/java/org/jd/gui/service/indexer/JavaFileIndexerProvider.java:45-65](), [app/src/main/java/org/jd/gui/controller/SearchInConstantPoolsController.java:213-277]()

## 2. Search System

JD-GUI provides a powerful search system that leverages the indexes created during the indexing process. The main search capabilities are exposed through the "Search in Constant Pools" feature.

### 2.1 Search Implementation 

The search functionality is primarily implemented in the `SearchInConstantPoolsController` class, which coordinates between the UI, the indexes, and the presentation of results.

```mermaid
flowchart TD
    subgraph "Search Flow"
        User["User Input"] --> SearchView["SearchInConstantPoolsView"]
        SearchView --> Controller["SearchInConstantPoolsController"]
        Controller --> Executor["Executor Service"]
        Executor --> IndexMatcher["Index Matcher"]
        IndexMatcher --> ResultsCache["Results Cache"]
        ResultsCache --> FilterContainer["DelegatingFilterContainer"]
        FilterContainer --> ResultsTree["Results Tree View"]
    end

    subgraph "Pattern Matching"
        Pattern["Search Pattern"] --> Wildcard["Wildcard Processing"]
        Wildcard --> Regex["Regular Expression"]
        Regex --> Matcher["Matcher"]
    end

    subgraph "Search Categories"
        Categories["Search Categories"] --> TypeSearch["Types (t)"]
        Categories --> ConstructorSearch["Constructors (c)"]
        Categories --> MethodSearch["Methods (m)"]
        Categories --> FieldSearch["Fields (f)"]
        Categories --> StringSearch["Strings (s)"]
        Categories --> ModuleSearch["Modules (M)"]
    end

    subgraph "Search Scope"
        Scope["Search Scope"] --> Declarations["Declarations (d)"]
        Scope --> References["References (r)"]
    end
```

Sources: [app/src/main/java/org/jd/gui/controller/SearchInConstantPoolsController.java:33-151]()

### 2.2 Search Capabilities

JD-GUI supports a variety of search options, allowing users to find different types of elements:

1. **Element Types**:
   - Types (classes, interfaces, enums)
   - Constructors
   - Methods
   - Fields
   - String literals
   - Modules (Java 9+)

2. **Search Scope**:
   - Declarations
   - References

3. **Pattern Matching**:
   - Simple text search
   - Wildcard search with `*` (any sequence) and `?` (single character)
   - Regular expression-based matching

Sources: [app/src/main/java/org/jd/gui/controller/SearchInConstantPoolsController.java:213-277](), [app/src/main/java/org/jd/gui/controller/SearchInConstantPoolsController.java:388-416]()

### 2.3 Search Pattern Processing

Search patterns are processed to support wildcards and efficient matching:

```mermaid
flowchart LR
    Pattern["Raw Pattern"] --> WildcardCheck["Check for * and ?"]
    
    WildcardCheck -->|Simple char| SimpleMatch["Match by first character (fast path)"]
    WildcardCheck -->|Complex pattern| RegexConversion["Convert to regex pattern"]
    
    SimpleMatch --> Results["Match Results"]
    RegexConversion --> PatternCompile["Compile regex pattern"]
    PatternCompile --> RegexMatch["Apply regex matcher"]
    RegexMatch --> Results
    
    Results --> Cache["Cache results by pattern+index"]
```

Sources: [app/src/main/java/org/jd/gui/controller/SearchInConstantPoolsController.java:280-318](), [app/src/main/java/org/jd/gui/controller/SearchInConstantPoolsController.java:388-416]()

The search system implements performance optimizations:

1. **First-character optimization**: For single-character patterns, a fast-path method is used
2. **Result caching**: Search results are cached based on pattern+index to avoid recomputation
3. **Incremental search**: When extending a search pattern, previous results are used as a starting point

## 3. Integration with Navigation

The indexing and search systems integrate closely with JD-GUI's navigation capabilities, enabling features like hyperlinks, type hierarchy views, and "Open Type" functionality.

### 3.1 Hyperlink Resolution

When you click on a reference in the code view, JD-GUI uses the indexes to resolve the target declaration:

```mermaid
sequenceDiagram
    participant User
    participant TypePage as "TypePage"
    participant IndexesUtil as "IndexesUtil"
    participant API as "API"
    
    User->>TypePage: Click hyperlink
    TypePage->>IndexesUtil: findInternalTypeName(indexes, typeName)
    IndexesUtil-->>TypePage: Return matching entries
    
    alt Same container
        TypePage->>API: openURI(URI)
    else Different container
        TypePage->>API: openURI(x, y, entries, null, fragment)
    end
    
    API-->>User: Display target declaration
```

Sources: [services/src/main/java/org/jd/gui/view/component/TypePage.java:55-102](), [services/src/main/java/org/jd/gui/util/index/IndexesUtil.java:21-67]()

### 3.2 Highlight and Focus

When navigating to a declaration or search result, JD-GUI uses the indexes to highlight the relevant code elements:

1. **Fragment-based navigation**: Using URI fragments like `TypeName-methodName-()V` to locate specific elements
2. **Search-based highlighting**: Using query parameters to highlight matching patterns
3. **Position-based navigation**: Using document positions to navigate to specific locations

Sources: [services/src/main/java/org/jd/gui/view/component/TypePage.java:111-157](), [services/src/main/java/org/jd/gui/view/component/TypePage.java:227-294]()

### 3.3 Search Result Navigation

After performing a search in constant pools, the results are displayed in a tree view. When a result is selected, JD-GUI navigates to the corresponding location and highlights all matches:

```mermaid
sequenceDiagram
    participant User
    participant SearchController as "SearchInConstantPoolsController"
    participant OpenCallback as "OpenCallback"
    participant URI as "URI with query parameters"
    participant TypePage as "TypePage"
    
    User->>SearchController: Select search result
    SearchController->>SearchController: Build query string with pattern and flags
    SearchController->>OpenCallback: accept(uri)
    OpenCallback->>TypePage: openUri(uri)
    TypePage->>TypePage: Parse query parameters
    TypePage->>TypePage: Find and highlight matching elements
    TypePage-->>User: Display code with highlights
```

Sources: [app/src/main/java/org/jd/gui/controller/SearchInConstantPoolsController.java:418-473]()

## 4. Extension Points

The indexing and search system is designed to be extensible through JD-GUI's Service Provider Interface (SPI) mechanism.

### 4.1 Indexer SPI

New indexers can be added by implementing the `Indexer` SPI:

```java
public interface Indexer {
    String[] getSelectors();
    void index(API api, Container.Entry entry, Indexes indexes);
}
```

JD-GUI loads indexer implementations through Java's ServiceLoader mechanism, allowing third-party extensions without modifying the core codebase.

Sources: [services/src/main/java/org/jd/gui/service/indexer/JavaFileIndexerProvider.java:8-39](), [app/src/main/java/org/jd/gui/service/extension/ExtensionService.java:8-85]()

### 4.2 Custom Search Implementations

The search and indexing system is used by various components in JD-GUI:

1. **Module-specific indexing and searching**: For Java 9+ modules
2. **Custom highlighting implementations**: For different file types
3. **Type hierarchy navigation**: Using subtype relationships

Sources: [services/src/main/java/org/jd/gui/view/component/ModuleInfoFilePage.java:207-257](), [services/src/main/java/org/jd/gui/service/treenode/ModuleInfoFileTreeNodeFactoryProvider.java:8-96]()

## 5. Performance Considerations

JD-GUI's indexing and search system includes several optimizations for performance:

1. **Lazy indexing**: Files are indexed on demand rather than all at once
2. **Result caching**: Search results are cached to avoid redundant computation
3. **First-character optimization**: Fast-path for simple search patterns
4. **Concurrent processing**: Using executor services for background indexing
5. **Limited cache size**: The search cache is limited to prevent memory issues:
   ```java
   protected static final int CACHE_MAX_ENTRIES = 5*20*9;
   ```

Sources: [app/src/main/java/org/jd/gui/controller/SearchInConstantPoolsController.java:34-68](), [app/src/main/java/org/jd/gui/controller/SearchInConstantPoolsController.java:280-318]()

## Summary

The indexing and search system is a central component of JD-GUI that enables efficient navigation and exploration of Java code. By maintaining comprehensive indexes of various code elements, JD-GUI provides powerful features such as "Search in Constant Pools," hyperlink navigation, and type hierarchy views.

The system is designed to be extensible through JD-GUI's SPI mechanism, allowing third-party extensions to support additional file types and search capabilities. Performance optimizations, such as result caching and concurrent processing, ensure that the system remains responsive even with large codebases.

---

# Page: User Interface

# User Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/src/main/java/org/jd/gui/App.java](app/src/main/java/org/jd/gui/App.java)
- [app/src/main/java/org/jd/gui/controller/MainController.java](app/src/main/java/org/jd/gui/controller/MainController.java)
- [app/src/main/java/org/jd/gui/view/AboutView.java](app/src/main/java/org/jd/gui/view/AboutView.java)
- [app/src/main/java/org/jd/gui/view/GoToView.java](app/src/main/java/org/jd/gui/view/GoToView.java)
- [app/src/main/java/org/jd/gui/view/MainView.java](app/src/main/java/org/jd/gui/view/MainView.java)
- [app/src/main/java/org/jd/gui/view/OpenTypeHierarchyView.java](app/src/main/java/org/jd/gui/view/OpenTypeHierarchyView.java)
- [app/src/main/java/org/jd/gui/view/OpenTypeView.java](app/src/main/java/org/jd/gui/view/OpenTypeView.java)
- [app/src/main/java/org/jd/gui/view/PreferencesView.java](app/src/main/java/org/jd/gui/view/PreferencesView.java)
- [app/src/main/java/org/jd/gui/view/SaveAllSourcesView.java](app/src/main/java/org/jd/gui/view/SaveAllSourcesView.java)
- [app/src/main/java/org/jd/gui/view/SearchInConstantPoolsView.java](app/src/main/java/org/jd/gui/view/SearchInConstantPoolsView.java)
- [app/src/main/java/org/jd/gui/view/SelectLocationView.java](app/src/main/java/org/jd/gui/view/SelectLocationView.java)
- [app/src/main/resources/org/jd/gui/images/jd_icon_32.png](app/src/main/resources/org/jd/gui/images/jd_icon_32.png)

</details>



This page documents the user interface components and architecture of JD-GUI. It covers the main window layout, dialog systems, and how user interactions are processed within the application. For information about code viewing components specifically, see [Code Viewing Components](#5.1).

## Main Window Architecture

The JD-GUI main window is built following the Model-View-Controller (MVC) pattern. The `MainView` class creates and manages all UI components, while the `MainController` handles user actions and business logic.

```mermaid
classDiagram
    class "MainController" {
        -MainView mainView
        -Configuration configuration
        -History history
        +openFile()
        +openURI()
        +onFind()
        +onOpenType()
        +onSaveSource()
    }
    class "MainView" {
        -JFrame mainFrame
        -JMenuBar menuBar
        -JToolBar toolBar
        -MainTabbedPanel mainTabbedPanel
        -Box findPanel
        +showFindPanel()
        +updateHistoryActions()
        +addMainPanel()
    }
    class "App" {
        +main()
    }
    class "JFrame" {
    }
    
    App --> "MainController" : creates
    "MainController" --> "MainView" : creates and configures
    "MainView" ..> "JFrame" : creates mainFrame
    "MainController" -- "MainView" : callbacks
```

Sources: [app/src/main/java/org/jd/gui/controller/MainController.java:56-86](), [app/src/main/java/org/jd/gui/view/MainView.java:41-57](), [app/src/main/java/org/jd/gui/App.java:60-62]()

## Main Window Components

The JD-GUI main window consists of several key components:

```mermaid
flowchart TD
    subgraph "MainFrame"
        MenuBar["MenuBar (File, Edit, Navigation, etc.)"]
        ToolBar["ToolBar (Open, Search, Navigate, etc.)"]
        MainPanels["MainTabbedPanel (displays content)"]
        FindPanel["FindPanel (search in current panel)"]
    end
    
    MenuBar --> Actions["Action Callbacks"]
    ToolBar --> Actions
    Actions --> MainController["MainController"]
    MainController --> Open["Open Files/Types"]
    MainController --> Search["Search Operations"]
    MainController --> Navigation["Navigation Actions"]
    MainController --> ContentOps["Content Operations"]
```

Sources: [app/src/main/java/org/jd/gui/view/MainView.java:90-246](), [app/src/main/java/org/jd/gui/view/MainView.java:248-336]()

### Menu Bar and Toolbar

The menu bar provides access to all application functions, organized into logical groups:

- **File Menu**: Open, Close, Save, Save All Sources, Recent Files
- **Edit Menu**: Copy, Paste, Select All, Find
- **Navigation Menu**: Open Type, Type Hierarchy, Go To Line, Back/Forward
- **Search Menu**: Search in Constant Pools
- **Help Menu**: JD Website, Issues, Preferences, About

The toolbar provides quick access to frequently used functions:

- Open File
- Open Type
- Search
- Navigation (Back/Forward)

Sources: [app/src/main/java/org/jd/gui/view/MainView.java:174-246](), [app/src/main/java/org/jd/gui/view/MainView.java:248-261]()

### Find Panel

The Find Panel appears when the user initiates a search within a document. It includes:

- Text input field with history dropdown
- Case sensitivity toggle
- Next/Previous navigation buttons
- Close button

Sources: [app/src/main/java/org/jd/gui/view/MainView.java:95-171](), [app/src/main/java/org/jd/gui/controller/MainController.java:302-318]()

## Dialog Windows

JD-GUI employs several dialog windows for specialized functions:

### Search and Navigation Dialogs

```mermaid
flowchart LR
    subgraph "Dialog System"
        OpenType["OpenTypeView"]
        OpenTypeHierarchy["OpenTypeHierarchyView"]
        SearchInConstantPools["SearchInConstantPoolsView"]
        GoTo["GoToView"]
    end
    
    MainController --> OpenType
    MainController --> OpenTypeHierarchy
    MainController --> SearchInConstantPools
    MainController --> GoTo
    
    OpenType --> TypeSelection["Type Selection"]
    OpenTypeHierarchy --> HierarchyDisplay["Hierarchy Tree"]
    SearchInConstantPools --> SearchResults["Search Results"]
    GoTo --> LineInput["Line Number Entry"]
    
    TypeSelection --> NavAction["Navigation Action"]
    HierarchyDisplay --> NavAction
    SearchResults --> NavAction
    LineInput --> NavAction
    
    NavAction --> MainController
```

Sources: [app/src/main/java/org/jd/gui/view/OpenTypeView.java](), [app/src/main/java/org/jd/gui/view/OpenTypeHierarchyView.java](), [app/src/main/java/org/jd/gui/view/SearchInConstantPoolsView.java](), [app/src/main/java/org/jd/gui/view/GoToView.java]()

### Utility Dialogs

- **About Dialog**: Displays version information and credits
- **Preferences Dialog**: Allows customization of application settings
- **Save All Sources Dialog**: Shows progress when saving multiple source files

Sources: [app/src/main/java/org/jd/gui/view/AboutView.java](), [app/src/main/java/org/jd/gui/view/PreferencesView.java](), [app/src/main/java/org/jd/gui/view/SaveAllSourcesView.java]()

## User Interaction Flow

The main interaction flow demonstrates how user actions are processed through the UI system:

```mermaid
sequenceDiagram
    participant User
    participant MainView
    participant MainController
    participant Services

    User->>MainView: Clicks UI element (menu/button)
    MainView->>MainController: Invokes action callback
    MainController->>Services: Calls appropriate service
    Services-->>MainController: Returns result
    MainController-->>MainView: Updates UI
    MainView-->>User: Sees updated content

    User->>MainView: Opens file
    MainView->>MainController: onOpen() callback
    MainController->>Services: Loads file via FileLoaderService
    Services-->>MainController: Returns loaded content
    MainController->>MainView: addPanel() with content
    MainView-->>User: Sees decompiled code
```

Sources: [app/src/main/java/org/jd/gui/controller/MainController.java:171-202](), [app/src/main/java/org/jd/gui/controller/MainController.java:433-459]()

## UI Creation and Initialization

JD-GUI's UI is initialized in a specific sequence that ensures proper component setup:

1. The `App` class creates a `MainController` instance
2. `MainController` creates a `MainView` instance
3. `MainView` builds all UI components and registers callbacks
4. `MainController.show()` displays the main window
5. Background service initialization occurs after the UI is visible

```mermaid
flowchart TD
    App["App.main()"] --> CreateController["Create MainController"]
    CreateController --> InitController["Initialize Controller"]
    InitController --> CreateView["Create MainView"]
    CreateView --> SetupView["Setup UI Components"]
    SetupView --> RegisterCallbacks["Register Action Callbacks"]
    RegisterCallbacks --> ShowUI["Show Main Window"]
    ShowUI --> InitServices["Initialize Background Services"]
    
    subgraph "Background Services Initialization"
        InitServices --> UriLoader["UriLoaderService"]
        InitServices --> FileLoader["FileLoaderService"]
        InitServices --> Container["ContainerFactoryService"]
        InitServices --> Indexer["IndexerService"]
        InitServices --> TreeNode["TreeNodeFactoryService"]
        InitServices --> Type["TypeFactoryService"]
    end
```

Sources: [app/src/main/java/org/jd/gui/App.java:60-62](), [app/src/main/java/org/jd/gui/controller/MainController.java:76-116](), [app/src/main/java/org/jd/gui/controller/MainController.java:119-168]()

## UI Component Creation Process

JD-GUI's UI components are created using a consistent pattern:

1. Class constructor receives references to required dependencies
2. Component creation is delegated to Swing's event dispatch thread via `SwingUtil.invokeLater()`
3. UI components are assembled with appropriate listeners and layout managers
4. Final setup (like dialog pack and position) is performed

This approach ensures thread safety when working with Swing components.

Sources: [app/src/main/java/org/jd/gui/view/MainView.java:57-336](), [app/src/main/java/org/jd/gui/view/AboutView.java:28-126]()

## Platform-Specific Adaptations

JD-GUI adapts its UI for different platforms:

- **macOS**: Special handling for application menu, dialog borders, and window management
- **Linux**: Workarounds for GTK look and feel issues
- **All Platforms**: Native look and feel with fallback mechanisms

```mermaid
flowchart TD
    PlatformCheck["PlatformService.getInstance().isXXX()"]
    
    PlatformCheck --> IsMac{"Is macOS?"}
    PlatformCheck --> IsLinux{"Is Linux?"}
    
    IsMac -->|Yes| MacOSAdjustments["Apply macOS UI Adjustments"]
    IsLinux -->|Yes| LinuxAdjustments["Apply GTK Workarounds"]
    
    MacOSAdjustments --> AdjustBorders["Adjust Dialog Borders"]
    MacOSAdjustments --> SkipExitMenu["Skip Exit Menu"]
    MacOSAdjustments --> SkipAboutMenu["Skip About Menu"]
    
    LinuxAdjustments --> GTKPopupFix["Install GTK Popup Bug Workaround"]
```

Sources: [app/src/main/java/org/jd/gui/controller/MainController.java:80-82](), [app/src/main/java/org/jd/gui/view/MainView.java:163-171](), [app/src/main/java/org/jd/gui/view/MainView.java:209-212](), [app/src/main/java/org/jd/gui/view/MainView.java:242-245]()

## UI Icons and Resources

JD-GUI uses various icons to improve visual recognition of UI elements:

1. Application icons in multiple sizes (32px, 64px, 128px)
2. Toolbar and menu action icons
3. Type-specific icons in search and navigation views

Sources: [app/src/main/java/org/jd/gui/view/MainView.java:91](), [app/src/main/resources/org/jd/gui/images/jd_icon_32.png]()

## Event Handling and Action Callbacks

JD-GUI uses a callback-based approach for handling user actions:

1. UI components are configured with anonymous ActionListener implementations
2. These listeners invoke corresponding methods in the MainController
3. Controller methods process the action and update the UI accordingly

This separation of concerns keeps UI code focused on presentation while business logic remains in the controller.

Sources: [app/src/main/java/org/jd/gui/view/MainView.java:57-85](), [app/src/main/java/org/jd/gui/controller/MainController.java:171-397]()

---

# Page: Code Viewing Components

# Code Viewing Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/src/main/java/org/jd/gui/service/configuration/ConfigurationXmlPersisterProvider.java](app/src/main/java/org/jd/gui/service/configuration/ConfigurationXmlPersisterProvider.java)
- [services/src/main/java/org/jd/gui/service/preferencespanel/ClassFileDecompilerPreferencesProvider.java](services/src/main/java/org/jd/gui/service/preferencespanel/ClassFileDecompilerPreferencesProvider.java)
- [services/src/main/java/org/jd/gui/service/preferencespanel/ClassFileSaverPreferencesProvider.java](services/src/main/java/org/jd/gui/service/preferencespanel/ClassFileSaverPreferencesProvider.java)
- [services/src/main/java/org/jd/gui/service/sourcesaver/ClassFileSourceSaverProvider.java](services/src/main/java/org/jd/gui/service/sourcesaver/ClassFileSourceSaverProvider.java)
- [services/src/main/java/org/jd/gui/service/treenode/ClassFileTreeNodeFactoryProvider.java](services/src/main/java/org/jd/gui/service/treenode/ClassFileTreeNodeFactoryProvider.java)
- [services/src/main/java/org/jd/gui/view/component/AbstractTextPage.java](services/src/main/java/org/jd/gui/view/component/AbstractTextPage.java)
- [services/src/main/java/org/jd/gui/view/component/ClassFilePage.java](services/src/main/java/org/jd/gui/view/component/ClassFilePage.java)
- [services/src/main/java/org/jd/gui/view/component/CustomLineNumbersPage.java](services/src/main/java/org/jd/gui/view/component/CustomLineNumbersPage.java)
- [services/src/main/java/org/jd/gui/view/component/JavaFilePage.java](services/src/main/java/org/jd/gui/view/component/JavaFilePage.java)
- [services/src/main/java/org/jd/gui/view/component/TextPage.java](services/src/main/java/org/jd/gui/view/component/TextPage.java)

</details>



## Overview

This page documents the core components responsible for displaying code in JD-GUI. These components handle the visualization, navigation, and interaction with both decompiled Java class files and source code files. The code viewing components sit at the center of the user experience, providing syntax highlighting, line numbering, hyperlink navigation, and search capabilities.

For information about the decompilation system that generates the source code, see [Decompilation System](#4.1). For details on how files are loaded, see [Source Loading and Display](#4.2).

## Component Hierarchy

The code viewing components in JD-GUI are organized in a hierarchical inheritance structure, with each level adding specialized functionality.

```mermaid
classDiagram
    class "JPanel" {
        +Basic panel functionality
    }
    class "AbstractTextPage" {
        +Text viewing capabilities
        +Syntax highlighting
        +Search functionality
        +Line navigation
        +Font size adjustment
    }
    class "TextPage" {
        +Copy functionality
        +Save functionality
        +Basic text display
    }
    class "HyperlinkPage" {
        +Hyperlink support
        +Navigation between code elements
    }
    class "CustomLineNumbersPage" {
        +Custom line number support
        +Original to displayed line mapping
    }
    class "TypePage" {
        +Type declarations
        +Type references
        +String constants
    }
    class "ClassFilePage" {
        +Class file decompilation
        +Decompiler integration
        +Source code preferences
    }
    class "JavaFilePage" {
        +Java source parsing
        +ANTLR integration
        +Declaration/reference handling
    }
    
    JPanel <|-- "AbstractTextPage"
    "AbstractTextPage" <|-- "TextPage"
    "TextPage" <|-- "HyperlinkPage"
    "HyperlinkPage" <|-- "CustomLineNumbersPage"
    "CustomLineNumbersPage" <|-- "TypePage"
    "TypePage" <|-- "ClassFilePage"
    "TypePage" <|-- "JavaFilePage"
```

Sources: [services/src/main/java/org/jd/gui/view/component/AbstractTextPage.java](), [services/src/main/java/org/jd/gui/view/component/TextPage.java](), [services/src/main/java/org/jd/gui/view/component/CustomLineNumbersPage.java](), [services/src/main/java/org/jd/gui/view/component/ClassFilePage.java](), [services/src/main/java/org/jd/gui/view/component/JavaFilePage.java]()

## Key Components

### AbstractTextPage

`AbstractTextPage` is the foundation class for all code viewing components. It provides essential text display and navigation capabilities.

#### Key Features
- Syntax highlighting using RSyntaxTextArea
- Text search functionality
- Line number navigation
- Font size adjustment with Ctrl+Mouse Wheel
- URI-based navigation

```mermaid
flowchart TD
    subgraph "AbstractTextPage"
        init["Constructor initialization"]
        text["Text display (RSyntaxTextArea)"]
        search["Search functionality"]
        lineNav["Line number navigation"]
        fontAdj["Font size adjustment"]
        uri["URI-based navigation"]
        
        init --> text
        text --> search
        text --> lineNav
        text --> fontAdj
        text --> uri
    end
```

Sources: [services/src/main/java/org/jd/gui/view/component/AbstractTextPage.java:33-429]()

### TextPage

`TextPage` extends `AbstractTextPage` to add content manipulation capabilities:

- Copy selected text to clipboard
- Select all text in the view
- Save content to an output stream

Sources: [services/src/main/java/org/jd/gui/view/component/TextPage.java:22-52]()

### CustomLineNumbersPage

`CustomLineNumbersPage` adds support for custom line numbering, which is crucial for showing original line numbers in decompiled code.

#### Key Features
- Maps between original source line numbers and displayed line numbers
- Displays line numbers differently when misaligned
- Supports line number searching and navigation
- Customizable error highlighting for misaligned line numbers

```mermaid
flowchart TD
    subgraph "CustomLineNumbersPage"
        lineMap["lineNumberMap array"]
        paintLine["paintLineNumber method"]
        setLineNum["setLineNumber method"]
        getTextArea["getTextAreaLineNumber method"]
        
        lineMap --> paintLine
        lineMap --> setLineNum
        lineMap --> getTextArea
    end
    
    subgraph "SourceLineNumberList"
        render["paintComponent method"]
        prefSize["getPreferredSize method"]
        
        render --> paintLine
    end
```

Sources: [services/src/main/java/org/jd/gui/view/component/CustomLineNumbersPage.java:30-322]()

### ClassFilePage

`ClassFilePage` is a specialized component for displaying decompiled class files. 

#### Key Features
- Integrates with `ClassFileToJavaSourceDecompiler` for decompilation
- Maps between original and displayed line numbers
- Handles preferences for decompilation options
- Provides hyperlinks to declarations and references
- Saves decompiled code with various options

```mermaid
flowchart TD
    subgraph "ClassFilePage"
        decompile["decompile method"]
        save["save method"]
        goToLine["goToLineNumber method"]
        printer["ClassFilePrinter inner class"]
    end
    
    decompiler["ClassFileToJavaSourceDecompiler"] --> decompile
    preferences["User preferences"] --> decompile
    decompile --> printer
    printer --> text["Set text content"]
    printer --> lineNumbers["Set line numbers"]
    
    save --> decompiler
    save --> preferences
```

Sources: [services/src/main/java/org/jd/gui/view/component/ClassFilePage.java:27-334]()

### JavaFilePage

`JavaFilePage` handles the display of Java source code files (as opposed to decompiled class files).

#### Key Features
- Parses Java source using ANTLR parser
- Provides hyperlinks to declarations and references
- Displays type declarations and method calls
- Syntax highlighting specific to Java

Sources: [services/src/main/java/org/jd/gui/view/component/JavaFilePage.java:30-745]()

## Feature Details

### Syntax Highlighting

JD-GUI uses the RSyntaxTextArea library for syntax highlighting. Configuration is set based on file type:

| Component | Syntax Style | Implementation |
|-----------|--------------|----------------|
| ClassFilePage | SyntaxConstants.SYNTAX_STYLE_JAVA | Specified in getSyntaxStyle() method |
| JavaFilePage | SyntaxConstants.SYNTAX_STYLE_JAVA | Specified in getSyntaxStyle() method |
| TextPage | SyntaxConstants.SYNTAX_STYLE_NONE | Default in AbstractTextPage |

Sources: [services/src/main/java/org/jd/gui/view/component/AbstractTextPage.java:155](), [services/src/main/java/org/jd/gui/view/component/ClassFilePage.java:104](), [services/src/main/java/org/jd/gui/view/component/JavaFilePage.java:47]()

### Line Number Display

Line numbers in JD-GUI have special significance, particularly for decompiled code where maintaining original line numbers is important for debugging.

```mermaid
flowchart TD
    subgraph "Line Number System"
        lineMap["lineNumberMap in CustomLineNumbersPage"]
        sourceNum["Original source line numbers"]
        displayNum["Displayed line numbers"]
        
        lineMap --> mapping["Maps between source and display"]
        sourceNum --> mapping
        mapping --> displayNum
        
        prefs["User preferences"]
        prefs --> realign["Realign line numbers option"]
        realign --> mapping
    end
```

- The `CustomLineNumbersPage` maintains a mapping between original source line numbers and displayed line numbers
- This mapping is used for navigation and display
- Misaligned line numbers can be highlighted to indicate discrepancies
- Line number preferences can be configured in the preferences dialog

Sources: [services/src/main/java/org/jd/gui/view/component/CustomLineNumbersPage.java:44-114](), [services/src/main/java/org/jd/gui/service/preferencespanel/ClassFileDecompilerPreferencesProvider.java:16-58]()

### Hyperlinks and Navigation

JD-GUI provides rich navigation capabilities through hyperlinks in the code. These hyperlinks connect declarations and references, allowing users to navigate between related code elements.

The primary mechanisms for hyperlinks include:

1. **Type declarations and references**: Links between class declarations and their references
2. **Method declarations and calls**: Links between method declarations and calls to those methods
3. **Field references**: Links to field declarations
4. **String constants**: Highlighting and searching for string constants

```mermaid
flowchart TD
    subgraph "Hyperlink System"
        decl["Declaration data"]
        ref["Reference data"]
        link["Hyperlink references"]
        
        decl --> link
        ref --> link
        link --> navigate["Navigate to code elements"]
    end
```

Sources: [services/src/main/java/org/jd/gui/view/component/ClassFilePage.java:261-332](), [services/src/main/java/org/jd/gui/view/component/JavaFilePage.java:236-697]()

### Search Capabilities

JD-GUI provides multiple search mechanisms in code views:

1. **Text search**: Standard text search within the current file
2. **Double-click highlighting**: Highlighting all occurrences of selected text
3. **URI-based search**: Search triggered by URIs with search parameters

Search functionality is primarily implemented in `AbstractTextPage` and leverages the RSyntaxTextArea's search capabilities.

Sources: [services/src/main/java/org/jd/gui/view/component/AbstractTextPage.java:257-311]()

## Preferences and Customization

JD-GUI provides several preference options for customizing code viewing:

### Decompiler Preferences

The `ClassFileDecompilerPreferencesProvider` offers options for decompiler behavior:

- **Escape Unicode characters**: Whether to display Unicode characters as escape sequences
- **Realign line numbers**: Whether to adjust line numbers for readability

Sources: [services/src/main/java/org/jd/gui/service/preferencespanel/ClassFileDecompilerPreferencesProvider.java:16-58]()

### Saver Preferences

The `ClassFileSaverPreferencesProvider` controls how decompiled code is saved:

- **Write original line numbers**: Whether to include line number comments
- **Write metadata**: Whether to include metadata about the class file

Sources: [services/src/main/java/org/jd/gui/service/preferencespanel/ClassFileSaverPreferencesProvider.java:16-57]()

### Display Preferences

The `AbstractTextPage` implements font size adjustment and other display preferences:

- **Font size**: Adjustable with Ctrl+Mouse Wheel
- **Theme**: Uses the Eclipse theme from RSyntaxTextArea

Sources: [services/src/main/java/org/jd/gui/view/component/AbstractTextPage.java:79-84](), [services/src/main/java/org/jd/gui/view/component/AbstractTextPage.java:97-132]()

## Integration with Container System

JD-GUI's code viewing components integrate with the container system to access file contents. Each page is associated with a `Container.Entry` that represents the source file.

```mermaid
flowchart TD
    subgraph "Integration with Container System"
        entry["Container.Entry"]
        page["ClassFilePage/JavaFilePage"]
        decompiler["ClassFileToJavaSourceDecompiler"]
        
        entry --> loaders["ContainerLoader"]
        loaders --> decompiler
        decompiler --> printer["ClassFilePrinter"]
        printer --> page
    end
```

- `ClassFilePage` uses `ContainerLoader` to load class file data from the entry
- `JavaFilePage` reads the text content directly from the entry's input stream
- Pages are created by factory providers like `ClassFileTreeNodeFactoryProvider`

Sources: [services/src/main/java/org/jd/gui/view/component/ClassFilePage.java:48-55](), [services/src/main/java/org/jd/gui/view/component/JavaFilePage.java:31-44](), [services/src/main/java/org/jd/gui/service/treenode/ClassFileTreeNodeFactoryProvider.java:61-62]()

## Error Handling

Code viewing components include error handling for various failure scenarios:

- Decompilation errors: Display "// INTERNAL ERROR //" in place of code
- Missing files: Graceful handling of missing references
- Exception handling: Assertions for debugging via `ExceptionUtil.printStackTrace()`

Sources: [services/src/main/java/org/jd/gui/view/component/ClassFilePage.java:90-93](), [services/src/main/java/org/jd/gui/service/sourcesaver/ClassFileSourceSaverProvider.java:136-144]()

---

# Page: Container and Navigation System

# Container and Navigation System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [api/src/main/java/org/jd/gui/api/feature/IndexesChangeListener.java](api/src/main/java/org/jd/gui/api/feature/IndexesChangeListener.java)
- [api/src/main/java/org/jd/gui/api/model/Indexes.java](api/src/main/java/org/jd/gui/api/model/Indexes.java)
- [api/src/main/java/org/jd/gui/spi/TreeNodeFactory.java](api/src/main/java/org/jd/gui/spi/TreeNodeFactory.java)
- [app/src/main/java/org/jd/gui/controller/OpenTypeController.java](app/src/main/java/org/jd/gui/controller/OpenTypeController.java)
- [app/src/main/java/org/jd/gui/controller/OpenTypeHierarchyController.java](app/src/main/java/org/jd/gui/controller/OpenTypeHierarchyController.java)
- [app/src/main/java/org/jd/gui/controller/SelectLocationController.java](app/src/main/java/org/jd/gui/controller/SelectLocationController.java)
- [app/src/main/java/org/jd/gui/model/container/DelegatingFilterContainer.java](app/src/main/java/org/jd/gui/model/container/DelegatingFilterContainer.java)
- [app/src/main/java/org/jd/gui/service/mainpanel/ContainerPanelFactoryProvider.java](app/src/main/java/org/jd/gui/service/mainpanel/ContainerPanelFactoryProvider.java)
- [services/src/main/java/org/jd/gui/model/container/GenericContainer.java](services/src/main/java/org/jd/gui/model/container/GenericContainer.java)
- [services/src/main/java/org/jd/gui/service/treenode/ClassesDirectoryTreeNodeFactoryProvider.java](services/src/main/java/org/jd/gui/service/treenode/ClassesDirectoryTreeNodeFactoryProvider.java)
- [services/src/main/java/org/jd/gui/service/treenode/DirectoryTreeNodeFactoryProvider.java](services/src/main/java/org/jd/gui/service/treenode/DirectoryTreeNodeFactoryProvider.java)
- [services/src/main/java/org/jd/gui/service/treenode/JavaModulePackageTreeNodeFactoryProvider.java](services/src/main/java/org/jd/gui/service/treenode/JavaModulePackageTreeNodeFactoryProvider.java)
- [services/src/main/java/org/jd/gui/service/treenode/MetainfDirectoryTreeNodeFactoryProvider.java](services/src/main/java/org/jd/gui/service/treenode/MetainfDirectoryTreeNodeFactoryProvider.java)
- [services/src/main/java/org/jd/gui/service/treenode/PackageTreeNodeFactoryProvider.java](services/src/main/java/org/jd/gui/service/treenode/PackageTreeNodeFactoryProvider.java)
- [services/src/main/java/org/jd/gui/service/treenode/SpiFileTreeNodeFactoryProvider.java](services/src/main/java/org/jd/gui/service/treenode/SpiFileTreeNodeFactoryProvider.java)
- [services/src/main/java/org/jd/gui/service/treenode/TextFileTreeNodeFactoryProvider.java](services/src/main/java/org/jd/gui/service/treenode/TextFileTreeNodeFactoryProvider.java)
- [services/src/main/java/org/jd/gui/service/treenode/WarPackageTreeNodeFactoryProvider.java](services/src/main/java/org/jd/gui/service/treenode/WarPackageTreeNodeFactoryProvider.java)

</details>



The Container and Navigation System in JD-GUI provides a unified abstraction for representing and navigating file hierarchies from various sources, such as JAR files, WAR files, directories, and other archive formats. This system enables the application to present a consistent tree-based navigation interface regardless of the underlying file structure.

For information about decompiling and displaying the actual source code within these containers, see [Decompilation System](#4.1).

## Core Container Architecture

The Container and Navigation System is built around two primary abstractions:

1. **Container** - Represents a collection of files and directories (e.g., a JAR file or a folder)
2. **Entry** - Represents a single file or directory within a container

```mermaid
classDiagram
    class "Container" {
        <<interface>>
        +getType() String
        +getRoot() Entry
    }
    
    class "Container.Entry" {
        <<interface>>
        +getContainer() Container
        +getParent() Entry
        +getUri() URI
        +getPath() String
        +isDirectory() boolean
        +length() long
        +getInputStream() InputStream
        +getChildren() Collection~Entry~
    }
    
    class "GenericContainer" {
        -API api
        -int rootNameCount
        -Entry root
        +getType() String
        +getRoot() Entry
    }
    
    class "GenericContainer.Entry" {
        -Entry parent
        -Path fsPath
        -String strPath
        -URI uri
        -Boolean isDirectory
        -Collection~Entry~ children
        +getContainer() Container
        +getPath() String
        +isDirectory() boolean
        +getChildren() Collection~Entry~
    }
    
    "Container" --> "Container.Entry" : contains
    "GenericContainer" ..|> "Container" : implements
    "GenericContainer.Entry" ..|> "Container.Entry" : implements
    "GenericContainer" --> "GenericContainer.Entry" : creates
```

Sources:
- [api/src/main/java/org/jd/gui/api/model/Indexes.java]()
- [services/src/main/java/org/jd/gui/model/container/GenericContainer.java:26-52]()

### Container Interface

The `Container` interface defines a minimal API for accessing file hierarchies:
- `getType()` - Returns the container type (e.g., "generic", "jar")
- `getRoot()` - Returns the root entry of the container

### Entry Interface

The `Container.Entry` interface represents a file or directory within a container:
- `getContainer()` - Returns the container that contains this entry
- `getParent()` - Returns the parent entry
- `getUri()` - Returns the URI of this entry
- `getPath()` - Returns the path of this entry within the container
- `isDirectory()` - Returns whether this entry is a directory
- `getChildren()` - Returns a collection of child entries if this entry is a directory

## GenericContainer Implementation

The `GenericContainer` class is the primary implementation of the `Container` interface. It serves as a foundation for handling file system-based containers.

```mermaid
flowchart TD
    subgraph "Container Creation Process"
        ContainerFactory["ContainerFactory"] --> CreateContainer["Create Container"]
        CreateContainer --> GenericContainer["GenericContainer"]
        GenericContainer --> RootEntry["Create Root Entry"]
        RootEntry --> Children["Load Children"]
    end
    
    subgraph "Entry Hierarchy"
        RootEntry --> DirectoryEntry["Directory Entry"]
        RootEntry --> FileEntry["File Entry"] 
        DirectoryEntry --> ChildDirectories["Child Directories"]
        DirectoryEntry --> ChildFiles["Child Files"]
        
        FileEntry --> NestedContainer["Possible Nested Container"]
        NestedContainer --> SubContainerFactory["Find Container Factory"]
        SubContainerFactory --> SubContainer["Create Sub-Container"]
    end
```

Sources:
- [services/src/main/java/org/jd/gui/model/container/GenericContainer.java:35-53]()
- [services/src/main/java/org/jd/gui/model/container/GenericContainer.java:133-194]()

Key features of the `GenericContainer` implementation:

1. **Path-based** - Uses the Java NIO `Path` API to access file systems
2. **Lazy Loading** - Children of entries are loaded only when requested
3. **Nested Containers** - Can create containers within containers (e.g., a JAR inside a WAR)
4. **URI-based Navigation** - Uses URIs to uniquely identify entries

Of particular importance is the `loadChildrenFromFileEntry()` method in `GenericContainer.Entry`, which allows for nested containers to be created when a container entry is itself an archive:

```
1. Create a temporary file
2. Copy the entry's content to the temporary file
3. Create a new FileSystem from the temporary file
4. Find a ContainerFactory for the root path of the new FileSystem
5. Create a new Container for the nested archive
6. Return the children of the nested container's root
```

Sources:
- [services/src/main/java/org/jd/gui/model/container/GenericContainer.java:164-194]()

## Tree Node System

The Container and Navigation System provides entries to the UI through a tree node system. Each type of entry (directory, package, class file, etc.) is represented by a specific type of tree node.

```mermaid
classDiagram
    class "TreeNodeFactory" {
        <<interface>>
        +getSelectors() String[]
        +getPathPattern() Pattern
        +make(API, Entry) TreeNode
    }
    
    class "DirectoryTreeNodeFactoryProvider" {
        +getSelectors() String[]
        +getPathPattern() Pattern
        +make(API, Entry) TreeNode
        +getIcon() ImageIcon
        +getOpenIcon() ImageIcon
    }
    
    class "PackageTreeNodeFactoryProvider" {
        +getSelectors() String[]
        +getPathPattern() Pattern
        +make(API, Entry) TreeNode
        +getIcon() ImageIcon
        +getOpenIcon() ImageIcon
    }
    
    class "TreeNode" {
        -Entry entry
        -boolean initialized
        +getEntry() Entry
        +getUri() URI
        +populateTreeNode(API) void
        +getChildren() Collection~Entry~
    }
    
    "DirectoryTreeNodeFactoryProvider" ..|> "TreeNodeFactory" : implements
    "PackageTreeNodeFactoryProvider" --|> "DirectoryTreeNodeFactoryProvider" : extends
    "DirectoryTreeNodeFactoryProvider" --> "TreeNode" : creates
```

Sources:
- [api/src/main/java/org/jd/gui/spi/TreeNodeFactory.java]()
- [services/src/main/java/org/jd/gui/service/treenode/DirectoryTreeNodeFactoryProvider.java]()
- [services/src/main/java/org/jd/gui/service/treenode/PackageTreeNodeFactoryProvider.java]()

### TreeNodeFactory Interface

The `TreeNodeFactory` interface is a Service Provider Interface (SPI) that creates tree nodes for entries in the navigation tree:

- `getSelectors()` - Returns an array of selectors that determine which entries this factory can handle
- `getPathPattern()` - Returns a pattern to match entry paths
- `make()` - Creates a tree node for an entry

### Specialized TreeNodeFactories

JD-GUI includes many specialized tree node factories for different types of entries:

| Factory Provider | Entry Types | Selector Pattern |
|------------------|-------------|------------------|
| DirectoryTreeNodeFactoryProvider | General directories | `*:dir:*` |
| PackageTreeNodeFactoryProvider | Java packages | `jar:dir:*` |
| WarPackageTreeNodeFactoryProvider | WEB-INF/classes directories | `war:dir:*` |
| JavaModulePackageTreeNodeFactoryProvider | JMOD classes directories | `jmod:dir:*` |
| ClassesDirectoryTreeNodeFactoryProvider | Special classes directories | `jar:dir:META-INF/versions/*`, `war:dir:WEB-INF/classes`, etc. |
| MetainfDirectoryTreeNodeFactoryProvider | META-INF directories | `jar:dir:META-INF`, `war:dir:WEB-INF`, etc. |
| TextFileTreeNodeFactoryProvider | Text files | `*:file:*.txt`, `*:file:*.md`, etc. |
| SpiFileTreeNodeFactoryProvider | Service provider files | `*:file:*` with path pattern `META-INF/services/*` |

Sources:
- [services/src/main/java/org/jd/gui/service/treenode/PackageTreeNodeFactoryProvider.java:26-27]()
- [services/src/main/java/org/jd/gui/service/treenode/WarPackageTreeNodeFactoryProvider.java:14-23]()
- [services/src/main/java/org/jd/gui/service/treenode/JavaModulePackageTreeNodeFactoryProvider.java:14-22]()
- [services/src/main/java/org/jd/gui/service/treenode/ClassesDirectoryTreeNodeFactoryProvider.java:15-29]()
- [services/src/main/java/org/jd/gui/service/treenode/MetainfDirectoryTreeNodeFactoryProvider.java:16-22]()
- [services/src/main/java/org/jd/gui/service/treenode/SpiFileTreeNodeFactoryProvider.java:13-24]()

### Node Selection Process

When creating the navigation tree, JD-GUI selects the appropriate factory for each entry through this process:

```mermaid
flowchart TD
    API["API.getTreeNodeFactory()"] --> EntryType["Determine Entry Type"]
    EntryType --> CheckSelectors["Check Factory Selectors"]
    CheckSelectors --> MatchPattern["Match Path Pattern"]
    MatchPattern --> CreateNode["Create Tree Node"]
    
    subgraph "Factory Selection"
        CheckSelectors --> Selector["Format: containerType:entryType:pathPattern"]
        Selector --> ContainerType["Container Type (jar, war, etc.)"]
        Selector --> EntryType2["Entry Type (dir, file)"]
        Selector --> PathPattern["Path Pattern (*, *.java, etc.)"]
    end
    
    CreateNode --> SortChildren["Sort Children"]
    CreateNode --> LazyInitialization["Add Dummy Node for Lazy Initialization"]
```

Sources:
- [app/src/main/java/org/jd/gui/service/mainpanel/ContainerPanelFactoryProvider.java:56-61]()
- [services/src/main/java/org/jd/gui/service/treenode/DirectoryTreeNodeFactoryProvider.java:77-100]()

## Container Navigation Flow

The navigation flow in JD-GUI involves several components working together:

```mermaid
sequenceDiagram
    participant User
    participant MainController
    participant FileLoader
    participant ContainerFactory
    participant Container
    participant TreeNodeFactory
    participant MainTabbedPanel
    
    User->>MainController: Open File/Directory
    MainController->>FileLoader: loadFile()
    FileLoader->>ContainerFactory: get(path)
    ContainerFactory->>Container: make(entry)
    Container->>Container: createEntries()
    MainController->>TreeNodeFactory: make(rootEntry)
    TreeNodeFactory->>MainController: return tree nodes
    MainController->>MainTabbedPanel: display tree
    
    User->>MainTabbedPanel: Select Node
    MainTabbedPanel->>Container: getEntry()
    Container->>MainTabbedPanel: return entry
    MainTabbedPanel->>MainController: displayEntry()
```

Sources:
- [app/src/main/java/org/jd/gui/service/mainpanel/ContainerPanelFactoryProvider.java:49-64]()
- [services/src/main/java/org/jd/gui/service/treenode/DirectoryTreeNodeFactoryProvider.java:77-100]()

### Path Aggregation for Directory Entries

One important optimization in the navigation system is the aggregation of directory paths. When a directory contains only a single child directory (which itself might be handled by the same node factory), the paths are aggregated to avoid deep, linear hierarchies.

For example, a package structure like `org/example/project/utils` is displayed as a single node rather than four nested nodes.

This behavior is implemented in the `make()` method of both `DirectoryTreeNodeFactoryProvider` and `PackageTreeNodeFactoryProvider`:

```
1. Get the entry's children
2. While there is only one child AND it's a directory AND it's handled by the same factory AND it's in the same container:
   - Move to the child entry
   - Get the new children
3. Create a node with the aggregated path
```

Sources:
- [services/src/main/java/org/jd/gui/service/treenode/DirectoryTreeNodeFactoryProvider.java:37-42]()
- [services/src/main/java/org/jd/gui/service/treenode/PackageTreeNodeFactoryProvider.java:44-49]()

## Integration with Search and Indexing

The Container and Navigation System integrates closely with JD-GUI's search and indexing capabilities.

```mermaid
flowchart TD
    subgraph "Container System"
        Container["Container"] --> Entries["Container Entries"]
    end
    
    subgraph "Indexing System"
        Indexer["Indexer"] --> Indexes["Indexes"]
        Indexes --> TypeDeclarations["Type Declarations"]
        Indexes --> MethodReferences["Method References"]
        Indexes --> FieldReferences["Field References"]
    end
    
    subgraph "Search Features"
        OpenType["Open Type Dialog"] --> TypeSearch["Search Type Declarations"]
        OpenTypeHierarchy["Type Hierarchy View"] --> SuperTypes["Find Super Types"]
        OpenTypeHierarchy --> SubTypes["Find Sub Types"]
    end
    
    Entries --> Indexer
    TypeDeclarations --> OpenType
    TypeDeclarations --> OpenTypeHierarchy
    
    OpenType --> SelectLocation["Select Location Dialog"]
    OpenTypeHierarchy --> SelectLocation
    SelectLocation --> Container
```

Sources:
- [app/src/main/java/org/jd/gui/controller/OpenTypeController.java]()
- [app/src/main/java/org/jd/gui/controller/OpenTypeHierarchyController.java]()
- [app/src/main/java/org/jd/gui/controller/SelectLocationController.java]()

### Search and Selection Flow

When searching for types or references, JD-GUI uses the indexes to find matching entries. When multiple matches are found, the `SelectLocationController` displays a dialog for users to choose which location to navigate to:

1. User initiates a search (Open Type, Find References, etc.)
2. System queries the indexes to find matching entries
3. If multiple matches are found, the SelectLocationController shows a selection dialog
4. When a location is selected, the system navigates to the corresponding entry

This process allows efficient navigation across large code bases with many JAR files and packages.

Sources:
- [app/src/main/java/org/jd/gui/controller/SelectLocationController.java:37-75]()
- [app/src/main/java/org/jd/gui/controller/OpenTypeController.java:256-267]()

## Specialized Container Types

JD-GUI supports various specialized container types, each with specific handling:

| Container Type | Factory | Characteristics |
|----------------|---------|-----------------|
| JAR | JarContainerFactoryProvider | Java Archive files |
| WAR | WarContainerFactoryProvider | Web Application Archive files |
| Generic | GenericContainerFactoryProvider | Regular directories |
| JMOD | JmodContainerFactoryProvider | Java Module files |

Each specialized container type has corresponding tree node factories for its specific entry types.

### Filtered Container Support

For advanced features like search results, JD-GUI provides a `DelegatingFilterContainer` that wraps a regular container but filters which entries are visible:

```
1. Create a DelegatingFilterContainer with a base container and a collection of visible entries
2. Maintain a set of valid entry URIs
3. When getChildren() is called, only return children whose URIs are in the valid set
4. Create a tree from only the valid entries
```

This allows JD-GUI to show a filtered view of a large codebase, focusing only on relevant entries.

Sources:
- [app/src/main/java/org/jd/gui/model/container/DelegatingFilterContainer.java:26-36]()
- [app/src/main/java/org/jd/gui/model/container/DelegatingFilterContainer.java:79-90]()

## Integration with Other JD-GUI Systems

The Container and Navigation System serves as a foundation for other JD-GUI subsystems:

1. **Decompilation System** - Provides class entries for decompilation
2. **Source Loading** - Enables finding source files in containers
3. **Indexing** - Supplies entries for the indexing system
4. **UI Panels** - Creates the hierarchical navigation UI

By providing a unified abstraction for different file formats and hierarchies, the Container and Navigation System enables JD-GUI to work consistently with diverse Java artifacts.

Sources:
- [app/src/main/java/org/jd/gui/service/mainpanel/ContainerPanelFactoryProvider.java]()
- [app/src/main/java/org/jd/gui/controller/OpenTypeHierarchyController.java]()

---

# Page: Archive File Handling

# Archive File Handling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [services/src/main/java/org/jd/gui/service/indexer/ZipFileIndexerProvider.java](services/src/main/java/org/jd/gui/service/indexer/ZipFileIndexerProvider.java)
- [services/src/main/java/org/jd/gui/service/sourcesaver/ZipFileSourceSaverProvider.java](services/src/main/java/org/jd/gui/service/sourcesaver/ZipFileSourceSaverProvider.java)
- [services/src/main/java/org/jd/gui/service/treenode/EarFileTreeNodeFactoryProvider.java](services/src/main/java/org/jd/gui/service/treenode/EarFileTreeNodeFactoryProvider.java)
- [services/src/main/java/org/jd/gui/service/treenode/JarFileTreeNodeFactoryProvider.java](services/src/main/java/org/jd/gui/service/treenode/JarFileTreeNodeFactoryProvider.java)
- [services/src/main/java/org/jd/gui/service/treenode/WarFileTreeNodeFactoryProvider.java](services/src/main/java/org/jd/gui/service/treenode/WarFileTreeNodeFactoryProvider.java)
- [services/src/main/java/org/jd/gui/service/treenode/ZipFileTreeNodeFactoryProvider.java](services/src/main/java/org/jd/gui/service/treenode/ZipFileTreeNodeFactoryProvider.java)
- [services/src/main/resources/META-INF/services/org.jd.gui.spi.ContainerFactory](services/src/main/resources/META-INF/services/org.jd.gui.spi.ContainerFactory)
- [services/src/main/resources/META-INF/services/org.jd.gui.spi.FileLoader](services/src/main/resources/META-INF/services/org.jd.gui.spi.FileLoader)
- [services/src/main/resources/META-INF/services/org.jd.gui.spi.TreeNodeFactory](services/src/main/resources/META-INF/services/org.jd.gui.spi.TreeNodeFactory)

</details>



## Overview

The Archive File Handling system in JD-GUI enables the application to open, browse, and decompile Java classes contained within archive files like JAR, WAR, EAR, and other ZIP-based formats. This page documents how JD-GUI processes these archives, the different formats supported, and the underlying mechanisms that enable navigation and source code extraction.

For information about how JD-GUI handles file navigation in general, see [Container and Navigation System](#6).

Sources: [services/src/main/resources/META-INF/services/org.jd.gui.spi.ContainerFactory]()

## Supported Archive Formats

JD-GUI provides specialized handling for multiple archive formats commonly used in Java development:

| Format | Description | File Extension |
|--------|-------------|----------------|
| JAR | Java Archive | .jar |
| WAR | Web Application Archive | .war |
| EAR | Enterprise Application Archive | .ear |
| AAR | Android Archive | .aar |
| KAR | Karaf Archive | .kar |
| JMOD | Java Module | .jmod |
| ZIP | Generic ZIP files | .zip |

Each format is processed with specific handlers optimized for its structure and contents.

Sources: [services/src/main/java/org/jd/gui/service/sourcesaver/ZipFileSourceSaverProvider.java:25](), [services/src/main/resources/META-INF/services/org.jd.gui.spi.ContainerFactory]()

## Archive Handling Architecture

JD-GUI implements a layered architecture for archive handling, using the SPI (Service Provider Interface) system to support different archive formats through specialized providers.

```mermaid
graph TD
    subgraph "Container Factories"
        ContainerFactory["ContainerFactory SPI"]
        ContainerFactory --> JarContainerFactory["JarContainerFactoryProvider"]
        ContainerFactory --> WarContainerFactory["WarContainerFactoryProvider"]
        ContainerFactory --> EarContainerFactory["EarContainerFactoryProvider"]
        ContainerFactory --> KarContainerFactory["KarContainerFactoryProvider"]
        ContainerFactory --> JavaModuleContainerFactory["JavaModuleContainerFactoryProvider"]
        ContainerFactory --> GenericContainerFactory["GenericContainerFactoryProvider"]
    end

    subgraph "File Loaders"
        FileLoader["FileLoader SPI"]
        FileLoader --> JarFileLoader["JarFileLoaderProvider"]
        FileLoader --> WarFileLoader["WarFileLoaderProvider"]
        FileLoader --> EarFileLoader["EarFileLoaderProvider"]
        FileLoader --> KarFileLoader["KarFileLoaderProvider"]
        FileLoader --> ZipFileLoader["ZipFileLoaderProvider"]
        FileLoader --> AarFileLoader["AarFileLoaderProvider"]
    end

    subgraph "Tree Node Factories"
        TreeNodeFactory["TreeNodeFactory SPI"]
        TreeNodeFactory --> JarTreeNode["JarFileTreeNodeFactoryProvider"]
        TreeNodeFactory --> WarTreeNode["WarFileTreeNodeFactoryProvider"]
        TreeNodeFactory --> EarTreeNode["EarFileTreeNodeFactoryProvider"]
        TreeNodeFactory --> ZipTreeNode["ZipFileTreeNodeFactoryProvider"]
    end

    User["User"] -->|"Opens archive"| FileLoader
    FileLoader -->|"Creates"| ContainerFactory
    ContainerFactory -->|"Creates"| Container["Container"]
    Container -->|"Displayed via"| TreeNodeFactory
```

Sources: [services/src/main/resources/META-INF/services/org.jd.gui.spi.ContainerFactory](), [services/src/main/resources/META-INF/services/org.jd.gui.spi.FileLoader](), [services/src/main/resources/META-INF/services/org.jd.gui.spi.TreeNodeFactory]()

## Container Abstraction

JD-GUI uses a Container abstraction to uniformly handle archive files. This design provides a consistent view of content regardless of the specific archive format.

```mermaid
classDiagram
    class Container {
        +getRoot() Container.Entry
        +getEntry(path) Container.Entry
        +close()
    }
    
    class Entry {
        +getContainer() Container
        +getPath() String
        +isDirectory() boolean
        +getChildren() Collection~Entry~
        +getInputStream() InputStream
        +getLength() long
        +getTime() long
    }
    
    class JarContainer {
        +getRoot() Container.Entry
        +getEntry(path) Container.Entry
        +close()
    }
    
    class WarContainer {
        +getRoot() Container.Entry
        +getEntry(path) Container.Entry
        +close()
    }
    
    class EarContainer {
        +getRoot() Container.Entry
        +getEntry(path) Container.Entry
        +close()
    }
    
    Container <|-- JarContainer
    Container <|-- WarContainer
    Container <|-- EarContainer
    Container *-- Entry : contains
    Entry o-- Container : references
```

The Container abstraction enables:
- Consistent navigation through archive contents
- Uniform access to entries regardless of container type
- Hierarchical representation of package structures
- Stream-based access to file contents

Sources: [services/src/main/java/org/jd/gui/service/sourcesaver/ZipFileSourceSaverProvider.java:11-12]()

## Tree Node Representation

JD-GUI represents archive files in the navigation tree using specialized TreeNode implementations for each archive type.

### Archive File Tree Nodes

Each archive format has a specialized TreeNode factory that:
1. Creates appropriate visual representation (icon, label)
2. Provides location information
3. Implements lazy loading of child nodes

```mermaid
graph TD
    subgraph "TreeNode Factory Hierarchy"
        ZipFileTreeNode["ZipFileTreeNodeFactoryProvider"]
        JarFileTreeNode["JarFileTreeNodeFactoryProvider"]
        WarFileTreeNode["WarFileTreeNodeFactoryProvider"]
        EarFileTreeNode["EarFileTreeNodeFactoryProvider"]
        
        ZipFileTreeNode <-- JarFileTreeNode
        ZipFileTreeNode <-- WarFileTreeNode
        ZipFileTreeNode <-- EarFileTreeNode
    end
    
    ZipFileTreeNode -->|"creates"| ZipNode["ZipTreeNode"]
    JarFileTreeNode -->|"creates"| JarNode["JarTreeNode"]
    WarFileTreeNode -->|"creates"| WarNode["WarTreeNode"]
    EarFileTreeNode -->|"creates"| EarNode["EarTreeNode"]
    
    ZipNode -->|"displays"| ZipIcon["ZIP icon"]
    JarNode -->|"displays"| JarIcon["JAR icon"]
    JarNode -->|"if has ejb-jar.xml"| EJBIcon["EJB Module icon"]
    WarNode -->|"displays"| WarIcon["WAR icon"]
    EarNode -->|"displays"| EarIcon["EAR icon"]
```

Sources: [services/src/main/java/org/jd/gui/service/treenode/ZipFileTreeNodeFactoryProvider.java](), [services/src/main/java/org/jd/gui/service/treenode/JarFileTreeNodeFactoryProvider.java](), [services/src/main/java/org/jd/gui/service/treenode/WarFileTreeNodeFactoryProvider.java](), [services/src/main/java/org/jd/gui/service/treenode/EarFileTreeNodeFactoryProvider.java]()

## Special Case: JAR File Detection

JD-GUI implements special detection for EJB JAR modules, showing specialized icons based on content detection:

```java
protected static boolean isAEjbModule(Container.Entry entry) {
    // Check for META-INF/ejb-jar.xml
    // ...
}
```

This allows visual differentiation between regular JAR files and EJB module JARs.

Sources: [services/src/main/java/org/jd/gui/service/treenode/JarFileTreeNodeFactoryProvider.java:41-66]()

## Archive Content Indexing

Archive files are indexed to enable search capabilities across their contents. The `ZipFileIndexerProvider` recursively processes archive entries:

```mermaid
flowchart TD
    subgraph "Archive Indexing Process"
        Start["Start indexing archive"] --> Iterate["Iterate through entries"]
        Iterate --> CheckDir{"Is entry a directory?"}
        CheckDir -->|"Yes"| RecurseDir["Recurse into directory"]
        RecurseDir --> Iterate
        CheckDir -->|"No"| FindIndexer["Find appropriate indexer for entry"]
        FindIndexer --> IndexEntry["Index entry contents"]
        IndexEntry --> Continue{"More entries?"}
        Continue -->|"Yes"| Iterate
        Continue -->|"No"| End["Indexing complete"]
    end
```

The indexing process:
1. Traverses archive file contents recursively
2. Applies appropriate indexers based on file type
3. Builds indexes for type declarations, method references, field references, and string references
4. Enables search capabilities across the archive contents

Sources: [services/src/main/java/org/jd/gui/service/indexer/ZipFileIndexerProvider.java]()

## Source Code Saving

The `ZipFileSourceSaverProvider` handles saving archive contents to a location specified by the user. This provider:

1. Supports multiple archive formats (.zip, .jar, .war, .ear, .aar, .jmod, .kar)
2. Can save either the original source file (if available) or recreate the archive with decompiled sources
3. Uses a temporary file and Java NIO FileSystem operations for efficient archive creation

```mermaid
sequenceDiagram
    participant User
    participant ZipFileSourceSaver as "ZipFileSourceSaverProvider"
    participant API
    participant TempFileSystem as "Temporary FileSystem"
    
    User->>ZipFileSourceSaver: Save source for archive
    ZipFileSourceSaver->>API: Try to load original source file
    
    alt Original source available
        API-->>ZipFileSourceSaver: Return original source file
        ZipFileSourceSaver->>ZipFileSourceSaver: Copy file to destination
    else Original source not available
        ZipFileSourceSaver->>TempFileSystem: Create temporary ZIP file
        loop For each entry
            ZipFileSourceSaver->>API: Save content
            API-->>TempFileSystem: Write decompiled/original content
        end
        ZipFileSourceSaver->>ZipFileSourceSaver: Move temporary file to destination
    end
    
    ZipFileSourceSaver-->>User: Archive saved
```

Sources: [services/src/main/java/org/jd/gui/service/sourcesaver/ZipFileSourceSaverProvider.java]()

## Archive Format Selection

JD-GUI determines which container factory to use for a given archive file through a prioritized service provider selection process. The ContainerFactory service configuration is ordered, with more specific implementations first:

```
# Order is important : 'GenericContainerFactoryProvider' must be the last
org.jd.gui.service.container.KarContainerFactoryProvider
org.jd.gui.service.container.JavaModuleContainerFactoryProvider
org.jd.gui.service.container.EarContainerFactoryProvider
org.jd.gui.service.container.WarContainerFactoryProvider
org.jd.gui.service.container.JarContainerFactoryProvider
org.jd.gui.service.container.GenericContainerFactoryProvider
```

This ordering ensures that:
1. Specialized formats are handled by their dedicated providers
2. The generic container provider acts as a fallback for unknown formats
3. More specific providers can override more general ones

Sources: [services/src/main/resources/META-INF/services/org.jd.gui.spi.ContainerFactory]()

---

# Page: Configuration and Preferences

# Configuration and Preferences

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [api/src/main/java/org/jd/gui/api/API.java](api/src/main/java/org/jd/gui/api/API.java)
- [api/src/main/java/org/jd/gui/spi/SourceLoader.java](api/src/main/java/org/jd/gui/spi/SourceLoader.java)
- [app/src/main/java/org/jd/gui/service/configuration/ConfigurationXmlPersisterProvider.java](app/src/main/java/org/jd/gui/service/configuration/ConfigurationXmlPersisterProvider.java)
- [app/src/main/java/org/jd/gui/service/sourceloader/SourceLoaderService.java](app/src/main/java/org/jd/gui/service/sourceloader/SourceLoaderService.java)
- [services/src/main/java/org/jd/gui/service/preferencespanel/ClassFileDecompilerPreferencesProvider.java](services/src/main/java/org/jd/gui/service/preferencespanel/ClassFileDecompilerPreferencesProvider.java)
- [services/src/main/java/org/jd/gui/service/preferencespanel/ClassFileSaverPreferencesProvider.java](services/src/main/java/org/jd/gui/service/preferencespanel/ClassFileSaverPreferencesProvider.java)
- [services/src/main/java/org/jd/gui/service/preferencespanel/MavenOrgSourceLoaderPreferencesProvider.java](services/src/main/java/org/jd/gui/service/preferencespanel/MavenOrgSourceLoaderPreferencesProvider.java)
- [services/src/main/java/org/jd/gui/service/sourceloader/MavenOrgSourceLoaderProvider.java](services/src/main/java/org/jd/gui/service/sourceloader/MavenOrgSourceLoaderProvider.java)
- [services/src/main/java/org/jd/gui/service/sourcesaver/ClassFileSourceSaverProvider.java](services/src/main/java/org/jd/gui/service/sourcesaver/ClassFileSourceSaverProvider.java)
- [services/src/main/java/org/jd/gui/view/component/ClassFilePage.java](services/src/main/java/org/jd/gui/view/component/ClassFilePage.java)
- [services/src/main/java/org/jd/gui/view/component/DynamicPage.java](services/src/main/java/org/jd/gui/view/component/DynamicPage.java)
- [services/src/main/java/org/jd/gui/view/component/TextPage.java](services/src/main/java/org/jd/gui/view/component/TextPage.java)

</details>



The Configuration and Preferences system in JD-GUI manages user settings that control the behavior of the application, including decompilation options, source code display, and external source loading. This document explains how JD-GUI stores, retrieves, and applies user preferences throughout the application.

## Overview of the Configuration System

JD-GUI uses a hierarchical configuration system that persists settings in an XML file. The configuration includes both application-level settings (like window position and recent files) and preference-level settings that control the behavior of different components.

```mermaid
flowchart TD
    subgraph "Configuration Management"
        Config["Configuration"]
        ConfigPersister["ConfigurationPersister"]
        ConfigXml["ConfigurationXmlPersisterProvider"]
        PreferencesMap["Map&lt;String, String&gt;"]
        
        Config -- "contains" --> PreferencesMap
        ConfigPersister -- "interface" --> ConfigXml
        ConfigXml -- "load/save" --> Config
    end
    
    subgraph "Preference Consumers"
        ClassFilePage["ClassFilePage"]
        SourceSaver["ClassFileSourceSaverProvider"]
        MavenLoader["MavenOrgSourceLoaderProvider"]
        DynamicPage["DynamicPage"]
        
        PreferencesMap -- "read by" --> ClassFilePage
        PreferencesMap -- "read by" --> SourceSaver
        PreferencesMap -- "read by" --> MavenLoader
        PreferencesMap -- "read by" --> DynamicPage
    end
    
    subgraph "Preference Change System"
        PrefChangeListener["PreferencesChangeListener"]
        
        ClassFilePage -- "implements" --> PrefChangeListener
        DynamicPage -- "implements" --> PrefChangeListener
        
        PrefChangeListener -- "calls" --> ClassFilePage
        PrefChangeListener -- "calls" --> DynamicPage
    end
    
    subgraph "Preference UI"
        PrefPanel["PreferencesPanel"]
        DecompilerPref["ClassFileDecompilerPreferencesProvider"]
        SaverPref["ClassFileSaverPreferencesProvider"]
        MavenPref["MavenOrgSourceLoaderPreferencesProvider"]
        
        PrefPanel -- "interface" --> DecompilerPref
        PrefPanel -- "interface" --> SaverPref
        PrefPanel -- "interface" --> MavenPref
        
        DecompilerPref -- "updates" --> PreferencesMap
        SaverPref -- "updates" --> PreferencesMap
        MavenPref -- "updates" --> PreferencesMap
    end
```

Sources: [app/src/main/java/org/jd/gui/service/configuration/ConfigurationXmlPersisterProvider.java:24-293](), [api/src/main/java/org/jd/gui/api/API.java:50-50](), [services/src/main/java/org/jd/gui/view/component/ClassFilePage.java:27-334]()

## Configuration File Management

JD-GUI stores configuration and preferences in an XML file. The location of this file varies by platform:

- On Linux: `$XDG_CONFIG_HOME/jd-gui.cfg` or `~/.config/jd-gui.cfg`
- On Windows: `%APPDATA%/jd-gui.cfg`
- Fallback: `jd-gui.cfg` in the current directory

The XML file stores:
- Window position and size
- Recent files and directories
- Look and feel settings
- User preferences (decompiler options, source loading preferences, etc.)

```mermaid
flowchart TD
    Start["Application Start"] --> ConfigFileCheck["Check Configuration File"]
    ConfigFileCheck -- "Exists" --> LoadConfig["Load Configuration"]
    ConfigFileCheck -- "Not Found" --> CreateDefault["Create Default Configuration"]
    
    subgraph "Configuration File Determination"
        SysProperty["Check System Property 'jd.cfg'"]
        PlatformCheck["Check Platform"]
        LinuxPath["Linux: $XDG_CONFIG_HOME or ~/.config"]
        WindowsPath["Windows: %APPDATA%"]
        DefaultPath["Default: jd-gui.cfg in current dir"]
        
        SysProperty -- "Defined" --> UseSpecified["Use Specified Path"]
        SysProperty -- "Not Defined" --> PlatformCheck
        PlatformCheck -- "Linux" --> LinuxPath
        PlatformCheck -- "Windows" --> WindowsPath
        PlatformCheck -- "Other" --> DefaultPath
    end
    
    LoadConfig -- "Parse XML" --> ConfigObj["Configuration Object"]
    CreateDefault --> ConfigObj
    
    ConfigObj -- "Provides" --> Preferences["Preferences Map"]
    
    Application["Application Components"] -- "Access via API" --> Preferences
    
    AppClose["Application Close"] --> SaveConfig["Save Configuration"]
    SaveConfig --> WriteXML["Write XML File"]
```

Sources: [app/src/main/java/org/jd/gui/service/configuration/ConfigurationXmlPersisterProvider.java:30-66](), [app/src/main/java/org/jd/gui/service/configuration/ConfigurationXmlPersisterProvider.java:68-185](), [app/src/main/java/org/jd/gui/service/configuration/ConfigurationXmlPersisterProvider.java:206-292]()

### XML Configuration Structure

The configuration file has the following structure:

```xml
<configuration>
    <gui>
        <mainWindow>
            <location x="100" y="100"/>
            <size w="800" h="600"/>
            <maximize>false</maximize>
        </mainWindow>
        <lookAndFeel>com.sun.java.swing.plaf.gtk.GTKLookAndFeel</lookAndFeel>
    </gui>
    <recentFilePaths>
        <filePath>/path/to/recent/file.jar</filePath>
        <!-- More recent files... -->
    </recentFilePaths>
    <recentDirectories>
        <loadPath>/path/to/load/directory</loadPath>
        <savePath>/path/to/save/directory</savePath>
    </recentDirectories>
    <preferences>
        <ClassFileDecompilerPreferences.escapeUnicodeCharacters>false</ClassFileDecompilerPreferences.escapeUnicodeCharacters>
        <ClassFileDecompilerPreferences.realignLineNumbers>true</ClassFileDecompilerPreferences.realignLineNumbers>
        <!-- More preferences... -->
    </preferences>
</configuration>
```

Sources: [app/src/main/java/org/jd/gui/service/configuration/ConfigurationXmlPersisterProvider.java:214-286]()

## Preference Categories

JD-GUI has several categories of preferences that control different aspects of the application:

### Decompiler Preferences

Controls how Java class files are decompiled:

| Preference Key | Description | Default |
|----------------|-------------|---------|
| `ClassFileDecompilerPreferences.escapeUnicodeCharacters` | Escape Unicode characters in decompiled source | `false` |
| `ClassFileDecompilerPreferences.realignLineNumbers` | Adjust line numbers to match original source | `false` |

Sources: [services/src/main/java/org/jd/gui/service/preferencespanel/ClassFileDecompilerPreferencesProvider.java:17-18](), [services/src/main/java/org/jd/gui/view/component/ClassFilePage.java:28-29]()

### Source Saver Preferences

Controls how decompiled source code is saved to disk:

| Preference Key | Description | Default |
|----------------|-------------|---------|
| `ClassFileSaverPreferences.writeLineNumbers` | Include original line numbers in saved source | `true` |
| `ClassFileSaverPreferences.writeMetadata` | Include metadata comments in saved source | `true` |

Sources: [services/src/main/java/org/jd/gui/service/preferencespanel/ClassFileSaverPreferencesProvider.java:17-18](), [services/src/main/java/org/jd/gui/service/sourcesaver/ClassFileSourceSaverProvider.java:26-30]()

### Maven Source Loader Preferences

Controls how JD-GUI fetches original source code from Maven repositories:

| Preference Key | Description | Default |
|----------------|-------------|---------|
| `MavenOrgSourceLoaderPreferencesProvider.activated` | Enable source loading from Maven.org | `true` |
| `MavenOrgSourceLoaderPreferencesProvider.filters` | Package name filters for source loading | See below |

Default filters: `+org +com.google +com.springsource +com.sun -com +java +javax +sun +sunw +spring +springframework +springmodules +tomcat +maven +edu`

Sources: [services/src/main/java/org/jd/gui/service/preferencespanel/MavenOrgSourceLoaderPreferencesProvider.java:22-27](), [services/src/main/java/org/jd/gui/service/sourceloader/MavenOrgSourceLoaderProvider.java:76-78]()

### Other Preferences

| Preference Key | Description | Default |
|----------------|-------------|---------|
| `JdGuiPreferences.errorBackgroundColor` | Error highlighting color | `0xFF6666` |
| `JdGuiPreferences.jdCoreVersion` | JD-Core version information | From manifest |

Sources: [app/src/main/java/org/jd/gui/service/configuration/ConfigurationXmlPersisterProvider.java:25-26](), [app/src/main/java/org/jd/gui/service/configuration/ConfigurationXmlPersisterProvider.java:178-182]()

## Preferences Access and Integration

Components in JD-GUI access preferences through the API interface using the `getPreferences()` method, which returns a `Map<String, String>`.

```mermaid
sequenceDiagram
    participant Component as "Application Component"
    participant API as "API Interface"
    participant Config as "Configuration"
    participant Persister as "ConfigurationXmlPersisterProvider"
    
    Component->>API: getPreferences()
    API->>Config: getPreferences()
    Config-->>API: Map<String, String>
    API-->>Component: Map<String, String>
    
    Component->>Component: Read preference with key
    
    Note over Component: Apply preference
    
    alt Preference Changes
        Component->>Component: User changes setting
        Component->>API: Save preference
        API->>Config: Update preference
        Config->>Persister: save(configuration)
        Persister->>Persister: Write XML file
    end
    
    alt Component implements PreferencesChangeListener
        API->>Component: preferencesChanged(preferences)
        Component->>Component: Apply updated preferences
    end
```

Sources: [api/src/main/java/org/jd/gui/api/API.java:50-50](), [services/src/main/java/org/jd/gui/view/component/ClassFilePage.java:48-54](), [services/src/main/java/org/jd/gui/view/component/ClassFilePage.java:216-226]()

### Preference Access Pattern

Components typically access preferences using a helper method that provides default values when a preference is not set:

```java
// Typical pattern for accessing preferences
protected static boolean getPreferenceValue(Map<String, String> preferences, String key, boolean defaultValue) {
    String v = preferences.get(key);
    return (v == null) ? defaultValue : Boolean.valueOf(v);
}
```

Sources: [services/src/main/java/org/jd/gui/view/component/ClassFilePage.java:98-101](), [services/src/main/java/org/jd/gui/service/sourcesaver/ClassFileSourceSaverProvider.java:147-150]()

## Preference Change Propagation

JD-GUI uses the `PreferencesChangeListener` interface to notify components when preferences change. Components that implement this interface receive updates when any preference is modified.

Key components that implement this interface:
- `ClassFilePage`: Redecompiles class files when preferences change
- `DynamicPage`: Delegates changes to its child pages

When preferences change, the application calls `preferencesChanged(Map<String, String>)` on all registered listeners.

```mermaid
flowchart TD
    subgraph "Preferences System"
        PrefPanel["Preferences Dialog"]
        PrefMap["Preferences Map"]
        EventSystem["Change Event System"]
        
        PrefPanel -- "Updates" --> PrefMap
        PrefPanel -- "Triggers" --> EventSystem
    end
    
    subgraph "Listener Components"
        ClassFilePage["ClassFilePage"]
        DynamicPage["DynamicPage"]
        OtherComponents["Other Components"]
        
        ClassFilePage -- "implements" --> PCL["PreferencesChangeListener"]
        DynamicPage -- "implements" --> PCL
        OtherComponents -- "implements" --> PCL
    end
    
    EventSystem -- "Notifies" --> PCL
    PCL -- "preferencesChanged()" --> ClassFilePage
    PCL -- "preferencesChanged()" --> DynamicPage
    PCL -- "preferencesChanged()" --> OtherComponents
    
    subgraph "Response Actions"
        ClassFilePage -- "Redecompile" --> DecompileAction["Decompile with new settings"]
        DynamicPage -- "Delegate" --> ChildPage["Forward to child page"]
        OtherComponents -- "Update" --> ComponentAction["Apply preference changes"]
    end
```

Sources: [services/src/main/java/org/jd/gui/view/component/ClassFilePage.java:216-226](), [services/src/main/java/org/jd/gui/view/component/DynamicPage.java:87-87]()

## Preference Panels UI

JD-GUI uses a preferences dialog that contains multiple preference panels, each implemented as a `PreferencesPanel`. These panels are grouped by functionality:

### Decompiler Preferences Panel

The `ClassFileDecompilerPreferencesProvider` creates a panel with options for:
- Escaping Unicode characters
- Realigning line numbers

Sources: [services/src/main/java/org/jd/gui/service/preferencespanel/ClassFileDecompilerPreferencesProvider.java:16-58]()

### Source Saver Preferences Panel

The `ClassFileSaverPreferencesProvider` creates a panel with options for:
- Writing line numbers
- Including metadata in saved source

Sources: [services/src/main/java/org/jd/gui/service/preferencespanel/ClassFileSaverPreferencesProvider.java:16-57]()

### Maven Source Loader Preferences Panel

The `MavenOrgSourceLoaderPreferencesProvider` creates a panel with options for:
- Enabling/disabling Maven source loading
- Configuring package filters for source loading

Sources: [services/src/main/java/org/jd/gui/service/preferencespanel/MavenOrgSourceLoaderPreferencesProvider.java:21-145]()

## Integration with Source Loading System

The preferences system integrates closely with the source loading system, particularly for controlling how JD-GUI attempts to find original source code for decompiled classes.

```mermaid
flowchart TD
    subgraph "User Interface"
        DynamicPage["DynamicPage"]
        ClassFilePage["ClassFilePage"]
    end
    
    subgraph "Preferences System"
        API["API"]
        Preferences["Preferences Map"]
        MavenPrefs["Maven Source Loader Preferences"]
        
        API -- "provides" --> Preferences
        Preferences -- "contains" --> MavenPrefs
    end
    
    subgraph "Source Loading System"
        SourceLoader["SourceLoader Interface"]
        MavenLoader["MavenOrgSourceLoaderProvider"]
        SourceLoaderService["SourceLoaderService"]
        
        SourceLoader -- "implemented by" --> MavenLoader
        SourceLoaderService -- "uses" --> MavenLoader
    end
    
    DynamicPage -- "creates" --> ClassFilePage
    DynamicPage -- "calls" --> API
    API -- "calls" --> SourceLoaderService
    
    SourceLoaderService -- "calls" --> MavenLoader
    MavenLoader -- "reads" --> MavenPrefs
    
    MavenLoader -- "downloads source" --> JavaSource["Original Java Source"]
    JavaSource -- "displayed in" --> DynamicPage
    
    subgraph "Loading Process"
        DisplayDecompiled["Display Decompiled Code"]
        TryLoadSource["Try Load Original Source"]
        CheckActivated["Check if Source Loading Activated"]
        CheckFilters["Apply Package Filters"]
        FetchSource["Fetch Source from Maven"]
        ReplaceCode["Replace Decompiled with Original"]
        
        DisplayDecompiled --> TryLoadSource
        TryLoadSource --> CheckActivated
        CheckActivated -- "Is Activated" --> CheckFilters
        CheckFilters -- "Package Matches Filter" --> FetchSource
        FetchSource -- "Source Found" --> ReplaceCode
    end
```

Sources: [services/src/main/java/org/jd/gui/service/sourceloader/MavenOrgSourceLoaderProvider.java:27-292](), [services/src/main/java/org/jd/gui/view/component/DynamicPage.java:37-113](), [app/src/main/java/org/jd/gui/service/sourceloader/SourceLoaderService.java:18-60]()

## Impact of Preferences on Decompilation

The preferences system significantly affects how Java class files are decompiled and displayed:

1. **Unicode Character Handling**: When `ClassFileDecompilerPreferences.escapeUnicodeCharacters` is enabled, Unicode characters in the decompiled source are escaped as `\uXXXX` sequences.

2. **Line Number Alignment**: When `ClassFileDecompilerPreferences.realignLineNumbers` is enabled, JD-GUI attempts to align the displayed line numbers with the original source code line numbers, making it easier to correlate with stack traces and debugging information.

3. **Source Saving Format**: When saving decompiled code, the preferences `ClassFileSaverPreferences.writeLineNumbers` and `ClassFileSaverPreferences.writeMetadata` control whether original line numbers and metadata (like file location and Java compiler version) are included in the saved file.

Sources: [services/src/main/java/org/jd/gui/view/component/ClassFilePage.java:67-73](), [services/src/main/java/org/jd/gui/view/component/ClassFilePage.java:119-134](), [services/src/main/java/org/jd/gui/service/sourcesaver/ClassFileSourceSaverProvider.java:72-78](), [services/src/main/java/org/jd/gui/service/sourcesaver/ClassFileSourceSaverProvider.java:99-129]()

## Summary

The Configuration and Preferences system of JD-GUI:

1. Stores settings in an XML configuration file with platform-specific locations
2. Provides a centralized API for components to access preferences
3. Offers specialized preference panels for different functionality areas:
   - Decompiler settings
   - Source saving options
   - Maven source loading configuration
4. Uses the `PreferencesChangeListener` interface to notify components of preference changes
5. Enables real-time application of changes to decompilation and display

The system is designed to be extensible, allowing additional preference categories to be added as needed while maintaining a consistent user experience for configuring application behavior.

---

# Page: Development Guidelines

# Development Guidelines

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [services/src/main/java/org/jd/gui/service/indexer/ZipFileIndexerProvider.java](services/src/main/java/org/jd/gui/service/indexer/ZipFileIndexerProvider.java)
- [services/src/main/java/org/jd/gui/service/sourcesaver/ZipFileSourceSaverProvider.java](services/src/main/java/org/jd/gui/service/sourcesaver/ZipFileSourceSaverProvider.java)
- [services/src/main/resources/META-INF/services/org.jd.gui.spi.ContainerFactory](services/src/main/resources/META-INF/services/org.jd.gui.spi.ContainerFactory)
- [services/src/main/resources/META-INF/services/org.jd.gui.spi.FileLoader](services/src/main/resources/META-INF/services/org.jd.gui.spi.FileLoader)
- [services/src/main/resources/META-INF/services/org.jd.gui.spi.TreeNodeFactory](services/src/main/resources/META-INF/services/org.jd.gui.spi.TreeNodeFactory)

</details>



## Purpose and Scope

This page provides guidelines and information for developers who want to contribute to or extend JD-GUI. It covers environment setup, extension mechanisms, and development best practices. The document focuses on the technical aspects of JD-GUI development, with special emphasis on its Service Provider Interface (SPI) architecture that enables extensibility.

For information about the overall architecture of JD-GUI, see [Architecture](#2). For details about the build system, see [Build System](#3).

## Setting Up Your Development Environment

### Requirements

- JDK 8 or later
- Git
- Gradle (wrapper included in repository)

### Getting Started

1. Clone the repository:
   ```
   git clone https://github.com/java-decompiler/jd-gui.git
   cd jd-gui
   ```

2. Build the project:
   ```
   ./gradlew build
   ```

3. Run JD-GUI:
   ```
   ./gradlew run
   ```

### IDE Configuration

JD-GUI supports development in major Java IDEs. The repository contains specific gitignore entries for IDE-specific files:

- IntelliJ IDEA: Import as a Gradle project
- Eclipse: Import as a Gradle project
- Both IDEs will create configuration files that are already in `.gitignore`

Sources: [.gitignore:11-16](), [.gitignore:18-22]()

## Project Structure

JD-GUI follows a modular architecture with three main modules:

```mermaid
graph TD
    subgraph "Project Structure"
        API["api module: SPI interfaces"]
        APP["app module: application core"]
        SERVICES["services module: SPI implementations"]
        
        API <-- depends on --- APP
        API <-- depends on --- SERVICES
    end
```

### Key Directories

- `api/` - Contains SPI interfaces that define extension points
- `app/` - Main application logic and UI components
- `services/` - Default implementations of the SPI interfaces
- `src-generated/` - Generated sources (excluded from version control)

Sources: [.gitignore:7-9]()

## Extending JD-GUI with Service Provider Interfaces (SPI)

JD-GUI uses Java's Service Provider Interface (SPI) mechanism extensively for extensibility. This allows you to extend functionality without modifying the core codebase.

```mermaid
graph TB
    subgraph "JD-GUI Extension System"
        API["API Core"] -- "defines" --> SPIs["Service Provider Interfaces"]
        SPIs -- "implemented by" --> Providers["Service Providers"]
        Providers -- "registered in" --> META["META-INF/services files"]
        META -- "loaded via" --> ServiceLoader["Java ServiceLoader"]
    end
```

### Available Extension Points

JD-GUI offers multiple extension points through its SPI system:

| SPI Interface | Purpose | Examples |
|---------------|---------|----------|
| `ContainerFactory` | Creates container objects for different archive types | JarContainerFactoryProvider, WarContainerFactoryProvider |
| `FileLoader` | Loads specific file types | ClassFileLoaderProvider, JarFileLoaderProvider |
| `TreeNodeFactory` | Creates tree nodes for navigation panel | ClassFileTreeNodeFactoryProvider, PackageTreeNodeFactoryProvider |
| `Indexer` | Indexes file contents for search | JavaFileIndexerProvider, ZipFileIndexerProvider |
| `SourceSaver` | Saves decompiled source code | ClassFileSourceSaverProvider, ZipFileSourceSaverProvider |
| `TypeFactory` | Creates type representations | ClassFileTypeFactoryProvider |

Sources: [services/src/main/resources/META-INF/services/org.jd.gui.spi.TreeNodeFactory:1-34](), [services/src/main/resources/META-INF/services/org.jd.gui.spi.ContainerFactory:1-7](), [services/src/main/resources/META-INF/services/org.jd.gui.spi.FileLoader:1-10]()

## Implementing a Custom Service Provider

To extend JD-GUI with custom functionality, you need to implement the appropriate SPI interface and register your implementation.

### Step 1: Implement the SPI Interface

For example, to support a new archive format, implement the `ContainerFactory` interface:

```java
public class MyCustomContainerFactoryProvider implements ContainerFactory {
    @Override 
    public String[] getSelectors() { 
        return new String[] {"*:file:*.myformat"}; 
    }
    
    @Override
    public Container build(API api, Container.Entry entry) {
        // Implementation here
    }
}
```

### Step 2: Register Your Implementation

Create or edit a file in `META-INF/services/` with the fully qualified name of the SPI interface:

```
META-INF/services/org.jd.gui.spi.ContainerFactory
```

Add your implementation class name to this file:

```
com.example.MyCustomContainerFactoryProvider
```

### Key Concepts for Provider Implementation

1. **Selectors**: Each provider defines selectors that determine when it should be used
2. **Priority**: Order in the service file matters (providers listed first have higher priority)
3. **API Access**: Implementations receive access to the JD-GUI API for core functionality

Sources: [services/src/main/resources/META-INF/services/org.jd.gui.spi.ContainerFactory:1-7](), [services/src/main/java/org/jd/gui/service/sourcesaver/ZipFileSourceSaverProvider.java:25](), [services/src/main/java/org/jd/gui/service/indexer/ZipFileIndexerProvider.java:17]()

## Provider Patterns and Best Practices

```mermaid
flowchart TD
    subgraph "Provider Implementation Pattern"
        START["Create Provider Class"] --> IMPL["Implement SPI Interface"]
        IMPL --> SELECTOR["Define Selectors"]
        SELECTOR --> REGISTER["Register in META-INF/services"]
        REGISTER --> TEST["Test with JD-GUI"]
    end
```

### Common Provider Patterns

1. **Selector Definition**: Use clear and specific selectors to ensure your provider is used only for appropriate files

   ```java
   @Override 
   public String[] getSelectors() { 
       return appendSelectors("*:file:*.myformat"); 
   }
   ```

2. **Inheritance**: Consider extending existing providers for similar file types

   ```java
   public class MyCustomSaverProvider extends ZipFileSourceSaverProvider {
       @Override 
       public String[] getSelectors() { 
           return new String[] {"*:file:*.myformat"}; 
       }
   }
   ```

3. **Exception Handling**: Use `ExceptionUtil.printStackTrace()` for debugging exceptions

Sources: [services/src/main/java/org/jd/gui/service/sourcesaver/ZipFileSourceSaverProvider.java:23-67](), [services/src/main/java/org/jd/gui/service/indexer/ZipFileIndexerProvider.java:15-33]()

## Detailed Provider Examples

### Container Factory Provider

Container factories create `Container` objects that represent file archives or directories.

```mermaid
graph LR
    subgraph "Container Factory System"
        API["API"] -- "selects" --> FACTORY["ContainerFactory"]
        FACTORY -- "creates" --> CONTAINER["Container"]
        CONTAINER -- "contains" --> ENTRIES["Container.Entry objects"]
    end
```

Key considerations:
- Order in META-INF/services is important (generic providers should be last)
- Each provider should handle specific file types

Sources: [services/src/main/resources/META-INF/services/org.jd.gui.spi.ContainerFactory:1-7]()

### Source Saver Provider

Source saver providers enable saving decompiled source code to disk.

```mermaid
graph TD
    subgraph "Source Saving Process"
        API["API"] -- "calls" --> SAVER["SourceSaver"]
        SAVER -- "uses" --> PROVIDER["SourceSaverProvider"]
        PROVIDER -- "saves" --> FILES["Source Files"]
    end
```

Sources: [services/src/main/java/org/jd/gui/service/sourcesaver/ZipFileSourceSaverProvider.java:23-67]()

### Indexer Provider

Indexer providers create search indexes for different file types.

```mermaid
graph TD
    subgraph "Indexing System"
        API["API"] -- "calls" --> INDEXER["Indexer"]
        INDEXER -- "creates" --> INDEXES["Indexes"]
        ENTRY["Container.Entry"] -- "is processed by" --> INDEXER
    end
```

Sources: [services/src/main/java/org/jd/gui/service/indexer/ZipFileIndexerProvider.java:15-33]()

## Adding Support for New File Types

One of the most common extension tasks is adding support for a new file type. This typically requires implementing several providers:

1. **FileLoader Provider**: For opening the file
2. **TreeNodeFactory Provider**: For displaying the file in the tree
3. **ContainerFactory Provider** (for archive formats): For accessing the file's contents
4. **Indexer Provider**: For enabling search
5. **SourceSaver Provider**: For saving decompiled source

```mermaid
graph TD
    subgraph "New File Type Support"
        FILE["MyFormat File"] -- "opened by" --> LOADER["MyFormatFileLoaderProvider"]
        FILE -- "displayed as" --> TREENODE["MyFormatTreeNodeFactoryProvider"]
        FILE -- "contents accessed via" --> CONTAINER["MyFormatContainerFactoryProvider"]
        FILE -- "indexed by" --> INDEXER["MyFormatIndexerProvider"]
        FILE -- "saved by" --> SAVER["MyFormatSourceSaverProvider"]
    end
```

Sources: [services/src/main/resources/META-INF/services/org.jd.gui.spi.TreeNodeFactory:1-34](), [services/src/main/resources/META-INF/services/org.jd.gui.spi.FileLoader:1-10]()

## Build and Deployment Considerations

When developing for JD-GUI, keep in mind how the application is built and deployed:

### SPI Configuration Merging

During the build process, all `META-INF/services` files from dependencies are merged. This means your extension's service provider files must be correctly structured to be recognized.

### ProGuard Minification

JD-GUI uses ProGuard for minification. Ensure your extensions properly preserve necessary classes and methods if they will be distributed with JD-GUI.

### Cross-Platform Compatibility

JD-GUI supports Windows, macOS, and Linux. Test your extensions on multiple platforms if possible.

## Contribution Guidelines

When contributing to JD-GUI:

1. **Follow License Requirements**: JD-GUI is distributed under GPLv3
2. **Document Your Changes**: Include comments and documentation
3. **Write Tests**: Ensure your code functions correctly
4. **Follow Existing Patterns**: Maintain consistency with the existing code

### Pull Request Process

1. Fork the repository
2. Create a feature branch
3. Implement your changes
4. Test thoroughly
5. Submit a pull request with a clear description

## Troubleshooting Common Issues

- **Provider Not Called**: Check your selectors and the order in META-INF/services
- **Build Failures**: Ensure dependencies are correctly declared
- **Runtime Errors**: Check for proper exception handling

## Conclusion

JD-GUI's SPI architecture makes it highly extensible. By implementing the appropriate interfaces and registering your providers, you can add support for new file types, customize existing functionality, or integrate with other tools.

For architectural details, see [Service Provider Interface System](#2.2).