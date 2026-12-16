<!-- source: DeepWiki mcp.deepwiki.com · repo Marlamin/wow.tools.local · page 1 Overview · fetched 2026-11-16 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [README.md](README.md)
- [wow.tools.local.csproj](wow.tools.local.csproj)

</details>



This document provides a comprehensive overview of the wow.tools.local (WTL) codebase architecture, explaining the purpose, structure, and relationships between major system components. For specific API endpoint documentation, see [API Reference](#4). For frontend component details, see [Frontend Components](#5). For installation and configuration instructions, see [Getting Started](#2).

## Purpose and Scope

wow.tools.local is a standalone ASP.NET Core web application that provides local access to World of Warcraft game files and databases without requiring internet connectivity after initial setup. The application serves as a local alternative to the online WoW.tools website, offering file browsing, 3D model viewing, and database exploration capabilities for WoW game data.

The system operates by interfacing directly with WoW installation files through the CASC (Content Addressable Storage Container) file system, parsing game databases (DBC/DB2 files), and providing web-based tools for data exploration and analysis.

## System Architecture

### High-Level Component Relationships

```mermaid
graph TB
    subgraph "External Dependencies"
        WoWInstall["WoW Installation Files"]
        WoWDBDefs["WoWDBDefs Repository"]
        Listfile["wow-listfile Repository"]
        TACTKeys["TACTKeys Repository"]
    end
    
    subgraph "Core Services"
        CASC["CASCService"]
        DBCManager["DBCManager"] 
        KeyService["WTLKeyService"]
        HotfixManager["HotfixManager"]
        NamingService["NamingService"]
    end
    
    subgraph "Data Storage"
        SQLiteDB["SQLite Database (WTL.db)"]
        MemoryCache["In-Memory Cache"]
        FileSystem["Local File System"]
    end
    
    subgraph "Web Layer"
        CASCController["CASCController"]
        ListfileController["ListfileController"]
        DBCControllers["DBC Controllers"]
        ModelController["ModelController"]
        NamingController["NamingController"]
    end
    
    subgraph "Frontend"
        FilesBrowser["Files Browser (index.html)"]
        ModelViewer["Model Viewer"]
        DBCBrowser["DBC Browser"]
        BuildsPage["Builds Management"]
    end
    
    WoWInstall --> CASC
    WoWDBDefs --> DBCManager
    Listfile --> CASC
    TACTKeys --> KeyService
    
    CASC --> CASCController
    DBCManager --> DBCControllers
    KeyService --> CASC
    HotfixManager --> DBCManager
    NamingService --> NamingController
    
    SQLiteDB --> CASCController
    SQLiteDB --> NamingService
    MemoryCache --> CASC
    MemoryCache --> DBCManager
    
    CASCController --> FilesBrowser
    DBCControllers --> DBCBrowser
    ModelController --> ModelViewer
    CASCController --> BuildsPage
```

Sources: [wow.tools.local.csproj:1-116](), [README.md:1-95]()

### Technology Stack and Dependencies

The application is built on .NET 9.0 with ASP.NET Core and relies on several key external libraries and submodules:

| Component | Purpose | Implementation |
|-----------|---------|----------------|
| **CascLib** | Primary CASC file access | Git submodule |
| **TACTSharp** | Alternative CASC implementation | Git submodule |
| **DBCD** | DBC/DB2 database file reading | Git submodule |
| **WoWFormatLib** | WoW-specific file format parsing | Git submodule |
| **WoWNamingLib** | Automatic file naming | Git submodule |
| **DBDiffer** | Database comparison utilities | Git submodule |

Sources: [wow.tools.local.csproj:101-106](), [README.md:85-95]()

## Core Data Flow

### Application Initialization and Data Access Pipeline

```mermaid
flowchart LR
    subgraph "Startup"
        ProgramCs["Program.cs"]
        SettingsManager["SettingsManager"]
        ConfigJson["config.json"]
    end
    
    subgraph "CASC Initialization"
        CASCService["CASCService"]
        CascLib["CascLib"]
        TACTSharp["TACTSharp"]
    end
    
    subgraph "Data Processing"
        DBCManager["DBCManager"]
        WTLKeyService["WTLKeyService"]
        FileLinker["FileLinker"]
        NamingService["NamingService"]
    end
    
    subgraph "Storage Layer"
        WTLDatabase["WTL.db (SQLite)"]
        ManifestCache["Manifest Cache"]
        DBCCache["DBC Cache"]
    end
    
    subgraph "Web Interface"
        WebHost["ASP.NET Core Host"]
        Controllers["API Controllers"]
        StaticFiles["wwwroot Static Files"]
    end
    
    ProgramCs --> SettingsManager
    SettingsManager --> ConfigJson
    ConfigJson --> CASCService
    
    CASCService --> CascLib
    CASCService --> TACTSharp
    
    CascLib --> DBCManager
    CascLib --> WTLKeyService
    CascLib --> FileLinker
    CascLib --> NamingService
    
    DBCManager --> WTLDatabase
    FileLinker --> WTLDatabase
    NamingService --> WTLDatabase
    CASCService --> ManifestCache
    DBCManager --> DBCCache
    
    ProgramCs --> WebHost
    WebHost --> Controllers
    WebHost --> StaticFiles
    
    Controllers --> CASCService
    Controllers --> DBCManager
    Controllers --> WTLDatabase
```

Sources: [wow.tools.local.csproj:1-116](), [README.md:12-30]()

## Key System Components

### File Access and Management

The `CASCService` serves as the primary interface for accessing World of Warcraft game files. It supports two operational modes:

- **Local Mode**: Direct access to local WoW installation files via `CascLib`
- **Online Mode**: Remote file access through `TACTSharp` and external APIs

The service manages build manifests, handles file encryption/decryption through `WTLKeyService`, and provides caching mechanisms for improved performance.

### Database Management

The `DBCManager` handles loading and processing of WoW database files (DBC/DB2 format). It integrates with:

- **WoWDBDefs**: External repository providing database structure definitions
- **HotfixManager**: Applies game patches and updates to database records
- **DBCD Library**: Core database reading functionality

### Web API Layer

The application exposes REST APIs through multiple specialized controllers:

| Controller | Route Pattern | Primary Function |
|------------|---------------|------------------|
| `CASCController` | `/casc/*` | File access and build management |
| `ListfileController` | `/listfile/*` | File search and browsing |
| `DBCController` | `/dbc/*` | Database exploration and export |
| `ModelController` | `/model/*` | 3D model information |
| `NamingController` | `/naming/*` | File naming operations |

Sources: [wow.tools.local.csproj:101-106](), [README.md:71-83]()

### Data Storage Architecture

```mermaid
graph TB
    subgraph "External Data Sources"
        WoWFiles["WoW Game Files"]
        RemoteAPIs["Remote APIs (wago.tools)"]
        GitHubRepos["GitHub Repositories"]
    end
    
    subgraph "Access Layer"
        CASCService["CASCService"]
        WTLKeyService["WTLKeyService"]
    end
    
    subgraph "Processing Layer"
        DBCManager["DBCManager"]
        FileLinker["FileLinker"] 
        NamingService["NamingService"]
    end
    
    subgraph "Storage Systems"
        WTLDb["WTL.db (SQLite)"]
        MemoryCache["In-Memory Cache"]
        ManifestCache["Manifest Cache"]
        DBCFolder["DBC Folder (dbcFolder)"]
    end
    
    WoWFiles --> CASCService
    RemoteAPIs --> CASCService
    GitHubRepos --> DBCManager
    
    CASCService --> WTLKeyService
    CASCService --> DBCManager
    CASCService --> FileLinker
    CASCService --> NamingService
    
    DBCManager --> WTLDb
    FileLinker --> WTLDb
    NamingService --> WTLDb
    CASCService --> MemoryCache
    CASCService --> ManifestCache
    DBCManager --> DBCFolder
```

The `WTL.db` SQLite database stores metadata including file history, asset relationships, and naming information. The system employs multiple caching strategies to optimize performance across different data access patterns.

Sources: [README.md:40-70](), [.gitignore:417-418]()

## Frontend Architecture

The web interface consists of multiple specialized single-page applications served from the `wwwroot` directory:

- **File Browser** (`index.html`): Primary interface for browsing and downloading game files
- **Model Viewer** (`mv/index.html`): WebGL-based 3D model visualization
- **DBC Browser** (`dbc/index.html`): Database exploration and comparison tools  
- **Builds Page** (`builds/index.html`): Build management and version switching

Each frontend component communicates with the backend through the REST API layer, enabling real-time data access and manipulation without requiring page refreshes.

Sources: [wow.tools.local.csproj:52-67](), [README.md:2-3]()

---

