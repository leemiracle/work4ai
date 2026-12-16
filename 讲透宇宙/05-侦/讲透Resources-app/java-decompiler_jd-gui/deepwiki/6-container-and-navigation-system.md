<!-- source: DeepWiki mcp.deepwiki.com · repo java-decompiler/jd-gui · page 6 Container and Navigation System · fetched 2026-11-16 -->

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

