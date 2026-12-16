<!-- source: DeepWiki mcp.deepwiki.com · repo google/binnavi · page 8 API Documentation · fetched 2026-11-16 -->

# API Documentation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/main/java/com/google/security/zynamics/binnavi/API/disassembly/Database.java](src/main/java/com/google/security/zynamics/binnavi/API/disassembly/Database.java)

</details>



This page documents the BinNavi API, which provides programmatic access to BinNavi's features and database system. The API allows developers to interact with and extend BinNavi's functionality through custom scripts, plugins, and integration with other tools.

## API Overview

The BinNavi API provides a high-level interface to interact with the core components of the system, including databases, projects, modules, and debuggers. It abstracts away many of the internal details, making it easier to develop extensions and integrations.

```mermaid
graph TD
    subgraph "BinNavi API"
        API["API Layer"] --> Disassembly["Disassembly API"]
        API --> Debug["Debug API"]
        API --> REIL["REIL API"]
        
        Disassembly --> Database["Database"]
        Disassembly --> Project["Project"]
        Disassembly --> Module["Module"]
        Disassembly --> Function["Function"]
        Disassembly --> Instruction["Instruction"]
        Disassembly --> Tags["Tag Management"]
        
        Debug --> DebuggerTemplate["Debugger Templates"]
        Debug --> DebuggerProvider["Debugger Providers"]
        
        REIL --> REILInstr["REIL Instructions"]
        REIL --> REILTranslation["Architecture Translators"]
    end
    
    subgraph "External Systems"
        Database <--> PostgreSQL["PostgreSQL Database"]
        Debug <--> Debugger["Debug Client"]
    end
```

**API Layer Organization**

Sources: [src/main/java/com/google/security/zynamics/binnavi/API/disassembly/Database.java:15-48]()

## Database API

The Database API is the foundation of most BinNavi API operations. It provides interfaces to connect to, load data from, and manipulate BinNavi databases.

### Database Lifecycle

```mermaid
stateDiagram-v2
    [*] --> Created: Instantiation
    Created --> Connected: connect()
    Connected --> Loaded: load()
    Loaded --> Closed: close()
    Closed --> [*]
    
    Connected --> Closed: close()
    
    note right of Created: "Database object created but not connected"
    note right of Connected: "Connection established to database"
    note right of Loaded: "Data loaded from database"
    note right of Closed: "Database connection closed"
```

**Database Lifecycle States**

Sources: [src/main/java/com/google/security/zynamics/binnavi/API/disassembly/Database.java:185-214](), [src/main/java/com/google/security/zynamics/binnavi/API/disassembly/Database.java:532-551](), [src/main/java/com/google/security/zynamics/binnavi/API/disassembly/Database.java:176-182]()

### Database Class Structure

The `Database` class is the main entry point for interacting with BinNavi databases. It provides methods for managing connections, projects, modules, and executing queries.

```mermaid
classDiagram
    class Database {
        -IDatabase m_database
        -List~Module~ m_modules
        -List~Project~ m_projects
        -TagManager m_viewTagManager
        -TagManager m_nodeTagManager
        -DebuggerTemplateManager m_debuggerTemplateManager
        -ListenerProvider~IDatabaseListener~ m_listeners
        +connect()
        +load()
        +close()
        +createProject(String name)
        +getModules()
        +getProjects()
        +getNodeTagManager()
        +getViewTagManager()
        +executeQuery(String query)
        +addListener(IDatabaseListener listener)
        +removeListener(IDatabaseListener listener)
    }
    
    class IDatabaseListener {
        <<interface>>
        +addedModule(Database database, Module module)
        +addedProject(Database database, Project project)
        +deletedModule(Database database, Module module)
        +deletedProject(Database database, Project project)
        +loadedDatabase(Database database)
        +openedDatabase(Database database)
        +closedDatabase(Database database)
        +closingDatabase(Database database)
    }
    
    Database --> IDatabaseListener
```

**Key Database API Classes**

Sources: [src/main/java/com/google/security/zynamics/binnavi/API/disassembly/Database.java:48-108](), [src/main/java/com/google/security/zynamics/binnavi/API/disassembly/Database.java:162-182](), [src/main/java/com/google/security/zynamics/binnavi/API/disassembly/Database.java:696-932]()

### Database Connection and Management

The Database API provides methods for connecting to, loading data from, and managing BinNavi databases:

| Method | Description |
|--------|-------------|
| `connect()` | Establishes a connection to the database |
| `load()` | Loads data from the database (projects, modules, etc.) |
| `close()` | Closes the connection to the database |
| `refresh()` | Refreshes the list of modules from the database |
| `executeQuery(String query)` | Executes a raw SQL query on the database |
| `getDescription()` | Gets the description of the database |
| `setDescription(String)` | Sets the description of the database |

Sources: [src/main/java/com/google/security/zynamics/binnavi/API/disassembly/Database.java:185-214](), [src/main/java/com/google/security/zynamics/binnavi/API/disassembly/Database.java:532-551](), [src/main/java/com/google/security/zynamics/binnavi/API/disassembly/Database.java:176-182](), [src/main/java/com/google/security/zynamics/binnavi/API/disassembly/Database.java:286-318]()

## Project API

Projects in BinNavi contain related modules and views. The Project API allows management of projects within a database.

### Project Management

Key Project API operations:

| Method | Description |
|--------|-------------|
| `createProject(String name)` | Creates a new project in the database |
| `getProjects()` | Gets a list of all projects in the database |
| `deleteProject(Project project)` | Deletes a project from the database |

```mermaid
graph TD
    subgraph "Project Management"
        Database["Database"] -- "createProject()" --> Project1["Project A"]
        Database -- "createProject()" --> Project2["Project B"]
        Database -- "getProjects()" --> ProjectList["List of Projects"]
        Database -- "deleteProject()" --> Project2
    end
```

**Project API Operations**

Sources: [src/main/java/com/google/security/zynamics/binnavi/API/disassembly/Database.java:215-237](), [src/main/java/com/google/security/zynamics/binnavi/API/disassembly/Database.java:419-437](), [src/main/java/com/google/security/zynamics/binnavi/API/disassembly/Database.java:257-273]()

## Module API

Modules represent disassembled binaries in BinNavi. The Module API provides access to modules and their contents.

### Module Management

Key Module API operations:

| Method | Description |
|--------|-------------|
| `getModules()` | Gets a list of all modules in the database |
| `deleteModule(Module module)` | Deletes a module from the database |
| `importIDB(String idbfile)` | Imports an IDB file into the database as a module |

```mermaid
graph TD
    subgraph "Module Management"
        Database["Database"] -- "getModules()" --> ModuleList["List of Modules"]
        Database -- "deleteModule()" --> Module["Module X"]
        Database -- "importIDB()" --> NewModule["New Module from IDB"]
    end
```

**Module API Operations**

Sources: [src/main/java/com/google/security/zynamics/binnavi/API/disassembly/Database.java:365-383](), [src/main/java/com/google/security/zynamics/binnavi/API/disassembly/Database.java:238-256](), [src/main/java/com/google/security/zynamics/binnavi/API/disassembly/Database.java:473-488]()

## Tag Management

BinNavi uses tags to organize and categorize various elements. The API provides access to tag managers for nodes and views.

### Tag Managers

```mermaid
graph TD
    Database["Database"] -- "getNodeTagManager()" --> NodeTagManager["Node Tag Manager"]
    Database -- "getViewTagManager()" --> ViewTagManager["View Tag Manager"]
    
    NodeTagManager --> NodeTags["Node Tags"]
    ViewTagManager --> ViewTags["View Tags"]
    
    Module["Module"] --> NodeTagManager
    Project["Project"] --> ViewTagManager
```

**Tag Management Structure**

Sources: [src/main/java/com/google/security/zynamics/binnavi/API/disassembly/Database.java:394-407](), [src/main/java/com/google/security/zynamics/binnavi/API/disassembly/Database.java:459-471]()

## Debugger Template Management

The API provides access to debugger templates, which define configurations for debugging sessions.

```mermaid
graph TD
    Database["Database"] -- "getDebuggerTemplateManager()" --> DebuggerTemplateManager["Debugger Template Manager"]
    DebuggerTemplateManager -- "manages" --> DebuggerTemplates["Debugger Templates"]
    DebuggerTemplates -- "used by" --> Debugging["Debugging System"]
```

**Debugger Template Management**

Sources: [src/main/java/com/google/security/zynamics/binnavi/API/disassembly/Database.java:320-333]()

## Event Handling

The BinNavi API uses a listener-based event model for notifications about changes in the database.

### Database Listeners

```mermaid
sequenceDiagram
    participant App as "Application"
    participant DB as "Database"
    participant Listener as "DatabaseListener"
    
    App->>DB: addListener(listener)
    App->>DB: createProject("New Project")
    DB->>Listener: addedProject(database, project)
    App->>DB: deleteModule(module)
    DB->>Listener: deletedModule(database, module)
    App->>DB: load()
    DB->>Listener: loadedDatabase(database)
```

**Database Event Notifications**

Sources: [src/main/java/com/google/security/zynamics/binnavi/API/disassembly/Database.java:162-174](), [src/main/java/com/google/security/zynamics/binnavi/API/disassembly/Database.java:568-579](), [src/main/java/com/google/security/zynamics/binnavi/API/disassembly/Database.java:696-932]()

## Error Handling

The BinNavi API uses exceptions for error handling. Common exceptions include:

| Exception | Description |
|-----------|-------------|
| `CouldntLoadDriverException` | Thrown when the database driver could not be loaded |
| `CouldntConnectException` | Thrown when a connection to the database could not be established |
| `InvalidDatabaseException` | Thrown when the database is in an inconsistent state |
| `CouldntInitializeDatabaseException` | Thrown when the database could not be initialized |
| `InvalidDatabaseFormatException` | Thrown when the database format is invalid |
| `CouldntLoadDataException` | Thrown when data could not be loaded from the database |
| `InvalidDatabaseVersionException` | Thrown when the database version is incompatible |
| `CouldntSaveDataException` | Thrown when data could not be saved to the database |
| `CouldntDeleteException` | Thrown when an object could not be deleted |
| `ImportFailedException` | Thrown when an import operation failed |

Sources: [src/main/java/com/google/security/zynamics/binnavi/API/disassembly/Database.java:185-214](), [src/main/java/com/google/security/zynamics/binnavi/API/disassembly/Database.java:532-551](), [src/main/java/com/google/security/zynamics/binnavi/API/disassembly/Database.java:215-237](), [src/main/java/com/google/security/zynamics/binnavi/API/disassembly/Database.java:238-256](), [src/main/java/com/google/security/zynamics/binnavi/API/disassembly/Database.java:257-273](), [src/main/java/com/google/security/zynamics/binnavi/API/disassembly/Database.java:473-488]()

## API Usage Example

Below is a typical workflow for using the BinNavi API:

```mermaid
sequenceDiagram
    participant App as "Application"
    participant DB as "Database"
    participant Project as "Project"
    participant Module as "Module"
    
    App->>DB: Database db = new Database(internalDB)
    App->>DB: db.connect()
    App->>DB: db.load()
    App->>DB: List<Project> projects = db.getProjects()
    App->>DB: Project newProject = db.createProject("My Project")
    App->>Project: newProject.addModule(module)
    App->>Module: module.load()
    App->>DB: db.close()
```

**Typical API Usage Flow**

Sources: [src/main/java/com/google/security/zynamics/binnavi/API/disassembly/Database.java:98-108](), [src/main/java/com/google/security/zynamics/binnavi/API/disassembly/Database.java:185-214](), [src/main/java/com/google/security/zynamics/binnavi/API/disassembly/Database.java:532-551](), [src/main/java/com/google/security/zynamics/binnavi/API/disassembly/Database.java:215-237](), [src/main/java/com/google/security/zynamics/binnavi/API/disassembly/Database.java:176-182]()

## API Package Structure

```mermaid
graph TD
    API["com.google.security.zynamics.binnavi.API"] --> Disassembly["disassembly"]
    API --> Debug["debug"]
    API --> REIL["reil"]
    API --> GUI["gui"]
    
    Disassembly --> DbClasses["Database, Project, Module, etc."]
    Debug --> DebugClasses["Debugger, Process, etc."]
    REIL --> REILClasses["ReilInstruction, ReilOperand, etc."]
    GUI --> GUIClasses["GraphWindow, NodeMover, etc."]
```

**API Package Organization**

Sources: [src/main/java/com/google/security/zynamics/binnavi/API/disassembly/Database.java:15-16]()