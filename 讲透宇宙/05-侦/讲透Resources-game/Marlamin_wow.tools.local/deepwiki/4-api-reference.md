<!-- source: DeepWiki mcp.deepwiki.com · repo Marlamin/wow.tools.local · page 4 API Reference · fetched 2026-11-16 -->

# API Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Controllers/CASCController.cs](Controllers/CASCController.cs)
- [Controllers/ListfileController.cs](Controllers/ListfileController.cs)

</details>



This document provides comprehensive documentation for the REST API endpoints exposed by wow.tools.local. The API serves as the primary interface between the web frontend and the core data access services, providing file access, database browsing, build management, and analysis functionality.

For information about the underlying core services that power these APIs, see [Core Architecture](#3). For details about how the frontend consumes these APIs, see [Frontend Components](#5).

## API Architecture Overview

The wow.tools.local API is built using ASP.NET Core and follows RESTful design principles. The API layer consists of specialized controllers that handle different aspects of WoW data access and management.

### Controller Organization

```mermaid
graph TB
    subgraph "API Controllers"
        CASCController["CASCController<br/>/casc/*"]
        ListfileController["ListfileController<br/>/listfile/*"]
        DBCControllers["DBC Controllers<br/>/dbc/*"]
        ModelController["Model Controller<br/>/model/*"]
        NamingController["Naming Controller<br/>/naming/*"]
        MapController["Map Controller<br/>/map/*"]
        KeyController["Key Controller<br/>/keys/*"]
        VOController["VO Controller<br/>/vo/*"]
    end
    
    subgraph "Core Services"
        CASC["CASC Service"]
        DBCManager["IDBCManager"]
        DBCProvider["IDBCProvider"]
        SQLiteDB["SQLiteDB"]
        Linker["Linker"]
        Namer["Namer"]
    end
    
    subgraph "Response Types"
        FileStream["FileStreamResult"]
        JSON["JSON Objects"]
        DataTables["DataTablesResult"]
        HTML["HTML Strings"]
    end
    
    CASCController --> CASC
    CASCController --> DBCManager
    CASCController --> SQLiteDB
    CASCController --> Linker
    
    ListfileController --> CASC
    ListfileController --> DBCManager
    ListfileController --> DBCProvider
    
    CASCController --> FileStream
    CASCController --> JSON
    ListfileController --> DataTables
    CASCController --> HTML
```

Sources: [Controllers/CASCController.cs:19-26](), [Controllers/ListfileController.cs:11-18]()

### Dependency Injection Pattern

The controllers utilize dependency injection to access core services. Each controller declares its dependencies in the constructor and receives concrete implementations at runtime.

```mermaid
graph LR
    subgraph "Controller Constructor"
        CASCControllerCtor["CASCController(IDBCManager, IDBCProvider)"]
        ListfileControllerCtor["ListfileController(IDBCManager, IDBDProvider)"]
    end
    
    subgraph "Service Implementations"
        DBCManagerImpl["DBCManager"]
        DBCProviderImpl["DBCProvider"]
        DBDProviderImpl["DBDProvider"]
    end
    
    CASCControllerCtor --> DBCManagerImpl
    CASCControllerCtor --> DBCProviderImpl
    ListfileControllerCtor --> DBCManagerImpl
    ListfileControllerCtor --> DBDProviderImpl
```

Sources: [Controllers/CASCController.cs:23-26](), [Controllers/ListfileController.cs:15-18]()

## CASC Controller API

The `CASCController` serves as the primary interface for file access, build management, and content analysis operations. It provides endpoints for downloading files, switching between builds, analyzing file types, and generating diffs.

### File Access Endpoints

| Endpoint | Method | Purpose | Key Parameters |
|----------|--------|---------|----------------|
| `/casc/fdid` | GET | Download file by FileDataID | `fileDataID`, `filename`, `build` |
| `/casc/chash` | GET | Download file by content hash | `contenthash`, `filename`, `build` |
| `/casc/json` | GET | Get JSON representation | `fileDataID`, `build` |
| `/casc/hex` | GET | Get hex dump | `fileDataID`, `build` |

The file access endpoints support downloading files in various formats and from different builds. The `fdid` endpoint is the most commonly used for downloading files by their FileDataID.

```mermaid
sequenceDiagram
    participant Frontend
    participant CASCController
    participant CASC
    participant FileProvider
    
    Frontend->>CASCController: GET /casc/fdid?fileDataID=123
    CASCController->>CASC: GetFileByID(123)
    CASC->>FileProvider: OpenFile(123)
    FileProvider-->>CASC: Stream
    CASC-->>CASCController: FileStream
    CASCController-->>Frontend: FileStreamResult
```

Sources: [Controllers/CASCController.cs:29-54](), [Controllers/CASCController.cs:56-85](), [Controllers/CASCController.cs:1569-1660](), [Controllers/CASCController.cs:1662-1732]()

### Build Management Endpoints

| Endpoint | Method | Purpose | Key Parameters |
|----------|--------|---------|----------------|
| `/casc/builds` | POST | List available builds | `remote` |
| `/casc/switchProduct` | GET | Switch WoW product | `product`, `isOnline` |
| `/casc/switchConfigs` | GET | Switch build configs | `buildconfig`, `cdnconfig` |
| `/casc/buildname` | GET | Get current build name | None |

The build management system supports both local and remote build discovery, allowing users to switch between different WoW client versions and products.

Sources: [Controllers/CASCController.cs:114-225](), [Controllers/CASCController.cs:227-245](), [Controllers/CASCController.cs:247-262]()

### Analysis and Utility Endpoints

| Endpoint | Method | Purpose | Key Parameters |
|----------|--------|---------|----------------|
| `/casc/analyzeUnknown` | GET | Analyze file types | None |
| `/casc/diff` | GET | Generate build diffs | `from`, `to` |
| `/casc/moreinfo` | GET | Get detailed file info | `filedataid` |
| `/casc/samehashes` | GET | Find identical files | `chash` |

The analysis endpoints provide powerful tools for understanding file relationships, tracking changes between builds, and discovering file types through content analysis.

Sources: [Controllers/CASCController.cs:311-699](), [Controllers/CASCController.cs:701-827](), [Controllers/CASCController.cs:847-1120](), [Controllers/CASCController.cs:829-845]()

## Listfile Controller API

The `ListfileController` manages file browsing, searching, and batch operations. It provides the primary data source for the file browser interface and supports complex search queries.

### File Browsing Endpoints

| Endpoint | Method | Purpose | Key Parameters |
|----------|--------|---------|----------------|
| `/listfile/files` | GET | DataTables file listing | `draw`, `start`, `length` |
| `/listfile/datatables` | GET | Model viewer listing | `draw`, `start`, `length`, `showM2`, `showWMO` |
| `/listfile/installFiles` | GET | Install file listing | `draw`, `start`, `length` |

The file browsing endpoints return data in DataTables format, supporting server-side pagination, sorting, and filtering for efficient handling of large file lists.

### Search Functionality

The search system supports multiple query types through the `DoSearch` method:

| Search Type | Syntax | Example | Purpose |
|-------------|--------|---------|---------|
| Type filter | `type:extension` | `type:m2` | Filter by file type |
| Build addition | `added:build1\|build2` | `added:10.0.0\|10.0.2` | Files added between builds |
| Unnamed files | `unnamed` | `unnamed` | Files without known names |
| Encrypted files | `encrypted` | `encrypted` | All encrypted files |
| Specific encryption key | `encrypted:key` | `encrypted:ABC123` | Files using specific key |
| FileDataID range | `range:min-max` | `range:1000-2000` | Files in ID range |

```mermaid
graph TD
    SearchInput["Search Input"]
    DoSearch["DoSearch(resultsIn, search)"]
    
    SearchInput --> DoSearch
    
    DoSearch --> TypeFilter["type: Filter"]
    DoSearch --> AddedFilter["added: Filter"]
    DoSearch --> UnnamedFilter["unnamed Filter"]
    DoSearch --> EncryptedFilter["encrypted Filter"]
    DoSearch --> RangeFilter["range: Filter"]
    DoSearch --> SimpleSearch["Simple Text Search"]
    
    TypeFilter --> TypeMap["CASC.TypeMap"]
    AddedFilter --> SQLiteDB["SQLiteDB.getNewFilesBetweenVersions"]
    EncryptedFilter --> EncryptedFDIDs["CASC.EncryptedFDIDs"]
    SimpleSearch --> CaseSensitiveMatch["Case-insensitive matching"]
```

Sources: [Controllers/ListfileController.cs:27-122](), [Controllers/ListfileController.cs:125-343]()

### Database Integration

The controller integrates with multiple database tables to provide enhanced file information:

| Database | Purpose | Key Fields |
|----------|---------|------------|
| `SoundKitEntry` | Audio file relationships | `SoundKitID`, `FileDataID` |
| `ModelFileData` | Model file mappings | `ModelResourcesID`, `FileDataID` |
| `TextureFileData` | Texture file mappings | `MaterialResourcesID`, `FileDataID` |
| `CreatureModelData` | Creature model data | `ID`, `FileDataID` |

Sources: [Controllers/ListfileController.cs:129-256]()

### Batch Operations

| Endpoint | Method | Purpose | Key Parameters |
|----------|--------|---------|----------------|
| `/listfile/extractFiles` | GET | Extract files by search | `search` |
| `/listfile/extractFileList` | GET | Extract from file list | `listfile`, `related`, `exceptInBuild` |
| `/listfile/dumpLookups` | GET | Export lookup data | None |

The batch extraction system supports extracting files based on search criteria and can automatically include related files (textures, animations, etc.) for models.

Sources: [Controllers/ListfileController.cs:538-595](), [Controllers/ListfileController.cs:597-851](), [Controllers/ListfileController.cs:853-896]()

## Response Formats and Data Flow

The API uses several response formats depending on the endpoint type and client requirements.

### DataTables Integration

Many endpoints return `DataTablesResult` structures for integration with the DataTables jQuery plugin:

```mermaid
graph LR
    subgraph "DataTablesResult Structure"
        Draw["draw: int"]
        RecordsTotal["recordsTotal: int"]
        RecordsFiltered["recordsFiltered: int"]
        Data["data: List<List<string>>"]
    end
    
    subgraph "Frontend Processing"
        DataTable["DataTable Component"]
        Pagination["Pagination Controls"]
        Sorting["Column Sorting"]
        Filtering["Search Filtering"]
    end
    
    Draw --> DataTable
    RecordsTotal --> Pagination
    RecordsFiltered --> Pagination
    Data --> DataTable
    
    DataTable --> Sorting
    DataTable --> Filtering
```

Sources: [Controllers/ListfileController.cs:965-971](), [Controllers/ListfileController.cs:258-263]()

### File Streaming

File download endpoints return `FileStreamResult` objects that efficiently stream file content to clients without loading entire files into memory.

### Error Handling

The API uses standard HTTP status codes and returns appropriate error responses:
- `404 Not Found` for missing files or invalid FileDataIDs
- `500 Internal Server Error` for processing failures
- Standard `200 OK` for successful operations

Sources: [Controllers/CASCController.cs:36-37](), [Controllers/CASCController.cs:47-48]()

---

