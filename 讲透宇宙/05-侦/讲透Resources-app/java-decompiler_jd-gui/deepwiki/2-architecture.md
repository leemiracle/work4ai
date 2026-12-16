<!-- source: DeepWiki mcp.deepwiki.com · repo java-decompiler/jd-gui · page 2 Architecture · fetched 2026-11-16 -->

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

