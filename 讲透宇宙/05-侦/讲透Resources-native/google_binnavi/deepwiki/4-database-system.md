<!-- source: DeepWiki mcp.deepwiki.com · repo google/binnavi · page 4 Database System · fetched 2026-11-16 -->

# Database System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/main/java/com/google/security/zynamics/binnavi/Database/DatabaseVersion.java](src/main/java/com/google/security/zynamics/binnavi/Database/DatabaseVersion.java)
- [src/main/java/com/google/security/zynamics/binnavi/Database/PostgreSQL/Functions/PostgreSQLCommentFunctions.java](src/main/java/com/google/security/zynamics/binnavi/Database/PostgreSQL/Functions/PostgreSQLCommentFunctions.java)
- [src/main/java/com/google/security/zynamics/binnavi/Database/PostgreSQL/Functions/PostgreSQLDatabaseFunctions.java](src/main/java/com/google/security/zynamics/binnavi/Database/PostgreSQL/Functions/PostgreSQLDatabaseFunctions.java)
- [src/main/java/com/google/security/zynamics/binnavi/Database/PostgreSQL/Functions/PostgreSQLSectionFunctions.java](src/main/java/com/google/security/zynamics/binnavi/Database/PostgreSQL/Functions/PostgreSQLSectionFunctions.java)
- [src/main/java/com/google/security/zynamics/binnavi/Database/PostgreSQL/PostgreSQLDataImporter.java](src/main/java/com/google/security/zynamics/binnavi/Database/PostgreSQL/PostgreSQLDataImporter.java)
- [src/main/java/com/google/security/zynamics/binnavi/Gui/MainWindow/Implementations/CWindowFunctions.java](src/main/java/com/google/security/zynamics/binnavi/Gui/MainWindow/Implementations/CWindowFunctions.java)
- [src/main/java/com/google/security/zynamics/binnavi/data/postgresql_tables.sql](src/main/java/com/google/security/zynamics/binnavi/data/postgresql_tables.sql)
- [src/test/java/com/google/security/zynamics/binnavi/testdata/database_schema.sql](src/test/java/com/google/security/zynamics/binnavi/testdata/database_schema.sql)

</details>



The Database System is a core component of BinNavi that manages the storage, retrieval, and manipulation of binary analysis data. It provides an abstraction layer for interacting with the underlying PostgreSQL database, handling all data persistence needs for the application including modules, projects, functions, and analysis results.

For information about importing and exporting data between BinNavi and other tools like IDA Pro, see [Data Import/Export](#4.2).

## Overview

BinNavi's Database System consists of a provider API, database functions, and a data model. It uses PostgreSQL as its database management system and provides a comprehensive interface for storing and retrieving disassembled code, analysis data, and user-created annotations.

```mermaid
graph TD
    subgraph "Database System Overview"
        SQLAPI["SQL Provider API"]
        PostgreSQLProvider["PostgreSQL Provider"]
        DataModel["Data Model"]
        DatabaseFunctions["Database Functions"]
    end
    
    SQLAPI --> PostgreSQLProvider
    PostgreSQLProvider --> DatabaseFunctions
    DatabaseFunctions --> DataModel
    
    subgraph "PostgreSQL Functions"
        ModuleFunctions["Module Functions"]
        ProjectFunctions["Project Functions"]
        SectionFunctions["Section Functions"]
        CommentFunctions["Comment Functions"]
        DataImporter["Data Importer"]
    end
    
    DatabaseFunctions --> ModuleFunctions
    DatabaseFunctions --> ProjectFunctions
    DatabaseFunctions --> SectionFunctions
    DatabaseFunctions --> CommentFunctions
    DatabaseFunctions --> DataImporter
    
    PostgreSQL[(PostgreSQL Database)]
    PostgreSQLProvider <--> PostgreSQL
```

Sources:
- [src/main/java/com/google/security/zynamics/binnavi/Database/PostgreSQL/Functions/PostgreSQLDatabaseFunctions.java]()
- [src/main/java/com/google/security/zynamics/binnavi/Database/PostgreSQL/PostgreSQLDataImporter.java]()

## Database Architecture

The Database System is built on a PostgreSQL database with a carefully designed schema that supports binary analysis workflows. It consists of tables for storing modules, projects, functions, instructions, comments, and various analysis data.

### Key Components

```mermaid
graph TD
    subgraph "Database System Architecture"
        API["Database API Layer"]
        Provider["SQL Provider Interface"]
        PostgreSQLImpl["PostgreSQL Implementation"]
        Functions["Database Functions"]
        Model["Data Model Objects"]
    end
    
    API --> Provider
    Provider --> PostgreSQLImpl
    PostgreSQLImpl --> Functions
    Functions --> Model
    
    subgraph "Core Database Functions"
        PGSQLDB["PostgreSQLDatabaseFunctions"]
        PGSQLSection["PostgreSQLSectionFunctions"]
        PGSQLComment["PostgreSQLCommentFunctions"]
        PGSQLImporter["PostgreSQLDataImporter"]
    end
    
    Functions --> PGSQLDB
    Functions --> PGSQLSection
    Functions --> PGSQLComment
    Functions --> PGSQLImporter
    
    Database[(PostgreSQL Database)]
    PostgreSQLImpl <--> Database
```

Sources:
- [src/main/java/com/google/security/zynamics/binnavi/Database/PostgreSQL/Functions/PostgreSQLDatabaseFunctions.java]()
- [src/main/java/com/google/security/zynamics/binnavi/Database/PostgreSQL/Functions/PostgreSQLSectionFunctions.java]()
- [src/main/java/com/google/security/zynamics/binnavi/Database/PostgreSQL/Functions/PostgreSQLCommentFunctions.java]()
- [src/main/java/com/google/security/zynamics/binnavi/Database/PostgreSQL/PostgreSQLDataImporter.java]()

## Data Model

The Database System stores and manages several types of data objects that are fundamental to binary analysis in BinNavi.

### Core Data Objects

| Object Type | Description | Primary Table |
|-------------|-------------|---------------|
| Module | Represents a binary module with its disassembled code | bn_modules |
| Raw Module | Contains raw data imported from a disassembler | modules |
| Project | Collection of modules and analysis data | bn_projects |
| Function | Individual function within a module | bn_functions |
| Instruction | Assembly instruction | bn_instructions |
| Section | Memory section within a module | bn_sections |
| Comment | User comments on various objects | bn_comments |
| View | Graph representation of code | bn_views |
| Address Space | Logical address space in a project | bn_address_spaces |
| Type | Data type definitions | bn_base_types, bn_types |

### Data Object Relationships

```mermaid
erDiagram
    PROJECT ||--o{ ADDRESS-SPACE : contains
    PROJECT ||--o{ VIEW : contains
    MODULE ||--o{ FUNCTION : contains
    MODULE ||--o{ SECTION : contains
    MODULE ||--o{ INSTRUCTION : contains
    MODULE ||--o{ VIEW : contains
    FUNCTION ||--o{ INSTRUCTION : contains
    RAW-MODULE ||--|| MODULE : imports-to
    INSTRUCTION }o--o{ COMMENT : has
    SECTION }o--o{ COMMENT : has
    FUNCTION }o--o{ COMMENT : has
```

Sources:
- [src/test/java/com/google/security/zynamics/binnavi/testdata/database_schema.sql:783-942]()
- [src/main/java/com/google/security/zynamics/binnavi/data/postgresql_tables.sql:783-942]()

## Database Provider Interface

The Database System uses a provider pattern to abstract database interactions. The `SQLProvider` interface defines the operations that can be performed on the database, while the `PostgreSQLProvider` class implements these operations for PostgreSQL databases.

### SQL Provider Hierarchy

```mermaid
classDiagram
    class SQLProvider {
        <<interface>>
        getConnection()
        getDatabaseVersion()
        close()
    }
    
    class AbstractSQLProvider {
        -CConnection connection
        +getConnection()
        +getDatabaseVersion()
        +close()
    }
    
    class PostgreSQLProvider {
        -loadModules()
        -loadProjects()
        -loadRawModules()
        +executeUpdate()
        +executeQuery()
    }
    
    SQLProvider <|.. AbstractSQLProvider
    AbstractSQLProvider <|-- PostgreSQLProvider
```

Sources:
- [src/main/java/com/google/security/zynamics/binnavi/Database/PostgreSQL/Functions/PostgreSQLDatabaseFunctions.java:52-174]()
- [src/main/java/com/google/security/zynamics/binnavi/Database/Interfaces/SQLProvider.java]() (inferred from usage)

## Database Functions

The Database System provides specialized functions for working with different types of data objects.

### Database Function Categories

| Function Category | Primary Class | Purpose |
|-------------------|---------------|---------|
| Database Functions | PostgreSQLDatabaseFunctions | Core database operations like loading modules, projects, raw modules, and version management |
| Section Functions | PostgreSQLSectionFunctions | Operations on memory sections within modules |
| Comment Functions | PostgreSQLCommentFunctions | Management of user-created comments |
| Data Import | PostgreSQLDataImporter | Import data from external sources |

### Module Management

PostgreSQLDatabaseFunctions provides methods for loading and managing modules:

- `loadModules`: Loads all modules from the database
- `loadRawModules`: Loads raw modules imported from disassemblers
- `findRawModule`: Finds a specific raw module by ID

```mermaid
sequenceDiagram
    participant Client
    participant Provider as SQLProvider
    participant DBFunctions as PostgreSQLDatabaseFunctions
    participant DB as PostgreSQL Database

    Client->>Provider: loadModules()
    Provider->>DBFunctions: loadModules(provider, rawModules, debuggerManager)
    DBFunctions->>DB: "SELECT * FROM modules..."
    DB-->>DBFunctions: ResultSet
    DBFunctions->>DBFunctions: Create Module objects
    DBFunctions-->>Provider: List<INaviModule>
    Provider-->>Client: List<INaviModule>
```

Sources:
- [src/main/java/com/google/security/zynamics/binnavi/Database/PostgreSQL/Functions/PostgreSQLDatabaseFunctions.java:309-371]()

### Section Management

PostgreSQLSectionFunctions provides operations for memory sections:

- `createSection`: Creates a new section in the database
- `deleteSection`: Removes a section from the database
- `loadSections`: Loads all sections for a module
- `setSectionName`: Updates the name of a section

Sources:
- [src/main/java/com/google/security/zynamics/binnavi/Database/PostgreSQL/Functions/PostgreSQLSectionFunctions.java:62-206]()

### Comment Management

PostgreSQLCommentFunctions handles operations for user comments:

- `editComment`: Edits an existing comment
- `loadCommentByCommentId`: Loads a comment and its ancestors
- `loadMultipleCommentsById`: Loads multiple comments efficiently

Sources:
- [src/main/java/com/google/security/zynamics/binnavi/Database/PostgreSQL/Functions/PostgreSQLCommentFunctions.java:51-174]()

## Data Import

The PostgreSQLDataImporter class provides functionality for importing data from external sources (like IDA Pro) into the BinNavi database.

### Import Process

```mermaid
graph TD
    subgraph "Data Import Flow"
        ExportTables["IDA Pro Export Tables"]
        BinNaviTables["BinNavi Tables"]
        ImportFunctions["Import Functions"]
    end
    
    ExportTables --> ImportFunctions
    ImportFunctions --> BinNaviTables
    
    subgraph "Import Functions"
        ImportFunctions --> ImportModules["importModules()"]
        ImportFunctions --> ImportFunctions["importFunctions()"]
        ImportFunctions --> ImportInstructions["importInstructions()"]
        ImportFunctions --> ImportTypes["importTypes()"]
        ImportFunctions --> ImportAddressRefs["importAddressReferences()"]
    end
```

Key import methods include:

- `importFunctions`: Imports function information
- `importInstructions`: Imports instruction data
- `importTypes`: Imports type information
- `importAddressReferences`: Imports references between addresses

Sources:
- [src/main/java/com/google/security/zynamics/binnavi/Database/PostgreSQL/PostgreSQLDataImporter.java:54-321]()

## Database Schema

The BinNavi database schema consists of numerous tables and relationships to store all aspects of binary analysis data.

### Core Tables

| Table | Purpose | Primary Key |
|-------|---------|-------------|
| bn_modules | Stores module information | id |
| bn_projects | Stores project information | id |
| bn_functions | Stores function data | module_id, address |
| bn_instructions | Stores instruction data | module_id, address |
| bn_sections | Stores memory section data | module_id, id |
| bn_comments | Stores user comments | id |
| bn_address_references | Stores address references | module_id, address, position, expression_id, type, target |
| bn_base_types | Stores base type information | module_id, id |

### Key Data Types

PostgreSQL enum types used throughout the schema:

- `address_reference_type`: Types of address references (conditional_true, call_direct, data, etc.)
- `architecture_type`: CPU architectures (x86-32, ARM-32, MIPS-64, etc.)
- `edge_type`: Types of edges in graphs (jump_conditional_true, inter_module, etc.)
- `function_type`: Types of functions (normal, library, import, thunk, etc.)
- `node_type`: Types of nodes in graphs (code, function, group, text)
- `permission_type`: Memory permissions (READ, WRITE, EXECUTE, etc.)

Sources:
- [src/test/java/com/google/security/zynamics/binnavi/testdata/database_schema.sql:31-344]()
- [src/main/java/com/google/security/zynamics/binnavi/data/postgresql_tables.sql:17-172]()

## Database Version Management

The DatabaseVersion class manages version tracking and compatibility checking for the database schema.

```mermaid
classDiagram
    class DatabaseVersion {
        -String version
        +DatabaseVersion(String version)
        +compareTo(DatabaseVersion version): int
        +needsUpgrading(DatabaseVersion fromVersion): boolean
        +getString(): String
    }
```

- Version format: `major.minor.build` (e.g., "5.0.0")
- Version comparison: Compares major, minor, and build numbers
- Upgrade checking: Determines if a database needs to be upgraded

The system supports upgrading databases from versions 4.0.0 and 5.0.0 to the current version.

Sources:
- [src/main/java/com/google/security/zynamics/binnavi/Database/DatabaseVersion.java:23-137]()
- [src/main/java/com/google/security/zynamics/binnavi/Database/PostgreSQL/Functions/PostgreSQLDatabaseFunctions.java:482-536]()

## Database Operations

### Database Initialization

When BinNavi starts up, it:
1. Connects to the PostgreSQL database
2. Checks the database version
3. Performs any necessary upgrades
4. Loads projects, modules, and related data

### Database Upgrade Process

```mermaid
sequenceDiagram
    participant Client
    participant Provider as SQLProvider
    participant DBFunctions as PostgreSQLDatabaseFunctions
    participant DB as PostgreSQL Database

    Client->>Provider: updateDatabase()
    Provider->>DBFunctions: updateDatabase(provider)
    DBFunctions->>Provider: getDatabaseVersion()
    Provider-->>DBFunctions: databaseVersion
    
    alt version is 4.0.0
        DBFunctions->>DB: Run 4.0.7 to 5.0.0 upgrade script
        DBFunctions->>DB: Run 5.0.0 to 5.0.1 upgrade script
    else version is 5.0.0
        DBFunctions->>DB: Run 5.0.0 to 5.0.1 upgrade script
    end
    
    DBFunctions-->>Provider: Upgrade complete
    Provider-->>Client: Success
```

Sources:
- [src/main/java/com/google/security/zynamics/binnavi/Database/PostgreSQL/Functions/PostgreSQLDatabaseFunctions.java:520-536]()
- [src/main/java/com/google/security/zynamics/binnavi/Database/DatabaseVersion.java:134-136]()

## Best Practices

When working with the BinNavi Database System:

1. Always use the provided database functions rather than direct SQL queries
2. Handle errors appropriately with the exception types provided
3. Close database connections when they are no longer needed
4. Use batch operations for bulk updates
5. Check database version compatibility before operations

### Common Error Types

| Exception | Purpose |
|-----------|---------|
| CouldntLoadDataException | Thrown when data cannot be loaded from the database |
| CouldntSaveDataException | Thrown when data cannot be saved to the database |
| CouldntDeleteException | Thrown when data cannot be deleted from the database |
| CouldntUpdateDatabaseException | Thrown when database schema updates fail |

Sources:
- [src/main/java/com/google/security/zynamics/binnavi/Database/PostgreSQL/Functions/PostgreSQLSectionFunctions.java:110-128]()
- [src/main/java/com/google/security/zynamics/binnavi/Database/PostgreSQL/Functions/PostgreSQLDatabaseFunctions.java:520-536]()

---

